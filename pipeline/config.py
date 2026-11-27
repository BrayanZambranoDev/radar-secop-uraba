"""Configuración del pipeline: rutas, filtros de la API y log."""

import logging
import os
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
BRONZE = RAIZ / "datos" / "bronze"
SILVER = RAIZ / "datos" / "silver" / "contratos.parquet"
GOLD = RAIZ / "datos" / "gold"
FOTOS = RAIZ / "datos" / "fotos"  # copia completa semanal para ver qué cambia
LOG = RAIZ / "logs" / "pipeline.log"
ENV = RAIZ / ".env"  # claves locales, no se sube a GitHub

# MySQL (docker-compose.yml). El host cambia: 127.0.0.1 desde el PC, "mysql" dentro de Docker.
MYSQL_HOST_POR_DEFECTO = "127.0.0.1"
MYSQL_PUERTO = 3306
MYSQL_BASE = "radar_secop"
MYSQL_USUARIO = "radar"

URL = "https://www.datos.gov.co/resource/jbjy-vk9h.json"
TAMANO_PAGINA = 1000
REINTENTOS = 3
ESPERA_REINTENTO_S = 10
TIMEOUT_S = 60

# Urabá. Los municipios con tilde van con like porque con = la API da 503.
# Ojo: la API distingue mayúsculas ("San Juan De Urabá", "Vigía Del Fuerte").
FILTRO_URABA = (
    "departamento='Antioquia' AND (ciudad like 'Apartad%' OR ciudad='Turbo' "
    "OR ciudad='Carepa' OR ciudad like 'Chigorod%' OR ciudad like 'Necocl%' "
    "OR ciudad='Arboletes' OR ciudad like 'San Juan De Urab%' "
    "OR ciudad like 'San Pedro De Urab%' OR ciudad like 'Mutat%' "
    "OR ciudad like 'Murind%' OR ciudad like 'Vig%a Del Fuerte')"
)

# Minimización de datos: solo lo que responde preguntas.
# No se traen cuentas bancarias, direcciones ni datos del representante legal.
COLUMNAS = [
    "id_contrato",
    "nombre_entidad",
    "nit_entidad",
    "ciudad",
    "estado_contrato",
    "tipo_de_contrato",
    "modalidad_de_contratacion",
    "objeto_del_contrato",
    "fecha_de_firma",
    "fecha_de_inicio_del_contrato",
    "fecha_de_fin_del_contrato",
    "tipodocproveedor",
    "documento_proveedor",
    "proveedor_adjudicado",
    "valor_del_contrato",
    "valor_pagado",
    "dias_adicionados",
    "ultima_actualizacion",
    "urlproceso",
]
COLUMNAS_NUMERO = ["valor_del_contrato", "valor_pagado", "dias_adicionados"]
COLUMNAS_FECHA = [
    "fecha_de_firma",
    "fecha_de_inicio_del_contrato",
    "fecha_de_fin_del_contrato",
    "ultima_actualizacion",
]
FORMATO_FECHA_API = "%Y-%m-%dT%H:%M:%S%.f"

