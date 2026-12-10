"""Pruebas de las reglas del gold con contratos inventados.

Cada prueba arma un "silver" chiquito en memoria y corre la consulta real de
cargar_gold.py. No usa el SECOP, ni internet, ni Docker.
"""

from datetime import date, datetime, timedelta

import duckdb
import pytest

from cargar_gold import (
    CONSULTAS,
    CONSULTAS_PROCESOS,
    MIN_CONTRATOS_COMPARABLE,
    MIN_CONTRATOS_UMBRAL,
    MIN_PROCESOS_COMPARABLE,
)

COLUMNAS = {
    "id_contrato": "VARCHAR",
    "ciudad": "VARCHAR",
    "nit_entidad": "VARCHAR",
    "nombre_entidad": "VARCHAR",
    "tipodocproveedor": "VARCHAR",
    "documento_proveedor": "VARCHAR",
    "proveedor_adjudicado": "VARCHAR",
    "modalidad_de_contratacion": "VARCHAR",
    "tipo_de_contrato": "VARCHAR",
    "objeto_del_contrato": "VARCHAR",
    "valor_del_contrato": "DOUBLE",
    "fecha_de_firma": "DATE",
    "urlproceso": "VARCHAR",
}

# Un contrato "normal": cada prueba cambia solo lo que le importa
BASE = {
    "ciudad": "Municipio A",
    "nit_entidad": "E1",
    "nombre_entidad": "Entidad de prueba",
    "tipodocproveedor": "NIT",
    "documento_proveedor": "P1",
    "proveedor_adjudicado": "Proveedor 1",
    "modalidad_de_contratacion": "Licitación pública",
    "tipo_de_contrato": "Suministro",
    "objeto_del_contrato": "Compra de prueba",
    "valor_del_contrato": 1_000_000.0,
    "fecha_de_firma": date(2025, 3, 1),
    "urlproceso": "https://ejemplo.org",
}

MILLON = 1_000_000.0


def contrato(**cambios) -> dict:
    return {**BASE, **cambios}


def correr(nombre: str, contratos: list[dict]) -> list[dict]:
    """Crea la tabla silver con los contratos y devuelve el resultado de la consulta."""
    con = duckdb.connect()
    con.execute(f"CREATE TABLE silver ({', '.join(f'{c} {t}' for c, t in COLUMNAS.items())})")
    filas = [
        tuple({"id_contrato": f"C{i}", **c}[col] for col in COLUMNAS)
        for i, c in enumerate(contratos)
    ]
    con.executemany(f"INSERT INTO silver VALUES ({', '.join('?' * len(COLUMNAS))})", filas)
    cursor = con.execute(CONSULTAS[nombre])
    nombres = [d[0] for d in cursor.description]
    return [dict(zip(nombres, f, strict=True)) for f in cursor.fetchall()]


# ---------- Contratos partidos ----------


def umbral_de_la_entidad(cantidad: int = MIN_CONTRATOS_UMBRAL) -> list[dict]:
    """Contratos de mínima cuantía de 1 a N millones, cada uno de un proveedor distinto.

    Con 10 o más, el umbral de la entidad en 2025 queda en el más alto: 10 millones.
    """
    return [
        contrato(
            modalidad_de_contratacion="Mínima cuantía",
            documento_proveedor=f"M{i}",
            valor_del_contrato=(i + 1) * MILLON,
            fecha_de_firma=date(2025, 1, 1) + timedelta(days=30 * i),
        )
        for i in range(cantidad)
    ]


def dos_contratos(dias_entre: int, **cambios) -> list[dict]:
    """Dos contratos de 6 millones del mismo proveedor: juntos (12) pasan el umbral (10)."""
    inicio = date(2025, 5, 1)
    return [
        contrato(
            documento_proveedor="X", valor_del_contrato=6 * MILLON, fecha_de_firma=inicio, **cambios
        ),
        contrato(
            documento_proveedor="X",
            valor_del_contrato=6 * MILLON,
            fecha_de_firma=inicio + timedelta(days=dias_entre),
            **cambios,
        ),
    ]


def test_partidos_detecta_dos_contratos_que_juntos_pasan_el_umbral():
    resultado = correr("contratos_partidos", umbral_de_la_entidad() + dos_contratos(19))

    assert len(resultado) == 1
    fila = resultado[0]
    assert fila["contratos_en_ventana"] == 2
    assert fila["valor_en_ventana"] == 12 * MILLON
    assert fila["umbral"] == 10 * MILLON
    assert fila["veces_el_umbral"] == pytest.approx(1.2)
    assert fila["anio"] == 2025
    assert fila["hasta"] == date(2025, 5, 20)
    assert len(fila["enlaces"]) == 2


