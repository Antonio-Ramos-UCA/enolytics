"""Pruebas de la actualización de datos oficiales (scripts/actualizar_dataestur.py).

No usan la red: comprueban las salvaguardas que deciden si una descarga se escribe o no.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import pandas as pd  # noqa: E402

import actualizar_dataestur as ad  # noqa: E402


def _serie(meses, extra_col=False):
    df = pd.DataFrame({"AÑO": [m // 100 for m in meses], "MES": [m % 100 for m in meses],
                       "TURISTAS": range(len(meses))})
    if extra_col:
        df["NUEVA"] = 1
    return df


def test_periodo_con_anyomes_y_con_anio_mes():
    assert ad.ultimo_periodo(pd.DataFrame({"ANYOMES": [202401, 202606]})) == 202606
    assert ad.ultimo_periodo(_serie([202512, 202603])) == 202603
    assert ad.primer_anio(_serie([202307, 202603]), 2019) == 2023
    assert ad.primer_anio(pd.DataFrame(), 2019) == 2019


def test_validar_acepta_meses_nuevos():
    assert ad.validar(_serie([202601, 202602]), _serie([202601, 202602, 202603])) is None


def test_validar_rechaza_descarga_vacia():
    assert "vacía" in ad.validar(_serie([202601]), pd.DataFrame())


def test_validar_rechaza_columnas_que_faltan():
    nuevo = _serie([202601, 202602]).drop(columns="TURISTAS")
    assert "faltan columnas" in ad.validar(_serie([202601]), nuevo)


def test_validar_rechaza_que_retroceda():
    assert "retrocede" in ad.validar(_serie([202601, 202602, 202603]), _serie([202601, 202602, 202602]))


def test_validar_rechaza_corte_de_filas():
    viejo = _serie([202601] * 100 + [202602])
    nuevo = _serie([202601] * 50 + [202603])
    assert "filas" in ad.validar(viejo, nuevo)


def test_columnas_conservan_el_orden_y_las_nuevas_van_al_final():
    viejo = _serie([202601])[["TURISTAS", "AÑO", "MES"]]
    nuevo = _serie([202601, 202602], extra_col=True)
    assert list(ad.ordenar_columnas(viejo, nuevo).columns) == ["TURISTAS", "AÑO", "MES", "NUEVA"]


def test_actualizar_no_escribe_sin_novedades_ni_en_simulacion(tmp_path):
    ruta = tmp_path / "serie.csv"
    _serie([202601, 202602]).to_csv(ruta, index=False)
    antes = ruta.read_text()

    igual = ad.Conjunto("prueba", ruta, lambda v: _serie([202601, 202602]))
    assert ad.actualizar(igual, simular=False)["resultado"] == "sin novedades"

    mas = ad.Conjunto("prueba", ruta, lambda v: _serie([202601, 202602, 202603]))
    assert ad.actualizar(mas, simular=True)["resultado"] == "simulado"
    assert ruta.read_text() == antes

    assert ad.actualizar(mas, simular=False)["resultado"] == "actualizado"
    assert ad.ultimo_periodo(pd.read_csv(ruta)) == 202603


def test_actualizar_conserva_el_fichero_si_la_descarga_falla(tmp_path):
    ruta = tmp_path / "serie.csv"
    _serie([202601, 202602]).to_csv(ruta, index=False)
    antes = ruta.read_text()

    def roto(_):
        raise ConnectionError("sin red")

    f = ad.actualizar(ad.Conjunto("prueba", ruta, roto), simular=False)
    assert f["resultado"] == "error" and "sin red" in f["detalle"]
    assert ruta.read_text() == antes
