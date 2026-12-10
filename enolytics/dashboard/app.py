"""Cuadro de mando ENOLYTICS (Streamlit) — versión inicial.

Ya operativo con el catálogo de bodegas: mapa, tabla y ficha de detalle, con las
dos vistas por rol previstas (Bodega / Gestor de destino). Los módulos de reseñas,
NLP e IPA se irán integrando aquí a medida que se desarrollen.

Ejecutar desde la raíz del proyecto:
    python3 -m streamlit run enolytics/dashboard/app.py
"""
from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd
import streamlit as st

# Permite ejecutar con `streamlit run` resolviendo el paquete enolytics
sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))


# --------------------------------------------------------------------------- #
# Módulos propios siempre al día, sin Reboot
# --------------------------------------------------------------------------- #
# Streamlit vuelve a ejecutar este archivo en cada visita, pero los `import` de abajo
# reutilizan lo que ya está en memoria (`sys.modules`). Al publicar en Streamlit Cloud,
# `app.py` salía nuevo y `recomendaciones.py` seguía siendo el viejo: el 04/12/2026 eso
# rompió las tarjetas (`AttributeError` en `reco.EVIDENCIA`) hasta hacer Reboot.
# Aquí, si algún archivo del paquete `enolytics` ha cambiado en disco desde que se
# cargó, se descartan TODOS los módulos del paquete (dependen unos de otros) y la caché
# de datos, que se calculó con el código viejo. Es una docena de `stat` por visita.
# El estado vive en `sys`, que es lo único que sobrevive entre ejecuciones del script.
def _revisar_modulos_propios(solo_anotar: bool = False) -> None:
    """Descarta los módulos propios si alguno cambió; con `solo_anotar`, solo apunta fechas."""
    import os
    import threading

    vistos: dict = sys.__dict__.setdefault("_enolytics_mtimes", {})
    cerrojo = sys.__dict__.setdefault("_enolytics_cerrojo", threading.Lock())

    def _propios():
        return [n for n in sys.modules if n == "enolytics" or n.startswith("enolytics.")]

    with cerrojo:
        cambiado = False
        for nombre in _propios():
            archivo = getattr(sys.modules.get(nombre), "__file__", None)
            if not archivo:
                continue
            try:
                instante = os.path.getmtime(archivo)
            except OSError:
                cambiado = True
                break
            if vistos.setdefault(archivo, instante) != instante:
                cambiado = True
                break
        if cambiado and not solo_anotar:
            for nombre in _propios():
                del sys.modules[nombre]
            vistos.clear()
            st.cache_data.clear()


_revisar_modulos_propios()

import plotly.express as px  # noqa: E402
import plotly.graph_objects as go  # noqa: E402 (grafo de co-ocurrencias)

from enolytics import config  # noqa: E402
from enolytics.etl import resenas as etl_resenas  # noqa: E402
from enolytics.nlp import analisis as nlp  # noqa: E402
from enolytics.nlp import idioma as nlp_idioma  # noqa: E402 (solo nombres; no usa langdetect)
from enolytics.nlp import sentimiento as sentimiento_nlp  # noqa: E402 (solo lee el CSV)
from enolytics.analitica import ipa as modelo_ipa  # noqa: E402
from enolytics.analitica import recomendaciones as reco  # noqa: E402
from enolytics.analitica import alertas as alertas_mod  # noqa: E402
from enolytics.analitica import reputacion as rep  # noqa: E402
from enolytics.analitica import coocurrencia as cooc  # noqa: E402
from enolytics.analitica import competidores as competi  # noqa: E402 (solo lee CSV)
from enolytics.dashboard import estilo  # noqa: E402

# Apunta la fecha de lo recién importado, para detectar el próximo cambio.
_revisar_modulos_propios(solo_anotar=True)


# --------------------------------------------------------------------------- #
# Gráficos con la identidad de ENOLYTICS (sustituyen a los st.*_chart planos)
# --------------------------------------------------------------------------- #
def barras(datos, titulo: str = "", horizontal: bool = False, color=None,
           alto: int = 300, formato: str | None = None, destacar: str | None = None):
    """Gráfico de barras con el estilo de la casa. `datos`: Series (índice = categoría).

    `destacar`: categoría a resaltar (p. ej. "Marco de Jerez"). El resto queda en un tono
    apagado — patrón *foco + contexto*: el ojo va solo a lo que importa. El color sigue a la
    **entidad**, no a su puesto en el ranking.
    """
    if datos is None or len(datos) == 0:
        return
    d = datos.dropna()
    if d.empty:
        return

    etiquetas = [str(i) for i in d.index]
    if destacar is not None:
        colores = [estilo.SERIES[0] if destacar.lower() in e.lower() else estilo.CONTEXTO
                   for e in etiquetas]
    elif color is not None:
        colores = color
    else:
        colores = estilo.SERIES[0]

    if horizontal:
        orden = d.sort_values()
        etiquetas = [str(i) for i in orden.index]
        if destacar is not None:
            colores = [estilo.SERIES[0] if destacar.lower() in e.lower() else estilo.CONTEXTO
                       for e in etiquetas]
        fig = px.bar(x=orden.values, y=etiquetas, orientation="h")
        plantilla = "<b>%{y}</b><br>%{x:,.0f}<extra></extra>"
    else:
        fig = px.bar(x=etiquetas, y=d.values)
        plantilla = "<b>%{x}</b><br>%{y:,.0f}<extra></extra>"

    fig.update_traces(marker_color=colores, marker_line_width=0, hovertemplate=plantilla)
    # Marcas finas: la barra no debe engordar hasta tocar a su vecina.
    fig.update_layout(title=titulo, bargap=0.45)
    if formato:
        fig.update_traces(texttemplate=formato, textposition="outside",
                          textfont=dict(size=11, color=estilo.INK_SUAVE))
    st.plotly_chart(estilo.figura(fig, alto=alto, leyenda=False), use_container_width=True)


def lineas(datos, titulo: str = "", alto: int = 320):
    """Gráfico de líneas multi-serie. `datos`: DataFrame (índice = eje X, columnas = series)."""
    if datos is None or len(datos) == 0:
        return
    fig = px.line(datos, color_discrete_sequence=estilo.SERIES)
    fig.update_traces(line=dict(width=2), hovertemplate="%{y:,.0f}<extra>%{fullData.name}</extra>")
    fig.update_layout(title=titulo, hovermode="x unified")

    # Si el eje X son años enteros, forzar marcas de año en año: si no, Plotly los trata
    # como números continuos e inventa medios años ("2.022,5"), que no existen.
    idx = getattr(datos, "index", None)
    if idx is not None and pd.api.types.is_integer_dtype(idx):
        fig.update_xaxes(dtick=1, tickformat="d")

    n_series = datos.shape[1] if hasattr(datos, "shape") and len(datos.shape) > 1 else 1
    st.plotly_chart(estilo.figura(fig, alto=alto, leyenda=n_series > 1),
                    use_container_width=True)


st.set_page_config(page_title="ENOLYTICS — Marco de Jerez", page_icon="🍷", layout="wide")


@st.cache_data
def cargar_bodegas() -> pd.DataFrame:
    if not config.CATALOGO_CSV.exists():
        return pd.DataFrame()
    df = pd.read_csv(config.CATALOGO_CSV)
    for col in ("gps_lat", "gps_lon"):
        df[col] = pd.to_numeric(df[col], errors="coerce")
    return df


@st.cache_data
def cargar_resenas() -> pd.DataFrame:
    return etl_resenas.cargar_resenas()


@st.cache_data
def cargar_censo() -> pd.DataFrame:
    return etl_resenas.cargar_censo()


@st.cache_data
def cargar_resenas_anotadas() -> pd.DataFrame:
    """Reseñas con sentimiento y atributos detectados (se calcula una vez)."""
    r = etl_resenas.cargar_resenas()
    return nlp.anotar_resenas(r) if not r.empty else pd.DataFrame()


@st.cache_data
def cargar_prca() -> pd.DataFrame:
    """Importancia por IMPACTO (regresión PRCA) + Kano, precalculada en local.

    Ver enolytics/analitica/prca.py. Columnas: ambito, atributo, importancia, desempeno,
    kano, lambda_kano, beta_penalty, beta_reward, menciones. El dashboard SOLO lee este CSV.
    """
    ruta = config.DATOS_PROCESADO / "prca_kano.csv"
    return pd.read_csv(ruta) if ruta.exists() else pd.DataFrame()


def ipa_desde_prca(ambito: str) -> pd.DataFrame:
    """Tabla IPA con la importancia REAL (impacto en la satisfacción), no la frecuencia.

    La importancia sale de la regresión PRCA —cuánto mueve la nota global el sentimiento
    hacia el atributo— y el desempeño, del sentimiento por atributo (BERT), no de las
    estrellas de la visita entera. Es lo que corrige el "consejo invertido": «Organización»
    y «Precio», poco mencionados pero de gran impacto, dejan de caer en "Baja prioridad".

    `ambito` = "Marco de Jerez" (destino) o el nombre exacto de una bodega. Devuelve vacío
    si esa bodega no tenía muestra suficiente para una regresión (se usa el IPA clásico).
    """
    prca = cargar_prca()
    if prca.empty:
        return pd.DataFrame()
    sub = prca[prca["ambito"] == ambito]
    if len(sub) < 3:
        return pd.DataFrame()
    registros = [{"atributo": r["atributo"], "importancia": r["importancia"],
                  "desempeno": r["desempeno"]} for _, r in sub.iterrows()]
    puntos = modelo_ipa.calcular_ipa(registros)
    extra = sub.set_index("atributo")
    tiene_perfil = "perfil" in sub.columns
    return pd.DataFrame([{
        "atributo": p.atributo, "importancia": p.importancia,
        "desempeno": p.desempeno, "cuadrante": p.etiqueta,
        "menciones": int(extra.loc[p.atributo, "menciones"]),
        "perfil": extra.loc[p.atributo, "perfil"] if tiene_perfil else None,
        "perfil_pos": extra.loc[p.atributo, "perfil_pos"] if tiene_perfil else None,
    } for p in puntos])


def atributos_omitidos(an: pd.DataFrame) -> list[tuple[str, int]]:
    """Atributos descartados por muestra insuficiente, para poder DECIRLO en pantalla.

    Descartar en silencio es lo que hacía que "Entorno y viñedo" apareciera con 5,000★
    calculados sobre 6 reseñas. Se omite, pero se avisa de qué se ha omitido.
    """
    completa = nlp.tabla_importancia_desempeno(an, min_menciones=1)
    if completa.empty:
        return []
    pocos = completa[completa["importancia"] < nlp.MIN_MENCIONES]
    return [(r["atributo"], int(r["importancia"])) for _, r in pocos.iterrows()]


def aviso_omitidos(an: pd.DataFrame) -> None:
    """Pinta el aviso de atributos omitidos por muestra insuficiente."""
    om = atributos_omitidos(an)
    if om:
        detalle = " · ".join(f"{a} ({n})" for a, n in om)
        st.caption(f"⚠️ Omitidos por muestra insuficiente (menos de {nlp.MIN_MENCIONES} "
                   f"reseñas, su media no sería fiable): {detalle}")


@st.cache_data
def cargar_sentimiento() -> pd.DataFrame:
    """Sentimiento por (reseña, atributo) con la fecha añadida. Base del IPCA/DIPCA por sentimiento.

    `sentimiento_atributos.csv` no trae fecha; se une por `resena_id` con las reseñas. Así el
    IPCA compara el sentimiento de la bodega con el del RESTO del Marco (no el todo, que la
    incluiría), y el DIPCA puede partir por periodos.
    """
    s = sentimiento_nlp.cargar()
    if s.empty:
        return s
    res = etl_resenas.cargar_resenas()
    cols = ["resena_id", "fecha"] + [c for c in ("segmento_idioma",) if c in res.columns]
    return s.merge(res[cols], on="resena_id", how="left")


# Reseñas mínimas por atributo para comparar sin ruido (mismo criterio, 8, que el resto).
MIN_MENCIONES_IPCA = 8


def _perf_sent(sub: pd.DataFrame, min_menciones: int = MIN_MENCIONES_IPCA) -> pd.Series:
    """Sentimiento medio por atributo de un subconjunto, exigiendo un mínimo de reseñas."""
    g = sub.groupby("atributo")["sentimiento"].agg(["mean", "size"])
    return g[g["size"] >= min_menciones]["mean"]


_COLS_EVOL = ["periodo", "atributo", "menciones", "desempeno"]


def evolucion_sentimiento(nombre: str | None = None, freq: str = "Y",
                          min_menciones: int = 8) -> pd.DataFrame:
    """Evolución temporal del SENTIMIENTO por atributo (base del DIPA por sentimiento).

    Mismas columnas que `nlp.evolucion_atributos` (periodo, atributo, menciones, desempeno),
    pero `desempeno` es el sentimiento medio (1-5), no la nota media. Si se pasa `nombre`, se
    limita a esa bodega. Se descartan las celdas periodo-atributo con muy pocas reseñas.
    """
    sent = cargar_sentimiento()
    if sent.empty or "fecha" not in sent.columns:
        return pd.DataFrame(columns=_COLS_EVOL)
    s = sent[sent["fecha"].notna()].copy()
    if nombre is not None:
        s = s[s["bodega"] == nombre]
    if s.empty:
        return pd.DataFrame(columns=_COLS_EVOL)
    fechas = pd.to_datetime(s["fecha"], errors="coerce").dt.tz_localize(None)
    s = s.assign(periodo=fechas.dt.to_period(freq).dt.to_timestamp())
    s = s[s["periodo"].notna()]
    g = (s.groupby(["periodo", "atributo"])
           .agg(menciones=("resena_id", "count"), desempeno=("sentimiento", "mean"))
           .reset_index())
    g = g[g["menciones"] >= min_menciones]
    g["desempeno"] = g["desempeno"].round(3)
    return g.sort_values(["atributo", "periodo"])


def ipca_desde_sentimiento(nombre: str) -> pd.DataFrame:
    """IPCA por SENTIMIENTO: la bodega frente al RESTO del Marco (excluyéndola).

    Rendimiento = sentimiento hacia el atributo (no estrellas). Importancia = impacto (PRCA).
    La banda de indiferencia se recalibra para la escala del sentimiento.
    """
    sent = cargar_sentimiento()
    prca = cargar_prca()
    if sent.empty or prca.empty:
        return pd.DataFrame()
    imp = prca[prca["ambito"] == nombre].set_index("atributo")["importancia"]
    if imp.empty:  # bodega sin PRCA: no se compara (coherente con solo-método-bueno)
        return pd.DataFrame()
    foc = _perf_sent(sent[sent["bodega"] == nombre])
    resto = _perf_sent(sent[sent["bodega"] != nombre])
    registros = [{"atributo": a, "importancia": float(imp.get(a, 0.0)), "desempeno": float(foc[a])}
                 for a in foc.index if a in resto.index and a in imp.index]
    if len(registros) < 3:
        return pd.DataFrame()
    comp_perf = {a: float(resto[a]) for a in resto.index}
    puntos = modelo_ipa.calcular_ipca(registros, comp_perf,
                                      banda=modelo_ipa.BANDA_INDIFERENCIA_SENT)
    return pd.DataFrame([{
        "atributo": p.atributo, "importancia": p.importancia,
        "Esta bodega": p.desempeno_focal, "Media del Marco": p.desempeno_competencia,
        "brecha": p.brecha, "cuadrante": p.etiqueta,
    } for p in puntos])


def dipca_desde_sentimiento(nombre: str, min_resenas: int = 60) -> pd.DataFrame:
    """DIPCA por SENTIMIENTO: evolución de la brecha de la bodega vs. el RESTO del Marco."""
    sent = cargar_sentimiento()
    if sent.empty:
        return pd.DataFrame()
    sent = sent[sent["fecha"].notna()].copy()
    sent["fecha"] = pd.to_datetime(sent["fecha"], errors="coerce").dt.tz_localize(None)
    foc = sent[sent["bodega"] == nombre]
    if foc["resena_id"].nunique() < min_resenas:
        return pd.DataFrame()
    corte = foc["fecha"].median()

    def _brechas(hasta_corte: bool):
        cond = (sent["fecha"] <= corte) if hasta_corte else (sent["fecha"] > corte)
        periodo = sent[cond]
        fp = _perf_sent(periodo[periodo["bodega"] == nombre])
        rp = _perf_sent(periodo[periodo["bodega"] != nombre])
        return {a: round(float(fp[a] - rp[a]), 3) for a in fp.index if a in rp.index}

    bi = _brechas(True)
    bf = _brechas(False)
    filas = modelo_ipa.calcular_dipca(bi, bf)
    if not filas:
        return pd.DataFrame()
    df_out = pd.DataFrame(filas)
    df_out.attrs["corte"] = corte.date().isoformat()
    return df_out


# Nº mínimo de reseñas por (año, atributo) para que la evolución de UNA bodega no sea ruido.
# Mismo criterio (8) que MIN_MENCIONES en el resto del análisis. Da DIPA útil en 16 bodegas.
MIN_MENCIONES_DIPA_BOD = 8


def dipa_bodega(nombre: str, min_menciones: int = MIN_MENCIONES_DIPA_BOD) -> pd.DataFrame:
    """DIPA de una bodega: evolución anual del SENTIMIENTO de sus atributos.

    Usa `evolucion_sentimiento` (sentimiento por atributo, no estrellas). Solo devuelve
    atributos presentes en **≥2 años** con muestra suficiente cada uno; si no hay ninguno,
    devuelve vacío (la mayoría de bodegas no tiene historia bastante).
    """
    ev = evolucion_sentimiento(nombre, freq="Y", min_menciones=min_menciones)
    if ev.empty:
        return pd.DataFrame()
    con_2 = ev.groupby("atributo")["periodo"].nunique()
    validos = con_2[con_2 >= 2].index
    return ev[ev["atributo"].isin(validos)]


def figura_ipca(tabla: pd.DataFrame):
    """Gráfico IPCA: importancia (x) vs brecha frente al Marco (y)."""
    umbral_imp = tabla["importancia"].mean()
    fig = px.scatter(
        tabla, x="importancia", y="brecha", text="atributo",
        color="cuadrante", size="importancia", size_max=40,
        labels={"importancia": "Importancia (impacto en la satisfacción)",
                "brecha": "Brecha de sentimiento vs Marco (+ mejor / − peor)"},
    )
    fig.add_hline(y=0, line_color="gray")
    fig.add_vline(x=umbral_imp, line_dash="dash", line_color="gray")
    fig.update_traces(textposition="top center")
    fig.update_layout(height=480, legend_title_text="Situación")
    return fig


def figura_ipa(tabla: pd.DataFrame, metodo: str = "prca"):
    """Construye el gráfico de cuadrantes IPA (scatter con líneas de umbral).

    `metodo`: "prca" (importancia = impacto en la satisfacción, desempeño = sentimiento por
    atributo) o "frecuencia" (importancia = nº menciones, desempeño = nota media) para el
    respaldo de bodegas sin muestra suficiente.
    """
    if metodo == "prca":
        lab_imp = "Importancia (impacto en la satisfacción)"
        lab_des = "Desempeño (sentimiento hacia el atributo, 1-5)"
    else:
        lab_imp = "Importancia (nº menciones)"
        lab_des = "Desempeño (nota media, 1-5)"
    umbral_imp = tabla["importancia"].mean()
    umbral_des = tabla["desempeno"].mean()
    fig = px.scatter(
        tabla, x="importancia", y="desempeno", text="atributo",
        color="cuadrante", size="importancia", size_max=40,
        labels={"importancia": lab_imp, "desempeno": lab_des},
    )
    fig.add_hline(y=umbral_des, line_dash="dash", line_color="gray")
    fig.add_vline(x=umbral_imp, line_dash="dash", line_color="gray")
    fig.update_traces(textposition="top center")
    fig.update_layout(height=480, legend_title_text="Cuadrante")
    return fig


def figura_perfil(tabla: pd.DataFrame):
    """Espectro higiene ↔ deleite de los atributos (posición RELATIVA dentro del ámbito).

    No es la clasificación absoluta de Kano (que el efecto techo hace inservible), sino el
    orden robusto: a la izquierda, atributos que sólo evitan quejas; a la derecha, los que
    de verdad crean satisfacción. El tamaño del punto es la importancia (impacto).
    """
    t = tabla.sort_values("perfil_pos")
    fig = px.scatter(
        t, x="perfil_pos", y="atributo", size="importancia", size_max=30,
        color="perfil_pos", color_continuous_scale=estilo.SECUENCIAL,
        # Nombres de verdad, no cadenas vacías: los ejes los quita `estilo.figura`, pero
        # esto es lo que se lee al pasar el ratón por encima.
        labels={"perfil_pos": "Perfil (higiénico ↔ deleitador)", "atributo": "Atributo",
                "importancia": "Importancia (impacto)"},
    )
    fig.update_traces(marker=dict(line=dict(width=1, color="#fff")))
    fig.update_yaxes(categoryorder="array", categoryarray=list(t["atributo"]))
    fig.update_xaxes(range=[-0.08, 1.08], showticklabels=False)
    fig.update_coloraxes(showscale=False)
    fig.add_annotation(x=0, y=1.12, yref="paper", text="◀ Higiénico<br><sub>evita quejas</sub>",
                       showarrow=False, font=dict(size=11, color=estilo.INK_TENUE), align="left")
    fig.add_annotation(x=1, y=1.12, yref="paper",
                       text="Deleitador ▶<br><sub>crea satisfacción</sub>",
                       showarrow=False, font=dict(size=11, color=estilo.INK_TENUE), align="right")
    return estilo.figura(fig, alto=290, leyenda=False)


def figura_red_coocurrencia(pares: pd.DataFrame, marginales: dict, atributos: list,
                            valor: str = "coocurrencias"):
    """Grafo de red de co-ocurrencias de atributos (método co-word).

    Nodos = atributos (tamaño = cuánto se mencionan). Aristas = vínculo entre dos atributos
    (grosor/opacidad = fuerza). Layout circular, determinista y sin dependencias de servidor.
    `valor`: 'coocurrencias' (bruto) o 'equivalencia' (Callon, normalizado).
    """
    import math
    n = len(atributos)
    pos = {a: (math.cos(2 * math.pi * i / n - math.pi / 2),
               math.sin(2 * math.pi * i / n - math.pi / 2)) for i, a in enumerate(atributos)}
    fig = go.Figure()
    vmax = float(pares[valor].max()) if not pares.empty else 1.0
    fmt = (lambda v: f"{int(v)} reseñas") if valor == "coocurrencias" else (lambda v: f"{v:.3f}")
    # Aristas (una traza por par, para poder variar el grosor)
    for _, r in pares.iterrows():
        a, b, v = r["atributo_a"], r["atributo_b"], r[valor]
        if v <= 0 or a not in pos or b not in pos:
            continue
        frac = v / vmax if vmax else 0
        if frac < 0.05:            # oculta vínculos casi nulos para no saturar
            continue
        (x0, y0), (x1, y1) = pos[a], pos[b]
        fig.add_trace(go.Scatter(
            x=[x0, x1], y=[y0, y1], mode="lines",
            line=dict(width=1 + 11 * frac, color=f"rgba(140,47,57,{0.12 + 0.55 * frac:.3f})"),
            hoverinfo="text", text=f"{a} ↔ {b}<br>{fmt(v)}", showlegend=False))
    # Nodos (marcadores en el círculo; tamaño = cuánto se menciona el atributo)
    mmax = max(marginales.values()) if marginales else 1
    fig.add_trace(go.Scatter(
        x=[pos[a][0] for a in atributos], y=[pos[a][1] for a in atributos],
        mode="markers",
        marker=dict(size=[18 + 34 * (marginales.get(a, 0) / mmax) for a in atributos],
                    color=estilo.TINTO, line=dict(width=2, color="#fff"), opacity=0.92),
        hovertext=[f"{a}<br>{marginales.get(a, 0)} reseñas" for a in atributos],
        hoverinfo="text", showlegend=False))
    # Etiquetas FUERA del nodo (en un anillo un poco mayor), para que siempre se lean
    fig.add_trace(go.Scatter(
        x=[pos[a][0] * 1.28 for a in atributos], y=[pos[a][1] * 1.28 for a in atributos],
        mode="text", text=[a.replace(" y ", "<br>y ") for a in atributos],
        textfont=dict(size=11, color=estilo.INK), hoverinfo="skip", showlegend=False))
    fig.update_xaxes(visible=False, range=[-1.75, 1.75])
    fig.update_yaxes(visible=False, range=[-1.55, 1.55], scaleanchor="x", scaleratio=1)
    return estilo.figura(fig, alto=500, leyenda=False)


