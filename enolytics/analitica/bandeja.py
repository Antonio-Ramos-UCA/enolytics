"""Bandeja de reseñas de una bodega: qué contestar primero y un borrador de respuesta.

Pensado para el gestor de enoturismo de la bodega (evaluación del 11/12/2026): las
críticas sin contestar y recientes van arriba; cada reseña trae un borrador en el idioma
del cliente que el equipo **debe revisar** antes de publicarlo en Google. Los borradores
salen de plantillas (no de un modelo de lenguaje): son prudentes, no prometen nada
concreto y nombran el aspecto que el cliente ha comentado si se ha detectado.
"""
from __future__ import annotations

import pandas as pd

DIAS_NUEVA = 90          # reseña «nueva»: de los últimos 90 días de datos
UMBRAL_CRITICA = 3       # 1-3 estrellas: crítica o tibia, conviene contestar

# Prioridad (menor = antes): crítica sin contestar, resto sin contestar, contestadas.
PRIORIDAD = {
    "critica_sin_respuesta": 0,
    "sin_respuesta": 1,
    "respondida": 2,
}
ETIQUETA_ESTADO = {
    "critica_sin_respuesta": "🔴 1-3 ★ sin contestar",
    "sin_respuesta": "🟡 Sin contestar",
    "respondida": "✅ Contestada",
}


def preparar(res: pd.DataFrame, hoy: pd.Timestamp | None = None) -> pd.DataFrame:
    """Añade estado, prioridad y si es nueva; ordena para la bandeja.

    `hoy` es la fecha de referencia (por defecto, la última reseña descargada: así «nueva»
    no depende del día en que se abra el panel sino de la frescura de los datos).
    """
    if res.empty:
        return res.copy()
    df = res.copy()
    df = df[df["texto"].astype(str).str.strip().str.len() > 5]
    df = df[df["texto"].notna()]
    if df.empty:
        return df
    fecha = pd.to_datetime(df["fecha"], errors="coerce", utc=True)
    df["fecha"] = fecha
    hoy = hoy if hoy is not None else fecha.max()
    df["nueva"] = fecha >= hoy - pd.Timedelta(days=DIAS_NUEVA)
    contestada = df["respuesta_propietario"].astype(str).str.strip().ne("") \
        & df["respuesta_propietario"].notna()
    critica = df["puntuacion"] <= UMBRAL_CRITICA
    df["estado"] = "sin_respuesta"
    df.loc[critica & ~contestada, "estado"] = "critica_sin_respuesta"
    df.loc[contestada, "estado"] = "respondida"
    df["prioridad"] = df["estado"].map(PRIORIDAD)
    return df.sort_values(["prioridad", "fecha"], ascending=[True, False])


def resumen(df: pd.DataFrame) -> dict:
    """Cifras para la cabecera de la bandeja."""
    if df.empty:
        return {"criticas_pendientes": 0, "criticas_pendientes_nuevas": 0,
                "pendientes": 0, "tasa_respuesta": None, "total": 0}
    pend = df["estado"] != "respondida"
    crit = df["estado"] == "critica_sin_respuesta"
    return {
        "criticas_pendientes": int(crit.sum()),
        "criticas_pendientes_nuevas": int((crit & df["nueva"]).sum()),
        "pendientes": int(pend.sum()),
        "tasa_respuesta": float((~pend).mean()),
        "total": int(len(df)),
    }


# --------------------------------------------------------------------------- #
# Borradores de respuesta
# --------------------------------------------------------------------------- #
# Nombre del aspecto en cada idioma (claves = nlp.analisis.ATRIBUTOS).
_ASPECTO = {
    "es": {"Vino y cata": "la cata", "Personal y trato": "la atención del equipo",
           "Visita y experiencia": "la visita", "Instalaciones": "las instalaciones",
           "Precio y valor": "la relación calidad-precio",
           "Entorno y viñedo": "el entorno y el viñedo",
           "Organización y reserva": "la organización de la visita",
           "Gastronomía y restauración": "la gastronomía"},
    "en": {"Vino y cata": "the tasting", "Personal y trato": "our team",
           "Visita y experiencia": "the tour", "Instalaciones": "our facilities",
           "Precio y valor": "value for money",
           "Entorno y viñedo": "the setting and vineyard",
           "Organización y reserva": "the organisation of the visit",
           "Gastronomía y restauración": "the food"},
}

