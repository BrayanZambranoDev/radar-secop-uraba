# Imagen de Airflow + las librerías del radar (polars, duckdb, requests)
FROM apache/airflow:3.1.0

COPY requirements.txt /tmp/requirements.txt
RUN pip install --no-cache-dir -r /tmp/requirements.txt
# La extensión de MySQL de DuckDB queda dentro de la imagen
RUN python -c "import duckdb; duckdb.sql('INSTALL mysql')"