@st.cache_data
def cargar_coocurrencia() -> dict:
    """Co-ocurrencias de atributos (todas / positivas / negativas). Ver analitica/coocurrencia."""
    an = cargar_resenas_anotadas()
    return cooc.por_sentimiento(an) if not an.empty else {}


@st.cache_data
def cargar_competidores():
    """Competidores directos por bodega (Zhou et al., 2026), precalculado. Solo lee CSV."""
    return competi.cargar()


# Tipo de competidor (Kamensky) → icono, color y explicación en llano.
KAMENSKY = {
    "Core":      ("🎯", estilo.ESTADO["critico"],  "mismo cliente y recursos semejantes: competencia directa"),
    "Sustituto": ("🔄", estilo.ESTADO["atencion"], "mismo cliente, con una oferta distinta"),
    "Marginal":  ("➖", estilo.ESTADO["mejorable"], "recursos semejantes, dirigidos a otro cliente"),
    "Potencial": ("🌱", estilo.ESTADO["ok"],       "hoy distinto en cliente y recursos: conviene vigilarlo"),
}


def figura_terreno_competitivo(sub: pd.DataFrame):
    """Mapa de terreno competitivo (Kamensky): distancia de mercado (x) vs de recursos (y).

    Dos cuidados que vienen de la revisión de Paula (observaciones 11 y 16):

    · La leyenda muestra **siempre los cuatro tipos**, aunque alguno esté vacío. El pie del
      gráfico promete que «las líneas separan los cuatro tipos», y antes solo aparecían los
      que tenían a alguien dentro: el lector contaba dos donde se le anunciaban cuatro. Que
      una bodega no tenga ningún rival de núcleo **es información**, y así se ve.

    · El globo se compone a mano. Antes heredaba las columnas internas del DataFrame —salía
      un `icono=🔄` y los nombres de los ejes con sus flechas— y los números iban desnudos,
      sin decir que son distancias de 0 a 1.
    """
    umc = float(sub["umbral_mc"].iloc[0])
    urs = float(sub["umbral_rs"].iloc[0])
    sub = sub.assign(icono=sub["tipo"].map(lambda t: KAMENSKY[t][0]),
                     explica=sub["tipo"].map(lambda t: KAMENSKY[t][2]))
    fig = px.scatter(sub, x="dist_mercado", y="dist_recursos", color="tipo",
                     text="icono", hover_name="competidor",
                     custom_data=["tipo", "explica", "dist_mercado", "dist_recursos"],
                     category_orders={"tipo": list(KAMENSKY)},
                     color_discrete_map={t: KAMENSKY[t][1] for t in KAMENSKY},
                     labels={"dist_mercado": "◀ mismo cliente · distinto cliente ▶",
                             "dist_recursos": "◀ recursos parecidos · recursos distintos ▶",
                             "tipo": "Tipo de competidor"})
    fig.update_traces(hovertemplate=(
        "<b>%{hovertext}</b><br>"
        "%{customdata[0]} · %{customdata[1]}<br>"
        "Distancia de mercado: %{customdata[2]:.2f}<br>"
        "Distancia de recursos: %{customdata[3]:.2f}"
        "<extra></extra>"))
    # Los tipos sin ningún competidor entran como traza vacía, solo para la leyenda.
    presentes = set(sub["tipo"])
    for t in KAMENSKY:
        if t not in presentes:
            fig.add_trace(go.Scatter(x=[None], y=[None], mode="markers", name=f"{t} (0)",
                                     marker=dict(size=14, color=KAMENSKY[t][1], opacity=0.35),
                                     hoverinfo="skip", showlegend=True))
    fig.add_vline(x=umc, line_dash="dash", line_color=estilo.INK_TENUE)
    fig.add_hline(y=urs, line_dash="dash", line_color=estilo.INK_TENUE)
    fig.update_traces(textposition="middle center", textfont=dict(size=15),
                      marker=dict(size=26, opacity=0.85, line=dict(width=1, color="#fff")))
    # Ejes normales: distancia baja (más parecido) = izquierda/abajo, como dicen las etiquetas.
    # Aquí el eje ES la explicación (`ejes=True`): sin rótulo, el mapa se queda en números
    # sueltos entre 0,16 y 0,3 que no significan nada para un bodeguero.
    return estilo.figura(fig, alto=380, titulo_leyenda="Tipo de competidor", ejes=True)


@st.cache_data
def cargar_oferta() -> pd.DataFrame:
    ruta = config.DATOS_PROCESADO / "oferta_enoturistica.csv"
    return pd.read_csv(ruta) if ruta.exists() else pd.DataFrame()


@st.cache_data
def cargar_sostenibilidad() -> pd.DataFrame:
    ruta = config.DATOS_PROCESADO / "sostenibilidad.csv"
    return pd.read_csv(ruta) if ruta.exists() else pd.DataFrame()


@st.cache_data
def cargar_auditoria() -> pd.DataFrame:
    ruta = config.DATOS_PROCESADO / "auditoria_web.csv"
    return pd.read_csv(ruta) if ruta.exists() else pd.DataFrame()


@st.cache_data
def cargar_accesibilidad() -> pd.DataFrame:
    ruta = config.DATOS_PROCESADO / "accesibilidad.csv"
    return pd.read_csv(ruta) if ruta.exists() else pd.DataFrame()


@st.cache_data
def cargar_transporte() -> pd.DataFrame:
    """Accesibilidad de cada bodega en transporte público (OpenStreetMap)."""
    ruta = config.DATOS_PROCESADO / "transporte_sostenible.csv"
    return pd.read_csv(ruta) if ruta.exists() else pd.DataFrame()


@st.cache_data
def cargar_trends_temporal() -> pd.DataFrame:
    ruta = config.DATOS_PROCESADO / "google_trends" / "interes_temporal.csv"
    if not ruta.exists():
        return pd.DataFrame()
    df = pd.read_csv(ruta, parse_dates=["fecha"])
    return df


@st.cache_data
def cargar_trends_regiones() -> pd.DataFrame:
    ruta = config.DATOS_PROCESADO / "google_trends" / "interes_regiones.csv"
    return pd.read_csv(ruta) if ruta.exists() else pd.DataFrame()


@st.cache_data
def cargar_aereo(clave: str) -> pd.DataFrame:
    """Conectividad aérea de Jerez (Dataestur): busquedas, reservas, capacidad, mercados."""
    ruta = config.DATOS_PROCESADO / "conectividad_aerea" / f"{clave}.csv"
    if not ruta.exists():
        return pd.DataFrame()
    df = pd.read_csv(ruta)
    if "fecha" in df.columns:
        df["fecha"] = pd.to_datetime(df["fecha"], errors="coerce")
    return df


@st.cache_data
def cargar_cruceros() -> pd.DataFrame:
    """Cruceristas del puerto de la Bahía de Cádiz (Dataestur)."""
    ruta = config.DATOS_PROCESADO / "cruceros" / "cruceros_cadiz.csv"
    if not ruta.exists():
        return pd.DataFrame()
    df = pd.read_csv(ruta)
    if "fecha" in df.columns:
        df["fecha"] = pd.to_datetime(df["fecha"], errors="coerce")
    return df


@st.cache_data
def estacionalidad_resenas(res: pd.DataFrame) -> pd.Series:
    """Reparto de reseñas por mes — *proxy* de la estacionalidad de las visitas."""
    if res.empty or "fecha" not in res.columns:
        return pd.Series(dtype=float)
    f = pd.to_datetime(res["fecha"], errors="coerce", utc=True).dropna()
    if f.empty:
        return pd.Series(dtype=float)
    return f.dt.month.value_counts().sort_index()


@st.cache_data
def cargar_acevin() -> pd.DataFrame:
    """Visitantes por ruta del vino y año (ACEVIN, fuente oficial)."""
    ruta = config.DATOS_PROCESADO / "acevin" / "visitantes_rutas.csv"
    return pd.read_csv(ruta) if ruta.exists() else pd.DataFrame()


@st.cache_data
def cargar_acevin_oferta() -> pd.DataFrame:
    """Oferta (servicios y entidades) de cada ruta del vino (ACEVIN)."""
    ruta = config.DATOS_PROCESADO / "acevin" / "oferta_rutas.csv"
    return pd.read_csv(ruta) if ruta.exists() else pd.DataFrame()


@st.cache_data
def cargar_acevin_ingresos() -> pd.DataFrame:
    """Ingresos del enoturismo en bodegas y museos por ruta (ACEVIN, cobertura parcial)."""
    ruta = config.DATOS_PROCESADO / "acevin" / "ingresos_rutas.csv"
    return pd.read_csv(ruta) if ruta.exists() else pd.DataFrame()


@st.cache_data
def cargar_acevin_demanda() -> pd.DataFrame:
    """Perfil del enoturista (ACEVIN). ⚠️ Dato NACIONAL, no desglosado por ruta."""
    ruta = config.DATOS_PROCESADO / "acevin" / "perfil_demanda.csv"
    return pd.read_csv(ruta) if ruta.exists() else pd.DataFrame()


@st.cache_data
def cargar_gasto_cadiz() -> pd.DataFrame:
    ruta = config.DATOS_PROCESADO / "dataestur" / "GASTO_TPV_DESTINO_PROV_MES_HISTORICO_DL.csv"
    if not ruta.exists():
        return pd.DataFrame()
    df = pd.read_csv(ruta)
    df["fecha"] = pd.to_datetime(df["ANYOMES"].astype(str), format="%Y%m", errors="coerce")
    return df


@st.cache_data
def cargar_satisfaccion_cadiz() -> pd.DataFrame:
    ruta = config.DATOS_PROCESADO / "dataestur" / "IND_SATISFACCION_PERCEPCION_DL_Andalucia.csv"
    if not ruta.exists():
        return pd.DataFrame()
    df = pd.read_csv(ruta)
    return df[df["PROVINCIA"].astype(str).str.strip() == "Cádiz"].copy()


@st.cache_data
def cargar_evolucion() -> pd.DataFrame:
    # DIPA del destino por SENTIMIENTO (no estrellas), coherente con el resto del análisis.
    return evolucion_sentimiento(None, freq="Y", min_menciones=15)


def fuente(origen: str, detalle: str) -> None:
    """Etiqueta el origen del dato del bloque: 🟢 oficial · 🔵 observado · 🟡 estimado."""
    emoji, etiqueta, _ = config.ORIGENES_DATO.get(origen, ("", "", ""))
    st.caption(f"{emoji} **{etiqueta}** · {detalle}")


def leyenda_origenes() -> None:
    """Recordatorio de una línea de los distintivos de origen del dato.

    Recordatorio y explicación son cosas distintas. En las vistas con datos basta una línea
    siempre visible con los tres puntos y su etiqueta: quien ya sabe lo que significan no
    necesita más, y quien no, tiene la guía. La explicación larga vive **solo** en la guía,
    que antes repetía esto mismo en dos secciones (observación 3 de Paula).
    """
    marcas = " · ".join(f"{emoji} {etiqueta.replace('Dato ', '').lower()}"
                        for emoji, etiqueta, _ in config.ORIGENES_DATO.values())
    st.caption(f"Origen de cada dato: {marcas}. &nbsp; Qué significan y de qué fuente sale cada "
               "uno, en **📖 Guía y metodología**.")


@st.cache_data
def tabla_respuestas_marco(res: pd.DataFrame, min_resenas: int = 30) -> pd.DataFrame:
    """Tasa de respuesta a reseñas de cada bodega (solo las que tienen suficientes reseñas)."""
    if res.empty or "respuesta_propietario" not in res.columns:
        return pd.DataFrame()
    filas = []
    for bod, g in res.groupby("bodega"):
        if len(g) < min_resenas:
            continue
        t = rep.tasa_respuesta(g)
        filas.append({"Bodega": bod, "Reseñas": len(g),
                      "% contestadas": t["pct_total"],
                      "Críticas (1-2★)": t["n_negativas"],
                      "% críticas contestadas": t["pct_negativas"]})
    if not filas:
        return pd.DataFrame()
    return pd.DataFrame(filas).sort_values("% contestadas", ascending=False)


def panel_idiomas(res: pd.DataFrame, an: pd.DataFrame, ambito: str) -> None:
    """Composición por idioma de las reseñas y sesgo del léxico (solo español)."""
    if res.empty or "segmento_idioma" not in res.columns:
        return

    HISPANO = "Hispanohablante"
    INTL = "Internacional (no hispanohablante)"
    DESC = "Sin determinar"

    st.markdown("**🌍 Idioma de las reseñas** *(proxy de procedencia)*")
    fuente("estimado", "Idioma **inferido** del texto (langdetect). ⚠️ **Idioma ≠ nacionalidad**: "
                       "un mexicano escribe en español y es turista internacional. Además, el "
                       f"**{(res['segmento_idioma'] == DESC).mean() * 100:.0f}%** de las reseñas "
                       "no tiene texto suficiente para determinarlo.")

    det = res[res["segmento_idioma"] != DESC]
    if det.empty:
        st.info("No hay reseñas con texto suficiente para detectar el idioma.")
        return

    n_int = int((det["segmento_idioma"] == INTL).sum())
    i1, i2, i3 = st.columns(3)
    i1.metric("Reseñas en idioma extranjero", f"{n_int / len(det) * 100:.0f}%",
              f"{n_int} de {len(det)} identificadas")
    nota_h = det[det["segmento_idioma"] == HISPANO]["puntuacion"].mean()
    nota_i = det[det["segmento_idioma"] == INTL]["puntuacion"].mean()
    if pd.notna(nota_h):
        i2.metric("Nota · hispanohablante", f"{nota_h:.2f} ★")
    if pd.notna(nota_i):
        i3.metric("Nota · internacional", f"{nota_i:.2f} ★",
                  f"{nota_i - nota_h:+.2f} vs hispanohablante" if pd.notna(nota_h) else None)

    if "idioma" in det.columns:
        top = det["idioma"].value_counts().head(8)
        top.index = [nlp_idioma.nombre_idioma(c) for c in top.index]
        st.caption("Idiomas detectados")
        barras(top)

    # --- ¿Valoran lo mismo el visitante hispanohablante y el internacional? ---
    if not an.empty and "atributos" in an.columns and "segmento_idioma" in an.columns:
        intl_an = an[an["segmento_idioma"] == INTL]
        hisp_an = an[an["segmento_idioma"] == HISPANO]
        if len(intl_an) >= 50 and len(hisp_an) >= 50:
            ciego_i = (intl_an["atributos"].map(len) == 0).mean() * 100

            # «Menciona %» = frecuencia de mención (descriptivo). El desempeño ya NO es por
            # estrellas: es el SENTIMIENTO por atributo, coherente con el resto del análisis.
            th = nlp.tabla_importancia_desempeno(hisp_an).set_index("atributo")
            ti = nlp.tabla_importancia_desempeno(intl_an).set_index("atributo")
            sent_seg = cargar_sentimiento()
            sh = si = pd.Series(dtype=float)
            if not sent_seg.empty and "segmento_idioma" in sent_seg.columns:
                sh = _perf_sent(sent_seg[sent_seg["segmento_idioma"] == HISPANO])
                si = _perf_sent(sent_seg[sent_seg["segmento_idioma"] == INTL])
            filas = []
            for atr in nlp.ATRIBUTOS:
                if atr not in th.index or atr not in ti.index:
                    continue
                if atr not in sh.index or atr not in si.index:
                    continue  # sin sentimiento fiable en algún segmento: no se compara
                filas.append({
                    "Atributo": atr,
                    "Menciona (hispano)": round(th.loc[atr, "importancia"] / len(hisp_an) * 100, 1),
                    "Sentim. (hispano)": round(float(sh[atr]), 2),
                    "Menciona (internac.)": round(ti.loc[atr, "importancia"] / len(intl_an) * 100, 1),
                    "Sentim. (internac.)": round(float(si[atr]), 2),
                    "Brecha": round(float(si[atr] - sh[atr]), 2),
                })
            if filas:
                comp = pd.DataFrame(filas)
                st.markdown("**Comparación por segmento: visitante hispanohablante e internacional**")
                st.caption("«Menciona» = % de reseñas de ese segmento que hablan del atributo. "
                           "«Sentim.» = sentimiento medio hacia el atributo (1-5, modelo BERT). "
                           "«Brecha» = sentimiento del internacional menos el del hispanohablante.")
                st.dataframe(comp, use_container_width=True, hide_index=True)

                st.caption(
                    f"⚠️ **Cautela metodológica.** El léxico ya es multilingüe (ES/EN/DE/IT/FR) y "
                    f"solo el **{ciego_i:.0f}%** de las reseñas internacionales queda sin analizar "
                    f"(antes era el 36%), así que la comparación es válida. Aun así, **las palabras "
                    f"clave de cada idioma pueden capturar matices distintos** (p. ej. el inglés "
                    f"*booking* suele ser descriptivo, mientras el español *espera* o *cola* ya "
                    f"arrastran queja). Interpretar las brechas con prudencia."
                )


MIN_RESENAS_INTERANUAL = 20  # por ventana de 12 meses, para que la flecha no sea ruido


@st.cache_data
def _fecha_corte_corpus():
    """Fecha de la reseña más reciente del corpus: la referencia de «los últimos 12 meses»."""
    res = cargar_resenas()
    if res.empty or "fecha" not in res.columns:
        return None
    return pd.to_datetime(res["fecha"], errors="coerce", utc=True).max()


def variacion_interanual_nota(res: pd.DataFrame, corte=None) -> dict | None:
    """Nota media de los 12 meses hasta `corte` frente a los 12 anteriores.

    Devuelve None si falta la fecha o si alguna de las dos ventanas tiene menos de
    MIN_RESENAS_INTERANUAL reseñas.
    """
    if res.empty or "fecha" not in res.columns or corte is None or pd.isna(corte):
        return None
    f = pd.to_datetime(res["fecha"], errors="coerce", utc=True)
    hace1, hace2 = corte - pd.DateOffset(years=1), corte - pd.DateOffset(years=2)
    act = res.loc[(f > hace1) & (f <= corte), "puntuacion"]
    pre = res.loc[(f > hace2) & (f <= hace1), "puntuacion"]
    if len(act) < MIN_RESENAS_INTERANUAL or len(pre) < MIN_RESENAS_INTERANUAL:
        return None
    return {"actual": act.mean(), "previa": pre.mean(), "delta": act.mean() - pre.mean(),
            "n_actual": len(act), "n_previa": len(pre),
            "hasta": corte.strftime("%d/%m/%Y")}


# --------------------------------------------------------------------------- #
# Motor de alertas (fase B del seminario Nexus, 04/12/2026): «¿qué ha cambiado este mes?»
# Cada serie se compara con SU PROPIA historia (ver enolytics/analitica/alertas.py).
# Privacidad: la vista pública enseña el Marco y la DISTRIBUCIÓN de bodegas por estado, sin
# nombres; cada bodega ve su estado solo en su ficha (mismo criterio que los índices).
# --------------------------------------------------------------------------- #
@st.cache_data
def calcular_alertas():
    """(corte, alertas de valoración del Marco y de cada bodega, alertas por atributo del Marco)."""
    res = cargar_resenas()
    if res.empty or "puntuacion" not in res.columns:
        return None, pd.DataFrame(), pd.DataFrame()
    r = res[res["puntuacion"].notna()]
    corte = alertas_mod.corte_mes_completo(r["fecha"])
    if corte is None:
        return None, pd.DataFrame(), pd.DataFrame()
    val = alertas_mod.alertas_valoracion(r, corte)
    atr = alertas_mod.alertas_atributos(cargar_sentimiento(), corte)
    return corte, val, atr


@st.cache_data
def alertas_atributos_bodega(nombre: str) -> pd.DataFrame:
    corte, _, _ = calcular_alertas()
    if corte is None:
        return pd.DataFrame()
    return alertas_mod.alertas_atributos(cargar_sentimiento(), corte, bodega=nombre)


def alerta_de(ambito: str) -> dict | None:
    """Fila del motor para la valoración de un ámbito (el Marco o una bodega)."""
    _, val, _ = calcular_alertas()
    if val.empty:
        return None
    sel = val[val["ambito"] == ambito]
    return sel.iloc[0].to_dict() if not sel.empty else None


def _icono_estado(e: str) -> str:
    est = alertas_mod.ESTADOS.get(e, {})
    return f"{est.get('icono', '')} {est.get('etiqueta', '')}"


def _delta_txt(x) -> str:
    return "—" if x is None or pd.isna(x) else f"{x:+.2f}".replace(".", ",").replace("-", "−")


def tabla_alertas_atributos(t: pd.DataFrame) -> pd.DataFrame:
    """Tabla legible de las alertas por atributo (solo las series con muestra)."""
    t = t[t["estado"] != "sin_datos"]
    return pd.DataFrame({
        "Estado": t["estado"].map(_icono_estado),
        "Atributo": t["serie"],
        "Tipo": [tt if isinstance(tt, str) and tt else
                 (f"Sin confirmar ({alertas_mod.ESTADOS[sc]['etiqueta'].lower()})"
                  if isinstance(sc, str) else "")
                 for tt, sc in zip(t["tipo_texto"], t.get("sin_confirmar",
                                                          pd.Series(None, index=t.index)))],
        "Últimos 12 meses": t["delta_12m"].map(_delta_txt),
        "Últimos 3 meses": t["delta_3m"].map(_delta_txt),
    })


def _num_es(x: float, decimales: int = 1) -> str:
    """Número con coma decimal: 102.87 → «102,9»."""
    return f"{x:.{decimales}f}".replace(".", ",")


def figura_serie_alerta(fechas, valores, fila: dict, titulo: str, escala: str = "★",
                        base: float | None = None):
    """Serie mensual de los últimos 36 meses frente a la media de referencia.

    Con `base` (media del año base), la serie se dibuja como índice base 100, con la línea
    del 100 y la referencia del motor de alertas pasada a la misma escala.
    """
    corte = fila.get("corte_ts")
    m = alertas_mod.serie_mensual(fechas, valores, corte)
    if m.empty:
        return None
    m = m[m.index >= (corte - pd.DateOffset(months=36))]
    m = m[m["n"] >= 5]
    if m.empty:
        return None
    indice = base is not None
    y = alertas_mod.a_indice(m["media"], base) if indice else m["media"]
    if indice:
        datos = list(zip(m["media"], m["n"]))
        plantilla = ("%{x|%b %Y}: índice %{y:.1f} (%{customdata[0]:.2f}" + escala +
                     ", %{customdata[1]} reseñas)<extra></extra>")
    else:
        datos = m["n"]
        plantilla = "%{x|%b %Y}: %{y:.2f}" + escala + " (%{customdata} reseñas)<extra></extra>"
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=m.index, y=y, mode="lines+markers",
                             line=dict(color=estilo.SERIES[0], width=2), marker=dict(size=5),
                             customdata=datos, hovertemplate=plantilla,
                             name="Índice mensual" if indice else "Media mensual"))
    if indice:
        fig.add_hline(y=100, line_color=estilo.INK_TENUE, line_width=1,
                      annotation_text=f"{alertas_mod.ANIO_BASE_INDICE} = 100",
                      annotation_position="top left",
                      annotation_font=dict(size=10, color=estilo.INK_TENUE))
    if fila.get("ref_12m") is not None and not pd.isna(fila.get("ref_12m")):
        ref = alertas_mod.a_indice(fila["ref_12m"], base) if indice else fila["ref_12m"]
        fig.add_hline(y=ref, line_dash="dot", line_color=estilo.INK_TENUE,
                      annotation_text=f"referencia {fila['periodo_ref']}",
                      annotation_position="bottom right",
                      annotation_font=dict(size=10, color=estilo.INK_TENUE))
    fig.add_vrect(x0=corte - pd.DateOffset(months=12), x1=corte - pd.Timedelta(days=1),
                  fillcolor=estilo.PLANO, opacity=0.6, line_width=0, layer="below")
    fig.update_layout(title=titulo, showlegend=False)
    return estilo.figura(fig, alto=260, leyenda=False)