_PLANTILLAS = {
    "es": {
        "neu": "Muchas gracias por su visita y por sus comentarios{asp}. Nos alegra que "
               "disfrutara de parte de la experiencia y tomamos nota de lo que podemos "
               "mejorar. Si quiere contarnos más, puede escribirnos a [correo de la bodega].",
        "asp_neu": " sobre {a}",
        "pos": "Muchas gracias por su visita y por dedicarnos estas palabras{asp}. "
               "Nos alegra mucho que disfrutara de la experiencia. ¡Le esperamos de nuevo "
               "en la bodega!",
        "asp_pos": ", especialmente sobre {a}",
        "neg": "Gracias por su visita y por contarnos su experiencia. Sentimos que no "
               "estuviera a la altura de lo que esperaba{asp}. Tomamos nota para mejorar y "
               "nos gustaría conocer más detalles: puede escribirnos a [correo de la bodega].",
        "asp_neg": ", en particular en {a}",
    },
    "en": {
        "neu": "Thank you very much for visiting us and for your comments{asp}. We are glad "
               "you enjoyed parts of the experience and are taking note of what we can "
               "improve. If you would like to tell us more, please write to [winery email].",
        "asp_neu": " about {a}",
        "pos": "Thank you very much for visiting us and for your kind words{asp}. We are "
               "delighted you enjoyed the experience and hope to welcome you back soon!",
        "asp_pos": ", especially about {a}",
        "neg": "Thank you for visiting us and for sharing your experience. We are sorry it "
               "did not meet your expectations{asp}. We are taking note in order to improve "
               "and would like to hear more: please write to us at [winery email].",
        "asp_neg": ", particularly regarding {a}",
    },
    "de": {
        "neu": "Vielen Dank für Ihren Besuch und Ihre Kommentare. Wir freuen uns, dass Ihnen "
               "manches gefallen hat, und nehmen Ihre Hinweise zur Verbesserung auf. "
               "Schreiben Sie uns gern an [E-Mail der Bodega].",
        "pos": "Vielen Dank für Ihren Besuch und Ihre freundlichen Worte. Es freut uns sehr, "
               "dass Ihnen das Erlebnis gefallen hat. Wir hoffen, Sie bald wieder bei uns "
               "begrüßen zu dürfen!",
        "neg": "Vielen Dank für Ihren Besuch und Ihre Rückmeldung. Es tut uns leid, dass "
               "der Besuch nicht Ihren Erwartungen entsprach. Wir nehmen Ihre Hinweise ernst "
               "und würden gern mehr erfahren: Schreiben Sie uns bitte an [E-Mail der Bodega].",
    },
    "fr": {
        "neu": "Merci beaucoup pour votre visite et vos commentaires. Nous sommes heureux "
               "que certains aspects vous aient plu et prenons note de ce que nous pouvons "
               "améliorer. N'hésitez pas à nous écrire à [e-mail de la bodega].",
        "pos": "Merci beaucoup pour votre visite et pour vos aimables mots. Nous sommes ravis "
               "que l'expérience vous ait plu et espérons vous accueillir à nouveau bientôt !",
        "neg": "Merci pour votre visite et pour votre retour. Nous regrettons que la visite "
               "n'ait pas été à la hauteur de vos attentes. Nous en prenons note pour nous "
               "améliorer ; n'hésitez pas à nous écrire à [e-mail de la bodega].",
    },
    "it": {
        "neu": "Grazie mille per la visita e per i suoi commenti. Siamo contenti che parte "
               "dell'esperienza le sia piaciuta e prendiamo nota di cosa migliorare. Può "
               "scriverci a [e-mail della bodega].",
        "pos": "Grazie mille per la visita e per le belle parole. Siamo felici che "
               "l'esperienza le sia piaciuta e speriamo di rivederla presto in cantina!",
        "neg": "Grazie per la visita e per averci raccontato la sua esperienza. Ci dispiace "
               "che non sia stata all'altezza delle aspettative. Ne prendiamo nota per "
               "migliorare; può scriverci a [e-mail della bodega].",
    },
    "pt": {
        "neu": "Muito obrigado pela visita e pelos comentários. Ficamos contentes por ter "
               "gostado de parte da experiência e tomamos nota do que podemos melhorar. "
               "Pode escrever-nos para [e-mail da bodega].",
        "pos": "Muito obrigado pela visita e pelas palavras simpáticas. Ficamos muito "
               "contentes por ter gostado da experiência e esperamos recebê-lo novamente!",
        "neg": "Obrigado pela visita e por partilhar a sua experiência. Lamentamos que não "
               "tenha correspondido às suas expectativas. Tomamos nota para melhorar; pode "
               "escrever-nos para [e-mail da bodega].",
    },
    "nl": {
        "neu": "Hartelijk dank voor uw bezoek en uw opmerkingen. Fijn dat u van een deel "
               "van de ervaring heeft genoten; we nemen mee wat beter kan. U kunt ons "
               "schrijven via [e-mail van de bodega].",
        "pos": "Hartelijk dank voor uw bezoek en uw vriendelijke woorden. Fijn dat u van de "
               "ervaring heeft genoten; we hopen u snel weer te verwelkomen!",
        "neg": "Dank u voor uw bezoek en uw feedback. Het spijt ons dat het bezoek niet aan "
               "uw verwachtingen voldeed. We nemen dit mee om te verbeteren; u kunt ons "
               "schrijven via [e-mail van de bodega].",
    },
}
IDIOMAS_BORRADOR = tuple(_PLANTILLAS)


def borrador(puntuacion: float, idioma: str | None, atributos=None) -> tuple[str, str]:
    """Borrador de respuesta y su idioma (código ISO).

    Si el idioma no tiene plantilla, se responde en inglés (o en español si el idioma es
    desconocido, que en estos datos son sobre todo reseñas sin texto o muy cortas).
    """
    idi = idioma if idioma in _PLANTILLAS else ("es" if not idioma or pd.isna(idioma) else "en")
    p = _PLANTILLAS[idi]
    if pd.notna(puntuacion) and puntuacion >= 4:
        clave = "pos"
    elif pd.notna(puntuacion) and puntuacion == 3:
        clave = "neu"   # 3 ★: a menudo texto elogioso; ni disculpa ni euforia
    else:
        clave = "neg"
    asp = ""
    atributos = list(atributos) if atributos is not None else []
    nombres = _ASPECTO.get(idi, {})
    if atributos and nombres and f"asp_{clave}" in p:
        a = nombres.get(atributos[0])
        if a:
            asp = p[f"asp_{clave}"].format(a=a)
    return p[clave].format(asp=asp), idi
