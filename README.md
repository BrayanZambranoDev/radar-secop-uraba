# Radar de contratación pública: Urabá

Pipeline de datos que descarga todos los días los contratos públicos de los 11 municipios de Urabá (Antioquia) desde SECOP II, los limpia y calcula alertas para veedurías ciudadanas y periodistas.

Revisar contrato por contrato en la página del SECOP no es práctico. Este proyecto deja listas tablas que responden preguntas concretas sobre en qué se gasta la plata pública de la región.

## Preguntas que responde

1. **Concentración:** qué proveedores se llevan más plata en cada municipio.
2. **Contratos fuera de lo normal:** qué contratos valen 3 o más veces el promedio de los de su mismo tipo.
3. **Picos de contratación:** cuántos contratos se firman cada mes y qué porcentaje es contratación directa, para ver picos antes de elecciones y en diciembre.
4. **Contratación directa:** qué parte de la plata de cada municipio y año se contrata sin competencia. Se mide por valor, no por número de contratos, y sin prestación de servicios, que es casi nómina y taparía los contratos grandes. El régimen especial va en columna aparte.
5. **Contratos partidos:** mismo proveedor y mismo tipo de contrato, cada uno por debajo del umbral de mínima cuantía, pero que juntos lo superan en 90 días. Como el SECOP no trae el presupuesto de cada entidad, el umbral se estima como su contrato de mínima cuantía más alto del año (solo si tiene al menos 10 en ese año), y la ventana no cruza de un año a otro. Se excluyen los contratos interadministrativos (entre entidades públicas).

Una alerta no prueba ninguna irregularidad. Es una señal para revisar el expediente, y por eso cada contrato trae el link a su proceso en SECOP.

## Arquitectura

```
API SECOP II (datos.gov.co)
        |
        v
 bronze/   JSON crudo, una carpeta por corrida        extraer.py
        |
        v
 silver/   contratos.parquet: tipos limpios,           transformar.py (Polars)
           una sola versión por contrato
        |
        v
 gold/     una tabla Parquet por pregunta              cargar_gold.py (DuckDB / SQL)
```

**Facturas del PAE** (`facturas.py`): con los contratos del Programa de Alimentación Escolar que hay en el silver, se piden sus facturas al dataset [SECOP II - Facturas](https://www.datos.gov.co/resource/ibyt-yi2f.json), en grupos de 50 contratos y con pausas para no saturar la API. Quedan en `bronze_facturas/` (JSON por corrida) y en `silver/facturas.parquet` (llave `id_contrato` + `id_pago`, sin registros vacíos). Sirven para revisar la secuencia de cobros de cada contrato, por ejemplo números de factura que no aparecen.

- **Carga incremental:** la primera corrida baja todo (unos 18.400 contratos, 2 min). Las siguientes piden solo lo que tenga `ultima_actualizacion` igual o posterior a la última guardada (unos segundos). Así también llegan los contratos viejos que se modificaron.
- **Idempotente:** correrlo varias veces deja el mismo resultado; cada contrato queda con su versión más reciente.
- **Minimización de datos:** solo se descargan las columnas necesarias. No se guardan cuentas bancarias, direcciones ni datos de representantes legales. En las facturas, el campo `numero_de_factura` a veces trae el nombre del contratista: se saca solo el consecutivo y el texto se borra antes de guardar el bronze, así ningún nombre de persona llega al disco.
- **Monitoreo:** log en `logs/pipeline.log`. Si algo falla, queda el error completo en el log, sale una notificación de Windows y el proceso termina con código 1.

## Cómo correrlo

Requiere Python 3.13.

```
pip install requests polars duckdb win11toast ruff
cd pipeline
python main.py
```

### Con Docker

No necesita Python instalado, solo Docker:

```
docker build -t radar-secop .
docker run --rm -v "$PWD/datos:/app/datos" -v "$PWD/logs:/app/logs" radar-secop
```

Los datos y los logs quedan en la máquina (volúmenes), no dentro del contenedor.

Calidad de código: `ruff check pipeline` y `ruff format pipeline` (reglas en `pyproject.toml`).

## Primeros hallazgos (17-nov-2026)

- En Arboletes, un solo proveedor concentra el 32,2 % del valor contratado, el más alto de la región.
- El contrato más alto frente a su tipo es el Programa de Alimentación Escolar (PAE) de Turbo de 2024, por unos 87.000 millones de pesos, contratado por selección abreviada de menor cuantía.

## Próximos pasos

- [ ] Alerta de contratos fuera de lo normal con mediana y por categoría del objeto, no solo por tipo.
- [ ] Nuevas alertas: proveedores nuevos con contratos grandes.
- [ ] Reconciliación semanal: detectar contratos borrados en la fuente y marcarlos con borrado lógico.
- [ ] Página web con Streamlit.
- [ ] Orquestación con Airflow y procesamiento en Databricks / PySpark.

## Fuente

[SECOP II - Contratos Electrónicos](https://www.datos.gov.co/Gastos-Gubernamentales/SECOP-II-Contratos-Electr-nicos/jbjy-vk9h), datos abiertos de Colombia Compra Eficiente.

## Página (Streamlit)

Solo lee las tablas gold. Desde la raíz del proyecto:

```
pip install -r requirements.txt -r requirements-app.txt
streamlit run app/app.py
```
