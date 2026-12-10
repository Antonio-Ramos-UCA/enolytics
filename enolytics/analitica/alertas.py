"""Motor de alertas estadísticas por serie (fase B del seminario Nexus, 04/12/2026).

Responde a «¿qué ha cambiado este mes?» sin IA generativa: compara el último tramo de cada
serie con SU PROPIA historia y la clasifica en cuatro estados.

    🟢 Normal       dentro de su comportamiento histórico
    🟡 Atención     desviación moderada a la baja
    🔴 Alerta       desviación elevada a la baja
    🔵 Oportunidad  mejora excepcional

Y, como en el seminario, codifica el TIPO de cambio (caída reciente, tendencia persistente…).

Diseño (cada decisión, con su porqué)
-------------------------------------
· **Umbrales por serie, no universales.** Nada de «±5 %»: cada serie se compara con su propia
  media y dispersión de referencia.
· **Dos ventanas.** Una larga (12 meses, neutra a la estacionalidad) y una corta (3 meses,
  comparada con LOS MISMOS MESES de la referencia, para no confundir temporada con cambio).
  Las dos juntas dan el tipo: si caen las dos, es persistente; si solo la corta, es reciente.
· **Referencia** = los 24 meses anteriores a la ventana larga. No se solapa con lo que se
  evalúa, así que una caída no «contamina» su propia vara de medir.
· **Gráfico de control con sobredispersión.** El estadístico es
      z = (media_ventana − media_ref) / √(τ²/k + σ²/n + τ²/k_ref + σ²/n_ref)
  Los dos primeros términos son la incertidumbre de la ventana; los dos últimos, la de la
  REFERENCIA, que también es una muestra (corregido el 04/12/2026: antes se trataba como
  exacta, y la simulación sin cambios reales daba a las bodegas un 7,5 % de falsas «atención»
  o «alerta» por lectura en vez de ~4 %; ver scripts/tasa_falsas_alarmas.py).
  σ²/n es el ruido de muestreo de n reseñas; τ² es la variación REAL entre meses (temporada,
  grupos, clima…), estimada en la referencia. Sin τ², con 300 reseñas al mes cualquier
  variación normal del Marco saltaría como alerta: las medias mensuales del Marco varían
  0,115★, más del doble de lo que explicaría el azar. Es la misma idea que el gráfico p′ de
  Laney (2002) para datos sobredispersos.
· **Límites clásicos de Shewhart:** 2σ (aviso) y 3σ (acción).
· **Relevancia práctica:** además de ser estadísticamente anómalo, el cambio debe superar
  MIN_DELTA. Una caída de 0,03★ puede ser «significativa» con mucha muestra y no importar a
  nadie.
· **Muestra mínima** en cada ventana y en la referencia. Sin muestra, el estado es «sin
  datos», nunca «normal»: no es lo mismo no ver un problema que no poder verlo.
· **Fecha de corte = último mes COMPLETO.** El corpus se actualiza el día 1, y un mes con una
  sola reseña no se puede comparar con nada.

Uso:
    from enolytics.analitica import alertas
    corte = alertas.corte_mes_completo(resenas["fecha"])
    tabla = alertas.alertas_valoracion(resenas, corte)
"""
from __future__ import annotations

import math

import pandas as pd

# --------------------------------------------------------------------------- #
# Parámetros (declarados; no se recalibran en silencio)
# --------------------------------------------------------------------------- #
VENTANA_LARGA = 12        # meses
VENTANA_CORTA = 3         # meses
MESES_REFERENCIA = 24     # meses anteriores a la ventana larga

MIN_N_LARGA = 20          # el mismo mínimo que la variación interanual de la ficha
MIN_N_CORTA = 10
MIN_N_REFERENCIA = 30
MIN_N_REF_ESTACIONAL = 15  # si los mismos meses de la referencia no llegan, se usa toda

