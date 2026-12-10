"""Gold: una tabla por pregunta, calculada con SQL (DuckDB) sobre el silver.

Toda división va con NULLIF(..., 0): 0/0 da NULL y no NaN (MySQL no acepta NaN).
Las consultas leen de una tabla llamada "silver", no de una ruta: así las pruebas
pueden crear su propio "silver" con datos inventados.
"""

import logging

import duckdb

from config import GOLD, SILVER, SILVER_PROCESOS

log = logging.getLogger("secop")

# Las dos directas ("Contratación directa" y "... (con ofertas)"). Régimen especial va aparte.
ES_DIRECTA = "modalidad_de_contratacion ILIKE 'contratación directa%'"
ES_REGIMEN_ESPECIAL = "modalidad_de_contratacion ILIKE 'contratación régimen especial%'"
# Prestación de servicios es casi nómina: es normal que sea directa y tapa lo demás.
ES_PRESTACION = "tipo_de_contrato = 'Prestación de servicios'"
VENTANA_FRACCIONAMIENTO = "90 DAYS"
# Con pocos contratos de mínima cuantía el umbral estimado no es confiable.
MIN_CONTRATOS_UMBRAL = 10
# Un municipio-año entra a las comparaciones de contratación directa solo si tiene
# datos suficientes y no está dominado por régimen especial (que tampoco es competitivo:
# con todo por ahí, el municipio saldría con 0 % directo sin que eso sea competencia).
MIN_CONTRATOS_COMPARABLE = 50
MIN_VALOR_COMPARABLE = 1_000_000_000  # sin prestación de servicios
MAX_REGIMEN = 0.5
# Contratos entre entidades públicas: no son fraccionamiento.
ES_INTERADMINISTRATIVO = "regexp_matches(lower(c.objeto_del_contrato), 'inter[ -]?administrativ')"

CONSULTAS = {
    # 1. Qué proveedores se llevan más plata en cada municipio
    "concentracion_proveedores": """
        WITH por_proveedor AS (
            SELECT ciudad, proveedor_adjudicado,
                   COUNT(*) AS contratos,
                   SUM(valor_del_contrato) AS valor_total
            FROM silver
            GROUP BY ciudad, proveedor_adjudicado
        )
        SELECT *,
               valor_total / NULLIF(SUM(valor_total) OVER (PARTITION BY ciudad), 0)
                   AS participacion,
               RANK() OVER (PARTITION BY ciudad ORDER BY valor_total DESC) AS puesto
        FROM por_proveedor
        QUALIFY puesto <= 10
        ORDER BY ciudad, puesto
    """,
    # 2. Contratos que valen mucho más que el promedio de los de su mismo tipo
    "contratos_inflados": """
        WITH con_promedio AS (
            SELECT id_contrato, ciudad, nombre_entidad, proveedor_adjudicado,
                   tipo_de_contrato, objeto_del_contrato, valor_del_contrato, urlproceso,
                   AVG(valor_del_contrato) OVER (PARTITION BY tipo_de_contrato) AS promedio_tipo
            FROM silver
            WHERE valor_del_contrato > 0
        )
        SELECT *, valor_del_contrato / NULLIF(promedio_tipo, 0) AS veces_el_promedio
        FROM con_promedio
        WHERE valor_del_contrato >= 3 * promedio_tipo
        ORDER BY veces_el_promedio DESC
    """,
    # 3. Contratos firmados por mes (picos antes de elecciones y en diciembre)
    "contratos_por_mes": f"""
        SELECT ciudad,
               DATE_TRUNC('month', fecha_de_firma) AS mes,
               COUNT(*) AS contratos,
               SUM(valor_del_contrato) AS valor_total,
               AVG(CASE WHEN {ES_DIRECTA} THEN 1 ELSE 0 END) AS pct_directa
        FROM silver
        WHERE fecha_de_firma IS NOT NULL
        GROUP BY ciudad, mes
        ORDER BY ciudad, mes
    """,
    # 4. Qué parte de la plata se contrata a dedo, sin contar prestación de servicios
    "contratacion_directa": f"""
        SELECT ciudad,
               YEAR(fecha_de_firma) AS anio,
               COUNT(*) AS contratos,
               SUM(valor_del_contrato) AS valor_total,
               -- Sin prestación de servicios: la medida principal de la alerta
               SUM(valor_del_contrato) FILTER (WHERE NOT {ES_PRESTACION}) AS valor_sin_prestacion,
               COALESCE(SUM(valor_del_contrato)
                        FILTER (WHERE {ES_DIRECTA} AND NOT {ES_PRESTACION}), 0)
                   AS valor_directo_sin_prestacion,
               COUNT(*) FILTER (WHERE {ES_DIRECTA} AND NOT {ES_PRESTACION})
                   AS contratos_directos_sin_prestacion,
               valor_directo_sin_prestacion / NULLIF(valor_sin_prestacion, 0) AS pct_valor_directo,
               -- Referencia: todo junto y régimen especial aparte
               SUM(valor_del_contrato) FILTER (WHERE {ES_DIRECTA}) / NULLIF(valor_total, 0)
                   AS pct_valor_directo_con_prestacion,
               SUM(valor_del_contrato) FILTER (WHERE {ES_REGIMEN_ESPECIAL}) / NULLIF(valor_total, 0)
                   AS pct_valor_regimen_especial,
               (contratos >= {MIN_CONTRATOS_COMPARABLE}
                AND COALESCE(valor_sin_prestacion, 0) >= {MIN_VALOR_COMPARABLE}
                AND COALESCE(pct_valor_regimen_especial, 0) < {MAX_REGIMEN}) AS comparable
        FROM silver
        WHERE fecha_de_firma IS NOT NULL
        GROUP BY ciudad, anio
        ORDER BY ciudad, anio
    """,
    # 5. Contratos partidos: mismo proveedor, mismo tipo, cada uno bajo el umbral,
    #    pero juntos lo pasan en pocos días. El umbral es el contrato de mínima
    #    cuantía más alto de esa entidad en el año (el SECOP no trae su presupuesto).
    "contratos_partidos": f"""
        WITH umbral AS (
            SELECT nit_entidad, YEAR(fecha_de_firma) AS anio,
                   MAX(valor_del_contrato) AS umbral
            FROM silver
            WHERE modalidad_de_contratacion = 'Mínima cuantía'
            GROUP BY nit_entidad, anio
            HAVING COUNT(*) >= {MIN_CONTRATOS_UMBRAL}
        ),
        bajo_umbral AS (
            SELECT c.*, u.anio, u.umbral
            FROM silver c
            JOIN umbral u
              ON c.nit_entidad = u.nit_entidad AND YEAR(c.fecha_de_firma) = u.anio
            WHERE c.valor_del_contrato > 0
              AND c.valor_del_contrato <= u.umbral
              AND NOT {ES_PRESTACION.replace("tipo", "c.tipo")}
              AND NOT {ES_INTERADMINISTRATIVO}
        ),
        ventanas AS (
            SELECT *,
                   COUNT(*) OVER w AS contratos_en_ventana,
                   SUM(valor_del_contrato) OVER w AS valor_en_ventana
            FROM bajo_umbral
            WINDOW w AS (
                -- Con anio: la ventana no cruza de año, porque el umbral cambia cada año
                PARTITION BY nit_entidad, anio, documento_proveedor, tipo_de_contrato
                ORDER BY fecha_de_firma
                RANGE BETWEEN CURRENT ROW AND INTERVAL {VENTANA_FRACCIONAMIENTO} FOLLOWING
            )
        )
        SELECT ciudad, nombre_entidad, proveedor_adjudicado, tipo_de_contrato,
               fecha_de_firma AS desde, contratos_en_ventana, valor_en_ventana, umbral,
               valor_en_ventana / NULLIF(umbral, 0) AS veces_el_umbral,
               objeto_del_contrato, urlproceso
        FROM ventanas
        WHERE contratos_en_ventana >= 2 AND valor_en_ventana > umbral
        -- Una fila por entidad, proveedor y tipo: la ventana más grave
        QUALIFY ROW_NUMBER() OVER (
            PARTITION BY nit_entidad, documento_proveedor, tipo_de_contrato
            ORDER BY valor_en_ventana DESC
        ) = 1
        ORDER BY veces_el_umbral DESC
    """,
}


