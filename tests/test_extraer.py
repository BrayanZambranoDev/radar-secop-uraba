from datetime import datetime

from extraer import armar_filtro


def test_carga_incremental_pide_tambien_los_contratos_sin_fecha():
    # Los contratos nuevos llegan de SECOP sin ultima_actualizacion; si no se piden
    # aparte, la carga diaria nunca los trae.
    filtro = armar_filtro(datetime(2026, 12, 2, 23, 38))
    assert "ultima_actualizacion >= '2026-12-02T23:38:00'" in filtro
    assert "OR ultima_actualizacion IS NULL" in filtro


def test_primera_carga_trae_todo():
    assert "ultima_actualizacion" not in armar_filtro(None)