# Regla de persistencia (las «reglas de rachas» de los gráficos de control): una señal
# (atención, alerta u oportunidad) solo se publica si la lectura del mes anterior ya apuntaba
# en la misma dirección. Un solo mes fuera de rango queda «sin confirmar»: se ve en la ficha
# de la bodega, pero el estado público sigue siendo normal y no genera recomendaciones.
# Decidida por Antonio el 04/12/2026, tras medir que una bodega estable recibía algún aviso
# negativo en el 18 % de los años (scripts/tasa_falsas_alarmas.py).
PERSISTENCIA = True

Z_AVISO = 2.0             # Shewhart: límite de aviso
Z_ACCION = 3.0            # Shewhart: límite de acción
MIN_DELTA = 0.10          # puntos en escala 1-5 (nota o sentimiento)

# Contracción de la dispersión hacia la del Marco (como una media bayesiana, pero de la
# varianza). Una bodega con casi todo 5★ en la referencia tiene σ ≈ 0, y entonces una sola
# reseña de 4★ «sería» una anomalía: en la validación retrospectiva daba falsas alarmas y
# z = −∞. Con PESO_PREVIA reseñas ficticias con la dispersión del Marco, eso desaparece y
# las series con mucha muestra apenas se mueven.
PESO_PREVIA = 30

# Índice mensual en base 100: media del mes / media del año base × 100. Base FIJA, como en
# los índices oficiales (INE): si se moviera cada año, la serie entera cambiaría de nivel cada
# enero y no se podrían comparar dos lecturas. 2025 es el último año completo al crearlo
# (04/12/2026), con 1.288 reseñas del Marco. Las notas se concentran cerca de 5★, así que el
# índice se mueve poco (desde 2024, entre 96 y 106): un punto de índice ≈ 0,047★.
ANIO_BASE_INDICE = 2025
MIN_N_BASE_INDICE = 30    # con menos reseñas en el año base no se construye el índice

MIN_RESENAS_MES_TAU = 5   # meses con menos reseñas no entran en la estimación de τ²
MIN_MESES_TAU = 6         # con menos meses válidos, τ² = 0 (no se puede estimar)

ESTADOS = {
    "alerta":      {"icono": "🔴", "etiqueta": "Alerta", "orden": 0,
                    "definicion": "desviación elevada a la baja"},
    "atencion":    {"icono": "🟡", "etiqueta": "Atención", "orden": 1,
                    "definicion": "desviación moderada a la baja"},
    "oportunidad": {"icono": "🔵", "etiqueta": "Oportunidad", "orden": 2,
                    "definicion": "mejora excepcional"},
    "normal":      {"icono": "🟢", "etiqueta": "Normal", "orden": 3,
                    "definicion": "dentro de su comportamiento histórico"},
    "sin_datos":   {"icono": "⚪", "etiqueta": "Sin muestra suficiente", "orden": 4,
                    "definicion": "no hay reseñas suficientes para evaluarla"},
}

TIPOS = {
    "A01": "Caída reciente",
    "A02": "Deterioro en el último año",
    "A03": "Tendencia persistente",
    "A04": "En recuperación",
    "O01": "Mejora reciente",
    "O02": "Mejora sostenida",
}
TIPOS_DEFINICION = {
    "A01": "los últimos 3 meses caen, el último año en conjunto todavía no",
    "A02": "el último año cae; no hay reseñas suficientes en los últimos 3 meses para "
           "saber si sigue",
    "A03": "caen a la vez el último año y los últimos 3 meses",
    "A04": "el último año cae, pero los últimos 3 meses ya están en su rango normal",
    "O01": "los últimos 3 meses mejoran de forma excepcional",
    "O02": "el último año mejora de forma excepcional",
}

_NEGATIVOS = ("alerta", "atencion")


# --------------------------------------------------------------------------- #
# Utilidades de fechas
# --------------------------------------------------------------------------- #
def _fechas(serie) -> pd.Series:
    """Fechas como datetime SIN zona horaria (las de Google vienen en UTC)."""
    f = pd.to_datetime(serie, errors="coerce", utc=True)
    return f.dt.tz_localize(None)