# Facturas (dataset ibyt-yi2f). Solo de contratos del PAE.
URL_FACTURAS = "https://www.datos.gov.co/resource/ibyt-yi2f.json"
BRONZE_FACTURAS = RAIZ / "datos" / "bronze_facturas"
SILVER_FACTURAS = RAIZ / "datos" / "silver" / "facturas.parquet"
PATRON_PAE = r"alimentaci.n escolar|\bpae\b"
CONTRATOS_POR_PETICION = 50  # para que la URL no quede demasiado larga
PAUSA_ENTRE_PETICIONES_S = 1  # bajar despacio, sin saturar la API
# Sin usuario_pago ni notas: pueden traer nombres de personas.
COLUMNAS_FACTURAS = [
    "id_contrato",
    "id_pago",
    "numero_de_factura",
    "fecha_factura",
    "fecha_de_entrega",
    "valor_neto",
    "valor_total",
    "valor_a_pagar",
    "estado",
    "pago_confirmado",
]
COLUMNAS_NUMERO_FACTURAS = ["valor_neto", "valor_total", "valor_a_pagar"]
COLUMNAS_FECHA_FACTURAS = ["fecha_factura", "fecha_de_entrega"]
# numero_de_factura a veces trae el nombre del contratista: se pide a la API,
# se saca el consecutivo y se borra antes de guardar el bronze.
COLUMNAS_BRONZE_FACTURAS = [
    "consecutivo" if c == "numero_de_factura" else c for c in COLUMNAS_FACTURAS
]
PATRON_CONSECUTIVO = r"(\d+)\s*$"
# Ojo: este dataset trae las fechas distinto al de contratos (espacio y 7 decimales).
FORMATO_FECHA_FACTURAS = "%Y-%m-%d %H:%M:%S%.f"
# id_pago se repite entre contratos (es 1, 2, 3... dentro de cada uno).
LLAVE_FACTURA = ["id_contrato", "id_pago"]


# Procesos de SECOP II (dataset p6dx-8zbt): de aquí sale cuántos oferentes tuvo cada proceso.
URL_PROCESOS = "https://www.datos.gov.co/resource/p6dx-8zbt.json"
BRONZE_PROCESOS = RAIZ / "datos" / "bronze_procesos"
SILVER_PROCESOS = RAIZ / "datos" / "silver" / "procesos.parquet"
# Mismo filtro de Urabá, pero aquí las columnas se llaman distinto.
FILTRO_PROCESOS = (
    FILTRO_URABA.replace("departamento=", "departamento_entidad=")
    .replace("ciudad ", "ciudad_entidad ")
    .replace("ciudad=", "ciudad_entidad=")
)
# Sin nombre ni NIT del proveedor ni nombre del adjudicador: pueden ser personas naturales.
COLUMNAS_PROCESOS = [
    "id_del_portafolio",
    "id_del_proceso",
    "referencia_del_proceso",
    "entidad",
    "nit_entidad",
    "ciudad_entidad",
    "nombre_del_procedimiento",
    "modalidad_de_contratacion",
    "tipo_de_contrato",
    "codigo_principal_de_categoria",
    "fase",
    "estado_del_procedimiento",
    "fecha_de_publicacion_del",
    "fecha_de_ultima_publicaci",
    "precio_base",
    "respuestas_al_procedimiento",
    "proveedores_unicos_con",
    "adjudicado",
    "valor_total_adjudicacion",
    "urlproceso",
]
COLUMNAS_NUMERO_PROCESOS = [
    "precio_base",
    "respuestas_al_procedimiento",
    "proveedores_unicos_con",
    "valor_total_adjudicacion",
]
COLUMNAS_FECHA_PROCESOS = ["fecha_de_publicacion_del", "fecha_de_ultima_publicaci"]
# Un proceso sale en una fila por fase, todas con el mismo id_del_portafolio.
LLAVE_PROCESO = "id_del_portafolio"


def configurar_log() -> logging.Logger:
    """Log a consola y a archivo (el archivo se agrega, nunca se borra)."""
    LOG.parent.mkdir(parents=True, exist_ok=True)
    manejadores: list[logging.Handler] = [logging.FileHandler(LOG, encoding="utf-8")]
    if sys.stderr is not None:  # con pythonw no hay consola
        manejadores.append(logging.StreamHandler())
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
        handlers=manejadores,
    )
    return logging.getLogger("secop")


def leer_env() -> None:
    """Pasa el .env a las variables de entorno, sin librerías extra.

    No pisa lo que ya exista: dentro de Docker manda lo que define el compose.
    """
    if not ENV.exists():
        return
    for linea in ENV.read_text(encoding="utf-8").splitlines():
        linea = linea.strip()
        if linea and not linea.startswith("#") and "=" in linea:
            clave, valor = linea.split("=", 1)
            os.environ.setdefault(clave.strip(), valor.strip())
