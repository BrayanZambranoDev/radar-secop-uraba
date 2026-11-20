"""Gold: una tabla por pregunta, calculada con SQL (DuckDB) sobre el silver."""

import logging

import duckdb

from config import GOLD, SILVER

log = logging.getLogger("secop")
SILVER_SQL = SILVER.as_posix()

# Las dos directas ("Contratación directa" y "... (con ofertas)"). Régimen especial va aparte.
ES_DIRECTA = "modalidad_de_contratacion ILIKE 'contratación directa%'"
ES_REGIMEN_ESPECIAL = "modalidad_de_contratacion ILIKE 'contratación régimen especial%'"
# Prestación de servicios es casi nómina: es normal que sea directa y tapa lo demás.
ES_PRESTACION = "tipo_de_contrato = 'Prestación de servicios'"

CONSULTAS = {
    # 1. Qué proveedores se llevan más plata en cada municipio
    "concentracion_proveedores": f"""
        WITH por_proveedor AS (
            SELECT ciudad, proveedor_adjudicado,
                   COUNT(*) AS contratos,
                   SUM(valor_del_contrato) AS valor_total
            FROM '{SILVER_SQL}'
            GROUP BY ciudad, proveedor_adjudicado
        )
        SELECT *,
               valor_total / SUM(valor_total) OVER (PARTITION BY ciudad) AS participacion,
               RANK() OVER (PARTITION BY ciudad ORDER BY valor_total DESC) AS puesto
        FROM por_proveedor
        QUALIFY puesto <= 10
        ORDER BY ciudad, puesto
    """,
    # 2. Contratos que valen mucho más que el promedio de los de su mismo tipo
    "contratos_inflados": f"""
        WITH con_promedio AS (
            SELECT id_contrato, ciudad, nombre_entidad, proveedor_adjudicado,
                   tipo_de_contrato, objeto_del_contrato, valor_del_contrato, urlproceso,
                   AVG(valor_del_contrato) OVER (PARTITION BY tipo_de_contrato) AS promedio_tipo
            FROM '{SILVER_SQL}'
            WHERE valor_del_contrato > 0
        )
        SELECT *, valor_del_contrato / promedio_tipo AS veces_el_promedio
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
        FROM '{SILVER_SQL}'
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
               valor_directo_sin_prestacion / valor_sin_prestacion AS pct_valor_directo,
               -- Referencia: todo junto y régimen especial aparte
               SUM(valor_del_contrato) FILTER (WHERE {ES_DIRECTA}) / valor_total
                   AS pct_valor_directo_con_prestacion,
               SUM(valor_del_contrato) FILTER (WHERE {ES_REGIMEN_ESPECIAL}) / valor_total
                   AS pct_valor_regimen_especial
        FROM '{SILVER_SQL}'
        WHERE fecha_de_firma IS NOT NULL
        GROUP BY ciudad, anio
        ORDER BY ciudad, anio
    """,
}


def cargar_gold() -> None:
    """Calcula cada tabla gold con DuckDB y la guarda en Parquet."""
    GOLD.mkdir(parents=True, exist_ok=True)
    con = duckdb.connect()
    for nombre, sql in CONSULTAS.items():
        destino = (GOLD / f"{nombre}.parquet").as_posix()
        con.execute(f"COPY ({sql}) TO '{destino}' (FORMAT parquet)")
        filas = con.execute(f"SELECT COUNT(*) FROM '{destino}'").fetchone()[0]
        log.info("Gold: %s -> %d filas", nombre, filas)