def test_partidos_ignora_contratos_separados_mas_de_90_dias():
    resultado = correr("contratos_partidos", umbral_de_la_entidad() + dos_contratos(120))
    assert resultado == []


@pytest.mark.parametrize(
    "cambios",
    [
        {"tipo_de_contrato": "Prestación de servicios"},  # casi nómina
        {"objeto_del_contrato": "Convenio interadministrativo con el hospital"},
        {"objeto_del_contrato": "Contrato inter-administrativo de apoyo"},
    ],
    ids=["prestacion", "interadministrativo", "inter-administrativo"],
)
def test_partidos_ignora_casos_que_no_son_fraccionamiento(cambios):
    resultado = correr("contratos_partidos", umbral_de_la_entidad() + dos_contratos(19, **cambios))
    assert resultado == []


def test_partidos_sin_umbral_confiable_no_marca_nada():
    # Con menos de 10 contratos de mínima cuantía el umbral no es confiable
    pocos = umbral_de_la_entidad(MIN_CONTRATOS_UMBRAL - 1)
    resultado = correr("contratos_partidos", pocos + dos_contratos(19))
    assert resultado == []


# ---------- Contratos inflados ----------


def test_inflados_marca_solo_el_que_triplica_el_promedio_de_su_tipo():
    normales = [contrato(valor_del_contrato=MILLON) for _ in range(9)]
    grande = contrato(valor_del_contrato=20 * MILLON, objeto_del_contrato="El grande")
    resultado = correr("contratos_inflados", [*normales, grande])

    assert [f["objeto_del_contrato"] for f in resultado] == ["El grande"]
    # Promedio del tipo: (9 + 20) / 10 = 2,9 millones
    assert resultado[0]["veces_el_promedio"] == pytest.approx(20 / 2.9)


def test_inflados_compara_cada_contrato_solo_con_su_tipo():
    # 10 millones es poco para obra, pero mucho para suministro
    obras = [contrato(tipo_de_contrato="Obra", valor_del_contrato=100 * MILLON) for _ in range(5)]
    suministros = [contrato(valor_del_contrato=MILLON) for _ in range(9)]
    raro = contrato(valor_del_contrato=10 * MILLON, objeto_del_contrato="Suministro caro")
    resultado = correr("contratos_inflados", [*obras, *suministros, raro])

    assert [f["objeto_del_contrato"] for f in resultado] == ["Suministro caro"]


# ---------- Contratación directa ----------


def test_directa_no_cuenta_prestacion_de_servicios():
    contratos = [
        contrato(modalidad_de_contratacion="Contratación directa", valor_del_contrato=30 * MILLON),
        contrato(valor_del_contrato=70 * MILLON),  # licitación
        contrato(
            modalidad_de_contratacion="Contratación directa",
            tipo_de_contrato="Prestación de servicios",
            valor_del_contrato=1000 * MILLON,
        ),
    ]
    (fila,) = correr("contratacion_directa", contratos)

    assert fila["contratos_directos_sin_prestacion"] == 1
    assert fila["pct_valor_directo"] == pytest.approx(0.3)


def test_directa_sin_contratos_comparables_da_null_y_no_nan():
    # Solo prestación de servicios: 0 / 0. Con NULLIF da NULL (MySQL no acepta NaN)
    solo_prestacion = [contrato(tipo_de_contrato="Prestación de servicios")]
    (fila,) = correr("contratacion_directa", solo_prestacion)

    assert fila["pct_valor_directo"] is None


# ---------- Concentración de proveedores ----------


def test_concentracion_deja_los_10_mas_grandes_por_municipio():
    contratos = [
        contrato(
            proveedor_adjudicado=f"Proveedor {i}",
            documento_proveedor=f"90000000{i:02d}"[-9:],
            valor_del_contrato=(i + 1) * MILLON,
        )
        for i in range(12)
    ]
    resultado = correr("concentracion_proveedores", contratos)

    assert len(resultado) == 10
    primero = resultado[0]
    assert primero["proveedor_adjudicado"] == "Proveedor 11"
    assert primero["puesto"] == 1
    # Total del municipio: 1 + 2 + ... + 12 = 78 millones
    assert primero["participacion"] == pytest.approx(12 / 78)


def test_concentracion_junta_al_proveedor_por_documento_y_no_por_nombre():
    # SECOP escribe el mismo NIT con y sin dígito de verificación y con nombres distintos
    contratos = [
        contrato(proveedor_adjudicado="ACME S.A.S", documento_proveedor="900123456"),
        contrato(proveedor_adjudicado="ACME SAS", documento_proveedor="900.123.456-7"),
        contrato(proveedor_adjudicado="Otro", documento_proveedor="900999999"),
    ]
    resultado = correr("concentracion_proveedores", contratos)

    assert resultado[0]["contratos"] == 2
    assert resultado[0]["participacion"] == pytest.approx(2 / 3)


