"""Demanda turística oficial de los municipios del Marco (INE, vía Dataestur).

Origen: evaluación como gestor de destino (11/12/2026). Lo primero que pregunta un
responsable político son las pernoctaciones y la ocupación, y la plataforma no las tenía.
Tampoco la procedencia real del visitante: solo el idioma de las reseñas como aproximación.

Cuatro conjuntos, todos oficiales y gratuitos:

  · `EOH_PUNT_TUR_DL`  Encuesta de Ocupación Hotelera por punto turístico: viajeros,
    pernoctaciones, estancia, plazas, grado de ocupación y empleo, por residencia
    (España / extranjero). En el Marco solo son punto turístico Jerez, El Puerto y
    Chiclana: Sanlúcar no figura.
  · `VIVIENDA_TURISTICA_INE_MUN_DL`  viviendas turísticas y plazas por municipio.
  · `TURISMO_RECEPTOR_MUN_PAIS_DL`  turistas extranjeros por país y municipio de destino.
  · `TURISMO_INTERNO_MUN_MUN_DL`  turistas residentes por municipio de origen y de destino.

Los dos últimos son la **estadística experimental del INE con telefonía móvil**: cuenta a
quien pasa la noche en el municipio (no a quien va y vuelve en el día).

Genera en `datos/procesado/demanda_ine/`:
  · `eoh_puntos.csv` · `viviendas_turisticas.csv` · `turismo_receptor.csv`
  · `turismo_interno.csv`

Uso:
    from enolytics.ingesta import demanda_ine
    demanda_ine.descargar_todo()
"""
from __future__ import annotations

import pandas as pd

from enolytics import config
from enolytics.ingesta import dataestur

# Municipios del Marco de Jerez con bodegas de la Ruta, con el nombre que usa el INE.
MUNICIPIOS_MARCO = [
    "Jerez de la Frontera",
    "Puerto de Santa María, El",
    "Sanlúcar de Barrameda",
    "Chipiona",
    "Trebujena",
    "Rota",
    "Chiclana de la Frontera",
    "Puerto Real",
    "Lebrija",
]
PROVINCIAS = ("Cádiz", "Sevilla")  # Lebrija es de Sevilla


def _destino():
    d = config.DATOS_PROCESADO / "demanda_ine"
    d.mkdir(parents=True, exist_ok=True)
    return d


def _por_provincias(endpoint: str, desde_anio: int, col_mun: str) -> pd.DataFrame:
    partes = []
    for prov in PROVINCIAS:
        df = dataestur.consultar(endpoint, desde_anio=desde_anio, Provincia=prov)
        if not df.empty:
            partes.append(df[df[col_mun].isin(MUNICIPIOS_MARCO)])
    return pd.concat(partes, ignore_index=True) if partes else pd.DataFrame()


def descargar_eoh(desde_anio: int = 2019) -> pd.DataFrame:
    """Ocupación hotelera de los puntos turísticos del Marco."""
    df = dataestur.consultar("EOH_PUNT_TUR_DL", desde_anio=desde_anio, Provincia="Cádiz")
    if df.empty:
        return df
    return df[df["PUNTO_TURISTICO"].isin(MUNICIPIOS_MARCO)].reset_index(drop=True)


def descargar_viviendas(desde_anio: int = 2020) -> pd.DataFrame:
    """Viviendas turísticas por municipio del Marco."""
    return _por_provincias("VIVIENDA_TURISTICA_INE_MUN_DL", desde_anio, "MUNICIPIO")


def descargar_receptor(desde_anio: int = 2019) -> pd.DataFrame:
    """Turistas extranjeros por país de origen en los municipios del Marco (telefonía)."""
    return _por_provincias("TURISMO_RECEPTOR_MUN_PAIS_DL", desde_anio, "MUNICIPIO_DESTINO")


def descargar_interno(anios: list[int]) -> pd.DataFrame:
    """Turistas residentes por municipio de origen, con destino en el Marco (telefonía).

    El conjunto solo admite filtrar por año y trae toda España (~900.000 filas por año):
    se descarga año a año y se queda con los destinos del Marco.
    """
    partes = []
    for anio in anios:
        df = dataestur.consultar("TURISMO_INTERNO_MUN_MUN_DL", **{"año": anio})
        if not df.empty:
            partes.append(df[df["MUNICIPIO_DESTINO"].isin(MUNICIPIOS_MARCO)])
    return pd.concat(partes, ignore_index=True) if partes else pd.DataFrame()


def descargar_todo(desde_anio: int = 2019, verbose: bool = True) -> dict[str, pd.DataFrame]:
    """Descarga los cuatro conjuntos y los guarda en `datos/procesado/demanda_ine/`."""
    destino = _destino()
    hoy = pd.Timestamp.today().year
    tareas = {
        "eoh_puntos": lambda: descargar_eoh(desde_anio),
        "viviendas_turisticas": lambda: descargar_viviendas(max(desde_anio, 2020)),
        "turismo_receptor": lambda: descargar_receptor(desde_anio),
        "turismo_interno": lambda: descargar_interno(list(range(desde_anio, hoy + 1))),
    }
    datos = {}
    for nombre, fn in tareas.items():
        try:
            df = fn()
        except Exception as e:  # pragma: no cover - depende de la red
            if verbose:
                print(f"  ⚠️ {nombre}: {e}")
            continue
        datos[nombre] = df
        if df.empty:
            if verbose:
                print(f"  ⚠️ {nombre}: sin datos")
            continue
        df.to_csv(destino / f"{nombre}.csv", index=False)
        if verbose:
            anios = f"{int(df['AÑO'].min())}-{int(df['AÑO'].max())}" if "AÑO" in df else ""
            print(f"  ✓ {nombre:22} {len(df):>7} filas · {anios}")
    return datos
