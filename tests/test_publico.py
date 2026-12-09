import polars as pl

from publico import ETIQUETA, enmascarar, nombres_de_personas


def test_nombres_de_personas_cedula_y_nit_de_persona():
    silver = pl.DataFrame(
        {
            "tipodocproveedor": ["NIT", "Cédula de Ciudadanía", "NIT", "NIT"],
            "documento_proveedor": ["900123456-1", "1045123456", "71234567", "800.111.222"],
            "proveedor_adjudicado": ["EMPRESA SAS", "PERSONA UNO", "PERSONA DOS", "OTRA SAS"],
        }
    )
    assert sorted(nombres_de_personas(silver).to_list()) == ["PERSONA DOS", "PERSONA UNO"]


def test_enmascarar_conserva_filas_y_cifras():
    tabla = pl.DataFrame(
        {"proveedor_adjudicado": ["EMPRESA SAS", "PERSONA UNO"], "valor": [10, 20]}
    )
    salida = enmascarar(tabla, pl.Series(["PERSONA UNO"]))
    assert salida["proveedor_adjudicado"].to_list() == ["EMPRESA SAS", ETIQUETA]
    assert salida["valor"].sum() == 30


def test_enmascarar_sin_columna_proveedor_no_cambia():
    tabla = pl.DataFrame({"ciudad": ["Turbo"]})
    assert enmascarar(tabla, pl.Series(["X"])).equals(tabla)
