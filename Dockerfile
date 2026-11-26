# Receta de la imagen del Radar SECOP Urabá

# 1. Base: un Linux pequeño que ya trae Python 3.13
FROM python:3.13-slim

# 2. Carpeta de trabajo dentro del contenedor
WORKDIR /app

# 3. Primero las librerías (Docker guarda este paso en caché si no cambian)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
# La extensión de MySQL de DuckDB queda dentro de la imagen (no se baja en cada corrida)
RUN python -c "import duckdb; duckdb.sql('INSTALL mysql')"

# 4. Después el código
COPY pipeline/ pipeline/

# 5. Los datos y logs no van en la imagen: se conectan desde afuera al correr
VOLUME ["/app/datos", "/app/logs"]

# 6. Comando que corre al arrancar el contenedor
CMD ["python", "pipeline/main.py"]
