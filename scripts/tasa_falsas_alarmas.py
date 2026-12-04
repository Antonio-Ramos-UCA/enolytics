"""Tasa de falsas alarmas del motor de alertas, por simulación bajo la hipótesis nula.

Pregunta: si una serie NO cambia, ¿cuántas veces dice el motor que ha cambiado?

Método (bootstrap por bloques de meses):
- Para cada serie que hoy tiene muestra suficiente (el Marco y las bodegas evaluables), se
  toman los meses REALES de su periodo de referencia actual (los 24 meses anteriores a la
  ventana de 12). Ese es su «comportamiento normal».
- Se fabrican historias sin cambio: cada mes simulado es un mes real de esa referencia,
  elegido al azar y con reemplazo, con todas sus reseñas. Así se conservan el volumen de
  reseñas de la serie, la dispersión de las notas y la variación real entre meses (τ²), que
  es lo que más falsas alarmas provoca. No se conserva la estacionalidad (los meses se barajan).
- Sobre cada historia se aplica el motor tal cual (`alertas.evaluar_serie`, con la misma
  contracción de la varianza hacia la del Marco) en 12 cortes mensuales seguidos.
- Todo lo que no sea «normal» o «sin muestra» es una falsa alarma: no hay cambio que detectar.

Resultados:
- por lectura: probabilidad de que una lectura mensual dé atención, alerta u oportunidad;
- por año: probabilidad de que en 12 lecturas seguidas salte al menos una vez.

Uso:
    python3 scripts/tasa_falsas_alarmas.py [n_simulaciones]   (por defecto 200)
Escribe datos/procesado/falsas_alarmas.csv (una fila por serie).
"""
from __future__ import annotations

import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from enolytics import config  # noqa: E402
from enolytics.analitica import alertas as al  # noqa: E402
from enolytics.etl import resenas as etl  # noqa: E402

SEMILLA = 20261204
LECTURAS = 12                                   # cortes mensuales seguidos por historia
MESES_HISTORIA = al.MESES_REFERENCIA + al.VENTANA_LARGA + LECTURAS - 1
NEGATIVOS = ("atencion", "alerta")


def _meses_referencia(fechas: pd.Series, valores: pd.Series, corte: pd.Timestamp) -> list:
    """Las reseñas de cada mes del periodo de referencia actual (lista de arrays)."""
    f = al._fechas(fechas)
    ini_l = al._mes(corte, -al.VENTANA_LARGA)
    ini_r = al._mes(ini_l, -al.MESES_REFERENCIA)
    df = pd.DataFrame({"f": f.values, "v": pd.to_numeric(valores, errors="coerce").values})
    df = df.dropna()
    df = df[(df["f"] >= ini_r) & (df["f"] < ini_l)]
    por_mes = df.groupby(df["f"].dt.to_period("M"))["v"].apply(np.asarray)
    meses = pd.period_range(ini_r, ini_l - pd.Timedelta(days=1), freq="M")
    return [por_mes.get(m, np.array([])) for m in meses]


def _historia(bloques: list, rng: np.random.Generator, inicio: pd.Timestamp):
    """Una historia sin cambio: MESES_HISTORIA meses reales barajados con reemplazo."""
    fechas, valores = [], []
    for i in range(MESES_HISTORIA):
        b = bloques[rng.integers(len(bloques))]
        if len(b) == 0:
            continue
        mes = al._mes(inicio, i)
        fechas.append(np.full(len(b), mes + pd.Timedelta(days=14), dtype="datetime64[ns]"))
        valores.append(b)
    if not fechas:
        return pd.Series(dtype="datetime64[ns]"), pd.Series(dtype=float)
    return pd.Series(np.concatenate(fechas)), pd.Series(np.concatenate(valores))


def simular_serie(bloques: list, n_sim: int, rng: np.random.Generator,
                  sigma2_previa: float | None) -> dict:
    inicio = pd.Timestamp("2000-01-01")
    primer_corte = al._mes(inicio, al.MESES_REFERENCIA + al.VENTANA_LARGA)
    cuenta = {"normal": 0, "atencion": 0, "alerta": 0, "oportunidad": 0, "sin_datos": 0}
    anio_neg = anio_alerta = anio_cualquiera = 0
    for _ in range(n_sim):
        f, v = _historia(bloques, rng, inicio)
        estados = []
        for k in range(LECTURAS):
            corte = al._mes(primer_corte, k)
            ev = al.evaluar_serie(f, v, corte, sigma2_previa=sigma2_previa)
            estados.append(ev["estado"])
            cuenta[ev["estado"]] += 1
        anio_neg += any(e in NEGATIVOS for e in estados)
        anio_alerta += "alerta" in estados
        anio_cualquiera += any(e not in ("normal", "sin_datos") for e in estados)
    evaluadas = sum(cuenta.values()) - cuenta["sin_datos"]
    pct = (lambda x: 100 * x / evaluadas) if evaluadas else (lambda x: float("nan"))
    return {
        "lecturas_evaluadas": evaluadas,
        "pct_lectura_atencion": pct(cuenta["atencion"]),
        "pct_lectura_alerta": pct(cuenta["alerta"]),
        "pct_lectura_negativa": pct(cuenta["atencion"] + cuenta["alerta"]),
        "pct_lectura_oportunidad": pct(cuenta["oportunidad"]),
        "pct_anio_negativa": 100 * anio_neg / n_sim,
        "pct_anio_alerta": 100 * anio_alerta / n_sim,
        "pct_anio_cualquiera": 100 * anio_cualquiera / n_sim,
    }


def main(n_sim: int = 200) -> pd.DataFrame:
    r = etl.cargar_resenas()
    r = r[r["puntuacion"].notna()]
    corte = al.corte_mes_completo(r["fecha"])
    hoy = al.alertas_valoracion(r, corte)
    evaluables = hoy[hoy["estado"] != "sin_datos"]["ambito"].tolist()
    s2_marco = float(r["puntuacion"].var(ddof=1))
    rng = np.random.default_rng(SEMILLA)
    filas = []
    for ambito in evaluables:
        t0 = time.time()
        sub = r if ambito == al.DESTINO else r[r["bodega"] == ambito]
        bloques = _meses_referencia(sub["fecha"], sub["puntuacion"], corte)
        res = simular_serie(bloques, n_sim, rng,
                            None if ambito == al.DESTINO else s2_marco)
        res.update(ambito=ambito, resenas_referencia=int(sum(len(b) for b in bloques)),
                   n_simulaciones=n_sim)
        filas.append(res)
        print(f"{ambito[:40]:40s} {res['resenas_referencia']:5d} reseñas · "
              f"negativa/lectura {res['pct_lectura_negativa']:5.2f} % · "
              f"oportunidad/lectura {res['pct_lectura_oportunidad']:5.2f} % · "
              f"alguna negativa/año {res['pct_anio_negativa']:5.1f} %  ({time.time()-t0:.0f} s)")
    t = pd.DataFrame(filas)
    cols = ["ambito", "resenas_referencia", "n_simulaciones", "lecturas_evaluadas"]
    t = t[cols + [c for c in t.columns if c not in cols]]
    salida = config.DATOS_PROCESADO / "falsas_alarmas.csv"
    t.round(3).to_csv(salida, index=False)
    print(f"\nEscrito {salida}")
    return t


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 200)
