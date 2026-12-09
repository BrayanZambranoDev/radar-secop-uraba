"""Bronze: baja contratos de la API y los guarda tal cual llegan."""

import json
import logging
import time
from datetime import datetime
from pathlib import Path

import requests

from config import (
    BRONZE,
    COLUMNAS,
    ESPERA_REINTENTO_S,
    FILTRO_URABA,
    PAUSA_ENTRE_PETICIONES_S,
    REINTENTOS,
    TAMANO_PAGINA,
    TIMEOUT_S,
    URL,
)

log = logging.getLogger("secop")


def pedir(params: dict) -> list[dict]:
    """Hace una petición a la API con reintentos."""
    for intento in range(1, REINTENTOS + 1):
        respuesta = requests.get(URL, params=params, timeout=TIMEOUT_S)
        if respuesta.status_code == 200:
            return respuesta.json()
        log.warning("Intento %d falló con %d", intento, respuesta.status_code)
        time.sleep(ESPERA_REINTENTO_S)
    respuesta.raise_for_status()
    return []


def armar_filtro(desde: datetime | None) -> str:
    """Filtro completo, o solo lo actualizado desde la última carga.

    Los contratos nuevos llegan de SECOP con ultima_actualizacion vacía, y un vacío
    nunca cumple el >=. Por eso también se piden siempre los que no tienen fecha.
    """
    if desde is None:
        return FILTRO_URABA
    return (
        f"{FILTRO_URABA} AND (ultima_actualizacion >= '{desde:%Y-%m-%dT%H:%M:%S}' "
        "OR ultima_actualizacion IS NULL)"
    )


def extraer(desde: datetime | None = None, base: Path = BRONZE) -> Path | None:
    """Guarda cada página en <base>/<fecha_hora>/. Devuelve la carpeta o None si no hay nada."""
    filtro = armar_filtro(desde)
    total = int(pedir({"$select": "count(*)", "$where": filtro})[0]["count"])
    if total == 0:
        log.info("Bronze: no hay contratos nuevos ni actualizados")
        return None

    carpeta = base / f"{datetime.now():%Y-%m-%d_%H%M%S}"
    carpeta.mkdir(parents=True, exist_ok=True)
    offset, paginas, filas = 0, 0, 0
    while True:
        pagina = pedir(
            {
                "$select": ", ".join(COLUMNAS),
                "$where": filtro,
                "$order": "id_contrato",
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

    tipo = "completa" if desde is None else f"incremental desde {desde}"
    log.info("Bronze (%s): %d filas en %d páginas -> %s", tipo, filas, paginas, carpeta.name)
    if filas != total:
        log.warning("Se trajeron %d y la fuente tiene %d", filas, total)
    return carpeta
