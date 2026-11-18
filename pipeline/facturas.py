"""Facturas del PAE: bronze (JSON tal cual) y silver (parquet limpio)."""

import json
import logging
import time
from datetime import datetime

import polars as pl
import requests

from config import (
    BRONZE_FACTURAS,
    COLUMNAS_FACTURAS,
    COLUMNAS_FECHA_FACTURAS,
    COLUMNAS_NUMERO_FACTURAS,
    CONTRATOS_POR_PETICION,
    ESPERA_REINTENTO_S,
    FORMATO_FECHA_FACTURAS,
    LLAVE_FACTURA,
    PATRON_PAE,
    PAUSA_ENTRE_PETICIONES_S,
    REINTENTOS,
    SILVER,
    SILVER_FACTURAS,
    TIMEOUT_S,
    URL_FACTURAS,
)

log = logging.getLogger("secop")


def contratos_pae() -> list[str]:
    """IDs de los contratos del PAE que ya están en el silver de contratos."""
    return (
        pl.scan_parquet(SILVER)
        .filter(pl.col("objeto_del_contrato").str.to_lowercase().str.contains(PATRON_PAE))
        .select("id_contrato")
        .collect()
        .to_series()
        .to_list()
    )


def pedir_facturas(ids: list[str]) -> list[dict]:
    """Pide las facturas de un grupo de contratos, con reintentos."""
    lista = ", ".join(f"'{i}'" for i in ids)
    params = {
        "$select": ", ".join(COLUMNAS_FACTURAS),
        "$where": f"id_contrato in ({lista})",
        "$limit": 50000,
    }
    for intento in range(1, REINTENTOS + 1):
        respuesta = requests.get(URL_FACTURAS, params=params, timeout=TIMEOUT_S)
        if respuesta.status_code == 200:
            return respuesta.json()
        log.warning("Facturas: intento %d falló con %d", intento, respuesta.status_code)
        time.sleep(ESPERA_REINTENTO_S)
    respuesta.raise_for_status()
    return []


def extraer_facturas() -> pl.DataFrame:
    """Baja todas las facturas del PAE por grupos y guarda cada grupo en bronze."""
    ids = contratos_pae()
    carpeta = BRONZE_FACTURAS / f"{datetime.now():%Y-%m-%d_%H%M%S}"
    carpeta.mkdir(parents=True, exist_ok=True)

    filas: list[dict] = []
    for n, inicio in enumerate(range(0, len(ids), CONTRATOS_POR_PETICION), start=1):
        grupo = pedir_facturas(ids[inicio : inicio + CONTRATOS_POR_PETICION])
        destino = carpeta / f"grupo_{n:03d}.json"
        destino.write_text(json.dumps(grupo, ensure_ascii=False), encoding="utf-8")
        filas.extend(grupo)
        time.sleep(PAUSA_ENTRE_PETICIONES_S)

    log.info("Bronze facturas: %d facturas de %d contratos PAE", len(filas), len(ids))
    return pl.from_dicts(filas, schema={c: pl.Utf8 for c in COLUMNAS_FACTURAS})


def transformar_facturas(df: pl.DataFrame) -> None:
    """Pone tipos y saca el número de la factura. Reemplaza el silver completo."""
    silver = (
        df.lazy()
        .with_columns(
            pl.col(COLUMNAS_NUMERO_FACTURAS).cast(pl.Float64, strict=False),
            pl.col(COLUMNAS_FECHA_FACTURAS).str.to_datetime(FORMATO_FECHA_FACTURAS, strict=False),
            pl.col("numero_de_factura")
            .str.extract(r"(\d+)\s*$")
            .cast(pl.Int64, strict=False)
            .alias("consecutivo"),
        )
        .unique(subset=LLAVE_FACTURA, keep="last", maintain_order=True)
        .sort("id_contrato", "fecha_factura")
        .collect()
    )
    SILVER_FACTURAS.parent.mkdir(parents=True, exist_ok=True)
    silver.write_parquet(SILVER_FACTURAS)
    log.info("Silver facturas: %d facturas", silver.height)
