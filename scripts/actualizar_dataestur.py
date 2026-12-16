"""Actualiza los datos oficiales que llegan por la API de Dataestur (SEGITTUR).

Para qué
--------
El dashboard lee CSV de `datos/procesado/`; no consulta las fuentes en vivo. Las reseñas se
renuevan solas cada mes, pero los datos oficiales se descargaron a mano en julio y diciembre de
2026 y se quedaban viejos. Este guion los renueva. Lo ejecuta el cron mensual
`.github/workflows/actualizar-dataestur.yml`, y se puede lanzar a mano.

Conjuntos que actualiza (todos por la API pública y gratuita de Dataestur, sin clave):

    dataestur/GASTO_TPV_DESTINO_PROV_MES_HISTORICO_DL.csv   gasto con tarjeta en Cádiz
    dataestur/IND_SATISFACCION_PERCEPCION_DL_Andalucia.csv  satisfacción y percepción
    demanda_ine/eoh_puntos.csv                              ocupación hotelera (INE)
    demanda_ine/viviendas_turisticas.csv                    viviendas turísticas (INE)
    demanda_ine/turismo_receptor.csv                        turistas extranjeros (telefonía)
    demanda_ine/turismo_interno.csv                         turistas residentes (telefonía)

Cómo decide
-----------
Por cada conjunto descarga la serie desde el mismo año en que empieza la que ya tenemos y la
compara con ella. Solo escribe si la descarga trae **meses más recientes** y pasa tres
comprobaciones; si no, deja el fichero como estaba:

  · no viene vacía y trae todas las columnas que ya teníamos (si Dataestur cambia el formato,
    la app se rompería al leerla);
  · su último mes no es anterior al nuestro (una descarga a medias no puede «retroceder»);
  · no tiene muchas menos filas que la nuestra (más de un 10 % menos indica un corte).

`turismo_interno` trae toda España (~900.000 filas por año), así que no se baja entera: se
vuelven a pedir el año anterior al último que tenemos y los siguientes, y se conservan los
años anteriores tal como estaban.

Cada pasada real deja una línea por conjunto en `datos/procesado/historial_datos_oficiales.csv`.
Si algún conjunto falla, el guion termina con código 1 para que GitHub avise, pero los que sí
se actualizaron quedan escritos.

Uso
---
    python3 scripts/actualizar_dataestur.py             # descarga y actualiza
    python3 scripts/actualizar_dataestur.py --simular   # mira qué cambiaría, sin escribir nada
"""
from __future__ import annotations

import argparse
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Callable

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))

import pandas as pd  # noqa: E402

from enolytics import config  # noqa: E402
from enolytics.ingesta import dataestur, demanda_ine  # noqa: E402

HISTORIAL = config.DATOS_PROCESADO / "historial_datos_oficiales.csv"

# Una descarga con más de un 10 % menos de filas que la serie que tenemos se trata como un
# corte, no como una revisión de la fuente.
TOLERANCIA_FILAS = 0.90


# --------------------------------------------------------------------------- utilidades
def periodo(df: pd.DataFrame) -> pd.Series:
    """Año y mes de cada fila como un entero AAAAMM, sea cual sea el formato del conjunto."""
    if "ANYOMES" in df.columns:
        return pd.to_numeric(df["ANYOMES"], errors="coerce")
    return (pd.to_numeric(df["AÑO"], errors="coerce") * 100
            + pd.to_numeric(df["MES"], errors="coerce"))


def ultimo_periodo(df: pd.DataFrame) -> int | None:
    if df is None or df.empty:
        return None
    p = periodo(df).max()
    return None if pd.isna(p) else int(p)


def primer_anio(df: pd.DataFrame, por_defecto: int) -> int:
    """Año en que empieza la serie que ya tenemos, para pedir el mismo tramo."""
    if df is None or df.empty:
        return por_defecto
    p = periodo(df).min()
    return por_defecto if pd.isna(p) else int(p) // 100


def validar(viejo: pd.DataFrame, nuevo: pd.DataFrame) -> str | None:
    """Devuelve el motivo por el que la descarga no es fiable, o None si se puede usar."""
    if nuevo is None or nuevo.empty:
        return "la descarga viene vacía"
    if viejo is None or viejo.empty:
        return None
    faltan = [c for c in viejo.columns if c not in nuevo.columns]
    if faltan:
        return f"faltan columnas: {', '.join(faltan)}"
    u_viejo, u_nuevo = ultimo_periodo(viejo), ultimo_periodo(nuevo)
    if u_nuevo is None:
        return "no se puede leer el año y el mes"
    if u_viejo is not None and u_nuevo < u_viejo:
        return f"retrocede: llega hasta {u_nuevo} y teníamos hasta {u_viejo}"
    if len(nuevo) < TOLERANCIA_FILAS * len(viejo):
        return f"trae {len(nuevo)} filas y teníamos {len(viejo)}"
    return None


def ordenar_columnas(viejo: pd.DataFrame, nuevo: pd.DataFrame) -> pd.DataFrame:
    """Mismo orden de columnas que el fichero que ya teníamos; las nuevas, al final."""
    if viejo is None or viejo.empty:
        return nuevo
    extra = [c for c in nuevo.columns if c not in viejo.columns]
    return nuevo[list(viejo.columns) + extra]


def leer(ruta: Path) -> pd.DataFrame:
    return pd.read_csv(ruta) if ruta.exists() else pd.DataFrame()


# --------------------------------------------------------------------------- descargas
def _gasto(viejo: pd.DataFrame) -> pd.DataFrame:
    return dataestur.consultar("GASTO_TPV_DESTINO_PROV_MES_HISTORICO_DL", provincia="Cádiz",
                               desde_anio=primer_anio(viejo, 2024))