def corte_mes_completo(fechas) -> pd.Timestamp | None:
    """Primer día del mes de la reseña más reciente: la evaluación llega hasta el día antes.

    Así se excluye el mes en curso, que el día 1 tiene una o dos reseñas.
    """
    f = _fechas(pd.Series(fechas)).dropna()
    if f.empty:
        return None
    return f.max().to_period("M").start_time


def _mes(ts: pd.Timestamp, meses: int) -> pd.Timestamp:
    return ts + pd.DateOffset(months=meses)


def periodo_texto(ini: pd.Timestamp, fin: pd.Timestamp) -> str:
    """«dic 2025 – nov 2026» para un intervalo [ini, fin)."""
    meses = ["ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sep", "oct", "nov", "dic"]
    ult = fin - pd.Timedelta(days=1)
    return f"{meses[ini.month - 1]} {ini.year} – {meses[ult.month - 1]} {ult.year}"


# --------------------------------------------------------------------------- #
# Estadístico
# --------------------------------------------------------------------------- #
def _tau2(ref: pd.DataFrame, sigma2: float) -> float:
    """Variación real entre meses en la referencia (método de los momentos), ≥ 0."""
    g = ref.groupby(ref["f"].dt.to_period("M"))["v"].agg(["mean", "size"])
    g = g[g["size"] >= MIN_RESENAS_MES_TAU]
    if len(g) < MIN_MESES_TAU:
        return 0.0
    entre = float(g["mean"].var(ddof=1))
    ruido = float((sigma2 / g["size"]).mean())
    return max(0.0, entre - ruido)


def _estado(delta: float, z: float) -> str:
    if z <= -Z_ACCION and delta <= -MIN_DELTA:
        return "alerta"
    if z <= -Z_AVISO and delta <= -MIN_DELTA:
        return "atencion"
    if z >= Z_AVISO and delta >= MIN_DELTA:
        return "oportunidad"
    return "normal"


def _ventana(vent: pd.DataFrame, ref: pd.DataFrame, k: int, tau2: float,
             min_n: int, min_ref: int = MIN_N_REFERENCIA, s2: float | None = None) -> dict:
    """Compara una ventana de k meses con la referencia.

    `s2` es la varianza individual a usar (ya contraída); si no se da, la de `ref`.
    """
    n, n_ref = len(vent), len(ref)
    out = {"n": n, "n_ref": n_ref, "media": None, "media_ref": None,
           "delta": None, "z": None, "estado": "sin_datos"}
    if n < min_n or n_ref < min_ref:
        return out
    mu0 = float(ref["v"].mean())
    if s2 is None:
        s2 = float(ref["v"].var(ddof=1))
    media = float(vent["v"].mean())
    # La referencia también es una muestra: su incertidumbre entra en el error típico de la
    # diferencia. k_ref = meses con reseñas en la referencia (24 para la ventana larga; los
    # mismos meses del calendario de los dos años, unos 6, para la corta).
    k_ref = max(1, int(ref["f"].dt.to_period("M").nunique()))
    ee = math.sqrt(tau2 / k + s2 / n + tau2 / k_ref + s2 / n_ref)
    delta = media - mu0
    z = delta / ee if ee > 0 else (0.0 if delta == 0 else math.copysign(math.inf, delta))
    out.update(media=media, media_ref=mu0, delta=delta, z=z, estado=_estado(delta, z))
    return out


