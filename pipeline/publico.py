"""Gold para la web pública: sin nombres de personas naturales.

Un proveedor es empresa si viene con NIT de 9 dígitos que empieza por 8 o 9
(así son los NIT de personas jurídicas en Colombia). Todo lo demás es persona
natural: cédula, pasaporte, o NIT que en realidad es la cédula de la persona.
Su nombre se reemplaza; la fila y las cifras se quedan.
"""

import polars as pl

from caja_negra import nit_sin_dv
from config import GOLD, SILVER

ETIQUETA = "Persona natural"
PATRON_NIT_EMPRESA = r"^[89]\d{8}$"


def es_empresa(tipodoc: pl.Expr, documento: pl.Expr) -> pl.Expr:
    return (tipodoc == "NIT") & nit_sin_dv(documento).str.contains(PATRON_NIT_EMPRESA)


def nombres_de_personas(silver: pl.DataFrame) -> pl.Series:
    """Nombres de proveedor que aparecen como persona natural y nunca con NIT de empresa.

    Si un nombre también aparece con NIT de empresa, el registro como persona es un
    error de digitación en SECOP (pasa, por ejemplo, con una alcaldía registrada una
    vez con "Cédula de Ciudadanía"), así que se trata como empresa.
    """
    empresa = es_empresa(pl.col("tipodocproveedor"), pl.col("documento_proveedor"))
    nombre = pl.col("proveedor_adjudicado")
    empresas = silver.filter(empresa).get_column("proveedor_adjudicado").unique()
    return (
        silver.filter(~empresa & ~nombre.is_in(empresas.implode()))
        .get_column("proveedor_adjudicado")
        .unique()
    )


def enmascarar(tabla: pl.DataFrame, personas: pl.Series) -> pl.DataFrame:
    """Cambia el nombre de las personas naturales por ETIQUETA."""
    if "proveedor_adjudicado" not in tabla.columns:
        return tabla
    nombre = pl.col("proveedor_adjudicado")
    return tabla.with_columns(
        pl.when(nombre.is_in(personas.implode()))
        .then(pl.lit(ETIQUETA))
        .otherwise(nombre)
        .alias("proveedor_adjudicado")
    )


def gold_publico(nombre: str) -> pl.DataFrame:
    """Lee una tabla gold y la deja lista para publicar."""
    personas = nombres_de_personas(
        pl.read_parquet(
            SILVER, columns=["tipodocproveedor", "documento_proveedor", "proveedor_adjudicado"]
        )
    )
    return enmascarar(pl.read_parquet(GOLD / f"{nombre}.parquet"), personas)
