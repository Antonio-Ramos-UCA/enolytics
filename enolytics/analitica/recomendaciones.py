"""Motor de recomendaciones accionables (el diferencial de ENOLYTICS).

La memoria promete que la plataforma *"no solo recopila datos, sino que los transforma en
**recomendaciones accionables y estratégicas** que permiten una toma de decisiones más ágil,
precisa y personalizada"*. Este módulo es esa traducción: convierte los indicadores de las 7
inteligencias en **qué hacer**, priorizado.

Cada regla:
  · Se dispara **solo si el dato la sostiene** (si falta el dato, no se inventa nada).
  · Declara su **diagnóstico** (la evidencia numérica) y su **acción** (qué hacer).
  · Cita la **fuente**, para que sea auditable.

Dos niveles:
  · `recomendaciones_destino(...)` → para el gestor del Marco.
  · `recomendaciones_bodega(...)`  → para una bodega concreta.

Uso:
    from enolytics.analitica import recomendaciones
    recs = recomendaciones.recomendaciones_destino(acevin=..., ...)
"""
from __future__ import annotations

import re

from dataclasses import dataclass, field

PRIORIDADES = {"alta": 0, "media": 1, "baja": 2}
ICONO_PRIORIDAD = {"alta": "🔴", "media": "🟠", "baja": "🟡"}

# --------------------------------------------------------------------------- #
# Nivel de evidencia (03-04/12/2026, a partir del seminario Nexus de DatosTuristicos.com)
# --------------------------------------------------------------------------- #
# La prioridad dice CUÁNTO IMPORTA actuar; el nivel de evidencia dice CUÁNTO RESPALDO TIENE
# la explicación en la que se apoya la acción. Son ejes distintos: una recomendación puede ser
# urgente y descansar en una sola señal.
#
# El nivel NO se elige a mano: sale del número de SEÑALES independientes que cada regla
# declara (datos propios que apuntan en la misma dirección).
#   · 2 o más señales coherentes → fuerte
#   · 1 señal consistente        → moderada
#   · ninguna señal propia        → hipótesis (relación plausible, sin dato que la sostenga)
# Una regla puede REBAJAR su nivel (p. ej., si la señal es de ámbito nacional y no del Marco),
# pero nunca subirlo por encima de lo que permiten sus señales.
#
# Los SUPUESTOS son lo que la acción da por bueno sin haberlo medido aquí. Se muestran junto a
# la recomendación: es la diferencia entre «la evidencia apunta a X» y «la causa es X».
EVIDENCIA = {
    "fuerte": {"icono": "●●●", "etiqueta": "Evidencia fuerte",
               "definicion": "varias señales coherentes"},
    "moderada": {"icono": "●●○", "etiqueta": "Evidencia moderada",
                 "definicion": "una señal consistente"},
    "hipotesis": {"icono": "●○○", "etiqueta": "Hipótesis",
                  "definicion": "relación plausible, sin dato propio suficiente"},
}
_RANGO_EVIDENCIA = {"hipotesis": 0, "moderada": 1, "fuerte": 2}


def evidencia_por_senales(n: int) -> str:
    """Nivel máximo de evidencia que permiten `n` señales independientes."""
    return "fuerte" if n >= 2 else "moderada" if n == 1 else "hipotesis"


_RE_DECIMAL = re.compile(r"(?<![\d.,])([+\-−]?\d+)\.(\d{1,2})(?![\d])")


def _coma_decimal(texto: str) -> str:
    """Cambia el punto decimal por coma en números con 1 o 2 decimales."""
    return _RE_DECIMAL.sub(r"\1,\2", texto) if isinstance(texto, str) else texto


@dataclass
class Recomendacion:
    """Una recomendación accionable, con su evidencia."""
    prioridad: str            # alta | media | baja
    inteligencia: str         # cuál de las 7 la origina
    titulo: str               # qué hacer, en una línea
    diagnostico: str          # el dato que la justifica
    accion: str               # cómo llevarla a cabo
    fuente: str = ""          # de dónde sale el dato
    etiquetas: list = field(default_factory=list)
    senales: list = field(default_factory=list)    # datos independientes que la respaldan
    supuestos: list = field(default_factory=list)  # lo que la acción da por bueno sin medirlo
    evidencia: str | None = None  # None = la que permitan las señales; solo se puede rebajar

    def __post_init__(self):
        # Coma decimal en todo el texto visible («40.4 €» → «40,4 €»). Solo se tocan números
        # con 1 o 2 decimales: «696.151» (punto de millar, 3 cifras) no cambia.
        self.titulo = _coma_decimal(self.titulo)
        self.diagnostico = _coma_decimal(self.diagnostico)
        self.accion = _coma_decimal(self.accion)
        self.senales = [_coma_decimal(x) for x in self.senales]
        self.supuestos = [_coma_decimal(x) for x in self.supuestos]
        maximo = evidencia_por_senales(len(self.senales))
        if self.evidencia is None:
            self.evidencia = maximo
        elif self.evidencia not in EVIDENCIA:
            raise ValueError(f"Nivel de evidencia desconocido: {self.evidencia!r}")
        elif _RANGO_EVIDENCIA[self.evidencia] > _RANGO_EVIDENCIA[maximo]:
            raise ValueError(f"«{self.titulo}»: declara evidencia {self.evidencia} con "
                             f"{len(self.senales)} señal(es); el máximo es {maximo}.")

    @property
    def evidencia_etiqueta(self) -> str:
        return EVIDENCIA[self.evidencia]["etiqueta"]

    @property
    def evidencia_texto(self) -> str:
        """Una línea legible: nivel, en qué se apoya y qué se asume."""
        e = EVIDENCIA[self.evidencia]
        partes = [f"{e['etiqueta']} ({e['definicion']})"]
        if self.senales:
            partes.append("Se apoya en: " + "; ".join(self.senales) + ".")
        if self.supuestos:
            partes.append("Se asume, sin haberlo medido aquí: " + "; ".join(self.supuestos) + ".")
        return " ".join(partes)


# Máximo de recomendaciones de prioridad alta por lista (evaluación del 11/12/2026: el
# destino tenía 9 de 13 en alta, y si todo es urgente, nada lo es).
MAX_ALTA = 3


def ordenar(recs: list[Recomendacion], max_alta: int = MAX_ALTA) -> list[Recomendacion]:
    """Ordena por prioridad y, dentro de ella, por evidencia (la más sólida primero).

    Solo las `max_alta` primeras de prioridad alta la conservan; las demás pasan a media.
    La ordenación es estable: a igual prioridad y evidencia, manda el orden de las reglas.
    """
    clave = lambda r: (PRIORIDADES.get(r.prioridad, 9),  # noqa: E731
                       -_RANGO_EVIDENCIA.get(r.evidencia, 0))
    recs = sorted(recs, key=clave)
    n_alta = 0
    for r in recs:
        if r.prioridad == "alta":
            n_alta += 1
            if n_alta > max_alta:
                r.prioridad = "media"
    return sorted(recs, key=clave)


def _menciones(fila) -> int:
    """Nº de reseñas que mencionan el atributo.

    Con la PRCA, la columna `importancia` es el impacto (una fracción), y el recuento vive en
    `menciones`. Con el IPA clásico, `importancia` ES el nº de menciones. Este helper sirve a
    los dos, para que el texto de las recomendaciones nunca muestre "0 menciones".
    """
    m = fila.get("menciones") if hasattr(fila, "get") else None
    if m is not None and m == m:  # no NaN
        return int(m)
    return int(fila["importancia"])


def _por_impacto(fila) -> bool:
    """True si esta fila trae la importancia por impacto (PRCA), no la frecuencia."""
    m = fila.get("menciones") if hasattr(fila, "get") else None
    return m is not None and m == m