# ---------- Procesos (leen de una tabla llamada "procesos") ----------

# Modalidades abiertas a cualquier proveedor: licitación (y obra pública), subasta
# inversa, menor cuantía (con y sin manifestación de interés), mínima cuantía y
# concurso de méritos. Directa y régimen especial no: ahí un solo oferente es lo normal.
ES_COMPETITIVA = (
    "regexp_matches(lower(modalidad_de_contratacion),"
    " 'licitaci|subasta inversa|menor cuant|nima cuant|concurso de m')"
)

CONSULTAS_PROCESOS = {
    # 6. Procesos competitivos adjudicados donde solo se presentó un proveedor.
    #    Solo adjudicados: uno abierto todavía puede recibir ofertas. Si dice 0
    #    oferentes y se adjudicó, el dato está mal: va aparte como inconsistente.
    "un_solo_oferente": f"""
        SELECT ciudad_entidad AS ciudad, entidad, nit_entidad,
               YEAR(fecha_de_publicacion_del) AS anio,
               modalidad_de_contratacion, tipo_de_contrato, nombre_del_procedimiento,
               precio_base, valor_total_adjudicacion,
               proveedores_unicos_con AS oferentes,
               CASE WHEN proveedores_unicos_con = 1 THEN 'Un solo oferente'
                    WHEN proveedores_unicos_con >= 2 THEN 'Varios oferentes'
                    ELSE 'Dato inconsistente'
               END AS resultado,
               urlproceso
        FROM procesos
        WHERE adjudicado = 'Si' AND {ES_COMPETITIVA}
        ORDER BY ciudad, anio, entidad
    """,
}


def guardar(con: duckdb.DuckDBPyConnection, consultas: dict[str, str]) -> None:
    """Corre cada consulta y la guarda como Parquet en la carpeta gold."""
    GOLD.mkdir(parents=True, exist_ok=True)
    for nombre, sql in consultas.items():
        destino = (GOLD / f"{nombre}.parquet").as_posix()
        con.execute(f"COPY ({sql}) TO '{destino}' (FORMAT parquet)")
        filas = con.execute(f"SELECT COUNT(*) FROM '{destino}'").fetchone()[0]
        log.info("Gold: %s -> %d filas", nombre, filas)


def cargar_gold() -> None:
    """Calcula las tablas gold de contratos."""
    con = duckdb.connect()
    con.execute(f"CREATE VIEW silver AS SELECT * FROM '{SILVER.as_posix()}'")
    guardar(con, CONSULTAS)


def cargar_gold_procesos() -> None:
    """Calcula las tablas gold de procesos."""
    con = duckdb.connect()
    con.execute(f"CREATE VIEW procesos AS SELECT * FROM '{SILVER_PROCESOS.as_posix()}'")
    guardar(con, CONSULTAS_PROCESOS)
