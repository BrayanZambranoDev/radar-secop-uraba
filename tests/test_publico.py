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


def test_nombres_expuestos_proveedor_y_texto_libre():
    from revisar_publicacion import nombres_expuestos

    personas = {"JUAN PEREZ GOMEZ", "ANA RUIZ", "Persona natural"}
    registros = [
        {"proveedor_adjudicado": "ANA RUIZ"},
        {"proveedor_adjudicado": ETIQUETA, "objeto_del_contrato": "APOYO A JUAN PEREZ GOMEZ EN"},
        {"nombre_del_procedimiento": "A TRAVES DE UNA PERSONA NATURAL O JURIDICA"},
    ]
    assert nombres_expuestos(registros, personas) == ["ANA RUIZ", "JUAN PEREZ GOMEZ"]


def test_nombres_expuestos_sin_personas():
    from revisar_publicacion import nombres_expuestos

    assert nombres_expuestos([{"proveedor_adjudicado": "EMPRESA SAS"}], {"ANA RUIZ"}) == []


def test_error_de_digitacion_no_vuelve_persona_a_una_empresa():
    silver = pl.DataFrame(
        {
            "tipodocproveedor": ["NIT", "Cédula de Ciudadanía", "Cédula de Ciudadanía"],
            "documento_proveedor": ["890981000", "123456789", "1045000111"],
            "proveedor_adjudicado": ["ALCALDIA X", "ALCALDIA X", "PEDRO PEREZ"],
        }
    )
    assert nombres_de_personas(silver).to_list() == ["PEDRO PEREZ"]