def _tipo(larga: str, corta: str, previa: str = "sin_datos") -> str | None:
    """Código del tipo de cambio a partir de los estados de las ventanas.

    `previa` es el estado de los 9 meses ANTERIORES a la ventana corta. Hace falta para
    distinguir lo persistente de lo reciente: una caída fuerte de 3 meses arrastra la media de
    12 meses, que los incluye, y sin esta ventana parecería que caen las dos.
    """
    if corta in _NEGATIVOS:
        if previa in _NEGATIVOS:
            return "A03"
        if previa in ("normal", "oportunidad"):
            return "A01"
        # Sin muestra en los 9 meses previos: se decide con la ventana larga.
        return "A03" if larga in _NEGATIVOS else "A01"
    if larga in _NEGATIVOS:
        return "A02" if corta == "sin_datos" else "A04"
    if larga == "oportunidad":
        return "O02"
    if corta == "oportunidad":
        return "O01"
    return None


def _estado_global(larga: str, corta: str, tipo: str | None) -> str:
    """El estado de la serie: el más grave de las dos ventanas, con dos matices."""
    if tipo == "A04":           # cayó en el año pero ya se ha recuperado: vigilar, no alarmar
        return "atencion"
    negs = [e for e in (larga, corta) if e in _NEGATIVOS]
    if negs:
        return min(negs, key=lambda e: ESTADOS[e]["orden"])
    if "oportunidad" in (larga, corta):
        return "oportunidad"
    if larga == "sin_datos" and corta == "sin_datos":
        return "sin_datos"
    return "normal"


def _sentido(estado: str) -> int:
    """−1 si es un aviso negativo, +1 si es oportunidad, 0 en otro caso."""
    return -1 if estado in _NEGATIVOS else (1 if estado == "oportunidad" else 0)


def evaluar_serie(fechas, valores, corte: pd.Timestamp,
                  sigma2_previa: float | None = None,
                  persistencia: bool | None = None) -> dict:
    """Evalúa la serie y, con la regla de persistencia, confirma la señal con el mes anterior.

    Si la lectura de `corte` da una señal y la de un mes antes no apunta en la misma
    dirección, el estado pasa a «normal» y la señal queda en `sin_confirmar` (y su tipo, en
    `tipo_sin_confirmar`). Sin señal, o confirmada, `sin_confirmar` es None.
    """
    ev = _evaluar_lectura(fechas, valores, corte, sigma2_previa)
    ev["sin_confirmar"] = ev["tipo_sin_confirmar"] = None
    usar = PERSISTENCIA if persistencia is None else persistencia
    sentido = _sentido(ev["estado"])
    if usar and sentido:
        previa = _evaluar_lectura(fechas, valores, _mes(corte, -1), sigma2_previa)
        if _sentido(previa["estado"]) != sentido:
            ev["sin_confirmar"], ev["tipo_sin_confirmar"] = ev["estado"], ev["tipo"]
            ev["estado"], ev["tipo"] = "normal", None
    return ev


