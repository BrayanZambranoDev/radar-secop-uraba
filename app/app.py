"""Página del Radar SECOP Urabá (Streamlit). Solo lee las tablas gold del pipeline.

Correr desde la raíz del proyecto:  streamlit run app/app.py
"""

from datetime import datetime
from pathlib import Path

import altair as alt
import duckdb
import polars as pl
import streamlit as st

GOLD = Path(__file__).resolve().parent.parent / "datos" / "gold"
TODOS = "Todos los municipios"
FUENTE = (
    "Fuente: SECOP II, Contratos Electrónicos (datos.gov.co, conjunto jbjy-vk9h), "
    "licencia CC BY-SA 4.0. Cálculos propios."
)
FUENTE_PROCESOS = (
    "Fuente: SECOP II, Procesos de Contratación (datos.gov.co, conjunto p6dx-8zbt), "
    "licencia CC BY-SA 4.0. Cálculos propios."
)


@st.cache_data
def leer(tabla: str) -> pl.DataFrame:
    """Lee una tabla gold; la caché evita volver a leer el archivo en cada clic."""
    return duckdb.sql(f"select * from '{GOLD / tabla}.parquet'").pl()


def pesos(valor: float) -> str:
    """Formato colombiano corto: 1234567890 -> '$1,2 mil millones'."""
    if valor >= 1e9:
        texto, unidad = f"{valor / 1e9:,.1f}", "mil millones"
    else:
        texto, unidad = f"{valor / 1e6:,.0f}", "millones"
    return "$" + texto.replace(",", "_").replace(".", ",").replace("_", ".") + " " + unidad


def porcentaje(valor: float | None) -> str:
    return "sin dato" if valor is None else f"{valor * 100:.1f} %".replace(".", ",")


# ---------- Datos ----------
directa = leer("contratacion_directa")
partidos = leer("contratos_partidos")
oferentes = leer("un_solo_oferente")
corte = datetime.fromtimestamp((GOLD / "contratacion_directa.parquet").stat().st_mtime)

st.set_page_config(page_title="Radar SECOP Urabá", layout="wide")
st.title("Radar SECOP Urabá")
st.caption(
    "Contratación pública de los 11 municipios de Urabá con alertas de riesgo. "
    "Una alerta no es una acusación: indica un caso que vale la pena revisar."
)

municipios = sorted(directa["ciudad"].unique().to_list())
elegido = st.selectbox("Municipio", [TODOS, *municipios])

if elegido != TODOS:
    directa = directa.filter(pl.col("ciudad") == elegido)
    partidos = partidos.filter(pl.col("ciudad") == elegido)
    oferentes = oferentes.filter(pl.col("ciudad") == elegido)

# Los de "Dato inconsistente" (adjudicados con 0 oferentes) no entran al porcentaje.
validos = oferentes.filter(pl.col("resultado") != "Dato inconsistente")
solos = oferentes.filter(pl.col("resultado") == "Un solo oferente")

# % de directa por año: se suman los valores y luego se divide (no se promedian porcentajes).
por_anio = (
    directa.group_by("anio")
    .agg(
        pl.col("valor_directo_sin_prestacion").sum(),
        pl.col("valor_sin_prestacion").sum(),
    )
    .with_columns(
        (pl.col("valor_directo_sin_prestacion") / pl.col("valor_sin_prestacion")).alias("pct")
    )
    .sort("anio")
)
ultimo = por_anio.row(-1, named=True)
anterior = por_anio.row(-2, named=True) if por_anio.height > 1 else None

# ---------- Cifras clave ----------
c1, c2, c3, c4 = st.columns(4)
c1.metric(
    "Valor contratado",
    pesos(directa["valor_total"].sum()),
    help="Suma del valor de todos los contratos publicados en SECOP II.",
)
c1.caption(f"{directa['contratos'].sum():,} contratos".replace(",", "."))

delta = None
if anterior and ultimo["pct"] is not None and anterior["pct"] is not None:
    puntos = (ultimo["pct"] - anterior["pct"]) * 100
    delta = f"{puntos:+.1f} puntos frente a {anterior['anio']}".replace(".", ",")
