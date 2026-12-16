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
from enolytics import fuentes as fuentes_mod  # noqa: E402 (fecha y estado de cada dato)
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
from enolytics.analitica import bandeja as bandeja_mod  # noqa: E402
from enolytics.dashboard import estilo  # noqa: E402

# Apunta la fecha de lo recién importado, para detectar el próximo cambio.
_revisar_modulos_propios(solo_anotar=True)


# --------------------------------------------------------------------------- #
# Gráficos con la identidad de ENOLYTICS (sustituyen a los st.*_chart planos)
# --------------------------------------------------------------------------- #
def _plotly(fig, **kw):
    """`st.plotly_chart` con coma decimal y punto de millar en ejes y etiquetas."""
    fig.update_layout(separators=",.")
    return st.plotly_chart(fig, **kw)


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
        colores = [estilo.OLOROSO if destacar.lower() in e.lower() else estilo.CONTEXTO
                   for e in etiquetas]
    elif color is not None:
        colores = color
    else:
        colores = estilo.OLOROSO

    if horizontal:
        orden = d.sort_values()
        etiquetas = [str(i) for i in orden.index]
        if destacar is not None:
            colores = [estilo.OLOROSO if destacar.lower() in e.lower() else estilo.CONTEXTO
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
    _plotly(estilo.figura(fig, alto=alto, leyenda=False), use_container_width=True)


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
    _plotly(estilo.figura(fig, alto=alto, leyenda=n_series > 1),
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
        st.caption(f"Omitidos por muestra insuficiente (menos de {nlp.MIN_MENCIONES} "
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


# Tipo de competidor (Kamensky) → inicial (núcleo, sustituto, marginal, potencial), color y
# explicación en llano. La inicial va dentro del círculo en el mapa; antes era un emoji.
KAMENSKY = {
    "Core":      ("N", estilo.ESTADO["critico"],  "mismo cliente y recursos semejantes: competencia directa"),
    "Sustituto": ("S", estilo.ESTADO["atencion"], "mismo cliente, con una oferta distinta"),
    "Marginal":  ("M", estilo.ESTADO["mejorable"], "recursos semejantes, dirigidos a otro cliente"),
    "Potencial": ("P", estilo.ESTADO["ok"],       "hoy distinto en cliente y recursos: conviene vigilarlo"),
}
# Etiqueta en español para la interfaz (la clave interna sigue siendo la del método).
TIPO_ES = {"Core": "Núcleo", "Sustituto": "Sustituto", "Marginal": "Marginal",
           "Potencial": "Potencial"}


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
                     explica=sub["tipo"].map(lambda t: KAMENSKY[t][2]),
                     tipo_es=sub["tipo"].map(lambda t: TIPO_ES.get(t, t)))
    fig = px.scatter(sub, x="dist_mercado", y="dist_recursos", color="tipo_es",
                     text="icono", hover_name="competidor",
                     custom_data=["tipo_es", "explica", "dist_mercado", "dist_recursos"],
                     category_orders={"tipo_es": [TIPO_ES[t] for t in KAMENSKY]},
                     color_discrete_map={TIPO_ES[t]: KAMENSKY[t][1] for t in KAMENSKY},
                     labels={"dist_mercado": "◀ mismo cliente · distinto cliente ▶",
                             "dist_recursos": "◀ recursos parecidos · recursos distintos ▶",
                             "tipo_es": "Tipo de competidor"})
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
            fig.add_trace(go.Scatter(x=[None], y=[None], mode="markers", name=f"{TIPO_ES[t]} (0)",
                                     marker=dict(size=14, color=KAMENSKY[t][1], opacity=0.35),
                                     hoverinfo="skip", showlegend=True))
    fig.add_vline(x=umc, line_dash="dash", line_color=estilo.INK_TENUE)
    fig.add_hline(y=urs, line_dash="dash", line_color=estilo.INK_TENUE)
    fig.update_traces(textposition="middle center",
                      textfont=dict(size=12, color="#fff", family=estilo.TIPO),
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
def cargar_demanda_ine(nombre: str) -> pd.DataFrame:
    """Demanda oficial del INE en los municipios del Marco (ver `ingesta/demanda_ine.py`)."""
    ruta = config.DATOS_PROCESADO / "demanda_ine" / f"{nombre}.csv"
    if not ruta.exists():
        return pd.DataFrame()
    df = pd.read_csv(ruta)
    if {"AÑO", "MES"} <= set(df.columns):
        df["fecha"] = pd.to_datetime(df["AÑO"].astype(int).astype(str) + "-" +
                                     df["MES"].astype(int).astype(str) + "-01")
    return df


from enolytics.ingesta.demanda_ine import MUNICIPIOS_MARCO as MUNICIPIOS_MARCO_INE  # noqa: E402


def _mun(n: str) -> str:
    """Nombre del INE → nombre corriente («Puerto de Santa María, El» → «El Puerto…»)."""
    base, _, art = str(n).rpartition(", ")
    return f"{art} {base}" if base and art in ("El", "La", "Los", "Las") else str(n)


def panel_demanda_ine() -> None:
    """Pernoctaciones, ocupación, viviendas turísticas y procedencia real (INE).

    Añadido el 11/12/2026 tras la evaluación como gestor de destino: eran los datos que más
    se echaban de menos. Todo es oficial; la procedencia sale de la telefonía móvil.
    """
    eoh = cargar_demanda_ine("eoh_puntos")
    vut = cargar_demanda_ine("viviendas_turisticas")
    rec = cargar_demanda_ine("turismo_receptor")
    intn = cargar_demanda_ine("turismo_interno")
    if eoh.empty and rec.empty and intn.empty:
        return
    _m = lambda n: f"{int(round(n)):,}".replace(",", ".")  # noqa: E731

    st.subheader("Pernoctaciones y ocupación hotelera")
    if not eoh.empty:
        fuente("oficial", "INE, Encuesta de Ocupación Hotelera por punto turístico (vía "
                          "Dataestur). En el Marco solo son punto turístico Jerez, El Puerto y "
                          "Chiclana; Sanlúcar no figura.")
        tot = eoh[eoh["LUGAR_RESIDENCIA"] == "Total"]
        ext = eoh[eoh["LUGAR_RESIDENCIA"] == "Residentes en el Extranjero"]
        ult = tot["fecha"].max()
        v12 = lambda d: d[d["fecha"] > ult - pd.DateOffset(months=12)]  # noqa: E731
        p12 = lambda d: d[(d["fecha"] <= ult - pd.DateOffset(months=12)) &  # noqa: E731
                          (d["fecha"] > ult - pd.DateOffset(months=24))]
        filas = []
        for punto, g in tot.groupby("PUNTO_TURISTICO"):
            a, b = v12(g), p12(g)
            pe = a["PERNOCTACIONES"].sum()
            pe_ext = v12(ext[ext["PUNTO_TURISTICO"] == punto])["PERNOCTACIONES"].sum()
            filas.append({
                "Municipio": _mun(punto),
                "Viajeros": a["VIAJEROS"].sum(),
                "Pernoctaciones": pe,
                "Variación": (pe / b["PERNOCTACIONES"].sum() - 1) * 100
                             if b["PERNOCTACIONES"].sum() else None,
                "Ocupación media (% plazas)": a["GRADO_OCUPA_PLAZAS"].mean(),
                "Estancia (noches)": pe / a["VIAJEROS"].sum() if a["VIAJEROS"].sum() else None,
                "Extranjeros (% pernoct.)": pe_ext / pe * 100 if pe else None,
            })
        t = pd.DataFrame(filas).sort_values("Pernoctaciones", ascending=False)
        jz = t[t["Municipio"] == "Jerez de la Frontera"]
        if not jz.empty:
            j = jz.iloc[0]
            c1, c2, c3, c4 = st.columns(4)
            c1.metric("Pernoctaciones hoteleras en Jerez", _m(j["Pernoctaciones"]),
                      f"{_num_es(j['Variación'], 1, signo=True)} % frente a los 12 anteriores"
                      if pd.notna(j["Variación"]) else None)
            c2.metric("Ocupación media de las plazas", f"{_num_es(j['Ocupación media (% plazas)'], 0)} %")
            c3.metric("Estancia media", f"{_num_es(j['Estancia (noches)'], 1)} noches")
            c4.metric("Pernoctaciones de extranjeros", f"{_num_es(j['Extranjeros (% pernoct.)'], 0)} %")
            st.caption(f"Últimos 12 meses con dato (hasta {ult:%m/%Y}).")
        tabla = t.copy()
        for c, f in [("Viajeros", _m), ("Pernoctaciones", _m),
                     ("Variación", lambda v: f"{_num_es(v, 1, signo=True)} %" if pd.notna(v) else "—"),
                     ("Ocupación media (% plazas)", lambda v: f"{_num_es(v, 0)} %"),
                     ("Estancia (noches)", lambda v: _num_es(v, 1)),
                     ("Extranjeros (% pernoct.)", lambda v: f"{_num_es(v, 0)} %")]:
            tabla[c] = tabla[c].map(f)
        st.dataframe(tabla, use_container_width=True, hide_index=True)

        # Ocupación mes a mes: dónde hay hueco para llenar
        _oc = (tot[tot["fecha"] > ult - pd.DateOffset(months=24)]
               .assign(Municipio=lambda d: d["PUNTO_TURISTICO"].map(_mun))
               .pivot_table(index="fecha", columns="Municipio", values="GRADO_OCUPA_PLAZAS"))
        if not _oc.empty and "Jerez de la Frontera" in _oc.columns:
            _j = tot[(tot["PUNTO_TURISTICO"] == "Jerez de la Frontera")]
            _j = _j[_j["fecha"] > ult - pd.DateOffset(months=12)].set_index("fecha")
            _min, _max = _j["GRADO_OCUPA_PLAZAS"].idxmin(), _j["GRADO_OCUPA_PLAZAS"].idxmax()
            hallazgo(f"**Hueco hotelero.** En Jerez, la ocupación de las plazas va del "
                     f"**{_num_es(_j.loc[_min, 'GRADO_OCUPA_PLAZAS'], 0)} %** "
                     f"({_min:%m/%Y}) al **{_num_es(_j.loc[_max, 'GRADO_OCUPA_PLAZAS'], 0)} %** "
                     f"({_max:%m/%Y}). Los meses bajos son los que una oferta enoturística con "
                     f"pernoctación puede ayudar a llenar.")
            st.markdown("**Ocupación de las plazas hoteleras, mes a mes (%)**")
            lineas(_oc, alto=300)

    if not vut.empty:
        _u = vut.sort_values("fecha").groupby("MUNICIPIO").tail(1)
        _fecha = vut["fecha"].max()
        with st.expander(f"Viviendas turísticas por municipio ({_fecha:%m/%Y})"):
            fuente("oficial", "INE, viviendas turísticas por municipio (vía Dataestur).")
            st.dataframe(pd.DataFrame({
                "Municipio": _u["MUNICIPIO"].map(_mun),
                "Viviendas turísticas": _u["VIVIENDAS_TURISTICAS"].map(_m),
                "Plazas": _u["PLAZAS"].map(_m),
            }).sort_values("Municipio"), use_container_width=True, hide_index=True)

    if rec.empty and intn.empty:
        return
    st.subheader("De dónde vienen los turistas que pernoctan en el Marco")
    fuente("oficial", "INE, estadística experimental de turismo con telefonía móvil (vía "
                      "Dataestur). Cuenta a quien pasa la noche en el municipio, no a quien va y "
                      "vuelve en el día. Suma de los nueve municipios del Marco.")
    c1, c2 = st.columns(2)
    if not rec.empty:
        _ua = int(rec.groupby("AÑO")["MES"].nunique().pipe(lambda s_: s_[s_ >= 12]).index.max())
        r = rec[(rec["AÑO"] == _ua) & (~rec["PAIS_ORIGEN"].str.startswith("Total"))]
        top = r.groupby("PAIS_ORIGEN")["TURISTAS"].sum().sort_values(ascending=False)
        with c1:
            st.markdown(f"**Extranjeros por país ({_ua})**")
            barras(top.head(10).sort_values(), horizontal=True, alto=320)
    if not intn.empty:
        _ui = int(intn.groupby("AÑO")["MES"].nunique().pipe(lambda s_: s_[s_ >= 12]).index.max())
        n = intn[(intn["AÑO"] == _ui) & (~intn["MUNICIPIO_ORIGEN"].str.startswith("Total"))]
        n = n[~n["MUNICIPIO_ORIGEN"].isin(MUNICIPIOS_MARCO_INE)]
        orig = (n.assign(MUNICIPIO_ORIGEN=n["MUNICIPIO_ORIGEN"].map(_mun))
                .groupby("MUNICIPIO_ORIGEN")["TURISTAS"].sum().sort_values(ascending=False))
        tot_n = intn[(intn["AÑO"] == _ui) &
                     (intn["MUNICIPIO_ORIGEN"] == "Total Nacional")]["TURISTAS"].sum()
        with c2:
            st.markdown(f"**Residentes en España por municipio de origen ({_ui})**")
            barras(orig.head(10).sort_values(), horizontal=True, alto=320)
        if tot_n and not orig.empty:
            hallazgo(f"**Mercado de proximidad.** **{orig.index[0]}** es el primer origen del "
                     f"turista nacional que pernocta en el Marco: "
                     f"**{_num_es(orig.iloc[0] / tot_n * 100, 0)} %** del total, por delante "
                     f"de {orig.index[1]} ({_num_es(orig.iloc[1] / tot_n * 100, 0)} %). "
                     f"Es el público natural de una escapada enoturística de fin de semana.")
    st.caption("Las cifras son la suma de los turistas de cada mes del año.")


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


# Los motores (alertas, recomendaciones, origen del dato) marcan el estado con un círculo
# de color en emoji, que también usa el informe en PDF. En la app se sustituye por un punto
# tipográfico coloreado, más sobrio (fase 2 del cambio de estilo, 10/12/2026). Streamlit no
# tiene amarillo en su markdown: el amarillo pasa a naranja, que sigue leyéndose como aviso.
# El color nunca va solo: el punto acompaña siempre a una etiqueta de texto.
_PUNTOS = {"🔴": ":red[●]", "🟠": ":orange[●]", "🟡": ":orange[●]", "🔵": ":blue[●]",
           "🟢": ":green[●]", "⚪": ":gray[○]"}


def puntos(texto: str) -> str:
    """Cambia los círculos de color en emoji por puntos coloreados (solo en markdown)."""
    for emoji, punto in _PUNTOS.items():
        texto = texto.replace(emoji, punto)
    return texto


def hallazgo(texto: str) -> None:
    """Un hallazgo del análisis, en un recuadro neutro.

    Antes se pintaban con st.warning / st.error / st.info y un emoji delante (⚠️, 🚨, 💡), de
    modo que un dato interesante —más cruceristas que visitantes a bodegas— se presentaba
    como una alarma roja. Fase 3 del cambio de estilo (10/12/2026): los hallazgos van en un
    recuadro neutro, con un título corto en negrita y el dato; los colores de aviso quedan
    para lo que de verdad es una advertencia (una cautela de método, un dato ausente).
    """
    with st.container(border=True):
        st.markdown(texto)


def fuente(origen: str, detalle: str) -> None:
    """Etiqueta el origen del dato del bloque: oficial · observado · estimado."""
    emoji, etiqueta, _ = config.ORIGENES_DATO.get(origen, ("", "", ""))
    st.caption(puntos(f"{emoji} **{etiqueta}** · {detalle}"))


def leyenda_origenes() -> None:
    """Recordatorio de una línea de los distintivos de origen del dato.

    Recordatorio y explicación son cosas distintas. En las vistas con datos basta una línea
    siempre visible con los tres puntos y su etiqueta: quien ya sabe lo que significan no
    necesita más, y quien no, tiene la guía. La explicación larga vive **solo** en la guía,
    que antes repetía esto mismo en dos secciones (observación 3 de Paula).
    """
    marcas = " · ".join(f"{emoji} {etiqueta.replace('Dato ', '').lower()}"
                        for emoji, etiqueta, _ in config.ORIGENES_DATO.values())
    st.caption(puntos(f"Origen de cada dato: {marcas}.") + " &nbsp; Qué significan y de qué fuente sale cada "
               "uno, en **Metodología**.")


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


def panel_bandeja(an_bod: pd.DataFrame, nombre: str) -> None:
    """Bandeja de reseñas para el gestor de la bodega: qué contestar primero y borrador.

    Evaluación como gestor de bodega (11/12/2026): la muestra de 15 reseñas no servía para
    trabajar. Aquí van arriba las críticas sin contestar, con filtros y un borrador de
    respuesta en el idioma del cliente. Del autor solo se muestra el nombre de pila.
    """
    df = bandeja_mod.preparar(an_bod)
    st.markdown("##### Bandeja de reseñas")
    if df.empty:
        st.caption("No hay reseñas con texto para esta bodega.")
        return
    r = bandeja_mod.resumen(df)
    c1, c2, c3 = st.columns(3)
    c1.metric("Críticas sin contestar (1-3 ★)", _num_es(r["criticas_pendientes"], 0),
              help="Reseñas de 1 a 3 estrellas con texto y sin respuesta de la bodega.")
    c2.metric(f"De ellas, de los últimos {bandeja_mod.DIAS_NUEVA} días",
              _num_es(r["criticas_pendientes_nuevas"], 0))
    c3.metric("Reseñas con texto contestadas",
              f"{_num_es(100 * r['tasa_respuesta'], 0)} %",
              help=f"Sobre {_num_es(r['total'], 0)} reseñas con texto.")
    f1, f2, f3 = st.columns(3)
    ver = f1.selectbox("Mostrar", ["Pendientes de contestar", "Solo críticas sin contestar",
                                   "Todas"], key=f"bandeja_ver_{nombre}")
    solo_nuevas = f2.checkbox(f"Solo de los últimos {bandeja_mod.DIAS_NUEVA} días",
                              key=f"bandeja_nuevas_{nombre}")
    idiomas = ["Todos"] + [nlp_idioma.nombre_idioma(c) for c in
                           df["idioma"].dropna().value_counts().index]
    idi = f3.selectbox("Idioma", idiomas, key=f"bandeja_idioma_{nombre}")
    sel = df
    if ver == "Pendientes de contestar":
        sel = sel[sel["estado"] != "respondida"]
    elif ver == "Solo críticas sin contestar":
        sel = sel[sel["estado"] == "critica_sin_respuesta"]
    if solo_nuevas:
        sel = sel[sel["nueva"]]
    if idi != "Todos":
        sel = sel[sel["idioma"].map(nlp_idioma.nombre_idioma) == idi]
    MAX = 20
    st.caption(f"{_num_es(len(sel), 0)} reseñas con este filtro"
               + (f"; se muestran las {MAX} primeras" if len(sel) > MAX else "")
               + ". Orden: críticas sin contestar, luego el resto sin contestar, y dentro de "
                 "cada grupo, las más recientes primero.")
    for _, rv in sel.head(MAX).iterrows():
        estrellas = "★" * int(rv["puntuacion"]) if pd.notna(rv["puntuacion"]) else ""
        autor = str(rv["autor"]).split()[0] if pd.notna(rv["autor"]) else ""
        fecha = rv["fecha"].strftime("%d/%m/%Y") if pd.notna(rv["fecha"]) else ""
        atrs = list(rv["atributos"]) if "atributos" in rv and rv["atributos"] else []
        with st.container(border=True):
            st.markdown(
                f"{bandeja_mod.ETIQUETA_ESTADO[rv['estado']]} · {estrellas} · {fecha} · "
                f"{autor} · {nlp_idioma.nombre_idioma(rv['idioma']) if pd.notna(rv['idioma']) else 'idioma sin determinar'}"
                + (f" · _{', '.join(atrs)}_" if atrs else ""))
            st.write(str(rv["texto"]).replace("<br>", " "))
            if rv["estado"] == "respondida":
                with st.expander("Ver la respuesta de la bodega"):
                    st.write(str(rv["respuesta_propietario"]))
            else:
                texto, cod = bandeja_mod.borrador(rv["puntuacion"], rv["idioma"], atrs)
                with st.expander(f"Borrador de respuesta ({nlp_idioma.nombre_idioma(cod)})"):
                    st.code(texto, language=None, wrap_lines=True)
                    st.caption("Borrador orientativo: revíselo y personalícelo antes de "
                               "publicarlo. Se copia con el icono de la esquina.")
            if pd.notna(rv.get("enlace_resena")):
                st.markdown(f"[Abrir la reseña en Google]({rv['enlace_resena']})")


def panel_idiomas(res: pd.DataFrame, an: pd.DataFrame, ambito: str) -> None:
    """Composición por idioma de las reseñas y sesgo del léxico (solo español)."""
    if res.empty or "segmento_idioma" not in res.columns:
        return

    HISPANO = "Hispanohablante"
    INTL = "Internacional (no hispanohablante)"
    DESC = "Sin determinar"

    st.markdown("**Idioma de las reseñas** *(proxy de procedencia)*")
    fuente("estimado", "Idioma **inferido** del texto (langdetect). **Idioma ≠ nacionalidad**: "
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
        i2.metric("Nota · hispanohablante", f"{_num_es(nota_h, 2)} ★")
    if pd.notna(nota_i):
        i3.metric("Nota · internacional", f"{_num_es(nota_i, 2)} ★",
                  f"{_num_es(nota_i - nota_h, 2, signo=True)} vs hispanohablante" if pd.notna(nota_h) else None)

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
                    f"**Cautela metodológica.** El léxico ya es multilingüe (ES/EN/DE/IT/FR) y "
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


def _icono_estado(e: str, markdown: bool = False) -> str:
    """Estado de una alerta. En tablas, solo el texto; en markdown, con su punto de color."""
    est = alertas_mod.ESTADOS.get(e, {})
    if not markdown:
        return est.get("etiqueta", "")
    return puntos(f"{est.get('icono', '')} {est.get('etiqueta', '')}")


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


def _num_es(x: float, decimales: int = 1, signo: bool = False) -> str:
    """Número con coma decimal: 102.87 → «102,9»; con `signo`, «+102,9»."""
    return f"{x:{'+' if signo else ''}.{decimales}f}".replace(".", ",")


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
                             line=dict(color=estilo.OLOROSO, width=2), marker=dict(size=5),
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
    st.markdown(f"### Qué ha cambiado · hasta {mes}")
    st.caption("Cada serie frente a su propia historia: últimos 12 y 3 meses comparados con los "
               "24 anteriores. " + puntos("🟢 normal · 🟡 atención · 🔴 alerta · 🔵 oportunidad."))
    c1, c2 = st.columns([3, 2])
    with c1:
        if marco:
            st.markdown(f"**Valoración del Marco.** {puntos(alertas_mod.texto_alerta(marco))}")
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
                    st.caption(f"Nota media sobre la de {anio} ({_num_es(base, 2)}★) × 100. "
                               f"Un punto equivale a unas {_num_es(base / 100, 3)}★. Zona "
                               "sombreada: últimos 12 meses.")
            fig = figura_serie_alerta(r["fecha"], r["puntuacion"], {**marco, "corte_ts": corte},
                                      f"Índice mensual del Marco ({anio} = 100)", base=base)
            if fig is not None:
                _plotly(fig, use_container_width=True)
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
                st.markdown(f"{_icono_estado(e, markdown=True)}: **{n}**")
        st.caption(f"Sin muestra suficiente: menos de {alertas_mod.MIN_N_LARGA} reseñas en "
                   f"12 meses o de {alertas_mod.MIN_N_REFERENCIA} en la referencia. Cada bodega "
                   "ve su estado en su ficha.")


def panel_alerta_bodega(nombre: str, res_bod: pd.DataFrame) -> None:
    """Ficha de bodega: su estado, su serie mensual y sus atributos en alerta."""
    corte, _, _ = calcular_alertas()
    fila = alerta_de(nombre)
    if corte is None or fila is None:
        return
    st.markdown("#### Qué ha cambiado")
    st.markdown(puntos(alertas_mod.texto_alerta(fila)))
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
        _plotly(fig, use_container_width=True)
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
        # La cifra grande es la de los ÚLTIMOS 12 MESES y la flecha, su cambio frente a los
        # 12 anteriores. Antes la cifra era la media histórica y la flecha la del último año:
        # en una bodega en alerta salía «4,68» con «−1,95» debajo, como si hubiera caído a
        # 2,73 (evaluación del 11/12/2026). La media histórica queda como dato secundario.
        var = variacion_interanual_nota(res_bod, corte=_fecha_corte_corpus())
        historica = _num_es(res_bod["puntuacion"].mean(), 2)
        if var:
            d = round(var["delta"], 2)
            delta = ("sin cambio frente a los 12 anteriores" if d == 0 else
                     f"{d:+.2f} frente a los 12 anteriores".replace(".", ","))
            st.metric("Valoración · últimos 12 meses", f"{_num_es(var['actual'], 2)} / 5",
                      delta, delta_color="off" if d == 0 else "normal",
                      help=(f"Nota de los 12 meses hasta el {var['hasta']}: "
                            f"{_num_es(var['actual'], 2)} ({var['n_actual']} reseñas), frente a "
                            f"{_num_es(var['previa'], 2)} en los 12 anteriores "
                            f"({var['n_previa']} reseñas)."))
            st.caption(f"{var['n_actual']} reseñas en 12 meses · media histórica {historica} "
                       f"con {len(res_bod)} reseñas")
        else:
            st.metric("Valoración · media histórica", f"{historica} / 5")
            st.caption(f"{len(res_bod)} reseñas en total · sin muestra suficiente para "
                       f"comparar los últimos 12 meses con los anteriores")
    with col_dist:
        dist = rep.distribucion_estrellas(res_bod)
        for _, d in dist.iterrows():
            c1, c2, c3 = st.columns([1, 6, 1])
            c1.caption(f"{int(d['estrellas'])} ★")
            c2.progress(min(d["pct"] / 100, 1.0))
            c3.caption(f"{d['pct']:.0f}%")

    # Misma cifra que el resto de la plataforma: sentimiento hacia el atributo (BERT), no la
    # nota media en estrellas de las reseñas que lo mencionan (evaluación del 11/12/2026).
    asp = (rep.aspectos(an_bod, sentimiento=cargar_sentimiento())
           if not an_bod.empty else pd.DataFrame())

    # "Lo que dicen los visitantes" (resumen determinista a partir de los datos)
    st.markdown("**Valoración de los visitantes**")
    st.info(rep.resumen_textual(asp))

    if not asp.empty:
        st.markdown("**Aspectos valorados** · ↗ lo destacan · ~ opiniones variadas · ↘ descontento")
        for _, a in asp.iterrows():
            ca, cb, cc = st.columns([3, 5, 2])
            ca.markdown(f"{a['icono']} **{a['atributo']}** ({int(a['menciones'])})")
            cb.progress(min(a["desempeno"] / 5, 1.0))
            cc.markdown(f"**{_num_es(a['desempeno'], 2)}**/5")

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
                f"Esta bodega no ha respondido a ninguna reseña, tampoco a las "
                f"{tr['n_negativas']} críticas de 1-2★. Responder no requiere inversión y lo ve "
                f"cualquier visitante que consulte su ficha en Google."
            )

    # Reseñas representativas
    dest = rep.resenas_destacadas(res_bod)
    if not dest["positivas"].empty or not dest["negativas"].empty:
        with st.expander("Reseñas representativas"):
            for etiqueta, clave in [("Lo mejor valorado", "positivas"),
                                    ("Las críticas más leídas", "negativas")]:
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


# Nombre de cada área en la interfaz. Las claves son los nombres cortos que usa el motor de
# recomendaciones (y la memoria, que habla de «inteligencias»); no se tocan para no romper el
# reparto de recomendaciones. Solo cambia lo que ve el usuario.
AREAS = {
    "Económica": "Economía",
    "Mercado": "Mercado",
    "Competidores": "Competencia",
    "Clientes": "Visitantes",
    "Negocios": "Negocio",
    "Tecnológica": "Digital",
    "Sostenibilidad": "Sostenibilidad",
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


def _punto_html(color: str) -> str:
    """Punto de estado de 9 px, para el HTML propio (semáforo y su leyenda)."""
    return (f'<span style="display:inline-block;width:9px;height:9px;border-radius:50%;'
            f'background:{color};margin-right:.4rem;vertical-align:middle;"></span>')


def pintar_semaforo(estado: dict) -> None:
    """Estado de las siete áreas, de un vistazo.

    El color de estado **nunca va solo**: cada tarjeta lleva punto y texto, para que se lea
    igual sin distinguir colores.
    """
    st.markdown("#### Estado del destino por área")
    st.caption("Estado de cada área de análisis, deducido de los avisos que genera el motor.")

    orden = ["critico", "atencion", "mejorable", "ok"]
    items = sorted(estado.values(), key=lambda e: orden.index(e["estado"]))

    def _tarjeta(e: dict) -> str:
        color = estilo.ESTADO[e["estado"]]
        _, etiqueta = ESTADOS[e["estado"]]
        detalle = (f"{e['n_alta']} acción urgente" if e["n_alta"] == 1
                   else f"{e['n_alta']} acciones urgentes" if e["n_alta"] > 1
                   else f"{e['n_total']} mejora(s)" if e["n_total"] else "sin avisos")
        return (
            f'<div style="background:#fff;border:1px solid {estilo.BORDE_PANEL};'
            f'border-radius:3px;padding:.7rem .85rem;height:100%;">'
            f'<div style="font-size:.72rem;font-weight:700;letter-spacing:.05em;'
            f'text-transform:uppercase;color:{estilo.TINTA_MEDIA};margin-bottom:.35rem;">'
            f'{AREAS.get(e["corto"], e["corto"])}</div>'
            f'<div style="font-size:.95rem;font-weight:600;color:{estilo.TINTA};'
            f'line-height:1.2;display:flex;align-items:center;gap:.45rem;">'
            f'{_punto_html(color)}{etiqueta}</div>'
            f'<div style="font-size:.75rem;color:{estilo.TINTA_TENUE};margin-top:.25rem;">'
            f'{detalle}</div></div>'
        )

    # Siempre 4 columnas por fila, aunque la última quede incompleta: así todas las
    # tarjetas tienen el mismo ancho (si no, la fila de 3 se ve desproporcionada).
    for inicio in range(0, len(items), 4):
        fila = items[inicio:inicio + 4]
        cols = st.columns(4)
        for col, e in zip(cols, fila):
            col.markdown(_tarjeta(e), unsafe_allow_html=True)

    leyenda = " &nbsp;·&nbsp; ".join(
        f'{_punto_html(estilo.ESTADO[k])}{t}' for k, t in
        [("critico", "2 o más acciones urgentes"), ("atencion", "1 urgente"),
         ("mejorable", "mejoras pendientes"), ("ok", "sin avisos")])
    st.markdown(f'<div style="font-size:.8rem;color:{estilo.TINTA_TENUE};margin-top:.4rem;">'
                f'{leyenda}</div>', unsafe_allow_html=True)


def pintar_recomendaciones(recs: list, titulo: str, vacio: str,
                           limite: int | None = None, expandir: bool = True) -> None:
    """Muestra las recomendaciones accionables, ordenadas por prioridad.

    `limite`: si se indica, solo muestra las N primeras y el resto tras un desplegable
    (evita volcar una pared de avisos en la portada).
    """
    if not recs:
        st.success(vacio)
        return

    n_alta = sum(1 for r in recs if r.prioridad == "alta")
    st.markdown(f"### {titulo}")
    st.caption(f"{len(recs)} recomendaciones, {n_alta} de prioridad alta. Respaldo: "
               "●●● evidencia fuerte · ●●○ moderada · ●○○ hipótesis.")

    def _tarjeta(r, abierta: bool) -> None:
        icono = {"alta": ":red[●]", "media": ":orange[●]", "baja": ":gray[●]"}.get(
            r.prioridad, "•")
        ev = reco.EVIDENCIA[r.evidencia]
        with st.expander(f"{icono} **{r.titulo}** · _{AREAS.get(r.inteligencia, r.inteligencia)}_ · {ev['icono']}",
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
            st.markdown("### Actuaciones de esta área")
            st.success("Sin recomendaciones pendientes en esta área con los datos "
                       "actuales.")
        else:
            pintar_recomendaciones(
                propias, titulo="Actuaciones de esta área",
                vacio="Sin recomendaciones pendientes.", expandir=False)
        st.caption("La lista completa y priorizada del destino está en "
                   "**Resumen**.")


# Fecha de cada dato (16/12/2026). Se cachea un día: el dato solo cambia al redesplegar, pero
# el estado («al día», «atrasada») depende de la fecha de hoy y la app puede pasar días abierta.
@st.cache_data(ttl=86400)
def cargar_tabla_fuentes() -> pd.DataFrame:
    return fuentes_mod.tabla_fuentes()


MARCA_ESTADO = {"Al día": "🟢", "Revisar": "🟡", "Atrasada": "🔴", "Sin datos": "⚪"}


def fechas_area(clave: str) -> None:
    """Una línea con hasta cuándo llegan los datos de la pestaña, y aviso si alguno se ha quedado atrás."""
    t = cargar_tabla_fuentes()
    if t.empty:
        return
    t = t[t["areas"].map(lambda a: clave in a)]
    if t.empty:
        return
    partes = [f"{r['Dato']}: {r['Datos hasta']}"
              + ("" if r["Estado"] == "Al día" else f" {MARCA_ESTADO[r['Estado']]}")
              for _, r in t.iterrows()]
    texto = "📅 **Fecha de los datos** · " + " · ".join(partes)
    leyenda = {"Revisar": "🟡 puede haber un dato más reciente",
               "Atrasada": "🔴 la fuente ya publicó datos que faltan"}
    presentes = [v for k, v in leyenda.items() if (t["Estado"] == k).any()]
    if presentes:
        texto += " · " + " · ".join(presentes) + ". Detalle en **Metodología**."
    st.caption(texto)


def cabecera_inteligencia(clave: str) -> None:
    """Muestra el objetivo de la inteligencia según la memoria + su categoría SEGITTUR."""
    info = config.OBJETIVOS_INTELIGENCIAS.get(clave)
    if not info:
        return
    st.markdown(info.get("descripcion", info["objetivo"]))
    fechas_area(clave)
    # La categoría SEGITTUR y los indicadores previstos están en Metodología (evaluación
    # del 11/12/2026): en cada pestaña eran ruido para el gestor y enseñaban lo que aún
    # no se mide.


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
aereo_puertas = cargar_aereo("capacidad_puertas")  # Sevilla y Málaga (11/12/2026)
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
VISTA_RESUMEN = "Resumen"
VISTA_INTELIGENCIAS = "Análisis del destino"
VISTA_BODEGA = "Análisis por bodega"
VISTA_SIMULADOR = "Escenarios"
VISTA_GUIA = "Metodología"

with st.sidebar:
    st.header("Navegación")
    rol = st.radio("Vista",
                   [VISTA_RESUMEN, VISTA_INTELIGENCIAS, VISTA_BODEGA, VISTA_SIMULADOR, VISTA_GUIA],
                   captions=["Indicadores clave y prioridades",
                             "Economía, mercado, competencia y más",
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
    aviso = f" · {atraso} días sin actualizar" if atraso > 75 else ""
    return (f'<span class="punto"></span>Datos al {reciente.strftime("%d/%m/%Y")} · '
            f'{total} reseñas{aviso}')


_CABECERAS = {
    VISTA_RESUMEN: ("Resumen", "Indicadores clave del destino y prioridades de actuación"),
    VISTA_INTELIGENCIAS: ("Análisis del destino", ""),
    VISTA_BODEGA: ("Análisis por bodega", "Ficha, competidores y recomendaciones de cada bodega"),
    VISTA_SIMULADOR: ("Simulador de escenarios",
                      "Efecto combinado de tres palancas sobre visitantes e ingresos"),
    VISTA_GUIA: ("Metodología",
                 "Interpretación de los indicadores y origen de los datos"),
}
_ct, _cs = _CABECERAS.get(rol, ("ENOLYTICS", estilo.TAGLINE))
st.markdown(estilo.barra_superior(frescura_linea()), unsafe_allow_html=True)
st.markdown(f"### {_ct}")
if _cs:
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
        aereo_puertas=aereo_puertas,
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
    texto += ". El detalle mes a mes, en **Metodología**."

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
     "Límites de aviso (atención) y de acción (alerta) del motor de alertas: los clásicos "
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
            st.markdown(puntos(f"{_icono} **{_nombre}** — {_desc}"))
            _fuentes = [(n, d) for n, d, o in FUENTES_GUIA if o == _clave]
            for _n, _d in _fuentes:
                st.markdown(f"- **{_n}** · {_d}")
            if not _fuentes:
                st.caption("**Sin fuente propia: no es un origen, sino un cálculo derivado** "
                           "de los datos anteriores.")
    st.caption("Algunos indicadores previstos (empleo por bodega, consumos ambientales, "
               "precios de experiencias) se completarán con cuestionarios y fuentes adicionales, "
               "porque no existen en abierto.")

    # Fecha y estado de cada fuente (16/12/2026): qué mes cubre cada dato, cómo se renueva y si
    # se ha quedado atrás. Lo calcula enolytics/fuentes.py leyendo los propios ficheros.
    _tf = cargar_tabla_fuentes()
    if not _tf.empty:
        with st.container(border=True):
            st.markdown("**Fecha y estado de cada dato**")
            st.caption("Hasta qué mes llega cada fuente y cómo se actualiza. **Al día** 🟢: el "
                       "último dato es el más reciente que la fuente suele tener publicado. "
                       "**Revisar** 🟡: puede haber un dato nuevo y hay que comprobarlo. "
                       "**Atrasada** 🔴: la fuente ya habrá publicado datos que faltan. Cada "
                       "fuente publica con su propio retraso (el gasto con tarjeta, unos seis "
                       "meses; ACEVIN, un informe al año), así que «al día» no significa «de este "
                       "mes».")
            _v = _tf[["Dato", "Fuente", "Datos hasta", "Cómo se actualiza", "Estado"]].copy()
            _v["Estado"] = _v["Estado"].map(lambda e: f"{MARCA_ESTADO.get(e, '')} {e}")
            st.dataframe(_v, hide_index=True, use_container_width=True)
            _ho = config.DATOS_PROCESADO / "historial_datos_oficiales.csv"
            if _ho.exists():
                try:
                    _ult = pd.to_datetime(pd.read_csv(_ho)["fecha"]).max()
                    st.caption(f"Última comprobación automática de las fuentes oficiales y de "
                               f"mercado: **{_ult:%d/%m/%Y}**. Se repite el día 15 de cada mes; "
                               "las reseñas, el día 1.")
                except Exception:
                    pass

    # Un dato que no es un indicador, sino sobre los indicadores: cuándo se actualizaron.
    # Sin esto, nada en la plataforma distingue un corpus de ayer de uno de hace un año.
    _hist = cargar_historial_corpus()
    if not _hist.empty:
        with st.container(border=True):
            st.markdown("**Actualización del corpus de reseñas**")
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
                st.bar_chart(_serie, height=180, color=estilo.OLOROSO)

    st.markdown(estilo.banda("2 · Las vistas de la plataforma"), unsafe_allow_html=True)
    for _t, _d in [(VISTA_RESUMEN, "Indicadores clave del destino, qué ha cambiado en el "
                    "último año y las tres actuaciones más urgentes."),
                   (VISTA_INTELIGENCIAS, "El análisis completo, una pestaña por área, "
                    "con el detalle metodológico en desplegables."),
                   (VISTA_BODEGA, "La ficha de una bodega: reputación, competidores, análisis, "
                    "recomendaciones y su informe descargable."),
                   (VISTA_SIMULADOR, "Efecto combinado de tres palancas —ingreso por visitante, "
                    "variación de los visitantes y captación de cruceristas— sobre los "
                    "visitantes y los ingresos del destino. **Proyecta un escenario; no "
                    "constituye una previsión.**"),
                   (VISTA_GUIA, "Este documento: contenido de cada apartado y origen de cada dato.")]:
        st.markdown(f"**{_t}** — {_d}")

    st.markdown(estilo.banda("3 · Las áreas de análisis: qué responde cada una"),
                unsafe_allow_html=True)
    st.caption("El análisis se organiza en siete áreas, que corresponden a las siete inteligencias "
               "competitivas de la memoria del proyecto (alineada con la norma UNE 178502 y las "
               "categorías de SEGITTUR).")
    for _clave, _info in config.OBJETIVOS_INTELIGENCIAS.items():
        with st.container(border=True):
            _corto = (_info["titulo"].replace("Inteligencia en ", "").replace("Inteligencia de ", "")
                      .replace("Inteligencia ", ""))
            st.markdown(f"**{AREAS.get(_corto, _corto)}** · _{_info['titulo']}_ &nbsp; "
                        f"`{_info['segittur']}`")
            st.caption(_info["objetivo"])
            st.caption("Indicadores previstos (SEGITTUR): " + " · ".join(_info["indicadores"]))
            # «Sostenibilidad» como categoría de Economía o Negocio se lee como errata: en
            # SEGITTUR incluye el pilar económico y social (observación 2 de Paula).
            if ("sostenibilidad" in _info["segittur"].lower()
                    and _corto != "Sostenibilidad"):
                st.caption("En SEGITTUR, la sostenibilidad incluye el pilar **económico y "
                           "social**, no solo el ambiental.")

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
# VISTA — SIMULADOR DE ESCENARIOS: efecto combinado de tres palancas sobre el destino
# --------------------------------------------------------------------------- #
def _mil(n: float, dec: int = 0) -> str:
    """Formatea un número al estilo español (miles con punto, decimales con coma)."""
    s = f"{n:,.{dec}f}"
    return s.replace(",", "·").replace(".", ",").replace("·", ".")


if rol == VISTA_SIMULADOR:
    # Simulador combinado (11/12/2026, tras la evaluación como gestor). Sustituye a las
    # cuatro pestañas anteriores (monetización, cruceros, respuesta a críticas y calidad
    # percibida): tres eran una multiplicación o una regla de tres y la cuarta no decía qué
    # consecuencia tenía. Aquí las palancas se combinan y el resultado se descompone.
    st.warning(
        "**Proyección de escenarios, no previsión.** Combina tres palancas sobre los datos de "
        "hoy para dimensionar una decisión. Los supuestos están debajo del resultado.")

    _ok = not (acevin_ingresos.empty or acevin.empty)
    if _ok:
        _iy = int(acevin_ingresos["anio"].max())
        _im = acevin_ingresos[(acevin_ingresos["ruta"] == "Marco de Jerez") &
                              (acevin_ingresos["anio"] == _iy)]["ingresos_eur"]
        _vm = acevin[(acevin["ruta"] == "Marco de Jerez") &
                     (acevin["anio"] == _iy)]["visitantes"]
        _ok = not (_im.empty or _vm.empty or _vm.iloc[0] == 0)
    if not _ok:
        st.info("Faltan ingresos o visitantes del Marco (ACEVIN) del mismo año para simular.")
    else:
        ing0 = float(_im.iloc[0])
        vis0 = int(_vm.iloc[0])
        epv0 = ing0 / vis0
        pax, cy = 0, None
        if not cruceros.empty:
            _cru = cruceros.assign(AÑO=cruceros["AÑO"].astype(int))
            _pa = _cru.groupby("AÑO")["MES"].nunique()
            _comp = _pa[_pa >= 12].index
            cy = int(_comp.max()) if len(_comp) else int(_cru["AÑO"].max())
            pax = int(_cru[_cru["AÑO"] == cy]["PASAJEROS_CRUCERO"].sum())

        st.caption(f"Punto de partida ({_iy}, ACEVIN): **{_mil(vis0)} visitantes** y "
                   f"**{_mil(ing0 / 1e6, 1)} M€** de ingresos, **{_mil(epv0, 1)} € por "
                   f"visitante**." + (f" Cruceristas en la Bahía de Cádiz ({cy}, Dataestur): "
                                      f"**{_mil(pax)}**." if pax else ""))

        st.markdown(estilo.banda("Palancas"), unsafe_allow_html=True)
        p1, p2, p3 = st.columns(3)
        d_epv = p1.slider("Subida del ingreso por visitante (€)", 0.0, 25.0, 5.0, 0.5, format="%.1f €",
                          help="Precio de la visita, venta en tienda, experiencias premium.")
        g_vis = p2.slider("Variación de los visitantes actuales (%)", -15, 20, 0, 1, format="%d %%",
                          help="Si la subida de precio hace perder visitas, póngase aquí en "
                               "negativo.")
        c_cru = (p3.slider("Cruceristas captados (%)", 0.0, 10.0, 2.0, 0.5, format="%.1f %%",
                           help="Porcentaje de los cruceristas del año que visitaría una "
                                "bodega del Marco.") if pax else 0.0)

        nuevos = pax * c_cru / 100
        vis1 = vis0 * (1 + g_vis / 100) + nuevos
        epv1 = epv0 + d_epv
        ing1 = epv1 * vis1
        ef_vis = epv0 * vis0 * g_vis / 100
        ef_cru = epv0 * nuevos
        ef_pre = d_epv * vis1

        st.markdown(estilo.banda("Resultado frente a hoy"), unsafe_allow_html=True)
        r1, r2, r3 = st.columns(3)
        r1.metric("Ingresos", f"{_mil(ing1 / 1e6, 1)} M€",
                  f"{'+' if ing1 >= ing0 else ''}{_mil((ing1 - ing0) / 1e6, 2)} M€ "
                  f"({'+' if ing1 >= ing0 else ''}{_mil((ing1 / ing0 - 1) * 100, 1)} %)")
        r2.metric("Visitantes", _mil(vis1),
                  f"{'+' if vis1 >= vis0 else ''}{_mil(vis1 - vis0)}")
        r3.metric("Ingreso por visitante", f"{_mil(epv1, 1)} €",
                  f"+{_mil(d_epv, 1)} €" if d_epv else None)

        # De dónde sale la diferencia: cada palanca por separado.
        fig_w = go.Figure(go.Waterfall(
            orientation="v",
            x=["Hoy", "Visitantes actuales", "Cruceristas", "Ingreso por visitante",
               "Escenario"],
            measure=["absolute", "relative", "relative", "relative", "total"],
            y=[ing0 / 1e6, ef_vis / 1e6, ef_cru / 1e6, ef_pre / 1e6, 0],
            text=[f"{_mil(v, 2)} M€" for v in
                  (ing0 / 1e6, ef_vis / 1e6, ef_cru / 1e6, ef_pre / 1e6, ing1 / 1e6)],
            textposition="outside",
            connector=dict(line=dict(color=estilo.INK_TENUE, width=1)),
            increasing=dict(marker=dict(color=estilo.VERDE_OK)),
            decreasing=dict(marker=dict(color=estilo.ROJO_MAL)),
            totals=dict(marker=dict(color=estilo.OLOROSO)),
        ))
        fig_w.update_yaxes(title_text="M€", rangemode="tozero")
        st.markdown("**De dónde sale la diferencia de ingresos**")
        _plotly(estilo.figura(fig_w, alto=340, leyenda=False), use_container_width=True)

        st.caption(
            "Ingresos = ingreso por visitante × visitantes. Supuestos: cada crucerista captado "
            "gasta como un visitante medio; la subida del ingreso por visitante se aplica a "
            "todos, también a los nuevos; las palancas no se influyen entre sí salvo lo que "
            "se indique con la variación de visitantes. Es una cuenta lineal: no estima el "
            "coste de cada palanca ni cuánto tarda en notarse.")

    st.divider()
    st.caption("Fuentes: ACEVIN y Dataestur.")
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
        # Misma cifra y misma comparación que la ficha de Visitantes: los últimos 12 meses
        # frente a los 12 anteriores (antes: año natural incompleto frente al anterior, y la
        # media histórica como «nota actual»; tres cifras distintas para lo mismo).
        _var = variacion_interanual_nota(resenas, corte=_fecha_corte_corpus())
        if _var:
            _delta, _nota_act = _var["delta"], _var["actual"]
        _txt_delta = f"{_delta:+.2f}".replace(".", ",")
        _txt_nota = f"{_nota_act:.2f}".replace(".", ",")
        _col_delta = estilo.VERDE_OK if _delta >= 0 else estilo.ROJO_MAL
        st.markdown(estilo.tarjeta(
            "Valoración del destino — interanual",
            f'<div class="eno-cifra">'
            f'<div class="mitad"><span class="grande '
            f'{"verde" if _delta >= 0 else "rojo"}">{_txt_delta}</span>'
            f'<span class="eno-bajo">('
            + ("12 meses vs 12 anteriores" if _var else
               f"{int(_por_anio.index[-1])} vs {int(_por_anio.index[-2])}")
            + ')</span></div>'
            f'<div class="mitad">{estilo.chispa(_serie_nota, _col_delta)}'
            f'<span class="eno-bajo"><b>{_txt_nota} / 5</b>'
            + ("últimos 12 meses" if _var else "nota media actual")
            + '</span></div></div>',
            f"Google · serie {int(_por_anio.index[0])}-{int(_por_anio.index[-1])}"),
            unsafe_allow_html=True)

    # Sentimiento por atributo: el peor del destino y la lista completa
    _sent = cargar_sentimiento()
    # Redondeo a 3 decimales, como `prca_kano.csv` y las recomendaciones: así 3,535 se lee
    # igual (3,54) en la tarjeta y en la recomendación.
    _por_atrib = (_sent.groupby("atributo")["sentimiento"].mean().round(3)
                  .sort_values(ascending=False)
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
            st.caption(f"{int(_por_anio.index[-1])}: año incompleto.")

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

    # El semáforo por área se quitó el 11/12/2026: contaba recomendaciones del motor, no
    # medía el estado de cada área (Competencia y Negocio salían bien por no tener reglas).
    # Las funciones `semaforo_inteligencias` y `pintar_semaforo` se conservan por si vuelve
    # con un indicador propio por área.

    # --- Qué hacer primero: solo las 3 más urgentes ---
    with st.container(border=True):
        pintar_recomendaciones(
            recs_destino,
            titulo="Prioridades de actuación",
            vacio="No hay recomendaciones pendientes con los datos actuales.",
            limite=3)

    pie_institucional()
    st.stop()


# --------------------------------------------------------------------------- #
# VISTA 2 — LAS 7 INTELIGENCIAS: el análisis completo
# --------------------------------------------------------------------------- #
if rol == VISTA_INTELIGENCIAS:
    leyenda_origenes()

    tab_eco, tab_mer, tab_comp, tab_cli, tab_neg, tab_tec, tab_sos = st.tabs(
        [AREAS[k] for k in ("Económica", "Mercado", "Competidores", "Clientes",
                            "Negocios", "Tecnológica", "Sostenibilidad")])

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
                fuente("oficial", f"ACEVIN, informe de visitas {anio_i}. Ingreso por visitante = ingresos ÷ visitantes (cálculo propio).")
                e1, e2, e3 = st.columns(3)
                e1.metric(f"Ingresos del enoturismo ({anio_i})",
                          f"{_num_es(foco_m['ingresos_eur'].iloc[0] / 1e6, 1)} M€",
                          help="Ingresos por visitas a bodegas y museos del Marco (ACEVIN). "
                               "No incluye alojamiento ni restauración.")
                # La comparación cuelga de la tarjeta A LA QUE SE JUZGA (el Marco), no de la
                # media: puesta en la media, la flecha verde decía justo lo contrario de lo
                # que pasa (observación 6 de Paula).
                media_nac = total["ingresos_eur"].iloc[0] / 3_036_878 if not total.empty else None
                e2.metric("Ingreso por visitante", f"{_num_es(foco_m['eur_por_visitante'].iloc[0], 1)} €",
                          (f"{_num_es(foco_m['eur_por_visitante'].iloc[0] - media_nac, 1, signo=True)} € vs media "
                           f"nacional") if media_nac is not None else None)
                if media_nac is not None:
                    e3.metric("Media nacional", f"{_num_es(media_nac, 1)} €",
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
                    situa = (f"Está por encima de la media de las rutas españolas "
                             f"({_num_es(media_nac, 1)} €), pero a {_num_es(brecha, 1)} € del líder. "
                             if media_nac is not None else "")
                    hallazgo(
                        f"**Ingreso por visitante.** El Marco ingresa **{_num_es(epv_marco, 1)} €** por "
                        f"visitante; *{mejor['ruta']}*, **{_num_es(mejor['eur_por_visitante'], 1)} €**. "
                        f"{situa}Lidera en número de visitantes, pero obtiene menos ingreso de "
                        f"cada visita. Puede estar en el precio de la visita, la venta en "
                        f"tienda o las experiencias de mayor valor; los datos no lo separan."
                    )
                st.caption(f"Cobertura parcial: ACEVIN solo publica ingresos y visitantes de "
                           f"{len(mon)} rutas, así que la comparación es limitada.")
                st.divider()
        if gasto_anio.empty:
            st.info("Sin datos de gasto todavía.")
        else:
            fuente("estimado", "Gasto con tarjeta en toda la provincia de Cádiz (Dataestur). No aísla el gasto enoturístico.")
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
        if gasto_anio.empty and satisf_cadiz.empty and trends_temporal.empty:
            st.info("Sin datos de mercado todavía.")

        # --- 🚢 Cruceristas: el mercado cautivo a 40 minutos ---
        if not cruceros.empty:
            st.subheader("Cruceristas del puerto de Cádiz")
            fuente("oficial", "Dataestur, tráfico portuario de la Bahía de Cádiz.")

            # Año de referencia: el último COMPLETO que además exista en ACEVIN, para poder
            # comparar peras con peras (los cruceros van más adelantados que ACEVIN).
            anios_ok = cruceros.groupby("AÑO")["MES"].nunique()
            completos = set(int(a) for a in anios_ok[anios_ok >= 12].index)
            anios_acevin = set(int(a) for a in acevin["anio"].unique()) if not acevin.empty else set()
            comunes = completos & anios_acevin
            anio_c = max(comunes) if comunes else (max(completos) if completos
                                                   else int(cruceros["AÑO"].max()))

            # Las tarjetas de cruceros enseñan el ÚLTIMO año completo (evaluación del
            # 11/12/2026: Mercado decía 2024 y Escenarios 2025). La comparación con las
            # bodegas sí usa `anio_c`, el último año que también tiene ACEVIN.
            anio_u = max(completos) if completos else anio_c
            g = cruceros[cruceros["AÑO"] == anio_u]
            n_cru_u = int(g["PASAJEROS_CRUCERO"].sum())
            n_esc = int(g["CRUCEROS"].sum())
            n_cru = int(cruceros[cruceros["AÑO"] == anio_c]["PASAJEROS_CRUCERO"].sum())

            # Variación interanual, solo si el año anterior también está completo.
            d_cru = d_esc = None
            if (anio_u - 1) in completos:
                g0 = cruceros[cruceros["AÑO"] == anio_u - 1]
                n_cru0, n_esc0 = int(g0["PASAJEROS_CRUCERO"].sum()), int(g0["CRUCEROS"].sum())
                if n_cru0:
                    d_cru = (f"{_num_es((n_cru_u / n_cru0 - 1) * 100, 1, signo=True)}% vs {anio_u - 1}"
                             .replace(".", ","))
                if n_esc0:
                    d_esc = (f"{_num_es((n_esc / n_esc0 - 1) * 100, 1, signo=True)}% vs {anio_u - 1}"
                             .replace(".", ","))

            c1, c2, c3 = st.columns(3)
            c1.metric(f"Cruceristas en Cádiz ({anio_u})", f"{n_cru_u:,}".replace(",", "."),
                      d_cru)
            c2.metric(f"Escalas de crucero ({anio_u})", f"{n_esc:,}".replace(",", "."), d_esc)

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
                    c3.metric(f"Visitantes a bodegas del Marco ({anio_c})",
                              f"{n_bod:,}".replace(",", "."),
                              f"{n_bod - n_cru:+,}".replace(",", ".") +
                              f" vs cruceristas de {anio_c}")
                    if n_cru > n_bod:
                        _ult = ""
                        if anio_u != anio_c and n_cru:
                            _var = _num_es((n_cru_u / n_cru - 1) * 100)
                            _ult = (f" En {anio_u} los cruceristas fueron "
                                    + f"{n_cru_u:,}".replace(",", ".")
                                    + f" ({'+' if n_cru_u >= n_cru else ''}{_var} %).")
                        _m = lambda n: f"{n:,}".replace(",", ".")  # noqa: E731
                        hallazgo(
                            f"**Cruceristas y visitantes.** En {anio_c}, último año con dato "
                            f"de ACEVIN, el puerto de Cádiz recibió más cruceristas "
                            f"(**{_m(n_cru)}**) que visitantes el conjunto de las bodegas del "
                            f"Marco (**{_m(n_bod)}**). Desembarcan a unos 40 minutos de Jerez: "
                            f"es una demanda potencial cercana que el destino no capta de "
                            f"forma específica." + _ult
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
                fuente("estimado", "Cruceros: dato oficial. Enoturismo: mes de las reseñas, como aproximación del mes de visita. Ambos en escala 0-100 sobre su máximo.")
                lineas(comp)

                # Meses con crucero alto y enoturismo bajo = oportunidad
                oport = comp[(comp["Cruceros"] >= 70) & (comp["Enoturismo"] <= 65)]
                if not oport.empty:
                    lista = ", ".join(f"**{m}** (cruceros {int(r['Cruceros'])} / enoturismo "
                                      f"{int(r['Enoturismo'])})" for m, r in oport.iterrows())
                    hallazgo(
                        f"**Calendarios complementarios.** En {lista}, el puerto está cerca de "
                        f"su máximo mientras baja la afluencia a bodegas. Es demanda disponible "
                        f"justo en los meses de menor actividad del enoturismo."
                    )
            st.divider()

        # --- ✈️ Conectividad aérea: el ÚNICO indicador que mira al futuro ---
        if not aereo_mercados.empty:
            st.subheader("Demanda aérea futura y mercados emisores")
            fuente("oficial", "Dataestur, conectividad aérea de Jerez de la Frontera. Búsquedas y reservas según la fecha de viaje, antes de que se produzca.")

            # Horizonte futuro
            if not aereo_busquedas.empty and "fecha" in aereo_busquedas.columns:
                ult = aereo_busquedas["fecha"].max()
                hoy = pd.Timestamp.today().normalize().replace(day=1)
                meses_fut = max(0, (ult.year - hoy.year) * 12 + (ult.month - hoy.month))
                if meses_fut > 0:
                    st.markdown(f"Hay datos de demanda hasta **{ult:%B de %Y}**, "
                                f"{meses_fut} mes(es) por delante de hoy.")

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
                    # ¿Tienen vuelo a Sevilla o Málaga? (evaluación del 11/12/2026: el
                    # visitante internacional entra sobre todo por esos aeropuertos).
                    if not aereo_puertas.empty:
                        _pu = (aereo_puertas[aereo_puertas["PAIS_ORIGEN"] != "Total"]
                               .groupby(["PAIS_ORIGEN", "CIUDAD_DESTINO"])["ASIENTOS"].sum()
                               .unstack(fill_value=0))
                        for _c in ("Sevilla", "Málaga"):
                            sin_vuelo[f"asientos_{_c}"] = (sin_vuelo["pais"].map(
                                _pu[_c] if _c in _pu.columns else {}).fillna(0).astype(int))
                    _m = lambda n: f"{int(n):,}".replace(",", ".")  # noqa: E731
                    _con_puerta = (sin_vuelo[(sin_vuelo.get("asientos_Sevilla", 0) > 0) |
                                             (sin_vuelo.get("asientos_Málaga", 0) > 0)]
                                   if "asientos_Sevilla" in sin_vuelo.columns else
                                   sin_vuelo.iloc[0:0])
                    _txt = (f"**Demanda sin vuelo directo a Jerez.** **{_m(total_b)}** búsquedas "
                            f"de vuelo a Jerez proceden de países sin asiento directo a este "
                            f"aeropuerto. Los principales: " +
                            ", ".join(f"{r['pais']} ({_m(r['busquedas'])})"
                                      for _, r in sin_vuelo.head(4).iterrows()) + ".")
                    if not _con_puerta.empty:
                        _txt += (f" **{len(_con_puerta)} de {len(sin_vuelo)} sí tienen vuelo "
                                 f"directo a Sevilla o Málaga**: para ellos, lo que falta no es "
                                 f"el avión sino el trayecto final hasta el Marco.")
                    hallazgo(_txt)
                    st.caption("Países con demanda de búsqueda alta y sin vuelo directo a Jerez")
                    _cols = {"pais": "País", "busquedas": "Búsquedas a Jerez",
                             "asientos_Sevilla": "Asientos a Sevilla",
                             "asientos_Málaga": "Asientos a Málaga",
                             "antelacion_busqueda": "Antelación (días)",
                             "estancia_prevista": "Estancia prevista (días)"}
                    _cols = {k: v for k, v in _cols.items() if k in sin_vuelo.columns}
                    st.dataframe(sin_vuelo[list(_cols)].rename(columns=_cols),
                                 use_container_width=True, hide_index=True)
                    st.caption("Asientos programados desde 2025 (Dataestur). Desde Sevilla, el "
                               "tren llega a Jerez en torno a una hora; desde Málaga, unas dos "
                               "horas y media por carretera.")

            # --- Ranking de mercados emisores (detalle, plegado) ---
            top = mer.sort_values("busquedas", ascending=False).head(12)
            with st.expander("Ver el ranking completo de mercados emisores"):
                st.markdown("**Mercados emisores por volumen de búsqueda de vuelo**")
                barras(top.set_index("pais")["busquedas"])
                st.caption("Conversión: porcentaje de las búsquedas que acaba en reserva.")
                st.dataframe(
                    top[["pais", "busquedas", "reservas", "conversion_pct",
                         "antelacion_busqueda", "estancia_prevista"]].rename(columns={
                        "pais": "País", "busquedas": "Búsquedas", "reservas": "Reservas",
                        "conversion_pct": "Conversión %",
                        "antelacion_busqueda": "Antelación (días)",
                        "estancia_prevista": "Estancia prevista (días)"}),
                    use_container_width=True, hide_index=True)

            st.divider()

        # --- Interés de búsqueda (Google Trends) — apoyo, plegado ---
        if not trends_temporal.empty:
            with st.expander("Interés de búsqueda en Google frente a las rutas competidoras"):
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

                fuente("observado", "Google Trends, búsquedas **desde España** del término «bodegas [zona]». Escala relativa de 0 a 100, no volumen de búsquedas. La demanda internacional («sherry») no está incluida.")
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
            with st.expander("Gasto y percepción del visitante en Cádiz (Dataestur)"):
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
                _exp_rank = st.expander("Ver la tabla completa de rutas del vino")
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
                fuente("oficial", "ACEVIN (37 rutas). Visitantes por servicio: cálculo propio.")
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

                st.caption("Las 12 rutas con más oferta")
                barras(of.head(12).set_index("ruta")["servicios"], destacar=FOCO)

                # Ojo: los dos rankings NO son comparables. El de oferta sale de las rutas con
                # dato de servicios y el de visitantes, de las (muchas menos) que publican
                # visitantes. Antes se cruzaban para concluir «la oferta no acompaña a la
                # demanda», y el dato dice lo contrario: el Marco está por encima de la mediana
                # de oferta. Se sustituye por una lectura que sí se sostiene.
                if serv_foco and not of.empty:
                    mediana_of = float(of["servicios"].median())
                    por_encima = int((of["servicios"] > serv_foco).sum())
                    hallazgo(
                        f"**Oferta de servicios.** El Marco tiene **{serv_foco}** servicios, "
                        f"frente a una mediana de **{mediana_of:.0f}** entre las {len(of)} rutas "
                        f"con dato; solo {por_encima} la superan. El margen de mejora no está en "
                        f"el número de servicios, sino en el ingreso de cada visita (pestaña "
                        f"*Economía*)."
                    )
                    st.caption("Los puestos de oferta y de visitantes no son comparables: se calculan sobre conjuntos de rutas distintos.")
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
                    hallazgo(
                        f"**Visitantes e interés de búsqueda.** El Marco es la primera ruta de "
                        f"España en visitantes ({vis_fmt} en {ult}), pero no la más buscada en "
                        f"Google (lo es *{lider_t}*). Hay margen en captación y posicionamiento "
                        f"digital."
                    )
                st.caption("ACEVIN cuenta Rioja Alta y Rioja Alavesa como rutas separadas; sumadas, superan al Marco en visitantes.")

        # --- C. Posicionamiento dentro del Marco (benchmarking interno) ---
        st.divider()
        with st.expander("Posicionamiento dentro del Marco (reputación por bodega)"):
            if censo.empty:
                st.info("Sin datos de reseñas todavía.")
            else:
                fuente("observado", "Censo de reseñas y notas de Google Maps.")
                cen = censo.dropna(subset=["total_resenas"]).sort_values("total_resenas", ascending=False)
                cola, colb = st.columns(2)
                with cola:
                    st.caption("Número de reseñas (las 15 bodegas con más reseñas)")
                    barras(cen.head(15).set_index("bodega")["total_resenas"])
                with colb:
                    st.caption("Nota media (las mismas 15 bodegas)")
                    barras(cen.head(15).set_index("bodega")["rating"])
                st.dataframe(
                    cen[["bodega", "nombre_google", "rating", "total_resenas"]].rename(
                        columns={"bodega": "Bodega", "nombre_google": "Nombre en Google",
                                 "rating": "Nota", "total_resenas": "Reseñas"}),
                    use_container_width=True, hide_index=True,
                )

        recomendaciones_inteligencia(recs_destino, "Competidores")

    # ----- 4. Inteligencia de Clientes -----
    with tab_cli:
        cabecera_inteligencia("clientes")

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

        # --- Pernoctaciones, ocupación y procedencia real (INE, 11/12/2026) ---
        with st.container(border=True):
            panel_demanda_ine()

        # --- Perfil del enoturista (benchmark NACIONAL de ACEVIN) ---
        if not acevin_demanda.empty:
            # Una línea de contexto y el resto plegado (evaluación del 11/12/2026): son
            # 16 indicadores NACIONALES, no del Marco.
            _ind = acevin_demanda.set_index("indicador")["valor"]
            _p = lambda k, f: (f(_ind[k]) if k in _ind.index else "—")  # noqa: E731
            st.markdown(
                "**Referencia nacional** (ACEVIN, no desglosado por ruta): el enoturista "
                f"español gasta **{_p('Gasto medio diario', lambda v: _num_es(v))} € al día**, "
                f"se queda **{_p('Estancia media', lambda v: _num_es(v, 2))} días**, visita "
                f"**{_p('Bodegas visitadas de media', lambda v: _num_es(v, 2))} bodegas** y el "
                f"**{_p('Han reservado online', lambda v: f'{v:.0f}')} %** reserva por internet.")
            with st.expander("Ver el perfil nacional completo (ACEVIN)"):
                fuente("oficial", "ACEVIN — Análisis de la demanda enoturística 2025-2026 "
                                  "(1.477 encuestas aportadas por 19 Rutas del Vino; el "
                                  "informe no indica margen de error).")
                st.caption("El Marco de Jerez aporta 92 de las 1.477 encuestas (6 %): es una "
                           "referencia de España, no un perfil del visitante de Jerez.")
                # La muestra y el nivel de confianza ya van en la línea de la fuente, que
                # además trae el margen de error: aquí sobraban (observación 5 de Paula).
                st.caption("Dato nacional: ACEVIN no lo desglosa por ruta.")
                for cat in ["Perfil", "Comportamiento", "Promoción y comercialización",
                            "Impacto económico"]:
                    sub = acevin_demanda[acevin_demanda["categoria"] == cat]
                    if sub.empty:
                        continue
                    st.markdown(f"**{cat}**")
                    cols = st.columns(min(4, len(sub)))
                    for i, (_, r) in enumerate(sub.iterrows()):
                        val = (f"{r['valor']:.0f} %" if r["unidad"] == "%"
                               else f"{r['valor']:g} {r['unidad']}".replace(".", ","))
                        cols[i % len(cols)].metric(r["indicador"], val)
            st.divider()
        if tabla_ipa.empty and evolucion.empty:
            st.info("Sin datos de reseñas todavía.")
        # ----- Ficha de reputación del Marco (estilo Booking/Amazon) -----
        if not resenas.empty:
            with st.container(border=True):
                ficha_reputacion(resenas, anotadas,
                                 "Valoración de los visitantes del Marco de Jerez")
            st.divider()

        # ----- Planificación del viaje: antelación y estancia por mercado -----
        # Cubre el indicador de la Tabla 1 "Canales utilizados para la planificación y reserva",
        # que estaba a cero.
        if not aereo_mercados.empty:
            with st.container(border=True):
                st.markdown("### Cómo planifica el viaje cada mercado")
                fuente("oficial", "Dataestur, conectividad aérea de Jerez: antelación de búsqueda y estancia prevista por país.")

                mer_c = (aereo_mercados[aereo_mercados["pais"] != "Total"]
                         .sort_values("busquedas", ascending=False).head(10))
                mer_c = mer_c.dropna(subset=["antelacion_busqueda"])

                if not mer_c.empty:
                    p1, p2 = st.columns(2)
                    p1.metric("Antelación media de búsqueda",
                              f"{mer_c['antelacion_busqueda'].mean():.0f} días",
                              help="Cuánto tiempo antes del viaje se busca el vuelo.")
                    p2.metric("Estancia media prevista",
                              f"{_num_es(mer_c['estancia_prevista'].mean(), 1)} días")

                    st.markdown("**Antelación de la búsqueda por mercado emisor**")
                    st.caption("Marca cuándo lanzar la campaña en cada país: si un mercado busca con unos 170 días de antelación, la promoción del otoño tiene que empezar en primavera.")
                    barras(mer_c.set_index("pais")["antelacion_busqueda"])

                    st.markdown("**Estancia media prevista por mercado emisor**")
                    barras(mer_c.set_index("pais")["estancia_prevista"])

                    # El mercado que más se queda
                    largo = mer_c.sort_values("estancia_prevista", ascending=False).iloc[0]
                    hallazgo(
                        f"**Estancia.** {largo['pais']} es el mercado con la estancia más larga "
                        f"(**{_num_es(largo['estancia_prevista'], 1)} días**) y busca el viaje con "
                        f"**{largo['antelacion_busqueda']:.0f} días** de antelación. Por "
                        f"duración, es el perfil de mayor valor potencial por visitante."
                    )
            st.divider()

        # ----- Idioma de las reseñas (proxy de procedencia) -----
        if not resenas.empty and "segmento_idioma" in resenas.columns:
            with st.container(border=True):
                panel_idiomas(resenas, anotadas, "Marco")
            st.divider()

        # ----- Gestión de la reputación: quién responde y quién no -----
        if not resenas.empty and "respuesta_propietario" in resenas.columns:
            st.subheader("Gestión de la reputación por bodega")
            fuente("observado", "Respuestas del propietario en Google.")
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
                        hallazgo(
                            f"**Respuesta a reseñas.** {len(mudas)} bodegas no responden a "
                            f"ninguna reseña. La que más críticas acumula sin respuesta es "
                            f"{peor['Bodega']}, con {int(peor['Críticas (1-2★)'])} críticas de "
                            f"1-2★. Es la actuación de reputación más barata: solo requiere "
                            f"dedicación."
                        )
                st.dataframe(dfr, use_container_width=True, hide_index=True)
            st.divider()

        if not tabla_ipa.empty:
            st.subheader("Prioridades de mejora del destino _(Importancia-Desempeño · IPA)_")
            if ipa_es_prca:
                fuente("estimado", f"{n_resenas()} reseñas de Google. Importancia = impacto del atributo en la nota global (regresión PRCA), no número de menciones. Desempeño = sentimiento hacia el atributo (BERT multilingüe).")
                # La columna Kano NO se muestra aún: por el efecto techo (78,7% de cincos) los
                # 7 atributos salen "Básico", que sin explicación confunde. Decisión pendiente.
                cols = {"atributo": "Atributo", "importancia": "Importancia (impacto)",
                        "desempeno": "Desempeño (sentimiento)", "cuadrante": "Cuadrante IPA",
                        "menciones": "Menciones"}
            else:
                fuente("estimado", "Muestra insuficiente para el método por impacto; se usa el clásico: importancia = menciones, desempeño = nota media de esas reseñas.")
                cols = {"atributo": "Atributo", "importancia": "Importancia",
                        "desempeno": "Desempeño", "cuadrante": "Cuadrante IPA"}
            # Conclusión en una frase antes del gráfico (evaluación del 11/12/2026).
            _foco = tabla_ipa[tabla_ipa["cuadrante"].str.contains("Concéntrese", na=False)]
            if not _foco.empty:
                st.markdown("**Dónde actuar primero:** " + ", ".join(
                    f"«{a}» ({_num_es(d, 2)})" for a, d in
                    zip(_foco["atributo"], _foco["desempeno"])) +
                    ". Pesan mucho en la nota y hoy se valoran por debajo de la media.")
            _plotly(figura_ipa(tabla_ipa, metodo="prca" if ipa_es_prca else "frecuencia"),
                            use_container_width=True)
            with st.expander("Ver la tabla"):
                st.dataframe(tabla_ipa.rename(columns=cols)[list(cols.values())],
                             use_container_width=True, hide_index=True)

            # Perfil higiene ↔ deleite (sólo con PRCA: necesita los coeficientes de la regresión)
            if ipa_es_prca and "perfil" in tabla_ipa.columns and tabla_ipa["perfil"].notna().any():
                _pp = tabla_ipa.dropna(subset=["perfil_pos"]).sort_values("perfil_pos")
                if not _pp.empty:
                    st.markdown(f"**Qué diferencia y qué solo resta.** «{_pp['atributo'].iloc[-1]}» "
                                f"es el que más satisfacción genera cuando funciona bien; "
                                f"«{_pp['atributo'].iloc[0]}» casi solo resta cuando falla.")
                with st.expander("Ver el perfil de los atributos: higiénicos y deleitadores"):
                    st.caption("Izquierda, atributos higiénicos: si fallan restan, pero su excelencia apenas suma. Derecha, deleitadores: generan satisfacción y diferencian. Tamaño del punto = importancia.")
                    _plotly(figura_perfil(tabla_ipa), use_container_width=True)
                    fuente("estimado", f"Posición relativa dentro del Marco. Con el {(resenas['puntuacion'] == 5).mean() * 100:.0f} % de reseñas de 5★, casi todos los atributos salen higiénicos; lo fiable es el orden entre ellos, estable con dos métodos de regresión.")
        if not evolucion.empty:
            st.subheader("Evolución temporal de la satisfacción _(DIPA)_")
            tabla_dipa = resumen_dipa(evolucion)
            if not tabla_dipa.empty:
                _ini, _fin = tabla_dipa.columns[1], tabla_dipa.columns[2]
                _baja = tabla_dipa[tabla_dipa["Tendencia"].str.contains("Empeora", na=False)]
                _sube = tabla_dipa[tabla_dipa["Tendencia"].str.contains("Mejora", na=False)]
                _fmt = lambda t: ", ".join(  # noqa: E731
                    f"«{a}» ({_num_es(v, 2, signo=True)})"
                    for a, v in zip(t["Atributo"], t["Variación"]))
                _fr = [f"De {_ini} a {_fin}"]
                _fr.append(f"empeoran {_fmt(_baja)}" if not _baja.empty else
                           "ningún atributo empeora")
                if not _sube.empty:
                    _fr.append(f"mejoran {_fmt(_sube)}")
                st.markdown("**" + _fr[0] + "**, " + "; ".join(_fr[1:]) +
                            ". El resto se mantiene.")
            with st.expander("Ver la evolución año a año"):
                st.caption("Sentimiento medio hacia cada atributo, por año (modelo BERT).")
                fig_dipa = px.line(
                    evolucion, x="periodo", y="desempeno", color="atributo", markers=True,
                    labels={"periodo": "Año", "desempeno": "Sentimiento (1-5)",
                            "atributo": "Atributo"},
                )
                fig_dipa.update_layout(height=460, legend_title_text="Atributo")
                _plotly(fig_dipa, use_container_width=True)
                if not tabla_dipa.empty:
                    st.dataframe(tabla_dipa, use_container_width=True, hide_index=True)

        # ----- Co-ocurrencias de atributos (método co-word de la bibliometría) -----
        st.divider()
        st.subheader("Atributos mencionados conjuntamente _(co-ocurrencias)_")
        segs = cargar_coocurrencia()
        _neg = segs.get("negativas", {}).get("pares", pd.DataFrame()) if segs else pd.DataFrame()
        if not _neg.empty:
            _t = _neg.sort_values("coocurrencias", ascending=False).iloc[0]
            st.markdown(f"**En las críticas**, lo que más se menciona junto es «{_t['atributo_a']}» "
                        f"y «{_t['atributo_b']}» ({int(_t['coocurrencias'])} reseñas): suelen "
                        "fallar a la vez.")
        with st.expander("Ver la red de atributos mencionados juntos"):
            st.caption("Atributos que se mencionan juntos en una misma reseña. Tamaño del nodo = menciones; grosor de la línea = fuerza del vínculo.")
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
                    _plotly(
                        figura_red_coocurrencia(pares, bloque.get("marginales", {}), atributos, valor),
                        use_container_width=True)
                    if valor == "equivalencia":
                        st.caption("Asociación normalizada (índice de equivalencia de Callon): descuenta que los atributos frecuentes aparezcan con todo.")
                    else:
                        st.caption("Recuento bruto: reseñas que mencionan los dos atributos.")
                    if clave == "negativas":
                        st.caption(f"Solo {bloque.get('n', 0)} reseñas negativas con atributo: tómese como indicio.")
                    with st.expander("Ver la matriz y la tabla de pares"):
                        m = cooc.matriz(pares, atributos, valor)
                        fig_m = px.imshow(m, color_continuous_scale=estilo.SECUENCIAL, aspect="auto",
                                          labels=dict(color="Vínculo"))
                        _plotly(estilo.figura(fig_m, alto=400, leyenda=False),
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
        fuente("observado", "Catálogo de la web oficial de la Ruta del Vino y Brandy del Marco de Jerez.")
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
            st.subheader("Capacidad aérea del destino")
            fuente("oficial", "Dataestur, asientos programados con destino Jerez de la Frontera.")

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
                hallazgo(
                    f"**Conectividad aérea.** Solo {len(por_pais)} países tienen vuelo directo "
                    f"a Jerez. El resto llega sobre todo por Sevilla y Málaga, mucho mejor "
                    f"conectados: en la pestaña *Mercado* se ve qué mercados lo hacen."
                )

            # Evolución mensual de asientos (estacionalidad de la oferta aérea)
            if "fecha" in aereo_capacidad.columns:
                serie = (aereo_capacidad[aereo_capacidad["PAIS_ORIGEN"] != "Total"]
                         .groupby("fecha")["ASIENTOS"].sum())
                if len(serie) > 3:
                    st.markdown("**Evolución de los asientos programados**")
                    st.caption("Estacionalidad de la oferta aérea del destino.")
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
            st.caption("Madurez digital de las webs: HTTPS, adaptación al móvil, inglés, reserva online y tecnología inmersiva.")
            _nav = int((aud_ok["metodo"] == "navegador").sum()) if "metodo" in aud_ok.columns else 0
            _nota_nav = (f" {_nav} webs con verificación de edad o JavaScript se leyeron abriendo "
                         f"un **navegador real**, para que las bodegas que bloquean robots no "
                         f"salgan penalizadas injustamente." if _nav else "")
            fuente("estimado", "Auditoría automática de la página de inicio de cada bodega; no revisa subpáginas.")
            t1, t2, t3 = st.columns(3)
            t1.metric("Webs auditadas", len(aud_ok))
            t2.metric("Madurez digital media", f"{_num_es(aud_ok['madurez_digital'].mean(), 1)}/5")
            t3.metric("Con reserva online", f"{aud_ok['reserva_online'].mean() * 100:.0f}%")

            st.markdown("**Adopción de funcionalidades (entre las webs auditadas):**")
            feats = {"HTTPS": "https", "Adaptación móvil": "movil", "Versión en inglés": "ingles",
                     "Reserva online": "reserva_online", "Tecnología inmersiva (360/virtual)": "inmersiva"}
            adopcion = pd.Series({k: aud_ok[v].mean() * 100 for k, v in feats.items()})
            barras(adopcion)

            with st.expander("Ver el ranking de madurez digital por bodega"):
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
                st.caption(f"{n_no} bodegas no se pudieron auditar (sin web o con protección frente a robots); no entran en el índice.")

        # ----- Accesibilidad universal (indicador de la Tabla 1 de la memoria) -----
        if not accesibilidad.empty:
            st.divider()
            st.subheader("Accesibilidad universal")
            acc_ok = accesibilidad[accesibilidad["web_ok"] == True]  # noqa: E712
            if acc_ok.empty:
                st.info("Sin webs auditables para accesibilidad.")
            else:
                fuente("observado", "Comprobaciones sobre el HTML de cada web, basadas en las WCAG. No equivale a una auditoría WCAG completa.")
                a1, a2, a3 = st.columns(3)
                a1.metric("Accesibilidad digital media",
                          f"{_num_es(acc_ok['indice_accesibilidad_digital'].mean(), 1)}/8")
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
                fuente("estimado", "Detecta si la web menciona la accesibilidad (movilidad reducida, audioguías…); no confirma que la bodega sea accesible.")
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
                          f"{_num_es(sostenibilidad['indice_sostenibilidad'].mean(), 1)}/7",
                          help="Nº medio de ejes de sostenibilidad con presencia en la web.")

            fuente("oficial", "Certificación **Sustainable Wineries for Climate Protection** "
                              "(Federación Española del Vino).")
            st.markdown("**Bodegas con certificación climática FEV:**")
            for _, r in cert.iterrows():
                st.markdown(f"- **{r['bodega']}** · {r['localidad']}")

            # Adopción por eje temático (qué % de bodegas comunica cada aspecto)
            ejes_cols = [c for c in sostenibilidad.columns if c.startswith("eje_")]
            if ejes_cols:
                st.markdown("**Sostenibilidad comunicada por eje (% de bodegas)**")
                fuente("estimado", "Auditoría de las webs por palabras clave: mide lo que la bodega comunica, no su desempeño ambiental.")
                adop = (sostenibilidad[ejes_cols].sum() / n_bod * 100).round(0)
                adop.index = [c.replace("eje_", "").capitalize() for c in adop.index]
                barras(adop.sort_values(ascending=False))

            # Ranking por índice de sostenibilidad comunicada
            if tiene_indice:
                with st.expander("Ver el ranking de sostenibilidad comunicada"):
                    top = (sostenibilidad[sostenibilidad["indice_sostenibilidad"] > 0]
                           .sort_values("indice_sostenibilidad", ascending=False)
                           .head(10)[["bodega", "localidad", "indice_sostenibilidad"]]
                           .rename(columns={"bodega": "Bodega", "localidad": "Localidad",
                                            "indice_sostenibilidad": "Índice /7"}))
                    st.dataframe(top, hide_index=True, use_container_width=True)

            # ----- Transporte sostenible (indicador de la Tabla 1 de la memoria) -----
            if not transporte.empty:
                st.divider()
                st.subheader("Transporte sostenible")
                fuente("observado", "OpenStreetMap: distancia en línea recta de cada bodega a la parada o estación más cercana.")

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
                        hallazgo(
                            f"**Transporte público.** El **{pct_ok:.0f} %** de las bodegas del "
                            f"Marco es accesible en transporte público ({a_pie} de ellas, a pie "
                            f"desde una parada), pero el **{coche['valor'].iloc[0]:.0f} %** de "
                            f"los enoturistas llega en vehículo propio (ACEVIN, dato nacional). "
                            f"La limitación parece estar más en la información y el hábito que "
                            f"en la conexión: hay margen para dar a conocer rutas, horarios y "
                            f"paquetes combinados."
                        )
                    elif not coche.empty and pct_ok < 60:
                        hallazgo(
                            f"**Transporte público.** Solo el {pct_ok:.0f} % de las bodegas es "
                            f"accesible en transporte público, y el "
                            f"{coche['valor'].iloc[0]:.0f} % de los enoturistas llega en coche "
                            f"(ACEVIN, dato nacional)."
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
                st.caption("Distancias en línea recta; no se comprueban frecuencias ni horarios.")
                st.divider()

            st.caption("Por el sistema de criaderas y solera, los vinos tradicionales de Jerez no pueden certificarse como «vino ecológico»; la señal ecológica se refiere al viñedo o a vinos tranquilos.")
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
        ["Recomendaciones", "Competencia", "Ficha", "Reseñas y análisis"])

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
            titulo=f"Prioridades de actuación de {nombre}",
            vacio="Sin recomendaciones pendientes: esta bodega no presenta puntos críticos "
                  "con los datos disponibles.")

        # Informe PDF descargable (Pieza 1 de Paula): todo lo de la ficha en un documento.
        st.divider()
        st.markdown("#### Informe de la bodega")
        st.caption("Una página en PDF: reputación, grupo competitivo, fortalezas, debilidades "
                   "y actuaciones recomendadas.")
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
                f"**Muestra insuficiente para el análisis de competidores** ({n_at} reseñas con "
                f"opinión sobre atributos y ficha incompleta). Reputación y recomendaciones sí "
                f"están disponibles.")
        else:
            sub = df_comp[df_comp["bodega"] == nombre].sort_values("rango")
            # El encabezado es fijo pero el contenido cambia de una bodega a otra: hay
            # bodegas sin ningún rival de núcleo. Un título que no cambia no puede describir
            # bien un contenido que sí cambia (observación 11 de Paula), así que se titula
            # por lo que el bloque enseña SIEMPRE y la etiqueta de cada línea dice si es
            # directo o no. La glosa de «recursos» describía el concepto por cómo se mide
            # (observación 14): los recursos son lo que la bodega TIENE para competir, no
            # lo que pone a la venta.
            st.markdown("#### Grupo competitivo")
            _nucleo = int((sub["tipo"] == "Core").sum())
            st.caption(
                "Las bodegas más próximas por **mercado** (cliente al que se dirige) y por "
                "**recursos** (medios para competir), de mayor a menor proximidad.")
            if _nucleo:
                st.caption(f"De las {len(sub)}, {_nucleo} {'es' if _nucleo == 1 else 'son'} "
                           f"**de núcleo**: mismo cliente y recursos semejantes.")
            else:
                st.caption("Ninguna es competencia directa: todas se parecen en cliente o en "
                           "recursos, pero no en ambos.")
            for _, r in sub.iterrows():
                ic, color, expl = KAMENSKY.get(r["tipo"], ("•", estilo.INK_TENUE, ""))
                with st.container(border=True):
                    c1, c2 = st.columns([3, 1])
                    c1.markdown(f"**{int(r['rango'])}. {r['competidor']}**  \n"
                                f"<span style='color:{color};font-weight:600'>● "
                                f"{TIPO_ES.get(r['tipo'], r['tipo'])}</span> "
                                f"· {expl}", unsafe_allow_html=True)
                    c2.markdown(f"<div style='text-align:right'>{r['rating_comp']}★<br>"
                                f"<span style='color:{estilo.INK_TENUE};font-size:.8rem'>"
                                f"{r['localidad_comp']}</span></div>", unsafe_allow_html=True)
            # Comparación con SU grupo, no con la media del Marco (evaluación del 11/12/2026).
            _rc = pd.to_numeric(sub["rating_comp"], errors="coerce").dropna()
            _rb = fila_cen.get("rating") if fila_cen else None
            if not _rc.empty and _rb is not None and pd.notna(_rb):
                _dif = float(_rb) - float(_rc.mean())
                st.markdown(f"**Nota en Google:** {_num_es(float(_rb), 1)}★ frente a "
                            f"{_num_es(float(_rc.mean()), 1)}★ de media en su grupo "
                            f"({_num_es(_dif, 1, signo=True)}).")
            with st.expander("Ver el mapa del terreno competitivo"):
                st.caption("Distancia de mercado (X) y de recursos (Y), de 0 a 1. Cuanto más "
                           "cerca del origen, más directo es el competidor. N núcleo · "
                           "S sustituto · M marginal · P potencial.")
                _plotly(figura_terreno_competitivo(sub), use_container_width=True)
            fuente("estimado", "Recursos: servicios, certificación y madurez digital. Mercado: "
                   "sentimiento por atributo, nota, ubicación e idioma; aún sin el precio de la "
                   "visita.")
            st.caption(
                "Método: Zhou, Song, Li y Law (2026), *International Journal of Hospitality "
                "Management*, 133, 104503; *clustering* K-prototypes y categorías de Kamensky "
                "con distancia de Gower, adaptado de hoteles a bodegas.")

    # ----- Pestaña: Ficha -----
    with tab_ficha:
        col_a, col_b = st.columns([2, 1])
        with col_a:
            st.subheader(b["nombre"])
            _loc = " · ".join(x for x in (texto_campo(b.get("localidad")),
                                          texto_campo(b.get("direccion"))) if x)
            if _loc:
                st.caption(_loc)
            if not sostenibilidad.empty:
                fila_sos = sostenibilidad[sostenibilidad["bodega"] == nombre]
                if not fila_sos.empty:
                    fs = fila_sos.iloc[0]
                    if bool(fs.get("certificado_swfcp")):
                        st.success("Certificada Sustainable Wineries for Climate Protection (FEV)")
                    if "menciona_ecologico" in fila_sos.columns and bool(fs.get("menciona_ecologico")):
                        st.info("Comunica producción/viñedo ecológico en su web")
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
                st.markdown(f"Teléfono: {texto_campo(b.get('telefono'))}")
            if texto_campo(b.get("email")):
                st.markdown(f"Correo: {texto_campo(b.get('email'))}")
            _web = texto_campo(b.get("web"))
            if _web:
                st.markdown(f"Web: [{_web}]({_web})")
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
            if not an_bod.empty:
                with st.container(border=True):
                    panel_bandeja(an_bod, nombre)
            with st.container(border=True):
                ficha_reputacion(res_bod, an_bod, f"Reputación de {nombre}")
            if "segmento_idioma" in res_bod.columns:
                with st.container(border=True):
                    panel_idiomas(res_bod, an_bod, nombre)
            st.divider()

        # Una frase por atributo antes del desplegable (evaluación del 11/12/2026): al
        # gestor le basta saber si va por delante, en línea o por detrás del Marco.
        if not ipca_bod.empty:
            _b = modelo_ipa.BANDA_INDIFERENCIA_SENT
            _ord = ipca_bod.sort_values("brecha", ascending=False)
            _grupos = {
                "Por delante del Marco": _ord[_ord["brecha"] > _b],
                "En línea con el Marco": _ord[_ord["brecha"].abs() <= _b],
                "Por detrás del Marco": _ord[_ord["brecha"] < -_b],
            }
            st.markdown("**Cada aspecto frente al resto del Marco** (sentimiento, 1-5)")
            for _et, _g in _grupos.items():
                if _g.empty:
                    continue
                st.markdown(f"- **{_et}:** " + ", ".join(
                    f"{a} ({_num_es(b, 2, signo=True)})"
                    for a, b in zip(_g["atributo"], _g["brecha"])))
        if not an_bod.empty:
            with st.expander("Ver el análisis por atributos "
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
                        st.caption("Cuadrante inferior derecho: alto impacto y desempeño bajo, "
                                   "zona de actuación prioritaria.")
                        _plotly(figura_ipa(tabla_ipa_bod, metodo="prca"),
                                        use_container_width=True)
                        aviso_omitidos(an_bod)
                    else:
                        n_atr = int((an_bod["atributos"].map(len) > 0).sum())
                        st.info(
                            f"**Muestra insuficiente para el análisis de atributos**: {n_atr} "
                            f"reseñas con opinión sobre atributos, y el método necesita unas 140. "
                            f"Reputación y reseñas sí están disponibles.")

                # Perfil higiene ↔ deleite de ESTA bodega (mismo análisis que el destino, si hay muestra)
                if bod_es_prca and "perfil" in tabla_ipa_bod.columns \
                        and tabla_ipa_bod["perfil"].notna().any():
                    st.markdown("##### Perfil de los atributos de esta bodega: higiénicos y deleitadores")
                    st.caption(
                        "Izquierda, atributos higiénicos: si fallan restan, pero su excelencia "
                        "apenas suma. Derecha, deleitadores: generan satisfacción. Tamaño del "
                        "punto = importancia.")
                    _plotly(figura_perfil(tabla_ipa_bod), use_container_width=True)

                # DIPA: evolución anual del sentimiento por atributo de ESTA bodega (solo si hay PRCA)
                ev_bod = dipa_bodega(nombre) if bod_es_prca else pd.DataFrame()
                if not ev_bod.empty:
                    st.markdown("**Evolución temporal de la satisfacción** _(DIPA)_")
                    st.caption(
                        f"Sentimiento medio por año (atributos con {MIN_MENCIONES_DIPA_BOD} o más "
                        "menciones al año, en al menos dos años). Pocas reseñas: tómese como "
                        "indicio.")
                    fig_dipa_bod = px.line(
                        ev_bod, x="periodo", y="desempeno", color="atributo", markers=True,
                        labels={"periodo": "Año", "desempeno": "Sentimiento (1-5)",
                                "atributo": "Atributo"})
                    _plotly(estilo.figura(fig_dipa_bod, alto=360), use_container_width=True)
                    resu = resumen_dipa(ev_bod)
                    if not resu.empty:
                        st.caption("Cambio del primer al último periodo con datos:")
                        st.dataframe(resu, use_container_width=True, hide_index=True)

                # IPCA por SENTIMIENTO: esta bodega frente al RESTO del Marco (solo si hay muestra PRCA)
                tabla_ipca = ipca_desde_sentimiento(nombre) if bod_es_prca else pd.DataFrame()
                if len(tabla_ipca) >= 3:
                    st.markdown("**Posición frente al resto del Marco** _(análisis competitivo · IPCA)_")
                    st.caption(
                        f"Sentimiento hacia cada atributo frente al resto del Marco. Brecha "
                        f"positiva: por delante. Diferencias menores de "
                        f"{_num_es(modelo_ipa.BANDA_INDIFERENCIA_SENT, 2)} cuentan como «En línea con el "
                        f"Marco»."
                    )
                    cg, ct = st.columns([2, 1])
                    with cg:
                        _plotly(figura_ipca(tabla_ipca), use_container_width=True)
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
                    st.caption(f"Brecha de sentimiento frente al resto del Marco, antes y después "
                               f"de {corte}. Cambio positivo: la bodega gana terreno.")
                    st.dataframe(
                        tabla_dipca.rename(columns={
                            "atributo": "Atributo", "brecha_inicial": "Brecha antes",
                            "brecha_final": "Brecha después", "cambio_brecha": "Cambio",
                            "tendencia": "Tendencia"}),
                        use_container_width=True, hide_index=True,
                    )

        else:
            st.caption("No hay reseñas descargadas para esta bodega.")

pie_institucional()