def test_concentracion_deja_fuera_a_las_entidades_publicas():
    contratos = [
        contrato(documento_proveedor="900000001", valor_del_contrato=10 * MILLON),
        # Interadministrativo: entre entidades, no compite en el mercado
        contrato(
            documento_proveedor="900000002", objeto_del_contrato="Contrato interadministrativo"
        ),
        # Su NIT también contrata en Urabá (aparece como entidad en el silver)
        contrato(documento_proveedor="800000009", nit_entidad="800000009"),
        # Pública de afuera, por nombre
        contrato(proveedor_adjudicado="E.S.E. Hospital de prueba", documento_proveedor="900000003"),
    ]
    resultado = correr("concentracion_proveedores", contratos)

    assert len(resultado) == 1
    assert resultado[0]["participacion"] == 1


def test_concentracion_separa_los_anios():
    contratos = [
        contrato(documento_proveedor="900000001"),
        contrato(documento_proveedor="900000001", fecha_de_firma=date(2024, 5, 1)),
    ]
    assert {f["anio"] for f in correr("concentracion_proveedores", contratos)} == {2024, 2025}


def test_resumen_de_concentracion_calcula_cuotas_y_hhi():
    contratos = [
        contrato(documento_proveedor="900000001", valor_del_contrato=60 * MILLON),
        contrato(documento_proveedor="900000002", valor_del_contrato=30 * MILLON),
        contrato(documento_proveedor="900000003", valor_del_contrato=10 * MILLON),
    ]
    (fila,) = correr("concentracion_por_municipio", contratos)

    assert fila["proveedores"] == 3
    assert fila["cuota_primero"] == pytest.approx(0.6)
    assert fila["cuota_tres_primeros"] == pytest.approx(1.0)
    assert fila["hhi"] == pytest.approx(0.36 + 0.09 + 0.01)
    assert fila["comparable"] is False  # 3 contratos: muy pocos


# ---------- Un solo oferente (procesos) ----------

COLUMNAS_PROCESOS = {
    "ciudad_entidad": "VARCHAR",
    "entidad": "VARCHAR",
    "nit_entidad": "VARCHAR",
    "fecha_de_publicacion_del": "TIMESTAMP",
    "modalidad_de_contratacion": "VARCHAR",
    "tipo_de_contrato": "VARCHAR",
    "nombre_del_procedimiento": "VARCHAR",
    "precio_base": "DOUBLE",
    "valor_total_adjudicacion": "DOUBLE",
    "proveedores_unicos_con": "INTEGER",
    "adjudicado": "VARCHAR",
    "urlproceso": "VARCHAR",
}

PROCESO_BASE = {
    "ciudad_entidad": "Municipio A",
    "entidad": "Entidad de prueba",
    "nit_entidad": "E1",
    "fecha_de_publicacion_del": datetime(2025, 3, 1),
    "modalidad_de_contratacion": "Mínima cuantía",
    "tipo_de_contrato": "Suministro",
    "nombre_del_procedimiento": "Compra de prueba",
    "precio_base": MILLON,
    "valor_total_adjudicacion": MILLON,
    "proveedores_unicos_con": 1,
    "adjudicado": "Si",
    "urlproceso": "https://ejemplo.org",
}


def proceso(**cambios) -> dict:
    return {**PROCESO_BASE, **cambios}


def correr_procesos(procesos: list[dict], consulta: str = "un_solo_oferente") -> list[dict]:
    """Igual que correr(), pero con la tabla "procesos"."""
    con = duckdb.connect()
    columnas = ", ".join(f"{c} {t}" for c, t in COLUMNAS_PROCESOS.items())
    con.execute(f"CREATE TABLE procesos ({columnas})")
    filas = [tuple(p[col] for col in COLUMNAS_PROCESOS) for p in procesos]
    con.executemany(
        f"INSERT INTO procesos VALUES ({', '.join('?' * len(COLUMNAS_PROCESOS))})", filas
    )
    cursor = con.execute(CONSULTAS_PROCESOS[consulta])
    nombres = [d[0] for d in cursor.description]
    return [dict(zip(nombres, f, strict=True)) for f in cursor.fetchall()]


@pytest.mark.parametrize(
    "modalidad",
    [
        "Licitación pública",
        "Licitación pública Obra Publica",
        "Selección abreviada subasta inversa",
        "Selección Abreviada de Menor Cuantía",
        "Seleccion Abreviada Menor Cuantia Sin Manifestacion Interes",
        "Mínima cuantía",
        "Concurso de méritos abierto",
    ],
)
def test_oferente_cuenta_las_modalidades_competitivas(modalidad):
    assert len(correr_procesos([proceso(modalidad_de_contratacion=modalidad)])) == 1