c2.metric(
    f"Contratación directa en {ultimo['anio']}",
    porcentaje(ultimo["pct"]),
    delta=delta,
    delta_color="inverse",  # subir la directa no es bueno: se pinta en rojo
    help="Parte del valor contratado sin concurso, sin contar prestación de servicios.",
)

c3.metric(
    "Posibles contratos partidos",
    len(partidos),
    help=(
        "Grupos de contratos con la misma entidad y proveedor en 90 días que, sumados, "
        "superan el tope de mínima cuantía. Pueden tener explicación."
    ),
)

c4.metric(
    "Procesos con un solo oferente",
    porcentaje(solos.height / validos.height if validos.height else None),
    help=(
        "Procesos competitivos (licitación, subasta inversa, menor y mínima cuantía, "
        "concurso de méritos) ya adjudicados en los que se presentó un solo proveedor."
    ),
)
c4.caption(f"{solos.height:,} de {validos.height:,} procesos".replace(",", "."))

# ---------- Gráfico ----------
st.subheader("Contratación directa por año")
grafico = (
    alt.Chart(por_anio.to_pandas())
    .mark_line(point=alt.OverlayMarkDef(size=60), strokeWidth=2)
    .encode(
        x=alt.X("anio:O", title=None),
        y=alt.Y("pct:Q", title="% del valor", axis=alt.Axis(format="%")),
        tooltip=[
            alt.Tooltip("anio:O", title="Año"),
            alt.Tooltip("pct:Q", title="Directa", format=".1%"),
        ],
    )
)
st.altair_chart(grafico, width="stretch")
st.caption(f"{FUENTE} El último año va hasta la fecha de corte.")

# ---------- Tabla de alertas ----------
st.subheader("Posibles contratos partidos")
if partidos.is_empty():
    st.write("No hay casos para este municipio.")
else:
    # Sin el nombre del proveedor: puede ser una persona natural.
    tabla = partidos.select(
        pl.col("ciudad").alias("Municipio"),
        pl.col("nombre_entidad").alias("Entidad"),
        pl.col("desde").dt.date().alias("Desde"),
        pl.col("contratos_en_ventana").alias("Contratos"),
        pl.col("valor_en_ventana").alias("Valor"),
        pl.col("veces_el_umbral").alias("Veces el tope"),
        pl.col("objeto_del_contrato").alias("Objeto"),
        pl.col("urlproceso").alias("Proceso"),
    ).sort("Veces el tope", descending=True)
    st.dataframe(
        tabla,
        hide_index=True,
        width="stretch",
        column_config={
            "Valor": st.column_config.NumberColumn(format="$%,.0f"),
            "Veces el tope": st.column_config.NumberColumn(format="%.1f"),
            "Proceso": st.column_config.LinkColumn(display_text="Ver en SECOP"),
        },
    )

# ---------- Un solo oferente ----------
st.subheader("Procesos competitivos con un solo oferente")
if solos.is_empty():
    st.write("No hay casos para este municipio.")
else:
    tabla = solos.select(
        pl.col("ciudad").alias("Municipio"),
        pl.col("entidad").alias("Entidad"),
        pl.col("anio").alias("Año"),
        pl.col("modalidad_de_contratacion").alias("Modalidad"),
        pl.col("valor_total_adjudicacion").alias("Valor adjudicado"),
        pl.col("nombre_del_procedimiento").alias("Proceso"),
        pl.col("urlproceso").alias("Enlace"),
    ).sort("Valor adjudicado", descending=True)
    st.dataframe(
        tabla,
        hide_index=True,
        width="stretch",
        column_config={
            "Año": st.column_config.NumberColumn(format="%d"),
            "Valor adjudicado": st.column_config.NumberColumn(format="$%,.0f"),
            "Enlace": st.column_config.LinkColumn(display_text="Ver en SECOP"),
        },
    )
inconsistentes = oferentes.height - validos.height
st.caption(
    f"{FUENTE_PROCESOS} Se excluyen {inconsistentes} procesos adjudicados que reportan "
    "0 oferentes (dato inconsistente en la fuente)."
)

st.divider()
st.caption(f"{FUENTE} Datos con corte al {corte:%d/%m/%Y}.")