# Acción concreta según el atributo. Antes la recomendación del "peor atributo" tenía la acción
# fija en "revisar la reserva y la organización", lo que dejó de tener sentido al añadir
# Gastronomía y al medir la importancia por impacto: el peor atributo ya no es siempre la reserva.
ACCIONES_ATRIBUTO = {
    "Organización y reserva": ("Revisar el proceso de reserva y la organización de la visita en "
                               "su conjunto: confirmaciones, puntualidad, tamaño del grupo y "
                               "tiempos de espera."),
    "Precio y valor": ("Revisar la relación calidad-precio percibida. A menudo el problema no es "
                       "el precio sino que no se comunica bien qué incluye la visita o la cata."),
    "Gastronomía y restauración": ("Revisar la oferta gastronómica (tapeo, maridaje, "
                                   "restaurante): calidad, variedad y encaje con la visita. En el "
                                   "Marco el 'vino + comida' es cada vez más parte de la experiencia."),
    "Vino y cata": ("Revisar la cata en sí: número y variedad de vinos, explicación y ritmo. Es "
                    "el núcleo del producto enoturístico."),
    "Personal y trato": ("Reforzar la formación del personal de sala y de los guías: es el atributo "
                         "con mayor capacidad de generar satisfacción."),
    "Instalaciones": ("Revisar el estado, la comodidad y la señalización de las instalaciones "
                      "(salas, patios, accesibilidad, limpieza)."),
    "Visita y experiencia": ("Revisar el guion de la visita: contenido, duración y dinamismo, "
                             "para que se perciba como una experiencia y no como un trámite."),
    "Entorno y viñedo": ("Poner en valor el entorno y el viñedo (paisaje, vistas, paseos entre "
                         "cepas): suele ser un deleitador infrautilizado."),
}


def _accion_atributo(atributo: str, por_defecto: str = "") -> str:
    """Acción recomendada para un atributo concreto (o una genérica si no está mapeado)."""
    return ACCIONES_ATRIBUTO.get(atributo, por_defecto or
                                 "Analizar las reseñas negativas de este atributo para aislar la "
                                 "causa raíz y actuar sobre el proceso, no sobre el síntoma.")


# --------------------------------------------------------------------------- #
# Alertas estadísticas → recomendaciones (fase B del seminario Nexus, 04/12/2026)
# --------------------------------------------------------------------------- #
# El motor de alertas (`analitica/alertas.py`) dice QUÉ ha cambiado. Aquí se decide QUÉ HACER,
# con la regla de precaución del modelo DEPA: si la caída de la nota no se puede atribuir a
# ningún atributo con muestra suficiente, la causa es INDETERMINADA y la recomendación es
# investigar y adoptar solo medidas reversibles, no una receta.
_NEG_ALERTA = ("alerta", "atencion")
FUENTE_ALERTAS = ("Reseñas de Google · motor de alertas (cada serie frente a su propia "
                  "historia: gráfico de control con referencia de 24 meses)")


def _num(x: float) -> str:
    return f"{x:.2f}".replace(".", ",")


def _recs_alertas(ambito: str, alerta=None, alertas_atributos=None) -> list[Recomendacion]:
    """Recomendaciones a partir de las alertas de valoración y de los atributos.

    `alerta`: fila (dict) del motor para la valoración global del ámbito.
    `alertas_atributos`: tabla del motor con una fila por atributo del ámbito.
    """
    from enolytics.analitica import alertas as al  # import local: evita ciclos

    recs: list[Recomendacion] = []
    neg_at = []
    if alertas_atributos is not None and not getattr(alertas_atributos, "empty", True):
        neg_at = [f for _, f in alertas_atributos.iterrows() if f["estado"] in _NEG_ALERTA]
        neg_at.sort(key=lambda f: al.ESTADOS[f["estado"]]["orden"])

    def _senal_atributo(f) -> str:
        d = f["delta_12m"] if al._hay(f["delta_12m"]) else f["delta_3m"]
        cuando = "en los últimos 12 meses" if al._hay(f["delta_12m"]) else "en los últimos 3 meses"
        return (f"el sentimiento hacia «{f['serie']}» cae {_num(abs(d))} puntos {cuando}, "
                f"fuera de su rango histórico")

    if alerta and alerta.get("estado") in _NEG_ALERTA:
        es_alerta = alerta["estado"] == "alerta"
        senales = [f"la nota de los últimos 12 meses ({_num(alerta['media_12m'])}★) está fuera de "
                   f"su rango histórico ({_num(alerta['ref_12m'])}★)"
                   if al._hay(alerta.get("media_12m")) else
                   f"la nota de los últimos 3 meses ({_num(alerta['media_3m'])}★) está fuera de "
                   f"su rango histórico ({_num(alerta['ref_3m'])}★)"]
        senales += [_senal_atributo(f) for f in neg_at]
        if neg_at:
            focos = ", ".join(f"«{f['serie']}»" for f in neg_at)
            accion = (f"La caída se concentra en {focos}. "
                      + _accion_atributo(neg_at[0]["serie"])
                      + " Confirmarlo leyendo las reseñas críticas del periodo.")
            titulo = f"Frenar la caída de la valoración ({neg_at[0]['serie'].lower()})"
            supuestos = ["que la caída refleja un cambio real en la experiencia, y no solo en "
                         "quién deja reseña"]
        else:
            accion = ("**Causa todavía indeterminada:** ningún atributo tiene reseñas "
                      "suficientes para atribuirle la caída. Leer una a una las reseñas "
                      "críticas del periodo y contrastarlas con lo que ha cambiado en la "
                      "bodega (personal, horarios, tamaño de los grupos, precio, reservas). "
                      "Hasta conocer la causa, adoptar **solo medidas reversibles** y "
                      "responder a cada crítica.")
            titulo = "Investigar la caída de la valoración"
            supuestos = ["que la caída refleja un cambio real en la experiencia, y no solo en "
                         "quién deja reseña",
                         "la causa: no hay dato que la identifique todavía"]
        recs.append(Recomendacion(
            prioridad="alta" if es_alerta else "media", inteligencia="Clientes",
            titulo=titulo,
            diagnostico=al.texto_alerta(alerta, plano=True),
            accion=accion, fuente=FUENTE_ALERTAS,
            etiquetas=["alerta", alerta.get("tipo") or ""],
            senales=senales, supuestos=supuestos))
    else:
        # La nota global aguanta, pero algún atributo cae: aviso temprano por atributo.
        for f in neg_at:
            recs.append(Recomendacion(
                prioridad="alta" if f["estado"] == "alerta" else "media",
                inteligencia="Clientes",
                titulo=f"Vigilar «{f['serie']}»: su valoración cae",
                diagnostico=(f"Sentimiento de los visitantes hacia «{f['serie']}», en escala "
                             f"de 1 a 5. " + al.texto_alerta(f, escala="", plano=True)),
                accion=_accion_atributo(f["serie"]),
                fuente=FUENTE_ALERTAS,
                etiquetas=["alerta", f.get("tipo") or ""],
                senales=[_senal_atributo(f)],
                supuestos=["que el cambio en lo que escriben los visitantes refleja un cambio "
                           "en la experiencia"]))
    return recs


