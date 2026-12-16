"""Pruebas de la actualización de datos oficiales (scripts/actualizar_datos.py).

No usan la red: comprueban las salvaguardas que deciden si una descarga se escribe o no.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import pandas as pd  # noqa: E402

import actualizar_datos as ad  # noqa: E402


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


# --------------------------------------------------------------------------- registro de fuentes
from enolytics import fuentes  # noqa: E402


def test_periodo_lee_fechas_y_anios():
    assert fuentes.ultimo_periodo(pd.DataFrame({"fecha": ["2026-07-05", "2026-12-13"]})) == 202612
    assert fuentes.ultimo_periodo(pd.DataFrame({"anio": [2023, 2024]})) == 202412
    assert fuentes.texto_mes(202606) == "junio de 2026"


def test_estado_segun_el_retraso_normal_de_cada_fuente():
    f = fuentes.Fuente("x", "Dato", "Origen", "x.csv", "A mano", 3)
    hoy = pd.Timestamp("2026-12-16")
    assert fuentes.estado(f, 202609, hoy) == "Al día"      # 3 meses: lo normal
    assert fuentes.estado(f, 202607, hoy) == "Revisar"     # 5 meses
    assert fuentes.estado(f, 202601, hoy) == "Atrasada"    # 11 meses
    assert fuentes.estado(f, None, hoy) == "Sin datos"


def test_todas_las_fuentes_registradas_tienen_su_fichero():
    from enolytics import config
    faltan = [f.archivo for f in fuentes.FUENTES if not (config.DATOS_PROCESADO / f.archivo).exists()]
    assert not faltan, faltan
    t = fuentes.tabla_fuentes()
    assert len(t) == len(fuentes.FUENTES) and not (t["Estado"] == "Sin datos").any()


# --------------------------------------------------------------------------- aviso ACEVIN
def test_acevin_detecta_pdf_nuevo():
    from enolytics.ingesta import acevin
    base = "".join(f'<a href="{u}">x</a>' for u in acevin.informes_conocidos())
    assert acevin.buscar_informes_nuevos(base) == []
    viejo = '<a href="/wp-content/uploads/2020/10/informe-visitantes-2018.pdf">v</a>'
    assert acevin.buscar_informes_nuevos(base + viejo) == []
    nuevo = ("https://wineroutesofspain.com/wp-content/uploads/2027/01/"
             "informe-visitas-a-bodegas-2025.pdf")
    assert acevin.buscar_informes_nuevos(base + f'<a href="{nuevo}">n</a>') == [nuevo]


def test_acevin_pagina_sin_pdf_es_error():
    from enolytics.ingesta import acevin
    try:
        acevin.buscar_informes_nuevos("<html>sin enlaces</html>")
    except ValueError:
        return
    raise AssertionError("debería avisar de que la web ha cambiado")


def test_comprobar_acevin_resultados():
    fila, nuevos = ad.comprobar_acevin(buscar=lambda: [])
    assert fila["resultado"] == "sin novedades" and nuevos == []
    fila, nuevos = ad.comprobar_acevin(buscar=lambda: ["https://x/informe-2025.pdf"])
    assert fila["resultado"] == "aviso" and "informe-2025" in fila["detalle"]
    assert "acevin.py" in ad.texto_aviso(nuevos)

    def falla():
        raise ConnectionError("sin red")
    fila, _ = ad.comprobar_acevin(buscar=falla)
    assert fila["resultado"] == "no disponible"
