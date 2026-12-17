"""DAG del Radar SECOP Urabá: el mismo pipeline de main.py, pero orquestado por Airflow.

Contratos:  bronze -> silver -> gold -> facturas (usa el silver de contratos)
Procesos:   bronze -> silver -> gold            (va en paralelo con contratos)
Al final:   copia todo el gold a MySQL
"""

import sys
from datetime import timedelta

import pendulum
from airflow.sdk import dag, task

# El código del radar está montado aquí (ver docker-compose.yml)
sys.path.insert(0, "/opt/airflow/radar/pipeline")

# Los import del pipeline van dentro de cada task: así Airflow lee el DAG rápido
# y no carga polars ni duckdb cada vez que revisa la carpeta.


@dag(
    dag_id="radar_secop",
    start_date=pendulum.datetime(2026, 12, 1, tz="America/Bogota"),
    schedule="0 7 * * 1",  # lunes 7 a. m.
    catchup=False,
    max_active_runs=1,  # nunca dos corridas a la vez escribiendo los mismos parquet
    default_args={
        "retries": 2,
        "retry_delay": timedelta(minutes=5),  # si datos.gov.co se cae, esperar y reintentar
    },
    tags=["radar"],
)
def radar_secop():
    # ---------- Contratos ----------
    @task
    def bronze_contratos() -> str | None:
        from config import configurar_log
        from extraer import extraer
        from transformar import ultima_actualizacion

        configurar_log()
        carpeta = extraer(desde=ultima_actualizacion())
        # Por XCom solo pasa la ruta (texto), nunca los datos
        return str(carpeta) if carpeta is not None else None

    @task
    def silver_contratos(carpeta: str | None) -> bool:
        from pathlib import Path

        from config import configurar_log
        from transformar import transformar

        configurar_log()
        if carpeta is None:
            print("Sin contratos nuevos desde la última corrida")
            return False
        transformar(Path(carpeta))
        return True

    @task
    def gold_contratos(hay_nuevos: bool) -> None:
        from cargar_gold import cargar_gold
        from config import configurar_log

        configurar_log()
        if hay_nuevos:
            cargar_gold()

    @task
    def facturas() -> None:
        from config import configurar_log
        from facturas import extraer_facturas, transformar_facturas

        configurar_log()
        transformar_facturas(extraer_facturas())

    # ---------- Procesos ----------
    @task
    def bronze_procesos() -> str:
        from config import configurar_log
        from procesos import extraer_procesos

        configurar_log()
        return str(extraer_procesos())

    @task
    def silver_procesos(carpeta: str) -> None:
        from pathlib import Path

        from config import configurar_log
        from procesos import transformar_procesos

        configurar_log()
        transformar_procesos(Path(carpeta))

    @task
    def gold_procesos() -> None:
        from cargar_gold import cargar_gold_procesos
        from config import configurar_log

        configurar_log()
        cargar_gold_procesos()

    # ---------- MySQL ----------
    @task(retries=1)
    def a_mysql() -> None:
        from cargar_mysql import cargar_mysql
        from config import configurar_log

        configurar_log()
        cargar_mysql()

    # ---------- Orden ----------
    silver = silver_contratos(bronze_contratos())
    gold_c = gold_contratos(silver)
    fact = facturas()
    silver >> fact  # facturas lee el silver de contratos

    gold_p = gold_procesos()
    silver_procesos(bronze_procesos()) >> gold_p

    [gold_c, fact, gold_p] >> a_mysql()


radar_secop()
