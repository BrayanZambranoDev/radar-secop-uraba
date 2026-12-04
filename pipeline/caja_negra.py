"""Indicador "plata en caja negra" (docs/alertas_banderas_rojas.md, sección 9).

Paso 1 (esta clase): contratos interadministrativos de las alcaldías de Urabá,
con proveedor NIT, clasificados por tipo de entidad que recibe la plata.
Paso 2 (caja negra 2): buscar cada NIT como contratante en el SECOP nacional.
"""

import polars as pl

from config import SILVER

PATRON_OBJETO = r"(?i)interadministrativ|mandato"

# Tipos: a = empresa de desarrollo, b = asociación de municipios (entran al indicador);
# c = hospital, instituto u otra entidad pública (transferencia normal),
# d = privado (revisar a mano),
# e = resguardo o cabildo indígena (asignación especial del SGP, por ley).
# Orden: la primera que coincida gana. Privados antes que "desarrollo",
# porque hay S.A.S. y fundaciones con esa palabra en el nombre.
REGLAS_NOMBRE = [
    ("e", r"(?i)resguardo|cabildo"),
    ("d", r"(?i)S\.?A\.?S\b|fundaci[oó]n|corporaci[oó]n"),
    ("a", r"(?i)desarrollo|h[aá]bitat|\bEDU"),
    ("b", r"(?i)asociaci[oó]n de municipios"),
    ("c", r"(?i)\bE\.?S\.?E\b|hospital|instituto"),
]

# Siglas que el nombre no delata. Se llenan revisando cada caso (NIT -> tipo).
TIPO_POR_NIT: dict[str, str] = {
    "901457658": "b",  # ASOURANOR
    "901415647": "b",  # ASOMUDACAR
    "901066064": "c",  # EMPAPA, servicios públicos Apartadó (revisar: 35 mil millones)
    "811022269": "c",  # empresa de servicio público domiciliario
    "900072303": "c",  # EPM
    "811012208": "c",  # Enviaseo E.S.P.
    "890980040": "c",  # Universidad de Antioquia
    "811032187": "c",  # VIVA, Empresa de Vivienda de Antioquia
    "890983814": "c",  # alcaldía San Pedro de Urabá
    "800020665": "c",  # municipio Vigía del Fuerte
    "890980095": "c",  # alcaldía Apartadó
    "890983944": "c",  # bomberos Turbo
}

ENTRAN = ("a", "b")


def clasificar(nombre: pl.Expr) -> pl.Expr:
    """Primera regla que coincida con el nombre; si ninguna, 'sin_tipo'."""
    expr = pl.lit("sin_tipo")
    for tipo, patron in reversed(REGLAS_NOMBRE):
        expr = pl.when(nombre.str.contains(patron)).then(pl.lit(tipo)).otherwise(expr)
    return expr


def nit_sin_dv(documento: pl.Expr) -> pl.Expr:
    """NIT de 9 dígitos: quita puntos y guiones, y el dígito de verificación si viene pegado.

    El mismo proveedor aparece como 901457658 y 9014576586; sin esto se parte en dos
    y en el paso 2 no se encuentra como nit_entidad (que va sin dígito de verificación).
    """
    solo_digitos = documento.str.replace_all(r"\D", "")
    return (
        pl.when(solo_digitos.str.len_chars() == 10)
        .then(solo_digitos.str.slice(0, 9))
        .otherwise(solo_digitos)
    )


def candidatos() -> pl.DataFrame:
    """Contratos interadministrativos con NIT, con el tipo de quien recibe la plata."""
    contratos = pl.read_parquet(SILVER)
    filtrados = contratos.filter(
        pl.col("objeto_del_contrato").str.contains(PATRON_OBJETO)
        & (pl.col("tipodocproveedor") == "NIT")
    ).with_columns(nit=nit_sin_dv(pl.col("documento_proveedor")))
    por_nombre = clasificar(pl.col("proveedor_adjudicado"))
    por_nit = pl.col("nit").replace_strict(TIPO_POR_NIT, default=None)
    # Lo que no es público conocido queda como privado (d): se revisa a mano.
    tipo = pl.coalesce(por_nit, por_nombre).replace("sin_tipo", "d")
    return filtrados.with_columns(tipo=tipo)


def nits_para_paso_2(datos: pl.DataFrame) -> pl.DataFrame:
    """Proveedores a y b: los que el paso 2 busca como contratantes."""
    return resumen_por_proveedor(datos.filter(pl.col("tipo").is_in(ENTRAN)))


def resumen_por_proveedor(datos: pl.DataFrame) -> pl.DataFrame:
    """Un renglón por NIT (sin dígito de verificación): nombre, tipo, contratos y millones."""
    return (
        datos.group_by("nit")
        .agg(
            proveedor=pl.col("proveedor_adjudicado").first(),
            tipo=pl.col("tipo").first(),
            contratos=pl.len(),
            millones=(pl.col("valor_del_contrato").sum() / 1e6).round(0),
        )
        .sort("millones", descending=True)
    )


if __name__ == "__main__":
    datos = candidatos()
    print(
        datos.group_by("tipo").agg(
            contratos=pl.len(), millones=(pl.col("valor_del_contrato").sum() / 1e6).round(0)
        )
    )
    with pl.Config(tbl_rows=60, fmt_str_lengths=55):
        print(nits_para_paso_2(datos))