def _evaluar_lectura(fechas, valores, corte: pd.Timestamp,
                     sigma2_previa: float | None = None) -> dict:
    """Evalúa una serie (una observación por reseña) en la fecha de corte.

    `corte` es exclusivo: la ventana larga va de corte−12 meses hasta el día anterior a
    `corte`. `sigma2_previa` es la varianza individual del conjunto (el Marco) hacia la que se
    contrae la de esta serie; si no se da, no se contrae. Devuelve el estado global, el tipo y
    el detalle de cada ventana.
    """
    df = pd.DataFrame({"f": _fechas(pd.Series(fechas)).values,
                       "v": pd.to_numeric(pd.Series(valores), errors="coerce").values})
    df = df.dropna()
    ini_l, ini_c = _mes(corte, -VENTANA_LARGA), _mes(corte, -VENTANA_CORTA)
    ini_r = _mes(ini_l, -MESES_REFERENCIA)

    ref = df[(df["f"] >= ini_r) & (df["f"] < ini_l)]
    larga = df[(df["f"] >= ini_l) & (df["f"] < corte)]
    corta = df[(df["f"] >= ini_c) & (df["f"] < corte)]

    s2 = float(ref["v"].var(ddof=1)) if len(ref) > 1 else 0.0
    if sigma2_previa is not None and len(ref) > 1:
        s2 = ((len(ref) - 1) * s2 + PESO_PREVIA * sigma2_previa) / (len(ref) - 1 + PESO_PREVIA)
    tau2 = _tau2(ref, s2) if len(ref) > 1 else 0.0

    # La ventana corta se compara con los MISMOS meses del calendario en la referencia.
    meses_c = set(corta["f"].dt.month) or {(_mes(ini_c, i)).month for i in range(VENTANA_CORTA)}
    ref_est = ref[ref["f"].dt.month.isin(meses_c)]
    estacional = len(ref_est) >= MIN_N_REF_ESTACIONAL
    ref_c = ref_est if estacional else ref

    v_l = _ventana(larga, ref, VENTANA_LARGA, tau2, MIN_N_LARGA, s2=s2)
    # La ventana corta toma el NIVEL de los mismos meses de la referencia, pero la DISPERSIÓN
    # de la referencia completa (más estable). Solo se evalúa si la referencia completa tiene
    # muestra; entonces basta el mínimo estacional para el subconjunto de esos meses.
    if len(ref) >= MIN_N_REFERENCIA:
        v_c = _ventana(corta, ref_c, VENTANA_CORTA, tau2, MIN_N_CORTA,
                       min_ref=MIN_N_REF_ESTACIONAL if estacional else MIN_N_REFERENCIA, s2=s2)
    else:
        v_c = _ventana(corta, ref_c, VENTANA_CORTA, tau2, MIN_N_CORTA, s2=s2)
    # Los 9 meses anteriores a la ventana corta: solo sirven para el TIPO (persistente o
    # reciente), no para el estado.
    previa = df[(df["f"] >= ini_l) & (df["f"] < ini_c)]
    v_p = _ventana(previa, ref, VENTANA_LARGA - VENTANA_CORTA, tau2, MIN_N_CORTA, s2=s2)
    tipo = _tipo(v_l["estado"], v_c["estado"], v_p["estado"])
    estado = _estado_global(v_l["estado"], v_c["estado"], tipo)

    return {
        "estado": estado, "tipo": tipo,
        "larga": v_l, "corta": v_c, "tau": math.sqrt(tau2),
        "referencia_estacional": estacional,
        "periodo_larga": periodo_texto(ini_l, corte),
        "periodo_corta": periodo_texto(ini_c, corte),
        "periodo_referencia": periodo_texto(ini_r, ini_l),
        "corte": corte,
    }


def _fila(ambito: str, serie: str, ev: dict) -> dict:
    """Aplana una evaluación para una tabla."""
    l, c = ev["larga"], ev["corta"]
    return {
        "ambito": ambito, "serie": serie, "estado": ev["estado"],
        "tipo": ev["tipo"], "tipo_texto": TIPOS.get(ev["tipo"], ""),
        "media_12m": l["media"], "ref_12m": l["media_ref"], "delta_12m": l["delta"],
        "z_12m": l["z"], "n_12m": l["n"],
        "media_3m": c["media"], "ref_3m": c["media_ref"], "delta_3m": c["delta"],
        "z_3m": c["z"], "n_3m": c["n"], "n_ref": l["n_ref"],
        "periodo_12m": ev["periodo_larga"], "periodo_3m": ev["periodo_corta"],
        "periodo_ref": ev["periodo_referencia"],
        "sin_confirmar": ev.get("sin_confirmar"),
        "tipo_sin_confirmar": ev.get("tipo_sin_confirmar"),
    }


def _ordenar(t: pd.DataFrame) -> pd.DataFrame:
    if t.empty:
        return t
    t = t.assign(_o=t["estado"].map(lambda e: ESTADOS[e]["orden"]))
    return t.sort_values(["_o", "z_12m"], na_position="last").drop(columns="_o") \
            .reset_index(drop=True)


# --------------------------------------------------------------------------- #
# Series concretas de ENOLYTICS
# --------------------------------------------------------------------------- #
DESTINO = "Marco de Jerez"
SERIE_VALORACION = "Valoración (★)"


