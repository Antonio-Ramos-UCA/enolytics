"""Actualiza los datos oficiales y de mercado que se pueden descargar sin intervención humana.

Para qué
--------
El dashboard lee CSV de `datos/procesado/`; no consulta las fuentes en vivo. Las reseñas tienen
su propio proceso (`actualizar_corpus.py`, el día 1). Este guion renueva el resto de fuentes que
se pueden bajar solas. Lo ejecuta el cron mensual `.github/workflows/actualizar-datos.yml` (día
15), y se puede lanzar a mano.

Conjuntos que actualiza:

    Dataestur e INE (API pública y gratuita, sin clave)
      dataestur/GASTO_TPV_DESTINO_PROV_MES_HISTORICO_DL.csv   gasto con tarjeta en Cádiz
      dataestur/IND_SATISFACCION_PERCEPCION_DL_Andalucia.csv  satisfacción y percepción
      demanda_ine/eoh_puntos.csv                              ocupación hotelera
      demanda_ine/viviendas_turisticas.csv                    viviendas turísticas
      demanda_ine/turismo_receptor.csv                        turistas extranjeros (telefonía)
      demanda_ine/turismo_interno.csv                         turistas residentes (telefonía)
      cruceros/cruceros_cadiz.csv  (+ ranking_puertos.csv)    cruceristas del puerto de Cádiz
      conectividad_aerea/trafico, capacidad, busquedas, reservas, capacidad_puertas
                                   (+ mercados.csv)           vuelos a Jerez, Sevilla y Málaga
    Google Trends (opcional: Google bloquea a menudo las consultas automáticas)
      google_trends/interes_temporal.csv  (+ interes_regiones.csv)

Lo que **no** está aquí, a propósito (ver `enolytics/fuentes.py`): el informe anual de ACEVIN
(un PDF con una dirección nueva cada año), los precios (los revisa una persona) y las capturas de
las webs de las bodegas, la Ruta y OpenStreetMap (cambian poco y conviene revisarlas a mano).

Cómo decide
-----------
Por cada conjunto descarga la serie desde el mismo año en que empieza la que ya tenemos y la
compara con ella. Solo escribe si la descarga trae **meses más recientes** y pasa tres
comprobaciones; si no, deja el fichero como estaba:

  · no viene vacía y trae todas las columnas que ya teníamos (si la fuente cambia el formato,
    la app se rompería al leerla);
  · su último mes no es anterior al nuestro (una descarga a medias no puede «retroceder»);
  · no tiene muchas menos filas que la nuestra (más de un 10 % menos indica un corte).

Los ficheros que se calculan a partir de otro (ranking de puertos, resumen por mercado emisor,
interés por comunidad) se rehacen solo cuando su fichero de origen se ha actualizado.

`turismo_interno` trae toda España (~900.000 filas por año), así que no se baja entera: se
vuelven a pedir el año anterior al último que tenemos y los siguientes, y se conservan los
años anteriores tal como estaban.

Cada pasada real deja una línea por conjunto en `datos/procesado/historial_datos_oficiales.csv`.
Si algún conjunto falla, el guion termina con código 1 para que GitHub avise, pero los que sí
se actualizaron quedan escritos. Un conjunto opcional (Google Trends) que falla queda como «no
disponible» y no cuenta como error.

Uso
---
    python3 scripts/actualizar_datos.py             # descarga y actualiza
    python3 scripts/actualizar_datos.py --simular   # mira qué cambiaría, sin escribir nada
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
from enolytics.fuentes import periodo, ultimo_periodo  # noqa: E402,F401  (periodo: lo usan las pruebas)
from enolytics.ingesta import acevin, conectividad_aerea, cruceros, dataestur, demanda_ine  # noqa: E402

HISTORIAL = config.DATOS_PROCESADO / "historial_datos_oficiales.csv"

# Una descarga con más de un 10 % menos de filas que la serie que tenemos se trata como un
# corte, no como una revisión de la fuente.
TOLERANCIA_FILAS = 0.90


# --------------------------------------------------------------------------- utilidades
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
# Algunas descargas traen más de lo que se guarda en su fichero (PUERTOS_DL trae todos los
# puertos de España). Se guarda aquí lo descargado para rehacer después el fichero derivado
# sin pedirlo dos veces.
_DESCARGADO: dict[str, pd.DataFrame] = {}


def _gasto(viejo):
    return dataestur.consultar("GASTO_TPV_DESTINO_PROV_MES_HISTORICO_DL", provincia="Cádiz",
                               desde_anio=primer_anio(viejo, 2024))


def _satisfaccion(viejo):
    df = dataestur.consultar("IND_SATISFACCION_PERCEPCION_DL")
    df = df[df["CCAA"].astype(str).str.strip() == "Andalucía"]
    return df[df["AÑO"] >= primer_anio(viejo, 2023)].reset_index(drop=True)


def _eoh(viejo):
    return demanda_ine.descargar_eoh(primer_anio(viejo, 2019))


def _viviendas(viejo):
    return demanda_ine.descargar_viviendas(primer_anio(viejo, 2020))


def _receptor(viejo):
    return demanda_ine.descargar_receptor(primer_anio(viejo, 2019))


def _interno(viejo):
    """Solo se vuelve a pedir desde el año anterior al último que tenemos (ver cabecera)."""
    hoy = pd.Timestamp.today().year
    if viejo.empty:
        return demanda_ine.descargar_interno(list(range(2019, hoy + 1)))
    desde = int(viejo["AÑO"].max()) - 1
    reciente = demanda_ine.descargar_interno(list(range(desde, hoy + 1)))
    if reciente.empty:
        return reciente
    return pd.concat([viejo[viejo["AÑO"] < desde], reciente], ignore_index=True)


def _cruceros(viejo):
    df = cruceros.descargar_puertos(primer_anio(viejo, 2022))
    if df.empty:
        return df
    cad, ranking = cruceros.procesar(df)
    _DESCARGADO["ranking_puertos"] = ranking
    return cad


def _ranking_puertos(_nuevo):
    ranking = _DESCARGADO.get("ranking_puertos")
    if ranking is not None and not ranking.empty:
        ranking.to_csv(config.DATOS_PROCESADO / "cruceros" / "ranking_puertos.csv", index=False)


def _vuelos(clave: str, por_defecto: int = 2023):
    return lambda viejo: conectividad_aerea.descargar_conjunto(clave, primer_anio(viejo, por_defecto))


def _puertas(viejo):
    return conectividad_aerea.descargar_capacidad_puertas(primer_anio(viejo, 2025), verbose=False,
                                                          guardar=False)


def _trends(_viejo):
    # pytrends es una dependencia aparte: se importa solo aquí para que el resto del guion
    # funcione aunque no esté instalada.
    from enolytics.ingesta import google_trends
    return google_trends.descargar_interes_temporal()


def _trends_regiones(_nuevo):
    from enolytics.ingesta import google_trends
    try:
        reg = google_trends.descargar_interes_regiones()
    except Exception as e:  # pragma: no cover - depende de Google
        print(f"     (no se pudo rehacer el interés por comunidad: {e})")
        return
    if not reg.empty:
        reg.to_csv(config.DATOS_PROCESADO / "google_trends" / "interes_regiones.csv", index=False)


@dataclass
class Conjunto:
    nombre: str
    ruta: Path
    descargar: Callable[[pd.DataFrame], pd.DataFrame]
    derivado: Callable[[pd.DataFrame], None] | None = None   # se ejecuta tras actualizar
    opcional: bool = False                                    # si falla, no cuenta como error


P = config.DATOS_PROCESADO
CA = P / "conectividad_aerea"
CONJUNTOS = [
    Conjunto("Gasto con tarjeta (Cádiz)",
             P / "dataestur" / "GASTO_TPV_DESTINO_PROV_MES_HISTORICO_DL.csv", _gasto),
    Conjunto("Satisfacción y percepción",
             P / "dataestur" / "IND_SATISFACCION_PERCEPCION_DL_Andalucia.csv", _satisfaccion),
    Conjunto("Ocupación hotelera (INE)", P / "demanda_ine" / "eoh_puntos.csv", _eoh),
    Conjunto("Viviendas turísticas (INE)", P / "demanda_ine" / "viviendas_turisticas.csv", _viviendas),
    Conjunto("Turistas extranjeros (telefonía)", P / "demanda_ine" / "turismo_receptor.csv", _receptor),
    Conjunto("Turistas residentes (telefonía)", P / "demanda_ine" / "turismo_interno.csv", _interno),
    Conjunto("Cruceristas (puerto de Cádiz)", P / "cruceros" / "cruceros_cadiz.csv", _cruceros,
             derivado=_ranking_puertos),
    Conjunto("Pasajeros aeropuerto de Jerez", CA / "trafico.csv", _vuelos("trafico")),
    Conjunto("Asientos programados a Jerez", CA / "capacidad.csv", _vuelos("capacidad")),
    Conjunto("Asientos a Sevilla y Málaga", CA / "capacidad_puertas.csv", _puertas),
    Conjunto("Búsquedas de vuelos a Jerez", CA / "busquedas.csv", _vuelos("busquedas")),
    Conjunto("Reservas de vuelos a Jerez", CA / "reservas.csv", _vuelos("reservas")),
    Conjunto("Google Trends", P / "google_trends" / "interes_temporal.csv", _trends,
             derivado=_trends_regiones, opcional=True),
]


def rehacer_mercados() -> None:
    """Resumen por mercado emisor: se calcula con búsquedas y reservas ya guardadas."""
    m = conectividad_aerea.resumen_mercados(leer(CA / "busquedas.csv"), leer(CA / "reservas.csv"))
    if not m.empty:
        m.to_csv(CA / "mercados.csv", index=False)


# --------------------------------------------------------------------------- pasada
def _mes(p: int | None) -> str:
    return "—" if p is None else f"{p % 100:02d}/{p // 100}"


def actualizar(conjunto: Conjunto, simular: bool) -> dict:
    viejo = leer(conjunto.ruta)
    fila = {"conjunto": conjunto.ruta.name, "ultimo_mes_antes": ultimo_periodo(viejo),
            "filas_antes": len(viejo), "ultimo_mes_despues": ultimo_periodo(viejo),
            "filas_despues": len(viejo)}
    fallo = "no disponible" if conjunto.opcional else "error"
    try:
        nuevo = conjunto.descargar(viejo)
    except Exception as e:  # pragma: no cover - depende de la red
        return {**fila, "resultado": fallo, "detalle": f"no se pudo descargar: {e}"[:300]}

    motivo = validar(viejo, nuevo)
    if motivo:
        return {**fila, "resultado": fallo, "detalle": motivo}

    u_viejo, u_nuevo = ultimo_periodo(viejo), ultimo_periodo(nuevo)
    if u_viejo is not None and u_nuevo <= u_viejo:
        return {**fila, "resultado": "sin novedades", "detalle": ""}

    fila.update(ultimo_mes_despues=u_nuevo, filas_despues=len(nuevo),
                resultado="simulado" if simular else "actualizado",
                detalle=f"de {_mes(u_viejo)} a {_mes(u_nuevo)}")
    if not simular:
        conjunto.ruta.parent.mkdir(parents=True, exist_ok=True)
        ordenar_columnas(viejo, nuevo).to_csv(conjunto.ruta, index=False)
        if conjunto.derivado:
            conjunto.derivado(nuevo)
    return fila


MARCAS = {"actualizado": "✓", "simulado": "→", "sin novedades": "=", "error": "⚠️",
          "no disponible": "·", "aviso": "🔔"}


def comprobar_acevin(buscar=acevin.buscar_informes_nuevos) -> tuple[dict, list[str]]:
    """Mira si ACEVIN ha colgado un informe nuevo. No descarga nada: solo avisa.

    Cada edición cambia la maqueta del PDF, así que leerlo exige que una persona revise las
    cifras (como con el perfil de 2026). Si la web no responde, queda «no disponible» y no hace
    fallar la pasada.
    """
    fila = {"conjunto": "informes_acevin", "ultimo_mes_antes": None, "filas_antes": None,
            "ultimo_mes_despues": None, "filas_despues": None}
    try:
        nuevos = buscar()
    except Exception as e:  # pragma: no cover - depende de la red
        return {**fila, "resultado": "no disponible",
                "detalle": f"no se pudo revisar el Observatorio: {e}"[:300]}, []
    if not nuevos:
        return {**fila, "resultado": "sin novedades", "detalle": ""}, []
    return {**fila, "resultado": "aviso",
            "detalle": f"{len(nuevos)} PDF nuevo(s): " + " ; ".join(nuevos)}, nuevos


def texto_aviso(nuevos: list[str]) -> str:
    """Cuerpo del aviso que el flujo de GitHub abre como «issue»."""
    lineas = "\n".join(f"- {u}" for u in nuevos)
    return (f"La revisión mensual ha encontrado en el Observatorio de las Rutas del Vino "
            f"({acevin.PAGINA_OBSERVATORIO}) estos PDF que la plataforma todavía no usa:\n\n"
            f"{lineas}\n\n"
            "Qué hacer:\n"
            "1. Abrirlos y ver si es un informe nuevo (visitas, oferta e ingresos, o perfil de la "
            "demanda) o solo una infografía.\n"
            "2. Si es un informe, añadir su dirección en `enolytics/ingesta/acevin.py` y comprobar "
            "que el programa lee bien todas las cifras (cada edición cambia el formato).\n"
            "3. Cerrar este aviso. Si no se añade la dirección, el aviso vuelve a abrirse el mes "
            "siguiente.\n")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--simular", action="store_true", help="mira qué cambiaría, sin escribir")
    ap.add_argument("--solo", help="actualiza solo los conjuntos cuyo nombre contenga este texto")
    ap.add_argument("--avisos", type=Path,
                    help="si ACEVIN ha publicado algo nuevo, escribe aquí el texto del aviso")
    args = ap.parse_args(argv)

    print("Datos oficiales y de mercado" + (" · SIMULACIÓN, no se escribe nada" if args.simular else ""))
    elegidos = [c for c in CONJUNTOS if not args.solo or args.solo.lower() in c.nombre.lower()]
    filas = []
    for c in elegidos:
        print(f"  … {c.nombre}", flush=True)
        f = actualizar(c, args.simular)
        filas.append(f)
        print(f"  {MARCAS[f['resultado']]} {c.nombre:34} {_mes(f['ultimo_mes_antes'])} → "
              f"{_mes(f['ultimo_mes_despues'])}  {f['resultado']}"
              f"{' · ' + f['detalle'] if f['detalle'] else ''}")

    if not args.solo or args.solo.lower() in "informes acevin":
        print("  … Informes nuevos de ACEVIN", flush=True)
        f, nuevos = comprobar_acevin()
        filas.append(f)
        print(f"  {MARCAS[f['resultado']]} {'Informes nuevos de ACEVIN':34} {f['resultado']}"
              f"{' · ' + f['detalle'] if f['detalle'] else ''}")
        if nuevos and args.avisos:
            args.avisos.write_text(texto_aviso(nuevos), encoding="utf-8")

    vuelos = {"busquedas.csv", "reservas.csv"}
    if not args.simular and any(f["conjunto"] in vuelos and f["resultado"] == "actualizado"
                                for f in filas):
        rehacer_mercados()
        print("  ✓ Resumen por mercado emisor (mercados.csv) recalculado")

    if not args.simular:
        hist = pd.DataFrame(filas)
        hist.insert(0, "fecha", pd.Timestamp.today().strftime("%Y-%m-%d"))
        if HISTORIAL.exists():
            hist = pd.concat([pd.read_csv(HISTORIAL), hist], ignore_index=True)
        hist.to_csv(HISTORIAL, index=False)

    n_act = sum(f["resultado"] in ("actualizado", "simulado") for f in filas)
    n_err = sum(f["resultado"] == "error" for f in filas)
    n_nd = sum(f["resultado"] == "no disponible" for f in filas)
    n_av = sum(f["resultado"] == "aviso" for f in filas)
    print(f"\n{n_act} conjunto(s) con meses nuevos · {n_err} con error · {n_nd} no disponible(s)"
          + (" · 🔔 ACEVIN ha publicado algo nuevo." if n_av else "."))
    return 1 if n_err else 0


if __name__ == "__main__":
    sys.exit(main())