def panel_alertas_destino() -> None:
    """Resumen: estado del Marco, de sus atributos y distribución de bodegas por estado."""
    corte, val, atr = calcular_alertas()
    if corte is None or val.empty:
        return
    marco = alerta_de(alertas_mod.DESTINO)
    mes = alertas_mod.periodo_texto(corte - pd.DateOffset(months=1), corte).split(" – ")[0]
    st.markdown(f"### 🚨 Qué ha cambiado · hasta {mes}")
    st.caption("Cada serie se compara con **su propia historia**, no con un umbral fijo: los "
               "últimos 12 meses y los últimos 3 frente a los 24 meses anteriores (los 3 "
               "meses, frente a los mismos meses de la referencia, para no confundir temporada "
               "con cambio). 🟢 normal · 🟡 atención · 🔴 alerta · 🔵 oportunidad. Detalle del "
               "método en la Guía.")
    c1, c2 = st.columns([3, 2])
    with c1:
        if marco:
            st.markdown(f"**Valoración del Marco.** {alertas_mod.texto_alerta(marco)}")
            res = cargar_resenas()
            r = res[res["puntuacion"].notna()]
            base = alertas_mod.media_base(r["fecha"], r["puntuacion"])
            anio = alertas_mod.ANIO_BASE_INDICE
            if base is not None:
                mens, _ = alertas_mod.indice_mensual(r["fecha"], r["puntuacion"], corte)
                i12 = alertas_mod.a_indice(marco.get("media_12m"), base)
                partes = []
                if i12 is not None and not pd.isna(i12):
                    partes.append(f"**{_num_es(i12)}** en los últimos 12 meses")
                if not mens.empty:
                    partes.append(f"**{_num_es(mens['indice'].iloc[-1])}** en {mes}")
                if partes:
                    st.markdown(f"**Índice de valoración del Marco** ({anio} = 100): "
                                + "; ".join(partes) + ".")
                    st.caption(f"Nota media dividida entre la de {anio} "
                               f"({_num_es(base, 2)}★) y multiplicada por 100. Por encima de "
                               f"100, mejor valorado que en {anio}. Las notas se concentran "
                               "cerca de 5★, así que el índice se mueve poco: un punto equivale "
                               f"a unas {_num_es(base / 100, 3)}★. En el gráfico, la zona "
                               "sombreada son los últimos 12 meses.")
            fig = figura_serie_alerta(r["fecha"], r["puntuacion"], {**marco, "corte_ts": corte},
                                      f"Índice mensual del Marco ({anio} = 100)", base=base)
            if fig is not None:
                st.plotly_chart(fig, use_container_width=True)
        if not atr.empty:
            st.markdown("**Los ocho atributos de la experiencia** (sentimiento, 1-5)")
            st.dataframe(tabla_alertas_atributos(atr), use_container_width=True, hide_index=True)
    with c2:
        bod = val[val["ambito"] != alertas_mod.DESTINO]
        cuenta = bod["estado"].value_counts()
        st.markdown("**Las bodegas, por estado de su valoración**")
        for e in ("alerta", "atencion", "oportunidad", "normal", "sin_datos"):
            n = int(cuenta.get(e, 0))
            if n:
                st.markdown(f"{_icono_estado(e)}: **{n}**")
        st.caption(f"Sin muestra suficiente = menos de {alertas_mod.MIN_N_LARGA} reseñas en "
                   f"los últimos 12 meses o de {alertas_mod.MIN_N_REFERENCIA} en la referencia. "
                   "**Cada bodega ve su estado en su propia ficha**: aquí no se publican "
                   "nombres.")


def panel_alerta_bodega(nombre: str, res_bod: pd.DataFrame) -> None:
    """Ficha de bodega: su estado, su serie mensual y sus atributos en alerta."""
    corte, _, _ = calcular_alertas()
    fila = alerta_de(nombre)
    if corte is None or fila is None:
        return
    st.markdown("#### 🚨 Qué ha cambiado")
    st.markdown(alertas_mod.texto_alerta(fila))
    if fila["estado"] == "sin_datos":
        st.caption(f"Para evaluar la evolución hacen falta al menos "
                   f"{alertas_mod.MIN_N_LARGA} reseñas en los últimos 12 meses y "
                   f"{alertas_mod.MIN_N_REFERENCIA} en los 24 anteriores.")
        return
    if alertas_mod._hay(fila.get("tipo")):
        st.caption(f"{alertas_mod.TIPOS[fila['tipo']]}: "
                   f"{alertas_mod.TIPOS_DEFINICION[fila['tipo']]}.")
    r = res_bod[res_bod["puntuacion"].notna()]
    fig = figura_serie_alerta(r["fecha"], r["puntuacion"], {**fila, "corte_ts": corte},
                              "Nota media mensual (meses con 5 o más reseñas)")
    if fig is not None:
        st.plotly_chart(fig, use_container_width=True)
    atr = alertas_atributos_bodega(nombre)
    if not atr.empty and (atr["estado"] != "sin_datos").any():
        st.markdown("**Atributos con muestra suficiente** (sentimiento, 1-5)")
        st.dataframe(tabla_alertas_atributos(atr), use_container_width=True, hide_index=True)


def ficha_reputacion(res_bod: pd.DataFrame, an_bod: pd.DataFrame, titulo: str) -> None:
    """Ficha de reputación al estilo Booking/Amazon: estrellas, resumen y aspectos."""
    if res_bod.empty:
        st.info("No hay reseñas para mostrar.")
        return

    st.markdown(f"### {titulo}")
    fuente("observado", "Reseñas de Google. El resumen **no lo genera una IA**: se compone a "
                        "partir de las menciones y notas medias reales, así que es "
                        "reproducible y no puede inventarse nada.")

    col_nota, col_dist = st.columns([1, 2])
    with col_nota:
        # Variación interanual (seminario Nexus, 03/12/2026): la nota de los últimos 12 meses
        # frente a los 12 anteriores, con la fecha de corte del corpus como referencia. Solo
        # se muestra si las dos ventanas tienen muestra suficiente; si no, la flecha sería
        # ruido de dos o tres reseñas.
        var = variacion_interanual_nota(res_bod, corte=_fecha_corte_corpus())
        if var:
            d = round(var["delta"], 2)
            delta = ("sin cambio en los últimos 12 meses" if d == 0 else
                     f"{d:+.2f} en los últimos 12 meses".replace(".", ","))
            st.metric("Valoración global", f"{res_bod['puntuacion'].mean():.2f} / 5", delta,
                      delta_color="off" if d == 0 else "normal",
                      help=(f"Nota de los 12 meses hasta el {var['hasta']}: "
                            f"{var['actual']:.2f} ({var['n_actual']} reseñas), frente a "
                            f"{var['previa']:.2f} en los 12 anteriores ({var['n_previa']} "
                            f"reseñas)."))
            st.caption(f"{len(res_bod)} reseñas en total")
        else:
            st.metric("Valoración global", f"{res_bod['puntuacion'].mean():.2f} / 5")
            st.caption(f"{len(res_bod)} reseñas en total · sin muestra suficiente para "
                       f"comparar con el año anterior")
    with col_dist:
        dist = rep.distribucion_estrellas(res_bod)
        for _, d in dist.iterrows():
            c1, c2, c3 = st.columns([1, 6, 1])
            c1.caption(f"{int(d['estrellas'])} ★")
            c2.progress(min(d["pct"] / 100, 1.0))
            c3.caption(f"{d['pct']:.0f}%")

    asp = rep.aspectos(an_bod) if not an_bod.empty else pd.DataFrame()

    # "Lo que dicen los visitantes" (resumen determinista a partir de los datos)
    st.markdown("**Valoración de los visitantes**")
    st.info(rep.resumen_textual(asp))

    if not asp.empty:
        st.markdown("**Aspectos valorados** · ↗ lo destacan · ~ opiniones variadas · ↘ descontento")
        for _, a in asp.iterrows():
            ca, cb, cc = st.columns([3, 5, 2])
            ca.markdown(f"{a['icono']} **{a['atributo']}** ({int(a['menciones'])})")
            cb.progress(min(a["desempeno"] / 5, 1.0))
            cc.markdown(f"**{a['desempeno']:.2f}**/5")

    # Gestión de la reputación: ¿contesta la bodega a sus visitantes?
    tr = rep.tasa_respuesta(res_bod)
    if tr:
        st.markdown("**Gestión de la reputación**")
        r1, r2 = st.columns(2)
        r1.metric("Reseñas contestadas", f"{tr['pct_total']:.0f}%",
                  f"{tr['n_respondidas']} de {len(res_bod)}")
        if tr.get("pct_negativas") is not None:
            r2.metric("Críticas contestadas", f"{tr['pct_negativas']:.0f}%",
                      f"de {tr['n_negativas']} reseñas de 1-2★")
        if tr["pct_total"] == 0 and tr["n_negativas"] >= 5:
            st.warning(
                f"⚠️ Esta bodega **no ha respondido a ninguna reseña**, ni siquiera a las "
                f"**{tr['n_negativas']} críticas** (1-2★). Responder es la actuación de reputación "
                f"de **menor coste y mayor visibilidad**: no requiere inversión y la consulta cada futuro visitante."
            )

    # Reseñas representativas
    dest = rep.resenas_destacadas(res_bod)
    if not dest["positivas"].empty or not dest["negativas"].empty:
        with st.expander("Reseñas representativas"):
            for etiqueta, clave in [("👍 Lo mejor valorado", "positivas"),
                                    ("👎 Las críticas más leídas", "negativas")]:
                sub = dest[clave]
                if sub.empty:
                    continue
                st.markdown(f"**{etiqueta}**")
                for _, x in sub.iterrows():
                    st.markdown(f"> {'★' * int(x['puntuacion'])} — *{str(x['texto'])[:320]}*")


# Estado de una inteligencia según las recomendaciones que genera.
# No se pinta a mano: lo calcula el motor. Si una inteligencia acumula avisos, se enciende sola.
ESTADOS = {
    "critico": ("🔴", "Crítico"),
    "atencion": ("🟠", "Atención"),
    "mejorable": ("🟡", "Mejorable"),
    "ok": ("🟢", "En orden"),
}


def semaforo_inteligencias(recs: list) -> dict:
    """Estado de cada una de las 7 inteligencias, deducido de sus recomendaciones."""
    estado = {}
    for clave, info in config.OBJETIVOS_INTELIGENCIAS.items():
        # El nombre corto que usa el motor ("Económica", "Mercado"...)
        corto = info["titulo"].replace("Inteligencia en ", "").replace("Inteligencia de ", "")
        corto = corto.replace("Inteligencia ", "")
        propias = [r for r in recs if r.inteligencia == corto]
        n_alta = sum(1 for r in propias if r.prioridad == "alta")
        if n_alta >= 2:
            clave_estado = "critico"
        elif n_alta == 1:
            clave_estado = "atencion"
        elif propias:
            clave_estado = "mejorable"
        else:
            clave_estado = "ok"
        estado[clave] = {"titulo": info["titulo"], "corto": corto, "estado": clave_estado,
                         "n_alta": n_alta, "n_total": len(propias)}
    return estado


def pintar_semaforo(estado: dict) -> None:
    """Estado de las 7 inteligencias, de un vistazo.

    El color de estado **nunca va solo**: cada tarjeta lleva icono y texto, para que se lea
    igual sin distinguir colores.
    """
    st.markdown("#### Estado del destino por inteligencia")
    st.caption("Estado de cada inteligencia, deducido de los avisos que genera el motor.")

    orden = ["critico", "atencion", "mejorable", "ok"]
    items = sorted(estado.values(), key=lambda e: orden.index(e["estado"]))

    def _tarjeta(e: dict) -> str:
        color = estilo.ESTADO[e["estado"]]
        icono, etiqueta = ESTADOS[e["estado"]]
        detalle = (f"{e['n_alta']} acción urgente" if e["n_alta"] == 1
                   else f"{e['n_alta']} acciones urgentes" if e["n_alta"] > 1
                   else f"{e['n_total']} mejora(s)" if e["n_total"] else "sin avisos")
        return (
            f'<div style="background:#fff;border:1px solid {estilo.BORDE};'
            f'border-left:4px solid {color};border-radius:11px;padding:.7rem .85rem;'
            f'box-shadow:0 1px 2px rgba(28,27,25,.04);height:100%;">'
            f'<div style="font-size:.72rem;font-weight:700;letter-spacing:.04em;'
            f'text-transform:uppercase;color:{estilo.INK_TENUE};margin-bottom:.3rem;">'
            f'{e["corto"]}</div>'
            f'<div style="font-size:.95rem;font-weight:700;color:{estilo.INK};'
            f'line-height:1.2;">{icono} {etiqueta}</div>'
            f'<div style="font-size:.75rem;color:{estilo.INK_SUAVE};margin-top:.2rem;">'
            f'{detalle}</div></div>'
        )

    # Siempre 4 columnas por fila, aunque la última quede incompleta: así todas las
    # tarjetas tienen el mismo ancho (si no, la fila de 3 se ve desproporcionada).
    for inicio in range(0, len(items), 4):
        fila = items[inicio:inicio + 4]
        cols = st.columns(4)
        for col, e in zip(cols, fila):
            col.markdown(_tarjeta(e), unsafe_allow_html=True)

    st.caption("🔴 2+ acciones urgentes · 🟠 1 urgente · 🟡 mejoras pendientes · 🟢 sin avisos")


def pintar_recomendaciones(recs: list, titulo: str, vacio: str,
                           limite: int | None = None, expandir: bool = True) -> None:
    """Muestra las recomendaciones accionables, ordenadas por prioridad.

    `limite`: si se indica, solo muestra las N primeras y el resto tras un desplegable
    (evita volcar una pared de avisos en la portada).
    """
    if not recs:
        st.success(f"✅ {vacio}")
        return

    n_alta = sum(1 for r in recs if r.prioridad == "alta")
    st.markdown(f"### {titulo}")
    st.caption(f"{len(recs)} recomendaciones · **{n_alta} de prioridad alta**. "
               "Generadas automáticamente cruzando las 7 inteligencias; cada una declara el dato "
               "que la justifica, su fuente y **cuánto respaldo tiene**: "
               "●●● evidencia fuerte (varias señales coherentes) · ●●○ moderada (una señal) · "
               "●○○ hipótesis (plausible, sin dato propio suficiente).")

    def _tarjeta(r, abierta: bool) -> None:
        icono = reco.ICONO_PRIORIDAD.get(r.prioridad, "•")
        ev = reco.EVIDENCIA[r.evidencia]
        with st.expander(f"{icono} **{r.titulo}** · _{r.inteligencia}_ · {ev['icono']}",
                         expanded=abierta):
            st.markdown(f"**Diagnóstico.** {r.diagnostico}")
            st.markdown(f"**Acción propuesta.** {r.accion}")
            st.markdown(f"**{ev['icono']} {ev['etiqueta']}** ({ev['definicion']})")
            if r.senales:
                st.markdown("Se apoya en: " + "; ".join(r.senales) + ".")
            if r.supuestos:
                st.caption("Se asume, sin haberlo medido aquí: " + "; ".join(r.supuestos) + ".")
            if r.fuente:
                st.caption(f"Fuente: {r.fuente}")

    principales = recs[:limite] if limite else recs
    for r in principales:
        _tarjeta(r, abierta=expandir and r.prioridad == "alta")

    resto = recs[limite:] if limite else []
    if resto:
        with st.expander(f"Ver las otras {len(resto)} recomendaciones"):
            for r in resto:
                _tarjeta(r, abierta=False)


def recomendaciones_inteligencia(recs: list, inteligencia: str) -> None:
    """Cierra la pestaña de una inteligencia con SUS recomendaciones, no con todas.

    La lista priorizada del destino vive **solo** en el Resumen ejecutivo, que es para lo
    que sirve esa vista. Aquí, cada recomendación aparece junto al dato que la justifica.
    Antes la lista completa salía además en un desplegable al principio de esta vista, y
    las dos copias ya se habían descuadrado —14 en una, 12 en la otra— (observación 1 de
    Paula). Ahora hay una sola fuente y el reparto lo hace la propia recomendación, que ya
    declara a qué inteligencia pertenece.
    """
    propias = [r for r in recs if r.inteligencia == inteligencia]
    st.divider()
    with st.container(border=True):
        if not propias:
            st.markdown("### 🎯 Actuaciones derivadas de esta inteligencia")
            st.success("✅ Sin recomendaciones pendientes en esta inteligencia con los datos "
                       "actuales.")
        else:
            pintar_recomendaciones(
                propias, titulo="🎯 Actuaciones derivadas de esta inteligencia",
                vacio="Sin recomendaciones pendientes.", expandir=False)
        st.caption("La lista completa y priorizada del destino está en "
                   "**🏠 Resumen ejecutivo**.")


def cabecera_inteligencia(clave: str) -> None:
    """Muestra el objetivo de la inteligencia según la memoria + su categoría SEGITTUR."""
    info = config.OBJETIVOS_INTELIGENCIAS.get(clave)
    if not info:
        return
    st.info(f"🎯 **Qué mide esta inteligencia:** {info['objetivo']}")
    with st.expander(f"Categoría SEGITTUR: **{info['segittur']}** · Indicadores previstos"):
        for ind in info["indicadores"]:
            st.markdown(f"- {ind}")
    # «Sostenibilidad» encabezando la pestaña Económica se lee como una errata, porque en
    # lenguaje corriente significa «ambiental». El dato es correcto —es lo que dice la Tabla 1
    # de la memoria—, así que no se toca: se aclara al lado, y FUERA del desplegable, porque
    # cerrado lo único que se ve es el título (observación 2 de Paula).
    if "sostenibilidad" in info["segittur"].lower() and clave != "sostenibilidad":
        st.caption("En SEGITTUR, la sostenibilidad incluye el pilar **económico y social**, "
                   "no solo el ambiental.")


