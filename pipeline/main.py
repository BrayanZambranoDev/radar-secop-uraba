"""Orquesta el pipeline: bronze -> silver -> gold -> MySQL (contratos, facturas y procesos)."""

import argparse
import logging
import sys

from cargar_gold import cargar_gold, cargar_gold_procesos
from cargar_mysql import cargar_mysql
from config import LOG, configurar_log
from extraer import extraer
from facturas import extraer_facturas, transformar_facturas
from notificar import notificar
from procesos import extraer_procesos, transformar_procesos
from transformar import transformar, ultima_actualizacion


def copiar_a_mysql(log: logging.Logger) -> None:
    """MySQL es extra: si falla (p. ej. Docker cerrado) avisa, pero el gold ya quedó guardado.

    Corre siempre, no solo con datos nuevos: así se pone al día solo si un día falló.
    """
    try:
        cargar_mysql()
    except Exception as error:
        log.warning("MySQL no se actualizó (el gold sí): %s", error)
        notificar("Radar SECOP: MySQL sin actualizar", "¿Docker está abierto? El gold sí quedó.")


def main(con_mysql: bool = True) -> None:
    """Carga completa la primera vez; después solo lo nuevo o actualizado.

    En GitHub Actions corre sin MySQL (no hay base allá): solo hasta el gold,
    que es lo que usa la web.
    """
    log = configurar_log()
    log.info("===== Inicio =====")
    try:
        carpeta = extraer(desde=ultima_actualizacion())
        if carpeta is not None:
            transformar(carpeta)
            cargar_gold()
        transformar_facturas(extraer_facturas())
        transformar_procesos(extraer_procesos())
        cargar_gold_procesos()
        if con_mysql:
            copiar_a_mysql(log)
    except Exception as error:
        log.exception("El pipeline falló")
        notificar("Radar SECOP: falló el pipeline", f"{error}. Revisa {LOG.name}")
        sys.exit(1)
    log.info("===== Fin =====")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Pipeline del radar SECOP Urabá")
    parser.add_argument("--sin-mysql", action="store_true", help="no copiar el gold a MySQL")
    main(con_mysql=not parser.parse_args().sin_mysql)
