"""Silver: limpia el bronze con Polars y lo une con lo que ya había."""

import json
import logging
from datetime import datetime
from pathlib import Path

import polars as pl

from config import COLUMNAS, COLUMNAS_FECHA, COLUMNAS_NUMERO, FORMATO_FECHA_API, SILVER

log = logging.getLogger("secop")


def leer_bronze(carpeta: Path) -> pl.DataFrame:
    """Lee las páginas JSON. Todo entra como texto; los tipos se ponen después."""
    filas = []
    for archivo in sorted(carpeta.glob("pagina_*.json")):
        filas.extend(json.loads(archivo.read_text(encoding="utf-8")))
    for fila in filas:
        # urlproceso llega como {"url": "..."}; se deja solo el texto
        fila["urlproceso"] = (fila.get("urlproceso") or {}).get("url")
    return pl.from_dicts(filas, schema={c: pl.Utf8 for c in COLUMNAS})


def limpiar(df: pl.DataFrame) -> pl.LazyFrame:
    """Convierte números y fechas. Lo que no se pueda convertir queda nulo."""
    return df.lazy().with_columns(
        pl.col(COLUMNAS_NUMERO).cast(pl.Float64, strict=False),
        pl.col(COLUMNAS_FECHA).str.to_datetime(FORMATO_FECHA_API, strict=False),
    )


def ultima_actualizacion() -> datetime | None:
    """La fecha de actualización más reciente del silver, o None si no existe."""
    if not SILVER.exists():
        return None
    return pl.scan_parquet(SILVER).select(pl.max("ultima_actualizacion")).collect().item()


def transformar(carpeta: Path) -> None:
    """Une lo nuevo con el silver y deja una sola versión por contrato."""
    nuevos = limpiar(leer_bronze(carpeta))
    partes = [pl.scan_parquet(SILVER), nuevos] if SILVER.exists() else [nuevos]

    silver = (
        pl.concat(partes, how="diagonal_relaxed")
        # maintain_order: entre dos versiones sin fecha gana la que llegó después (la nueva).
        .sort("ultima_actualizacion", nulls_last=False, maintain_order=True)
        .unique(subset="id_contrato", keep="last", maintain_order=True)
        .collect()
    )

    SILVER.parent.mkdir(parents=True, exist_ok=True)
    silver.write_parquet(SILVER)
    log.info("Silver: %d contratos", silver.height)