def alertas_valoracion(resenas: pd.DataFrame, corte: pd.Timestamp | None = None,
                       incluir_bodegas: bool = True) -> pd.DataFrame:
    """Valoración media (1-5★) del Marco y de cada bodega, en la fecha de corte."""
    if resenas is None or resenas.empty or "puntuacion" not in resenas.columns:
        return pd.DataFrame()
    r = resenas[resenas["puntuacion"].notna()]
    corte = corte if corte is not None else corte_mes_completo(r["fecha"])
    if corte is None:
        return pd.DataFrame()
    filas = [_fila(DESTINO, SERIE_VALORACION, evaluar_serie(r["fecha"], r["puntuacion"], corte))]
    if incluir_bodegas and "bodega" in r.columns:
        s2_marco = float(r["puntuacion"].var(ddof=1))
        for bod, sub in r.groupby("bodega"):
            filas.append(_fila(bod, SERIE_VALORACION,
                               evaluar_serie(sub["fecha"], sub["puntuacion"], corte,
                                             sigma2_previa=s2_marco)))
    return _ordenar(pd.DataFrame(filas))


def alertas_atributos(sentimiento: pd.DataFrame, corte: pd.Timestamp,
                      bodega: str | None = None) -> pd.DataFrame:
    """Sentimiento (1-5) de cada atributo de la experiencia, del Marco o de una bodega.

    `sentimiento` debe traer las columnas atributo, sentimiento, fecha (y bodega si se filtra).
    """
    if sentimiento is None or sentimiento.empty or "fecha" not in sentimiento.columns:
        return pd.DataFrame()
    previa = sentimiento.groupby("atributo")["sentimiento"].var(ddof=1).to_dict()
    s = sentimiento
    if bodega is not None:
        s = s[s["bodega"] == bodega]
    ambito = bodega or DESTINO
    filas = [_fila(ambito, at, evaluar_serie(sub["fecha"], sub["sentimiento"], corte,
                                             sigma2_previa=previa.get(at) if bodega else None))
             for at, sub in s.groupby("atributo")]
    return _ordenar(pd.DataFrame(filas))


def resumen_estados(tabla: pd.DataFrame) -> dict:
    """Cuántas series hay en cada estado (para enseñar la distribución sin nombres)."""
    if tabla is None or tabla.empty:
        return {}
    return tabla["estado"].value_counts().to_dict()


# --------------------------------------------------------------------------- #
# Historia: el motor aplicado mes a mes (validación retrospectiva y gráficos)
# --------------------------------------------------------------------------- #
def historial(fechas, valores, desde: pd.Timestamp, hasta: pd.Timestamp,
              sigma2_previa: float | None = None) -> pd.DataFrame:
    """Evalúa la serie en cada corte mensual entre `desde` y `hasta` (ambos incluidos).

    En cada corte solo se usa la información anterior a esa fecha: es lo que habría dicho
    el motor ese mes. Sirve para comprobar cuándo habría saltado una alerta.
    """
    filas = []
    for corte in pd.date_range(desde, hasta, freq="MS"):
        ev = evaluar_serie(fechas, valores, corte, sigma2_previa=sigma2_previa)
        f = _fila("", "", ev)
        f["corte"] = corte
        filas.append(f)
    return pd.DataFrame(filas)


def serie_mensual(fechas, valores, corte: pd.Timestamp | None = None) -> pd.DataFrame:
    """Media y número de observaciones por mes (hasta el mes anterior al corte)."""
    df = pd.DataFrame({"f": _fechas(pd.Series(fechas)).values,
                       "v": pd.to_numeric(pd.Series(valores), errors="coerce").values}).dropna()
    if corte is not None:
        df = df[df["f"] < corte]
    g = df.groupby(df["f"].dt.to_period("M"))["v"].agg(["mean", "size"])
    g.index = g.index.to_timestamp()
    return g.rename(columns={"mean": "media", "size": "n"})


