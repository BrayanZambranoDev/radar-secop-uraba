"""Pruebas del silver de procesos: una fila por proceso, la de la fase más reciente."""

from datetime import datetime

import polars as pl

from procesos import limpiar_procesos


def fila(portafolio: str, fase: str, fecha: str | None, oferentes: str) -> dict:
    return {
        "id_del_portafolio": portafolio,
        "fase": fase,
        "fecha_de_publicacion_del": fecha,
        "fecha_de_ultima_publicaci": fecha,
        "precio_base": "60000000",
        "respuestas_al_procedimiento": oferentes,
        "proveedores_unicos_con": oferentes,
        "valor_total_adjudicacion": "0",
    }


def test_se_queda_con_la_fase_mas_reciente():
    # Caso real (papelería Chigorodó): observaciones con 0 oferentes y luego oferta con 1.
    df = pl.DataFrame(
        [
            fila("BDOS.1", "Presentación de oferta", "2024-08-01T16:03:45.379", "1"),
            fila("BDOS.1", "Presentación de observaciones", "2024-07-24T18:23:25.641", "0"),
        ]
    )
    silver = limpiar_procesos(df)
    assert silver.height == 1
    assert silver["fase"][0] == "Presentación de oferta"
    assert silver["proveedores_unicos_con"][0] == 1


def test_no_pierde_procesos_sin_fecha():
    # Borradores y cancelados sin fecha se quedan en el silver; el gold decide.
    df = pl.DataFrame(
        [
            fila("BDOS.1", "Presentación de oferta", "2024-08-01T16:03:45.379", "1"),
            fila("BDOS.2", None, None, "0"),
        ]
    )
    silver = limpiar_procesos(df)
    assert silver.height == 2
    assert silver.filter(pl.col("id_del_portafolio") == "BDOS.1")["fecha_de_ultima_publicaci"][
        0
    ] == datetime(2024, 8, 1, 16, 3, 45, 379000)