# --------------------------------------------------------------------------- #
# Recomendaciones para el GESTOR DEL DESTINO
# --------------------------------------------------------------------------- #
def recomendaciones_destino(
    acevin=None, acevin_oferta=None, acevin_ingresos=None, acevin_demanda=None,
    trends=None, accesibilidad=None, transporte=None, auditoria=None,
    sostenibilidad=None, resumen_dipa=None, tabla_ipa=None, respuestas=None,
    anotadas=None, aereo_mercados=None, aereo_capacidad=None, cruceros=None,
    aereo_puertas=None,
    alerta=None, alertas_atributos=None,
) -> list[Recomendacion]:
    """Genera las recomendaciones para el conjunto del Marco de Jerez.

    `alerta` y `alertas_atributos`: salida del motor de alertas para el Marco (opcional).
    """
    recs: list[Recomendacion] = _recs_alertas("Marco de Jerez", alerta, alertas_atributos)
    FOCO = "Marco de Jerez"

    def _vacio(df):
        return df is None or (hasattr(df, "empty") and df.empty)

    # --- 0. Bodegas que no responden a ninguna reseña (Clientes) ---
    if not _vacio(respuestas) and "% contestadas" in respuestas.columns:
        mudas = respuestas[respuestas["% contestadas"] == 0]
        criticas = int(mudas["Críticas (1-2★)"].sum()) if not mudas.empty else 0
        if len(mudas) >= 3 and criticas >= 50:
            peor = mudas.sort_values("Críticas (1-2★)", ascending=False).iloc[0]
            recs.append(Recomendacion(
                prioridad="alta", inteligencia="Clientes",
                titulo="Plan de respuesta a reseñas en las bodegas del Marco",
                diagnostico=(f"**{len(mudas)} de {len(respuestas)} bodegas no responden a "
                             f"ninguna reseña**, acumulando **{criticas} críticas de 1-2★ sin una "
                             f"sola respuesta**. La más expuesta: **{peor['Bodega']}** "
                             f"({int(peor['Críticas (1-2★)'])} críticas sin contestar)."),
                accion=("Formar a las bodegas en gestión de reputación online. La respuesta "
                        "**no tiene coste** y es visible para quien consulta las reseñas antes "
                        "de decidir su visita: es la actuación de reputación de **menor coste y "
                        "mayor visibilidad** del destino."),
                fuente="Reseñas de Google",
                senales=[f"{len(mudas)} bodegas sin ninguna respuesta y {criticas} críticas "
                         f"sin contestar (reseñas de Google)"],
                supuestos=["que responder mejora la percepción de quien lee las reseñas "
                           "(lo sostiene la literatura, no un dato del Marco)"]))

    # --- 1. RETIRADA: «Ampliar y diversificar la oferta» ---
    #
    # Esta regla se disparaba cuando el Marco quedaba peor situado en el ranking de OFERTA
    # que en el de VISITANTES, y concluía que «la oferta no acompaña a la demanda».
    # Se retira el 28/10/2026 porque el dato no la sostiene, por dos motivos independientes:
    #
    #   1) Los dos rankings NO son comparables: el de oferta se calcula sobre las 37 rutas
    #      con dato de servicios y el de visitantes sobre las 6 que publican visitantes.
    #      «1.º en visitantes» y «7.º en oferta» miden universos distintos.
    #   2) Aun comparando bien, la conclusión se invierte: con 111 servicios el Marco está
    #      en el percentil 81 de oferta (mediana de las rutas: 67). Solo 6 de 37 lo superan.
    #
    # Y la inferencia de fondo —más oferta alrededor ⇒ más ingreso por visita— tampoco se
    # sostiene en las tres rutas que publican los tres datos: Rioja Alta tiene una oferta
    # casi idéntica (112 servicios) e ingresa 70,0 € por visita frente a los 40,4 € del
    # Marco, mientras que Penedès, con 250 servicios, se queda en 52,0 €. La correlación
    # entre servicios e ingreso por visita es −0,12.
    #
    # Diversificar la oferta puede seguir siendo una buena política por estancia media,
    # pernoctaciones o desestacionalización, pero ACEVIN solo publica esos indicadores a
    # nivel NACIONAL, no por ruta: no hay dato del Marco que sostenga la recomendación.
    # Principio de la casa: una regla se dispara solo si el dato la sostiene.
    # La evidencia útil (la oferta no explica la brecha) pasa a «Elevar el ingreso por
    # visitante», que es donde sí dice algo.

    # --- 2. Brecha de monetización (Económica) ---
    if not _vacio(acevin_ingresos) and not _vacio(acevin):
        ing = acevin_ingresos[acevin_ingresos["ruta"] != "TOTAL Rutas del Vino de España"].copy()
        anio_i = int(acevin_ingresos["anio"].max())
        vis = acevin[acevin["anio"] == anio_i].set_index("ruta")["visitantes"]
        ing["visitantes"] = ing["ruta"].map(vis)
        ing = ing.dropna(subset=["visitantes"])
        if not ing.empty:
            ing["eur_vis"] = ing["ingresos_eur"] / ing["visitantes"]
            foco = ing[ing["ruta"] == FOCO]
            mejor = ing.sort_values("eur_vis", ascending=False).iloc[0]
            if not foco.empty and mejor["ruta"] != FOCO:
                brecha = mejor["eur_vis"] - foco["eur_vis"].iloc[0]
                # La oferta de alrededor NO explica esa brecha, y conviene decirlo aquí:
                # si el líder tiene una oferta equivalente a la nuestra, el margen está
                # dentro de la visita, no en el número de servicios del destino.
                comparativa = ""
                senales = [f"{brecha:.1f} € menos por visitante que {mejor['ruta']} "
                           f"(ACEVIN {anio_i}, {len(ing)} rutas con ingresos y visitantes)"]
                if not _vacio(acevin_oferta) and "servicios" in acevin_oferta.columns:
                    serv = acevin_oferta.set_index("ruta")["servicios"]
                    if FOCO in serv.index and mejor["ruta"] in serv.index:
                        s_foco, s_mejor = int(serv[FOCO]), int(serv[mejor["ruta"]])
                        if abs(s_foco - s_mejor) <= max(10, 0.15 * s_mejor):
                            comparativa = (f" Y el tamaño de la oferta no lo explica: "
                                           f"{mejor['ruta']} tiene **{s_mejor} servicios** y el "
                                           f"Marco **{s_foco}**, prácticamente los mismos. "
                                           f"**La evidencia apunta a lo que ocurre dentro de "
                                           f"la visita.**")
                            senales.append(f"oferta equivalente: {s_foco} servicios frente a "
                                           f"{s_mejor} (ACEVIN)")
                if brecha > 10:
                    recs.append(Recomendacion(
                        prioridad="alta", inteligencia="Económica",
                        titulo="Elevar el ingreso por visitante",
                        diagnostico=(f"El Marco ingresa **{foco['eur_vis'].iloc[0]:.1f} € por "
                                     f"visitante**, frente a los **{mejor['eur_vis']:.1f} €** de "
                                     f"{mejor['ruta']}: **{brecha:.1f} € menos por cada visita**. "
                                     f"Lidera en volumen, pero monetiza peor.{comparativa} "
                                     f"Ojo: solo {len(ing)} rutas publican ingresos y "
                                     f"visitantes, así que la comparación es limitada."),
                        accion=("Revisar el precio de la visita, "
                                "impulsar la venta en tienda y crear **experiencias premium** "
                                "(catas verticales, maridajes, visitas privadas)."),
                        fuente=f"ACEVIN {anio_i}",
                        senales=senales,
                        supuestos=["que la brecha se debe al precio de la visita y a la venta "
                                   "en tienda: no hay dato del Marco que lo separe"],
                        # Solo publican ingresos y visitantes unas pocas rutas: con tan pocos
                        # casos, dos señales no bastan para hablar de evidencia fuerte.
                        evidencia="moderada"))

    # --- 3. Déficit de captación digital (Mercado) ---
    if not _vacio(trends) and not _vacio(acevin):
        tcols = [c for c in trends.columns if c != "fecha"]
        if tcols:
            medias = trends[tcols].mean().sort_values(ascending=False)
            lider = medias.index[0]
            ult = int(acevin["anio"].max())
            rank = (acevin[acevin["anio"] == ult]
                    .sort_values("visitantes", ascending=False).reset_index(drop=True))
            es_lider_visitas = (not rank.empty and rank.iloc[0]["ruta"] == FOCO)
            if es_lider_visitas and "Jerez" not in lider:
                recs.append(Recomendacion(
                    prioridad="alta", inteligencia="Mercado",
                    titulo="Invertir en captación y posicionamiento digital",
                    diagnostico=(f"El Marco es **1º de España en visitantes reales**, pero **no "
                                 f"lidera el interés de búsqueda en Google desde España**: por "
                                 f"delante está *{lider.replace('bodegas ', '')}*. Apunta a menos "
                                 f"visibilidad digital que su competencia en el mercado "
                                 f"nacional; la demanda internacional, que busca «sherry», no "
                                 f"está medida aquí."),
                    accion=("Reforzar SEO y contenidos del destino, campañas de búsqueda pagada "
                            "en los mercados emisores y presencia en plataformas de reserva. "
                            "El margen de crecimiento estaría en la fase de *descubrimiento*."),
                    fuente="Google Trends + ACEVIN",
                    senales=[f"interés de búsqueda desde España por debajo de "
                             f"{lider.replace('bodegas ', '')} (Google Trends)"],
                    supuestos=["que los términos de búsqueda elegidos («bodegas Jerez», "
                               "«bodegas Rioja»…) representan el interés por cada ruta",
                               "que lo que pasa en España vale para los mercados "
                               "internacionales"]))

    # --- 3-ter. Cruceristas: mercado cautivo a 40 minutos (Mercado) ---
    if not _vacio(cruceros) and not _vacio(acevin):
        anios_ok = cruceros.groupby("AÑO")["MES"].nunique()
        # Último año COMPLETO de cruceros que además exista en ACEVIN (van desacompasados).
        completos = {int(a) for a in anios_ok[anios_ok >= 12].index}
        comunes = completos & {int(a) for a in acevin["anio"].unique()}
        if comunes:
            anio_c = max(comunes)
            n_cru = int(cruceros[cruceros["AÑO"] == anio_c]["PASAJEROS_CRUCERO"].sum())
            v = acevin[(acevin["anio"] == anio_c) & (acevin["ruta"] == FOCO)]
            if not v.empty and n_cru > int(v["visitantes"].iloc[0]):
                n_bod = int(v["visitantes"].iloc[0])
                # Si hay un año de cruceros más reciente que ACEVIN, se dice cómo ha ido
                # (evaluación del 11/12/2026: en 2025 bajaron un 10 % y no se mencionaba).
                anio_u = max(completos)
                ultimo = ""
                if anio_u > anio_c and n_cru:
                    n_u = int(cruceros[cruceros["AÑO"] == anio_u]["PASAJEROS_CRUCERO"].sum())
                    var = f"{(n_u / n_cru - 1) * 100:+.1f}".replace(".", ",")
                    ultimo = (f" En {anio_u} fueron " + f"{n_u:,}".replace(",", ".") +
                              f" ({var} %).")
                recs.append(Recomendacion(
                    prioridad="media", inteligencia="Mercado",
                    titulo="Explorar el crucerista como cliente de otoño",
                    diagnostico=(f"En {anio_c} desembarcaron **{n_cru:,}".replace(",", ".") +
                                 f" cruceristas** en la Bahía de Cádiz, **más que los "
                                 f"{n_bod:,}".replace(",", ".") +
                                 f" visitantes que recibieron TODAS las bodegas del Marco "
                                 f"juntas**." + ultimo + " Y su temporada alta es "
                                 f"**octubre-noviembre**, justo cuando el enoturismo cae."),
                    accion=("Diseñar **excursiones de medio día** empaquetadas con las navieras "
                            "y las agencias receptivas del puerto (visita + cata, 4-5 horas). "
                            "Atiende simultáneamente dos objetivos: **captar demanda nueva** y **reducir "
                            "la estacionalidad**."),
                    fuente="Dataestur — tráfico portuario + ACEVIN",
                    senales=[f"{n_cru:,}".replace(",", ".") + f" cruceristas en {anio_c}, más "
                             f"que los visitantes de todas las bodegas (Dataestur + ACEVIN)"],
                    supuestos=["que una parte de los cruceristas contrataría una excursión "
                               "enoturística: no hay dato de esa conversión"],
                    # Sin dato de conversión, comparar cruceristas con visitantes de bodega es
                    # una relación plausible, no medida (evaluación del 11/12/2026): la mayoría
                    # hace Cádiz o Sevilla en el día.
                    evidencia="hipotesis"))

    # --- 3-bis. Demanda aérea sin vuelo directo a Jerez (Mercado) ---
    # Rehecha el 11/12/2026 (evaluación como gestor): antes proponía negociar rutas directas a
    # Jerez desde EE. UU. o Italia, que no es realista. El visitante internacional entra sobre
    # todo por Sevilla y Málaga; si su país vuela allí, lo que falta es el trayecto final.
    if not _vacio(aereo_mercados) and not _vacio(aereo_capacidad):
        mer = aereo_mercados[aereo_mercados["pais"] != "Total"].copy()
        asientos = (aereo_capacidad[aereo_capacidad["PAIS_ORIGEN"] != "Total"]
                    .groupby("PAIS_ORIGEN")["ASIENTOS"].sum())
        mer["asientos"] = mer["pais"].map(asientos).fillna(0)
        sin_vuelo = (mer[(mer["asientos"] == 0) & (mer["busquedas"] >= 100_000)]
                     .sort_values("busquedas", ascending=False))
        if not sin_vuelo.empty:
            total_b = int(sin_vuelo["busquedas"].sum())
            m = lambda n: f"{int(n):,}".replace(",", ".")  # noqa: E731
            con_puerta = []
            if not _vacio(aereo_puertas):
                pu = (aereo_puertas[aereo_puertas["PAIS_ORIGEN"] != "Total"]
                      .groupby("PAIS_ORIGEN")["ASIENTOS"].sum())
                con_puerta = [p_ for p_ in sin_vuelo["pais"] if pu.get(p_, 0) > 0]
            paises = ", ".join(sin_vuelo.head(4)["pais"].tolist())
            senales = [f"{m(total_b)} búsquedas de vuelo a Jerez desde países sin asiento "
                       f"directo a Jerez (Dataestur)"]
            if con_puerta:
                senales.append(f"{len(con_puerta)} de {len(sin_vuelo)} de esos países tienen "
                               f"vuelo directo a Sevilla o Málaga (Dataestur)")
                recs.append(Recomendacion(
                    prioridad="media", inteligencia="Mercado",
                    titulo="Atraer desde Sevilla y Málaga la demanda que no vuela a Jerez",
                    diagnostico=(f"**{m(total_b)} búsquedas de vuelo a Jerez** proceden de "
                                 f"países sin asiento directo a este aeropuerto ({paises}). "
                                 f"Pero **{len(con_puerta)} de {len(sin_vuelo)} sí vuelan a "
                                 f"Sevilla o Málaga**: la demanda existe y el avión también; lo "
                                 f"que falta es el trayecto final hasta el Marco."),
                    accion=("Promocionar el Marco en esos mercados como escapada desde Sevilla y "
                            "Málaga, con el trayecto explicado (tren desde Sevilla, en torno a "
                            "una hora) y acuerdos de traslado con receptivos. Una ruta directa a "
                            "Jerez solo tendría sentido para un mercado con mucha demanda y sin "
                            "otra puerta de entrada."),
                    fuente="Dataestur — conectividad aérea de Jerez, Sevilla y Málaga",
                    senales=senales,
                    supuestos=["que quien busca vuelo a Jerez aceptaría llegar por Sevilla o "
                               "Málaga si conoce el trayecto"],
                    evidencia="moderada"))
            else:
                recs.append(Recomendacion(
                    prioridad="media", inteligencia="Mercado",
                    titulo="Demanda de vuelo a Jerez sin conexión directa",
                    diagnostico=(f"**{m(total_b)} búsquedas de vuelo a Jerez** proceden de "
                                 f"países sin asiento directo ({paises})."),
                    accion=("Comprobar si esos mercados llegan por Sevilla o Málaga antes de "
                            "plantear una ruta nueva."),
                    fuente="Dataestur — conectividad aérea",
                    senales=senales,
                    supuestos=["que una parte de esas búsquedas se convertiría en viajes"]))

    # --- 4. Accesibilidad sensorial inexistente (Tecnológica) ---
    if not _vacio(accesibilidad):
        acc = accesibilidad[accesibilidad["web_ok"] == True]  # noqa: E712
        if not acc.empty and "menciona_apoyo_sensorial" in acc.columns:
            n_sen = int(acc["menciona_apoyo_sensorial"].sum())
            if n_sen == 0:
                recs.append(Recomendacion(
                    prioridad="alta", inteligencia="Tecnológica",
                    titulo="Plan de accesibilidad sensorial del destino",
                    diagnostico=(f"**Ninguna** de las {len(acc)} bodegas auditadas menciona "
                                 f"audioguías, braille, lengua de signos ni material accesible "
                                 f"para personas con discapacidad visual o auditiva. Es "
                                 f"una carencia generalizada del destino."),
                    accion=("Impulsar un plan conjunto de accesibilidad sensorial (audioguías, "
                            "signoguías, material en braille) y certificarlo. Además de la "
                            "inclusión, es un **factor de diferenciación** frente a otras rutas."),
                    fuente="Auditoría de accesibilidad web",
                    senales=[f"0 de {len(acc)} webs mencionan apoyo sensorial (auditoría)"],
                    supuestos=["que lo que la web no comunica tampoco se ofrece en la visita: "
                               "la auditoría mide la web, no la bodega"]))

        # Zoom bloqueado: barrera grave y de arreglo trivial
        if not acc.empty and "zoom_permitido" in acc.columns:
            sin_zoom = int((~acc["zoom_permitido"].astype(bool)).sum())
            if sin_zoom / len(acc) > 0.2:
                recs.append(Recomendacion(
                    prioridad="media", inteligencia="Tecnológica",
                    titulo="Desbloquear el zoom en las webs de las bodegas",
                    diagnostico=(f"**{sin_zoom} de {len(acc)} webs "
                                 f"({sin_zoom / len(acc) * 100:.0f}%) impiden ampliar la página** "
                                 f"(`user-scalable=no`). Excluye directamente a personas con baja "
                                 f"visión."),
                    accion=("Es una corrección **de una sola línea de código**. Comunicar a las "
                            "bodegas afectadas: quitar `user-scalable=no` y `maximum-scale=1` "
                            "de la etiqueta *viewport*."),
                    fuente="Auditoría de accesibilidad web",
                    senales=[f"{sin_zoom} de {len(acc)} webs bloquean el zoom (comprobación "
                             f"directa del código)"]))

    # --- 5. Transporte público infrautilizado (Sostenibilidad) ---
    if not _vacio(transporte) and not _vacio(acevin_demanda):
        coche = acevin_demanda[
            acevin_demanda["indicador"] == "Llegan en vehículo propio o alquilado"]
        n_ok = int(transporte["accesible_transporte_publico"].sum())
        pct_ok = n_ok / len(transporte) * 100
        if not coche.empty and pct_ok >= 75 and coche["valor"].iloc[0] >= 60:
            recs.append(Recomendacion(
                prioridad="media", inteligencia="Sostenibilidad",
                titulo="Promocionar el transporte público que ya existe",
                diagnostico=(f"El **{pct_ok:.0f}% de las bodegas es accesible en transporte "
                             f"público**, pero el **{coche['valor'].iloc[0]:.0f}% de los "
                             f"enoturistas españoles llega en coche** (dato nacional). La "
                             f"infraestructura no parece ser el freno; que lo sean la "
                             f"**información y el hábito** es una hipótesis por contrastar."),
                accion=("Publicar cómo llegar en tren/autobús en cada ficha de bodega, crear "
                        "paquetes combinados transporte+visita y señalizar las paradas. "
                        "Reduce la huella sin necesidad de inversión en infraestructura."),
                fuente="OpenStreetMap + ACEVIN",
                senales=[f"{pct_ok:.0f}% de las bodegas accesibles en transporte público "
                         f"(OpenStreetMap)"],
                supuestos=["que el reparto modal del Marco se parece al nacional de ACEVIN",
                           "que el freno es la falta de información y no otro motivo"],
                # El dato de llegada en coche es nacional, no del Marco: la explicación
                # (información y hábito) no tiene ninguna señal propia.
                evidencia="hipotesis"))

    # --- 6. Atributo del destino que empeora (Clientes) ---
    if not _vacio(resumen_dipa):
        col_tend = "Tendencia" if "Tendencia" in resumen_dipa.columns else None
        if col_tend:
            empeora = resumen_dipa[resumen_dipa[col_tend] == "Empeora"]
            # Si el atributo ya es «punto débil» (regla 7), esa tarjeta incluye que empeora:
            # no se repite aquí (evaluación del 11/12/2026: salía tres veces).
            if not _vacio(tabla_ipa) and {"atributo", "desempeno"} <= set(tabla_ipa.columns):
                _media = tabla_ipa["desempeno"].mean()
                _debiles = set(tabla_ipa.loc[tabla_ipa["desempeno"] < _media - 0.5,
                                             "atributo"])
                empeora = empeora[~empeora["Atributo"].isin(_debiles)]
            for _, r in empeora.iterrows():
                var = r.get("Variación", 0)
                recs.append(Recomendacion(
                    prioridad="alta", inteligencia="Clientes",
                    titulo=f"Frenar el deterioro de «{r['Atributo']}»",
                    diagnostico=(f"El **sentimiento** hacia **{r['Atributo']}** **empeora** con el "
                                 f"tiempo (variación {var:+.2f} puntos entre el primer y el último "
                                 f"periodo). La tendencia apunta a un problema persistente, "
                                 f"no a un mal año."),
                    accion=_accion_atributo(r["Atributo"]),
                    fuente="Análisis DIPA (evolución del sentimiento por atributo)",
                    senales=[f"el sentimiento hacia {r['Atributo']} empeora ({var:+.2f}) (DIPA)"],
                    supuestos=["que la acción propuesta actúa sobre el motivo del deterioro: "
                               "conviene leer las reseñas negativas antes"]))

    # --- 7. Atributo con desempeño crítico (Clientes) ---
    # Complementa al IPA: el cuadrante usa el nº de menciones como "importancia", lo que
    # infravalora atributos de los que el visitante solo habla cuando FALLAN (típicamente,
    # la organización y la reserva). Aquí se mira el desempeño en términos absolutos.
    if not _vacio(tabla_ipa) and {"atributo", "desempeno"} <= set(tabla_ipa.columns):
        media = tabla_ipa["desempeno"].mean()
        criticos = tabla_ipa[tabla_ipa["desempeno"] < media - 0.5]
        empeoran = set()
        if not _vacio(resumen_dipa) and {"Tendencia", "Atributo"} <= set(resumen_dipa.columns):
            empeoran = set(resumen_dipa.loc[resumen_dipa["Tendencia"] == "Empeora", "Atributo"])
        for _, r in criticos.sort_values("desempeno").iterrows():
            nota = ""
            senales = [f"desempeño {r['desempeno']:.2f}/5, más de medio punto por debajo de "
                       f"la media ({_menciones(r)} menciones)"]
            if _por_impacto(r) and "Concéntrese" in str(r.get("cuadrante", "")):
                senales.append("impacto alto en la nota global (PRCA)")
            if r["atributo"] in empeoran:
                senales.append("empeora con el tiempo (DIPA)")
            if _por_impacto(r) and "Concéntrese" in str(r.get("cuadrante", "")):
                nota = (" La importancia por **impacto** (PRCA) lo sitúa en *«Concéntrese aquí»*: "
                        "aunque se mencione poco, **cuando el visitante habla de ello suele ser "
                        "porque ha fallado, y eso arrastra la nota de toda la visita**.")
                if str(r.get("perfil", "")) == "Higiénico":
                    nota += (" Es además un atributo **higiénico**: corregirlo **evita quejas**, "
                             "pero por sí solo no eleva la valoración ni aporta diferenciación.")
            elif "cuadrante" in tabla_ipa.columns and "Baja prioridad" in str(r.get("cuadrante", "")):
                nota = (" ⚠️ El IPA por frecuencia lo sitúa en *«Baja prioridad»* porque se "
                        "menciona poco, pero esa lectura resulta incompleta: **de la organización y "
                        "la reserva el visitante solo habla cuando falla**. El nº de menciones "
                        "infravalora su importancia real.")
            recs.append(Recomendacion(
                prioridad="alta", inteligencia="Clientes",
                titulo=f"Punto débil del destino: «{r['atributo']}»",
                diagnostico=(f"Es de los atributos **peor valorados** del Marco: "
                             f"**{r['desempeno']:.2f}/5**, frente a una media de {media:.2f} en el "
                             f"resto ({_menciones(r)} menciones).{nota}"),
                accion=_accion_atributo(r["atributo"]),
                fuente="Sentimiento por atributo + importancia por impacto (PRCA)",
                senales=senales,
                supuestos=["que la acción propuesta actúa sobre el motivo del bajo desempeño: "
                           "conviene leer las reseñas negativas antes"]))

    # --- 7-bis. El análisis es sordo al visitante extranjero (Clientes / metodológica) ---
    if not _vacio(anotadas) and "segmento_idioma" in getattr(anotadas, "columns", []):
        INTL = "Internacional (no hispanohablante)"
        intl = anotadas[anotadas["segmento_idioma"] == INTL]
        if len(intl) >= 100:
            ciego = (intl["atributos"].map(len) == 0).mean() * 100
            # El léxico ya es multilingüe; esta regla queda como vigilancia de la cobertura.
            if ciego >= 20:
                recs.append(Recomendacion(
                    prioridad="alta", inteligencia="Clientes",
                    titulo="Ampliar el léxico de atributos a más idiomas",
                    diagnostico=(f"**El {ciego:.0f}% de las {len(intl)} reseñas internacionales "
                                 f"no aporta ningún atributo**: el léxico no cubre bien sus "
                                 f"idiomas. El IPA se estaría construyendo sobre todo con la voz "
                                 f"del visitante hispanohablante."),
                    accion=("Ampliar el léxico de atributos a los idiomas que faltan. "
                            "Mientras la cobertura sea desigual, comparar la importancia entre "
                            "idiomas produce artefactos, no preferencias reales."),
                    fuente="Detección de idioma sobre las reseñas",
                    senales=[f"{ciego:.0f}% de las reseñas internacionales sin ningún atributo "
                             f"detectado"]))

    # --- 7-ter. Palanca de diferenciación: atributo DELEITADOR (Clientes) ---
    # La cara positiva del perfil higiene↔deleite: no solo dónde falla el destino, sino dónde
    # PUEDE destacar. Un deleitador crea satisfacción de verdad; conviene apoyarse en él.
    if not _vacio(tabla_ipa) and "perfil" in getattr(tabla_ipa, "columns", []):
        delei = tabla_ipa[tabla_ipa["perfil"] == "Deleitador"]
        if not delei.empty:
            r = delei.sort_values("desempeno", ascending=False).iloc[0]
            recs.append(Recomendacion(
                prioridad="media", inteligencia="Clientes",
                titulo=f"Palanca de diferenciación: «{r['atributo']}»",
                diagnostico=(f"**{r['atributo']}** es un atributo **deleitador**: cuando funciona bien "
                             f"**eleva la satisfacción**, no solo evita quejas. Hoy "
                             f"puntúa **{r['desempeno']:.2f}/5**. Es donde el Marco puede destacar "
                             f"frente a otras rutas, más que en los atributos que se dan por supuestos."),
                accion=(_accion_atributo(r["atributo"]) + " Y **comunicarlo en la promoción** del "
                        "destino: es un motivo de visita, no un simple 'está bien'."),
                fuente="Perfil higiene↔deleite (PRCA)",
                senales=[f"perfil deleitador de {r['atributo']} (PRCA)"],
                supuestos=["que comunicarlo atrae visitantes, además de satisfacer a los "
                           "que ya vienen"]))

    # --- 8. Reserva online insuficiente (Tecnológica) ---
    if not _vacio(auditoria):
        aud = auditoria[auditoria["web_ok"] == True]  # noqa: E712
        if not aud.empty and "reserva_online" in aud.columns:
            pct_res = aud["reserva_online"].mean() * 100
            if pct_res < 80:
                recs.append(Recomendacion(
                    prioridad="media", inteligencia="Tecnológica",
                    titulo="Extender la reserva online a todas las bodegas",
                    diagnostico=(f"Solo el **{pct_res:.0f}%** de las webs auditadas ofrece "
                                 f"reserva online, cuando el **63% de los enoturistas españoles "
                                 f"reserva por internet** (ACEVIN). Es probable que se esté "
                                 f"perdiendo demanda en el canal donde el visitante decide."),
                    accion=("Acompañar a las bodegas sin reserva online a incorporar un motor "
                            "de reservas (propio o vía plataforma)."),
                    fuente="Auditoría web + ACEVIN",
                    senales=[f"{pct_res:.0f}% de las webs con reserva online (auditoría)"],
                    supuestos=["que el visitante del Marco reserva por internet como la media "
                               "nacional de ACEVIN",
                               "que la falta de reserva online hace perder visitas: no está "
                               "medido"]))

    return ordenar(recs)


