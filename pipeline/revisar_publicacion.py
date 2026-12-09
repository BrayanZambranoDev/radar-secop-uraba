"""Puerta de calidad antes de publicar la web: si algo falla, no se publica.

Revisa los JSON que quedaron en la web compilada (web/dist):
1. Ningún proveedor publicado es una persona natural (comparación exacta).
2. Ningún texto libre (objeto, nombre del procedimiento) contiene el nombre completo
   de una persona natural (3 palabras o más, para no confundir con frases comunes).
3. Las tablas de la portada no vienen vacías.

Uso: python pipeline/revisar_publicacion.py web/dist
"""

import json
import sys
from pathlib import Path

import polars as pl

from config import SILVER
from publico import ETIQUETA, nombres_de_personas

# Las entidades compradoras son públicas por definición; no se revisan.
CAMPOS_TEXTO = ("objeto_del_contrato", "nombre_del_procedimiento")
OBLIGATORIOS = ("contratacion_directa", "un_solo_oferente", "meta")


def nombres_expuestos(registros: list[dict], personas: set[str]) -> list[str]:
    """Nombres de personas que aparecen en los registros publicados."""
    completos = [p for p in personas if len(p.split()) >= 3]
    hallados = set()
    for fila in registros:
        proveedor = fila.get("proveedor_adjudicado")
        if proveedor and proveedor != ETIQUETA and proveedor in personas:
            hallados.add(proveedor)
        texto = " ".join(str(fila[c]) for c in CAMPOS_TEXTO if fila.get(c))
        if texto:
            hallados.update(p for p in completos if p in texto)
    return sorted(hallados)


def revisar(dist: Path) -> list[str]:
    """Lista de problemas encontrados (vacía si todo está bien)."""
    personas = set(
        nombres_de_personas(
            pl.read_parquet(
                SILVER, columns=["tipodocproveedor", "documento_proveedor", "proveedor_adjudicado"]
            )
        ).drop_nulls()
    )
    problemas = []
    archivos = {f.name.split(".")[0]: f for f in dist.glob("_file/data/*.json")}
    for nombre in OBLIGATORIOS:
        if nombre not in archivos:
            problemas.append(f"Falta {nombre}.json en la web compilada")
    for nombre, archivo in archivos.items():
        datos = json.loads(archivo.read_text(encoding="utf-8"))
        if isinstance(datos, list):
            if not datos:
                problemas.append(f"{nombre}.json está vacío")
            # Solo se dice cuántos, no cuáles: el log de GitHub es público.
            expuestos = nombres_expuestos(datos, personas)
            if expuestos:
                problemas.append(
                    f"{nombre}.json tiene {len(expuestos)} nombre(s) de personas naturales"
                )
    return problemas


if __name__ == "__main__":
    problemas = revisar(Path(sys.argv[1]))
    for p in problemas:
        print(f"ERROR: {p}")
    print("Revisión OK: la web se puede publicar" if not problemas else "No se publica.")
    sys.exit(1 if problemas else 0)
