"""Pruebas del motor de alertas (fase B del seminario Nexus).

Se ejecutan con `python -m pytest tests/test_alertas.py` o, sin pytest, con
`python tests/test_alertas.py`.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from enolytics.analitica import alertas as al  # noqa: E402
from enolytics.analitica import recomendaciones as reco  # noqa: E402

CORTE = pd.Timestamp("2026-12-01")


def _serie(desde: str, hasta: str, por_mes: int, media: float, sd: float = 0.8,
           semilla: int = 0) -> pd.DataFrame:
    """Reseñas sintéticas: `por_mes` notas al mes entre dos fechas, recortadas a 1-5."""
    rng = np.random.default_rng(semilla)
    filas = []
    for mes in pd.date_range(desde, hasta, freq="MS"):
        dias = rng.integers(0, 27, por_mes)
        notas = np.clip(np.round(rng.normal(media, sd, por_mes)), 1, 5)
        filas += [{"fecha": (mes + pd.Timedelta(days=int(d))).isoformat() + "+00:00",
                   "puntuacion": float(n)} for d, n in zip(dias, notas)]
    return pd.DataFrame(filas)


def test_corte_excluye_el_mes_en_curso():
    f = pd.Series(["2026-11-15T10:00:00+00:00", "2026-12-01T17:14:53+00:00"])
    assert al.corte_mes_completo(f) == pd.Timestamp("2026-12-01")


def test_serie_estable_es_normal():
    d = _serie("2022-01-01", "2026-11-01", 30, 4.5, semilla=1)
    ev = al.evaluar_serie(d["fecha"], d["puntuacion"], CORTE)
    assert ev["estado"] == "normal", ev


def test_caida_sostenida_es_alerta_persistente():
    antes = _serie("2022-01-01", "2025-11-01", 30, 4.6, semilla=2)
    despues = _serie("2025-12-01", "2026-11-01", 30, 3.6, semilla=3)
    d = pd.concat([antes, despues])
    ev = al.evaluar_serie(d["fecha"], d["puntuacion"], CORTE)
    assert ev["estado"] == "alerta" and ev["tipo"] == "A03", ev


def test_caida_reciente():
    antes = _serie("2022-01-01", "2026-08-01", 30, 4.6, semilla=4)
    despues = _serie("2026-09-01", "2026-11-01", 30, 3.4, semilla=5)
    d = pd.concat([antes, despues])
    ev = al.evaluar_serie(d["fecha"], d["puntuacion"], CORTE)
    assert ev["tipo"] == "A01" and ev["estado"] in ("alerta", "atencion"), ev


def test_mejora_es_oportunidad():
    antes = _serie("2022-01-01", "2025-11-01", 30, 3.8, semilla=6)
    despues = _serie("2025-12-01", "2026-11-01", 30, 4.6, semilla=7)
    d = pd.concat([antes, despues])
    ev = al.evaluar_serie(d["fecha"], d["puntuacion"], CORTE)
    assert ev["estado"] == "oportunidad", ev


def test_poca_muestra_no_es_normal_sino_sin_datos():
    d = _serie("2022-01-01", "2026-11-01", 1, 4.5, semilla=8)  # 12 reseñas al año
    ev = al.evaluar_serie(d["fecha"], d["puntuacion"], CORTE)
    assert ev["estado"] == "sin_datos", ev


def test_bodega_de_todo_cinco_no_da_falsa_alarma():
    """Regresión: referencia con σ ≈ 0 y unas pocas reseñas de 4★ en el último año."""
    ref = pd.DataFrame({"fecha": [f"{a}-{m:02d}-10T10:00:00+00:00"
                                  for a in (2024, 2025) for m in range(1, 13)
                                  for _ in range(3)],
                        "puntuacion": 5.0})
    ref = ref[pd.to_datetime(ref["fecha"]) < "2025-12-01"]
    ult = pd.DataFrame({"fecha": [f"2026-{m:02d}-10T10:00:00+00:00" for m in range(1, 12)
                                  for _ in range(2)],
                        "puntuacion": [5.0] * 18 + [4.0] * 4})
    d = pd.concat([ref, ult])
    sin = al.evaluar_serie(d["fecha"], d["puntuacion"], CORTE)
    con = al.evaluar_serie(d["fecha"], d["puntuacion"], CORTE, sigma2_previa=0.9)
    assert sin["larga"]["z"] in (-np.inf,) or sin["estado"] in ("alerta", "atencion")
    assert con["estado"] == "normal", con


def test_historial_no_mira_al_futuro():
    antes = _serie("2022-01-01", "2025-11-01", 30, 4.6, semilla=9)
    despues = _serie("2025-12-01", "2026-11-01", 30, 3.6, semilla=10)
    d = pd.concat([antes, despues])
    h = al.historial(d["fecha"], d["puntuacion"], pd.Timestamp("2025-06-01"),
                     pd.Timestamp("2025-12-01"))
    # Hasta el corte de 01/12/2025 la caída (que empieza ese mes) no puede verse.
    assert not h["estado"].isin(["alerta", "atencion"]).any(), h[["corte", "estado"]]


def test_recomendacion_con_causa_indeterminada_aplica_precaucion():
    fila = {"estado": "alerta", "tipo": "A02", "media_12m": 2.95, "ref_12m": 4.90,
            "delta_12m": -1.95, "z_12m": -14.0, "n_12m": 21, "media_3m": None,
            "ref_3m": None, "delta_3m": None, "z_3m": None, "n_3m": 1, "n_ref": 105,
            "periodo_12m": "dic 2025 – nov 2026", "periodo_3m": "sep 2026 – nov 2026",
            "periodo_ref": "dic 2023 – nov 2025"}
    recs = reco.recomendaciones_bodega("Bodega A", alerta=fila)
    r = [x for x in recs if "alerta" in x.etiquetas][0]
    assert r.prioridad == "alta"
    assert r.titulo == "Investigar la caída de la valoración"
    assert "reversibles" in r.accion
    assert r.evidencia == "moderada"


def test_caso_real_delgado_zuleta():
    """La bodega del caso de prueba debe salir en alerta con los datos reales."""
    ruta = Path(__file__).resolve().parents[1] / "datos" / "procesado" / "resenas.csv"
    if not ruta.exists() or ruta.stat().st_size == 0:
        return  # datos no disponibles (p. ej., Dropbox «solo en línea»)
    r = pd.read_csv(ruta)
    r = r[r["puntuacion"].notna()]
    t = al.alertas_valoracion(r, pd.Timestamp("2026-12-01"))
    fila = t[t["ambito"] == "Bodegas Delgado Zuleta"]
    assert not fila.empty and fila.iloc[0]["estado"] == "alerta"



def test_indice_base_100():
    """El año base vale 100 de media; un mes 5 % mejor vale 105; sin muestra no hay índice."""
    fechas = (["2025-03-10"] * 20 + ["2025-09-10"] * 20 + ["2026-05-10"] * 10)
    notas = [4.0] * 20 + [4.4] * 20 + [4.41] * 10          # base 2025 = 4,2
    m, base = al.indice_mensual(fechas, notas, CORTE, anio_base=2025)
    assert abs(base - 4.2) < 1e-9
    assert abs(m.loc[pd.Timestamp("2026-05-01"), "indice"] - 105.0) < 1e-9
    # media ponderada de los meses del año base = 100
    b = m[m.index.year == 2025]
    assert abs((b["indice"] * b["n"]).sum() / b["n"].sum() - 100) < 1e-9
    # año base con menos de MIN_N_BASE_INDICE reseñas: sin índice, no un índice inventado
    m2, base2 = al.indice_mensual(fechas[:10], notas[:10], CORTE, anio_base=2025)
    assert base2 is None and m2["indice"].isna().all()
    assert al.a_indice(4.5, None) is None



def test_tasa_de_falsas_alarmas_acotada():
    """Sin cambio real, una bodega pequeña no debe recibir más de un 5 % de avisos negativos.

    1.000 historias estables de 5 reseñas al mes. Con la fórmula anterior al 04/12/2026, que
    trataba la media de referencia como exacta, salía un 7,2 %; con la corregida, un 3,3 %.
    """
    negativos = evaluadas = 0
    for s in range(1000):
        d = _serie("2023-12-01", "2026-11-30", 5, 4.6, sd=0.8, semilla=1000 + s)
        ev = al.evaluar_serie(d["fecha"], d["puntuacion"], CORTE, sigma2_previa=0.9)
        if ev["estado"] != "sin_datos":
            evaluadas += 1
            negativos += ev["estado"] in ("atencion", "alerta")
    tasa = 100 * negativos / evaluadas
    assert evaluadas > 900 and tasa <= 5.0, f"{tasa:.1f} % de falsos avisos en {evaluadas}"



def test_persistencia_un_mes_no_basta():
    """Un solo mes malo queda «sin confirmar»; dos meses seguidos se publican."""
    base = _serie("2022-01-01", "2026-09-01", 30, 4.6, semilla=3)
    un_mes = pd.concat([base, _serie("2026-11-01", "2026-11-01", 30, 3.0, semilla=4)])
    ev = al.evaluar_serie(un_mes["fecha"], un_mes["puntuacion"], CORTE)
    assert ev["estado"] == "normal" and ev["sin_confirmar"] in ("atencion", "alerta"), ev
    # sin la regla, ese mismo mes sí sería una señal
    crudo = al.evaluar_serie(un_mes["fecha"], un_mes["puntuacion"], CORTE, persistencia=False)
    assert crudo["estado"] in ("atencion", "alerta")
    dos_meses = pd.concat([base, _serie("2026-10-01", "2026-11-01", 30, 3.0, semilla=5)])
    ev2 = al.evaluar_serie(dos_meses["fecha"], dos_meses["puntuacion"], CORTE)
    assert ev2["estado"] in ("atencion", "alerta") and ev2["sin_confirmar"] is None, ev2


if __name__ == "__main__":
    fallos = 0
    for nombre, f in list(globals().items()):
        if nombre.startswith("test_") and callable(f):
            try:
                f()
                print(f"✓ {nombre}")
            except AssertionError as e:
                fallos += 1
                print(f"✗ {nombre}: {e}")
    sys.exit(1 if fallos else 0)
