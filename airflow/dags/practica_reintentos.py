"""DAG de práctica: simula bronze -> silver -> gold con una API que falla.

bronze falla en los primeros intentos (como si la API de SECOP estuviera caída)
y Airflow lo reintenta solo. silver y gold esperan a que bronze termine bien.
"""

from datetime import datetime, timedelta

from airflow.sdk import dag, get_current_context, task

INTENTOS_QUE_FALLAN = 0  # la "API" volvió: responde al primer intento


@dag(
    dag_id="practica_reintentos",
    start_date=datetime(2026, 12, 1),
    schedule=None,  # solo se corre a mano desde la página
    catchup=False,
    default_args={
        "retries": 3,
        "retry_delay": timedelta(seconds=10),  # corto para verlo en clase
    },
    tags=["practica"],
)
def practica_reintentos():
    @task
    def bronze() -> int:
        intento = get_current_context()["ti"].try_number
        if intento <= INTENTOS_QUE_FALLAN:
            raise ConnectionError(f"API de SECOP caída (intento {intento})")
        print(f"Intento {intento}: descarga OK")
        return 1200  # filas descargadas

    @task
    def silver(filas: int) -> int:
        limpias = filas - 50
        print(f"Limpieza: {filas} -> {limpias} filas")
        return limpias

    @task
    def gold(filas: int) -> None:
        print(f"Carga a MySQL: {filas} filas")

    gold(silver(bronze()))


practica_reintentos()
