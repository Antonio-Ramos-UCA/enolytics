"""Pruebas de la bandeja de reseñas (enolytics/analitica/bandeja.py)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import pandas as pd  # noqa: E402

from enolytics.analitica import bandeja as b  # noqa: E402


def _res():
    return pd.DataFrame({
        "texto": ["Muy mal organizado todo", "Precioso, volveremos", "Correcto sin más",
                  "ok", None],
        "puntuacion": [1, 5, 3, 1, 1],
        "fecha": ["2026-11-20", "2026-11-25", "2025-01-10", "2026-11-30", "2026-11-30"],
        "respuesta_propietario": [None, None, "Gracias", None, None],
        "idioma": ["es", "en", "es", "es", None],
    })


def test_orden_y_estado():
    df = b.preparar(_res())
    assert len(df) == 3, "se descartan reseñas sin texto o muy cortas"
    assert list(df["estado"]) == ["critica_sin_respuesta", "sin_respuesta", "respondida"]
    r = b.resumen(df)
    assert r["criticas_pendientes"] == 1 and r["criticas_pendientes_nuevas"] == 1
    assert abs(r["tasa_respuesta"] - 1 / 3) < 1e-9


def test_borrador_tono_e_idioma():
    pos, i = b.borrador(5, "en", ["Vino y cata"])
    assert i == "en" and "tasting" in pos
    neu, _ = b.borrador(3, "es", [])
    assert "Sentimos" not in neu
    neg, i = b.borrador(1, "ja", [])
    assert i == "en" and "sorry" in neg
    _, i = b.borrador(4, None, [])
    assert i == "es"


if __name__ == "__main__":
    for f in (test_orden_y_estado, test_borrador_tono_e_idioma):
        f()
        print("✓", f.__name__)
