"""Orquesta el pipeline: bronze -> silver -> gold."""

import sys

from cargar_gold import cargar_gold
from config import LOG, configurar_log
from extraer import extraer
from facturas import extraer_facturas, transformar_facturas
from notificar import notificar
from transformar import transformar, ultima_actualizacion


def main() -> None:
    """Carga completa la primera vez; después solo lo nuevo o actualizado."""
    log = configurar_log()
    log.info("===== Inicio =====")
    try:
        carpeta = extraer(desde=ultima_actualizacion())
        if carpeta is not None:
            transformar(carpeta)
            cargar_gold()
        transformar_facturas(extraer_facturas())
    except Exception as error:
        log.exception("El pipeline falló")
        notificar("Radar SECOP: falló el pipeline", f"{error}. Revisa {LOG.name}")
        sys.exit(1)
    log.info("===== Fin =====")


if __name__ == "__main__":
    main()
