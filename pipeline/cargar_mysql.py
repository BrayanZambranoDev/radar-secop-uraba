"""Copia las tablas gold a MySQL para consultarlas con SQL desde cualquier herramienta."""

import logging
import os

import duckdb

from config import GOLD, MYSQL_BASE, MYSQL_HOST_POR_DEFECTO, MYSQL_PUERTO, MYSQL_USUARIO, leer_env

log = logging.getLogger("secop")


def _texto_sql(valor: str) -> str:
    """Escapa comillas simples para meter un valor dentro de SQL."""
    return "'" + valor.replace("'", "''") + "'"


def _columnas_para_mysql(con: duckdb.DuckDBPyConnection, origen: str) -> str:
    """Lista de columnas para el SELECT. MySQL no tiene listas: esas se vuelven texto con " | "."""
    partes = []
    descripcion = con.execute(f"DESCRIBE SELECT * FROM read_parquet({origen})").fetchall()
    for nombre, tipo, *_ in descripcion:
        columna = '"' + nombre.replace('"', '""') + '"'
        if tipo.endswith("[]"):
            partes.append(f"array_to_string({columna}, ' | ') AS {columna}")
        else:
            partes.append(columna)
    return ", ".join(partes)


def cargar_mysql() -> None:
    """Reemplaza cada tabla gold en MySQL (el gold se recalcula completo, no se agrega)."""
    leer_env()
    host = os.environ.get("MYSQL_HOST", MYSQL_HOST_POR_DEFECTO)
    clave = os.environ["MYSQL_PASSWORD"]
    con = duckdb.connect()
    con.execute("INSTALL mysql")
    con.execute("LOAD mysql")
    # La clave va en un secreto de DuckDB: no queda en el texto de la conexión ni en el log.
    con.execute(f"""
        CREATE SECRET radar (
            TYPE mysql, HOST {_texto_sql(host)}, PORT {MYSQL_PUERTO},
            DATABASE {_texto_sql(MYSQL_BASE)}, USER {_texto_sql(MYSQL_USUARIO)},
            PASSWORD {_texto_sql(clave)}
        )
    """)
    con.execute("ATTACH '' AS radar (TYPE mysql, SECRET radar)")
    for archivo in sorted(GOLD.glob("*.parquet")):
        tabla = archivo.stem
        con.execute(f"DROP TABLE IF EXISTS radar.{tabla}")
        origen = _texto_sql(archivo.as_posix())
        columnas = _columnas_para_mysql(con, origen)
        con.execute(f"CREATE TABLE radar.{tabla} AS SELECT {columnas} FROM read_parquet({origen})")
        filas = con.execute(f"SELECT COUNT(*) FROM radar.{tabla}").fetchone()[0]
        log.info("MySQL: %s con %s filas", tabla, filas)
    con.close()
