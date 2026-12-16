"""Registro de las fuentes de datos: de dónde sale cada dato, cómo se actualiza y hasta cuándo llega.

Lo usan dos sitios:
  · el dashboard, para enseñar la fecha de cada dato y avisar si una fuente se ha quedado atrás;
  · `scripts/actualizar_datos.py`, para leer el último mes de cada fichero.

El «último dato» se lee del propio fichero (columnas AÑO/MES, ANYOMES, fecha, anio...), no de la
fecha en que se descargó: así no depende de git ni del servidor, y dice lo que de verdad importa
(«datos hasta junio de 2026»).

Las fuentes que son una **foto** y no una serie (auditoría de las webs, accesibilidad,
sostenibilidad, catálogo de la Ruta, transporte) no llevan fecha dentro. Para ellas se anota
aquí a mano la fecha de la última captura, en `fecha_captura`. **Quien vuelva a ejecutar una de
esas capturas debe poner aquí la fecha nueva.**

Estado de cada fuente, comparando el último dato con hoy:
  · Al día    el último mes es el que la fuente suele tener publicado (`margen_meses`);
  · Revisar   hasta tres meses más atrás: puede que haya un dato nuevo, hay que comprobarlo;
  · Atrasada  más atrás todavía: la fuente ya habrá publicado meses que no tenemos.
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import pandas as pd

from enolytics import config

MESES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto",
         "septiembre", "octubre", "noviembre", "diciembre"]

AUTO_RESENAS = "Automática, día 1 de cada mes"
AUTO_OFICIAL = "Automática, día 15 de cada mes"


# --------------------------------------------------------------------------- periodos
def periodo(df: pd.DataFrame) -> pd.Series:
    """Año y mes de cada fila como un entero AAAAMM, sea cual sea el formato del fichero."""
    if "ANYOMES" in df.columns:
        return pd.to_numeric(df["ANYOMES"], errors="coerce")
    if "AÑO" in df.columns and "MES" in df.columns:
        return (pd.to_numeric(df["AÑO"], errors="coerce") * 100
                + pd.to_numeric(df["MES"], errors="coerce"))
    for col in ("fecha", "fecha_consulta"):
        if col in df.columns:
            f = pd.to_datetime(df[col], errors="coerce", utc=True)
            return f.dt.year * 100 + f.dt.month
    if "anio" in df.columns:  # informes anuales: el dato cubre el año entero
        return pd.to_numeric(df["anio"], errors="coerce") * 100 + 12
    return pd.Series(dtype=float)


def ultimo_periodo(df: pd.DataFrame) -> int | None:
    if df is None or df.empty:
        return None
    p = periodo(df).max()
    return None if pd.isna(p) else int(p)


def texto_mes(p: int | None) -> str:
    """202606 → «junio de 2026»."""
    if p is None:
        return "—"
    return f"{MESES[p % 100 - 1]} de {p // 100}"


def meses_entre(p: int, hoy: pd.Timestamp) -> int:
    return (hoy.year * 12 + hoy.month) - ((p // 100) * 12 + p % 100)


# --------------------------------------------------------------------------- registro
@dataclass(frozen=True)
class Fuente:
    clave: str
    dato: str                 # qué es, en lenguaje llano
    origen: str               # quién lo publica
    archivo: str              # fichero de datos/procesado/ del que se lee la fecha
    actualizacion: str        # cómo se renueva en ENOLYTICS
    margen_meses: int         # meses de retraso normales con la fuente al día
    areas: tuple = ()         # pestañas del análisis del destino donde se usa (clave de config)
    fecha_captura: str | None = None   # solo para las fotos sin fecha dentro (AAAA-MM-DD)
    anual: bool = False       # el último dato es un año, no un mes
    bienal: bool = False      # informe anual que abarca dos años (p. ej. «2025-2026»)


FUENTES: list[Fuente] = [
    # --- Reseñas -------------------------------------------------------------------------
    Fuente("resenas", "Reseñas de Google Maps", "Google (vía Outscraper)", "resenas.csv",
           AUTO_RESENAS, 1, ("clientes",)),
    # --- Demanda oficial (Dataestur e INE) -----------------------------------------------
    Fuente("gasto", "Gasto con tarjeta en Cádiz", "Dataestur (SEGITTUR)",
           "dataestur/GASTO_TPV_DESTINO_PROV_MES_HISTORICO_DL.csv", AUTO_OFICIAL, 6, ("economica", "mercado")),
    Fuente("satisfaccion", "Satisfacción y percepción del turista", "Dataestur (SEGITTUR)",
           "dataestur/IND_SATISFACCION_PERCEPCION_DL_Andalucia.csv", AUTO_OFICIAL, 3, ("mercado",)),
    Fuente("eoh", "Ocupación hotelera", "INE (vía Dataestur)", "demanda_ine/eoh_puntos.csv",
           AUTO_OFICIAL, 3, ("clientes",)),
    Fuente("viviendas", "Viviendas turísticas", "INE (vía Dataestur)",
           "demanda_ine/viviendas_turisticas.csv", AUTO_OFICIAL, 8, ("clientes",)),
    Fuente("receptor", "Turistas extranjeros (telefonía móvil)", "INE (vía Dataestur)",
           "demanda_ine/turismo_receptor.csv", AUTO_OFICIAL, 12, ("clientes",)),
    Fuente("interno", "Turistas residentes en España (telefonía móvil)", "INE (vía Dataestur)",
           "demanda_ine/turismo_interno.csv", AUTO_OFICIAL, 5, ("clientes",)),
    Fuente("cruceros", "Cruceristas del puerto de Cádiz", "Puertos del Estado (vía Dataestur)",
           "cruceros/cruceros_cadiz.csv", AUTO_OFICIAL, 4, ("mercado",)),
    Fuente("trafico", "Pasajeros del aeropuerto de Jerez", "Aena (vía Dataestur)",
           "conectividad_aerea/trafico.csv", AUTO_OFICIAL, 4, ("mercado",)),
    # Capacidad, búsquedas y reservas miran al futuro: con la fuente al día llegan a meses
    # que aún no han pasado, así que el margen es cero.
    Fuente("capacidad", "Asientos programados en vuelos a Jerez", "Dataestur (SEGITTUR)",
           "conectividad_aerea/capacidad.csv", AUTO_OFICIAL, 0, ("mercado", "clientes")),
    Fuente("puertas", "Asientos programados a Sevilla y Málaga", "Dataestur (SEGITTUR)",
           "conectividad_aerea/capacidad_puertas.csv", AUTO_OFICIAL, 0, ("mercado", "clientes")),
    Fuente("busquedas", "Búsquedas de vuelos a Jerez", "Dataestur (SEGITTUR)",
           "conectividad_aerea/busquedas.csv", AUTO_OFICIAL, 0, ("mercado",)),
    Fuente("reservas", "Reservas de vuelos a Jerez", "Dataestur (SEGITTUR)",
           "conectividad_aerea/reservas.csv", AUTO_OFICIAL, 0, ("mercado",)),
    Fuente("trends", "Interés en Google (Google Trends)", "Google Trends",
           "google_trends/interes_temporal.csv",
           "Automática, día 15 de cada mes (si Google lo permite)", 1, ("mercado", "competidores")),
    # --- Fuentes anuales y fotos ---------------------------------------------------------
    # ACEVIN publica el informe de un año hacia octubre del año siguiente: con el dato de 2024,
    # el de 2025 se espera en otoño de 2026 (margen de 22 meses desde diciembre de 2024).
    Fuente("acevin", "Visitas a bodegas y museos de las Rutas del Vino", "ACEVIN",
           "acevin/visitantes_rutas.csv", "A mano, una vez al año (informe en PDF)", 22,
           ("economica", "mercado", "competidores", "clientes"), anual=True),
    # El perfil del enoturista sale cada septiembre con dos años en el título (edición 2026 =
    # «2025-2026»): con margen de 12 meses avisa si en diciembre de 2027 no hay edición nueva.
    Fuente("perfil", "Perfil del enoturista (referencia nacional)", "ACEVIN",
           "acevin/perfil_demanda.csv", "A mano, una vez al año (informe en PDF)", 12,
           ("clientes", "sostenibilidad"), anual=True, bienal=True),
    Fuente("precios", "Precios de las visitas", "Webs de las bodegas (revisado por el equipo)",
           "precios_experiencias.csv", "A mano, con revisión del equipo", 12, ("negocios",)),
    Fuente("oferta", "Catálogo de bodegas y servicios de la Ruta",
           "Ruta del Vino y Brandy de Jerez", "oferta_enoturistica.csv", "A mano", 6,
           ("negocios",), fecha_captura="2026-07-07"),
    Fuente("auditoria", "Madurez digital de las webs", "Webs de las bodegas (auditoría propia)",
           "auditoria_web.csv", "A mano", 6, ("tecnologica",), fecha_captura="2026-07-13"),
    Fuente("accesibilidad", "Accesibilidad", "Webs de las bodegas (auditoría propia)",
           "accesibilidad.csv", "A mano", 6, ("tecnologica", "sostenibilidad"), fecha_captura="2026-07-13"),
    Fuente("sostenibilidad", "Sostenibilidad comunicada y sellos", "Webs de las bodegas y FEV",
           "sostenibilidad.csv", "A mano", 6, ("sostenibilidad",), fecha_captura="2026-07-13"),
    Fuente("transporte", "Transporte público cercano", "OpenStreetMap",
           "transporte_sostenible.csv", "A mano", 12, ("sostenibilidad",),
           fecha_captura="2026-07-13"),
]

POR_CLAVE = {f.clave: f for f in FUENTES}


def _leer(ruta: Path, columnas: list[str] | None = None) -> pd.DataFrame:
    if not ruta.exists():
        return pd.DataFrame()
    try:
        return pd.read_csv(ruta, usecols=lambda c: columnas is None or c in columnas)
    except Exception:
        return pd.DataFrame()


_COLS_FECHA = ["ANYOMES", "AÑO", "MES", "fecha", "fecha_consulta", "anio"]


def ultimo_dato(f: Fuente, base: Path | None = None) -> int | None:
    """Último mes (AAAAMM) con datos de una fuente."""
    if f.fecha_captura:
        t = pd.Timestamp(f.fecha_captura)
        return t.year * 100 + t.month
    return ultimo_periodo(_leer((base or config.DATOS_PROCESADO) / f.archivo, _COLS_FECHA))


def estado(f: Fuente, ultimo: int | None, hoy: pd.Timestamp | None = None) -> str:
    if ultimo is None:
        return "Sin datos"
    hoy = hoy or pd.Timestamp.today()
    retraso = meses_entre(ultimo, hoy)
    if retraso <= f.margen_meses:
        return "Al día"
    if retraso <= f.margen_meses + 3:
        return "Revisar"
    return "Atrasada"


def tabla_fuentes(hoy: pd.Timestamp | None = None, base: Path | None = None) -> pd.DataFrame:
    """Una fila por fuente: qué es, de dónde sale, hasta cuándo llega y si está al día."""
    filas = []
    for f in FUENTES:
        u = ultimo_dato(f, base)
        if u is None:
            hasta = "—"
        elif f.fecha_captura:
            hasta = f"captura de {texto_mes(u)}"
        elif f.bienal:
            hasta = f"informe {u // 100 - 1}-{u // 100}"
        elif f.anual:
            hasta = f"año {u // 100}"
        else:
            hasta = texto_mes(u)
        filas.append({"clave": f.clave, "areas": f.areas, "Dato": f.dato, "Fuente": f.origen,
                      "Datos hasta": hasta, "Cómo se actualiza": f.actualizacion,
                      "Estado": estado(f, u, hoy)})
    return pd.DataFrame(filas)