def media_base(fechas, valores, anio_base: int = ANIO_BASE_INDICE) -> float | None:
    """Media del año base del índice, o None si no llega a MIN_N_BASE_INDICE observaciones."""
    f = _fechas(pd.Series(fechas))
    v = pd.to_numeric(pd.Series(valores), errors="coerce")
    sel = v[(f.dt.year == anio_base).values].dropna()
    if len(sel) < MIN_N_BASE_INDICE:
        return None
    return float(sel.mean())


def a_indice(valor, base: float | None):
    """Pasa una media (o una serie de medias) a base 100. None si no hay base."""
    if base is None or base == 0 or valor is None:
        return None
    return valor / base * 100


def indice_mensual(fechas, valores, corte: pd.Timestamp | None = None,
                   anio_base: int = ANIO_BASE_INDICE) -> tuple[pd.DataFrame, float | None]:
    """Serie mensual en base 100 (año base = 100) y la media del año base.

    Devuelve la tabla de `serie_mensual` con una columna más, `indice`. Si el año base no
    tiene muestra suficiente, la columna queda vacía y la base es None.
    """
    m = serie_mensual(fechas, valores, corte)
    base = media_base(fechas, valores, anio_base)
    m["indice"] = a_indice(m["media"], base) if base is not None else float("nan")
    return m, base


def _hay(x) -> bool:
    return x is not None and not (isinstance(x, float) and math.isnan(x))


def texto_alerta(fila: dict | pd.Series, escala: str = "★", plano: bool = False) -> str:
    """Una frase legible con el estado, el tipo y las cifras que lo sostienen.

    `plano=True` quita el icono y las negritas (para el diagnóstico de una recomendación,
    que también va al PDF).
    """
    e = ESTADOS[fila["estado"]]
    if fila["estado"] == "sin_datos":
        return f"{e['etiqueta']}." if plano else f"{e['icono']} {e['etiqueta']}."
    partes = [f"{e['etiqueta']}" if plano else f"{e['icono']} **{e['etiqueta']}**"]
    if _hay(fila.get("tipo")):
        partes[0] += f" ({TIPOS[fila['tipo']].lower()})" if plano else f" · {TIPOS[fila['tipo']]}"
    partes[0] += "."

    def _num(x):
        return f"{x:.2f}".replace(".", ",")

    if _hay(fila.get("media_12m")):
        partes.append(f"Últimos 12 meses ({fila['periodo_12m']}): {_num(fila['media_12m'])}{escala} "
                      f"con {int(fila['n_12m'])} reseñas, frente a {_num(fila['ref_12m'])}{escala} "
                      f"de referencia ({fila['periodo_ref']}); "
                      f"{'+' if fila['delta_12m'] >= 0 else '−'}{_num(abs(fila['delta_12m']))}.")
    if _hay(fila.get("media_3m")):
        partes.append(f"Últimos 3 meses: {_num(fila['media_3m'])}{escala} "
                      f"({int(fila['n_3m'])} reseñas), frente a {_num(fila['ref_3m'])}{escala} "
                      f"en los mismos meses de la referencia.")
    elif _hay(fila.get("n_3m")):
        n3 = int(fila["n_3m"])
        partes.append(f"Últimos 3 meses: {'ninguna reseña' if n3 == 0 else 'solo una reseña' if n3 == 1 else f'solo {n3} reseñas'}, "
                      f"insuficiente para evaluarlos (mínimo {MIN_N_CORTA}).")
    if _hay(fila.get("sin_confirmar")):
        s = ESTADOS[fila["sin_confirmar"]]["etiqueta"].lower()
        t = f" ({TIPOS[fila['tipo_sin_confirmar']].lower()})" \
            if _hay(fila.get("tipo_sin_confirmar")) else ""
        aviso = (f"Señal de {s}{t} sin confirmar: este mes sale fuera de su rango, el anterior "
                 "no. Se publicará si se repite el mes que viene.")
        partes.append(aviso if plano else f"*{aviso}*")
    return " ".join(partes)