def resumen_dipa(ev: pd.DataFrame, anios: int = 3) -> pd.DataFrame:
    """Compara el desempeño de los primeros vs. los últimos `anios` con datos (DIPA)."""
    if ev.empty:
        return pd.DataFrame()
    years = sorted(ev["periodo"].dt.year.unique())
    if len(years) < 2 * anios:
        anios = max(1, len(years) // 2)
    ini_years, fin_years = years[:anios], years[-anios:]

    def _perf(yy):
        sub = ev[ev["periodo"].dt.year.isin(yy)]
        return (sub.groupby("atributo")
                .apply(lambda g: (g["desempeno"] * g["menciones"]).sum() / g["menciones"].sum(),
                       include_groups=False).to_dict())

    puntos = modelo_ipa.calcular_dipa(_perf(ini_years), _perf(fin_years))
    etq_ini = f"{ini_years[0]}-{ini_years[-1]}"
    etq_fin = f"{fin_years[0]}-{fin_years[-1]}"
    return pd.DataFrame([{
        "Atributo": p["atributo"], etq_ini: p["desempeno_inicial"],
        etq_fin: p["desempeno_final"], "Variación": p["variacion"],
        "Tendencia": p["tendencia"],
    } for p in puntos])


df = cargar_bodegas()
resenas = cargar_resenas()


def n_resenas() -> str:
    """Tamaño del corpus, formateado. Nunca se escribe a mano: crece cada mes solo.

    Hasta el 25/11/2026 había cuatro sitios con «10.972» a mano. La primera actualización
    automática dejó el corpus en 12.227 y los cuatro quedaron mintiendo el mismo día.
    """
    return f"{len(resenas):,}".replace(",", ".")

censo = cargar_censo()
anotadas = cargar_resenas_anotadas()
# IPA del destino: SIEMPRE la importancia por impacto (PRCA). No hay respaldo por frecuencia:
# se decidió (18/07) usar solo el método bueno y, donde no haya muestra, informar en vez de
# mostrar un análisis engañoso. El destino tiene datos de sobra; el CSV está versionado.
tabla_ipa = ipa_desde_prca("Marco de Jerez")
ipa_es_prca = not tabla_ipa.empty
evolucion = cargar_evolucion()
oferta = cargar_oferta()
sostenibilidad = cargar_sostenibilidad()
auditoria = cargar_auditoria()
accesibilidad = cargar_accesibilidad()
transporte = cargar_transporte()
gasto_cadiz = cargar_gasto_cadiz()
satisf_cadiz = cargar_satisfaccion_cadiz()
trends_temporal = cargar_trends_temporal()
trends_regiones = cargar_trends_regiones()
cruceros = cargar_cruceros()
aereo_mercados = cargar_aereo("mercados")
aereo_busquedas = cargar_aereo("busquedas")
aereo_capacidad = cargar_aereo("capacidad")
acevin = cargar_acevin()
acevin_oferta = cargar_acevin_oferta()
acevin_ingresos = cargar_acevin_ingresos()
acevin_demanda = cargar_acevin_demanda()

st.markdown(estilo.css(), unsafe_allow_html=True)
st.markdown(estilo.css_panel(), unsafe_allow_html=True)


def separar_localidades(valor) -> list[str]:
    """Localidades de una bodega, a partir del texto del catálogo.

    Una bodega puede estar entre dos municipios: Viña La Torre guarda «El Puerto de Santa
    María / Jerez de la Frontera». Ese texto compuesto se convertía en una categoría más
    del filtro, así que la bodega no salía ni por Jerez ni por El Puerto y Jerez figuraba
    con una bodega de menos (observación 5 de Paula). En la ficha se sigue mostrando el
    texto completo, que es información buena.
    """
    if not isinstance(valor, str):
        return []
    return [parte.strip() for parte in valor.split("/") if parte.strip()]


if df.empty:
    st.warning(
        "No hay catálogo de bodegas todavía. Genera el catálogo con:\n\n"
        "`python3 scripts/actualizar_catalogo.py`"
    )
    st.stop()

# --- Barra lateral: navegación y filtros ---
# Tres niveles, siguiendo el principio "primero la panorámica; el detalle, a demanda":
#   1) Resumen ejecutivo → ¿cómo vamos y qué hago primero?  (5 segundos)
#   2) Las 7 inteligencias → el análisis por fuente          (el analista)
#   3) Bodega individual → la ficha de cada bodega
VISTA_RESUMEN = "🏠 Resumen ejecutivo"
VISTA_INTELIGENCIAS = "🧭 Las 7 inteligencias"
VISTA_BODEGA = "🏭 Bodega individual"
VISTA_SIMULADOR = "🎛️ Simulador de escenarios"
VISTA_GUIA = "📖 Guía y metodología"

with st.sidebar:
    st.header("Navegación")
    rol = st.radio("Vista",
                   [VISTA_RESUMEN, VISTA_INTELIGENCIAS, VISTA_BODEGA, VISTA_SIMULADOR, VISTA_GUIA],
                   captions=["Indicadores clave y prioridades",
                             "Análisis completo por inteligencia",
                             "Ficha y recomendaciones de una bodega",
                             "Proyección de escenarios",
                             "Interpretación de los indicadores"])

# --------------------------------------------------------------------------- #
# Filtro de localidad — SOLO donde hace algo.
#
# Vivía en la barra lateral, o sea a la vista en las cinco vistas, pero de todo lo que
# hay en pantalla solo movía tres cosas: el censo de bodegas, el mapa/directorio de
# Negocios y el desplegable de la ficha. Todo lo demás no se puede filtrar por
# localidad: visitantes e ingresos son de ACEVIN para el Marco entero, la valoración
# sale de las reseñas y las recomendaciones son del destino. Un filtro global
# que solo mueve una tarjeta de cuatro no es un filtro, es una trampa de lectura: con
# «Jerez» puesto, la portada decía «Bodegas 22 · Visitantes 425.652» y cualquiera lee
# las dos cifras como de Jerez.
#
# Ahora es lo que de verdad es: una ayuda de NAVEGACIÓN para encontrar bodegas, dentro
# de la vista que la usa. Vacío = todas, y así el desplegable va compacto.
# --------------------------------------------------------------------------- #
LOCS_BODEGA = df["localidad"].apply(separar_localidades)
LOCALIDADES = sorted({loc for lista in LOCS_BODEGA for loc in lista})


def selector_localidad(clave: str, etiqueta: str = "Filtrar por localidad") -> pd.DataFrame:
    """Pinta el filtro de localidad y devuelve el catálogo ya filtrado.

    Al vivir DENTRO de la vista que filtra, se ve de dónde sale lo que hay en la lista
    sin tener que adivinar que la causa está en otro sitio — que era el fondo de la
    observación 4 de Paula. Vacío significa todas.
    """
    sel = st.multiselect(etiqueta, LOCALIDADES, default=[], key=clave,
                         placeholder="Todas las localidades",
                         help="Sin selección se muestra el conjunto del Marco.")
    if not sel:
        return df
    return df[LOCS_BODEGA.apply(lambda lista: any(loc in sel for loc in lista))]

# --------------------------------------------------------------------------- #
# Cabecera única «filo de vino» (Opción A de Paula): marca discreta + título de la
# vista actual. Una sola cabecera por página, en vez de dos bloques oscuros apilados.
# --------------------------------------------------------------------------- #
@st.cache_data(show_spinner=False)
def _historial_corpus() -> pd.DataFrame:
    """Registro de altas del corpus. Se lee aquí arriba porque la barra superior lo usa."""
    from enolytics.etl import resenas as _etl
    return _etl.cargar_historial()


def texto_campo(valor) -> str:
    """Devuelve el texto de un campo del catálogo, o cadena vacía si no hay dato.

    Un campo vacío llega del CSV como NaN, que es un float; `str(NaN)` da la cadena
    "nan", que además es verdadera, de modo que pasaba los `if` y se pintaba en la ficha.
    Se veía «☎️ nan», «Servicios enoturísticos: · nan» y hasta un enlace a «nan» en redes
    sociales, en la vista que precisamente ve el bodeguero.
    """
    if valor is None:
        return ""
    if isinstance(valor, float) and pd.isna(valor):
        return ""
    s = str(valor).strip()
    return "" if s.lower() in ("nan", "none", "<na>") else s


def frescura_linea() -> str:
    """Frescura del corpus condensada en una línea, para la barra superior.

    En la barra cabe poco, así que va lo imprescindible: hasta qué día llegan los datos y
    cuántos hay. El detalle mes a mes vive en la Guía.
    """
    h = _historial_corpus()
    if h.empty:
        return ""
    ult = h.iloc[-1]
    try:
        reciente = pd.to_datetime(ult["resena_mas_reciente"]).date()
    except Exception:
        return ""
    atraso = (pd.Timestamp.today().date() - reciente).days
    total = f"{int(ult['corpus_despues']):,}".replace(",", ".")
    aviso = f" · ⚠ {atraso} días sin actualizar" if atraso > 75 else ""
    return (f'<span class="punto"></span>Datos al {reciente.strftime("%d/%m/%Y")} · '
            f'{total} reseñas{aviso}')


_CABECERAS = {
    VISTA_RESUMEN: ("Resumen ejecutivo", "Indicadores clave del destino y prioridades de actuación"),
    VISTA_INTELIGENCIAS: ("Las 7 inteligencias", "El análisis competitivo completo del Marco"),
    VISTA_BODEGA: ("Bodega individual", "Ficha, competidores y recomendaciones de cada bodega"),
    VISTA_SIMULADOR: ("Simulador de escenarios",
                      "Proyección del efecto de cuatro variables sobre el destino"),
    VISTA_GUIA: ("Guía de uso y metodología",
                 "Interpretación de los indicadores y origen de los datos"),
}
_ct, _cs = _CABECERAS.get(rol, ("ENOLYTICS", estilo.TAGLINE))
st.markdown(estilo.barra_superior(frescura_linea()), unsafe_allow_html=True)
st.markdown(f"### {_ct}")
st.caption(_cs)

# --------------------------------------------------------------------------- #
# Cálculos comunes al destino (resumen e inteligencias comparten motor)
# --------------------------------------------------------------------------- #
if rol in (VISTA_RESUMEN, VISTA_INTELIGENCIAS):
    tabla_respuestas = tabla_respuestas_marco(resenas)
    recs_destino = reco.recomendaciones_destino(
        acevin=acevin, acevin_oferta=acevin_oferta, acevin_ingresos=acevin_ingresos,
        acevin_demanda=acevin_demanda, trends=trends_temporal,
        accesibilidad=accesibilidad, transporte=transporte, auditoria=auditoria,
        sostenibilidad=sostenibilidad, resumen_dipa=resumen_dipa(evolucion),
        tabla_ipa=tabla_ipa, respuestas=tabla_respuestas, anotadas=anotadas,
        aereo_mercados=aereo_mercados, aereo_capacidad=aereo_capacidad,
        cruceros=cruceros,
        alerta=alerta_de(alertas_mod.DESTINO), alertas_atributos=calcular_alertas()[2],
    )

# --------------------------------------------------------------------------- #
# Pie institucional: obligación de publicidad del proyecto FEDER.
#
# Vive en el ÁREA PRINCIPAL, no en la barra lateral. La banda oficial de logos es una
# imagen de 1330x103 px —proporción 13:1—, y la barra lateral mide unos 235 px de
# ancho: ahí la banda se pintaba a 18 px de alto y los escudos no se distinguían. En
# el área principal (1280 px) sale a tamaño legible, que es lo que pide la obligación
# de publicidad.
#
# Como cada vista termina en su propio st.stop(), no basta con ponerlo al final del
# script: hay que llamar a esta función antes de cada parada.
#
# Se lee con getattr y dentro de un try: al desplegar, Streamlit Cloud vuelve a
# ejecutar app.py pero puede conservar en memoria la versión ANTERIOR de config, que
# todavía no tiene estas constantes. Sin esta guarda, el desfase de unos segundos
# entre los dos ficheros tumbaba la plataforma entera con un AttributeError. El pie es
# importante, pero nunca debe poder dejar la herramienta inservible.
# --------------------------------------------------------------------------- #
def pie_institucional() -> None:
    """Pinta la banda de logos y la cláusula de financiación al pie de la vista."""
    st.divider()
    st.caption("**ENOLYTICS** · Universidad de Cádiz · datos: Ruta del Vino y Brandy de Jerez")
    try:
        _logos = getattr(config, "LOGOS_FEDER", None)
        if _logos is not None and _logos.exists():
            st.image(str(_logos), use_container_width=True)
        _clausula = getattr(config, "CLAUSULA_FINANCIACION", None)
        if _clausula:
            st.caption(_clausula)
    except Exception:
        pass


def cargar_historial_corpus() -> pd.DataFrame:
    """Registro de las altas del corpus de reseñas: una fila por actualización."""
    return _historial_corpus()


def frescura_corpus() -> None:
    """Dice hasta qué día llegan las reseñas y cuántas entraron en la última pasada.

    Va en la portada porque la antigüedad del dato condiciona la lectura de todo lo demás, y
    porque una plataforma que se actualiza sola debe decir cuándo lo hizo por última vez. Si
    el corpus se queda atrás, aquí se ve antes que en ningún otro sitio.
    """
    hist = cargar_historial_corpus()
    if hist.empty:
        return
    ult = hist.iloc[-1]
    try:
        reciente = pd.to_datetime(ult["resena_mas_reciente"]).date()
        atraso = (pd.Timestamp.today().date() - reciente).days
    except Exception:
        return

    total = f"{int(ult['corpus_despues']):,}".replace(",", ".")
    texto = (f"Reseñas hasta el **{reciente.strftime('%d/%m/%Y')}** · "
             f"{total} en total · última incorporación el "
             f"{pd.to_datetime(ult['fecha']).strftime('%d/%m/%Y')}")
    if int(ult["nuevas"]) and len(hist) > 1:
        texto += f", con **{int(ult['nuevas'])}** reseñas nuevas"
    texto += ". El detalle mes a mes, en **📖 Guía**."

    if atraso > 75:
        st.warning(f"{texto}\n\nEl corpus lleva **{atraso} días** sin actualizarse.")
    else:
        st.caption(texto)


# --------------------------------------------------------------------------- #
# VISTA 4 — GUÍA Y METODOLOGÍA (Pieza 2 de Paula): qué es cada apartado y de dónde sale
# --------------------------------------------------------------------------- #
GLOSARIO_MODELOS = [
    ("Importancia–Desempeño", "IPA", "Mapa de **prioridades de actuación**: cruza la importancia "
     "que el cliente concede a cada aspecto con el desempeño observado en él."),
    ("Importancia por impacto", "PRCA", "Mide la importancia por su **efecto sobre la valoración "
     "global**, no por el número de menciones. Así, un aspecto poco comentado pero que deteriora "
     "la satisfacción (la reserva) se identifica como prioritario."),
    ("Higiénico vs. deleitador", "Kano", "Distingue los atributos **cuyo fallo genera insatisfacción "
     "pero cuyo buen desempeño no la eleva** (higiénicos: precio, reserva) de los que **aportan "
     "diferenciación** (deleitadores: entorno, viñedo)."),
    ("Comparación con el resto", "IPCA", "Compara cada bodega con la **media del Marco**: en qué "
     "aspectos se sitúa por delante y en cuáles por detrás."),
    ("Evolución en el tiempo", "DIPA / DIPCA", "Indica si la satisfacción (DIPA) o la posición "
     "competitiva (DIPCA) de una bodega **mejora o empeora** año a año."),
    ("Atributos mencionados juntos", "co-word", "Qué atributos se **mencionan conjuntamente** en "
     "las reseñas, lo que revela la estructura de la experiencia (grafo de co-ocurrencias)."),
    ("Competidores directos", "Zhou 2026", "Los **3-5 competidores concretos** de cada bodega, por "
     "proximidad en **mercado** (el cliente al que se dirige) y **recursos** (lo que ofrece)."),
]
# Cada fuente cuelga del ORIGEN al que pertenece (la clave de `config.ORIGENES_DATO`), para
# poder explicar en un solo sitio qué significa cada color y de qué fuente viene. Fíjate en
# que «estimado» NO tiene fuentes: no es un origen, es un cálculo nuestro — y eso, dicho así,
# se ve (observación 3 de Paula).
FUENTES_GUIA = [
    ("ACEVIN", "Observatorio de las Rutas del Vino de España (visitantes, oferta, perfil).", "oficial"),
    ("Dataestur / SEGITTUR", "Gasto turístico, percepción, cruceros y conectividad aérea.", "oficial"),
    ("FEV", "Certificación climática Sustainable Wineries for Climate Protection.", "oficial"),
    ("Ruta del Vino y Brandy de Jerez", "Catálogo de bodegas y oferta enoturística.", "oficial"),
    ("Reseñas de Google", f"{n_resenas()} reseñas reales del Marco (satisfacción, atributos, idioma).", "observado"),
    ("Google Trends", "Interés de búsqueda comparado con otras rutas.", "observado"),
    ("Auditoría web propia + OpenStreetMap", "Madurez digital, accesibilidad y transporte.", "observado"),
]

# --------------------------------------------------------------------------- #
# Los umbrales que gobiernan lo que la plataforma declara (observación 10 de Paula).
# Se publican porque un motor de recomendaciones con los listones DECLARADOS es defendible
# y publicable; uno cuyos listones no se sabe de dónde salen, no. Van en dos bloques porque
# no son la misma clase de decisión: los primeros tienen base metodológica y están
# justificados en el código; los segundos son criterio del equipo, y se dicen como tales.
# Los valores se leen de las constantes reales, para que la guía no se desincronice.
# --------------------------------------------------------------------------- #
UMBRAL_KANO = 0.20            # Pratt et al. (2020); ver enolytics/analitica/prca.py
MIN_OBS_POR_VARIABLE = 10     # ídem

UMBRALES_METODO = [
    (f"{nlp.MIN_MENCIONES} menciones",
     "Mínimo de reseñas para publicar la nota de un atributo. Con 6, «Entorno y viñedo» de "
     "Barbadillo salía 5,00 y una sola reseña de 3★ lo dejaba en 4,71: por debajo de este "
     "umbral, el desempeño no es fiable."),
    (f"{modelo_ipa.BANDA_INDIFERENCIA:.2f}★".replace(".", ","),
     "Banda de indiferencia del IPCA en estrellas. Sale de la distribución real de las 162 "
     "brechas bodega-atributo del Marco (percentil 25 = 0,093). Sin ella, una brecha de "
     "−0,004 se etiquetaba «Actuar» y una de +0,001, «Fortaleza»."),
    (f"{modelo_ipa.BANDA_INDIFERENCIA_SENT:.2f}".replace(".", ","),
     "La misma banda, para el IPCA por sentimiento, que tiene otra escala de dispersión. "
     "Percentil 25 de las brechas reales (94 pares, 16 bodegas)."),
    (f"±{UMBRAL_KANO:.2f}".replace(".", ","),
     "Umbral de Kano para separar atributos higiénicos de deleitadores. Tomado de "
     "Pratt et al. (2020), el mismo que usan Han et al. (2026)."),
    (f"{MIN_OBS_POR_VARIABLE} casos por variable",
     "Mínimo de observaciones por variable de la regresión PRCA, para no sobreajustar. "
     "Por debajo, la bodega se queda con el IPA clásico en vez de con un modelo inestable."),
    (f"{nlp_idioma.MIN_CARACTERES} caracteres",
     "Longitud mínima de una reseña para dar por válida una detección de idioma. Por debajo, "
     "queda como «Sin determinar» en lugar de atribuirle una procedencia no fundada."),
    (f"{alertas_mod.Z_AVISO:.0f}σ · {alertas_mod.Z_ACCION:.0f}σ",
     "Límites de aviso (🟡 atención) y de acción (🔴 alerta) del motor de alertas: los clásicos "
     "de los gráficos de control de Shewhart. El σ incluye la variación real entre meses, no "
     "solo el azar de tener pocas o muchas reseñas (la idea del gráfico p′ de Laney, 2002): las "
     "medias mensuales del Marco varían 0,115★, más del doble de lo que explicaría el azar, y "
     "sin esa corrección cualquier mes normal saltaría como alerta. También incluye la "
     "incertidumbre de la propia referencia, que es una muestra y no un valor exacto. "
     "Calibración (simulación con 2.000 historias sin ningún cambio real por serie, con la "
     "regla de persistencia): una bodega estable recibe un aviso de atención o alerta en el "
     "2,5 % de las lecturas mensuales y una alerta en el 0,4 %; el Marco, en el 0,1 % y el "
     "0,02 %."),
]

UMBRALES_EQUIPO = [
    ("5 menciones",
     "Mínimo para que un aspecto **aparezca** en la ficha de reputación de una bodega. "
     "No confundir con el de 8, que decide algo distinto: si se **publica la nota** de ese "
     "atributo. Con menos de 5 el aspecto no se muestra, para no extraer conclusiones de dos "
     "reseñas; entre 5 y 7 se indica que se menciona, pero sin publicar su nota."),
    ("0 % · 5 críticas",
     "Se recomienda empezar a responder reseñas si la bodega no ha contestado **ninguna** y "
     "acumula 5 o más críticas de 1-2★."),
    ("15 % · 10 críticas",
     "Se recomienda mejorar la atención si responde a menos del 15 % y tiene 10 o más críticas."),
    ("3 bodegas · 50 críticas",
     "Se activa el aviso al destino cuando hay 3 o más bodegas que no responden nunca y suman "
     "50 o más críticas entre ellas."),
    ("10 €",
     "Brecha de ingreso por visitante frente a la ruta líder a partir de la cual se declara "
     "«brecha de monetización»."),
    ("20 % de webs sin zoom",
     "Proporción de webs que impiden ampliar la página a partir de la cual se recomienda "
     "actuar sobre accesibilidad en el destino."),
    ("80 % de reserva online",
     "Por debajo de esta cobertura se recomienda impulsar la reserva online en el destino."),
    ("75 % · 60 %",
     "Se recomienda comunicar el transporte sostenible cuando el 75 % o más de las bodegas es "
     "accesible sin coche y, aun así, el 60 % o más de los enoturistas llega en coche."),
    (f"{alertas_mod.VENTANA_LARGA} y {alertas_mod.VENTANA_CORTA} meses · referencia de "
     f"{alertas_mod.MESES_REFERENCIA}",
     "Ventanas del motor de alertas. Los 12 meses neutralizan la temporada; los 3 meses captan "
     "lo reciente y se comparan con los mismos meses de la referencia. La referencia son los "
     "24 meses anteriores, para que una caída no contamine su propia vara de medir. Si caen "
     "las dos ventanas, la tendencia es persistente; si solo la corta, la caída es reciente."),
    (f"{alertas_mod.MIN_DELTA:.2f}".replace(".", ",") + " puntos",
     "Cambio mínimo, en la escala 1-5, para declarar atención, alerta u oportunidad. Con mucha "
     "muestra, una variación de 0,03★ puede ser estadísticamente anómala y no importar a nadie."),
    (f"{alertas_mod.MIN_N_LARGA} · {alertas_mod.MIN_N_CORTA} · "
     f"{alertas_mod.MIN_N_REFERENCIA} reseñas",
     "Mínimos del motor de alertas en los últimos 12 meses, en los últimos 3 y en la "
     "referencia. Por debajo, la serie queda «sin muestra suficiente», que no es lo mismo que "
     "«normal»: no ver un problema no es lo mismo que no poder verlo."),
    (f"{alertas_mod.ANIO_BASE_INDICE} = 100",
     "Base del índice mensual de valoración del Marco: la nota media de cada mes dividida "
     "entre la media de ese año y multiplicada por 100. Es fija, como en los índices "
     "oficiales: si cambiara cada año, la serie entera cambiaría de nivel y no se podrían "
     "comparar dos lecturas. Se eligió el último año completo cuando se creó el índice."),
    ("2 meses seguidos",
     "Regla de persistencia del motor de alertas: una atención, alerta u oportunidad solo se "
     "publica si el mes anterior ya apuntaba en la misma dirección. Un solo mes fuera de rango "
     "aparece en la ficha como «señal sin confirmar», sin cambiar el estado ni generar "
     "recomendaciones. Sin esta regla, una bodega estable recibía algún aviso negativo en el "
     "18 % de los años; con ella, en el 10 %. El precio es que una caída real se publica un "
     "mes más tarde."),
    (f"{alertas_mod.PESO_PREVIA} reseñas",
     "Peso de la dispersión del Marco en la de cada bodega (contracción bayesiana). Una bodega "
     "con casi todo 5★ tiene una dispersión casi nula, y una sola reseña de 4★ parecería una "
     "anomalía. En la validación retrospectiva eso producía falsas alarmas; con esta "
     "corrección desaparecen y las bodegas con mucha muestra apenas cambian."),
]

if rol == VISTA_GUIA:
    st.caption("Qué contiene cada apartado, qué significan los análisis y cuál es el origen de "
               "cada indicador.")
    try:
        from enolytics.dashboard import informe as _informe
        st.download_button("⬇️  Descargar la guía (PDF)",
                           data=_informe.generar_guia_pdf(GLOSARIO_MODELOS, FUENTES_GUIA,
                                                         UMBRALES_METODO, UMBRALES_EQUIPO),
                           file_name="ENOLYTICS_guia_de_uso.pdf", mime="application/pdf")
    except Exception as e:
        st.caption(f"(No se pudo generar el PDF de la guía: {e})")

    # Antes esto se contaba dos veces: aquí («el origen de cada indicador») y otra vez al
    # final («de dónde salen los datos»). Fundidas en una: los tres colores como encabezado
    # y las fuentes colgando de cada uno, que responde las dos preguntas a la vez
    # (observación 3 de Paula).
    st.markdown(estilo.banda("1 · Origen de los datos y grado de fiabilidad"),
                unsafe_allow_html=True)
    st.caption("Cada dato lleva una marca de color que indica **su grado de fiabilidad** y la "
               "fuente de la que procede. Nunca se mezcla una estadística oficial con una "
               "estimación sin avisar.")
    for _clave, (_icono, _nombre, _desc) in config.ORIGENES_DATO.items():
        with st.container(border=True):
            st.markdown(f"{_icono} **{_nombre}** — {_desc}")
            _fuentes = [(n, d) for n, d, o in FUENTES_GUIA if o == _clave]
            for _n, _d in _fuentes:
                st.markdown(f"- **{_n}** · {_d}")
            if not _fuentes:
                st.caption("**Sin fuente propia: no es un origen, sino un cálculo derivado** "
                           "de los datos anteriores.")
    st.caption("Algunos indicadores previstos (empleo por bodega, consumos ambientales, "
               "precios de experiencias) se completarán con cuestionarios y fuentes adicionales, "
               "porque no existen en abierto.")

    # Un dato que no es un indicador, sino sobre los indicadores: cuándo se actualizaron.
    # Sin esto, nada en la plataforma distingue un corpus de ayer de uno de hace un año.
    _hist = cargar_historial_corpus()
    if not _hist.empty:
        with st.container(border=True):
            st.markdown("🔄 **Actualización del corpus de reseñas**")
            st.caption("El corpus no es una foto fija: se incorporan las reseñas nuevas "
                       "periódicamente. Cada pasada queda anotada aquí, incluidas las que no "
                       "traen ninguna reseña, para que un fallo del proceso no se confunda "
                       "con un mes sin novedades.")
            _t = _hist.copy()
            _t["fecha"] = pd.to_datetime(_t["fecha"]).dt.strftime("%d/%m/%Y")
            _t["resena_mas_reciente"] = (pd.to_datetime(_t["resena_mas_reciente"])
                                         .dt.strftime("%d/%m/%Y"))
            _t = _t[["fecha", "origen", "nuevas", "corpus_despues", "resena_mas_reciente",
                     "bodegas_con_novedad"]]
            for _c in ("nuevas", "corpus_despues"):
                _t[_c] = _t[_c].map(lambda v: f"{int(v):,}".replace(",", "."))
            _t.columns = ["Pasada", "Origen", "Reseñas nuevas", "Corpus total",
                          "Reseña más reciente", "Bodegas con novedad"]
            st.dataframe(_t.iloc[::-1], hide_index=True, use_container_width=True)
            if len(_hist) > 2:
                st.caption("Reseñas incorporadas en cada pasada")
                _serie = _hist.set_index(pd.to_datetime(_hist["fecha"]))["nuevas"].iloc[1:]
                st.bar_chart(_serie, height=180)

    st.markdown(estilo.banda("2 · Las vistas de la plataforma"), unsafe_allow_html=True)
    for _t, _d in [(VISTA_RESUMEN, "Indicadores clave del destino, estado de las siete "
                    "inteligencias y las tres actuaciones más urgentes."),
                   (VISTA_INTELIGENCIAS, "El análisis completo, una pestaña por inteligencia, "
                    "con el detalle metodológico en desplegables."),
                   (VISTA_BODEGA, "La ficha de una bodega: reputación, competidores, análisis, "
                    "recomendaciones y su informe descargable."),
                   (VISTA_SIMULADOR, "Proyección del efecto de cuatro variables —monetización, "
                    "captación de cruceristas, respuesta a reseñas y calidad percibida— sobre el "
                    "destino. **Proyecta un escenario; no constituye una previsión.**"),
                   (VISTA_GUIA, "Este documento: contenido de cada apartado y origen de cada dato.")]:
        st.markdown(f"**{_t}** — {_d}")

    st.markdown(estilo.banda("3 · Las 7 inteligencias: qué responde cada una"),
                unsafe_allow_html=True)
    st.caption("El análisis se organiza en siete inteligencias competitivas (memoria del proyecto, "
               "alineado con la norma UNE 178502 y las categorías de SEGITTUR).")
    for _clave, _info in config.OBJETIVOS_INTELIGENCIAS.items():
        with st.container(border=True):
            st.markdown(f"**{_info['titulo']}** &nbsp; `{_info['segittur']}`")
            st.caption(_info["objetivo"])

    st.markdown(estilo.banda("4 · Los modelos analíticos"), unsafe_allow_html=True)
    for _term, _sig, _expl in GLOSARIO_MODELOS:
        st.markdown(f"**{_term}** · _{_sig}_ — {_expl}")
    st.info("**Criterio metodológico:** los textos de la plataforma **no se generan con "
            "inteligencia artificial generativa**. Se componen a partir de los datos agregados, "
            "de modo que un mismo dato produce siempre el mismo texto. Es lo que hace el "
            "resultado reproducible y auditable.")

    st.markdown(estilo.banda("5 · Los umbrales aplicados y su justificación"),
                unsafe_allow_html=True)
    st.caption("Una recomendación aparece cuando un dato cruza un umbral. Estos son todos los "
               "umbrales aplicados en la plataforma y su procedencia. **No son la misma clase de "
               "decisión**, así que van separados.")
    st.markdown("**Umbrales con base metodológica**")
    for _u, _por in UMBRALES_METODO:
        st.markdown(f"- `{_u}` — {_por}")
    st.markdown("**Umbrales fijados por criterio del equipo**")
    st.caption("A falta de una referencia publicada, estos umbrales los fija el equipo de ENOLYTICS. Son "
               "decisiones razonadas y se declaran de forma explícita.")
    for _u, _por in UMBRALES_EQUIPO:
        st.markdown(f"- `{_u}` — {_por}")
    pie_institucional()
    st.stop()

# --------------------------------------------------------------------------- #
# VISTA — SIMULADOR DE ESCENARIOS: proyecta el efecto de cuatro variables sobre el destino
# --------------------------------------------------------------------------- #
def _mil(n: float, dec: int = 0) -> str:
    """Formatea un número al estilo español (miles con punto, decimales con coma)."""
    s = f"{n:,.{dec}f}"
    return s.replace(",", "·").replace(".", ",").replace("·", ".")


if rol == VISTA_SIMULADOR:
    st.warning(
        "⚠️ **Esto proyecta un escenario, no predice el futuro.** Sirve para **ordenar "
        "prioridades y dimensionar una decisión**, no como una previsión. Los supuestos de cada "
        "palanca se explican debajo de su resultado.")

    # Cada palanca dice en qué consiste SU cuenta. Tres proyectan con un supuesto lineal;
    # la de respuesta a críticos no proyecta nada: es aritmética exacta sobre lo que ya hay.
    AVISO_PALANCA = {
        "mon": "Regla lineal: si el ingreso por visitante sube a X y todo lo demás sigue igual, "
               "los ingresos serían Y.",
        "cru": "Regla lineal: si se captara el X % de los cruceristas, serían Y visitantes más.",
        "cri": "No es una proyección: es un **cálculo exacto** sobre las críticas que ya "
               "existen. Si se contestaran X, la tasa de respuesta pasaría a Y %.",
        "cal": "Recolocación en el mapa: si el sentimiento hacia un aspecto pasara a X, el "
               "atributo se situaría aquí, con los umbrales del escenario actual.",
    }

    tab_mon, tab_cru, tab_cri, tab_cal = st.tabs(
        ["💶 Monetización", "🚢 Cruceros", "⭐ Respuesta a críticos", "🎯 Calidad percibida"])

    # ---- Palanca 1: monetización (ingreso por visitante) ----
    with tab_mon:
        st.markdown(estilo.banda("Incremento del ingreso por visitante"),
                    unsafe_allow_html=True)
        st.caption(AVISO_PALANCA["mon"])
        if acevin_ingresos.empty or acevin.empty:
            st.info("No hay datos de ingresos/visitantes (ACEVIN) para simular.")
        else:
            _iy = int(acevin_ingresos["anio"].max())
            _im = acevin_ingresos[(acevin_ingresos["ruta"] == "Marco de Jerez") &
                                  (acevin_ingresos["anio"] == _iy)]["ingresos_eur"]
            _vm = acevin[(acevin["ruta"] == "Marco de Jerez") &
                         (acevin["anio"] == _iy)]["visitantes"]
            if _im.empty or _vm.empty or _vm.iloc[0] == 0:
                st.info("Faltan ingresos o visitantes del Marco para el mismo año.")
            else:
                ing0 = float(_im.iloc[0]); vis0 = int(_vm.iloc[0])
                epv0 = ing0 / vis0
                st.caption(f"Punto de partida ({_iy}, ACEVIN): **{_mil(vis0)} visitantes** dejan "
                           f"**{_mil(ing0/1e6,1)} M€**, es decir **{_mil(epv0,1)} € por visitante**.")
                objetivo = st.slider("Ingreso por visitante objetivo (€)",
                                     min_value=float(round(epv0, 1)),
                                     max_value=float(round(epv0, 1)) + 25.0,
                                     value=float(round(epv0, 1)) + 10.0, step=0.5)
                ing1 = objetivo * vis0
                extra = ing1 - ing0
                c1, c2, c3 = st.columns(3)
                c1.metric("Ingresos proyectados", f"{_mil(ing1/1e6,1)} M€",
                          f"{_mil(extra/1e6,1)} M€", help="Con los mismos visitantes de hoy.")
                # El rótulo nombra el NÚMERO GRANDE (el objetivo que acaba de elegir el
                # usuario), no la flechita, que ya responde sola a «¿cuánto he subido?»
                # (observación 7 de Paula).
                c2.metric("Ingreso por visitante objetivo", f"{_mil(objetivo,1)} €",
                          f"{_mil(objetivo-epv0,1)} €")
                c3.metric("Variación", f"{_mil((ing1/ing0-1)*100,1)} %")
                st.caption("**Cómo se calcula:** ingresos = (ingreso por visitante objetivo) × "
                           "(visitantes actuales). **Supuesto:** el nº de visitantes no cambia; "
                           "subir el gasto medio se logra con más experiencias premium, venta en "
                           "bodega o restauración —no se deriva automáticamente del valor fijado en el control.")

    # ---- Palanca 2: captación de cruceristas ----
    with tab_cru:
        st.markdown(estilo.banda("Captación de cruceristas de la Bahía de Cádiz"),
                    unsafe_allow_html=True)
        st.caption(AVISO_PALANCA["cru"])
        if cruceros.empty:
            st.info("No hay datos de cruceros (Dataestur) para simular.")
        else:
            cru = cruceros.copy()
            cru["AÑO"] = cru["AÑO"].astype(int)
            _pa = cru.groupby("AÑO")["MES"].nunique()
            _comp = _pa[_pa >= 12].index
            cy = int(_comp.max()) if len(_comp) else int(cru["AÑO"].max())
            pax = int(cru[cru["AÑO"] == cy]["PASAJEROS_CRUCERO"].sum())
            # ingreso por visitante para traducir a euros (si existe)
            epv = None
            if not acevin_ingresos.empty and not acevin.empty:
                _iy = int(acevin_ingresos["anio"].max())
                _im = acevin_ingresos[(acevin_ingresos["ruta"] == "Marco de Jerez") &
                                      (acevin_ingresos["anio"] == _iy)]["ingresos_eur"]
                _vm = acevin[(acevin["ruta"] == "Marco de Jerez") &
                             (acevin["anio"] == _iy)]["visitantes"]
                if not _im.empty and not _vm.empty and _vm.iloc[0]:
                    epv = float(_im.iloc[0]) / int(_vm.iloc[0])
                    vis0 = int(_vm.iloc[0])
            st.caption(f"Punto de partida ({cy}, Dataestur): **{_mil(pax)} cruceristas** pasaron "
                       f"por el puerto de la Bahía de Cádiz.")
            pct = st.slider("Porcentaje de cruceristas que visita una bodega del Marco (%)",
                            min_value=0.0, max_value=10.0, value=5.0, step=0.5)
            nuevos = int(round(pax * pct / 100))
            c1, c2, c3 = st.columns(3)
            c1.metric("Nuevos visitantes/año", f"+{_mil(nuevos)}")
            if epv is not None:
                c2.metric("Ingresos asociados", f"+{_mil(nuevos*epv/1e6,2)} M€",
                          help="Nuevos visitantes × ingreso medio por visitante actual.")
                c3.metric("Sobre los visitantes de hoy", f"+{_mil(nuevos/vis0*100,1)} %")
            st.caption("**Cómo se calcula:** nuevos visitantes = (nº de cruceristas) × (% de "
                       "captación). **Supuesto:** es un **techo optimista** —cada crucerista "
                       "captado se comporta como un visitante medio actual. Requiere producto "
                       "adaptado a la escala del crucero (horarios, idioma, transporte).")

    # ---- Palanca 3: respuesta a críticos (KPI de gestión, NO predicción de estrellas) ----
    with tab_cri:
        st.markdown(estilo.banda("Respuesta a las reseñas críticas sin contestar"),
                    unsafe_allow_html=True)
        st.caption(AVISO_PALANCA["cri"])
        if resenas.empty or "respuesta_propietario" not in resenas.columns:
            st.info("No hay reseñas con dato de respuesta del propietario.")
        else:
            cri = resenas[resenas["puntuacion"] <= 2]
            _r = cri["respuesta_propietario"].astype(str).str.strip()
            con = int(((cri["respuesta_propietario"].notna()) & (_r != "") & (_r != "nan")).sum())
            tot = len(cri); sin = tot - con
            tasa0 = con / tot * 100 if tot else 0.0
            st.caption(f"Punto de partida (reseñas de Google): **{_mil(tot)} reseñas críticas "
                       f"(≤2★)** en el Marco. Contestadas: **{_mil(con)}** "
                       f"(**{_mil(tasa0,1)} %**). Sin respuesta: **{_mil(sin)}**.")
            resp = st.slider("Reseñas críticas sin respuesta que se pasarían a contestar",
                             min_value=0, max_value=int(sin), value=int(sin), step=10)
            tasa1 = (con + resp) / tot * 100 if tot else 0.0
            c1, c2 = st.columns(2)
            c1.metric("Nueva tasa de respuesta a críticos", f"{_mil(tasa1,1)} %",
                      f"{_mil(tasa1-tasa0,1)} pp")
            c2.metric("Reseñas críticas contestadas", f"{_mil(con+resp)} de {_mil(tot)}")
            st.info("**Qué mide y qué no.** Esta palanca es un **objetivo de gestión**, no una "
                    "predicción de estrellas. Contestar es la herramienta de reputación de **menor "
                    "coste y mayor visibilidad** (la consulta cada futuro visitante), pero **no se "
                    "afirma** que eleve la nota media en una cuantía determinada: eso dependería "
                    "de la calidad de cada respuesta. "
                    "Lo que el mando cuantifica es el **esfuerzo** para llegar a una tasa de "
                    "respuesta homologable a la del sector.")

    # ---- Palanca 4: calidad percibida (mover un atributo en el mapa IPA) ----
    with tab_cal:
        st.markdown(estilo.banda("Mejora de la calidad percibida de un atributo"),
                    unsafe_allow_html=True)
        st.caption(AVISO_PALANCA["cal"])
        base = ipa_desde_prca("Marco de Jerez")
        if base.empty:
            st.info("No hay tabla IPA por impacto (PRCA) para el Marco.")
        else:
            ui = float(base["importancia"].mean())
            ud = float(base["desempeno"].mean())
            attr = st.selectbox("Atributo a mejorar", sorted(base["atributo"]))
            fila = base[base["atributo"] == attr].iloc[0]
            des0 = float(fila["desempeno"])
            subida = st.slider("Mejora en la percepción del atributo (puntos sobre 5)",
                               min_value=0.0, max_value=min(1.0, round(5.0 - des0, 2)),
                               value=min(0.5, round(5.0 - des0, 2)), step=0.1)
            des1 = min(5.0, des0 + subida)
            registros = [{"atributo": r["atributo"],
                          "importancia": float(r["importancia"]),
                          "desempeno": des1 if r["atributo"] == attr else float(r["desempeno"])}
                         for _, r in base.iterrows()]
            recalc = modelo_ipa.calcular_ipa(registros, umbral_imp=ui, umbral_des=ud)
            nuevo = next(p for p in recalc if p.atributo == attr)
            cuad0 = str(fila["cuadrante"]); cuad1 = nuevo.etiqueta
            c1, c2, c3 = st.columns(3)
            c1.metric("Percepción actual", f"{_mil(des0,2)} / 5")
            c2.metric("Percepción objetivo", f"{_mil(des1,2)} / 5", f"+{_mil(subida,1)}")
            c3.metric("Umbral del mapa", f"{_mil(ud,2)} / 5",
                      help="Percepción media de los atributos: la línea que separa "
                           "«bien» de «a mejorar» en el eje vertical del IPA.")
            if cuad1 != cuad0:
                st.success(f"**«{attr}» cambiaría de cuadrante:** de _{cuad0}_ → **{cuad1}**. "
                           "Cruzaría la línea de desempeño del mapa.")
            elif des1 >= ud > des0:
                st.success(f"**«{attr}» cruzaría el umbral de desempeño** ({_mil(ud,2)}).")
            else:
                falta = ud - des1
                if falta > 0:
                    st.info(f"**«{attr}» seguiría en _{cuad1}_.** Le faltarían **{_mil(falta,2)} "
                            f"puntos** más para cruzar el umbral del mapa.")
                else:
                    st.info(f"**«{attr}» se mantiene en _{cuad1}_** (ya estaba por encima del umbral).")
            st.caption("**Cómo se calcula:** se recoloca el atributo en el mapa IPA con la nueva "
                       "percepción, dejando fijas las líneas (los umbrales del escenario actual). "
                       "**Supuesto:** subir medio punto de percepción es un **esfuerzo real** de "
                       "mejora del servicio; el simulador indica el objetivo, no la vía para alcanzarlo.")

    st.divider()
    # Nada de citar documentos internos ni quién propuso qué: quien usa la plataforma no los
    # ha visto nunca (observación 9 de Paula). Lo que sí se queda es de dónde salen los
    # modelos, que es justo lo que uno se pregunta al ver un simulador.
    st.caption("Las palancas usan modelos ya presentes en la plataforma (ingreso/visitante de "
               "ACEVIN, cruceros de Dataestur, reseñas de Google, mapa IPA por impacto/PRCA).")
    pie_institucional()
    st.stop()


# --------------------------------------------------------------------------- #
# VISTA 1 — RESUMEN EJECUTIVO: ¿cómo vamos y qué hago primero? (5 segundos)
# --------------------------------------------------------------------------- #
if rol == VISTA_RESUMEN:
    # ----------------------------------------------------------------------- #
    # Portada en lenguaje de panel (25/11/2026, elegido sobre maqueta).
    #
    # Antes eran cuatro `st.metric` en fila: cuatro cifras sueltas sin contexto, que no
    # decían si estaban bien o mal ni hacia dónde iban. Ahora cada tarjeta lleva la cifra
    # Y su serie, y las que comparan contra una media llevan el color del estado junto al
    # número —nunca el color solo—.
    # ----------------------------------------------------------------------- #
    _res_anio = resenas.assign(
        anio=pd.to_datetime(resenas["fecha"], errors="coerce", utc=True).dt.year)
    _por_anio = _res_anio.groupby("anio").agg(n=("resena_id", "count"),
                                              nota=("puntuacion", "mean")).dropna()
    _por_anio = _por_anio[_por_anio.index >= 2016]
    _serie_nota = [round(v, 3) for v in _por_anio["nota"]]
    _nota_act = resenas["puntuacion"].mean()
    _delta = (_serie_nota[-1] - _serie_nota[-2]) if len(_serie_nota) > 1 else 0.0

    c1, c2, c3 = st.columns(3)

    with c1:
        _txt_delta = f"{_delta:+.2f}".replace(".", ",")
        _txt_nota = f"{_nota_act:.2f}".replace(".", ",")
        _col_delta = estilo.VERDE_OK if _delta >= 0 else estilo.ROJO_MAL
        st.markdown(estilo.tarjeta(
            "Valoración del destino — interanual",
            f'<div class="eno-cifra">'
            f'<div class="mitad"><span class="grande '
            f'{"verde" if _delta >= 0 else "rojo"}">{_txt_delta}</span>'
            f'<span class="eno-bajo">({int(_por_anio.index[-1])} vs '
            f'{int(_por_anio.index[-2])})</span></div>'
            f'<div class="mitad">{estilo.chispa(_serie_nota, _col_delta)}'
            f'<span class="eno-bajo"><b>{_txt_nota} / 5</b>'
            f'nota media actual</span></div></div>',
            f"Google · serie {int(_por_anio.index[0])}-{int(_por_anio.index[-1])}"),
            unsafe_allow_html=True)

    # Sentimiento por atributo: el peor del destino y la lista completa
    _sent = cargar_sentimiento()
    _por_atrib = (_sent.groupby("atributo")["sentimiento"].mean().sort_values(ascending=False)
                  if not _sent.empty else pd.Series(dtype=float))
    _media_atrib = _sent["sentimiento"].mean() if not _sent.empty else 0.0

    with c2:
        if not _por_atrib.empty:
            _peor = _por_atrib.index[-1]
            _peor_v = _por_atrib.iloc[-1]
            _s = _sent[_sent["atributo"] == _peor].assign(
                anio=pd.to_datetime(_sent[_sent["atributo"] == _peor]["fecha"],
                                    errors="coerce", utc=True).dt.year)
            _ev = _s.groupby("anio").agg(v=("sentimiento", "mean"), n=("resena_id", "count"))
            _ev = _ev[(_ev.index >= 2016) & (_ev["n"] >= 8)]
            st.markdown(estilo.tarjeta(
                f"{_peor} — nivel",
                f'<div class="eno-cifra">'
                f'<div class="mitad"><span class="grande rojo">'
                f'{_peor_v:.2f}'.replace(".", ",") +
                f'</span><span class="eno-bajo">(sobre 5)</span></div>'
                f'<div class="mitad">{estilo.chispa([round(v, 3) for v in _ev["v"]], estilo.AZUL)}'
                f'<span class="eno-bajo"><b>{int(_ev.index[0])}-{int(_ev.index[-1])}</b>'
                f'evolución anual</span></div></div>',
                "El peor de los ocho atributos · la línea es el año a año, que es ruidoso"),
                unsafe_allow_html=True)

    with c3:
        if not _por_atrib.empty:
            st.markdown(estilo.tarjeta(
                "Atributos por encima y por debajo de la media",
                estilo.barras_atributo([(a, v) for a, v in _por_atrib.items()], _media_atrib),
                f"Media del destino: {_media_atrib:.2f} sobre 5".replace(".", ",")),
                unsafe_allow_html=True)

    d1, d2, d3 = st.columns([2, 1, 1])

    with d1:
        with st.container(border=True):
            st.markdown("**Volumen y valoración, año a año**")
            _t1, _t2 = st.tabs(["Reseñas", "Nota media"])
            with _t1:
                barras(_por_anio["n"].rename("Reseñas"), alto=250)
            with _t2:
                barras(_por_anio["nota"].round(2).rename("Nota media"), alto=250)
            st.caption(f"{int(_por_anio.index[-1])} llega hasta la última reseña "
                       f"descargada: no es un año completo.")

    with d2:
        _cinco = (resenas["puntuacion"] == 5).mean() * 100
        _n5 = int((resenas["puntuacion"] == 5).sum())
        st.markdown(estilo.tarjeta(
            "Reseñas de 5 estrellas",
            estilo.anillo(_cinco, "del total"),
            f"{_n5:,} de {len(resenas):,} reseñas".replace(",", ".")),
            unsafe_allow_html=True)

    with d3:
        _resp = resenas.groupby("bodega")["respuesta_propietario"].apply(
            lambda s: s.notna().any())
        _pct = _resp.mean() * 100 if len(_resp) else 0.0
        st.markdown(estilo.tarjeta(
            "Bodegas que responden",
            estilo.anillo(_pct, f"de las {len(_resp)} bodegas"),
            f"{int(_resp.sum())} contestan alguna reseña; {int((~_resp).sum())} no "
            f"contestan ninguna"),
            unsafe_allow_html=True)

    st.divider()

    # --- Motor de alertas: qué ha cambiado en el último mes completo ---
    with st.container(border=True):
        panel_alertas_destino()

    st.divider()

    # --- Semáforo: estado de las 7 inteligencias (lo calcula el motor) ---
    with st.container(border=True):
        pintar_semaforo(semaforo_inteligencias(recs_destino))

    st.divider()

    # --- Qué hacer primero: solo las 3 más urgentes ---
    with st.container(border=True):
        pintar_recomendaciones(
            recs_destino,
            titulo="🎯 Prioridades de actuación",
            vacio="No hay recomendaciones pendientes con los datos actuales.",
            limite=3)

    st.caption("El detalle de cada indicador, con sus fuentes y cautelas, está en "
               "**🧭 Las 7 inteligencias** (barra lateral).")
    pie_institucional()
    st.stop()


# --------------------------------------------------------------------------- #
# VISTA 2 — LAS 7 INTELIGENCIAS: el análisis completo
# --------------------------------------------------------------------------- #
if rol == VISTA_INTELIGENCIAS:
    st.caption("Una pestaña por cada una de las **7 inteligencias competitivas** del modelo "
               "ENOLYTICS. Cada pestaña abre con los indicadores principales; el detalle, en los desplegables.")
    leyenda_origenes()
    st.caption("Cada pestaña cierra con **las recomendaciones de su propia inteligencia**, "
               "junto al dato que las justifica. La lista completa y priorizada del destino "
               "está en **🏠 Resumen ejecutivo**.")

    tab_eco, tab_mer, tab_comp, tab_cli, tab_neg, tab_tec, tab_sos = st.tabs(
        ["💶 Económica", "📈 Mercado", "🥊 Competidores", "😊 Clientes",
         "🏛️ Negocios", "🖥️ Tecnológica", "🌱 Sostenibilidad"])

    # Precálculo del gasto anual (Dataestur), reutilizado en Económica y Mercado
    gasto_anio = pd.DataFrame()
    anio_ref = None
    if not gasto_cadiz.empty:
        _pa = gasto_cadiz.groupby("AÑO")["MES"].nunique()
        _comp = _pa[_pa >= 12].index
        anio_ref = int(_comp.max()) if len(_comp) else int(gasto_cadiz["AÑO"].max())
        gasto_anio = gasto_cadiz[gasto_cadiz["AÑO"] == anio_ref]

    # ----- 1. Inteligencia Económica -----
    with tab_eco:
        cabecera_inteligencia("economica")
        st.caption("Impacto económico del enoturismo. Fuentes oficiales: ACEVIN (ingresos del "
                   "enoturismo) y Dataestur (gasto turístico en Cádiz). "
                   "Pendiente: facturación y empleo por bodega (SABI).")

        # --- Rentabilidad: ingresos del enoturismo y monetización por visitante (ACEVIN) ---
        if not acevin_ingresos.empty and not acevin.empty:
            ing = acevin_ingresos[acevin_ingresos["ruta"] != "TOTAL Rutas del Vino de España"]
            total = acevin_ingresos[acevin_ingresos["ruta"] == "TOTAL Rutas del Vino de España"]
            anio_i = int(acevin_ingresos["anio"].max())
            vis_i = (acevin[acevin["anio"] == anio_i].set_index("ruta")["visitantes"])

            mon = ing.copy()
            mon["visitantes"] = mon["ruta"].map(vis_i)
            mon = mon.dropna(subset=["visitantes"])
            mon["eur_por_visitante"] = (mon["ingresos_eur"] / mon["visitantes"]).round(1)

            foco_m = mon[mon["ruta"] == "Marco de Jerez"]
            if not foco_m.empty:
                fuente("oficial", f"ACEVIN, informe de visitas {anio_i}. El «ingreso por "
                                  f"visitante» lo calcula ENOLYTICS (ingresos ÷ visitantes).")
                e1, e2, e3 = st.columns(3)
                e1.metric(f"Ingresos del enoturismo ({anio_i})",
                          f"{foco_m['ingresos_eur'].iloc[0] / 1e6:.1f} M€",
                          help="Ingresos por visitas a bodegas y museos del Marco (ACEVIN). "
                               "No incluye alojamiento ni restauración.")
                # La comparación cuelga de la tarjeta A LA QUE SE JUZGA (el Marco), no de la
                # media: puesta en la media, la flecha verde decía justo lo contrario de lo
                # que pasa (observación 6 de Paula).
                media_nac = total["ingresos_eur"].iloc[0] / 3_036_878 if not total.empty else None
                e2.metric("Ingreso por visitante", f"{foco_m['eur_por_visitante'].iloc[0]:.1f} €",
                          (f"{foco_m['eur_por_visitante'].iloc[0] - media_nac:+.1f} € vs media "
                           f"nacional") if media_nac is not None else None)
                if media_nac is not None:
                    e3.metric("Media nacional", f"{media_nac:.1f} €",
                              help="Ingreso medio por visitante en el conjunto de las Rutas del "
                                   "Vino de España.")

                st.markdown("**Ingreso por visitante frente a las rutas líderes**")
                barras(mon.set_index("ruta")["eur_por_visitante"], destacar="Marco de Jerez")

                mejor = mon.sort_values("eur_por_visitante", ascending=False).iloc[0]
                if mejor["ruta"] != "Marco de Jerez":
                    epv_marco = foco_m["eur_por_visitante"].iloc[0]
                    brecha = mejor["eur_por_visitante"] - epv_marco
                    # Dos cosas ciertas a la vez, y las dos importan: por encima de la media
                    # y muy por debajo del líder. Dicho junto, para que no parezca una
                    # contradicción con la tarjeta de arriba (observación 6 de Paula).
                    situa = (f"**Por encima de la media de las rutas españolas** "
                             f"({media_nac:.1f} €) **y a {brecha:.1f} € del líder.** "
                             if media_nac is not None else "")
                    st.warning(
                        f"⚠️ **Brecha de monetización:** {situa}El Marco ingresa "
                        f"**{epv_marco:.1f} € por visitante**, frente a "
                        f"los **{mejor['eur_por_visitante']:.1f} €** de *{mejor['ruta']}* "
                        f"(**{brecha:.1f} € menos por cada visita**). Lidera en volumen, pero "
                        f"convierte menos cada visita en ingreso: margen en precio de la visita, "
                        f"venta en tienda y experiencias premium."
                    )
                st.caption("⚠️ Cobertura parcial: ACEVIN solo publica en texto los ingresos de las "
                           "rutas destacadas; el resto va en un gráfico como imagen.")
                st.divider()
        if gasto_anio.empty:
            st.info("Sin datos de gasto todavía.")
        else:
            fuente("estimado", "Gasto turístico con tarjeta de **toda la provincia de Cádiz** "
                               "(Dataestur/SEGITTUR). Es una **aproximación**: no aísla el gasto "
                               "específicamente enoturístico.")
            nac = gasto_anio[gasto_anio["TIPO_ORIGEN"] == "Total Nacional"]["GASTO"].sum()
            intl = gasto_anio[gasto_anio["TIPO_ORIGEN"] == "Internacional"]["GASTO"].sum()
            m1, m2, m3 = st.columns(3)
            m1.metric(f"Gasto turístico total {anio_ref}", f"{(nac + intl) / 1e6:,.0f} M€")
            m2.metric("Gasto internacional", f"{intl / 1e6:,.0f} M€",
                      f"{intl / (nac + intl) * 100:.0f}% del total")
            m3.metric("Gasto nacional", f"{nac / 1e6:,.0f} M€")
            st.caption("Evolución mensual del gasto con tarjeta (€)")
            serie = gasto_cadiz[gasto_cadiz["TIPO_ORIGEN"].isin(["Total Nacional", "Internacional"])]
            pivot = serie.pivot_table(index="fecha", columns="TIPO_ORIGEN", values="GASTO", aggfunc="sum")
            lineas(pivot)
        recomendaciones_inteligencia(recs_destino, "Económica")

    # ----- 2. Inteligencia de Mercado -----
    with tab_mer:
        cabecera_inteligencia("mercado")
        st.caption("Demanda y percepción del destino. Fuentes: Google Trends (interés de "
                   "búsqueda) y Dataestur (gasto y percepción). Comparación con las rutas "
                   "del vino competidoras.")
        if gasto_anio.empty and satisf_cadiz.empty and trends_temporal.empty:
            st.info("Sin datos de mercado todavía.")

        # --- 🚢 Cruceristas: el mercado cautivo a 40 minutos ---
        if not cruceros.empty:
            st.subheader("🚢 Cruceristas del puerto de Cádiz")
            fuente("oficial", "Dataestur — tráfico portuario de la **Bahía de Cádiz**. El "
                              "crucerista atraca a **40 minutos de las bodegas de Jerez** y hace "
                              "excursión de día (ACEVIN: ~30% de los enoturistas no pernocta).")

            # Año de referencia: el último COMPLETO que además exista en ACEVIN, para poder
            # comparar peras con peras (los cruceros van más adelantados que ACEVIN).
            anios_ok = cruceros.groupby("AÑO")["MES"].nunique()
            completos = set(int(a) for a in anios_ok[anios_ok >= 12].index)
            anios_acevin = set(int(a) for a in acevin["anio"].unique()) if not acevin.empty else set()
            comunes = completos & anios_acevin
            anio_c = max(comunes) if comunes else (max(completos) if completos
                                                   else int(cruceros["AÑO"].max()))

            g = cruceros[cruceros["AÑO"] == anio_c]
            n_cru = int(g["PASAJEROS_CRUCERO"].sum())
            n_esc = int(g["CRUCEROS"].sum())

            # Variación interanual, solo si el año anterior también está completo.
            d_cru = d_esc = None
            if (anio_c - 1) in completos:
                g0 = cruceros[cruceros["AÑO"] == anio_c - 1]
                n_cru0, n_esc0 = int(g0["PASAJEROS_CRUCERO"].sum()), int(g0["CRUCEROS"].sum())
                if n_cru0:
                    d_cru = (f"{(n_cru / n_cru0 - 1) * 100:+.1f}% vs {anio_c - 1}"
                             .replace(".", ","))
                if n_esc0:
                    d_esc = (f"{(n_esc / n_esc0 - 1) * 100:+.1f}% vs {anio_c - 1}"
                             .replace(".", ","))

            c1, c2, c3 = st.columns(3)
            c1.metric(f"Cruceristas en Cádiz ({anio_c})", f"{n_cru:,}".replace(",", "."), d_cru)
            c2.metric("Escalas de crucero", f"{n_esc:,}".replace(",", "."), d_esc)

            # Comparación con los visitantes a bodegas del Marco (ACEVIN)
            if not acevin.empty:
                v = acevin[(acevin["anio"] == anio_c) & (acevin["ruta"] == "Marco de Jerez")]
                if not v.empty:
                    n_bod = int(v["visitantes"].iloc[0])
                    # La diferencia se cuenta DESDE la tarjeta que la lleva. Estaba al revés
                    # (n_cru − n_bod): al ser positiva, salía flecha verde en la tarjeta de las
                    # bodegas, o sea justo lo contrario del aviso rojo de debajo. Es el mismo
                    # patrón de la observación 6 de Paula, encontrado al repasar todas las
                    # tarjetas con delta, como ella pedía.
                    c3.metric("Visitantes a bodegas del Marco", f"{n_bod:,}".replace(",", "."),
                              f"{n_bod - n_cru:+,}".replace(",", ".") + " vs cruceristas")
                    if n_cru > n_bod:
                        st.error(
                            f"🚨 **El puerto de Cádiz recibe más cruceristas "
                            f"({n_cru:,}".replace(",", ".") +
                            f") que visitantes el conjunto de las bodegas del Marco "
                            f"({n_bod:,}".replace(",", ".") +
                            f").** Es un **mercado cautivo** que desembarca a 40 minutos de Jerez "
                            f"y constituye demanda potencial no captada por el destino."
                        )

            # --- El cruce de estacionalidades (la oportunidad) ---
            est_res = estacionalidad_resenas(resenas)
            if not est_res.empty:
                cru_mes = cruceros.groupby("MES")["PASAJEROS_CRUCERO"].mean()
                idx_cru = (cru_mes / cru_mes.max() * 100).round(0)
                idx_eno = (est_res / est_res.max() * 100).round(0)
                meses = ["Ene", "Feb", "Mar", "Abr", "May", "Jun",
                         "Jul", "Ago", "Sep", "Oct", "Nov", "Dic"]
                comp = pd.DataFrame({
                    "Cruceros": [idx_cru.get(m, 0) for m in range(1, 13)],
                    "Enoturismo": [idx_eno.get(m, 0) for m in range(1, 13)],
                }, index=meses)

                st.markdown("**Estacionalidad cruzada: afluencia de cruceristas frente a visitas a bodegas**")
                fuente("estimado", "El índice de cruceros es dato oficial; el de enoturismo es un "
                                   "**proxy**: el mes en que se escriben las reseñas (aproxima el "
                                   "mes de visita). Ambos en escala 0-100 sobre su propio máximo.")
                lineas(comp)

                # Meses con crucero alto y enoturismo bajo = oportunidad
                oport = comp[(comp["Cruceros"] >= 70) & (comp["Enoturismo"] <= 65)]
                if not oport.empty:
                    lista = ", ".join(f"**{m}** (cruceros {int(r['Cruceros'])} / enoturismo "
                                      f"{int(r['Enoturismo'])})" for m, r in oport.iterrows())
                    st.warning(
                        f"🎯 **Oportunidad de desestacionalización:** en {lista} el puerto está "
                        f"cerca de su máximo mientras la afluencia a bodegas desciende. "
                        f"**Es demanda potencial para los meses de menor actividad**, a cuarenta "
                        f"minutos del destino y concentrada precisamente cuando el enoturismo "
                        f"registra sus mínimos."
                    )
            st.divider()

        # --- ✈️ Conectividad aérea: el ÚNICO indicador que mira al futuro ---
        if not aereo_mercados.empty:
            st.subheader("✈️ Demanda aérea futura y mercados emisores")
            fuente("oficial", "Dataestur (SEGITTUR) — conectividad aérea de **Jerez de la "
                              "Frontera** (ciudad destino propia). Búsquedas y reservas de vuelo "
                              "**según la fecha en que se quiere viajar**: es el **único "
                              "indicador de ENOLYTICS que se adelanta al viaje**.")

            # Horizonte futuro
            if not aereo_busquedas.empty and "fecha" in aereo_busquedas.columns:
                ult = aereo_busquedas["fecha"].max()
                hoy = pd.Timestamp.today().normalize().replace(day=1)
                meses_fut = max(0, (ult.year - hoy.year) * 12 + (ult.month - hoy.month))
                if meses_fut > 0:
                    st.success(f"🔮 Hay datos de demanda **hasta {ult:%B de %Y}**: "
                               f"**{meses_fut} mes(es) por delante** de hoy.")

            mer = aereo_mercados[aereo_mercados["pais"] != "Total"].copy()

            # --- Demanda SIN conectividad directa (el hallazgo) ---
            if not aereo_capacidad.empty:
                asientos = (aereo_capacidad[aereo_capacidad["PAIS_ORIGEN"] != "Total"]
                            .groupby("PAIS_ORIGEN")["ASIENTOS"].sum())
                mer["asientos_directos"] = mer["pais"].map(asientos).fillna(0).astype(int)
                sin_vuelo = (mer[(mer["asientos_directos"] == 0) & (mer["busquedas"] >= 100_000)]
                             .sort_values("busquedas", ascending=False))
                if not sin_vuelo.empty:
                    total_b = int(sin_vuelo["busquedas"].sum())
                    st.error(
                        f"🚨 **Demanda potencial desatendida: {total_b:,}".replace(",", ".") +
                        f" búsquedas de vuelo desde países SIN un solo asiento directo a Jerez.**"
                        f" Los mayores: " +
                        ", ".join(f"**{r['pais']}** ({int(r['busquedas']):,})".replace(",", ".")
                                  for _, r in sin_vuelo.head(4).iterrows()) +
                        ". Existe demanda de desplazamiento que **no encuentra vuelo directo**."
                    )
                    st.caption("Países con demanda de búsqueda alta y **cero conectividad directa**")
                    st.dataframe(
                        sin_vuelo[["pais", "busquedas", "reservas", "conversion_pct",
                                   "antelacion_busqueda", "estancia_prevista"]].rename(columns={
                            "pais": "País", "busquedas": "Búsquedas", "reservas": "Reservas",
                            "conversion_pct": "Conversión %",
                            "antelacion_busqueda": "Antelación (días)",
                            "estancia_prevista": "Estancia prevista (días)"}),
                        use_container_width=True, hide_index=True)

            # --- Ranking de mercados emisores (detalle, plegado) ---
            top = mer.sort_values("busquedas", ascending=False).head(12)
            with st.expander("📊 Ver el ranking completo de mercados emisores"):
                st.markdown("**Mercados emisores por volumen de búsqueda de vuelo**")
                barras(top.set_index("pais")["busquedas"])
                st.caption("«Conversión» = qué porcentaje de las búsquedas acaba en reserva. Un "
                           "mercado que busca mucho y reserva poco es **demanda no capturada**.")
                st.dataframe(
                    top[["pais", "busquedas", "reservas", "conversion_pct",
                         "antelacion_busqueda", "estancia_prevista"]].rename(columns={
                        "pais": "País", "busquedas": "Búsquedas", "reservas": "Reservas",
                        "conversion_pct": "Conversión %",
                        "antelacion_busqueda": "Antelación (días)",
                        "estancia_prevista": "Estancia prevista (días)"}),
                    use_container_width=True, hide_index=True)

            st.caption("La **antelación de compra** y la **estancia prevista** de cada mercado "
                       "están en la pestaña **😊 Clientes** (perfil y planificación del viaje). "
                       "Los **asientos programados**, en **🏛️ Negocios** (infraestructura).")
            st.divider()

        # --- Interés de búsqueda (Google Trends) — apoyo, plegado ---
        if not trends_temporal.empty:
            with st.expander("🔍 Interés de búsqueda en Google frente a las rutas competidoras"):
                termcols = [c for c in trends_temporal.columns if c != "fecha"]
                foco = next((c for c in termcols if "Jerez" in c), termcols[0])
                # Google devuelve datos semanales en 5 años: remuestreamos a meses.
                mensual = (trends_temporal.set_index("fecha")[termcols]
                           .resample("MS").mean())
                medias = mensual.mean().sort_values(ascending=False)
                rank = list(medias.index).index(foco) + 1

                # Tendencia del foco: primeros vs. últimos 24 meses (2 años)
                serie_foco = mensual[foco].dropna()
                n = min(24, len(serie_foco) // 2)
                ini, fin = serie_foco.head(n).mean(), serie_foco.tail(n).mean()
                var = (fin - ini) / ini * 100 if ini else 0.0

                fuente("observado", "Google Trends sobre el término «bodegas [zona]», usado como "
                                    "**proxy de intención de visita**. Escala relativa (0-100), "
                                    "no es volumen absoluto de búsquedas.")
                c1, c2, c3 = st.columns(3)
                etq_foco = foco.replace("bodegas ", "").strip()
                c1.metric(f"Posición de {etq_foco}", f"{rank}º de {len(termcols)}",
                          help="Ranking por interés medio frente a las rutas competidoras.")
                c2.metric(f"Interés medio de {etq_foco}", f"{medias[foco]:.0f}",
                          f"líder: {medias.index[0].replace('bodegas ', '')} ({medias.iloc[0]:.0f})")
                c3.metric("Tendencia de la demanda", f"{var:+.0f}%",
                          help="Variación entre los primeros y los últimos 2 años.")

                suave = mensual.rolling(6, min_periods=2).mean()
                suave.columns = [c.replace("bodegas ", "") for c in suave.columns]
                st.caption("Evolución del interés (media móvil de 6 meses)")
                lineas(suave)

                if not trends_regiones.empty:
                    top_r = trends_regiones.head(8).set_index("comunidad")["interes"]
                    st.caption(f"Origen de la demanda: comunidades que más buscan «{foco}»")
                    barras(top_r)

        # --- Gasto y percepción (Dataestur) — apoyo, plegado ---
        if not gasto_anio.empty or not satisf_cadiz.empty:
            with st.expander("💳 Gasto y percepción del visitante en Cádiz (Dataestur)"):
                if not gasto_anio.empty:
                    st.markdown(f"**Gasto por procedencia del turista ({anio_ref})**")
                    comp = (gasto_anio[gasto_anio["TIPO_ORIGEN"].isin(
                        ["Internacional", "Interregional", "Regional"])]
                        .groupby("TIPO_ORIGEN")["GASTO"].sum() / 1e6)
                    barras(comp)
                if not satisf_cadiz.empty:
                    idx_cols = [c for c in satisf_cadiz.columns if c.startswith("IN")]
                    medias_p = satisf_cadiz[idx_cols].apply(pd.to_numeric, errors="coerce").mean()
                    st.markdown("**Índices de percepción del visitante (media, sobre 100)**")
                    s1, s2, s3, s4 = st.columns(4)
                    s1.metric("Percepción global", f"{medias_p.get('INIDICE_PERCEPCION_TURISTICA_GLOBAL', float('nan')):.0f}")
                    s2.metric("Satisf. productos", f"{medias_p.get('INDICE_SATISFACCION_PRODUCTOS_TURISTICOS', float('nan')):.0f}")
                    s3.metric("Seguridad", f"{medias_p.get('INDICE_PERCEPCION_SEGURIDAD', float('nan')):.0f}")
                    s4.metric("Clima", f"{medias_p.get('INDICE_PERCEPCION_CLIMATICA', float('nan')):.0f}")
        recomendaciones_inteligencia(recs_destino, "Mercado")

    # ----- 3. Inteligencia de Competidores -----
    with tab_comp:
        cabecera_inteligencia("competidores")
        st.caption("El Marco de Jerez **frente a otras rutas del vino de España**. "
                   "Fuente oficial: Observatorio Turístico de Rutas del Vino de España (ACEVIN).")

        # --- A. Posición del Marco entre las rutas del vino (ACEVIN) ---
        if acevin.empty:
            st.info("Sin datos de ACEVIN todavía.")
        else:
            FOCO = "Marco de Jerez"
            ult = int(acevin["anio"].max())
            prev = int(acevin[acevin["anio"] < ult]["anio"].max()) if (acevin["anio"] < ult).any() else None

            rank_ult = (acevin[acevin["anio"] == ult]
                        .sort_values("visitantes", ascending=False)
                        .reset_index(drop=True))
            pos = int(rank_ult.index[rank_ult["ruta"] == FOCO][0]) + 1 if FOCO in set(rank_ult["ruta"]) else None
            vis_ult = int(rank_ult.loc[rank_ult["ruta"] == FOCO, "visitantes"].iloc[0]) if pos else 0

            fuente("oficial", f"ACEVIN — Observatorio Turístico de las Rutas del Vino de España, "
                              f"informes {int(acevin['anio'].min())}-{ult}.")
            c1, c2, c3 = st.columns(3)
            c1.metric(f"Posición del Marco ({ult})", f"{pos}º de {len(rank_ult)}",
                      help="Ranking por nº de visitantes a bodegas y museos (ACEVIN).")
            c2.metric(f"Visitantes {ult}", f"{vis_ult:,}".replace(",", "."))
            if prev:
                vis_prev = acevin[(acevin["anio"] == prev) & (acevin["ruta"] == FOCO)]["visitantes"]
                if not vis_prev.empty and int(vis_prev.iloc[0]):
                    var = (vis_ult - int(vis_prev.iloc[0])) / int(vis_prev.iloc[0]) * 100
                    c3.metric(f"Crecimiento vs {prev}", f"{var:+.1f}%".replace(".", ","))

            st.markdown(f"**Visitantes por ruta del vino ({ult})**")
            barras(rank_ult.set_index("ruta")["visitantes"], destacar=FOCO)

            st.markdown("**Evolución de visitantes por ruta**")
            piv = acevin.pivot_table(index="anio", columns="ruta", values="visitantes")
            lineas(piv)

            # Tabla-ranking con crecimiento interanual (detalle, plegado)
            if prev:
                _exp_rank = st.expander("📊 Ver la tabla completa de rutas del vino")
                tab = rank_ult.merge(
                    acevin[acevin["anio"] == prev][["ruta", "visitantes"]],
                    on="ruta", how="left", suffixes=("", "_prev"))
                tab["Crecimiento"] = ((tab["visitantes"] - tab["visitantes_prev"])
                                      / tab["visitantes_prev"] * 100).round(1)
                tab.insert(0, "Pos.", range(1, len(tab) + 1))
                with _exp_rank:
                    st.dataframe(
                        tab[["Pos.", "ruta", "visitantes", "visitantes_prev", "Crecimiento"]].rename(
                        columns={"ruta": "Ruta del vino", "visitantes": f"Visitantes {ult}",
                                     "visitantes_prev": f"Visitantes {prev}",
                                     "Crecimiento": "Crec. %"}),
                        use_container_width=True, hide_index=True,
                    )

            # --- A-bis. Comparación de la OFERTA entre rutas (indicador de la Tabla 1) ---
            if not acevin_oferta.empty:
                st.divider()
                st.markdown("**Oferta enoturística por ruta** (servicios y entidades asociadas)")
                fuente("oficial", "ACEVIN (37 rutas). El indicador «visitantes por servicio» lo "
                                  "calcula ENOLYTICS cruzando visitantes ÷ servicios.")
                of = (acevin_oferta.sort_values("servicios", ascending=False)
                      .reset_index(drop=True))
                fila_foco = of[of["ruta"] == FOCO]
                serv_foco = int(fila_foco["servicios"].iloc[0]) if not fila_foco.empty else None
                pos_of = int(fila_foco.index[0]) + 1 if not fila_foco.empty else None

                # Cruce oferta × visitantes → intensidad de uso de la oferta
                cruce = rank_ult.merge(of[["ruta", "servicios"]], on="ruta", how="inner")
                cruce["vis_por_servicio"] = (cruce["visitantes"] / cruce["servicios"]).round(0)
                cruce = cruce.sort_values("vis_por_servicio", ascending=False)

                o1, o2 = st.columns(2)
                if serv_foco:
                    o1.metric("Servicios del Marco", serv_foco,
                              f"{pos_of}º de {len(of)} rutas en oferta",
                              delta_color="off")
                if not cruce.empty and FOCO in set(cruce["ruta"]):
                    vps = int(cruce.loc[cruce["ruta"] == FOCO, "vis_por_servicio"].iloc[0])
                    o2.metric("Visitantes por servicio", f"{vps:,}".replace(",", "."),
                              help="Visitantes de la ruta ÷ nº de servicios y entidades. "
                                   "Un valor muy alto indica que la oferta va por detrás "
                                   "de la demanda.")

                st.caption("Top 12 rutas por tamaño de la oferta")
                barras(of.head(12).set_index("ruta")["servicios"], destacar=FOCO)

                # Ojo: los dos rankings NO son comparables. El de oferta sale de las rutas con
                # dato de servicios y el de visitantes, de las (muchas menos) que publican
                # visitantes. Antes se cruzaban para concluir «la oferta no acompaña a la
                # demanda», y el dato dice lo contrario: el Marco está por encima de la mediana
                # de oferta. Se sustituye por una lectura que sí se sostiene.
                if serv_foco and not of.empty:
                    mediana_of = float(of["servicios"].median())
                    por_encima = int((of["servicios"] > serv_foco).sum())
                    st.info(
                        f"ℹ️ **La oferta del Marco está por encima de la media del conjunto:** "
                        f"**{serv_foco} servicios**, frente a una mediana de "
                        f"**{mediana_of:.0f}** entre las {len(of)} rutas con dato. Solo "
                        f"**{por_encima}** la superan. "
                        f"El margen de mejora del destino no está, por tanto, en el **número** "
                        f"de servicios: está en **el ingreso que genera cada visita** (ver *Económica*)."
                    )
                    st.caption("Los puestos de oferta y de visitantes no son comparables entre sí: "
                               "se calculan sobre conjuntos distintos de rutas, porque no todas "
                               "publican ambos datos.")
                st.caption("Visitantes por servicio (a más alto, más tensionada está la oferta)")
                barras(cruce.set_index("ruta")["vis_por_servicio"], destacar=FOCO)

            # --- B. Demanda real vs. interés digital (el contraste estratégico) ---
            if not trends_temporal.empty:
                st.divider()
                st.markdown("**Demanda real (visitas) vs. interés digital (búsquedas)**")
                tcols = [c for c in trends_temporal.columns if c != "fecha"]
                medias_t = trends_temporal[tcols].mean().sort_values(ascending=False)
                lider_t = medias_t.index[0].replace("bodegas ", "")
                if pos == 1 and "Jerez" not in lider_t:
                    vis_fmt = f"{vis_ult:,}".replace(",", ".")
                    st.warning(
                        f"⚠️ **Paradoja competitiva:** el Marco de Jerez es **1º de España en "
                        f"visitantes reales** ({vis_fmt} en {ult}), pero **no lidera el interés "
                        f"de búsqueda** en Google (lo lidera *{lider_t}*). Hay margen de mejora "
                        f"en captación y posicionamiento digital."
                    )
                st.caption(
                    "Matiz: ACEVIN cuenta Rioja Alta y Rioja Alavesa como **rutas separadas**. "
                    "Sumadas, la Rioja supera al Marco en visitantes, lo que ayuda a explicar su "
                    "mayor volumen de búsquedas. El Marco es líder **como ruta individual**."
                )

        # --- C. Posicionamiento dentro del Marco (benchmarking interno) ---
        st.divider()
        with st.expander("Posicionamiento dentro del Marco (reputación por bodega)"):
            if censo.empty:
                st.info("Sin datos de reseñas todavía.")
            else:
                st.caption("Reputación online de cada bodega del Marco. El análisis competitivo "
                           "IPCA por bodega está en la vista 'Bodega individual'.")
                fuente("observado", "Censo de reseñas y notas de Google Maps.")
                cen = censo.dropna(subset=["total_resenas"]).sort_values("total_resenas", ascending=False)
                cola, colb = st.columns(2)
                with cola:
                    st.caption("Nº de reseñas por bodega (Top 15)")
                    barras(cen.head(15).set_index("bodega")["total_resenas"])
                with colb:
                    st.caption("Nota media por bodega (Top 15 por reseñas)")
                    barras(cen.head(15).set_index("bodega")["rating"])
                st.dataframe(
                    cen[["bodega", "nombre_google", "rating", "total_resenas"]].rename(
                        columns={"bodega": "Bodega", "nombre_google": "Nombre en Google",
                                 "rating": "Nota", "total_resenas": "Reseñas"}),
                    use_container_width=True, hide_index=True,
                )

        st.caption("⚠️ Todavía no disponible: **comparación de precios** de servicios "
                   "enoturísticos y **estrategias diferenciadoras** de otras rutas.")
        recomendaciones_inteligencia(recs_destino, "Competidores")

    # ----- 4. Inteligencia de Clientes -----
    with tab_cli:
        cabecera_inteligencia("clientes")
        st.caption("Satisfacción, perfil y atributos valorados por el visitante. Fuentes: "
                   f"reseñas de Google ({n_resenas()}) y Observatorio de la Demanda de ACEVIN.")

        # --- Volumen de visitas al Marco (indicador de la Tabla 1) ---
        if not acevin.empty:
            _u = int(acevin["anio"].max())
            _v = acevin[(acevin["anio"] == _u) & (acevin["ruta"] == "Marco de Jerez")]["visitantes"]
            if not _v.empty:
                st.metric(f"Volumen de visitas a bodegas y museos del Marco ({_u})",
                          f"{int(_v.iloc[0]):,}".replace(",", "."),
                          help="Visitas registradas a bodegas y museos del vino del Marco, "
                               "según el observatorio de ACEVIN.")
                fuente("oficial", "ACEVIN — Observatorio Turístico de las Rutas del Vino.")

        # --- Perfil del enoturista (benchmark NACIONAL de ACEVIN) ---
        if not acevin_demanda.empty:
            with st.expander("👤 Perfil del enoturista — *benchmark nacional* (ACEVIN)",
                             expanded=True):
                fuente("oficial", "ACEVIN — Análisis de la demanda turística (628 encuestas, "
                                  "95% de confianza, ±3,9%).")
                # La muestra y el nivel de confianza ya van en la línea de la fuente, que
                # además trae el margen de error: aquí sobraban (observación 5 de Paula).
                st.caption("⚠️ **Dato nacional**, no específico del Marco: ACEVIN no desglosa por "
                           "ruta. Sirve como **referencia** para comparar y como plantilla "
                           "validada para un cuestionario propio.")
                for cat in ["Perfil", "Comportamiento", "Promoción y comercialización",
                            "Impacto económico"]:
                    sub = acevin_demanda[acevin_demanda["categoria"] == cat]
                    if sub.empty:
                        continue
                    st.markdown(f"**{cat}**")
                    cols = st.columns(min(4, len(sub)))
                    for i, (_, r) in enumerate(sub.iterrows()):
                        val = (f"{r['valor']:.0f} %" if r["unidad"] == "%"
                               else f"{r['valor']:g} {r['unidad']}")
                        cols[i % len(cols)].metric(r["indicador"], val)
            st.divider()
        if tabla_ipa.empty and evolucion.empty:
            st.info("Sin datos de reseñas todavía.")
        # ----- Ficha de reputación del Marco (estilo Booking/Amazon) -----
        if not resenas.empty:
            with st.container(border=True):
                ficha_reputacion(resenas, anotadas,
                                 "⭐ Valoración de los visitantes del Marco de Jerez")
            st.divider()

        # ----- Planificación del viaje: antelación y estancia por mercado -----
        # Cubre el indicador de la Tabla 1 "Canales utilizados para la planificación y reserva",
        # que estaba a cero.
        if not aereo_mercados.empty:
            with st.container(border=True):
                st.markdown("### 🗓️ Cómo planifica el viaje cada mercado")
                fuente("oficial", "Dataestur — conectividad aérea de Jerez. Antelación con la que "
                                  "se busca el vuelo y estancia media prevista, por país emisor.")

                mer_c = (aereo_mercados[aereo_mercados["pais"] != "Total"]
                         .sort_values("busquedas", ascending=False).head(10))
                mer_c = mer_c.dropna(subset=["antelacion_busqueda"])

                if not mer_c.empty:
                    p1, p2 = st.columns(2)
                    p1.metric("Antelación media de búsqueda",
                              f"{mer_c['antelacion_busqueda'].mean():.0f} días",
                              help="Cuánto tiempo antes del viaje se busca el vuelo.")
                    p2.metric("Estancia media prevista",
                              f"{mer_c['estancia_prevista'].mean():.1f} días")

                    st.markdown("**Antelación de la búsqueda por mercado emisor**")
                    st.caption("Determina **cuándo lanzar la campaña** en cada país. Si el "
                               "mercado alemán busca con ~170 días de antelación, promocionar "
                               "el otoño en septiembre resulta **tardío**: la decisión de viaje "
                               "ya se ha tomado en abril.")
                    barras(mer_c.set_index("pais")["antelacion_busqueda"])

                    st.markdown("**Estancia media prevista por mercado emisor**")
                    st.caption("La estancia prevista orienta **qué mercados priorizar en la "
                               "captación**: quien permanece más días genera un gasto mayor en "
                               "el destino.")
                    barras(mer_c.set_index("pais")["estancia_prevista"])

                    # El mercado que más se queda
                    largo = mer_c.sort_values("estancia_prevista", ascending=False).iloc[0]
                    st.info(
                        f"💡 **{largo['pais']}** es el mercado de **estancia más larga** "
                        f"(**{largo['estancia_prevista']:.1f} días**) y planifica con "
                        f"**{largo['antelacion_busqueda']:.0f} días** de antelación. "
                        f"Es el perfil de **mayor valor por visitante**."
                    )
            st.divider()

        # ----- Idioma de las reseñas (proxy de procedencia) -----
        if not resenas.empty and "segmento_idioma" in resenas.columns:
            with st.container(border=True):
                panel_idiomas(resenas, anotadas, "Marco")
            st.divider()

        # ----- Gestión de la reputación: quién responde y quién no -----
        if not resenas.empty and "respuesta_propietario" in resenas.columns:
            st.subheader("💬 Gestión de la reputación por bodega")
            fuente("observado", "Respuestas del propietario en Google. **Ni Amazon ni Booking "
                                "muestran este indicador**, y sin embargo responder es la "
                                "actuación de reputación de menor coste y mayor visibilidad al "
                                "alcance de una bodega.")
            dfr = tabla_respuestas
            if not dfr.empty:
                mudas = dfr[dfr["% contestadas"] == 0]
                g1, g2, g3 = st.columns(3)
                # Mismo criterio que la valoración: ponderada por reseña, no media de
                # medias por bodega. Si no, una bodega con 30 reseñas pesa lo mismo que
                # una con 1.689 (observación 15 de Paula).
                _resp = (dfr["Reseñas"] * dfr["% contestadas"] / 100).sum()
                _tot = dfr["Reseñas"].sum()
                g1.metric("Reseñas contestadas en el Marco",
                          f"{_resp / _tot * 100:.0f}%" if _tot else "—",
                          help="Sobre el total de reseñas de las bodegas con muestra "
                               "suficiente, no como media de los porcentajes de cada bodega.")
                g2.metric("Bodegas sin ninguna respuesta", f"{len(mudas)} de {len(dfr)}",
                          delta_color="inverse")
                if not mudas.empty:
                    g3.metric("Críticas sin contestar",
                              int(mudas["Críticas (1-2★)"].sum()),
                              "en esas bodegas", delta_color="inverse")

                if not mudas.empty:
                    peor = mudas.sort_values("Críticas (1-2★)", ascending=False).iloc[0]
                    if peor["Críticas (1-2★)"] >= 20:
                        st.warning(
                            f"⚠️ **{len(mudas)} bodegas no responden a ninguna reseña.** La más "
                            f"expuesta es **{peor['Bodega']}**, con **{int(peor['Críticas (1-2★)'])} "
                            f"críticas de 1-2★ sin una sola respuesta**. Es la actuación de "
                            f"reputación de **menor coste del destino**: no requiere inversión, "
                            f"solo dedicación."
                        )
                st.dataframe(dfr, use_container_width=True, hide_index=True)
            st.divider()

        if not tabla_ipa.empty:
            st.subheader("Prioridades de mejora del destino _(Importancia-Desempeño · IPA)_")
            if ipa_es_prca:
                fuente("estimado", f"Calculado sobre {n_resenas()} reseñas de Google. **Importancia** = "
                                   "*impacto en la satisfacción* (regresión PRCA: cuánto mueve la "
                                   "nota global el sentimiento hacia cada atributo), **no** el nº de "
                                   "menciones. **Desempeño** = sentimiento hacia el atributo (BERT "
                                   "multilingüe, frase a frase), no la nota de la visita entera. "
                                   "Así, «Organización» y «Precio» —poco mencionados pero de gran "
                                   "impacto— aparecen en *«Concéntrese aquí»* y no en *«Baja "
                                   "prioridad»*, como ocurría con el método por frecuencia.")
                # La columna Kano NO se muestra aún: por el efecto techo (78,7% de cincos) los
                # 7 atributos salen "Básico", que sin explicación confunde. Decisión pendiente.
                cols = {"atributo": "Atributo", "importancia": "Importancia (impacto)",
                        "desempeno": "Desempeño (sentimiento)", "cuadrante": "Cuadrante IPA",
                        "menciones": "Menciones"}
            else:
                fuente("estimado", "Muestra insuficiente para la importancia por impacto; se usa el "
                                   "método clásico. **Importancia** = nº de menciones; **desempeño** "
                                   "= nota media de las reseñas que lo mencionan.")
                cols = {"atributo": "Atributo", "importancia": "Importancia",
                        "desempeno": "Desempeño", "cuadrante": "Cuadrante IPA"}
            st.plotly_chart(figura_ipa(tabla_ipa, metodo="prca" if ipa_es_prca else "frecuencia"),
                            use_container_width=True)
            st.dataframe(tabla_ipa.rename(columns=cols)[list(cols.values())],
                         use_container_width=True, hide_index=True)

            # Perfil higiene ↔ deleite (sólo con PRCA: necesita los coeficientes de la regresión)
            if ipa_es_prca and "perfil" in tabla_ipa.columns and tabla_ipa["perfil"].notna().any():
                st.markdown("##### Perfil de los atributos: higiénicos y deleitadores")
                st.caption(
                    "De la misma regresión sale, además del impacto, **cómo** mueve cada atributo "
                    "la satisfacción. A la izquierda, los **higiénicos**: cuando fallan deterioran "
                    "la valoración, pero un desempeño excelente apenas la eleva: conviene "
                    "corregirlos, no invertir en superarlos. A la derecha, los **deleitadores**: generan "
                    "satisfacción y permiten diferenciarse. El tamaño del punto indica la "
                    "importancia.")
                st.plotly_chart(figura_perfil(tabla_ipa), use_container_width=True)
                fuente("estimado", "Posición **relativa** dentro del Marco, no una etiqueta "
                       "absoluta. En un destino con el 79% de reseñas de 5★ el *deleite* casi no "
                       "se puede observar (no hay margen por encima de la nota media), así que "
                       "**todos** los atributos tienden a higiénicos; lo fiable es el orden entre "
                       "ellos, que se mantiene con dos métodos de regresión distintos (OLS y "
                       "ordinal, correlación 0,79). Interpretación coherente con un destino de "
                       "prestigio, donde el visitante llega con expectativas muy altas.")
        if not evolucion.empty:
            st.subheader("Evolución temporal de la satisfacción _(DIPA)_")
            st.caption("Sentimiento medio hacia cada atributo por año (modelo BERT, no estrellas). "
                       "Revela si la satisfacción con cada aspecto mejora o empeora.")
            fig_dipa = px.line(
                evolucion, x="periodo", y="desempeno", color="atributo", markers=True,
                labels={"periodo": "Año", "desempeno": "Sentimiento (1-5)", "atributo": "Atributo"},
            )
            fig_dipa.update_layout(height=460, legend_title_text="Atributo")
            st.plotly_chart(fig_dipa, use_container_width=True)
            tabla_dipa = resumen_dipa(evolucion)
            if not tabla_dipa.empty:
                st.caption("Cambio del primer al último periodo con datos:")
                st.dataframe(tabla_dipa, use_container_width=True, hide_index=True)

        # ----- Co-ocurrencias de atributos (método co-word de la bibliometría) -----
        st.divider()
        st.subheader("Atributos mencionados conjuntamente _(co-ocurrencias · método co-word)_")
        st.caption(
            "Qué atributos se **mencionan juntos** en una misma reseña. Nodos = atributos "
            "(tamaño = cuánto se mencionan); líneas = fuerza del vínculo. Es el análisis de "
            "co-palabras de la bibliometría, aplicado a la experiencia enoturística.")
        segs = cargar_coocurrencia()
        if segs:
            cc1, cc2 = st.columns(2)
            seg = cc1.radio("Reseñas", ["Todas", "Positivas (≥4★)", "Negativas (≤2★)"],
                            horizontal=True, key="cooc_seg")
            med = cc2.radio("Fuerza del vínculo",
                            ["Co-ocurrencias (bruto)", "Asociación (normalizado)"],
                            horizontal=True, key="cooc_med")
            clave = {"Todas": "todas", "Positivas (≥4★)": "positivas",
                     "Negativas (≤2★)": "negativas"}[seg]
            valor = "coocurrencias" if med.startswith("Co-") else "equivalencia"
            bloque = segs.get(clave, {})
            pares = bloque.get("pares", pd.DataFrame())
            atributos = list(nlp.ATRIBUTOS.keys())
            if not pares.empty:
                st.plotly_chart(
                    figura_red_coocurrencia(pares, bloque.get("marginales", {}), atributos, valor),
                    use_container_width=True)
                if valor == "equivalencia":
                    st.caption("**Asociación normalizada (índice de equivalencia de Callon):** "
                               "corrige que los atributos grandes se junten con todo por ser "
                               "frecuentes, y resalta los vínculos *genuinos*.")
                else:
                    st.caption("**Recuento bruto:** nº de reseñas que mencionan los dos atributos. "
                               "Los muy mencionados dominan; para el vínculo real, véase la vista "
                               "*normalizada*.")
                if clave == "negativas":
                    st.caption(f"⚠️ Solo **{bloque.get('n', 0)} reseñas negativas** con atributo: "
                               "interprétese como señal, no como resultado concluyente.")
                with st.expander("Ver la matriz y la tabla de pares"):
                    m = cooc.matriz(pares, atributos, valor)
                    fig_m = px.imshow(m, color_continuous_scale=estilo.SECUENCIAL, aspect="auto",
                                      labels=dict(color="Vínculo"))
                    st.plotly_chart(estilo.figura(fig_m, alto=400, leyenda=False),
                                    use_container_width=True)
                    st.dataframe(pares.rename(columns={
                        "atributo_a": "Atributo A", "atributo_b": "Atributo B",
                        "coocurrencias": "Co-ocurrencias", "equivalencia": "Asociación (Callon)"}),
                        use_container_width=True, hide_index=True)
            else:
                st.caption("No hay suficientes reseñas en este segmento para el grafo.")
        recomendaciones_inteligencia(recs_destino, "Clientes")

    # ----- 5. Inteligencia de Negocios -----
    with tab_neg:
        cabecera_inteligencia("negocios")
        st.caption("Infraestructura y oferta enoturística del destino (club de producto de la Ruta).")
        fuente("observado", "Catálogo extraído de la web oficial de la Ruta del Vino y Brandy "
                            "del Marco de Jerez (11 categorías).")
        if not oferta.empty:
            oc1, oc2 = st.columns([1, 2])
            with oc1:
                st.metric("Recursos enoturísticos", len(oferta))
                st.metric("Categorías", oferta["categoria"].nunique())
            with oc2:
                conteo = oferta["categoria"].value_counts()
                conteo.index = [c.replace("-", " ").capitalize() for c in conteo.index]
                barras(conteo)

        # ----- Infraestructura de llegada: capacidad aérea del destino -----
        if not aereo_capacidad.empty:
            st.divider()
            st.subheader("✈️ Capacidad aérea del destino")
            fuente("oficial", "Dataestur — asientos programados con destino **Jerez de la "
                              "Frontera**. Es la **infraestructura de llegada**: cuánta gente "
                              "*puede* llegar en avión.")

            cap = aereo_capacidad[aereo_capacidad["PAIS_ORIGEN"] != "Total"]
            por_pais = cap.groupby("PAIS_ORIGEN")["ASIENTOS"].sum().sort_values(ascending=False)
            por_pais = por_pais[por_pais > 0]

            n1, n2 = st.columns(2)
            n1.metric("Países con vuelo directo a Jerez", len(por_pais),
                      help="Solo estos países tienen asientos programados hacia Jerez.")
            n2.metric("Asientos programados (total del periodo)",
                      f"{int(por_pais.sum()):,}".replace(",", "."))

            st.markdown("**Asientos programados por país de origen**")
            barras(por_pais)

            if len(por_pais) <= 12:
                st.warning(
                    f"⚠️ **La conectividad aérea es muy estrecha: solo {len(por_pais)} países "
                    f"tienen vuelo directo a Jerez.** Es un cuello de botella de la "
                    f"infraestructura del destino. En la pestaña **📈 Mercado** se ve la demanda "
                    f"que queda desatendida por esta falta de conexiones."
                )

            # Evolución mensual de asientos (estacionalidad de la oferta aérea)
            if "fecha" in aereo_capacidad.columns:
                serie = (aereo_capacidad[aereo_capacidad["PAIS_ORIGEN"] != "Total"]
                         .groupby("fecha")["ASIENTOS"].sum())
                if len(serie) > 3:
                    st.markdown("**Evolución de los asientos programados**")
                    st.caption("Revela la **estacionalidad de la oferta aérea**: los periodos "
                               "de mayor y menor conectividad aérea del destino.")
                    lineas(serie)
            st.divider()

        st.subheader("Mapa y directorio de bodegas")
        cat = selector_localidad("loc_directorio")
        st.caption(f"**{len(cat)}** de {len(df)} bodegas del Marco.")
        mapa = cat.dropna(subset=["gps_lat", "gps_lon"]).rename(
            columns={"gps_lat": "lat", "gps_lon": "lon"}
        )
        if not mapa.empty:
            st.map(mapa[["lat", "lon"]], size=40)
        st.dataframe(
            cat[["nombre", "localidad", "telefono", "web", "url_ficha"]],
            use_container_width=True, hide_index=True,
        )
        recomendaciones_inteligencia(recs_destino, "Negocios")

    # ----- 6. Inteligencia Tecnológica -----
    with tab_tec:
        cabecera_inteligencia("tecnologica")
        if auditoria.empty:
            st.info("Sin auditoría web todavía.")
        else:
            aud_ok = auditoria[auditoria["web_ok"] == True]  # noqa: E712
            n_no = len(auditoria) - len(aud_ok)
            st.caption("Madurez digital de las webs de las bodegas: HTTPS, adaptación móvil, "
                       "inglés, reserva online, tecnología inmersiva.")
            _nav = int((aud_ok["metodo"] == "navegador").sum()) if "metodo" in aud_ok.columns else 0
            _nota_nav = (f" {_nav} webs con verificación de edad o JavaScript se leyeron abriendo "
                         f"un **navegador real**, para que las bodegas que bloquean robots no "
                         f"salgan penalizadas injustamente." if _nav else "")
            fuente("estimado", "Auditoría automática de la **página de inicio** de cada bodega. "
                               "Es un *proxy*: no ve subpáginas." + _nota_nav)
            t1, t2, t3 = st.columns(3)
            t1.metric("Webs auditadas", len(aud_ok))
            t2.metric("Madurez digital media", f"{aud_ok['madurez_digital'].mean():.1f}/5")
            t3.metric("Con reserva online", f"{aud_ok['reserva_online'].mean() * 100:.0f}%")

            st.markdown("**Adopción de funcionalidades (entre las webs auditadas):**")
            feats = {"HTTPS": "https", "Adaptación móvil": "movil", "Versión en inglés": "ingles",
                     "Reserva online": "reserva_online", "Tecnología inmersiva (360/virtual)": "inmersiva"}
            adopcion = pd.Series({k: aud_ok[v].mean() * 100 for k, v in feats.items()})
            barras(adopcion)

            with st.expander("📊 Ver el ranking de madurez digital por bodega"):
                st.dataframe(
                    aud_ok.sort_values("madurez_digital", ascending=False)[
                        ["bodega", "localidad", "madurez_digital", "reserva_online",
                         "ingles", "inmersiva"]
                    ].rename(columns={"bodega": "Bodega", "localidad": "Localidad",
                                      "madurez_digital": "Madurez /5",
                                      "reserva_online": "Reserva",
                                      "ingles": "Inglés", "inmersiva": "Inmersiva"}),
                    use_container_width=True, hide_index=True,
                )
            if n_no:
                st.caption(f"⚠️ {n_no} bodegas no auditables automáticamente (sin web, verificación "
                           "de edad o protección anti-bot — frecuente en las webs más avanzadas). "
                           "No se muestran para no falsear el índice.")

        # ----- Accesibilidad universal (indicador de la Tabla 1 de la memoria) -----
        if not accesibilidad.empty:
            st.divider()
            st.subheader("♿ Accesibilidad universal")
            acc_ok = accesibilidad[accesibilidad["web_ok"] == True]  # noqa: E712
            if acc_ok.empty:
                st.info("Sin webs auditables para accesibilidad.")
            else:
                fuente("observado", "Comprobaciones objetivas sobre el HTML de cada web, basadas "
                                    "en las **WCAG**. No sustituye a una auditoría WCAG completa: "
                                    "el contraste de color y la navegación por teclado exigen "
                                    "renderizar la página.")
                a1, a2, a3 = st.columns(3)
                a1.metric("Accesibilidad digital media",
                          f"{acc_ok['indice_accesibilidad_digital'].mean():.1f}/8")
                a2.metric("Webs sin barreras graves",
                          int((acc_ok["indice_accesibilidad_digital"] >= 7).sum()),
                          f"de {len(acc_ok)} auditadas")
                a3.metric("Declaran el idioma",
                          f"{acc_ok['idioma_declarado'].mean() * 100:.0f}%",
                          help="Sin <html lang>, los lectores de pantalla no saben en qué idioma "
                               "leer la página.")

                st.markdown("**Cumplimiento por criterio (% de webs)**")
                criterios = {
                    "Idioma declarado": "idioma_declarado",
                    "Título de página": "titulo_pagina",
                    "Imágenes con texto alternativo": "imagenes_con_alt",
                    "Zoom permitido": "zoom_permitido",
                    "Encabezado principal (h1)": "encabezado_h1",
                    "Jerarquía de encabezados": "jerarquia_encabezados",
                    "Formularios etiquetados": "formularios_etiquetados",
                    "Estructura semántica": "estructura_semantica",
                }
                cumpl = pd.Series({k: acc_ok[v].mean() * 100
                                   for k, v in criterios.items() if v in acc_ok.columns})
                barras(cumpl.sort_values())

                # Accesibilidad física/sensorial: solo lo que comunican (proxy)
                st.markdown("**Accesibilidad física y sensorial comunicada**")
                fuente("estimado", "*Proxy*: detecta si la web **menciona** accesibilidad para "
                                   "movilidad reducida, audioguías, etc. **No confirma** que la "
                                   "bodega sea accesible. El dato real exige Google Maps o "
                                   "preguntar a la bodega.")
                f1, f2 = st.columns(2)
                n_fis = int(acc_ok["menciona_accesibilidad_fisica"].sum())
                n_sen = int(acc_ok["menciona_apoyo_sensorial"].sum())
                f1.metric("Mencionan accesibilidad física", n_fis,
                          f"{n_fis / len(acc_ok) * 100:.0f}% de las webs")
                f2.metric("Mencionan apoyo sensorial", n_sen,
                          f"{n_sen / len(acc_ok) * 100:.0f}% (audioguías, braille…)")

                st.markdown("**Ranking de accesibilidad digital**")
                st.dataframe(
                    acc_ok.sort_values("indice_accesibilidad_digital", ascending=False)[
                        ["bodega", "localidad", "indice_accesibilidad_digital",
                         "menciona_accesibilidad_fisica", "menciona_apoyo_sensorial"]
                    ].rename(columns={
                        "bodega": "Bodega", "localidad": "Localidad",
                        "indice_accesibilidad_digital": "Accesibilidad digital /8",
                        "menciona_accesibilidad_fisica": "Menciona acces. física",
                        "menciona_apoyo_sensorial": "Menciona apoyo sensorial"}),
                    use_container_width=True, hide_index=True,
                )
        recomendaciones_inteligencia(recs_destino, "Tecnológica")

    # ----- 7. Inteligencia en Sostenibilidad -----
    with tab_sos:
        cabecera_inteligencia("sostenibilidad")
        if sostenibilidad.empty:
            st.info("Sin datos de sostenibilidad todavía.")
        else:
            st.caption("Compromiso ambiental de las bodegas. Fuentes: certificación climática "
                       "**FEV** (Sustainable Wineries for Climate Protection) y auditoría de las "
                       "webs (señales de sostenibilidad comunicada por ejes temáticos).")
            cert = sostenibilidad[sostenibilidad["certificado_swfcp"] == True]  # noqa: E712
            n_bod = len(sostenibilidad)

            tiene_indice = "indice_sostenibilidad" in sostenibilidad.columns
            tiene_eco = "menciona_ecologico" in sostenibilidad.columns

            s1, s2, s3 = st.columns(3)
            s1.metric("Certificadas FEV (clima)", len(cert),
                      f"{len(cert) / n_bod * 100:.0f}% del Marco")
            if tiene_eco:
                n_eco = int(sostenibilidad["menciona_ecologico"].sum())
                s2.metric("Comunican producción ecológica", n_eco,
                          f"{n_eco / n_bod * 100:.0f}% de las webs")
            if tiene_indice:
                s3.metric("Índice medio de sostenibilidad",
                          f"{sostenibilidad['indice_sostenibilidad'].mean():.1f}/7",
                          help="Nº medio de ejes de sostenibilidad con presencia en la web.")

            fuente("oficial", "Certificación **Sustainable Wineries for Climate Protection** "
                              "(Federación Española del Vino).")
            st.markdown("**🌱 Bodegas con certificación climática FEV:**")
            for _, r in cert.iterrows():
                st.markdown(f"- **{r['bodega']}** · {r['localidad']}")

            # Adopción por eje temático (qué % de bodegas comunica cada aspecto)
            ejes_cols = [c for c in sostenibilidad.columns if c.startswith("eje_")]
            if ejes_cols:
                st.markdown("**Sostenibilidad comunicada por eje (% de bodegas)**")
                fuente("estimado", "Auditoría de las webs por palabras clave. Mide lo que la "
                                   "bodega **comunica**, no su desempeño ambiental real ni una "
                                   "certificación.")
                adop = (sostenibilidad[ejes_cols].sum() / n_bod * 100).round(0)
                adop.index = [c.replace("eje_", "").capitalize() for c in adop.index]
                barras(adop.sort_values(ascending=False))

            # Ranking por índice de sostenibilidad comunicada
            if tiene_indice:
                with st.expander("📊 Ver el ranking de sostenibilidad comunicada"):
                    top = (sostenibilidad[sostenibilidad["indice_sostenibilidad"] > 0]
                           .sort_values("indice_sostenibilidad", ascending=False)
                           .head(10)[["bodega", "localidad", "indice_sostenibilidad"]]
                           .rename(columns={"bodega": "Bodega", "localidad": "Localidad",
                                            "indice_sostenibilidad": "Índice /7"}))
                    st.dataframe(top, hide_index=True, use_container_width=True)

            # ----- Transporte sostenible (indicador de la Tabla 1 de la memoria) -----
            if not transporte.empty:
                st.divider()
                st.subheader("🚉 Transporte sostenible")
                fuente("observado", "Distancia en línea recta de cada bodega a la estación de tren "
                                    "o parada de autobús más cercana (**OpenStreetMap**). Mide si "
                                    "el visitante *puede* elegir el transporte público.")

                n_tot = len(transporte)
                n_ok = int(transporte["accesible_transporte_publico"].sum())
                a_pie = int((transporte["categoria_transporte"]
                             == "A pie desde el transporte público").sum())
                t1, t2, t3 = st.columns(3)
                t1.metric("Accesibles en transporte público", f"{n_ok}/{n_tot}",
                          f"{n_ok / n_tot * 100:.0f}% del Marco")
                t2.metric("A pie desde una parada", a_pie,
                          f"{a_pie / n_tot * 100:.0f}%")
                t3.metric("Requieren vehículo privado", n_tot - n_ok,
                          f"{(n_tot - n_ok) / n_tot * 100:.0f}%",
                          delta_color="inverse")

                st.markdown("**Bodegas por accesibilidad en transporte público**")
                barras(transporte["categoria_transporte"].value_counts())

                # Cruce con ACEVIN: ¿la infraestructura explica el uso del coche?
                if not acevin_demanda.empty:
                    coche = acevin_demanda[
                        acevin_demanda["indicador"] == "Llegan en vehículo propio o alquilado"]
                    pct_ok = n_ok / n_tot * 100
                    if not coche.empty and pct_ok >= 75 and coche["valor"].iloc[0] >= 60:
                        st.info(
                            f"💡 **La infraestructura existe, pero no se usa.** El "
                            f"**{pct_ok:.0f}% de las bodegas del Marco es accesible en transporte "
                            f"público** ({a_pie} de ellas, a pie desde una parada); sin embargo, "
                            f"el **{coche['valor'].iloc[0]:.0f}% de los enoturistas llega en "
                            f"vehículo propio** (ACEVIN). El cuello de botella **no es la "
                            f"conexión, es la información y el hábito** → oportunidad de "
                            f"**promocionar el transporte público existente** (rutas, horarios, "
                            f"paquetes combinados) para reducir la huella del enoturismo."
                        )
                    elif not coche.empty and pct_ok < 60:
                        st.warning(
                            f"⚠️ **El coche es una necesidad, no una elección:** solo el "
                            f"{pct_ok:.0f}% de las bodegas es accesible en transporte público, y "
                            f"el {coche['valor'].iloc[0]:.0f}% de los enoturistas llega en coche."
                        )

                st.dataframe(
                    transporte.sort_values("dist_bus_km")[
                        ["bodega", "localidad", "categoria_transporte",
                         "dist_bus_km", "dist_tren_km", "estacion_tren"]
                    ].rename(columns={
                        "bodega": "Bodega", "localidad": "Localidad",
                        "categoria_transporte": "Accesibilidad",
                        "dist_bus_km": "Bus (km)", "dist_tren_km": "Tren (km)",
                        "estacion_tren": "Estación más cercana"}),
                    use_container_width=True, hide_index=True,
                )
                st.caption("⚠️ Distancias **en línea recta**, no por carretera (la real será algo "
                           "mayor). No se comprueba la frecuencia ni el horario del servicio.")
                st.divider()

            st.caption("⚠️ La auditoría web es un *proxy de comunicación*, no una certificación: "
                       "mide lo que la bodega **dice**, no su desempeño ambiental. Las webs con "
                       "verificación de edad se leen abriendo un **navegador real**, para no "
                       "penalizar a quien bloquea robots. Nota del Marco: por el sistema de "
                       "criaderas y solera, los vinos tradicionales no pueden certificarse como "
                       "«vino ecológico»; la señal ecológica se refiere a viñedo/vinos tranquilos.")
        recomendaciones_inteligencia(recs_destino, "Sostenibilidad")


# --------------------------------------------------------------------------- #
# Vista BODEGA: ficha individual en detalle
# --------------------------------------------------------------------------- #
else:
    col_loc, col_bod = st.columns([1, 2])
    with col_loc:
        cat = selector_localidad("loc_bodega", "Filtrar por localidad (opcional)")
    if cat.empty:
        st.info("No hay bodegas con el filtro actual. Amplíe la selección de localidades.")
        pie_institucional()
        st.stop()
    nombre = col_bod.selectbox("Selecciona una bodega", cat["nombre"].sort_values())
    b = cat[cat["nombre"] == nombre].iloc[0]
    an_bod = anotadas[anotadas["bodega"] == nombre] if not anotadas.empty else pd.DataFrame()

    tab_reco, tab_comp, tab_ficha, tab_res = st.tabs(
        ["🎯 Recomendaciones", "🥊 Competidores", "🏭 Ficha", "😊 Reseñas y análisis"])

    # ----- Pestaña: Recomendaciones accionables de esta bodega -----
    with tab_reco:
        def _fila(df, col="bodega"):
            """Fila de esta bodega en un dataset, como dict (o None)."""
            if df is None or df.empty or col not in df.columns:
                return None
            sel = df[df[col] == nombre]
            return sel.iloc[0].to_dict() if not sel.empty else None

        comp_an = anotadas[anotadas["bodega"] != nombre] if not anotadas.empty else pd.DataFrame()
        # Solo el método bueno (PRCA). Si la bodega no tiene muestra, NO se alimenta el análisis
        # de atributos a las recomendaciones (ni IPA ni IPCA ni DIPCA): daría consejos sobre
        # ruido. Las recomendaciones de reputación, web, etc. no dependen de esto y siguen.
        ipa_bod = ipa_desde_prca(nombre)
        if not ipa_bod.empty and not comp_an.empty:
            ipca_bod = ipca_desde_sentimiento(nombre)
            dipca_bod = dipca_desde_sentimiento(nombre)
        else:
            ipca_bod = dipca_bod = pd.DataFrame()

        fila_cen = _fila(censo)
        rating_bod = fila_cen.get("rating") if fila_cen else None
        # UNA sola «media del Marco» en toda la plataforma: la media de TODAS las reseñas
        # (ponderada), que es la que se enseña en el Resumen ejecutivo. Antes el informe
        # usaba la media simple de las notas de cada bodega (4,68 frente a 4,56): las dos
        # son correctas, pero el bodeguero veía una cifra en pantalla y otra en su informe
        # sin que nadie se lo explicara (observación 15 de Paula). Además, comparar la nota
        # de una bodega —que es media de SUS reseñas— contra la media de todas las reseñas
        # es la comparación homogénea; contra la media de medias, no.
        rating_marco = (float(resenas["puntuacion"].mean())
                        if not resenas.empty and "puntuacion" in resenas.columns else None)

        res_bod_r = resenas[resenas["bodega"] == nombre] if not resenas.empty else pd.DataFrame()
        recs_bod = reco.recomendaciones_bodega(
            nombre,
            ipa=ipa_bod, ipca=ipca_bod, dipca=dipca_bod,
            fila_auditoria=_fila(auditoria),
            fila_accesibilidad=_fila(accesibilidad),
            fila_sostenibilidad=_fila(sostenibilidad),
            fila_transporte=_fila(transporte),
            rating=rating_bod, rating_marco=rating_marco,
            tasa_respuesta=rep.tasa_respuesta(res_bod_r) if not res_bod_r.empty else None,
            alerta=alerta_de(nombre), alertas_atributos=alertas_atributos_bodega(nombre),
        )
        pintar_recomendaciones(
            recs_bod,
            titulo=f"🎯 Prioridades de actuación de {nombre}",
            vacio="Sin recomendaciones pendientes: esta bodega no presenta puntos críticos "
                  "con los datos disponibles.")

        # Informe PDF descargable (Pieza 1 de Paula): todo lo de la ficha en un documento.
        st.divider()
        st.markdown("#### 📄 Informe de la bodega")
        st.caption("Un PDF con la reputación, el grupo competitivo, las fortalezas y "
                   "debilidades y las actuaciones recomendadas. Formato de una página, listo "
                   "para imprimir.")
        try:
            from enolytics.dashboard import informe as _informe
            pdf_bytes = _informe.generar_pdf_bodega(nombre, recs_bod, res_bod_r, rating_marco)
            st.download_button("⬇️  Descargar informe (PDF)", data=pdf_bytes,
                               file_name=f"ENOLYTICS_{nombre.replace(' ', '_')}.pdf",
                               mime="application/pdf")
        except Exception as e:  # el PDF nunca debe tumbar la ficha
            st.caption(f"(No se pudo generar el informe PDF: {e})")

    # ----- Pestaña: Competidores directos (Zhou et al., 2026) -----
    with tab_comp:
        df_comp, viables_comp = cargar_competidores()
        if nombre not in viables_comp:
            n_at = int((an_bod["atributos"].map(len) > 0).sum()) if not an_bod.empty else 0
            st.info(
                f"**Muestra insuficiente para el análisis de competidores.** Esta bodega no "
                f"dispone de perfil suficiente ({n_at} reseñas con opinión sobre atributos, y faltan datos de "
                f"ficha). El método requiere un perfil mínimo para no devolver competidores arbitrarios. "
                f"Su reputación y recomendaciones sí están disponibles.")
        else:
            sub = df_comp[df_comp["bodega"] == nombre].sort_values("rango")
            # El encabezado es fijo pero el contenido cambia de una bodega a otra: hay
            # bodegas sin ningún rival de núcleo. Un título que no cambia no puede describir
            # bien un contenido que sí cambia (observación 11 de Paula), así que se titula
            # por lo que el bloque enseña SIEMPRE y la etiqueta de cada línea dice si es
            # directo o no. La glosa de «recursos» describía el concepto por cómo se mide
            # (observación 14): los recursos son lo que la bodega TIENE para competir, no
            # lo que pone a la venta.
            st.markdown("#### 🥊 Grupo competitivo")
            _nucleo = int((sub["tipo"] == "Core").sum())
            st.caption(
                "Las bodegas más próximas a esta por **mercado** (el cliente al que se dirige) y "
                "por **recursos** (los medios de que dispone para competir). No es el conjunto del "
                "Marco, sino su **grupo competitivo**, ordenado de mayor a menor proximidad. "
                "_(Método Zhou et al., 2026: clustering K-prototypes + categorización de Kamensky.)_")
            if _nucleo:
                st.caption(f"De las {len(sub)}, **{_nucleo}** {'es' if _nucleo == 1 else 'son'} "
                           f"🎯 **de núcleo**: comparten cliente y disponen de recursos "
                           f"semejantes, por lo que constituyen la competencia más directa.")
            else:
                st.caption("**Ninguna constituye competencia directa:** ninguna comparte "
                           "simultáneamente cliente y recursos. Se trata de competidores próximos "
                           "en uno de los dos ejes; la etiqueta de cada línea lo precisa.")
            for _, r in sub.iterrows():
                ic, color, expl = KAMENSKY.get(r["tipo"], ("•", estilo.INK_TENUE, ""))
                with st.container(border=True):
                    c1, c2 = st.columns([3, 1])
                    c1.markdown(f"**{int(r['rango'])}. {r['competidor']}**  \n"
                                f"<span style='color:{color};font-weight:600'>{ic} {r['tipo']}</span> "
                                f"· {expl}", unsafe_allow_html=True)
                    c2.markdown(f"<div style='text-align:right'>{r['rating_comp']}★<br>"
                                f"<span style='color:{estilo.INK_TENUE};font-size:.8rem'>"
                                f"{r['localidad_comp']}</span></div>", unsafe_allow_html=True)
            st.markdown("##### Mapa del terreno competitivo _(Kamensky)_")
            st.caption("Cada competidor, situado por su distancia de **mercado** (eje X) y de "
                       "**recursos** (eje Y), ambas de 0 a 1. Las líneas separan los cuatro "
                       "tipos; los que no cuentan con ninguno aparecen en la leyenda con un **(0)**. "
                       "Cuanto más próximo al origen, más directo es el competidor.")
            st.plotly_chart(figura_terreno_competitivo(sub), use_container_width=True)
            fuente("estimado", "Rasgos de la bodega: servicios, certificación y madurez digital "
                   "(recursos); perfil de sentimiento por atributo, nota, ubicación e idioma "
                   "(mercado). **v1 sin el precio de la visita** (pendiente): el eje de mercado se "
                   "calcula sin él y se refinará cuando el dato esté disponible.")
            st.caption(
                "📖 **Metodología:** Zhou, R., Song, B., Li, G. y Law, R. (2026), *«A data-driven "
                "approach to competitor identification and categorization in the hotel industry»*, "
                "**International Journal of Hospitality Management**, 133, 104503. Identificación de "
                "competidores por *clustering* **K-prototypes** (Ji et al., 2012); categorización "
                "según la **teoría de Kamensky** (2000) con **distancia de Gower**. Adaptado del "
                "hotel a la bodega enoturística.")

    # ----- Pestaña: Ficha -----
    with tab_ficha:
        col_a, col_b = st.columns([2, 1])
        with col_a:
            st.subheader(b["nombre"])
            _loc = " · ".join(x for x in (texto_campo(b.get("localidad")),
                                          texto_campo(b.get("direccion"))) if x)
            if _loc:
                st.caption(f"📍 {_loc}")
            if not sostenibilidad.empty:
                fila_sos = sostenibilidad[sostenibilidad["bodega"] == nombre]
                if not fila_sos.empty:
                    fs = fila_sos.iloc[0]
                    if bool(fs.get("certificado_swfcp")):
                        st.success("🌱 Certificada Sustainable Wineries for Climate Protection (FEV)")
                    if "menciona_ecologico" in fila_sos.columns and bool(fs.get("menciona_ecologico")):
                        st.info("🍃 Comunica producción/viñedo ecológico en su web")
            if texto_campo(b.get("descripcion")):
                st.write(texto_campo(b.get("descripcion")))
            servicios = [s for s in texto_campo(b.get("servicios")).split(" | ") if s]
            if servicios:
                st.markdown("**Servicios enoturísticos:**")
                for s in servicios:
                    st.markdown(f"- {s}")
        with col_b:
            st.markdown("**Contacto**")
            if texto_campo(b.get("telefono")):
                st.markdown(f"☎️ {texto_campo(b.get('telefono'))}")
            if texto_campo(b.get("email")):
                st.markdown(f"✉️ {texto_campo(b.get('email'))}")
            _web = texto_campo(b.get("web"))
            if _web:
                st.markdown(f"🌐 [{_web}]({_web})")
            rrss = [r for r in texto_campo(b.get("rrss")).split(" | ") if r]
            if rrss:
                st.markdown("**Redes sociales:**")
                for r in rrss:
                    st.markdown(f"- [{r}]({r})")
            if pd.notna(b.get("gps_lat")):
                st.map(pd.DataFrame({"lat": [b["gps_lat"]], "lon": [b["gps_lon"]]}), size=60)

    # ----- Pestaña: Reseñas y análisis -----
    with tab_res:
        # ----- Ficha de reputación (estilo Booking/Amazon) -----
        res_bod = resenas[resenas["bodega"] == nombre] if not resenas.empty else pd.DataFrame()
        if not res_bod.empty:
            with st.container(border=True):
                panel_alerta_bodega(nombre, res_bod)
            with st.container(border=True):
                ficha_reputacion(res_bod, an_bod, f"⭐ Reputación de {nombre}")
            if "segmento_idioma" in res_bod.columns:
                with st.container(border=True):
                    panel_idiomas(res_bod, an_bod, nombre)
            st.divider()

        if not an_bod.empty:
            with st.expander("🔬 Ver el análisis por atributos "
                             "(fortalezas, debilidades y su evolución en el tiempo)",
                             expanded=False):
                # Sentimiento y cuadrantes IPA de ESTA bodega
                col1, col2 = st.columns([1, 2])
                with col1:
                    st.caption("Sentimiento (por estrellas)")
                    barras(an_bod["sentimiento"].value_counts())
                with col2:
                    # Solo el método bueno (PRCA). Si no hay muestra, se informa y se omite todo el
                    # análisis de atributos (IPA, perfil, IPCA, DIPCA), en vez de mostrar algo engañoso.
                    tabla_ipa_bod = ipa_desde_prca(nombre)
                    bod_es_prca = not tabla_ipa_bod.empty and len(tabla_ipa_bod) >= 3
                    if bod_es_prca:
                        st.caption("Cuadrante inferior derecho: alto impacto y desempeño bajo; "
                                   "es la zona de actuación prioritaria. "
                                   "_(Importancia-Desempeño · IPA)_")
                        st.plotly_chart(figura_ipa(tabla_ipa_bod, metodo="prca"),
                                        use_container_width=True)
                        aviso_omitidos(an_bod)
                    else:
                        n_atr = int((an_bod["atributos"].map(len) > 0).sum())
                        st.info(
                            f"**Muestra insuficiente para el análisis de atributos.** Esta bodega "
                            f"tiene **{n_atr} reseñas** con opinión sobre atributos; el método por "
                            f"impacto (PRCA) necesita del orden de **140** para ser fiable. Con menos, "
                            f"mostrarlo daría un resultado engañoso, así que se omiten el IPA, el "
                            f"perfil higiene↔deleite, el IPCA y el DIPCA. La **reputación** y las "
                            f"**reseñas** de esta bodega sí están disponibles, arriba y abajo.")

                # Perfil higiene ↔ deleite de ESTA bodega (mismo análisis que el destino, si hay muestra)
                if bod_es_prca and "perfil" in tabla_ipa_bod.columns \
                        and tabla_ipa_bod["perfil"].notna().any():
                    st.markdown("##### Perfil de los atributos de esta bodega: higiénicos y deleitadores")
                    st.caption(
                        "Izquierda, atributos **higiénicos** (cuando fallan deterioran la "
                        "valoración, pero un desempeño excelente apenas la eleva); derecha, "
                        "**deleitadores** "
                        "(generan satisfacción, no solo evitan quejas). Tamaño del punto = "
                        "importancia. Posición **relativa a esta bodega**.")
                    st.plotly_chart(figura_perfil(tabla_ipa_bod), use_container_width=True)

                # DIPA: evolución anual del sentimiento por atributo de ESTA bodega (solo si hay PRCA)
                ev_bod = dipa_bodega(nombre) if bod_es_prca else pd.DataFrame()
                if not ev_bod.empty:
                    st.markdown("**Evolución temporal de la satisfacción** _(DIPA)_")
                    st.caption(
                        "Sentimiento medio por año hacia cada atributo con suficientes reseñas "
                        f"(≥{MIN_MENCIONES_DIPA_BOD} al año). Solo aparecen los atributos con al menos "
                        "dos años de datos. Es una **señal de tendencia sobre pocas reseñas**, no un "
                        "resultado concluyente: interprétese como indicio.")
                    fig_dipa_bod = px.line(
                        ev_bod, x="periodo", y="desempeno", color="atributo", markers=True,
                        labels={"periodo": "Año", "desempeno": "Sentimiento (1-5)",
                                "atributo": "Atributo"})
                    st.plotly_chart(estilo.figura(fig_dipa_bod, alto=360), use_container_width=True)
                    resu = resumen_dipa(ev_bod)
                    if not resu.empty:
                        st.caption("Cambio del primer al último periodo con datos:")
                        st.dataframe(resu, use_container_width=True, hide_index=True)

                # IPCA por SENTIMIENTO: esta bodega frente al RESTO del Marco (solo si hay muestra PRCA)
                tabla_ipca = ipca_desde_sentimiento(nombre) if bod_es_prca else pd.DataFrame()
                if len(tabla_ipca) >= 3:
                    st.markdown("**Posición frente al resto del Marco** _(análisis competitivo · IPCA)_")
                    st.caption(
                        f"Compara el **sentimiento** hacia cada atributo (no las estrellas) con el del "
                        f"resto de bodegas del Marco. Brecha positiva = la bodega va por delante; "
                        f"negativa = por detrás. Diferencias menores de "
                        f"{modelo_ipa.BANDA_INDIFERENCIA_SENT:.2f} se marcan **En línea con el Marco**: "
                        f"demasiado pequeñas para sostener un diagnóstico."
                    )
                    cg, ct = st.columns([2, 1])
                    with cg:
                        st.plotly_chart(figura_ipca(tabla_ipca), use_container_width=True)
                    with ct:
                        st.dataframe(
                            tabla_ipca[["atributo", "Esta bodega", "Media del Marco", "brecha"]]
                            .rename(columns={"atributo": "Atributo", "brecha": "Brecha"})
                            .sort_values("Brecha"),
                            use_container_width=True, hide_index=True,
                        )

                # DIPCA por SENTIMIENTO: evolución de la brecha competitiva (solo si hay muestra PRCA)
                tabla_dipca = dipca_desde_sentimiento(nombre) if bod_es_prca else pd.DataFrame()
                if not tabla_dipca.empty:
                    corte = tabla_dipca.attrs.get("corte", "")
                    st.markdown("**Evolución de la posición frente al Marco** "
                                "_(evolución competitiva · DIPCA)_")
                    st.caption(f"Brecha de **sentimiento** vs. el resto del Marco, antes y después de "
                               f"{corte}. Cambio positivo = la bodega gana terreno frente a la competencia.")
                    st.dataframe(
                        tabla_dipca.rename(columns={
                            "atributo": "Atributo", "brecha_inicial": "Brecha antes",
                            "brecha_final": "Brecha después", "cambio_brecha": "Cambio",
                            "tendencia": "Tendencia"}),
                        use_container_width=True, hide_index=True,
                    )

            # Muestra de reseñas con texto (máx. 15)
            con_texto_n = int((an_bod["texto"].astype(str).str.len() > 5).sum())
            with st.expander(f"Ver reseñas con texto ({con_texto_n})"):
                muestra = an_bod[an_bod["texto"].astype(str).str.len() > 5].head(15)
                for _, rv in muestra.iterrows():
                    estrellas = "⭐" * int(rv["puntuacion"]) if pd.notna(rv["puntuacion"]) else ""
                    texto = str(rv["texto"]).replace("<br>", " ")
                    atrs = ", ".join(rv["atributos"]) if rv["atributos"] else ""
                    with st.container(border=True):
                        st.markdown(f"**{rv['autor']}** · {estrellas}"
                                    + (f" · _{atrs}_" if atrs else ""))
                        st.write(texto)
        else:
            st.caption("No hay reseñas descargadas para esta bodega.")

pie_institucional()
