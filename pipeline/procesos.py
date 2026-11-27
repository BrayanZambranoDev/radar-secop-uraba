"""Procesos de SECOP II: bronze (JSON tal cual) y silver (una fila por proceso).

De aquí sale cuántos oferentes tuvo cada proceso, para la alerta "un solo oferente".
Se baja completo en cada corrida: son unas 38 mil filas y las fases cambian.
"""

import json
import logging
import time
from datetime import datetime
from pathlib import Path

import polars as pl
import requests

from config import (
    BRONZE_PROCESOS,
    COLUMNAS_FECHA_PROCESOS,
    COLUMNAS_NUMERO_PROCESOS,
    COLUMNAS_PROCESOS,
    ESPERA_REINTENTO_S,
    FILTRO_PROCESOS,
    FORMATO_FECHA_API,
    LLAVE_PROCESO,
    PAUSA_ENTRE_PETICIONES_S,
    REINTENTOS,
    SILVER_PROCESOS,
    TAMANO_PAGINA,
    TIMEOUT_S,
    URL_PROCESOS,
)

log = logging.getLogger("secop")


def pedir_procesos(params: dict) -> list[dict]:
    """Una petición a la API de procesos, con reintentos."""
    for intento in range(1, REINTENTOS + 1):
        respuesta = requests.get(URL_PROCESOS, params=params, timeout=TIMEOUT_S)
        if respuesta.status_code == 200:
            return respuesta.json()
        log.warning("Procesos: intento %d falló con %d", intento, respuesta.status_code)
        time.sleep(ESPERA_REINTENTO_S)
    respuesta.raise_for_status()
    return []


def extraer_procesos() -> Path:
    """Guarda cada página en bronze_procesos/<fecha_hora>/ y devuelve la carpeta."""
    total = int(pedir_procesos({"$select": "count(*)", "$where": FILTRO_PROCESOS})[0]["count"])
    carpeta = BRONZE_PROCESOS / f"{datetime.now():%Y-%m-%d_%H%M%S}"
    carpeta.mkdir(parents=True, exist_ok=True)

    offset, paginas, filas = 0, 0, 0
    while True:
        pagina = pedir_procesos(
            {
                "$select": ", ".join(COLUMNAS_PROCESOS),
                "$where": FILTRO_PROCESOS,
                "$order": "id_del_proceso",
                "$limit": TAMANO_PAGINA,
                "$offset": offset,
            }
        )
        paginas += 1
        destino = carpeta / f"pagina_{paginas:04d}.json"
        destino.write_text(json.dumps(pagina, ensure_ascii=False), encoding="utf-8")
        filas += len(pagina)
        if len(pagina) < TAMANO_PAGINA:
            break
        offset += TAMANO_PAGINA
        time.sleep(PAUSA_ENTRE_PETICIONES_S)  # bajar despacio, sin saturar la API

    log.info("Bronze procesos: %d filas en %d páginas -> %s", filas, paginas, carpeta.name)
    if filas != total:
        log.warning("Procesos: se trajeron %d y la fuente tiene %d", filas, total)
    return carpeta


def leer_bronze_procesos(carpeta: Path) -> pl.DataFrame:
    """Junta las páginas. urlproceso llega como {"url": ...}: se deja solo el texto."""
    filas: list[dict] = []
    for archivo in sorted(carpeta.glob("pagina_*.json")):
        filas.extend(json.loads(archivo.read_text(encoding="utf-8")))
    for fila in filas:
        url = fila.get("urlproceso")
        fila["urlproceso"] = url.get("url") if isinstance(url, dict) else url
    esquema = dict.fromkeys(COLUMNAS_PROCESOS, pl.String)
    return pl.DataFrame(filas, schema=esquema)


def limpiar_procesos(df: pl.DataFrame) -> pl.DataFrame:
    """Tipos correctos y una sola fila por proceso: la de la fase publicada más reciente."""
    return (
        df.with_columns(
            pl.col(COLUMNAS_NUMERO_PROCESOS).cast(pl.Float64, strict=False),
            pl.col(COLUMNAS_FECHA_PROCESOS).str.to_datetime(FORMATO_FECHA_API, strict=False),
        )
        .sort("fecha_de_ultima_publicaci", nulls_last=False)
        .unique(subset=LLAVE_PROCESO, keep="last", maintain_order=True)
    )


def transformar_procesos(carpeta: Path) -> None:
    """Bronze -> silver de procesos."""
    bronze = leer_bronze_procesos(carpeta)
    silver = limpiar_procesos(bronze)
    SILVER_PROCESOS.parent.mkdir(parents=True, exist_ok=True)
    silver.write_parquet(SILVER_PROCESOS)
    log.info(
        "Silver procesos: %d filas del bronze -> %d procesos (una fila por proceso)",
        bronze.height,
        silver.height,
    )