@pytest.mark.parametrize(
    "modalidad",
    [
        "Contratación directa",
        "Contratación Directa (con ofertas)",
        "Contratación régimen especial",
        "Solicitud de información a los Proveedores",
        "Subasta de prueba",
    ],
)
def test_oferente_ignora_las_que_no_son_competencia(modalidad):
    assert correr_procesos([proceso(modalidad_de_contratacion=modalidad)]) == []


def test_oferente_ignora_los_no_adjudicados():
    # Uno abierto todavía puede recibir ofertas
    assert correr_procesos([proceso(adjudicado="No")]) == []


@pytest.mark.parametrize(
    ("oferentes", "esperado"),
    [
        (1, "Un solo oferente"),
        (2, "Varios oferentes"),
        (0, "Dato inconsistente"),  # adjudicado sin oferentes: el dato está mal
        (None, "Dato inconsistente"),
    ],
)
def test_oferente_clasifica_por_proveedores_unicos(oferentes, esperado):
    (fila,) = correr_procesos([proceso(proveedores_unicos_con=oferentes)])
    assert fila["resultado"] == esperado


# ---------- Comparabilidad entre municipios ----------


def grande(**cambios) -> list[dict]:
    """50 contratos de 20 millones: 1.000 millones, justo en los mínimos para comparar."""
    fila = contrato(valor_del_contrato=20 * MILLON, **cambios)
    return [fila] * MIN_CONTRATOS_COMPARABLE


def test_municipio_con_datos_suficientes_es_comparable():
    (fila,) = correr("contratacion_directa", grande())

    assert fila["comparable"] is True


def test_pocos_contratos_no_es_comparable():
    (fila,) = correr("contratacion_directa", grande()[:-1])

    assert fila["comparable"] is False


def test_regimen_especial_dominante_no_es_comparable():
    # Caso Arboletes: todo por régimen especial da 0 % directo, pero no es competencia
    (fila,) = correr(
        "contratacion_directa",
        grande(modalidad_de_contratacion="Contratación régimen especial"),
    )

    assert fila["pct_valor_directo"] == 0
    assert fila["comparable"] is False


def test_directa_por_entidad_separa_cada_entidad():
    contratos = [
        contrato(modalidad_de_contratacion="Contratación directa", valor_del_contrato=40 * MILLON),
        contrato(valor_del_contrato=60 * MILLON),
        contrato(
            nit_entidad="E2",
            nombre_entidad="Hospital de prueba",
            modalidad_de_contratacion="Contratación directa",
            valor_del_contrato=10 * MILLON,
        ),
    ]
    filas = {f["nit_entidad"]: f for f in correr("directa_por_entidad", contratos)}

    assert filas["E1"]["pct_valor_directo"] == pytest.approx(0.4)
    assert filas["E2"]["pct_valor_directo"] == pytest.approx(1.0)
    assert filas["E2"]["entidad"] == "Hospital de prueba"


def test_directa_por_entidad_no_junta_entidades_con_el_mismo_nit():
    # Alcaldía y personería de un municipio comparten NIT en SECOP
    contratos = [
        contrato(nombre_entidad="Municipio de prueba", valor_del_contrato=90 * MILLON),
        contrato(nombre_entidad="Personería de prueba", valor_del_contrato=1 * MILLON),
    ]
    entidades = {f["entidad"] for f in correr("directa_por_entidad", contratos)}

    assert entidades == {"Municipio de prueba", "Personería de prueba"}


# ---------- Un solo oferente por municipio ----------


def test_oferente_por_municipio_cuenta_y_no_mezcla_inconsistentes():
    procesos = [
        proceso(proveedores_unicos_con=1, valor_total_adjudicacion=30 * MILLON),
        proceso(proveedores_unicos_con=3),
        proceso(proveedores_unicos_con=0),  # dato inconsistente: no cuenta
    ]
    (fila,) = correr_procesos(procesos, "oferente_por_municipio")

    assert fila["procesos"] == 2
    assert fila["pct_un_solo"] == pytest.approx(0.5)
    assert fila["valor_un_solo"] == pytest.approx(30 * MILLON)


def test_oferente_por_municipio_con_pocos_procesos_no_es_comparable():
    pocos = [proceso(proveedores_unicos_con=1)] * (MIN_PROCESOS_COMPARABLE - 1)
    (fila,) = correr_procesos(pocos, "oferente_por_municipio")
    assert fila["comparable"] is False

    (fila,) = correr_procesos([*pocos, proceso()], "oferente_por_municipio")
    assert fila["comparable"] is True