def _satisfaccion(viejo: pd.DataFrame) -> pd.DataFrame:
    df = dataestur.consultar("IND_SATISFACCION_PERCEPCION_DL")
    df = df[df["CCAA"].astype(str).str.strip() == "Andalucía"]
    return df[df["AÑO"] >= primer_anio(viejo, 2023)].reset_index(drop=True)


def _eoh(viejo: pd.DataFrame) -> pd.DataFrame:
    return demanda_ine.descargar_eoh(primer_anio(viejo, 2019))


def _viviendas(viejo: pd.DataFrame) -> pd.DataFrame:
    return demanda_ine.descargar_viviendas(primer_anio(viejo, 2020))


def _receptor(viejo: pd.DataFrame) -> pd.DataFrame:
    return demanda_ine.descargar_receptor(primer_anio(viejo, 2019))


def _interno(viejo: pd.DataFrame) -> pd.DataFrame:
    """Solo se vuelve a pedir desde el año anterior al último que tenemos (ver cabecera)."""
    hoy = pd.Timestamp.today().year
    if viejo.empty:
        return demanda_ine.descargar_interno(list(range(2019, hoy + 1)))
    desde = int(viejo["AÑO"].max()) - 1
    reciente = demanda_ine.descargar_interno(list(range(desde, hoy + 1)))
    if reciente.empty:
        return reciente
    return pd.concat([viejo[viejo["AÑO"] < desde], reciente], ignore_index=True)


@dataclass
class Conjunto:
    nombre: str
    ruta: Path
    descargar: Callable[[pd.DataFrame], pd.DataFrame]


P = config.DATOS_PROCESADO
CONJUNTOS = [
    Conjunto("Gasto con tarjeta (Cádiz)",
             P / "dataestur" / "GASTO_TPV_DESTINO_PROV_MES_HISTORICO_DL.csv", _gasto),
    Conjunto("Satisfacción y percepción",
             P / "dataestur" / "IND_SATISFACCION_PERCEPCION_DL_Andalucia.csv", _satisfaccion),
    Conjunto("Ocupación hotelera (INE)", P / "demanda_ine" / "eoh_puntos.csv", _eoh),
    Conjunto("Viviendas turísticas (INE)", P / "demanda_ine" / "viviendas_turisticas.csv", _viviendas),
    Conjunto("Turistas extranjeros (telefonía)", P / "demanda_ine" / "turismo_receptor.csv", _receptor),
    Conjunto("Turistas residentes (telefonía)", P / "demanda_ine" / "turismo_interno.csv", _interno),
]


# --------------------------------------------------------------------------- pasada
def _mes(p: int | None) -> str:
    return "—" if p is None else f"{p % 100:02d}/{p // 100}"


def actualizar(conjunto: Conjunto, simular: bool) -> dict:
    viejo = leer(conjunto.ruta)
    fila = {"conjunto": conjunto.ruta.name, "ultimo_mes_antes": ultimo_periodo(viejo),
            "filas_antes": len(viejo), "ultimo_mes_despues": ultimo_periodo(viejo),
            "filas_despues": len(viejo)}
    try:
        nuevo = conjunto.descargar(viejo)
    except Exception as e:  # pragma: no cover - depende de la red
        return {**fila, "resultado": "error", "detalle": f"no se pudo descargar: {e}"}

    motivo = validar(viejo, nuevo)
    if motivo:
        return {**fila, "resultado": "error", "detalle": motivo}

    u_viejo, u_nuevo = ultimo_periodo(viejo), ultimo_periodo(nuevo)
    if u_viejo is not None and u_nuevo <= u_viejo:
        return {**fila, "resultado": "sin novedades", "detalle": ""}

    fila.update(ultimo_mes_despues=u_nuevo, filas_despues=len(nuevo),
                resultado="simulado" if simular else "actualizado",
                detalle=f"de {_mes(u_viejo)} a {_mes(u_nuevo)}")
    if not simular:
        conjunto.ruta.parent.mkdir(parents=True, exist_ok=True)
        ordenar_columnas(viejo, nuevo).to_csv(conjunto.ruta, index=False)
    return fila


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--simular", action="store_true", help="mira qué cambiaría, sin escribir")
    args = ap.parse_args(argv)

    print("Datos oficiales de Dataestur" + (" · SIMULACIÓN, no se escribe nada" if args.simular else ""))
    filas = []
    for c in CONJUNTOS:
        print(f"  … {c.nombre}", flush=True)
        f = actualizar(c, args.simular)
        filas.append(f)
        marca = {"actualizado": "✓", "simulado": "→", "sin novedades": "=", "error": "⚠️"}[f["resultado"]]
        print(f"  {marca} {c.nombre:34} {_mes(f['ultimo_mes_antes'])} → {_mes(f['ultimo_mes_despues'])}"
              f"  {f['resultado']}{' · ' + f['detalle'] if f['detalle'] else ''}")

    if not args.simular:
        hist = pd.DataFrame(filas)
        hist.insert(0, "fecha", pd.Timestamp.today().strftime("%Y-%m-%d"))
        if HISTORIAL.exists():
            hist = pd.concat([pd.read_csv(HISTORIAL), hist], ignore_index=True)
        hist.to_csv(HISTORIAL, index=False)

    n_act = sum(f["resultado"] in ("actualizado", "simulado") for f in filas)
    n_err = sum(f["resultado"] == "error" for f in filas)
    print(f"\n{n_act} conjunto(s) con meses nuevos · {n_err} con error.")
    return 1 if n_err else 0


if __name__ == "__main__":
    sys.exit(main())
