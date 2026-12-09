"""Ayuda para los data loaders: imprime una tabla gold pública como JSON."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "pipeline"))

from publico import gold_publico  # noqa: E402


def emitir(nombre: str) -> None:
    sys.stdout.buffer.write(gold_publico(nombre).write_json().encode("utf-8"))
