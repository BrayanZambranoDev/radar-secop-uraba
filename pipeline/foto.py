"""Foto semanal: copia completa de Urabá para ver qué cambia en el SECOP.

El pipeline diario es incremental y no ve los contratos borrados ni las
ediciones que no mueven `ultima_actualizacion`. Esta foto sí, porque compara
todo contra la semana anterior.
"""

import logging
import shutil
import sys
from datetime import date, datetime, timedelta
from pathlib import Path

import polars as pl

from config import FOTOS, LOG, configurar_log
from extraer import extraer
from notificar import notificar
from transformar import leer_bronze, limpiar

log = logging.getLogger("secop")

CAMBIOS = FOTOS / "cambios"
LLAVE = "id_contrato"
# Si la foto nueva trae menos del 95 % de las filas de la anterior, falló la descarga.
MINIMO_FILAS = 0.95
# Decreto 1082 de 2015: se publica en el SECOP dentro de los 3 días siguientes a la firma.
DIAS_PARA_PUBLICAR = 3
# Cambia cada vez que tocan el contrato; sola no dice qué cambió.
NO_COMPARAR = {"ultima_actualizacion"}


def tomar_foto() -> Path:
    """Baja todo Urabá y lo guarda como fotos/AAAA-MM-DD.parquet."""
    temporal = extraer(desde=None, base=FOTOS / "_descarga")
    if temporal is None:
        raise RuntimeError("La API no devolvió contratos para la foto")
    foto = limpiar(leer_bronze(temporal)).collect()
    destino = FOTOS / f"{date.today():%Y-%m-%d}.parquet"
    foto.write_parquet(destino)
    shutil.rmtree(temporal.parent)  # los JSON ya quedaron en el parquet
    repetidos = foto.height - foto[LLAVE].n_unique()
    log.info("Foto: %d contratos (%d id repetidos) -> %s", foto.height, repetidos, destino.name)
    return destino


def comparar(anterior: Path, actual: Path) -> pl.DataFrame | None:
    """Una fila por cambio: borrado, nuevo, publicado tarde o columna editada."""
    viejo = pl.read_parquet(anterior).unique(LLAVE, keep="first")
    nuevo = pl.read_parquet(actual).unique(LLAVE, keep="first")
    if nuevo.height < viejo.height * MINIMO_FILAS:
        log.warning(
            "Foto %s trae %d filas y la anterior %d: no se compara (¿falló la descarga?)",
            actual.stem,
            nuevo.height,
            viejo.height,
        )
        return None

    # Lo que aparece ahora se publicó después de la foto anterior.
    limite = datetime.combine(date.fromisoformat(anterior.stem), datetime.min.time())
    limite -= timedelta(days=DIAS_PARA_PUBLICAR)
    vacio = pl.lit(None, pl.Utf8)

    borrados = viejo.join(nuevo, on=LLAVE, how="anti").select(
        LLAVE,
        pl.lit("borrado").alias("cambio"),
        vacio.alias("columna"),
        vacio.alias("antes"),
        vacio.alias("despues"),
    )
    nuevos = nuevo.join(viejo, on=LLAVE, how="anti").select(
        LLAVE,
        pl.when(pl.col("fecha_de_firma") < limite)
        .then(pl.lit("publicado_tarde"))
        .otherwise(pl.lit("nuevo"))
        .alias("cambio"),
        vacio.alias("columna"),
        vacio.alias("antes"),
        pl.col("fecha_de_firma").cast(pl.Utf8).alias("despues"),
    )

    pares = viejo.join(nuevo, on=LLAVE, how="inner", suffix="_nuevo")
    columnas = [c for c in viejo.columns if c != LLAVE and c not in NO_COMPARAR]
    editados = [
        pares.filter(pl.col(c).ne_missing(pl.col(f"{c}_nuevo"))).select(
            LLAVE,
            pl.lit("editado").alias("cambio"),
            pl.lit(c).alias("columna"),
            pl.col(c).cast(pl.Utf8).alias("antes"),
            pl.col(f"{c}_nuevo").cast(pl.Utf8).alias("despues"),
        )
        for c in columnas
    ]

    cambios = pl.concat([borrados, nuevos, *editados]).with_columns(
        pl.lit(anterior.stem).alias("foto_anterior"),
        pl.lit(actual.stem).alias("foto_actual"),
    )
    CAMBIOS.mkdir(parents=True, exist_ok=True)
    cambios.write_parquet(CAMBIOS / f"{actual.stem}.parquet")
    resumen = cambios.group_by("cambio").len().sort("cambio").rows()
    log.info("Cambios %s vs %s: %s", anterior.stem, actual.stem, resumen)
    return cambios


def main() -> None:
    """Toma la foto de hoy y la compara con la anterior, si existe."""
    configurar_log()
    log.info("===== Foto semanal =====")
    try:
        actual = tomar_foto()
        fotos = sorted(FOTOS.glob("*.parquet"))
        if len(fotos) >= 2:
            comparar(fotos[-2], actual)
        else:
            log.info("Primera foto: la comparación empieza la próxima semana")
    except Exception as error:
        log.exception("La foto semanal falló")
        notificar("Radar SECOP: falló la foto semanal", f"{error}. Revisa {LOG.name}")
        sys.exit(1)


if __name__ == "__main__":
    main()
