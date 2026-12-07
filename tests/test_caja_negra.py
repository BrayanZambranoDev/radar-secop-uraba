import polars as pl

from caja_negra import filtro_nits, nit_sin_dv


def test_nit_sin_dv_quita_digito_de_verificacion():
    df = pl.DataFrame({"doc": ["901457658", "9014576586", "901.457.658-6"]})
    assert df.select(nit_sin_dv(pl.col("doc")))["doc"].to_list() == ["901457658"] * 3


def test_filtro_numerico_busca_con_y_sin_dv():
    filtro = filtro_nits(["901819942"], "nit_entidad", numerico=True)
    assert "nit_entidad between 9018199420 and 9018199429" in filtro
    assert "nit_entidad in(901819942)" in filtro


def test_filtro_texto_usa_starts_with():
    filtro = filtro_nits(["901819942", "900795141"], "nit_de_la_entidad", numerico=False)
    assert filtro.count("starts_with(") == 2
