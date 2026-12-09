"""Fechas para la página: corte de los datos (última firma) y día de la construcción."""

import json
import sys
from datetime import date
from pathlib import Path

import polars as pl

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "pipeline"))

from config import SILVER  # noqa: E402

corte = pl.read_parquet(SILVER, columns=["fecha_de_firma"])["fecha_de_firma"].max()
sys.stdout.write(
    json.dumps({"corte": corte.date().isoformat(), "construido": date.today().isoformat()})
)