# --------------------------------------------------------------------------- #
# Recomendaciones para una BODEGA
# --------------------------------------------------------------------------- #
def recomendaciones_bodega(
    nombre: str, ipa=None, ipca=None, dipca=None, fila_auditoria=None,
    fila_accesibilidad=None, fila_sostenibilidad=None, fila_transporte=None,
    rating=None, rating_marco=None, tasa_respuesta=None,
    alerta=None, alertas_atributos=None,
) -> list[Recomendacion]:
    """Genera las recomendaciones para una bodega concreta.

    `alerta` y `alertas_atributos`: salida del motor de alertas para esta bodega (opcional).
    """
    recs: list[Recomendacion] = _recs_alertas(nombre, alerta, alertas_atributos)

    def _vacio(x):
        return x is None or (hasattr(x, "empty") and x.empty)

    # --- 0. Gestión de la reputación: ¿contesta a sus visitantes? ---
    # Es la acción más barata que existe: no cuesta dinero y la lee el futuro visitante.
    if tasa_respuesta:
        pct = tasa_respuesta.get("pct_total", 0)
        n_neg = tasa_respuesta.get("n_negativas", 0)
        if pct == 0 and n_neg >= 5:
            recs.append(Recomendacion(
                prioridad="alta", inteligencia="Clientes",
                titulo="Empezar a responder las reseñas (hoy no se responde ninguna)",
                diagnostico=(f"La bodega **no ha respondido a ninguna reseña**, ni siquiera a "
                             f"las **{n_neg} críticas de 1-2 estrellas**, que permanecen sin "
                             f"réplica ante quien las consulte."),
                accion=("La respuesta **no tiene coste** y es visible para quien está decidiendo "
                        "su visita. Contestar las críticas de forma cordial —reconocer, explicar "
                        "e invitar a regresar— mejora la percepción incluso de quien no escribió "
                        "la reseña."),
                fuente="Reseñas de Google",
                senales=[f"0 respuestas y {n_neg} críticas de 1-2★ sin contestar"],
                supuestos=["que responder mejora la percepción de quien lee las reseñas "
                           "(lo sostiene la literatura, no un dato de la bodega)"]))
        elif pct < 15 and n_neg >= 10:
            recs.append(Recomendacion(
                prioridad="media", inteligencia="Clientes",
                titulo="Aumentar la respuesta a las reseñas",
                diagnostico=(f"Solo se responde al **{pct:.0f}%** de las reseñas, con "
                             f"{n_neg} críticas de 1-2★ acumuladas."),
                accion="Priorizar la respuesta a las críticas: son las que más se leen.",
                fuente="Reseñas de Google",
                senales=[f"{pct:.0f}% de reseñas respondidas y {n_neg} críticas de 1-2★"],
                supuestos=["que responder mejora la percepción de quien lee las reseñas"]))

    # --- 1. PUNTOS DÉBILES CONSOLIDADOS por atributo (IPA + IPCA + DIPCA en UNA tarjeta) ---
    # Antes cada modelo generaba su propia recomendación, así que un mismo atributo débil aparecía
    # hasta 3 veces (peor nota, por detrás del Marco, y empeorando). Aquí se tejen en una sola,
    # que es más clara y con más fuerza para el bodeguero.
    señales: dict[str, dict] = {}
    if not _vacio(ipa) and "cuadrante" in ipa.columns:
        for _, r in ipa[ipa["cuadrante"].str.contains("Concéntrese", case=False, na=False)].iterrows():
            señales.setdefault(r["atributo"], {})["ipa"] = r
    if not _vacio(ipca) and "cuadrante" in ipca.columns:
        for _, r in ipca[ipca["cuadrante"].str.contains("por detrás", case=False, na=False)].iterrows():
            señales.setdefault(r["atributo"], {})["ipca"] = r
    if not _vacio(dipca) and "tendencia" in dipca.columns:
        for _, r in dipca[dipca["tendencia"].str.contains("Pierde", case=False, na=False)].iterrows():
            señales.setdefault(r["atributo"], {})["dipca"] = r

    # Atributos cuya ÚNICA señal es el DIPCA («pierde terreno»): se agrupan en una sola
    # recomendación de prioridad baja (evaluación del 11/12/2026). Antes salía una tarjeta por
    # atributo, con la misma acción genérica, y en una bodega que mejora en los últimos 12
    # meses (Lustau) contradecían el aviso de «Qué ha cambiado»: el DIPCA parte la historia
    # por la mediana (mediados de 2024) y diluye lo más reciente.
    solo_dipca = {a: s_["dipca"] for a, s_ in señales.items() if set(s_) == {"dipca"}}
    for a in solo_dipca:
        señales.pop(a)
    if solo_dipca:
        orden = sorted(solo_dipca.items(),
                       key=lambda kv: kv[1]["brecha_final"] - kv[1]["brecha_inicial"])
        lista = "; ".join(f"«{a}» (brecha de {r['brecha_inicial']:+.2f} a "
                          f"{r['brecha_final']:+.2f})".replace(".", ",")
                          for a, r in orden)
        mejora = bool(alerta) and alerta.get("estado") == "oportunidad"
        diag = (f"Frente al resto del Marco, la bodega ha perdido algo de ventaja desde "
                f"mediados del periodo analizado en: {lista}.")
        if mejora:
            diag += (" **En los últimos 12 meses, en cambio, su valoración mejora** (ver «Qué "
                     "ha cambiado»): esta comparación abarca varios años y puede no recoger aún "
                     "esa mejora.")
        recs.append(Recomendacion(
            prioridad="baja", inteligencia="Competidores",
            titulo=("Vigilar la posición frente al Marco" if len(solo_dipca) > 1 else
                    f"Vigilar la posición frente al Marco en «{orden[0][0]}»"),
            diagnostico=diag,
            accion=("Leer las reseñas recientes de esos aspectos antes de actuar: la "
                    "diferencia con el Marco es pequeña y puede ser pasajera."),
            fuente="Reseñas de la bodega (DIPCA)",
            senales=["pierde terreno frente al Marco con el tiempo (DIPCA)"],
            supuestos=["que la diferencia refleja un cambio real y no la variación propia de "
                       "pocas reseñas por periodo"]))

    for atr, sig in señales.items():
        ipa_r, ipca_r, dipca_r = sig.get("ipa"), sig.get("ipca"), sig.get("dipca")
        partes = []
        if ipa_r is not None:
            partes.append(f"**Tiene un impacto alto en la satisfacción** del visitante y su desempeño "
                          f"actual es **{ipa_r['desempeno']:.2f}/5**, uno de los más bajos de la bodega "
                          f"({_menciones(ipa_r)} menciones).")
            perfil = str(ipa_r.get("perfil", ""))
            if perfil == "Higiénico":
                partes.append("Es *higiénico*: corregirlo evita quejas, aunque por sí solo no "
                              "aporte diferenciación.")
            elif perfil == "Deleitador":
                partes.append("Es *deleitador*: mejorarlo **eleva la satisfacción**, no "
                              "solo evita quejas.")
        if ipca_r is not None:
            partes.append(f"Va **por detrás del resto del Marco** ({ipca_r['Esta bodega']:.2f} "
                          f"frente a {ipca_r['Media del Marco']:.2f}, brecha {ipca_r['brecha']:+.2f}).")
        if dipca_r is not None:
            pre = "Y **pierde terreno**" if partes else "**Pierde terreno**"
            partes.append(f"{pre} frente al resto del Marco con el tiempo (la brecha va de "
                          f"{dipca_r['brecha_inicial']:+.2f} a {dipca_r['brecha_final']:+.2f}).")

        es_alta = ipa_r is not None or (ipca_r is not None and dipca_r is not None)
        titulo = (f"Prioridad de mejora: «{atr}»" if ipa_r is not None else
                  f"Por detrás del Marco en «{atr}»" if ipca_r is not None else
                  f"Pierde terreno en «{atr}»")
        modelos = " · ".join(n for n, k in [("IPA", "ipa"), ("IPCA", "ipca"), ("DIPCA", "dipca")]
                             if k in sig)
        # Es el caso que el seminario llama «varias señales coherentes»: cada modelo que
        # coincide en señalar el atributo es una señal (desempeño propio, comparación con el
        # Marco, evolución en el tiempo).
        senales = []
        if ipa_r is not None:
            senales.append(f"desempeño bajo con impacto alto ({ipa_r['desempeno']:.2f}/5, IPA)")
        if ipca_r is not None:
            senales.append(f"por detrás del Marco (brecha {ipca_r['brecha']:+.2f}, IPCA)")
        if dipca_r is not None:
            senales.append("pierde terreno frente al Marco con el tiempo (DIPCA)")
        recs.append(Recomendacion(
            prioridad="alta" if es_alta else "media",
            inteligencia="Clientes" if ipa_r is not None else "Competidores",
            titulo=titulo,
            diagnostico=" ".join(partes),
            accion=_accion_atributo(atr),
            fuente=f"Reseñas de la bodega ({modelos})",
            senales=senales,
            supuestos=["que la acción propuesta actúa sobre el motivo: conviene leer las "
                       "reseñas negativas de este atributo antes de actuar"]))

    # --- 1-bis. Palanca de diferenciación: atributo DELEITADOR (que no sea ya un problema) ---
    if not _vacio(ipa) and "perfil" in getattr(ipa, "columns", []):
        # Ni los atributos con problema ni los que pierden terreno (agrupados arriba): no
        # puede proponerse como palanca lo que otra tarjeta dice que empeora.
        con_aviso = set(señales) | set(solo_dipca)
        delei = ipa[(ipa["perfil"] == "Deleitador") & (~ipa["atributo"].isin(con_aviso))]
        if not delei.empty:
            r = delei.sort_values("desempeno", ascending=False).iloc[0]
            recs.append(Recomendacion(
                prioridad="media", inteligencia="Clientes",
                titulo=f"Dónde puede destacar: «{r['atributo']}»",
                diagnostico=(f"**{r['atributo']}** es un **deleitador** para los visitantes de "
                             f"esta bodega (genera satisfacción, no solo evita quejas) y hoy puntúa "
                             f"**{r['desempeno']:.2f}/5**. Es su palanca para diferenciarse."),
                accion=(_accion_atributo(r["atributo"]) + " Y usarlo como gancho en la web y en "
                        "la comunicación de la bodega."),
                fuente="Perfil higiene↔deleite (PRCA)",
                senales=[f"perfil deleitador de {r['atributo']} (PRCA)"],
                supuestos=["que comunicarlo atrae visitantes, además de satisfacer a los "
                           "que ya vienen"]))

    # --- 4. Reputación por debajo de la media del Marco ---
    if rating is not None and rating_marco is not None and rating < rating_marco - 0.15:
        recs.append(Recomendacion(
            prioridad="media", inteligencia="Competidores",
            titulo="Reputación por debajo de la media del Marco",
            diagnostico=(f"Nota media **{rating:.2f}** frente a **{rating_marco:.2f}** del "
                         f"conjunto del Marco."),
            accion=("Responder a las reseñas negativas e invitar a los visitantes satisfechos "
                    "a valorar. La nota en Google pesa en la elección del enoturista."),
            fuente="Censo de reseñas de Google",
            senales=[f"nota {rating:.2f} frente a {rating_marco:.2f} del Marco"],
            supuestos=["que la nota en Google influye en la elección de bodega (literatura)"]))

    # --- 5. Madurez digital (auditoría web) ---
    if fila_auditoria is not None and bool(fila_auditoria.get("web_ok")):
        if not fila_auditoria.get("reserva_online"):
            recs.append(Recomendacion(
                prioridad="alta", inteligencia="Tecnológica",
                titulo="Habilitar la reserva online",
                diagnostico=("La web no ofrece reserva online, y el **63% de los enoturistas "
                             "españoles reserva por internet** (ACEVIN)."),
                accion="Incorporar un motor de reservas propio o vía plataforma.",
                fuente="Auditoría web + ACEVIN",
                senales=["la web no ofrece reserva online (auditoría)"],
                supuestos=["que sus visitantes reservan por internet como la media nacional "
                           "de ACEVIN"]))
        if not fila_auditoria.get("ingles"):
            recs.append(Recomendacion(
                prioridad="media", inteligencia="Tecnológica",
                titulo="Publicar la web en inglés",
                diagnostico=("No se detecta versión en inglés, pese a que una parte relevante de "
                             "las reseñas del Marco no está escrita en español."),
                accion="Traducir al menos la información de visitas, horarios y reservas.",
                fuente="Auditoría web",
                senales=["sin versión en inglés (auditoría)",
                         "parte relevante de las reseñas del Marco en otros idiomas"]))

    # --- 6. Accesibilidad ---
    if fila_accesibilidad is not None and bool(fila_accesibilidad.get("web_ok")):
        if not fila_accesibilidad.get("zoom_permitido"):
            # Prioridad media: es un arreglo rápido de la web, no lo más importante para la
            # bodega (evaluación del 11/12/2026: salía en rojo junto a la reserva).
            recs.append(Recomendacion(
                prioridad="media", inteligencia="Tecnológica",
                titulo="Desbloquear el zoom de la web (barrera de accesibilidad)",
                diagnostico=("La web **impide ampliar la página** (`user-scalable=no`), lo que "
                             "excluye a personas con baja visión."),
                accion=("Corrección de **una línea**: eliminar `user-scalable=no` / `maximum-scale=1` "
                        "de la etiqueta *viewport*."),
                fuente="Auditoría de accesibilidad (WCAG)",
                senales=["zoom bloqueado (comprobación directa del código)"]))
        if not fila_accesibilidad.get("imagenes_con_alt"):
            recs.append(Recomendacion(
                prioridad="media", inteligencia="Tecnológica",
                titulo="Añadir texto alternativo a las imágenes",
                diagnostico=("Más del 20% de las imágenes no tiene texto alternativo (`alt`): un "
                             "lector de pantalla no puede describirlas."),
                accion="Describir cada imagen relevante en su atributo `alt`.",
                fuente="Auditoría de accesibilidad (WCAG)",
                senales=["más del 20% de las imágenes sin texto alternativo (comprobación "
                         "directa)"]))
        if not fila_accesibilidad.get("menciona_apoyo_sensorial"):
            recs.append(Recomendacion(
                prioridad="baja", inteligencia="Tecnológica",
                titulo="Oportunidad: ofrecer y comunicar apoyo sensorial",
                diagnostico=("La web no menciona audioguías, braille ni lengua de signos. "
                             "**Ninguna bodega del Marco lo hace**: la primera en incorporarlo "
                             "obtendría un rasgo distintivo exclusivo."),
                accion="Incorporar audioguía o signoguía en la visita y comunicarlo en la web.",
                fuente="Auditoría de accesibilidad",
                senales=["la web no menciona apoyo sensorial (auditoría)"],
                supuestos=["que la visita tampoco lo ofrece: la auditoría mide la web",
                           "que ofrecerlo atraería visitantes"]))

    # --- 7. Sostenibilidad ---
    if fila_sostenibilidad is not None:
        if not bool(fila_sostenibilidad.get("certificado_swfcp")):
            recs.append(Recomendacion(
                prioridad="baja", inteligencia="Sostenibilidad",
                titulo="Valorar la certificación climática de la FEV",
                diagnostico=("La bodega no figura en el sello *Sustainable Wineries for Climate "
                             "Protection*, que sí tienen otras bodegas del Marco."),
                accion="Estudiar la adhesión al sello: es un distintivo reconocido y comunicable.",
                fuente="Listado oficial FEV",
                senales=[],
                supuestos=["que el sello aporta valor ante el visitante: no hay dato del Marco "
                           "que lo muestre"]))
        # Sin señales: no hay dato que diga que el sello atrae visitas o mejora la
        # valoración. Es una sugerencia razonable, y por eso queda como hipótesis.

    # --- 8. Transporte ---
    if fila_transporte is not None and not fila_transporte.get("accesible_transporte_publico", True):
        recs.append(Recomendacion(
            prioridad="media", inteligencia="Sostenibilidad",
            titulo="Facilitar la llegada sin vehículo privado",
            diagnostico=(f"La bodega **no es alcanzable a pie** desde el transporte público "
                         f"(parada de autobús más cercana a "
                         f"{fila_transporte.get('dist_bus_km', '?')} km)."),
            accion=("Ofrecer traslado desde el centro urbano o acuerdos con empresas de "
                    "transporte; e indicarlo con claridad en la web."),
            fuente="OpenStreetMap",
            senales=[f"parada de autobús más cercana a {fila_transporte.get('dist_bus_km', '?')} "
                     f"km (OpenStreetMap)"]))

    return ordenar(recs)
