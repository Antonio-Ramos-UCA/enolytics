# ENOLYTICS — Contexto del proyecto (documento para retomar)

> **Para qué sirve este archivo:** resume todo lo decidido y hecho hasta ahora para
> poder continuar desde cualquier ordenador (este proyecto está en Dropbox y se
> sincroniza). Si retomas con Claude en otro equipo, pásale este archivo primero.
>
> **Última actualización:** 2026-12-21, iMac: mapa de la app y **caso de uso de enoturismo de
> SEGITTUR (Jerez fue destino piloto)**. Leer el bloque «ESTADO A 21/12/2026». Antes, 2026-12-16, iMac: **todos los datos automáticos se
> actualizan solos** (día 15), fecha de cada dato en la app, perfil de ACEVIN 2025-2026 y aviso de
> informes nuevos de ACEVIN. Leer el bloque «ESTADO A 16/12/2026». Antes, 2026-12-15, cierre en el iMac: revisión de otra plataforma del
> sector y nuevas tareas en pendientes; sin cambios en la app. Leer el bloque «ESTADO AL CERRAR EL
> 15/12/2026». Antes, 2026-12-11, cierre en el iMac: **evaluación como gestor y plan de
> mejora en cinco bloques** (bloques 1, 3 y 4 hechos; bloque 5 empezado: datos del INE y bandeja de
> reseñas). **El iMac ya puede hacer push.** Leer el bloque «ESTADO AL CERRAR EL 11/12/2026». Antes,
> 2026-12-10, cierre en el portátil: **todo publicado y comprobado en
> la web** (índice base 100, corrección del motor de alertas, regla de persistencia y estilo
> sobrio). Se sigue en el iMac: leer el bloque «ESTADO AL CERRAR EL 10/12/2026». Antes,
> 2026-12-04, cierre en el portátil (**fase A publicada y comprobada
> en la web** tras un Reboot; **fase B publicada y comprobada**, marca `v2-fase-B`). Antes, ese mismo día (**fase A del seminario Nexus aplicada**: nivel de
> evidencia en las recomendaciones y variación interanual; hallazgo de Delgado Zuleta; guía
> para Paula. El 03/12: estudio del seminario e índices sintéticos). Antes,
> 2026-11-26 (**rediseño cerrado** en las cinco vistas y la plataforma
> **ya no se duerme**; el 24/11 el corpus empezó a actualizarse solo y el 25/11 se corrigió un
> fallo de clasificación que llegó a publicarse. Sigue abierto el **problema de RGPD**: datos
> personales en el repositorio público. Leer las sesiones del 24, 25 y 26 de noviembre)

---

## 1. Qué es el proyecto

**ENOLYTICS** — plataforma digital de **inteligencia competitiva integrada para la
gestión enoturística del Marco de Jerez**. Proyecto de investigación de la
Universidad de Cádiz (financiación FEDER Andalucía 2021-2027).

- **Entregable:** un cuadro de mando interactivo (dashboard) que transforma datos
  —reseñas online, indicadores económicos/sociales/sostenibilidad— en inteligencia
  procesable.
- **Técnicas:** minería de textos, análisis de sentimiento, modelado de temas
  (LDA/BERT) y análisis importancia-desempeño **IPA / IPCA / DIPA / DIPCA** (el
  diferencial científico frente a Shin & Nicolau 2022 y Wu et al. 2024).
- **Memoria científico-técnica:** en `MEMORIA/` (firmada 14/02/2025). Presupuesto
  total 39.628 €, plazo 24 meses.

### Equipo
- **Antonio Rafael Ramos Rodríguez (ARRR)** — Co-IP, líder técnico *(usuario)*.
- **María Paula Lechuga Sancho (MPLS)** — IP.
- **Alfredo Sánchez-Roselly Navarro (ASR)** — informática/infraestructura.
- **Fernando Martín-Hidalgo (FMH)** — Bodegas Emilio Hidalgo.
- **José Luis Baños Ramírez (JLBR)** — Ruta del Vino y Brandy de Jerez.
- **Águeda Caputto Mateos (ACM)** — Bodegas Tradición.
- Bodegas piloto según memoria: **Emilio Hidalgo** y **Tradición**.

### Las 7 inteligencias competitivas (modelo del proyecto)
económica · mercado · competidores · clientes · negocios · tecnológica ·
**sostenibilidad** (esta última es la aportación novedosa). Se mapean a 3 categorías
SEGITTUR: Oferta / Demanda / Sostenibilidad. Alineado con norma UNE 178502.

---

## 2. Decisiones tomadas (importantes)

| Tema | Decisión | Nota |
|------|----------|------|
| **Plataforma** | **Python + Streamlit** (NO Power BI) | ⚠️ Se desvía de la memoria firmada, que decía Power BI + Azure. Desviación consciente: reproducibilidad (RODIN, publicaciones JCR), sin licencias, todo el pipeline en un lenguaje. Justificable ante el organismo si hace falta. |
| **Alcance 1er entregable** | **Marco de Jerez completo** (todas las bodegas, 7 inteligencias) | Construcción por capas: arquitectura para el total, pero funcional desde pocas bodegas. |
| **Audiencia** | **Ambos con vistas por rol**: bodega individual + gestor de destino/OGD | Ya reflejado en el dashboard. |
| **Reseñas** | **Enfoque híbrido** (decidido 2026-07-01) | Scraper propio para fuentes estables (catálogo, webs, RRSS); **API de terceros (Outscraper) para reseñas de Google/TripAdvisor**. Cubierto por los 4.000 € del presupuesto. Interfaz agnóstica (se puede cambiar a SerpAPI/Apify). **Acción pendiente del usuario: crear cuenta Outscraper y aportar OUTSCRAPER_API_KEY.** |
| **Idioma del código** | Módulos y variables **en español** | Coherente con el dominio. |

---

## 3. Estado de las fuentes de datos

> Esta sección se revisó el 29/10/2026. Decía todavía «reseñas NO descargadas», que era
> cierto el 1 de julio y llevaba cuatro meses sin tocarse.

1. **Reseñas de Google:** ✅ **10.972 reseñas de las 41 bodegas** (`datos/procesado/resenas.csv`).
   Descargadas con el **panel web** de Outscraper, no por API. ⚠️ **El corpus es ESTÁTICO:**
   la reseña más reciente es del **06/07/2026**. Ver «Automatización incremental» en
   `docs/pendientes.md`: frecuencia decidida **mensual**, falta el backend y la clave.
   La API de Outscraper **exige saldo** en la cuenta, y ahí se quedó parado (ver el cierre
   del 01/07 al final de este documento).
2. **Fuentes oficiales:** ✅ ACEVIN (visitantes, oferta, ingresos, perfil), Dataestur/SEGITTUR
   (gasto, percepción, cruceros, conectividad aérea), FEV (certificación climática).
3. **Observación propia:** ✅ auditoría web de las 41 bodegas (madurez digital, accesibilidad
   WCAG, sostenibilidad comunicada), transporte público vía OpenStreetMap, Google Trends.
4. **Precios de las experiencias:** ⚠️ **a medias.** 17 verificados de 11 bodegas; 167
   candidatos del extractor (85 de confianza alta) **sin validar por el equipo**. Decisión
   A/B abierta, ver `docs/pendientes.md`.
5. **TripAdvisor:** ❌ no iniciado (requiere la misma vía de API).
6. **Cuestionarios (a bodegas/visitantes/OGDs):** ❌ NO diseñados. No bloquean; se derivarán
   de los indicadores de la Tabla 1 de la memoria.
7. **Catálogo de bodegas:** ✅ HECHO — 41 bodegas de la Ruta (ver sección 4).

---

## 4. Lo que YA está hecho

### Catálogo de bodegas (✅ completo)
- **41 bodegas** inscritas en la Ruta del Vino y Brandy de Jerez, extraídas de
  <https://rutadelvinojerez.es/empresas-y-servicios/categoria/bodegas/>.
- Ficheros en `datos/catalogo/`:
  - `catalogo_bodegas_rutadelvinojerez.csv` — listado base.
  - `bodegas_enriquecido.csv` / `bodegas_enriquecido.json` — **catálogo completo**.
- **Campos por bodega:** nombre, localidad, dirección, teléfono, email, web,
  gps_lat, gps_lon, rrss (perfiles oficiales), servicios enoturísticos, url_ficha,
  descripción completa.
- **Cobertura (/41):** dirección 41, teléfono 41, GPS 41, servicios 41, web 40
  (falta El Piraña), RRSS 37, email 13 (la mayoría de fichas no lo publican).
- **Distribución:** Jerez 20, Sanlúcar 10, Trebujena 3, El Puerto 3, Chiclana 2,
  Lebrija 1, Rota 1, mixta 1.
- ⚠️ **Ojo:** **Bodegas Tradición SÍ está**; **Bodegas Emilio Hidalgo NO aparece**
  (no está inscrita en la Ruta) pese a ser bodega piloto → habrá que añadirla a mano.
- **Nota técnica:** la web randomiza el orden de las tarjetas y su paginación
  `/page/N/` no es estable → el scraper hace varias pasadas acumulando hasta
  estabilizar (41 tras ~4 pasadas).

### Estructura del proyecto (✅ montada y verificada)
Ver sección 5. Todo compila e importa correctamente.

---

## 5. Estructura del código

> Revisada el 29/10/2026. La versión anterior era de julio y marcaba `etl/`, `nlp/` y medio
> `analitica/` como *stubs pendientes*: hace meses que no lo son.

**~10.800 líneas en 33 módulos.** El flujo es siempre el mismo: *ingesta → etl → nlp →
analitica → dashboard*. Cada etapa deja un CSV en `datos/procesado/` y **el dashboard solo
lee CSV**: nunca calcula nada pesado en caliente.

```
PROTOTIPO ENOLYTICS/
├── CONTEXTO.md              ← este archivo (diario del proyecto)
├── README.md · requirements.txt · .gitignore
├── enolytics/
│   ├── config.py            # rutas, 7 inteligencias, orígenes del dato, cláusula FEDER
│   ├── ingesta/             # cada fuente, su módulo
│   │   ├── ruta_jerez.py    # catálogo de bodegas (scraper propio)
│   │   ├── resenas.py       # ⚠️ interfaz + dataclass Resena — BACKEND SIN IMPLEMENTAR
│   │   ├── acevin.py · dataestur.py · cruceros.py · conectividad_aerea.py
│   │   ├── google_trends.py · auditoria_web.py · accesibilidad.py
│   │   ├── sostenibilidad.py · transporte.py · precios.py
│   │   └── navegador.py     # Playwright, para webs que bloquean robots
│   ├── etl/resenas.py       # normaliza y escribe resenas.csv + censo_google.csv
│   ├── nlp/
│   │   ├── analisis.py      # léxico multilingüe de atributos (ES/EN/DE/IT/FR)
│   │   ├── idioma.py        # detección de idioma → proxy de procedencia
│   │   └── sentimiento.py   # BERT multilingüe, sentimiento POR ATRIBUTO frase a frase
│   ├── analitica/
│   │   ├── ipa.py           # IPA · IPCA · DIPA · DIPCA (familia completa)
│   │   ├── prca.py          # importancia por IMPACTO (regresión) + perfil Kano
│   │   ├── competidores.py  # K-prototypes + Gower + categorización de Kamensky
│   │   ├── coocurrencia.py  # co-word (índice de equivalencia de Callon)
│   │   ├── reputacion.py    # ficha de reputación, tasas de respuesta
│   │   └── recomendaciones.py  # ⭐ motor de recomendaciones accionables
│   └── dashboard/
│       ├── app.py           # 5 vistas (~2.900 líneas)
│       ├── estilo.py        # identidad visual: paleta, CSS, estilo de gráficos
│       └── informe.py       # los dos PDF (informe de bodega y guía)
├── datos/
│   ├── catalogo/            # catálogo de las 41 bodegas
│   ├── crudo/               # descargas en bruto (NO versionado)
│   ├── procesado/           # los CSV que lee el dashboard
│   ├── marca/               # ⭐ marca gráfica de ENOLYTICS (logo e isotipo)
│   └── marca_feder/         # banda de logos y cláusula de financiación (obligatorio)
├── docs/                    # pendientes.md, protocolo_trabajo.md, auditorías, planes
├── scripts/
│   ├── actualizar_catalogo.py · generar_marca.py
│   ├── plantilla_pptx.py · generar_presentacion_{cursos_verano,gestores}.py
└── MEMORIA/                 # memoria científico-técnica (PDF)
```

**Lo que NO entra en `requirements.txt` a propósito:** `torch` y `transformers`. Streamlit
Cloud tiene ~1 GB de RAM y el BERT lo ahoga. El NLP se ejecuta **en local**, deja su CSV, y
eso es lo que se publica. Es la razón de que la automatización mensual tenga que vivir en
GitHub Actions y no en Cloud.

---

## 6. Cómo poner en marcha (en un ordenador nuevo)

```bash
cd "PROTOTIPO ENOLYTICS"

# 1. Instalar dependencias
python3 -m pip install -r requirements.txt
python3 -m playwright install chromium     # solo cuando toque el scraper de reseñas

# 2. (opcional) regenerar el catálogo de bodegas
python3 scripts/actualizar_catalogo.py

# 3. Lanzar el dashboard
python3 -m streamlit run enolytics/dashboard/app.py
```

**Entorno de referencia:** Python 3.10. Ya instalados en el equipo original:
streamlit, pandas, sklearn, plotly, matplotlib, requests, bs4.
**Faltan por instalar:** playwright, transformers (están en requirements.txt).

---

## 7. Próximos pasos (por orden sugerido)

> Reescritos el 29/10/2026. Los seis pasos que había aquí (scraper, NLP, completar
> IPCA/DIPA/DIPCA, integrar en el dashboard) **están hechos desde julio**. La lista viva y
> detallada es `docs/pendientes.md`; esto es solo el titular.

0. 🚨 **RGPD: datos personales en el repositorio público** (detectado el 18/11). `resenas.csv`
   lleva ~11.000 nombres de autor, texto y enlace, también en el historial de git. Plan de un par
   de horas en `docs/pendientes.md`. Mientras tanto, **no hacer push de nada con datos de
   personas**, tampoco de `docs/tfg/` (el plan lleva el nombre completo de la estudiante).
1. ✅ **Automatización mensual de reseñas — HECHA el 24/11/2026.** Cada día 1 a las 06:00 UTC
   GitHub Actions descarga de Outscraper, fusiona, reanota y recalcula los modelos. Lo que queda
   es **vigilar la primera pasada sin nadie delante: el lunes 1 de diciembre**, y cambiar el
   token de GitHub por uno con caducidad. El número de reseñas que entra cada mes queda en
   `historial_actualizaciones.csv` y se ve en la barra superior de la plataforma.
2. **Precios de las visitas.** Decisión A/B pendiente. Si se cablea, mejora cuatro sitios a la
   vez: ficha de bodega, métrica real de «Precio y valor», eje de precio de competidores y
   palanca del simulador.
3. **SABI** — confirmar el acceso de la biblioteca de la UCA. Desbloquea facturación y empleo
   **por bodega**, hoy a cero en la Tabla 1 de la memoria.
4. **Cuestionarios** a bodegas y a enoturistas, solo para lo que no dan las fuentes públicas.
5. **Decisiones abiertas de producto:** los emojis decorativos de los encabezados; y si la
   marca nueva (`datos/marca/`) entra en la app, los PDF y las presentaciones.
6. **TFG de Daniela** (entrega al tutor el **08/01/2027**, fijada por Antonio el 19/11): **enviado el 19/11** (plan, Excel y figuras;
   el email declara que el material se preparó con ayuda de IA bajo supervisión del tutor). Sin
   entregas parciales: ella trabaja y consulta. Pendiente de ella: confirmar el requisito académico. Ver `docs/tfg/LEEME.md`.
7. **Bibliografía de enoturismo en Jerez** (pedido el 26/11, sin fecha): revisar la literatura
   del sector y **adaptar los contenidos de la plataforma** —atributos, ejes del IPA, textos,
   recomendaciones— a lo publicado. Hoy salen de los datos y de las UNE, no de la literatura.
   Entra como insumo del producto, no como paper. Detalle en la sesión del 26/11.
8. **Seminario Nexus, fases B, C y D.** La fase A se terminó el 04/12.
   - **B: motor de alertas. Hecha y publicada el 04/12** (marca `v2-fase-B`).
     Caso de prueba: Delgado Zuleta, −1,95 en un año (salta en alerta).
   - **Después de la B (04-10/12):** índice mensual base 100 (2025 = 100), tasa de falsas
     alarmas medida y estadístico corregido, regla de persistencia. Todo publicado.
   - **C: índices sintéticos** (interés expreso de Antonio): subíndices por bodega con base 100,
     posición y z-score, más previsión.
   - **D: matriz de decisiones.**

   Las fases C y D se hablan antes con Paula. Detalle en las sesiones del 03/12 y el 04/12.

## ═══ 👉 ESTADO A 21/12/2026 (iMac) — LEER PRIMERO ═══

**Todo subido a GitHub.** Comprobar al empezar: `git log --oneline -3`. Último commit de contenido:
`d7734e0`. La app no ha cambiado desde el 16/12 (último cambio de código: `3674d84`). El bloque
del 16/12 sigue vigente.

**Hecho (16/12 por la tarde y 21/12):**
- **Mapa de la app**: pizarra privada en claude.ai (artefacto «Mapa de la app ENOLYTICS»,
  enlace en la conversación) y copia en PDF en `docs/mapa_app_enolytics.pdf` (en git). Cada vista
  con su color; fuentes en verde (automáticas) y amarillo (a mano). **A Antonio no le gustan los
  iconos/emojis**: se quitaron. Si se cambia la pizarra, el PDF hay que rehacerlo (se genera con un
  HTML propio y Chrome sin ventana; la pizarra solo exporta PNG).
- **Comparación con el prototipo v3 de Paula** repasada (en `ANALISIS PROTOTIPO V3/`, fuera de
  git). Siguiente a integrar: temas de las reseñas.
- **Caso de uso de enoturismo de SEGITTUR** (Plataforma Inteligente de Destinos): «modelo digital
  de enoturismo en España y su testeo en dos destinos», **Jerez de la Frontera y Logroño**. Solo
  está publicado el diagnóstico (estado del arte, 2023), que **respalda a ENOLYTICS**: no hay
  cuadros de mando de enoturismo, los informes llegan con 4-6 meses de retraso, no usan escucha
  activa, intención de viaje ni flujos, y el sector ve limitados los datos de ACEVIN. Resumen en
  `docs/caso_uso_enoturismo_segittur.md`; los PDF en `docs/caso_uso_enoturismo_segittur/`, **fuera
  de git** (en `.gitignore`). Nueva tarea en pendientes: pedir a SEGITTUR o al Ayuntamiento el
  modelo de medición (E5), los resultados en Jerez (E6) y el cuadro de mando (E7).

**Sigue en el aire:** los borradores de Gmail para José Luis (primer paso) y para ACEVIN (en
espera); el RGPD de `resenas.csv`.

**Siguiente:** temas concretos de las reseñas (bloque 5), salvo que Antonio elija otra cosa.

## ═══ ESTADO A 16/12/2026 (iMac) ═══

**Todo subido a GitHub.** Comprobar al empezar: `git log --oneline -5`. Commits del día:
`beda515` (Dataestur e INE solos), `ca0c377` (cruceros, vuelos, Trends y fecha de cada dato),
`6f12c95` (perfil ACEVIN 2025-2026), `dc30be4` (aviso de informes nuevos de ACEVIN), `3674d84`
(frase sobre la muestra de Jerez) y el de este CONTEXTO.

**Hecho hoy:**
- **Análisis del prototipo v3 de Paula** (artefacto de Claude): guardado en
  `ANALISIS PROTOTIPO V3/analisis_prototipo_v3.md`, **fuera de git**. Prioridades para integrar:
  temas de las reseñas, SIIT, fechas de las fuentes (ya hecho), visitantes por bodega.
- **Nueva tarea: estimar los visitantes de cada bodega** (en pendientes, con el método en 5 pasos:
  reparto de ACEVIN por cuota de reseñas, calendario SIIT, calibrar con datos reales, siempre
  estimación con intervalo y cada bodega solo la suya).
- **Actualización automática de datos** (flujo `.github/workflows/actualizar-datos.yml`, día 15 a
  las 07:00 UTC; guion `scripts/actualizar_datos.py`): gasto, satisfacción, INE (hoteles,
  viviendas, telefonía), cruceros (la API de puertos ahora exige consultar puerto a puerto),
  vuelos y Google Trends (opcional). Solo escribe si hay meses nuevos y pasan las comprobaciones;
  registro en `datos/procesado/historial_datos_oficiales.csv`; fuerza el redespliegue de
  Streamlit. Probado con una pasada simulada en GitHub y una real en local.
- **Fecha de cada dato en la app:** registro de fuentes en `enolytics/fuentes.py` (22 fuentes,
  semáforo 🟢🟡🔴). Cada pestaña del destino lleva «📅 Fecha de los datos»; Metodología tiene la
  tabla completa. Hoy todo 🟢 salvo las visitas de ACEVIN (🟡: el informe de 2025 aún no está).
- **Perfil del enoturista de ACEVIN actualizado a la edición 2025-2026** (1.477 encuestas, 19
  Rutas). El PDF cambia de formato en cada edición: `acevin.py` tiene patrones por edición y no
  escribe si falta algún indicador. Cambios grandes frente a 2023: gasto diario 201,8 → 345,87 €,
  grupo 5,2 → 10,6, pernoctan 70 → 55 %. El informe tiene erratas (marca 42,09 vs 40,69 %).
- **Aviso de informes nuevos de ACEVIN:** el día 15 se revisa la página del Observatorio y, si hay
  un PDF nuevo, se abre una «issue» en GitHub (llega por correo). No descarga nada.
- **Encuesta #ILoveEnoturismo** (Qualtrics, la gestiona Eurecat para ACEVIN): solo se leyó la
  portada; **no se rellenó** porque Qualtrics guarda las respuestas a medias aunque no se envíen.
  Las preguntas se reconstruyeron desde el informe. **Jerez aportó 92 de las 1.477 encuestas
  (6 %)**, pero los resultados solo se publican para España; la app ya lo avisa.
- **Contacto para pedir las respuestas de Jerez:** dos **borradores en Gmail, sin enviar**:
  1. a José Luis (Ruta), con Paula y Fernando en copia: reunión en enero para enseñarle la
     plataforma y pedirle las 92 respuestas anonimizadas y el cuestionario. **Es el primer paso.**
  2. a ACEVIN (respuesta al hilo de junio de 2026, que no tuvo respuesta): **en espera** hasta
     saber qué dice José Luis.

**Queda a mano:** visitas de ACEVIN 2025 (cuando salga; llegará el aviso), capturas de webs en
enero de 2027, precios en julio de 2027. **Sigue abierto el RGPD** de `resenas.csv` (nombres de
autores y enlaces en el repositorio público).

**Siguiente:** temas concretos de las reseñas (bloque 5), salvo que Antonio elija otra cosa.

## ═══ ESTADO AL CERRAR EL 15/12/2026 (iMac) ═══

**Todo subido a GitHub.** Comprobar al empezar: `git log --oneline -3` con arriba el commit
«CONTEXTO: cierre del 15/12…». La app no ha cambiado desde el 11/12 (último cambio de código:
`76550a4`, bandeja de reseñas). El bloque del 11/12 sigue vigente.

**Hecho hoy:**
- **Revisión de enolytics.com**, una plataforma comercial de EE. UU. para bodegas. El informe y
  el material están en la carpeta `ANALISIS ENOLYTICS.COM/` de Dropbox, **fuera de git**: leer
  ahí las conclusiones y lo que queda por consultar (está apuntado en ese informe, no aquí).
- **Nuevas tareas en `docs/pendientes.md`** (commit `44115b6`):
  - visitantes del **SIIT de Jerez** (https://siit.jerez.es/), cruzados con la movilidad por
    telefonía del INE;
  - **caja para preguntar a Claude** en la portada. **Antonio dijo «todavía no»**: solo apuntada,
    con lo que hay que decidir (clave en los secrets de Streamlit, código de acceso, límite de
    preguntas, solo datos agregados);
  - **integrar el prototipo de Paula** (artefacto de Claude): en espera, ella quiere mejorarlo.
    Se redactó un prompt para que Paula genere en su Claude el documento de entrega (vistas,
    datos reales o de ejemplo, cálculos, prioridades) y el código;
  - **ideas útiles para el enoturismo** sacadas de esa revisión: tres prioridades del mes,
    informe mensual del destino, comparación anónima con el grupo, menú de informes por correo,
    registro de visitantes en la bodega y casos de éxito con cifras.
- Consultas resueltas: dónde están en la app el alojamiento y la telefonía (Análisis del
  destino → Visitantes); la telefonía viene del INE vía Dataestur; **la app no estima visitantes
  por bodega** (solo el total del Marco de ACEVIN; las reseñas valen para la estacionalidad, no
  para el volumen).

**Siguiente:** temas concretos de las reseñas (bloque 5), salvo que Antonio elija otra cosa.

**Añadido al final del 15/12:**
- **Datos para Paula y Fernando:** Antonio eligió que los descarguen de GitHub (botón «Code» →
  «Download ZIP», carpeta `datos/procesado/`). Hay un **borrador de correo en Gmail** con las
  instrucciones, **sin enviar y sin destinatarios**: los añade Antonio. Se avisó de que Fernando
  verá también los datos de las bodegas competidoras.
- **Nueva tarea en pendientes: actualizar todos los datos de la plataforma.** Solo las reseñas se
  actualizan solas (día 1 de cada mes). La conexión con la API de Dataestur ya existe, pero la app
  lee CSV guardados: el gasto con tarjeta y la satisfacción son del 07/07/2026. Antonio pidió
  **dejarlo pendiente**.


## ═══ ESTADO AL CERRAR EL 11/12/2026 (iMac) ═══

**Todo el código está subido a GitHub** (último commit de código: `76550a4`). Comprobar al
empezar: `git status` limpio y `git log --oneline -3`. Si esta nota no aparece en el último
commit, puede que no se llegara a subir: hacer commit y push de `CONTEXTO.md`.

**El iMac ya puede hacer push.** `gh` tiene activa la cuenta `Antonio-Ramos-UCA`; la otra cuenta,
`antoniorramosenolytics`, solo lee. El código de doble factor de GitHub no está en Google
Authenticator: se entró con la llave de seguridad del portátil. Sugerencia: añadir GitHub a
Google Authenticator desde el portátil (Ajustes → Authenticator app → Edit → escanear el QR).

**Evaluación como gestor (11/12).** Dos evaluaciones críticas, una como gestor de destino y otra
como gestor de bodega, en `docs/evaluacion_gestor_destino.md` y `docs/evaluacion_gestor_bodega.md`.
**Están fuera de git** (en `.gitignore`) porque critican bodegas con nombre. De ellas sale el plan
de mejora en cinco bloques, arriba del todo en `docs/pendientes.md`.

**Hecho y subido hoy:**
- **Bloque 1, coherencia** (`8c36ceb`): misma cifra en todas las vistas, coma decimal (`_num_es`,
  `_plotly`), nota de los «últimos 12 meses» y un máximo de 3 recomendaciones de prioridad alta.
- **Bloque 3, recortar** (`8945342`): sin semáforo; SEGITTUR pasa a Metodología; conclusión en una
  frase con el gráfico plegado; «por delante, en línea o por detrás del Marco» en la bodega;
  Escenarios es ahora un simulador combinado (gasto, visitantes y cruceristas).
- **Bloque 4, diagnósticos** (`76f3b22`): Sevilla y Málaga como puertas aéreas; el crucerista como
  hipótesis; Google Trends «desde España»; la reputación usa el sentimiento BERT.
- **Bloque 5, datos del INE** (`63776f4`): `ingesta/demanda_ine.py` y un panel al principio de
  Análisis del destino → Visitantes. Muestra la ocupación hotelera de Jerez, El Puerto y Chiclana
  (Sanlúcar no es punto turístico del INE), las viviendas turísticas y el origen de los turistas
  por telefonía (extranjeros por país y españoles por municipio). Jerez tiene 706.450
  pernoctaciones (−2,3 %) y una ocupación del 34 % en enero frente al 69 % en agosto. Sevilla
  aporta el 21 % del turismo nacional.
- **Bloque 5, bandeja de reseñas** (`76550a4`): `analitica/bandeja.py` y un panel en Análisis
  por bodega → Reseñas. Pone primero las de 1-3★ sin contestar, tiene filtros y prepara borradores
  por plantilla en 7 idiomas, con tono positivo, neutro o de disculpa según las estrellas. Del
  autor solo se muestra el nombre de pila. Tiene pruebas en `tests/test_bandeja.py`.

**Siguiente, por orden** (detalle en `docs/pendientes.md`):
1. Bloque 5: **temas concretos de las reseñas** (horarios, idioma de la visita, precio, tamaño
   del grupo, guía). Después vienen precios de visitas, objetivos del plan, seguimiento de
   actuaciones, informe periódico y vista por municipio, eventos, otras plataformas, datos
   propios, resto de la Ruta y bodegas pequeñas.
2. Restos:
   - bandeja: aviso por correo y marcar como contestada;
   - INE: llevarlo al motor de recomendaciones;
   - bloque 3: el destino tiene 12 recomendaciones; comparar precio con el grupo competidor;
     coste y plazo en Escenarios; «revisa tu ficha»;
   - bloque 4: Trends mundial «sherry wine» frente a «rioja wine» (falta `pytrends` en el iMac).
3. **Bloque 2, confidencialidad:** sin empezar. Va unido al RGPD de siempre (nombres de autor en
   `resenas.csv`, en el repositorio público).
4. Siguen abiertos de antes: hablar con Paula de las fases C y D, y la red de recursos de la Ruta.

## ═══ ESTADO AL CERRAR EL 10/12/2026 (portátil) ═══

**Todo está publicado y comprobado en la web, y `main` coincide con GitHub.** Se continúa en el
iMac. Comprobar al empezar: `git branch --show-current` → `main`, y `git log --oneline -3` con
arriba el commit «CONTEXTO: cierre del 10/12…». Si no, Dropbox no ha terminado de sincronizar.

**Lo que está en la web** (revisado el 10/12 en las cinco vistas, y con AppTest sin errores):
- Fases A y B del seminario (nivel de evidencia, variación interanual, motor de alertas).
- **Índice mensual de valoración del Marco, base 100 (2025 = 100):** 100,5 en los últimos 12
  meses, 102,9 en nov 2026 (detalle en la sesión del 04/12 tarde, «Pendiente de la fase B»).
- **Motor de alertas corregido** (incertidumbre de la referencia) y **regla de persistencia**
  (dos meses seguidos). Una bodega estable recibe algún aviso negativo en el 10 % de los años
  (antes, 29 %). Hoy: 1 alerta (Delgado Zuleta), 1 atención (Barón), 1 oportunidad (Lustau).
- **Estilo sobrio** (commit `0f70d79`, hecho en el iMac): navegación Resumen · Análisis del
  destino · Análisis por bodega · Escenarios · Metodología; gama del vino; títulos con serifa;
  sin emojis. El tema de `.streamlit/config.toml` también entró sin Reboot.
- **Decidido el 10/12 (opción 1): los colores de los DATOS no se tocan.** Los gráficos con varias
  series siguen con la paleta validada (azul, aguamarina…), aunque la interfaz vaya en la gama del
  vino. Está escrito en `estilo.py` (línea ~250). Ejemplo: el gasto con tarjeta en Economía.

**Fuera del repositorio público desde el 10/12** (siguen en Dropbox): la guía del seminario, su
presentación y su generador. Ver la lista «Fuera de git» en la sesión del 04/12 (tarde).

**Push desde el iMac:** sigue sin poder hacerse (la sesión de `gh` es de
`antoniorramosenolytics`, solo lectura). Commits en el iMac sí; el push, desde el portátil, como
el 10/12 con `ae476aa` y `0f70d79`. O recuperar la contraseña de `Antonio-Ramos-UCA`.

**Borrador de WhatsApp para Paula y Fernando** (avances del 04/12, tono informal): redactado en
la sesión, **sin confirmar que se haya enviado**. No mencionar nombres de bodegas a Fernando
(representa a otra bodega del Marco).

**Siguiente, por orden sugerido:**
1. **Fuente de movilidad del INE (telefonía móvil):** procedencia real del visitante por
   municipio. Es lo único de la lista del seminario que no depende de Paula. Ojo: cuenta a quien
   pernocta (22:00–6:00).
2. **Hablar con Paula** de las fases C (índices por bodega) y D (matriz de decisiones), y del
   pronóstico; invitarla en GitHub.
3. **Red de recursos de la Ruta** (idea del 10/12, en `docs/pendientes.md`, para más adelante).
4. Abiertos de antes: **RGPD** (nombres de autor en el repositorio público), precios A/B, token
   de GitHub con caducidad.
5. **Retoques pequeños del estilo** (anotados en el iMac el 10/12): algunos títulos de las
   recomendaciones suenan a eslogan («Captar al crucerista: un mercado a 40 minutos del
   Marco») y conviene reescribirlos en `recomendaciones.py`; y quedan cifras con punto decimal
   en vez de coma («40.4 €», «17.2 M€»).

## ═══ ESTADO AL CERRAR EL 04/12/2026 (portátil) ═══

**Las fases A y B están publicadas y comprobadas en la web.**

**Lo que se hizo en el portátil:**
1. **Push hecho** sin pedir contraseña: `main` (fase A), la rama `fase-b-alertas` y la marca
   `v1-fase-A` ya están en GitHub.
2. `docs/bibliografia_wos_metodo_nexus.md` **queda fuera de git** (en `.gitignore`, como
   `PAPER NEXUS/`), por decisión de Antonio. El cambio está en la rama `fase-b-alertas`:
   llegará a `main` con la fase B.
3. **Fallo en la web tras publicar:** «Prioridades de actuación» daba `AttributeError` en
   `reco.EVIDENCIA`. El código estaba bien. Streamlit Cloud recargó `app.py`, pero mantenía en
   memoria la versión antigua de `recomendaciones.py`. **Se arregló con un Reboot**, que hizo
   Antonio desde share.streamlit.io (cuenta `antonio-ramos-uca` → ⋮ → Reboot).
4. **Comprobado en la web después del Reboot:** las tarjetas muestran el nivel de evidencia
   (●●○ …) y la ficha de Delgado Zuleta muestra 4,68 / 5 con «↓ −1,95 en los últimos 12 meses».
5. **Fase B publicada**, por orden de Antonio: fusión directa (fast-forward) de `fase-b-alertas`
   en `main`, marca **`v2-fase-B`** sobre `1a94e3d`, push y último Reboot. **Comprobado en la web:**
   - Resumen: panel «🚨 Qué ha cambiado · hasta nov 2026». Marco normal (4,68★ frente a
     4,64★); bodegas: 1 alerta, 1 atención, 4 oportunidad, 10 normal, 25 sin muestra.
   - Delgado Zuleta: primera recomendación «Investigar la caída de la valoración» (●●○, regla
     de precaución) y panel en 🔴 Alerta.
   - Barón: 🟡 Atención, en recuperación (4,74★ en 12 meses; 4,89★ en los últimos 3).
   - Las 7 inteligencias, Simulador y Guía cargan sin errores.

**Reboot tras publicar: ya no hace falta** (desde la fase B). Al empezar cada visita, `app.py` (`_revisar_modulos_propios`) mira si algún
archivo del paquete `enolytics` ha cambiado en disco. Si ha cambiado, descarta todos los módulos
propios y la caché de datos y los vuelve a cargar. Comprobado con AppTest simulando una
publicación de `recomendaciones.py`. La primera visita después de publicar tarda unos segundos más.
- Tras publicar, basta con mirar la web. La publicación de la fase B fue la última con Reboot.
- Si alguna vez hiciera falta: Claude no puede hacer el Reboot, porque el navegador no tiene la
  sesión de Streamlit. Lo hace Antonio en share.streamlit.io → ⋮ → Reboot.

**Ramas:** decidido por Antonio el 04/12: **se vuelve a trabajar en `main`**, y la carpeta de
Dropbox queda en `main`. La rama `fase-b-alertas` queda como copia, ya fusionada. **Para la fase C
se abrirá una rama nueva**, como con la B. Lo que esté en `main` es lo que publica la web.

**Decisiones pendientes de Antonio:**
- Más adelante, recuperar la contraseña de `Antonio-Ramos-UCA` (github.com/password_reset)
  para poder hacer push también desde el iMac.

**Dónde está cada cosa de hoy:** sesión «2026-12-04 (tarde)» más abajo (versiones, fase B,
artículo). El borrador del artículo está en `PAPER NEXUS/` (fuera de git).

## ═══ AL RETOMAR (escrito el 04/12/2026, al pasar del Mac de sobremesa al portátil) ═══

**1. ~~Primero, el push pendiente.~~ HECHO el 04/12 desde el portátil (ver el bloque de arriba).** Había **2 commits sin subir**: `520465c` (la fase A) y
`75ed94b` (la documentación). Desde el Mac de sobremesa el push falló, porque su llavero no
tiene credencial de la cuenta **Antonio-Ramos-UCA**; la sesión de `gh` de ese Mac es de otra
cuenta, `antoniorramosenolytics`, que solo tiene permiso de lectura.
- Se sube desde el **portátil**, que siempre ha tenido la credencial.
- Antes del push hay que comprobar que **Dropbox ha terminado de sincronizar**:
  `git log --oneline -3` tiene que mostrar `75ed94b` arriba.
- **Este bloque está sin commitear**: hacer commit de `CONTEXTO.md` y luego el push.
- Al subirlo, Streamlit Cloud publica la fase A. Después hay que comprobar en la web el nivel
  de evidencia en las tarjetas y la caída de Delgado Zuleta en su ficha.

**2. Lo siguiente, por orden:**
1. ~~**Fase B del seminario: motor de alertas.**~~ **Hecha el 04/12 por la tarde**, en la
   **rama `fase-b-alertas`** (ver la sesión «Fase B» más abajo y el bloque «Versiones»).
2. ~~Corregir en ese documento la matriz del objetivo O01~~ **Hecho el 04/12** (copiado de la
   captura 17 del seminario): **faltaban MD03** (conectividad
   terrestre → alternativas ferroviarias y por carretera) **y MD07** (crisis económica de un
   mercado emisor → diversificar mercados).
3. **Fases C y D** (índices sintéticos por bodega, previsión y matriz de decisiones del
   enoturismo): hablarlas antes con Paula.
4. **Paula como colaboradora:** invitarla en GitHub cuando pase su usuario, enviarle la guía
   PDF (`docs/colaboracion/`) y compartirle `BIBLIOGRAFIA/` y `NORMAS UNE/` en Dropbox en modo
   «puede ver».
5. **Token de GitHub con caducidad**, que sigue pendiente. Configurarlo también en el Mac de
   sobremesa si se vuelve a trabajar allí.
6. Sigue abierto desde el 19/11: el plan de Daniela dice que la plataforma «no desagrega por
   procedencia», y no es exacto. ¿Se le envía una nota?
7. El resto del backlog, sin cambios: **RGPD** (nombres de autor en el repositorio público,
   punto 0 de §7), precios A/B, SABI y bibliografía del sector.

**3. Cómo trabaja Antonio con Claude.** La memoria de Claude es de cada ordenador, así que
esto queda aquí para que viaje con Dropbox:
- **Commit solo cuando Antonio lo pide** («haz el commit»), y **push solo con su permiso**. El
  repositorio es público: nada con datos de personas, y `docs/tfg/` no se sube.
- En material de TFG, **no usar «tesis»**: es un TFG. Usar «idea central» o «argumento».
- No dar por enviado nada a un estudiante si Antonio no lo confirma.
- Explicar los términos técnicos (commit, push…) cuando salgan: Antonio no es programador.
- Antes de proponer, mirar los datos reales. Corregir en voz alta lo que resulte inexacto.
- Si los archivos salen de 0 bytes, es que Dropbox los tiene «solo en línea»: pedir
  «Hacer disponible sin conexión» y esperar a que descargue, también `.git`.

## ═══ SESIÓN 2026-12-04 (tarde) — WOS, BORRADOR DEL ARTÍCULO Y FASE B: MOTOR DE ALERTAS ═══

Sesión en el iMac de sobremesa.

### ⚠️ Versiones: hay una rama nueva

Antonio pidió un «guardar como»: conservar la versión actual y trabajar en una nueva.
- **`v1-fase-A`**: marca (tag) sobre `75ed94b`, la versión con la fase A. Para volver a ella
  exactamente: `git checkout v1-fase-A`.
- **`main`**: sin cambios. Es la rama que **publica Streamlit Cloud**, así que la web no cambia
  hasta fusionar.
- **`fase-b-alertas`**: la rama de trabajo, con la fase B. **La carpeta de Dropbox quedó en esta
  rama.** Comprobarlo con `git branch --show-current` antes de tocar nada.
- **Para publicar la fase B:** fusionar `fase-b-alertas` en `main` y hacer push. Solo con
  permiso de Antonio y desde el portátil.
- **Push pendiente:** `main` (2 commits de la fase A), la rama `fase-b-alertas` y la marca
  `v1-fase-A` (`git push origin main fase-b-alertas v1-fase-A`).
- **Fuera de git**, en `.gitignore` porque el repositorio es público:
  - `PAPER NEXUS/`, el artículo sin enviar;
  - `SEMINARIO NEXUS DIC 2026/`;
  - `docs/bibliografia_wos_metodo_nexus.md` (decidido el 04/12);
  - **desde el 10/12**, el material de estudio del seminario: la guía
    `docs/aprendizajes_seminario_nexus_dic2026.md` (dejó de seguirse en git; su versión del 03/12
    sigue en el historial), la presentación `docs/presentaciones/Seminario_Nexus_DatosTuristicos.pptx`
    y su generador `scripts/generar_presentacion_seminario_nexus.py`. Motivo: mencionan el artículo
    sin publicar y hacen una valoración crítica detallada de DatosTuristicos.com.

### 1. Bibliografía y artículo

- `docs/bibliografia_wos_metodo_nexus.md`: literatura de la WOS que respalda cada pieza del
  método del seminario. El §6 comprueba el hueco de la «matriz de decisión»:
  - **Ya publicado:** gráficos de control sobre reseñas por atributo (Kim y Kwak, 2023), de la
    IPA a respuestas de gestión (Koçak y Kaya, 2026) y el problema «del indicador a la acción»
    (Saufi et al., 2026).
  - **No encontrado:** la clasificación de la evidencia causal, la actuación condicionada a la
    evidencia y a la previsión, y la regla de precaución.
- `PAPER NEXUS/borrador_articulo_v0.md`: el **modelo DEPA** (diagnóstico → evidencia → previsión
  → actuación). **Decidido:** artículo de MÉTODO, con Jerez solo como aplicación, y no se envía
  sin validación. La bodega del caso va anonimizada («Bodega A»).
- Descarga de PDF de la WOS: pedida y pausada a mitad (Antonio interrumpió). Desde la terminal,
  Elsevier y MDPI devuelven 403.

### 2. Fase B: motor de alertas (`enolytics/analitica/alertas.py`, nuevo)

Cada serie se compara con **su propia historia**:
- **Ventanas:** los últimos 12 meses y los últimos 3 (estos, frente a los mismos meses de la
  referencia), más los 9 meses previos, solo para el tipo.
- **Referencia:** los 24 meses anteriores.
- **Estadístico:** z = (media − media_ref) / √(τ²/k + σ²/n + τ²/k_ref + σ²/n_ref) (los dos
  últimos términos, la incertidumbre de la referencia, se añadieron el 04/12; ver «Tasa de
  falsas alarmas» más abajo). τ² es la variación real entre
  meses (idea del gráfico p′ de Laney): sin ella, el Marco, cuyas medias mensuales varían 0,115★,
  daría falsas alarmas.
- **Límites:** los de Shewhart, 2σ (atención) y 3σ (alerta), más |Δ| ≥ 0,10.
- **Mínimos:** 20, 10 y 30 reseñas. Sin muestra el estado es «sin datos», no «normal».
- **Contracción de la varianza de cada bodega hacia la del Marco** (30 reseñas ficticias).
  Corrige las falsas alarmas de bodegas con casi todo 5★, que daban σ ≈ 0 y z = −∞.
- **Corte:** el último mes completo. El día 1 el mes en curso tiene una sola reseña.
- **Tipos:**
  - A01, caída reciente;
  - A02, deterioro en el último año (sin muestra reciente);
  - A03, tendencia persistente;
  - A04, en recuperación;
  - O01 y O02, mejora reciente o sostenida.

**Resultados con los datos reales (corte 01/12/2026):**

| Ámbito | Estado |
|---|---|
| Marco | Normal |
| **Delgado Zuleta** | **Alerta A02** (2,95★ frente a 4,90★) |
| Barón | Atención A04 (cae en «Personal y trato», −0,41) |
| Lustau, Osborne, Tradición, Gutiérrez Colosía | Oportunidad (**tras la corrección del 04/12, solo Lustau**) |
| 25 de 41 bodegas | Sin muestra |

**Validación retrospectiva:**
- Delgado Zuleta habría saltado en **atención en abril de 2026 y en alerta desde mayo**, sin
  interrupción.
- *(Cifras anteriores a la corrección del estadístico; las vigentes, en «Tasa de falsas alarmas».)*
  Sobre 495 combinaciones de bodega y mes (2024-2026): 80,6 % normal, 6,1 % atención, 4,2 %
  alerta y 9,1 % oportunidad.

**Integración:**
- **Recomendaciones** (`_recs_alertas` en `recomendaciones.py`):
  - si la nota cae y algún atributo con muestra la acompaña → actuación sobre ese atributo
    (Barón: evidencia fuerte);
  - si no hay ningún atributo al que atribuirla → **regla de precaución**: «Investigar la
    caída de la valoración», solo medidas reversibles (Delgado Zuleta, evidencia moderada);
  - si la nota aguanta pero cae un atributo → aviso por atributo.
- **App:**
  - panel «🚨 Qué ha cambiado» en el **Resumen**: Marco, serie mensual, 8 atributos y
    **número** de bodegas por estado, **sin nombres**;
  - el mismo panel en la pestaña de reseñas de **cada bodega**;
  - parámetros nuevos en la sección 5 de la **Guía** (y su PDF).
- **PDF:** `informe._t` ya traduce «−», «σ» y «′». Antes **se borraba el signo menos**.

**Pruebas:**
- `tests/test_alertas.py`: 10 pruebas, todas pasan. Se ejecutan con
  `python3 tests/test_alertas.py`.
- AppTest: 4 vistas y 42 fichas, **0 excepciones**.

**Pendiente de la fase B:**
- que Antonio la vea en local y decida el commit;
- ~~llevar el «índice mensual» a base 100~~ **Hecho y publicado el 04/12** (rama
  `indice-base-100`): **base fija 2025 = 100** (`alertas.ANIO_BASE_INDICE`; último año completo,
  1.288 reseñas, 4,65★). En el Resumen: 100,5 en los últimos 12 meses y 102,9 en nov 2026; el
  gráfico del Marco pasa a índice. Las fichas de bodega siguen en estrellas (el índice por bodega
  es de la fase C);
- ~~la tasa de falsas alarmas formal~~ **Hecha el 04/12** (ver el apartado siguiente).

### Tasa de falsas alarmas y corrección del estadístico (04/12, portátil)

**Método** (`scripts/tasa_falsas_alarmas.py`, resultado en `datos/procesado/falsas_alarmas.csv`):
para cada serie evaluable hoy (el Marco y 16 bodegas), 2.000 historias **sin cambio real**,
hechas barajando meses reales de su periodo de referencia (bootstrap por bloques de meses: conserva
el volumen, la dispersión y la variación entre meses; no la estacionalidad). Se aplica el motor tal
cual en 12 cortes mensuales seguidos; todo lo que no sea «normal» es falsa alarma. Tarda ~15 min.

**Hallazgo: el estadístico trataba la media de referencia como exacta.** El Marco salía bien
calibrado (lo protegía el cambio mínimo de 0,10★), pero las bodegas no:

| Bodegas (lecturas mensuales sin cambio real) | Antes | Corregido |
|---|---|---|
| Falsa atención o alerta | 7,5 % | **4,3 %** |
| Falsa alerta | 1,5 % | **0,6 %** |
| Falsa oportunidad | 2,8 % | **0,7 %** |
| Bodega estable con algún aviso negativo en un año (mediana) | 29 % | **18 %** |
| … con alguna alerta en un año (mediana) | 8 % | **3 %** |

Marco, corregido: 0,8 % de lecturas con aviso negativo, 0,02 % con alerta y 8 % de años con algún
aviso. El 4,3 % es lo esperable con dos ventanas vigiladas a 2σ.

**Efecto en los datos reales (corte 01/12/2026):**
- Delgado Zuleta sigue en alerta (z = −13); Barón, en atención (A04); Lustau, en oportunidad.
- **Osborne, Tradición y Gutiérrez Colosía dejan de salir como oportunidad.**
- **Validación retrospectiva** (las mismas 495 combinaciones bodega-mes, 2024-2026): 90,1 %
  normal, 4,0 % atención, 2,8 % alerta, 3,0 % oportunidad (antes 80,6 / 6,1 / 4,2 / 9,1). Delgado
  Zuleta salta igual que antes: atención en abril de 2026 y alerta desde mayo.

**Prueba nueva:** `test_tasa_de_falsas_alarmas_acotada` (1.000 historias estables de 5 reseñas al
mes; la fórmula antigua daba 7,2 %, la corregida 3,3 %; el límite es 5 %).

### Regla de persistencia (04/12, decidida por Antonio)

Una señal (atención, alerta u oportunidad) **solo se publica si el mes anterior ya apuntaba en la
misma dirección** (`alertas.PERSISTENCIA`, en `evaluar_serie`). Un solo mes fuera de rango queda
como «señal sin confirmar»: estado público «normal», sin recomendaciones, y en la ficha una frase en
cursiva («… sin confirmar: se publicará si se repite el mes que viene»); en la tabla de atributos,
«Sin confirmar (atención)». El precio: una caída real se publica un mes más tarde. Fila nueva en la
Guía y prueba `test_persistencia_un_mes_no_basta`.

| Simulación sin cambio real (2.000 historias por serie) | Sin regla | **Con regla** |
|---|---|---|
| Bodegas: falsa atención o alerta por lectura | 4,3 % | **2,5 %** |
| Bodegas: falsa alerta por lectura | 0,6 % | **0,4 %** |
| Bodegas: falsa oportunidad por lectura | 0,7 % | **0,3 %** |
| Bodega estable con algún aviso negativo en un año (mediana) | 18 % | **10 %** |
| … con alguna alerta en un año (mediana) | 3 % | **2,5 %** |
| Marco: aviso negativo por lectura / algún aviso en un año | 0,8 % / 8 % | **0,1 % / 1,3 %** |

**Datos reales:** hoy no cambia nada (Delgado Zuleta, Barón y Lustau ya estaban confirmadas por el
mes anterior). Delgado Zuleta en el pasado: abril de 2026 queda «señal de atención sin confirmar» y
la alerta se publica en mayo, como antes. **Validación retrospectiva** (495 combinaciones): 92,3 %
normal, 2,8 % atención, 2,6 % alerta, 2,2 % oportunidad; otro 2,2 % de lecturas, sin confirmar.

## ═══ SESIÓN 2026-12-04 — FASE A DEL SEMINARIO: NIVEL DE EVIDENCIA Y VARIACIÓN INTERANUAL ═══

Primera aplicación del seminario Nexus. El plan acordado tiene cuatro fases:

| Fase | Contenido | Estado |
|---|---|---|
| A | Nivel de evidencia y regla de lenguaje, variación interanual | **Hecha** |
| B | Motor de alertas e índice mensual del Marco | Siguiente |
| C | Subíndices por bodega y previsión | Pendiente; hablar antes con Paula |
| D | Matriz de decisiones del enoturismo | Pendiente; hablar antes con Paula |

La actualización automática del 1/12 funcionó: commit `40f20a8`, 43 reseñas nuevas.

### Nivel de evidencia (`analitica/recomendaciones.py`)

- `Recomendacion` tiene ahora dos campos nuevos:
  - `senales`: los datos propios e independientes que la respaldan;
  - `supuestos`: lo que la acción da por bueno sin haberlo medido aquí.
- `evidencia` se deduce del número de señales: dos o más es fuerte, una es moderada y cero es
  hipótesis. Una regla puede rebajarla, nunca subirla, y `__post_init__` lo impide.
- Las 25 reglas tienen sus señales y supuestos asignados.
- Rebajas declaradas, cada una con su motivo comentado:
  - ingreso por visitante → moderada (muy pocas rutas con dato);
  - transporte público → hipótesis (el dato de llegada en coche es nacional);
  - sello FEV → hipótesis (sin señales).
- Con los datos reales salen:
  - destino: 1 fuerte («Organización y reserva»: IPA + PRCA + DIPA), 11 moderadas y 1
    hipótesis;
  - las 42 fichas de bodega: 31 fuertes, 141 moderadas y 37 hipótesis.
- Dónde se ve:
  - en la plataforma, ●●● / ●●○ / ●○○ en el título de cada tarjeta, y al abrirla en qué se
    apoya y qué se asume;
  - en el PDF de bodega, una línea bajo cada actuación;
  - en la guía PDF, un párrafo que explica el criterio.
- **Regla de lenguaje**: se reescribieron seis frases que afirmaban una causa. Por ejemplo, «es
  un problema estructural» pasó a «la tendencia apunta a…», y se quitó «no es una hipótesis» de
  la recomendación de rutas aéreas.

### Variación interanual (`dashboard/app.py`)

Casi todas las cifras salen de auditorías hechas una sola vez y no tienen con qué compararse.
Solo se añadió donde hay historia:
- **Valoración global** del Marco y de cada bodega: los 12 meses hasta la fecha de corte del
  corpus frente a los 12 anteriores, con un mínimo de 20 reseñas en cada periodo
  (`MIN_RESENAS_INTERANUAL`). Tienen muestra 14 de 42 bodegas.
- **Cruceristas y escalas** frente al año anterior completo.

### ⚠️ Hallazgo: Delgado Zuleta

Su nota histórica es 4,68, pero en los últimos 12 meses ha caído **−1,95**: de 4,91 (43
reseñas) a 2,95 (21 reseñas, 10 de ellas de 1★). Las críticas de 2026 hablan de visitas
canceladas sin devolución, reservas no confirmadas, grupos de unas 60 personas y un cambio de
personal en las visitas. Ninguna recomendación lo detecta, porque comparan con la media
histórica. **Es el caso de prueba de la fase B**: el motor de alertas tiene que hacerlo saltar.

### Pruebas

Se ejecutó la app entera con `streamlit.testing` (AppTest), el Resumen, las 7 inteligencias y
las 42 fichas de bodega. No hubo ninguna excepción y todos los PDF se generaron bien.

### Otros entregables de la sesión

- Guía de instalación en Windows para que **Paula** trabaje en la plataforma:
  `docs/colaboracion/Guia para trabajar en ENOLYTICS - Paula.{md,pdf}`. GitHub hace de punto
  de encuentro, Paula **no** usa la carpeta de Dropbox, y se usa Python 3.11.9.
- Pendiente de Antonio: invitarla como colaboradora en GitHub y compartirle `BIBLIOGRAFIA/` y
  `NORMAS UNE/` en Dropbox en modo «puede ver».

## ═══ SESIÓN 2026-12-03 — SEMINARIO NEXUS (DATOSTURISTICOS.COM) E ÍNDICES SINTÉTICOS ═══

Sesión de estudio, sin cambios en el código. **Nada commiteado**: quedan modificados
`docs/pendientes.md` (enlace al documento del seminario, al principio de «Dashboard y producto»)
y sin seguimiento `docs/aprendizajes_seminario_nexus_dic2026.md` y la carpeta
`SEMINARIO NEXUS DIC 2026/`. Esa carpeta (44 MB, un `.docx` con 18 capturas) **no se debe
commitear**: pesa mucho y el repositorio es público. Al cerrar, `origin/main` estaba al día con
el último commit (`f75d29f`).

### 1. El seminario

Seminario web de Nexus «Datos turísticos powered by IA», impartido por los fundadores de
DatosTuristicos.com. Todo está en `docs/aprendizajes_seminario_nexus_dic2026.md`: la plataforma
(cuadros provinciales con estadística oficial, el IDT con base 100, ranking y z-score, y un PDF
con IA opcional) y su método (escalera información → inteligencia → predicción → recomendación;
alertas estadísticas por serie normal/atención/alerta/**oportunidad**; evidencia
fuerte/moderada/hipótesis; catálogo de factores E01…; objetivos O01–O08; matriz de decisiones
MD01–MD08). El documento compara con lo que ENOLYTICS ya hace y ordena las propuestas: **primero
el motor de alertas**, luego el nivel de evidencia en las recomendaciones y después la fuente de
movilidad del INE (telefonía móvil) para la procedencia real del visitante.

### 2. Índices sintéticos: lo que dicen nuestros datos

A Antonio le interesan especialmente los índices. Antes de proponer nada se miraron los datos.
Correlaciones de Spearman sobre 41 bodegas:

| Par | ρ |
|---|---|
| nota media – sentimiento medio | **0,73** |
| madurez digital – accesibilidad – sostenibilidad (entre sí) | **0,42–0,46** |
| bloque de reputación – bloque de web | **≈ 0** |
| volumen de reseñas – nota | **−0,43** |

**Consecuencia:** no conviene un índice único, sino **subíndices**: reputación (nota y
sentimiento), preparación de la oferta (digital, accesibilidad y sostenibilidad) y visibilidad
(el volumen, aparte, porque en el bloque de reputación anularía la nota). Cada uno llevaría base
100 (100 = media del Marco), posición k/41 y z-score. Hay **7 bodegas con menos de 30 reseñas**
(una con 2): requieren una media bayesiana o quedar fuera del ranking.

**Índice mensual del Marco**, al estilo del IDT: es viable. Desde 2022 entran entre 52 y 310
reseñas al mes (mediana 104). Sería la serie natural del motor de alertas.

**⚠️ Corrección:** el Marco frente a las 37 rutas de ACEVIN **no es viable con lo extraído
hoy**. `visitantes_rutas.csv` solo tiene 6 rutas por año, `ingresos_rutas.csv` 3 y
`oferta_rutas.csv` 37. Ya está corregido en el apartado 5.2 del documento del seminario.

**Cautelas acordadas para discutir con Paula:**
- **Un ranking de bodegas con nombres no debe ir a la vista pública**, porque la app no pide
  login. Cada bodega vería su posición en su ficha, y la vista pública solo la distribución.
- La **robustez**: recalcular con otras ponderaciones y normalizaciones y mostrar el rango de
  posiciones. La referencia es el *Handbook on Constructing Composite Indicators* (OCDE y JRC,
  2008). Puede dar para un artículo o un TFM.

**Siguiente paso propuesto, no empezado (Antonio cerró la sesión):** un prototipo en un script
con salida a Excel, con los subíndices por bodega, el índice mensual y la robustez, **antes de
tocar la app**.

### 3. Sigue abierto desde el 19/11

El plan de Daniela, ya enviado, dice que la plataforma «no desagrega por procedencia». No es
exacto: `app.py` tiene una tabla de menciones y sentimiento hispano frente a internacional,
aunque no el IPA segmentado. Está propuesto corregirlo con una nota a Daniela, y Antonio no ha
decidido todavía.

## ═══ SESIÓN 2026-11-26 — SE CIERRA EL REDISEÑO Y LA PLATAFORMA DEJA DE DORMIRSE ═══

Sesión corta y de cierre: las dos cosas que quedaban apuntadas el día anterior.
Commits `672679c` y `6fded31`.

### 1. Simulador y Guía: las cinco vistas ya hablan el mismo idioma

Eran las dos vistas que no usan pestañas, así que no heredaron nada del CSS del 25/11 y
hubo que tocarlas de verdad.

Se añadió **`estilo.banda(titulo, subtitulo="")`** y su clase `.eno-banda`, y con ella se
convirtieron **nueve secciones**: los cinco encabezados de la Guía (eran `st.subheader`) y las
cuatro palancas del Simulador (eran `st.markdown("#### …")`).

**Por qué un componente y no un selector de CSS más ancho:** vestir todos los `h3` de la vista
habría convertido también el **título de la pantalla** en una banda. Con un componente se decide
sección por sección y no hay sorpresas en pantallas que nadie estaba mirando.

El Simulador solo necesitaba las bandas, porque sus palancas ya son pestañas y por tanto ya
tenían tarjeta. La Guía necesitaba las dos cosas. Comprobado en navegador, sin errores.

**El rediseño queda cerrado.** Portada, 7 inteligencias, bodega individual, Simulador y Guía.

### 2. La plataforma deja de dormirse, y de paso tiene vigilante

Streamlit Community Cloud suspende las aplicaciones que pasan días sin visitas: quien entra ve
una pantalla de «Zzzz» y espera cerca de un minuto. Para un enlace que se pasa a bodegas y a la
administración, eso parece una plataforma rota.

- `scripts/visitar_plataforma.py` — abre la plataforma en un Chromium de verdad y comprueba que
  pinta. Si estaba dormida, pulsa el botón de despertar.
- `.github/workflows/mantener-despierta.yml` — cada **tres días** a las 07:00 UTC. Solo
  `contents: read`: no escribe nada en el repositorio.

**Dos cosas que conviene no volver a aprender:**

**Un `curl` no sirve.** Streamlit cuenta la actividad por **sesiones abiertas**, no por
peticiones HTTP. Hay que cargar la página en un navegador, y de ahí Playwright.

**La aplicación vive dentro de un iframe.** La primera comprobación buscaba el texto
«ENOLYTICS» en la página y **falló con la plataforma perfectamente en pie**. El motivo: en
Streamlit Cloud el cuadro de mando se sirve dentro de un iframe (`…/~/+/`), de modo que el
texto del documento principal sale **vacío** y los `data-testid` no existen en el nivel de
arriba. **Es la segunda vez que se tropieza con esto** (la primera, con un vigilante que se
descartó por poco fiable), así que ahora está escrito en el propio script.

La señal elegida es **`.eno-barra`**, nuestra barra superior. No es capricho: un código 200 no
probaría nada —la pantalla de «Zzzz» también responde 200— y buscar un selector nuestro dentro
del marco demuestra que ha pintado **nuestra portada con nuestra hoja de estilo**. Probado
contra producción: `✓ En pie y pintando (15 s).`

Como efecto secundario, esto es **la única vigilancia automática del proyecto**: si la
plataforma deja de levantar, la tarea falla y GitHub avisa por correo.

**Apunte honesto:** esto mantiene despierta una aplicación en el plan gratuito, que es justo lo
que ese plan pretende evitar. El consumo es mínimo —doce visitas al mes— y es práctica común,
pero si el proyecto crece, lo limpio es el plan de pago o alojarla nosotros.

### 3. Anotado para más adelante: bibliografía de enoturismo en Jerez

Antonio dejó pedido un trabajo nuevo, **sin fecha**: buscar bibliografía académica sobre
enoturismo en el Marco de Jerez y **adaptar los contenidos de la plataforma a esa literatura**.

Por qué importa: hoy los atributos que mide ENOLYTICS, los seis ejes del IPA, las
recomendaciones y el vocabulario de las vistas salen **de los datos y de las normas UNE**, no de
lo publicado sobre el sector. Anclarlos en la literatura hace defendible la elección de
atributos ante Paula, Fernando y los tribunales de TFG. Entra como **insumo del producto**, no
como paper: el norte sigue siendo la plataforma.

Cuando se retome, son dos mitades: (1) la revisión —Scopus, WoS, Dialnet; *enoturismo*, *Marco
de Jerez*, *sherry tourism*, *rutas del vino*; `BIBLIOGRAFIA/` ya existe y está fuera de git— y
(2) la adaptación: cotejar nuestros atributos con los que la literatura considera determinantes
de la experiencia enoturística, y ajustar atributos, textos y recomendaciones donde haya hueco.

### Pendiente al cerrar

- Completar los datos de ficha de **Bodegas Emilio Hidalgo** (piloto): ya no miente, pero está
  casi vacía.
- **Vigilar la pasada automática del lunes 1 de diciembre**, la primera sin nadie delante.
- Sustituir el token de GitHub por uno **con caducidad** (hoy `repo, workflow` y sin caducar).
- RGPD: sigue abierto (punto 0 de «Próximos pasos»).
- Bibliografía de enoturismo (punto 3 de esta sesión).
- TripAdvisor, aparcado.

---

## ═══ SESIÓN 2026-11-25 — UN FALLO DE CLASIFICACIÓN Y EL REDISEÑO ═══

### Primero: la recomendación nueva de Clientes era FALSA

Se retomó por lo que quedó anotado —qué recomendación había aparecido al pasar Clientes de 4 a
5 urgentes— y resultó ser un error introducido por mí el día anterior.

`nlp.idioma.segmento()` decidía con `if not idioma`. Eso distingue mal los nulos: `not None` es
cierto, pero **`not float('nan')` es falso**, de modo que un nulo en forma de NaN caía en el
`else` y la reseña se contaba como internacional. Qué representación llega **depende de la
versión de pandas**: 2.3 conserva `None` y 3.x deja `NaN`. En la máquina de trabajo hay 2.3 y
salía bien; el runner instaló **pandas 3.1** porque el requisito decía «>=2.0», y allí salió mal.

**Consecuencia:** 445 reseñas **sin texto** quedaron como «Internacional». El segmento pasó de
1.750 a 2.445, el porcentaje sin atributo detectado subió del 11 % al 26 % y eso disparó la
regla 7-bis, que pedía ampliar el léxico a más idiomas sobre un problema inexistente. **No dio
ningún error: dio un número distinto**, que es la clase de fallo que más tarda en verse.

**Arreglo en tres capas**, porque con una no bastaba:
- `segmento()` comprueba el **tipo**, no la veracidad del valor. Mismo resultado en 2.x y 3.x.
- `comprobar_coherencia()` **aborta el guardado** si una reseña sin idioma tiene segmento
  concreto. Es la red que faltaba: esto se publicó y se descubrió al día siguiente por azar.
- **pandas fijado por debajo de 3** en `requirements-automatizacion.txt`. Una cadena que se
  ejecuta sola no debe estrenar versión mayor sin que nadie la haya probado.

Datos reparados recalculando el segmento **desde el idioma ya guardado**, sin volver a pasar
langdetect, que no es determinista. Internacional vuelve a 2.000. Regenerado `competidores.csv`
(177 → 153 filas; el k-prototypes lleva `random_state=0`, así que el cambio es del dato).

De paso: el tamaño del corpus estaba **escrito a mano en cuatro sitios** y los cuatro quedaron
mintiendo el mismo día que entró la primera actualización. Ahora sale del dato.

### Después: el rediseño

Antonio pidió un diseño nuevo. Proceso: dos maquetas antes de tocar la plataforma.

1. **Maqueta sobria** (artefacto `LJywEbt9YVNvqFDkD22tw8`) con cuatro paletas y dos niveles de
   intensidad. **Rechazada:** *«los colores son muy tristes»*.
2. Antonio pasó una captura de referencia (panel corporativo tipo *The Trade Desk*). **Maqueta
   de panel** (artefacto `NqQhAFMMipwMVaSVNnt9Ux`) traduciendo ese lenguaje a nuestros datos.
   **Elegida.**

**Llevado a la plataforma:**
- `estilo.css_panel()` **se añade** a `css()`, no la sustituye. La base la usan las cinco vistas
  y reemplazarla de golpe habría dejado pantallas rotas por el camino.
- Tokens nuevos: PIZARRA, CARRIL, LIENZO, TARJETA, AZUL, VERDE_OK, ROJO_MAL. **Los colores de
  los DATOS no se tocan**: SERIES, ESTADO y SECUENCIAL están validados y no dependen del aspecto.
- **Portada** rehecha: seis tarjetas en vez de cuatro `st.metric` sueltos.
- **Las 7 inteligencias**: tarjeta por pestaña y banda de color por sección, hecho **desde el
  DOM** con selectores estables (`data-baseweb`, `data-testid`). Son 1.339 líneas con siete
  pestañas anidadas: reindentarlas daba el mismo resultado con mucho más riesgo.
- **Bodega individual**: lo heredó sin tocar nada, porque también usa pestañas.

### Un fallo viejo que apareció al mirar la pantalla

La ficha de bodega escribía la palabra **«nan»** donde faltaba el dato: «☎️ nan», «Servicios
enoturísticos: · nan» y un enlace a «nan». Un campo vacío llega del CSV como NaN, que es un
float, y `str(NaN)` da «nan», cadena que además es verdadera y pasaba todos los `if`. Resuelto
con `texto_campo()`. Llevaba ahí desde que existe la ficha.

### Cifras nuevas de esta sesión

| | |
|---|---|
| Turista internacional (corregido) | 2.000, no 2.445 |
| Bodegas que contestan alguna reseña | 23 de 41 — **56,1 %** |
| Bodegas que no contestan ninguna | 18 (la cifra vieja, «11 de 41», era de julio) |
| Reseñas de 5★ | 9.341 — 76,4 % |
| Sentimiento medio del destino | 4,18 sobre 5 |

### Pendiente

- Rediseño: faltan **Simulador** y **Guía**. No usan pestañas, así que necesitarán trabajo real
  y no solo CSS.
- Completar los datos de ficha de **Bodegas Emilio Hidalgo** (piloto): ya no miente, pero está
  casi vacía.
- Vigilar la pasada automática del **1 de diciembre**, la primera sin nadie delante.
- Sustituir el token de GitHub por uno con caducidad.
- TripAdvisor, aparcado.

---

## ═══ SESIÓN 2026-11-24 — LA PLATAFORMA SE ACTUALIZA SOLA ═══

Objetivo de Antonio, en sus palabras: *«que enolytics descargue automáticamente cada cierto
tiempo, por ejemplo cada mes, todas las reseñas nuevas y las incluya en el análisis, de forma
que sea una plataforma viva»*. Queda montado de punta a punta y ejecutado por primera vez.

### El corpus, al día

| | Antes | Después |
|---|---|---|
| Reseñas | 10.972 | **12.227** |
| Reseña más reciente | 06/07/2026 | **24/11/2026** |
| Turista nacional (hispanohablante) | 5.090 | 5.650 |
| Turista internacional | 1.750 | 2.445 |
| Respuestas de bodega nuevas | — | 12 |

1.255 reseñas nuevas en 34 de las 40 bodegas. **El ritmo real es de 9 reseñas al día**, no las
4,5 que yo había estimado sobre el promedio histórico: el Marco recibe hoy bastante más que la
media de sus quince años de corpus. Corregir ese dato importa, porque de él sale el coste.

### Coste real de la primera puesta al día

Factura de Outscraper del 24/11: **3.885 reseñas, 10,16 US$**, cubiertos por el saldo de la
cuenta (personal de Antonio). Importe debido: 0,00.

Pero de esas 3.885 solo 1.289 sirvieron: **se descargó tres veces**. Una simulación, la pasada
buena y una tercera lanzada por duplicado. El coste útil fue de ~3,40 $; el resto, aprendizaje.

**Dos lecciones que conviene no repetir.** La simulación NO es gratis: no escribe en el
repositorio, pero la descarga es real y consume cuota. Y pulsar «Run workflow» dos veces lanza
dos descargas completas.

**Proyección:** al ritmo de 270 reseñas al mes son ~0,81 $, y las primeras 500 de cada periodo
de 30 días no se cobran. El funcionamiento normal sale prácticamente gratis.

### Lo que se escribió

La cadena ya existía y cada paso se ejecutaba solo, pero **no se podía actualizar sin destruir
el corpus**: `etl.procesar_y_guardar` SOBRESCRIBÍA `resenas.csv` con lo que trajera el export.
Ese agujero no estaba ni en el backlog y era el motivo real del bloqueo.

- `etl.fusionar_export` — deduplica por `resena_id`; ante un duplicado gana la fila que ya
  estaba, porque lleva anotados idioma y segmento. Refresca la respuesta del propietario
  rellenando huecos, nunca borrando.
- `idioma.procesar_y_guardar(solo_nuevas=True)` — **langdetect no es determinista** con textos
  cortos: una pasada completa reclasificaría reseñas ya correctas y movería las cifras
  publicadas sin que hubiera entrado un solo dato.
- `sentimiento.calcular_y_guardar(incremental=True)` — verificado contra la pasada completa:
  **mismo resultado bit a bit**, 15 s frente a 3 min.
- `ingesta.descargar_nuevas` — API de Outscraper con `cutoff` y `sort=newest`, por place_id.
- `scripts/actualizar_corpus.py` — recorre la cadena; `--simular` enseña qué entraría.
- `.github/workflows/actualizar-corpus.yml` — cron el día 1 de cada mes a las 06:00 UTC.
- Registro de altas (`historial_actualizaciones.csv`), visible en la portada y en la Guía.

### Decisión que NO hay que tocar: nada de `language`

La API admite un parámetro `language`. **No se pasa, a propósito.** Si se indica, Google puede
devolver las reseñas traducidas, y el idioma del texto es justamente lo que separa al visitante
nacional del internacional: una traducción silenciosa convertiría el corpus entero en español y
haría desaparecer el segmento internacional sin que saltara ningún error. Comprobado que el
export original no trae columna de texto original y que el corpus es multilingüe.

### Dos cosas que destapó la primera ejecución real

**Streamlit Cloud recogió el commit del robot pero siguió sirviendo los CSV viejos** — 10.972
reseñas y el aviso de 141 días, con 12.227 ya en el repositorio. Es el comportamiento de
octubre. Sin remedio, la actualización mensual quedaría publicada a medias: los datos en GitHub
y la plataforma congelada, justo lo contrario de lo que se pretende. Ahora **cada pasada
reescribe una línea de `requirements.txt`**, siempre la misma, y eso fuerza la reconstrucción.

**La ejecución duplicada murió al publicar.** No se arregla fusionando: las dos recalculan los
mismos CSV desde bases distintas y el rebase chocaría en cada fichero. Ahora comprueba si la
otra ya publicó el corpus y se retira sin dar un fallo falso.

### Incidencias del entorno, no del proyecto

**El índice de git se corrompió** (`BUG: unpack-trees.c:699`). Se manifestó como ficheros que
reaparecían en commits de los que se habían quitado y un `.gitignore` marcado como borrado
estando intacto. Se arregló borrando `.git/index` y regenerándolo. **Sospecha sin confirmar:
el repositorio vive dentro de Dropbox, que sincroniza también `.git`.** Si se repite, excluir
esa carpeta de la sincronización.

**El token de GitHub necesitó el permiso `workflow`** para poder subir `.github/workflows/`.
Sigue sin fecha de caducidad y con permiso `repo`: **pendiente sustituirlo por uno con
caducidad**.

### Resultado comprobado en producción

La plataforma publicada muestra ya **«Reseñas hasta el 24/11/2026 · 12.227 en total»**, el aviso
de atraso ha desaparecido y la valoración del destino sube de 4,56 a 4,57. Verificado por
captura, no por texto: **sobre Streamlit Cloud, Playwright devuelve el texto vacío**, de modo
que un vigilante que busque una cadena da falsos negativos. Ya ocurrió en octubre y volvió a
ocurrir hoy: la captura es la única prueba válida.

Un efecto que conviene mirar en la próxima sesión: con las 1.255 reseñas nuevas, la inteligencia
de **Clientes pasa de 4 a 5 acciones urgentes**. El motor ha encontrado un problema más y no se
ha mirado cuál.

### Pendiente

- Ver qué recomendación nueva ha aparecido en Clientes tras la actualización.
- TripAdvisor: aparcado a propósito hasta que el circuito de Google lleve meses rodando.
- Vigilar la primera pasada automática del **1 de diciembre de 2026**, que será la primera sin
  nadie mirando.
- Sustituir el token de GitHub por uno con caducidad.
- Comunicado al equipo (Paula y Fernando) redactado para WhatsApp, pendiente de que lo envíe
  Antonio. Incluye el detalle del gasto por si se imputa a la partida de los 4.000 €.

---

## ═══ SESIÓN 2026-11-19 — EL PLAN DE DANIELA, REVISADO PUNTO POR PUNTO ═══
> Antonio: *«vamos a trabajar sobre el TFG de Daniela, sobre su plan de trabajo»*. Releído el plan
> salieron cinco puntos y se trabajaron uno por uno, con un commit cada uno (`2175882` a `37fcdc7`).
> Todo en local: **no se ha hecho push** (ver el riesgo de RGPD).

**1. ✅ «ORGANIZACIÓN Y RESERVA»: EL PLAN LEÍA LOS DATOS AL REVÉS.** Decía que el internacional
«menciona los problemas» de organización cinco veces más. Pero la importancia mide **menciones, no
quejas**, y el sentimiento dice lo contrario:

| Organización y reserva | Nacional | Internacional |
|---|---|---|
| Reseñas que la mencionan | 129 (2,6 %) | 202 (13,3 %) |
| — negativas | 50 (39 %) | 52 (26 %) |
| — positivas | 60 | 129 |
| Desempeño | **3,24** (el peor de la tabla) | 3,70 |

El internacional habla más de ella **y la valora mejor**; quien la sufre es el nacional. **El
proyecto ya lo sabía desde julio** (sesión del 14/07, más abajo) y el plan del 18/11 no lo
recogió. Cae con ello el argumento de la «convergencia con la auditoría web» (sin reserva online
ni inglés → el extranjero se queja): el 5.2 pasa a **pregunta abierta para la estudiante**, con
dos hipótesis que debe contrastar leyendo las reseñas: intermediarios que gestionan la visita del
internacional (crucero, agencia) y sesgo del diccionario (*booking* es neutro; *espera*/*cola* ya
son queja). El guion del Excel repetía el error y traía **cifras de antes de reclasificar el
catalán** (2,7/13,0 y 62,3/44,1): corregido.

**2. ✅ EL PLAN LE DABA HECHAS LAS CONCLUSIONES.** Adelantaba la explicación de instalaciones
(«las catedrales del vino»), la idea central redactada y las recomendaciones de 5.3: justo lo que
el apartado 3 asigna a la estudiante. Ahora el apartado 2 («Punto de partida y aportación
propia») deja los resultados como dato y cierra con **tres preguntas que la plataforma no
responde**: por qué el internacional menciona más la organización y la valora mejor; por qué el
nacional habla mucho más de instalaciones; qué implica una agenda común con distinto peso. Al
escribirlo apareció un hueco: el plan decía que el material permitía leer reseñas por atributo, y
**la hoja `Resenas` no tenía atributos**. Se añade una columna por atributo con el sentimiento,
con autofiltro (verificado: filtrando salen 129/202 y 50/52).

**3. ✅ «NINGÚN ATRIBUTO CAMBIA DE CUADRANTE» AGUANTA, CON UN CASO FRONTERA.** Comprobado de tres
formas. Con medias comunes o propias de cada segmento, nada cambia. Con la **mediana** como umbral,
**Vino y cata del internacional pasa a «Concéntrese aquí»** (desempeño 4,056, a 0,039 del umbral).
Bootstrap de 1.000 réplicas: sin Entorno y viñedo (ya excluido, 37 menciones), algún cambio en ≤ 7 %.
Entra en el plan como comprobación de sensibilidad (3.6), tabla de distancias (4.5) y limitación
(10); en el Excel, hoja «Distancia a umbrales». El bootstrap se queda fuera del plan (excesivo para
un TFG de Turismo) y documentado en el script como respaldo del tutor.

**4. ✅ CALENDARIO: EL FESTIVO ESTABA EN LA SEMANA EQUIVOCADA.** Decía «festivos del 6 al 8» en la
semana 3, pero en 2026 el 6 es domingo y no se traslada: el único festivo es el **martes 8**, en la
semana 4, que era además la sobrecargada (metodología + resultados, 14-18 páginas). Metodología
pasa a la semana 3; la 4 (9-11 dic) queda para resultados. Y se añade lo que faltaba: **lectura
de reseñas en paralelo desde la semana 2**, con notas de lectura en cada entrega, y un epígrafe
3.8 de lectura cualitativa. Muestra de instalaciones: columna `muestra_instalaciones`, 50 al azar
por segmento con semilla fija (dos ejecuciones dan la misma muestra). **Sin confirmar:** si la UCA
declara no lectivo el lunes 7.

**5. ✅ BIBLIOGRAFÍA: 15 REFERENCIAS POR EPÍGRAFE, TODAS CONTRA SU DOI (Crossref).** Faltaban
referencias para 2.1, 2.3 y 2.6, y dos de las cuatro que había no encajaban (Han: robots en
restaurantes; Zhou: competidores hoteleros); fuera también Brandt (1987), que el diseño no usa. La
verificación **sirvió**: dos DOI candidatos de López-Guzmán apuntaban a otros artículos, y Galati
& Galati (2019) figura en Crossref con nombre y apellido invertidos («Francesco, G., & Roberta,
G.»). Martilla y James (1977) queda verificado. Las glosas de contenido se escribieron por título y
conocimiento previo, no leyendo los artículos.

**6. ✅ RELECTURA COMPLETA ANTES DE ENVIARLO (Antonio: *«vamos a repasar el plan antes de
enviárselo»*).** Siete correcciones más:
- ⚠️ **La auditoría web decía lo contrario de lo que afirmaba el plan.** «La mayoría de las bodegas
  carece de reserva en línea y de versión en inglés» es falso: en `auditoria_web.csv` el **66 %
  tiene reserva online** (25 de 38) y el **55 % inglés** (21 de 38); solo 7 carecen de ambas. El
  error venía del 18/11 y se había copiado al guion del Excel. Corregido con las cifras reales.
- **2.7, la laguna:** Liu et al. (2017) y Galati y Galati (2019) sí comparan por idioma o país; la
  laguna se precisa (IPA de reseñas + segmentación por procedencia + enoturismo) y debe confirmarla
  la búsqueda propia.
- **5.1:** «sus corpus están más repartidos» no estaba comprobado → pasa a tarea de la estudiante.
- **Objetivos (1.2):** no recogían la aportación propia (explicar las diferencias leyendo reseñas),
  y el primero lo resolvía el proyecto. Reformulados; orientativos, que los redacte ella.
- **Semana 1:** pedía «índice y objetivos», que el plan ya le da → objetivos en redacción propia,
  requisito académico y nota sobre Bi y Zhang.
- **Tutoría:** «una semana perdida equivale al 20 %» → compromete el bloque de Planificación.
- **4.5:** quitada otra interpretación dada (vino y cata «en el límite de requerir actuación»).
- **Calendario:** arranca el jueves 19/11, día del envío. **Entrega al tutor: viernes 8 de enero**
  (Antonio, 19/11; el plan decía el 4 porque la normativa marcaba «hasta el 6», y Antonio confirma
  que esa fecha no obliga). La Navidad queda del 21/12 al 07/01 para formato y revisión.

**7. ✅ RETOQUES DE ANTONIO Y ENVÍO.**
- **Entrega al tutor: viernes 8 de enero de 2027** (el «hasta el 6» de la normativa no obliga).
- Apartado 1: IP del proyecto (Paula y Antonio) y que Daniela ha sido **alumna colaboradora** suya.
- **Enlace al prototipo** (https://enolytics-feder-uca.streamlit.app, abre sin login) con dos
  avisos: las cifras del TFG son las del Excel; la app muestra nombres de autores, no citables.
  Todas las URL del PDF son enlaces activos.
- **Sin entregas parciales** (decisión de Antonio): calendario orientativo, ella trabaja y consulta.
- **Los gráficos los construye ella**; las cuatro figuras van como referencia. Figuras corregidas
  (solapamientos, leyenda, línea de fuente). Guion del Excel: 1.556 → **1.517** internacionales.
- Bibliografía: **5 lecturas de estudio** (Bi, Zhang, Martilla y James, Azzopardi y Nash, Liu) y 10
  de consulta.
- Archivos: el plan se llama igual en `.md` y `.pdf` (`Plan de trabajo TFG - Daniela.*`) y hay **un
  solo Excel** (`Material TFG - Daniela.xlsx`, lo escribe el script). Se edita el `.md`; el PDF se
  regenera con `md_a_pdf.py --sobrio` (Playwright no está en el Python del sistema: entorno aparte).
- **Enviado el 19/11** desde el Gmail de Antonio (borrador preparado por Claude, revisado y enviado
  por él): plan, Excel y figuras, con la declaración de que se preparó con ayuda de IA bajo su
  supervisión. Cualquier cambio posterior es una versión nueva que habría que reenviarle.

**Estado al cierre del 19/11:** 16 commits locales **sin push** (repo público + nombre de la
estudiante). Siguiente sesión: lo urgente es el **RGPD** (§7, punto 0).

**Otros cambios del día:** nombre completo en el plan, **Daniela Calvario**; «tesis» → «idea
central» (Antonio: *«no es una tesis, es un TFG»*).

**Detalles técnicos:** al retomar, la carpeta de Dropbox estaba **solo en línea** (todos los
archivos a 0 bytes, `.git` incluido) y hubo que marcarla «disponible sin conexión». Playwright, que
necesita `md_a_pdf.py`, **no está instalado** en el Python del sistema; se usó un entorno temporal.
El Python del sistema tampoco tiene certificados SSL (`urllib` falla contra HTTPS; se resolvió con
`certifi`).

**Enviado a Daniela el 19/11** tras la revisión de Antonio: plan en PDF, Excel y las cuatro figuras
de referencia, con la declaración de uso de IA supervisada por el tutor. **Queda abierto:** decidir el push (repo público + nombre de la estudiante) · el lunes 7 de diciembre.

## ═══ SESIÓN 2026-11-15/18 — TFG DE DANIELA: TEMA, PLAN Y MATERIAL; RGPD ═══
> Origen: «definir TFM/TFG asociados», en el backlog desde julio. Commits `16bc982` a `02299f0`.

**1. Guion de TFG sobre ENOLYTICS (`docs/tfg/temas_posibles.md`, 15/11).** El riesgo de cualquier
TFG sobre el proyecto: la plataforma ya calcula lo que el estudiante iba a calcular y el trabajo se
queda en un manual de uso del cuadro de mando. Cada tema necesita una pregunta que ENOLYTICS
**no** responda. Seis temas, con notas para tutores.

**2. Plan de Daniela (Grado en Turismo, convocatoria de febrero de 2027).** La normativa de la
Facultad cambió los supuestos: la entrega al tutor es el **6 de enero** (el plan trabaja con el 4,
porque el 6 es festivo), no febrero; quedan cinco semanas reales. La rúbrica: tutor 60 % en cinco
ítems de 20 % (planificación, organización, redacción, contenidos, conclusiones) y tribunal 40 %
**íntegro sobre la defensa oral** → la profundidad del análisis vale como mucho un 12 %. Requisito
que puede tumbarlo todo: **tener aprobadas las básicas y obligatorias** para defender.

**3. Tema: IPA segmentado por procedencia.** Primero se eligió el contraste frecuencia-vs-impacto;
Antonio lo cambió a la comparación por idioma (*«me parece más una aportación metodológica»*): a
un tribunal de Turismo le encaja mejor una pregunta de gestión de destinos. Luego, a propuesta de
Antonio, **nacional vs internacional** en vez de hispanohablante vs resto: castellano, catalán,
gallego o euskera = nacional. Corrige 39 reseñas en catalán mal clasificadas y acota el sesgo con
un dato citable: solo el **0,87 %** de las búsquedas de vuelo internacionales hacia Jerez proceden
de países hispanohablantes (93.918 de 10.836.376, Dataestur). Umbrales **comunes** a los dos
segmentos; desempeño = sentimiento hacia el atributo, no estrellas.

**4. Material (`scripts/generar_material_tfg.py` → `docs/tfg/daniela/material/`).** Excel
seudonimizado (autor → `V-XXXXXXXX` estable), las dos matrices, la comparación y el guion de
interpretación, más cuatro figuras. Generado por script para que la seudonimización esté
garantizada en el código. **Residuo:** nombres de persona dentro del texto de las reseñas (guías,
firmas); no se borran automáticamente porque un filtro se llevaría *Pedro Ximénez* o *Luis Pérez*.
Regla: sustituir por `[guía]` o `[visitante]` al citar.

**5. Forma.** Registro académico (Antonio: *«no me gusta mucho el estilo»*: el mismo fallo de tono
corregido el 28/10 en la plataforma) y PDF sobrio: `md_a_pdf.py --sobrio` (Markdown → HTML →
Chromium vía Playwright). Estructura desarrollada capítulo a capítulo con epígrafes y extensión.

**6. Indicaciones de Paula para TFG/TFM del proyecto (18/11).** Para contar en la justificación
FEDER de septiembre de 2027: cláusula de financiación en portada, párrafo de encuadre con la
inteligencia a la que aporta (clientes; mercado como secundaria), citación de los datos,
agradecimientos en los dos idiomas y depósito en RODIN. El documento está en `docs/tfg/` porque
aplica a todos los trabajos; el apartado 12 del plan lo concreta para Daniela.

**7. 🚨 RGPD.** Al preparar el extracto se vio que `datos/procesado/resenas.csv` está en un
**repositorio público** (verificado contra la API de GitHub) con 10.971 nombres de autor, texto y
enlace, y en el historial. No se arregló en el momento porque la app enseña el nombre del autor,
hacer privado el repo rompe Streamlit Cloud gratuito y limpiar el historial exige `filter-repo` +
force-push. Plan en `docs/pendientes.md`.

## ═══ SESIÓN 2026-10-28/29 — REGISTRO PROFESIONAL, LOGOS LEGIBLES Y MARCA PROPIA ═══
> Antonio, mirando la app: *«aparecen expresiones que no tienen un marcado estilo profesional y me
> parecen un poco infantiles. Por ejemplo, debajo de Resumen ejecutivo aparece "Lo esencial del
> destino, de un vistazo"»*. De ahí salió un repaso de todo el texto visible, y después dos cosas
> más que fueron apareciendo al mirar la pantalla.

**1. ✅ PASE DE REGISTRO EN TODA LA PLATAFORMA (~75 textos).** Se extrajeron por AST **todas** las
cadenas que llegan al usuario en `dashboard/app.py`, `dashboard/informe.py` y
`analitica/recomendaciones.py`, y se repasaron una a una. Lo retirado, por familias:
- **Títulos en forma de pregunta** → enunciados: *«¿Mejora o empeora con el tiempo?»* → «Evolución
  temporal de la satisfacción»; *«¿Cómo va frente al resto del Marco?»* → «Posición frente al resto
  del Marco»; *«¿Quién busca volar a Jerez?»*, *«¿Qué es urgente mejorar y qué no?»*.
- **Coloquialismos:** *«te diferencia cuando lo bordas»*, *«de lo más flojo»*, *«lo que flojea»*,
  *«hunden la nota»*, *«sube de verdad la satisfacción»*, *«un vacío total»*, *«lo que falta es el
  avión»*, *«el corazón del producto»*, *«no dar competidores al azar»*.
- **Tuteo al lector** → impersonal: *«mira la vista»* → «véase la vista»; *«no esperes que…»*;
  *«léelo como señal, no como veredicto»* → «interprétese como señal, no como resultado concluyente».
- **Primera persona del equipo:** *«un cálculo nuestro»*, *«no afirmamos»*, *«los mercados que ya
  nos buscan»*, *«se refinará cuando lo tengamos»*.
- **Jerga interna:** *«listón»* → umbral (14 sitios), *«Principio de la casa»* → «Criterio
  metodológico», *«el mando muestra el destino, no el camino»*.
- **Énfasis tipográfico:** los tres `👉` y las mayúsculas enfáticas (*«Llegan MÁS cruceristas… que
  TODAS las bodegas juntas»*).
- En el **PDF de bodega**, «EN LO QUE DESTACAS» / «LO QUE FLOJEA» → «FORTALEZAS» / «ASPECTOS A
  MEJORAR», y las secciones en segunda persona («Tu reputación», «Tu grupo competitivo») pasan a
  impersonal.
- Los **emojis funcionales** (🟢🔵🟡 del origen del dato, ⚠️ de cautela) **se quedan**. Los
  **decorativos de los encabezados quedan como decisión abierta de Antonio**, sin tocar.

**2. ✅ LOS LOGOS FEDER, AL ÁREA PRINCIPAL.** Antonio: *«los logos de los patrocinadores se ven
pequeños»*. Y era medible: la banda oficial es de **1330×103 px, proporción 13:1**, y la barra
lateral mide ~235 px → se pintaba a **235×18**. Movida al área principal sale a **1084×84** y se
distinguen los cinco escudos. Estaba en la barra lateral porque era el único sitio común a las
cinco vistas (cada una acaba en su propio `st.stop()`); ahora hay una función
**`pie_institucional()`** que se llama antes de cada parada. Mantiene la guarda `getattr` + `try`
que se puso tras la caída en producción: el pie es obligatorio, pero no puede dejar la app
inservible. Verificado: cláusula presente en las cinco vistas, 0 excepciones.

**3. ⚠️ EL DESPLIEGUE LLEGÓ A MEDIAS, OTRA VEZ.** Tras el push, producción servía el `app.py`
nuevo con el `recomendaciones.py` **viejo** («críticas mudas», «responder es gratis»): la caché de
módulos de Streamlit Cloud vuelve a ejecutar `app.py` pero no reimporta lo ya cargado. Se resolvió
tocando `requirements.txt`, que fuerza la reconstrucción completa. **Es el mismo fallo del
AttributeError de septiembre**, y conviene recordarlo: *cambiar algo fuera de `app.py` exige
reconstruir el entorno o reiniciar la app* (ver §6 del protocolo de equipo).

**4. ✅ AUTOMATIZACIÓN DE RESEÑAS: FRECUENCIA DECIDIDA — MENSUAL.** Antonio preguntó por ello
(*«que el sistema se nutra de reseñas que se generan diariamente»*). Se propuso **mensual en vez de
diaria** y lo aceptó: entre las 41 bodegas entran **~4,5 reseñas al día**, así que una pasada diaria
gastaría 41 consultas de API para traer cuatro reseñas. El plan completo, con las dos piezas que
faltan y las tres decisiones previas, está en `docs/pendientes.md`.

**5. ✅ MARCA GRÁFICA PROPIA (`datos/marca/`).** No había logo de ENOLYTICS: solo el de la UCA y la
banda FEDER, que son publicidad obligatoria y no identifican al producto. El signo es una **copita
de catavinos cuyo contenido es un gráfico de barras ascendente** —*eno* + *lytics* en una sola
imagen—, con las barras recortadas por la silueta del vaso. Se genera con
`scripts/generar_marca.py`, que **importa los colores de `dashboard/estilo.py`** para que el logo no
pueda desviarse de la paleta de la app. Logotipo horizontal e isotipo, en SVG y PNG transparente a
doble densidad, en versión clara y oscura, con su `LEEME.md`.

**Verificación de la sesión:** AppTest en las cinco vistas sin excepciones; PDF medidos con PyMuPDF
(informe 1 página, guía 2, sin desbordes); capturas en navegador real de Resumen, Guía, Simulador,
Bodega, Clientes y Mercado; y producción comprobada a ojo tras la reconstrucción.

**Queda abierto:** los emojis decorativos de los encabezados · la decisión A/B de los precios ·
avisar a Paula de que sus puntos 1-3 ya estaban resueltos · y si la marca nueva entra en la app,
los PDF y las presentaciones.

## ═══ SESIÓN 2026-10-28 — SEGUNDA TANDA DE PAULA + PUBLICIDAD FEDER ═══
> Paula envió un segundo documento (`Nuevas propuestas de mejora de Paula/`) con 16 puntos.
> **Los tres primeros ya estaban resueltos y desplegados desde septiembre** (comprobado en la app
> pública: la tarjeta dice «Ingreso por visitante objetivo», no queda «Idea de Paula» y hay 0
> gráficos con «undefined»). El documento mezcla notas antiguas con nuevas — **avisar a Paula**.
> Quedaban 13 reales. En esta sesión se cierran 9.

**6. ✅ RECOMENDACIÓN RETIRADA: «Ampliar y diversificar la oferta».** Era peor de lo que Paula
detectó. (a) La regla cruzaba **«1.º en visitantes» (ranking sobre 6 rutas) con «7.º en oferta»
(sobre 37)**: universos distintos, comparación inválida. (b) El fondo se invierte: con 111
servicios el Marco está en el **percentil 81** de oferta (mediana 67); solo 6 de 37 lo superan.
(c) La inferencia «más oferta ⇒ más ingreso por visita» no se sostiene: Rioja Alta tiene 112
servicios y 70,0 €/visita; Penedès 250 y 52,0 €; el Marco 111 y 40,4 €. **Correlación −0,12.**
Paula pedía conservarla justificándola por estancia/pernoctaciones, pero ACEVIN solo publica esos
indicadores a nivel **nacional**, no por ruta → no hay dato del Marco que la sostenga, y el
principio de la casa es que una regla se dispara solo si el dato la sostiene. La evidencia útil
pasa a **«Elevar el ingreso por visitante»**, que ahora dice que el líder tiene prácticamente los
mismos servicios: *la diferencia está dentro de la visita*. El aviso gemelo del cuadro de mando,
reescrito. **Recomendaciones de destino: 14 → 13.** Negocios se queda sin ninguna.

**15. ✅ DOS «MEDIAS DEL MARCO» UNIFICADAS.** En pantalla 4,56 (ponderada por reseña) y en el
informe PDF 4,675 (media simple de las 41 bodegas). Las dos correctas, pero el bodeguero veía una
cifra en la web y otra en su informe. **Se adopta la ponderada** en toda la plataforma (decisión de
Antonio): es la que ya salía en portada y es la comparación homogénea —media de reseñas contra
media de reseñas—. El informe ahora rotula «media de todas las reseñas: 4,56». Mismo criterio
aplicado a la **tasa de respuesta**, que tenía idéntico defecto.

**7 y 8. ✅ LOS DOS BUGS DE PDF, UNA SOLA CAUSA.** El rótulo en negrita se escribía con `write()`
—que desplaza el cursor— y después se pedía una celda del **ancho útil completo desde esa
posición**: el texto se componía más ancho que el papel. Medido: la guía llegaba a **599,6 pt en
una página de 595,3**, con **24 de 73 líneas** cortadas. Resuelto componiendo el párrafo de una
sola vez con `markdown=True` de fpdf2, lo que **arregla también la observación 8**: el marcado
`**negrita**` se convierte en vez de imprimir los asteriscos. Verificado: 564,1 pt máximo, 0 líneas
invadiendo y 0 asteriscos en los **dos** PDF.
- 🎁 Efecto lateral: desaparecen **páginas espurias**. El pie antiguo se posicionaba más allá del
  margen de salto automático y generaba una hoja extra. La guía pasa de 3 a 2 páginas y el informe
  de bodega **vuelve a ser de una sola página**, que es lo que promete.
- 🐛 Y de paso: el informe entregaba a las bodegas «**2,6 M** búsquedas de vuelo». Cifra vieja; la
  verificada es 3,25 M. Corregido.

**4, 5, 9, 13. ✅ LENGUAJE INTERNO FUERA DE LA PANTALLA.** Quitadas las citas a la memoria de las
siete pestañas («Objetivo (Memoria Científico-Técnica)» → «Qué mide esta inteligencia»; fuera
«Tabla 1 de la memoria»), el «anexo para FEDER» de la entradilla de la guía, el «Pensado para
entregar a la bodega» (dicho a la propia bodega) y la muestra de ACEVIN duplicada dos líneas
seguidas. Los comentarios del código que citan la memoria **se quedan**, como pide Paula.

**⭐ PUBLICIDAD FEDER — OBLIGACIÓN QUE NO SE ESTABA CUMPLIENDO.** Antonio aportó el documento de
requisitos del Vicerrectorado y el código del proyecto: **FEDER-UCA-2024-A2-27**.
- La plataforma **no tenía ninguna cláusula de financiación ni los logos**. La Resolución de
  23/12/2024 (Resuelve Decimonoveno, d y g) los exige en los medios de difusión.
- Ojo a la distinción: lo que Paula pedía quitar («prioridad FEDER **P4A**» dentro de las
  recomendaciones) **no es la publicidad obligatoria**, es el código de una línea del programa
  usado para justificar un consejo de negocio. Se quita, y se añade lo que sí toca.
- `config.py` centraliza ahora `PROYECTO_CODIGO`, `CLAUSULA_FINANCIACION` (y su versión en inglés
  para publicaciones) y `LOGOS_FEDER`. Logos extraídos del .docx a `datos/marca_feder/`
  (banda oficial: UE · Ministerio de Hacienda · Fondos Europeos · Junta · UCA) con su `LEEME.md`.
- Pintados en: **la barra lateral del cuadro de mando** —a propósito: es el único sitio que se
  renderiza en las cinco vistas; el pie del área principal está al final del script y **solo lo
  alcanzaba la vista de bodega**, defecto que ya existía— y al pie de **los dos PDF**, con el salto
  de página desactivado para que no se separen de los logos.
  > ⚠️ **Rectificado al día siguiente (29/10):** en la barra lateral los logos salían a 18 px de
  > alto y no se distinguían. Se sacaron al área principal con `pie_institucional()`. Ver la
  > sesión de abajo.

**11, 14 y 16. ✅ EL BLOQUE DE COMPETIDORES.**
- **11.** El encabezado era fijo («Tus competidores directos») y el contenido cambia de bodega a
  bodega: González Byass no tiene **ningún** rival de núcleo. Pasa a **«Tu grupo competitivo»** —
  verdadero siempre— y debajo una línea dice cuántos son de núcleo o, si no hay, que **ninguna es
  un rival directo**. Cambiado en los **dos** sitios: pantalla e informe PDF.
- **11 bis.** El pie del mapa prometía «las líneas separan los cuatro tipos» y la leyenda solo
  enseñaba los que tenían a alguien. Ahora salen **siempre los cuatro**, con **(0)** los vacíos:
  que una bodega no tenga rival directo es información y antes se perdía en silencio.
- **14.** «recursos (**lo que ofreces**)» definía el constructo por cómo se mide. En Chen los
  recursos son lo que la empresa **posee** —incluidos intangibles: marca, patrimonio, soleras—,
  y lo que medimos (servicios, certificación FEV, madurez digital) es el proxy. Pasa a
  **«recursos (con los que cuentas para competir)»**, en pantalla y en el PDF.
- **16.** El globo del mapa enseñaba la columna interna `icono=` y los nombres de los ejes con sus
  flechas, con los números desnudos. Ahora se compone a mano: nombre, tipo con su explicación y
  las dos distancias rotuladas.

**12. ✅ EL AVISO DEL SIMULADOR, UNO POR PALANCA.** El ejemplo del paréntesis era el de
Monetización y se leía igual en las cuatro pestañas. Peor aún: en *Respuesta a críticos*
contradecía al recuadro de debajo, porque esa palanca **no aplica ningún modelo** — es una cuenta
exacta. La frase general («proyecta un escenario, no predice el futuro») se queda fija arriba y
cada pestaña abre con el aviso de SU cuenta.

**10. ✅ EL UMBRAL QUE FALTABA.** Documentado en la guía el **mínimo de 5 menciones**
(`reputacion.MIN_MENCIONES`) para que un aspecto **aparezca** en la ficha, distinguiéndolo
explícitamente del de **8** (`nlp.MIN_MENCIONES`), que decide si se **publica la nota**. Son dos
listones distintos y se prestaban a confusión.

**Los 13 puntos reales de la lista de Paula quedan cerrados.**

**Verificación:** AppTest sin excepciones en las cinco vistas; cláusula presente en las cinco;
PDF medidos con PyMuPDF antes y después; capturas revisadas.

## ═══ SESIÓN 2026-09-03 — LAS 10 OBSERVACIONES DE PAULA, APLICADAS ═══
> Segunda entrega de Paula (**«Preguntas y observaciones pendientes»**, guardada en
> `Propuestas de mejora - Paula/04_preguntas_y_observaciones.{html,md}`): diez puntos salidos de
> **usar** el cuadro de mando. No son piezas nuevas, son arreglos sobre lo que ya hay.
> **Las diez quedan aplicadas y verificadas en un navegador real** (Playwright + AppTest).

**LOS DOS ERRORES**

**4. ✅ La vista de bodega reventaba con el filtro de localidad vacío** (`IndexError` en el
`.iloc[0]`). Arreglado en los tres niveles que pedía Paula: (1) guarda `df_f.empty` con mensaje
en vez de traceback; (2) **filtro vacío = todas**, que es lo que cualquiera espera; (3) el filtro
**se ve desde la vista** — línea «Filtrando por: … · Quitar filtro» (`aviso_filtro_localidad()` +
clase `.eno-filtro`), porque el fondo del asunto no era de código sino de recorrido: el filtro
vive en la barra lateral pero decide lo que la vista puede enseñar.

**5. ✅ Una bodega con dos localidades contaba como localidad nueva.** `Viña La Torre` guarda
«El Puerto de Santa María / Jerez de la Frontera» y el texto compuesto era una categoría más.
Nuevo `separar_localidades()`: el filtro se construye sobre los valores ya separados. **7
localidades reales en vez de 8**, y La Torre sale en las dos (**Jerez pasa de 21 a 22**).
Verificado: filtro vacío → 42 bodegas sin excepción; Jerez → 22 con La Torre; El Puerto → 4 con
La Torre.

**LAS OCHO OBSERVACIONES**

**1. ✅ Las recomendaciones salían dos veces y ya se habían descuadrado (14 ≠ 12).** La lista
priorizada queda **solo en el Resumen ejecutivo**; en Las 7 inteligencias, cada pestaña cierra
con **las suyas** (`recomendaciones_inteligencia()`), junto al dato que las justifica. El reparto
lo hace la propia recomendación, que ya declaraba su inteligencia. Comprobado que **suman 14**
(Clientes 5, Mercado 3, Tecnológica 3, Negocios/Económica/Sostenibilidad 1). Competidores no
tiene ninguna en el motor de destino → mensaje honesto en vez de hueco.

**2. ✅ «Categoría SEGITTUR: Sostenibilidad» en la pestaña Económica.** El dato es correcto (Tabla
1 de la memoria), no se toca: se añade la aclaración *«En SEGITTUR, la sostenibilidad incluye el
pilar económico y social, no solo el ambiental»* **fuera del desplegable**, porque cerrado lo
único que se veía era el título.

**3. ✅ «Cómo leer los datos» salía tres veces.** Separado **recordatorio** de **explicación**:
`leyenda_origenes()` pasa a ser **una línea siempre visible** con los tres puntos; y en la guía se
**funden las secciones 1 y 5 en una**, con los tres colores como encabezado y las fuentes colgando
de cada uno. `FUENTES_GUIA` pasa a llevar la **clave de origen** en vez del emoji. Así se ve lo
que antes quedaba escondido: **el ámbar no tiene fuentes** porque no es un origen, es un cálculo
nuestro.

**6. ✅ La tarjeta «Media nacional» comparaba al revés.** La comparación cuelga ahora de la tarjeta
**a la que se juzga**: «Ingreso por visitante 40,4 € · ↑ +3,4 € vs media nacional», y «Media
nacional 37,0 €» queda limpia. Y el aviso de brecha dice las dos verdades juntas: *por encima de
la media de las rutas españolas y a 29,6 € del líder*.

**7. ✅ «Diferencia por visitante» enseñaba el objetivo.** Renombrada **«Ingreso por visitante
objetivo»** en el Simulador: el rótulo nombra el número grande y la flechita responde sola.

**8. ✅ El «undefined» de los gráficos — LA CAUSA NO ERA LA QUE PARECÍA.** No era el título de la
leyenda sino **el del gráfico**: `estilo.figura()` fijaba `title` con fuente y posición **pero sin
texto**, y Streamlit pinta ese hueco como el texto literal «undefined». Comprobado en navegador
real con un banco de pruebas: falla con el objeto sin `text` y también con `text=None`; **solo la
cadena vacía lo evita**. Un arreglo de una línea (conservar el título que traiga la figura) mata
los **29 casos** que había. `estilo.figura()` gana además `titulo_leyenda` y `ejes`. De paso, el
**mapa de Kamensky** recupera los rótulos de sus ejes —que la función borraba, dejándolo en
números sueltos entre 0,16 y 0,3— y estrena leyenda «Tipo de competidor».

**9. ✅ Apunte interno en pantalla.** Fuera el «Idea de Paula (propuesta de mejora, Pieza 3)» del
pie del Simulador; se queda la línea de los modelos. Barrido: no hay más apuntes internos en la
interfaz.

**10. ✅ Umbrales documentados.** Nueva **sección 5 de la guía** (y del PDF), en los dos bloques que
pedía Paula: los que **tienen base metodológica** (8 menciones, 0,10★, 0,07, ±0,20 de Kano, 10
casos/variable, 20 caracteres) y los que son **criterio del equipo** (0 %·5 críticas, 15 %·10,
3 bodegas·50, 10 €, 20 % sin zoom, 80 % reserva online, 75/60 % transporte). **Los valores se leen
de las constantes reales** (`nlp.MIN_MENCIONES`, `ipa.BANDA_INDIFERENCIA…`), para que la guía no se
desincronice. No se ha cambiado ningún umbral: solo se dice cuál es cada cosa.

**HALLAZGO PROPIO DE LOS BARRIDOS QUE PAULA PEDÍA**
- **Otra tarjeta invertida como la 6**, que ella no había visto: en *Cruceros*, «Visitantes a
  bodegas del Marco» llevaba de delta `n_cruceristas − n_bodegas`. Al ser positivo salía **flecha
  verde**, o sea lo contrario del aviso rojo de justo debajo. Corregido a `n_bodegas − n_cruceristas`.
- `.iloc[0]` sobre tablas filtradas: revisados los 30 usos; el único sobre una tabla que el
  usuario puede vaciar era el de la observación 4. Los demás están guardados.

**Verificación:** AppTest sin excepciones en las 5 vistas + los casos del filtro; barrido con
Playwright de las 5 vistas y sus 11 pestañas → **0 gráficos con «undefined»**; PDF de la guía
regenerado con la firma nueva; capturas revisadas.

**11. ✅ EL FILTRO DE LOCALIDAD, A SU SITIO (pregunta de Antonio al hacer el repaso: «en la
pantalla principal hay un filtro por localidad, ¿tiene sentido?»).** No lo tenía. Estaba en la
barra lateral, o sea a la vista en las cinco vistas, pero de todo lo que hay en pantalla solo
movía **tres cosas**: la tarjeta «Bodegas», el mapa/directorio de Negocios y el desplegable de la
ficha. Lo demás **no se puede** filtrar por localidad: visitantes e ingresos son de ACEVIN para el
Marco entero, la valoración sale de las 10.972 reseñas y las recomendaciones son del destino. El
efecto era una **trampa de lectura** en la portada: con «Jerez» puesto se leía *«Bodegas 22 ·
Visitantes 425.652»*, cuatro tarjetas en fila donde una hablaba de Jerez y tres del Marco sin
decirlo — el mismo patrón de contexto engañoso de la observación 6. Decisión de Antonio:
- El filtro es **de navegación, no analítico** → se saca de la barra lateral y se pinta **dentro
  de las dos vistas donde hace algo** (`selector_localidad()`): la ficha de bodega, al lado del
  desplegable, y el mapa/directorio de Negocios. Vacío = todas, con marcador «Todas las
  localidades», así que va compacto.
- La tarjeta **«Bodegas» dice siempre 42**, el censo del Marco, como sus tres compañeras de fila.
- Efecto lateral bueno: al vivir el filtro dentro de la vista, la observación 4 de Paula («que el
  filtro se vea desde la vista») queda resuelta de raíz, y sobran el aviso «Filtrando por…» y su
  clase CSS `.eno-filtro`, que se retiran.
- Verificado con AppTest: filtro presente **solo** en Bodega individual y 7 inteligencias; el
  Resumen, el Simulador y la Guía ya no lo tienen. «Bodegas» = 42 siempre. Jerez → 22 bodegas con
  Viña La Torre dentro.

## ═══ SESIÓN 2026-07-22 — SIMULADOR (Pieza 3), CABECERA «FILO DE VINO» Y PRECIOS DE VISITA ═══
> Se cerró la 3.ª pieza de Paula, se aligeró la cabecera (Opción A de Paula) y se abrió una
> **vía de datos nueva: el precio de las visitas** (el hueco que el motor de competidores esperaba).

**1. ✅ PIEZA 3 — SIMULADOR «¿y si…?»** 5.ª vista **🎛️ Simulador** con banner fijo *"proyecta un
escenario, no predice el futuro"*. Cuatro palancas con cifra base **real** y cálculo explícito:
💶 Monetización (ingreso/visitante → ingresos; 40,4→55 € = +6,2 M€), 🚢 Cruceros (% de 624.540
cruceristas → visitantes+€; 5% = +31.227), ⭐ Respuesta a críticos (contestar de las 590 ≤2★ sin
respuesta → tasa; **KPI de gestión, NO predicción de estrellas**), 🎯 Calidad percibida (subir un
atributo recoloca en el mapa IPA con umbrales fijos; «Organización» +0,6 cambia de cuadrante).
**Las 3 piezas de Paula quedan COMPLETADAS.**

**2. ✅ FIX — La vista Guía arrastraba la ficha de bodega** (le faltaba `st.stop()`; la sección de
Bodega es el `else` final del árbol de vistas). Añadido `st.stop()` al final de la Guía.

**3. ✅ CABECERA «FILO DE VINO» (Opción A de Paula).** Los dos bloques marrones oscuros apilados
(marca global + título de sección) pesaban demasiado. Ahora **una sola cabecera clara por página**:
fondo albariza, filo degradado de la escala del vino (fino→PX) de 6 px arriba, marca ENOLYTICS
discreta + título de sección con barra oloroso. En `estilo.py` (`.eno-hero` + `hero()` reescrito,
constantes MARCA/TAGLINE) y `app.py` (cabecera única tras conocer `rol`, dict `_CABECERAS`; se
quitó la cabecera global oscura y los `hero()` duplicados de Guía y Simulador).

**4. ⏳ PRECIOS DE LAS VISITAS (dato nuevo, a raíz de una pregunta de Antonio).** Enfoque **híbrido
con humano en el bucle**, NO scraper a ciegas. Módulo `enolytics/ingesta/precios.py`: recorre la web
propia de la bodega, localiza páginas de visitas/reservas y extrae importes en € **con su contexto**
y nivel de confianza (alta si hay palabra visita/cata cerca), con filtro de ruido de tienda; marca
las webs SPA que no puede leer. Reutiliza `navegador.obtener_html`.
- Lote sobre 38 webs → `datos/procesado/precios_experiencias_candidatos.csv` (148 candidatos, 85
  confianza alta, **19 bodegas `ok`**; estados: 19 ok / 14 sin_precio / 4 spa / 1 fetch_error).
- SPA y sin-precio-en-HTML (W&H, Osborne, Argüeso, Díez Mérito, Álvaro Domecq, Gutiérrez Colosía,
  Luis Pérez) resueltas por **WebFetch/WebSearch** de su página oficial → seed curado
  `datos/procesado/precios_experiencias.csv` (13 experiencias con precio + fuente/método/confianza;
  4 «a consultar»: Rey Fernando, Coop. Albarizas, Halcón, Viña El Carmen). **Antonio validó W&H.**
- **Precios de referencia:** entrada ~15 €, estándar 20-35 €, premium 50-98 €, alta gama hasta 315 €
  (Tradición, candidato a confirmar). W&H 25-80 €, Osborne 25/70 €, Barbadillo 5-120 €.
- **Informe visual** publicado como artefacto (identidad «filo de vino»): cobertura, mapa de precios,
  tabla verificada, candidatos, método. Hallazgo con valor de producto: **entrada barata (~15 €) ↔
  baja monetización (40,4 €/visitante)** = el margen que dibuja el simulador.
- **NO cableado al dashboard todavía** (decisión pendiente de Antonio). Los precios «media» y los
  candidatos del scraper están **sin verificar por el equipo**; principio de la casa: no publicar
  dato no confirmado. Opciones planteadas: **A)** cablear solo la ficha de bodega con lo de
  confianza «alta»; **B)** esperar a que el equipo verifique y cablear las 4 integraciones (ficha,
  «Precio y valor» real, dimensión precio del motor de competidores, palanca del simulador).

**PENDIENTE al retomar:** decidir A/B sobre el cableado del precio; verificación del CSV curado por
el equipo; cuestionario para las «a consultar». Todo lo demás subido y verificado (AppTest + captura
del diseño). Propuestas de Fernando aún por llegar.

## ═══ SESIÓN 2026-07-21/22 — CO-OCURRENCIAS + PROPUESTAS DE PAULA (Piezas 1 y 2) ═══
> Sesión centrada en la **propuesta de mejora de Paula (IP)** para convertir el dashboard en producto.

**0. GRAFO DE CO-OCURRENCIAS (método co-word, idea de Antonio).** `analitica/coocurrencia.py` +
grafo de red en la pestaña Clientes ("¿De qué habla junto el visitante?"). Bruto + equivalencia de
Callon (normalizado); capa positivo/negativo. Solo a nivel de DESTINO (bodega = v2 pendiente).

**1. PROPUESTA DE PAULA** (3 piezas + datos + temas de memoria). Guardada: mockups originales en
`Propuestas de mejora - Paula/` (3 HTML + README) y resumen accionable en `docs/pendientes.md`
(sección "⭐ PROPUESTAS DE PAULA"). Las 3 piezas: informe PDF por bodega, guía, simulador.

**2. ✅ PIEZA 1 — MOTOR DE COMPETIDORES DIRECTOS + INFORME PDF.**
- `analitica/competidores.py`, fiel a **Zhou et al. (2026)**, IJHM (`BIBLIOGRAFIA/Zhou_2026_IJHM.pdf`):
  rasgos por bodega → **K-prototypes** (`kmodes`) para identificar → **Kamensky** (core/sustituto/
  marginal/potencial) con **distancia de Gower** en dos ejes: **Mercado** (perfil de sentimiento +
  nota + ubicación haversine + % internacional) y **Recursos** (servicios one-hot + FEV + madurez
  digital + tamaño). NO es Chen 1996 (eso se supuso al principio; se corrigió al leer el paper).
- Decisiones (Antonio): v1 sin precio; 37/42 bodegas viables (≥4 atributos+GPS+servicios), a las
  5 pobres mensaje honesto; k=3 por silueta; umbrales por mediana. Cara validada (Barbadillo→
  Osborne/Lustau/GB; Tradición→premium). Precalculado a `competidores.csv`.
- Dashboard: pestaña **🥊 Competidores** (lista + mapa de terreno de Kamensky + cita de Zhou).
- **Informe PDF** `dashboard/informe.py` con **fpdf2** (puro Python; weasyprint NO vale en Cloud).
  Botón "Descargar informe (PDF)" en la ficha (pestaña Recomendaciones). 1 página, identidad caoba,
  estructura de Paula (Parte A/B). `fpdf2` SÍ entra en requirements.txt.

**3. ✅ PIEZA 2 — GUÍA DE USO / METODOLOGÍA.** 4.ª vista **📖 Guía y metodología** (5 secciones, casi
generada de `config.ORIGENES_DATO` y `OBJETIVOS_INTELIGENCIAS`) + **PDF descargable**
(`informe.generar_guia_pdf`) = anexo de metodología FEDER.

**4. ✅ PIEZA 3 — SIMULADOR "¿y si…?"** 5.ª vista **🎛️ Simulador «¿y si…?»** con banner fijo
*"proyecta un escenario, no predice el futuro"*. Cuatro palancas, cifra base **real** de la
plataforma y cálculo explícito con su supuesto lineal: **💶 Monetización** (ingreso/visitante →
ingresos; 40,4 €→55 € = +6,2 M€), **🚢 Cruceros** (% captación de 624.540 cruceristas → visitantes+€;
5% = +31.227), **⭐ Respuesta a críticos** (contestar de las 590 ≤2★ sin respuesta → tasa de
respuesta; **KPI de gestión, NO predicción de estrellas**), **🎯 Calidad percibida** (subir un
atributo → recoloca en el mapa IPA con umbrales fijos y dice si cambia de cuadrante; «Organización»
+0,6 cambia de cuadrante). Reutiliza ACEVIN/Dataestur/reseñas/PRCA-IPA. Verificado con AppTest.

**Las 3 piezas de Paula quedan COMPLETADAS** (informe → simulador → guía). Todo subido y verificado
(AppTest + PDFs revisados en imagen). Reboot en Streamlit para verlo en vivo.

## ═══ SESIÓN 2026-07-18 — PRCA AL DASHBOARD, KANO, GASTRONOMÍA (LDA) Y MEJORAS DE UX ═══
### (Antonio: conectar PRCA, abordar Kano, cobertura de modelos, LDA→Gastronomía, y repaso de UX)
> **Sesión larga y muy productiva.** El dashboard pasó de *potente pero abrumador* a *potente y
> usable*, con el análisis por fin coherente (todo por sentimiento + importancia por impacto).

**1. PRCA CONECTADA AL DASHBOARD.** El IPA del destino y el de las 16 bodegas con muestra usan ya
la importancia por IMPACTO (no la frecuencia). **El consejo invertido dejó de llegar al usuario:**
«Precio» y «Organización» aparecen en *«Concéntrese aquí»*. Respaldo al IPA clásico donde no hay
muestra, con aviso. `ipa_desde_prca()` en app.py; recomendaciones adaptadas (`_menciones()`,
`_por_impacto()`) para no mostrar "0 menciones" al ser la importancia una fracción.

**2. KANO → ESPECTRO HIGIENE↔DELEITE.** La clasificación absoluta de Kano NO es rescatable (efecto
techo: 78,7% de cincos → todo "Básico"). Probada la **regresión ordinal** (arreglo estándar):
mueve solo 1 de 7. Pero el **orden relativo de λ es robusto** (Spearman 0,79 entre OLS y ordinal),
así que se muestra un **espectro relativo higiene↔deleite**, no las 3 cajas. `figura_perfil()` +
columnas `perfil`/`perfil_pos`/`lambda_ordinal` en `prca_kano.csv`. Destino: Precio = higiénico,
Entorno = deleitador. **Cruce potente:** alto impacto + higiénico (Precio) = arréglalo pero no
diferencia; deleitador = palanca de diferenciación. Se muestra en destino Y en bodega.

**3. DIPA POR BODEGA** (`dipa_bodega`, min 8 reseñas/año/atributo, ≥2 años): útil en 18 bodegas.

**5. ✅ SOLO MÉTODO BUENO + COHERENCIA AL 100% (cierre del 18/07):**
- Se elimina el respaldo por frecuencia: el análisis de atributos de bodega (IPA/perfil/IPCA/
  DIPCA) solo se muestra si hay muestra PRCA (16 bodegas); las 24 sin muestra reciben un mensaje
  honesto y conservan reputación y reseñas. Motivo: mediana de 26 reseñas, ninguna cerca de 140.
- **IPCA y DIPCA migrados al SENTIMIENTO** (antes estrellas), comparando contra el RESTO del Marco
  (no el todo, que incluía a la bodega). Banda recalibrada a 0,07. Brecha de «Organización» en
  Barbadillo: −0,66 → *«Actuar»*.
- **DIPA migrado al sentimiento** (`evolucion_sentimiento`) en destino y bodega.
- **Panel hispanohablante vs internacional**: la nota pasó de estrellas a sentimiento.
- 📋 **Auditoría final:** ningún rendimiento POR ATRIBUTO usa ya estrellas. Las estrellas que
  quedan son notas GLOBALES (satisfacción general) y recuentos de mención — legítimas.

**4. 📋 COBERTURA DE MODELOS VERIFICADA EN CÓDIGO (para la memoria):**

| Modelo | Destino | Bodega |
|---|:---:|:---:|
| **IPA** | ✅ | ✅ |
| **DIPA** | ✅ | ✅ (18 bodegas con historia) |
| **IPCA** | ➖ no aplica (es bodega-vs-Marco) | ✅ |
| **DIPCA** | ➖ no aplica | ✅ |
| **Kano/perfil** | ✅ | ✅ (16 bodegas con muestra) |

- **IPCA/DIPCA a nivel de destino NO existen y NO es un fallo:** son competitivos por definición
  (una bodega contra el resto del Marco). Comparar el Marco con OTRAS rutas (Rioja, Ribera) exige
  el corpus de reseñas de esas rutas → backlog (Outscraper de pago).
- Todo se ejecuta EN LOCAL y deja CSV; el dashboard solo lee. Estado: subido, `cb87ffa` y
  siguientes. **Pendiente Reboot en Streamlit.**

**6. 🍽️ GASTRONOMÍA = 8.º ATRIBUTO, descubierto con LDA.** Corrimos un **LDA exploratorio**
(sklearn, sobre las 4.882 reseñas en español) para ver qué temas emergen. Confirmó los 7 atributos
y **destapó la gastronomía**: aparece en el **11%** de las reseñas (más que Precio, Organización o
Entorno) y no la medíamos. Como Zhang et al. (2021): LDA propone, el humano depura. Añadido
«Gastronomía y restauración» con léxico multilingüe validado (descartada "menu" por polisémica).
Pipeline regenerado (sentimiento + PRCA). Hallazgo: 747 menciones, desempeño 3,88 (3.º peor),
higiénico. Bodegas con PRCA: 16 → 14 (al subir a 8 atributos sube el mínimo de muestra).

**7. 🔒 VERSIONES FIJADAS** en `requirements.txt` (`streamlit==1.52.2`, pandas/plotly acotados):
`use_container_width` (25 usos) está deprecado y Streamlit Cloud podía romper el dashboard al
actualizar solo. Deuda anotada: al subir Streamlit, migrar a `width="stretch"`.

**8. 🎯 MOTOR DE RECOMENDACIONES AL DÍA** (usa ya PRCA/perfil/sentimiento/Gastronomía):
- 🐛 Bug: la acción del "peor atributo" estaba hardcodeada a "revisar la reserva"; ahora
  `ACCIONES_ATRIBUTO` da acción **específica por atributo** (verificado con Gastronomía).
- Nueva regla **palanca de diferenciación** (deleitador): dónde se PUEDE destacar, no solo dónde
  se falla. La regla de bodega usa el perfil (higiénico/deleitador).

**9. 🎨 CUATRO MEJORAS DE UX** (a raíz de un repaso "en la piel del usuario"):
1. **Recomendaciones de bodega CONSOLIDADAS por atributo**: antes un mismo problema salía hasta 3
   veces (IPA + IPCA + DIPCA); ahora **una sola tarjeta** que teje las señales. Barbadillo: de 7 a 4.
2. **Jerga fuera**: títulos en lenguaje llano (*"¿Cómo va frente al resto del Marco?"*), sigla en
   cursiva secundaria.
3. **Ficha de bodega más corta**: los 5 gráficos van en un desplegable *"🔬 Ver el análisis por
   atributos"*; arriba queda lo esencial (qué hacer + reputación).
4. (La consolidación también alivia el exceso de recomendaciones.)

### ✅ ESTADO AL CIERRE (último commit `fb2a9db`)
- Todo subido y verificado (compila + AppTest ejecuta las 3 vistas sin excepciones + datos íntegros).
- **8 atributos** recorren los 5 modelos; ningún rendimiento por atributo usa estrellas.
- **Pendiente Reboot en Streamlit** para ver lo último en vivo.
- Próximos pasos abiertos (producto): empleo turístico (Dataestur, victoria rápida); LDA sobre
  inglés/otros idiomas; y las mejoras que surjan de seguir usándolo. **El norte es la plataforma,
  no el paper** (ver memoria [[enolytics-objetivo-producto]]).

## ═══ SESIÓN 2026-07-17 — AUDITORÍA METODOLÓGICA, ARREGLOS Y **PRCA MONTADA** ═══
### (Antonio: "me preocupa cómo hemos medido nosotros la importancia y el rendimiento")
> **La sesión más importante del proyecto hasta la fecha.** Se auditó cómo medimos, se leyeron
> los 3 papers de `BIBLIOGRAFIA/`, se eligió método (Zhang 2021), se corrigieron 3 defectos del
> producto (uno era un **crash en vivo**) y **se montó el sentimiento por atributo + la PRCA**.
> **El consejo invertido está resuelto en el código; falta conectarlo al dashboard (paso 1).**

### 0. 📄 EL PAPER DE LA CARPETA BIBLIOGRAFIA
**Han, W., Zhang, C., Zhang, Y.C., Raab, C. y Chen, Z. (2026), "How do robots reshape restaurant
service attributes? – Evidence from online reviews", *IJCHM*, DOI 10.1108/IJCHM-01-2026-0071.**
38.736 reseñas de Yelp, 76 locales, antes/después de robots. **Su pipeline ES el nuestro**
(reseñas → NLP → atributos → sentimiento → IPA), pero mejor en dos puntos. Nos da: plantilla
metodológica publicable, arreglo de nuestro talón de Aquiles y un hueco de literatura.
- ⚠️ El PDF **NO se sube a GitHub** (repo público, copyright de Emerald, y el pie lleva
  incrustado un token de la suscripción de la UCA). `BIBLIOGRAFIA/` está en `.gitignore`.

### 1. 🚨 EL HALLAZGO INCÓMODO: NUESTRO DESEMPEÑO NO MIDE EL ATRIBUTO
Antonio preguntó y tenía razón. `tabla_importancia_desempeno()` define *desempeño = nota media
de las reseñas que mencionan el atributo*. **Pero las estrellas son de la VISITA ENTERA.**
- **Pruebas medidas en nuestro corpus:**
  - De las **96 reseñas que se quejan explícitamente del precio, el 44% tiene 4-5★** — y a todas
    les asignamos su nota global como "desempeño del precio". Ejemplo real: *"it is expensive but
    a special place"* con 5★ → desempeño del Precio = **5,0**.
  - **Los 7 atributos se apiñan entre 4,00 y 4,71** en torno a la nota global (4,573), σ = **0,288**.
    **Esa compresión es la huella del sesgo:** no medimos 7 atributos, medimos 7 veces casi la
    misma nota global.
- **Qué implica:** «Organización y reserva = 4,00★» no es "qué tal funciona la organización",
  sino "la satisfacción global media de quien la mencionó". El **orden probablemente aguante**,
  pero **el número no mide lo que decimos**. Es lo que tumbaría el paper en revisión.
- ✅ **Verificado que NO hay además un error numérico:** el DIPA solo usa desempeño y el IPCA
  compara importancia solo dentro de la misma bodega. No se comparan recuentos entre corpus de
  distinto tamaño. La debilidad es conceptual, no un fallo de cálculo.
- ✍️ **Cautela escrita en el propio código** (docstring de `tabla_importancia_desempeno()` y
  cabecera de `analisis.py`), para que nadie del equipo cite esos números sin saberlo.

### 2. 🎯 UN SOLO ARREGLO RESUELVE TODO → NUEVA PRIORIDAD 1
Con **sentimiento por atributo** (BERT multilingüe): *desempeño = sentimiento hacia ESE atributo*
(arregla lo anterior) + *importancia = regresión penalty–reward (PRCA)* (arregla la crítica de la
frecuencia) + **modelo Kano** de regalo (básico / desempeño / entusiasmo, umbrales λ ±0,20).
- **Sin sentimiento real, Kano es IMPOSIBLE:** la PRCA regresa el sentimiento del atributo contra
  la nota; si el sentimiento SALE de la nota, es circular.
- 💡 **Por qué Kano importa para Jerez:** si «Organización y reserva» fuera un atributo **básico**,
  arreglarlo **no subiría la nota** — solo está restando. Cambia la recomendación a las bodegas.
- 🚀 **HUECO DE LITERATURA CON NUESTRO NOMBRE:** Han et al. piden en sus limitaciones (pág. 15)
  *"cross-cultural comparisons should be encouraged"*. Ellos: monolingües, un país, una cadena.
  **Nosotros: corpus multilingüe con segmentación hispanohablante vs internacional.** Kano
  comparado por segmento cultural es publicable y ellos no pueden hacerlo.

### 2bis. 📚 LA GENEALOGÍA DEL MÉTODO (los 3 papers de `BIBLIOGRAFIA/`)
Renombrados a `Autor_Año_REVISTA.pdf`. **No es una lista de citas: es una escuela con
continuidad institucional.** Chenxi Zhang hizo el máster en Northeastern University (Shenyang)
— **la misma escuela de Bi et al.** — y firma tanto `Zhang_2021` como `Han_2026`.
*(Que la Chenxi Zhang de Macau sea la misma que la de Sichuan es MUY probable —trayectoria,
área, correo `cxzhang@cityu`— pero **no confirmado**: no hay ORCID en los PDFs.)*

| Fichero | Qué aporta | Cómo mide |
|---|---|---|
| **`Bi_2019_TM.pdf`** *(Tourism Management)* | **Funda el método.** Es el único que DISCUTE cómo medir (secc. 2.1) | Desempeño = **media del sentimiento hacia el atributo** (VPos=5…VNeg=1, Mv=0). Importancia = **ENNM** (ensemble de redes neuronales) |
| **`Zhang_2021_TM.pdf`** *(Tourism Management)* | Añade **PRCA + Kano** | Importancia = √(β_pen² + β_rew²) normalizada |
| **`Han_2026_IJCHM.pdf`** | **Solo aplica** a Zhang. Sirve de plantilla y de prueba de que IJCHM lo acepta hoy | — |

- 🔍 **La discusión que Han NO da, la da Bi (secc. 2.1):** dos familias — **self-stated**
  (encuesta; criticada porque la importancia declarada se contamina del desempeño) e
  **implicit** (deducirla estadísticamente o con IA). ⚠️ **La frecuencia de mención NO aparece
  en esa taxonomía.** Lo nuestro no es una tercera vía: responde a otra pregunta.
- ⚡ **TENSIÓN EN LA GENEALOGÍA:** **Bi (2019) RECHAZA la regresión** porque asume Gaussiana,
  linealidad y poca multicolinealidad, y en reseñas reales la nota es **una J**. Pero **Zhang y
  Han vuelven a la regresión** (la PRCA lo es) **sin mencionarlo**.
- 📊 **Medido en NUESTROS datos** — de las 3 objeciones de Bi solo nos aplica una:
  - (1) **Forma de J: SÍ nos aplica.** 75,9% de cincos, asimetría **−2,547**, con repunte
    bimodal en 1★ (4,1% > 3,9% de los 3★). Somos el caso difícil que Bi describe.
  - (2) No linealidad: **parcial** — la PRCA lo aborda al partir en `d_low`/`d_high`.
  - (3) **Multicolinealidad: NO nos aplica.** Máxima 0,103, media 0,043.
- 🎯 **DECISIÓN (con Antonio, enfoque PRODUCTO):** **Zhang (2021)**, y **olvidar el ENNM de Bi**
  (un ensemble de redes con inicialización aleatoria contradice la identidad auditable del
  proyecto — elegimos Streamlit por reproducibilidad y la ficha de reputación es determinista
  a propósito). **Kano ES el entregable:** Bi da un número, Zhang da una prescripción de gestión.
  La comparación ENNM vs PRCA se guarda para el futuro paper, no para el producto.
  - **Ojo:** la fórmula del desempeño de Bi (ec. 2) es **idéntica en forma a la nuestra** — un
    promedio sobre las reseñas que mencionan el atributo. **Lo que cambia es QUÉ se promedia:**
    ellos el sentimiento hacia el atributo, nosotros la nota global. Ese es todo nuestro fallo.

### 2ter. 🐛 TRES ARREGLOS DE PRODUCTO (Antonio: "estoy pensando en mejorar ENOLYTICS, no en
### hacer un paper. Eso lo podemos plantear en el futuro")
Todos a nivel de BODEGA; el destino no cambia. Detalle completo en `docs/pendientes.md`.
1. 🚨 **CRASH EN VIVO:** `tabla_importancia_desempeno()` petaba con **KeyError** si ninguna
   reseña tenía atributos. **Lo disparaba `Viñedos Bodega El Piraña`** (1 reseña, sin texto):
   **seleccionarla en el dashboard lo tumbaba**. La guarda existente miraba `an.empty` y la
   bodega SÍ tenía reseñas. Corregido.
2. **MÍNIMO DE MUESTRA** (`nlp.MIN_MENCIONES = 8`): se acabó *"Entorno y viñedo = 5,000★"* con
   **6 reseñas** (Barbadillo). El criterio ya existía **en 3 sitios con 3 valores distintos**
   (8 / 10 / ninguno); ahora unificado. **Se avisa en pantalla de lo omitido**, no se esconde.
3. **BANDA DE INDIFERENCIA IPCA** (0,10★): antes `brecha >= 0` hacía que **−0,004 → "Actuar"** y
   **+0,001 → "Fortaleza competitiva"**. Nuevo estado **"En línea con el Marco"**. Umbral sacado
   de la distribución real de las 162 brechas (percentil 25 = 0,093; mediana = 0,202).
- **Barbadillo:** de 4 "fortalezas" (3 ruido) a **1 fortaleza real** (Personal +0,116) y **1
  debilidad real** (Organización −0,532). Verificado: 41 bodegas sin fallos, dashboard arranca limpio.
- ⚠️ **SIGUE ROTO:** «Organización y reserva» tiene la **mayor brecha (−0,532)** y el dashboard
  la llama **"Debilidad MENOR"**, porque con 18 menciones cae en "baja importancia".
  **El consejo invertido solo lo arregla la importancia por PRCA.**

### 3. 🐛 BUG DE POLISEMIA CORREGIDO: "cara" (hermano del de "tiempo")
`'cara'` estaba suelta en el léxico de Precio: en español es "costosa" pero también **el rostro**
y el modismo **"de cara al público"**. **11 falsos positivos de 29.** Sustituida por locuciones,
que además **rescatan el portugués** ("mais/embora cara"). `'caro'` en masculino no es ambigua.
- **Impacto medido: PEQUEÑO y honesto.** Precio: 783 menciones / 4,074★ → **771 / 4,088★**
  (+0,014). **No cambia ningún ranking.** A diferencia del bug de "tiempo" (3,66 → 4,00), este
  era ruido menor. **No hay que revisar borradores.**
- 💡 Curiosidad: *"con su cara de vino"* y *"con cara de 4 vinos"* son **erratas de "cata"**.

### 4. 🌍 HALLAZGO NUEVO: FALTAN IDIOMAS EN EL LÉXICO
Recuento real: es 5.090 · en 905 · de 290 · it 180 · **fr 91** · **nl 63** · **pt 60** · ca 39 ·
ru 30 · pl 15. **El neerlandés (63) y el portugués (60) están en el mismo orden que el francés
(91), que sí tenemos.** ~123 reseñas analizadas a medias. Anotado en pendientes.

### 4. ⭐⭐ SE MONTÓ EL SENTIMIENTO POR ATRIBUTO Y LA PRCA (Antonio: "vamos a hacerlo todo")
Lo que era la PRIORIDAD 1 **ya está hecho**. Dos módulos nuevos, ambos se ejecutan **en LOCAL**
y dejan CSV; el dashboard sólo lee. `torch`/`statsmodels` **NO entran en `requirements.txt`**
(Streamlit Cloud tiene ~1 GB de RAM). Detalle completo en `docs/pendientes.md`.

**`enolytics/nlp/sentimiento.py`** — BERT `nlptown/bert-base-multilingual-uncased-sentiment`,
entrenado sobre RESEÑAS en EN/NL/DE/FR/ES/IT (incluye el **neerlandés**, que ni está en el
léxico) y devuelve **5 clases con probabilidades** = exactamente lo que piden las ec. 2-3 de
Zhang. Va **frase a frase**: 7.277 reseñas → **14.041 frases** → **16.499 filas reseña-atributo**,
~3 min con MPS.
- 🎯 **LA PRUEBA:** con estrellas, la desviación DENTRO de una reseña era **0,000 siempre**
  (por construcción). Ahora **0,280**, y en el **21%** de las reseñas dos atributos difieren en
  >1 punto. Ejemplo real (reseña de **4★**): *"Estupenda bodega, visita guiada espectacular. Mi
  gran decepción fue…"* → **Visita 4,67 · Instalaciones 3,22 · Precio 1,26**. Antes: los tres 4,0.
- **No es circular:** correlación sentimiento-del-atributo vs estrellas = **0,677**.

**`enolytics/analitica/prca.py`** — ecuaciones de Zhang (2021). Precalcula
`datos/procesado/prca_kano.csv` (destino + **16 bodegas** con muestra suficiente).
- 🚨 **ARREGLA EL CONSEJO INVERTIDO:** «Precio» (771 men.) y «Organización» (331) pasan de
  ***"Baja prioridad"*** a **"CONCÉNTRESE AQUÍ"** (16,9% y 16,1%).
- 💡 **HALLAZGO:** «Vino y cata» es lo MÁS mencionado (4.232) pero sólo **11,1%** de importancia
  → *"Posible exceso"*. **Se habla del vino sin parar y no mueve la nota, porque siempre es
  bueno.** Ningún método anterior podía ver esto.
- Modelo sano: **R² = 0,55**, F significativa, 465 obs/variable.
- 🐛 Bug cazado: sin mínimo de menciones, Barbadillo daba «Entorno y viñedo» con **52,6% de
  importancia sobre 6 menciones**. Añadido `MIN_MENCIONES_ATRIBUTO = 8`.

### 5. 🚨 KANO NO SALE: EFECTO TECHO — **LA DECISIÓN QUE ABRE MAÑANA**
Los 7 atributos dan **"Básico"**. **No es un hallazgo, es aritmética.** Con **78,7% de cincos**,
la nota de referencia ya es **4,61/5**: hablar bien de un atributo sube **+0,23**, hablar mal
hunde **−2,56**. **11× de asimetría mecánica** — no hay margen donde premiar. Por eso β_penalty
>> β_reward para CUALQUIER atributo y λ sale siempre muy negativo (−0,39 a −0,96).
- ⚡ **Es la objeción (1) de Bi et al. (2019) CONFIRMADA con nuestros datos.** Zhang y Han nunca
  la comprobaron: Yelp está más repartido que Google Maps. **λ absoluto NO es interpretable
  aquí; su orden relativo quizá sí.**
- **Tres vías:** (a) **regresión ordinal** (*ordered logit*: modela la satisfacción latente y
  trata el techo como umbral — el arreglo estándar para variables acotadas); (b) usar sólo el
  orden relativo de λ; (c) aceptar el resultado negativo y no publicar Kano.
- 📄 Para el futuro paper: **nadie ha documentado que el método de Zhang/Han se rompe en corpus
  con techo**, que es el caso normal en enoturismo.

### 👉 PRÓXIMOS PASOS — POR AQUÍ SE RETOMA EL 18/07
Antonio marcó el rumbo: **mejorar ENOLYTICS como producto; el paper, más adelante.**
1. 🔴 **ENCHUFAR LA PRCA AL DASHBOARD.** El CSV ya está calculado, pero **NO está conectado**:
   el IPA sigue usando la frecuencia, así que **el dashboard sigue dando el consejo invertido**.
   El arreglo existe y no llega al usuario. Es lo primero.
2. **Decidir qué hacer con Kano** (ver punto 5: ordinal / orden relativo / resultado negativo).
3. **Motor de recomendaciones**: que lea la importancia de la PRCA.
4. Empleo turístico y demás fuentes: siguen, pero **ya no van primero**.
5. **Futuro, no ahora:** el paper (ángulo cross-cultural de Han) y ENNM vs PRCA.

### ✅ ESTADO AL CIERRE DEL 17/07
- Todo committeado y subido (`334bc99`). **Pendiente que Antonio haga *Reboot* en Streamlit**
  (tocamos `analisis.py` e `ipa.py`, módulos importados que se cachean).
- ⚠️ **El Reboot NO traerá la PRCA** — eso aún no está conectado (paso 1 de mañana). Lo que sí
  se verá: el estado "En línea con el Marco", el aviso de atributos omitidos y que El Piraña
  ya no tumba la app.
- **Para regenerar los datos** (si cambian las reseñas o el léxico), en local y en este orden:
  `python -m enolytics.nlp.sentimiento` → `python -m enolytics.analitica.prca`.
- `BIBLIOGRAFIA/` está en `.gitignore`: PDFs con copyright de Emerald/Elsevier bajados con la
  suscripción de la UCA, y el de Han lleva un token institucional incrustado en el pie.

## ═══ SESIÓN 2026-07-16 (cont.) — GAMA DE COLOR: LA ESCALA DEL VINO DE JEREZ ═══
### (A propuesta de Antonio: "vamos a darle una vuelta a la gama de colores")

- **Encargo de Antonio:** aplicar al dashboard la **escala de color real de los vinos de
  Jerez** (la que va del fino pajizo al Pedro Ximénez casi ébano). Se acordó tocar solo el
  **cromo de la interfaz**, dejando **intactos los colores de los datos** (siguen validados
  para daltonismo, ΔE ≥ 12).
- **Escala aplicada** (nuevas constantes en `enolytics/dashboard/estilo.py`):
  Fino/Manzanilla `#EBD98A` · Amontillado `#C6902F` · Palo Cortado `#A45E2A` ·
  Oloroso `#7A3B1E` · Pedro Ximénez `#3B1E12`.
- **Cambios concretos:**
  1. **Acento principal**: pasa del tinto rojo `#8C2F39` al **caoba de oloroso `#7A3B1E`**
     (botones, pestaña activa, enlaces, foco). `TINTO = OLOROSO` para no romper referencias.
  2. **Cabecera (`.eno-hero`)**: degradado de la escala de crianza (PX → Oloroso → Palo
     Cortado) con un **filo de oro amontillado** arriba.
  3. **`.streamlit/config.toml`**: `primaryColor` = `#7A3B1E` (acento nativo de Streamlit).
  4. **Albariza** (fondo `#FBFAF7`) y **colores de datos**: sin tocar.
- **Criterio declarado:** el **oro amontillado** se reserva para adornos aislados y **nunca
  junto a los colores de estado** del semáforo (está demasiado cerca del amarillo
  "mejorable" y se confundiría).
- **Verificado**: el módulo carga limpio, no queda ningún resto del rojo antiguo, y se le
  enseñó a Antonio una **vista previa** antes de desplegar. Da el visto bueno →
  **committeado y desplegado** (recordar: *Reboot* en Streamlit porque `estilo.py` es un
  módulo importado y se cachea).

### 👉 PRÓXIMOS PASOS ~~SUGERIDOS~~ → **REORDENADOS EL 17/07** (ver sesión de abajo)
⚠️ El orden de abajo quedó **obsoleto** tras la auditoría metodológica del 17/07: el
**sentimiento por atributo pasa a ser la PRIORIDAD 1**, por delante del empleo turístico.
No es una mejora, es el cimiento del núcleo científico. Ver la sesión del 17/07.

~~1. Empleo turístico — victoria rápida.~~
~~2. Sentimiento NLP real + estacionalidad ACEVIN.~~
~~3. Redactar hallazgos (desestacionalización).~~

## ═══ SESIÓN 2026-07-16 — REDISEÑO DEL DASHBOARD ═══
### (A propuesta de Antonio: "abruma tanta información" y "el diseño es poco atractivo")

### 1. 🧭 NUEVA ARQUITECTURA DE LA INFORMACIÓN (3 niveles)
- **Diagnóstico medido:** el dashboard había crecido a **25 gráficos, 46 métricas, 12 tablas y
  20 avisos** en una sola vista, **todo al mismo nivel de importancia**. Quien lo abría no sabía
  por dónde empezar. La pestaña de Mercado sola tenía 205 líneas y 5 gráficos.
- **Principio aplicado — el mantra de Shneiderman:** *"Primero la panorámica; luego acercarse y
  filtrar; el detalle, solo cuando se pide."* Hacíamos justo lo contrario. Más la **regla de los
  5 segundos** (un gestor debe entender cómo va el destino y qué hacer primero en 5 s).
- **Tres vistas** (barra lateral):
  1. **🏠 Resumen ejecutivo** (portada): 4 KPIs + **semáforo de las 7 inteligencias** + las
     **3 recomendaciones más urgentes**. **De 67 métricas visibles a 11.**
  2. **🧭 Las 7 inteligencias**: las 7 pestañas de siempre (se respeta el 7=7 de la memoria),
     pero cada una **abre con lo esencial** y lo secundario (rankings, tablas, gráficos de
     apoyo) **va plegado**.
  3. **🏭 Bodega individual**: sin cambios.
- 💡 **El semáforo NO se pinta a mano: lo deduce el motor de recomendaciones.** Si una
  inteligencia acumula 2+ avisos urgentes se pone roja, sola. Cero curación manual.
- **No se ha perdido ni un dato**: solo se ha dejado de enseñarlos todos a la vez.

### 2. 🎨 DISEÑO PROFESIONAL (`enolytics/dashboard/estilo.py` + `.streamlit/config.toml`)
- **Identidad del Marco:** superficie **albariza** (#FBFAF7, el blanco cálido de su tierra) y
  **tinto de Jerez** (#8C2F39) como acento. Cabecera con degradado, tarjetas KPI blancas con
  hairline y sombra, pestañas con subrayado del acento, tipografía jerarquizada.
- ⚠️ **DECISIÓN IMPORTANTE — los datos NO se pintan "de color vino".** Sería bonito y sería
  **inaccesible**. Las series usan una **paleta ya validada** (contraste comprobado y separación
  para daltonismo, ΔE ≥ 12 entre series contiguas). **La identidad vive en el cromo, no en los
  datos.** (No había `node` para validar una paleta nueva, así que se usa la de referencia tal
  cual, sin tocarla. Si algún día se quiere una paleta propia: **hay que validarla con el
  script, nunca a ojo**.)
- **Los 24 `st.bar_chart`/`st.line_chart` planos** pasan a helpers propios con Plotly: marcas
  finas (bargap .45), rejilla discreta, sin adornos, tooltips con la tipografía de la casa.
- 🎯 **Patrón FOCO + CONTEXTO:** en los gráficos comparativos, **el Marco de Jerez va en color y
  el resto en gris**. El ojo va solo. Antes todas las barras eran iguales y había que buscarnos.
  El color sigue a la **entidad**, nunca a su puesto en el ranking.
- **Semáforo accesible:** tarjetas con borde de color **+ icono + texto**. El color de estado
  **nunca va solo**: quien no distingue colores lo lee igual.

### 3. 🐛 CUATRO BUGS VISUALES CAZADOS AL MIRAR LAS CAPTURAS
(La guía de diseño insiste: *"renderízalo y míralo — el validador comprueba el color, no la
maquetación"*. Se hicieron capturas con Playwright y aparecieron:)
1. 🔴 **EL MÁS GRAVE:** *"Servicios del Marco: 111"* mostraba el delta *"7º de 37"* con **flecha
   VERDE hacia arriba**… ¡cuando ser 7º en oferta es **precisamente nuestra debilidad**!
   Streamlit pinta de verde cualquier delta de texto. **El dashboard te felicitaba por tu peor
   indicador.** → Los deltas descriptivos pasan a neutro (`delta_color="off"`); el verde/rojo
   queda solo para **cambios reales**.
2. El eje de años **interpolaba medios años inexistentes** ("2.022,5") al tratarlos como números
   continuos. → `dtick=1, tickformat="d"`.
3. **Decimales con punto** en vez de coma (4.56 → 4,56).
4. El semáforo sacaba la fila de 3 tarjetas **más ancha** que la de 4. → Siempre 4 columnas.

---

## ═══ SESIÓN 2026-07-15 ═══
### (Sesión de hallazgos grandes. Las dos ideas clave las puso Antonio.)

### 1. ✈️ CONECTIVIDAD AÉREA — el primer indicador PREDICTIVO de ENOLYTICS
- **`enolytics/ingesta/conectividad_aerea.py`** (Dataestur). **Jerez de la Frontera figura como
  ciudad destino propia** (no hace falta aproximar con Sevilla).
- 4 conjuntos en `datos/procesado/conectividad_aerea/`: **búsquedas y reservas por FECHA DE
  INICIO DE VIAJE** (miran al futuro), capacidad (asientos programados) y tráfico real.
  **Datos hasta agosto de 2026.** Vienen **por país emisor**, con **antelación de compra** y
  **estancia media prevista**.
- 🚨 **HALLAZGO: 2.631.321 búsquedas de vuelo a Jerez proceden de países SIN UN SOLO ASIENTO
  DIRECTO** (Italia 634k, EE.UU. 621k, Francia 591k, Países Bajos 422k). **Solo 9 países** tienen
  vuelo directo. **La demanda existe y está cuantificada; lo que falta es el avión.** Es el
  argumento más fuerte para negociar rutas con aerolíneas y el Patronato.
- Otros datos: Alemania es 2º mercado emisor (5,1M búsquedas) y planifica con **~167 días de
  antelación** → **dice cuándo lanzar cada campaña**. EE.UU. es el que mejor convierte (5,87%) y
  el de estancia más larga (12,6 días), **y ni siquiera tiene vuelo directo**.
- ⚠️ **NO ESTABA EN LA MEMORIA.** Comprobado: ni "aéreo", ni "vuelo", ni "aeropuerto", ni
  "conectividad", ni "pasajeros" aparecen en el documento. **Pero la memoria SÍ compromete
  "capacidad predictiva" y "proyecciones de escenarios" sin nombrar ninguna fuente.**
  👉 **Presentar ante FEDER como VALOR AÑADIDO, no como desviación.** Ya anotado en
  `docs/auditoria_coherencia.md`, donde "capacidad predictiva" pasa a **RESUELTA**.
- **Repartido entre 3 inteligencias** (decisión de Antonio, opción B):
  · **Mercado** → demanda futura, mercados emisores, conversión y demanda desatendida.
  · **Clientes** → antelación de compra y estancia prevista. **CUBRE el indicador de la Tabla 1
    "Canales utilizados para la planificación y reserva", que estaba a CERO.**
  · **Negocios** → asientos programados como *infraestructura de llegada* (solo 9 países).

### 2. 🚢 CRUCEROS DEL PUERTO DE CÁDIZ — el mercado cautivo (¡idea de Antonio!)
- **`enolytics/ingesta/cruceros.py`** (Dataestur, endpoint `PUERTOS_DL`, puerto **"BAHÍA DE
  CÁDIZ"** — ojo, no se llama "Cádiz").
- 🚨🚨 **HALLAZGO (el mejor del proyecto):**
  **696.151 cruceristas llegaron a Cádiz en 2024. Las bodegas del Marco recibieron 425.652
  visitantes en total. LLEGAN MÁS CRUCERISTAS AL PUERTO QUE VISITANTES A TODAS LAS BODEGAS
  JUNTAS.** Es el **6º puerto de España** (por delante de Málaga) y atracan **a 40 minutos de
  Jerez**. Encaja con ACEVIN: ~30% de los enoturistas son **excursionistas que no pernoctan**.
- 🎯 **Y el cruce de estacionalidades es la joya:** el crucero **hace pico en octubre-noviembre**,
  justo cuando el enoturismo cae. En **noviembre: cruceros al 85% de su máximo, enoturismo al
  54%**. **Es la prioridad FEDER P4A (reducir la estacionalidad) servida en bandeja.**
- Recomendación de prioridad alta: **excursiones de medio día empaquetadas con navieras y
  agencias receptivas del puerto** (visita + cata, 4-5 h).
- ⚠️ Detalle: cruceros y ACEVIN van **desacompasados** (cruceros llega a 2025, ACEVIN a 2024) →
  la comparación usa el **último año COMÚN**.

### 3. 🐛 BUG IMPORTANTE CORREGIDO en el cliente de Dataestur
- **Algunos endpoints devuelven un fichero EXCEL, no CSV** (`PUERTOS_DL`,
  `AFILIACION_TURISMO_DL`). El cliente solo leía CSV y fallaba con *"No se pudo decodificar"*.
- Ahora detecta el formato por la **firma del contenido** (`PK` = cabecera zip de un .xlsx) y por
  el content-type, no por el nombre del endpoint.
- 🎁 **Esto DESBLOQUEA el empleo turístico (`AFILIACION_TURISMO_DL`)**, que llevaba semanas
  atascado en el backlog y es **un indicador de la Tabla 1 que sigue a CERO** (Económica:
  *"contribución al empleo"*; Negocios: *"nº de empleados en enoturismo"*).

### 👉 PRÓXIMO PASO SUGERIDO
**Rematar el EMPLEO TURÍSTICO**, ahora que ya se puede leer: tapa dos indicadores comprometidos
(Económica y Negocios) de una sola vez. Después: el **blog de Dataestur** (rentabilidad, RRSS,
eventos, índice de sentimiento oficial), la **afluencia** (Google Places) y el **sentimiento con
modelo NLP real**.

---

## ═══ SESIÓN 2026-07-14 ═══

### ⚠️ LO PRIMERO: UN NÚMERO YA REPORTADO HA CAMBIADO
**«Organización y reserva» pasa de 3,66★ a 4,00★** en el IPA del destino.
Motivo: se corrigió un **bug del léxico** (ver §3) y se sumaron las reseñas internacionales.
**Sigue siendo el peor atributo del Marco**, pero el 3,66 estaba **inflado por ruido**.
👉 **Si algún borrador o comunicación cita el 3,66, hay que actualizarlo.**

### 1. ⭐ Ficha de reputación estilo Booking/Amazon (idea de Antonio)
- **`enolytics/analitica/reputacion.py`**. Antonio propuso replicar cómo Amazon y Booking
  resumen las reseñas. Implementado en **los dos niveles** (bodega y destino):
  distribución de estrellas · **"Lo que dicen los visitantes"** · aspectos con signo
  (↗ destacan / ~ variadas / ↘ descontento) y nº de menciones · reseñas representativas.
- **DIFERENCIA CLAVE CON AMAZON (importante para el paper):** el resumen de Amazon lo **genera
  una IA** (caja negra, puede alucinar, no reproducible). **El nuestro se COMPONE a partir de los
  datos agregados reales** → **determinista y auditable**. Mismos datos = mismo texto, siempre.
  Es la diferencia entre poder publicarlo o no.
- **Añadido algo que ni Amazon ni Booking muestran: la TASA DE RESPUESTA del propietario.**
  - 🚨 **HALLAZGO: 11 de 33 bodegas no responden a NINGUNA reseña.**
    **González Byass: 209 críticas de 1-2★ sin una sola respuesta.** Osborne 69. Lustau 51.
    En el otro extremo, **Miguel Domecq responde al 62%**.
  - Es **la recomendación más accionable de todo el dashboard**: responder es **gratis** y lo lee
    el visitante que está decidiendo. Ya es recomendación de prioridad alta (destino y bodega).

### 2. Idioma de las reseñas → procedencia (`enolytics/nlp/idioma.py`)
- `langdetect` **con semilla fija** (`DetectorFactory.seed = 0`) para que sea **reproducible**:
  sin fijarla, el mismo texto puede dar resultados distintos entre ejecuciones — inaceptable en
  investigación. Se ejecuta **fuera del dashboard** y persiste en `resenas.csv` (columnas
  `idioma` y `segmento_idioma`), para no meter langdetect en el servidor.
- **Resultado:** Hispanohablante **5.090 (46,4%)** · Internacional **1.750 (15,9%)** ·
  Sin determinar **4.132 (37,7%)**. Idiomas: inglés 905, alemán 290, italiano 180, francés 91.
  El internacional puntúa **4,46★ vs 4,58★** del hispanohablante.
- **CORRECCIÓN:** yo repetía "~1/3 de las reseñas no están en español". **Era falso: es el 15,9%.**
- **Cautelas declaradas en el dashboard (🟡 estimado):**
  - **Idioma ≠ nacionalidad.** Un mexicano escribe en español y **es turista internacional**.
    Por eso hablamos de *idioma de la reseña*, nunca de "turista nacional/extranjero".
  - **Un tercio de las reseñas no tiene texto** (solo estrellas) → nunca se les podrá detectar.
  - Umbral de **20 caracteres**: por debajo, el detector falla ("Excelente", "Muy bien").

### 3. ⭐ Léxico MULTILINGÜE + BUG CORREGIDO (`enolytics/nlp/analisis.py`)
- **Extendido a ES/EN/DE/IT/FR** (cubre ~90% del visitante extranjero).
  **Reseñas internacionales sin analizar: 35,8% → 11,4%** (analizables: 64% → **88,6%**).
  Sin regresión en las hispanohablantes (5,1%).
- 🐛 **BUG DEL LÉXICO ORIGINAL:** la clave suelta **«tiempo»** contaminaba «Organización y
  reserva». Disparaba **118 reseñas españolas**, la mayoría **sin relación con la reserva**:
  *"nada de las típicas turistadas"*, e incluso **reseñas de logística de camiones**. En español
  es polisémica (**el clima**, la duración, uso genérico). **Sustituida por la locución
  "tiempo de espera"**; añadida "cola". → De aquí sale el cambio de 3,66 a 4,00.
- **DECISIÓN METODOLÓGICA IMPORTANTE (para el paper):** antes de tener el léxico multilingüe,
  el IPA por idioma **se bloqueó a propósito**. Con léxico solo español, "Personal y trato"
  aparecía en el 38,6% de las reseñas hispanas y solo en el 6,2% de las internacionales — y la
  lectura tentadora ("al extranjero le importa menos el personal") **habría sido FALSA**: era un
  **artefacto del léxico**. Se midió el sesgo, se corrigió, y solo entonces se mostró.
- 🎯 **HALLAZGO (ya defendible, con cobertura comparable):**
  | | Hispanohablante | Internacional |
  |---|---|---|
  | Menciona la reserva | 2,5% | **11,5%** (4,6× más) |
  | La puntúa | **3,56★** 🔴 | 4,29★ |
  **El visitante internacional habla mucho más de la reserva pero está satisfecho. Quien sufre
  el problema de organización es el visitante NACIONAL.** Hipótesis a explorar: el extranjero
  reserva con antelación por plataformas (y le funciona); el nacional improvisa y se topa con
  horarios, esperas y colas.
- ⚠️ **Cautela que queda:** las palabras clave de cada idioma capturan **matices distintos**
  (el inglés *booking* es descriptivo; el español *espera*/*cola* ya arrastra queja). Es una
  pista fuerte, no una prueba definitiva. Está escrito en el dashboard.

### PENDIENTE INMEDIATO al retomar
Sigue todo lo apuntado en la sesión anterior (ver §6-8 de abajo): **afluencia (Google Places)**,
**desplazamientos/procedencia**, **conectividad aérea (el dato predictivo)** y el
**blog de Dataestur** (empleo, rentabilidad, RRSS, eventos, índice de sentimiento oficial).
Además: **sentimiento con modelo NLP real** (hoy se deriva de las estrellas), validándolo contra
el **índice de sentimiento oficial de SEGITTUR**.

---

## ═══ SESIÓN 2026-07-13 ═══

### 0. Auditoría de coherencia MEMORIA ↔ PROTOTIPO (documento clave)
- **`docs/auditoria_coherencia.md`**: contraste indicador a indicador de lo comprometido en la
  memoria firmada frente a lo que hace el prototipo. **Leerlo antes de seguir.**
- Veredicto: el núcleo diferencial está hecho (7 inteligencias + IPA/IPCA/DIPA/DIPCA + minería
  de reseñas), pero hay **3 desviaciones conscientes**, **1 desajuste conceptual** y lagunas.
- **Decisiones pendientes de Antonio y Paula (¡importante!):**
  - Memoria dice **Power BI** → usamos **Streamlit**. Hay que **justificarlo por escrito** ante FEDER.
  - Memoria compromete **Azure** con **3.500 € presupuestados** → usamos CSV + Streamlit gratis.
    **Ese dinero está SIN EJECUTAR.** Decidir qué se hace.
  - Memoria dice *"acceso protegido, solo personas autorizadas"* → el dashboard es **público**.
    Contradice literalmente la memoria. Reversible en 2 min.
  - Errata en la memoria (p. 4): menciona **"SIPA"** una sola vez. Decidir si entra o es errata.
  - **Cuestionarios**: son hito de la Fase 1 y muchos indicadores solo se cubren así.
- **`docs/plan_profundizacion.md`**: plan por inteligencia (lo que falta + mejoras propias),
  con reparto sugerido entre Antonio, Paula y Fernando.
- **`docs/protocolo_trabajo.md`**: cómo trabajar los 3 en paralelo (ramas, PR, integración
  semanal). Reparto: **Antonio** = Económica+Mercado · **Paula** = Clientes+Competidores ·
  **Fernando** = Negocios+Tecnológica+Sostenibilidad. (Alfredo no participa.)
  ⚠️ **Tras integrar, hacer Reboot** en Streamlit: cachea los módulos importados y da
  `AttributeError` si tocas algo fuera de `app.py`.

### 1. Competidores REORIENTADO + ACEVIN (corrige el desajuste conceptual)
- La memoria define "competidores" como **otros destinos**, no bodegas del propio Marco.
  Pestaña reescrita: el Marco frente a las demás rutas del vino.
- **`enolytics/ingesta/acevin.py`** — Observatorio Turístico de las Rutas del Vino (PDF oficiales,
  extracción por regex). 4 salidas en `datos/procesado/acevin/`:
  `visitantes_rutas.csv` (2022-24) · `oferta_rutas.csv` (37 rutas) ·
  `ingresos_rutas.csv` (parcial) · `perfil_demanda.csv` (16 indicadores, **NACIONAL**).
- **HALLAZGOS (los genera el dashboard solo, con guardas que impiden afirmar sin dato):**
  1. **El Marco es la ruta nº1 de España en 2024**: 425.652 visitantes (+11,2%), adelantando a
     Rioja Alta (389.399 → 316.922, **−18,6%**).
  2. **Desequilibrio demanda-oferta**: 1º en visitantes pero **7º en oferta** (111 servicios
     frente a los 334 de Ribera del Duero).
  3. **Brecha de monetización**: ingresa **40,4 €/visitante** vs **70,0 €** de Rioja Alta
     (media nacional 37,0 €). Lidera en volumen, monetiza mal.
  4. **Paradoja competitiva**: 1º en visitas reales, pero **no lidera el interés de búsqueda**.
- ⚠️ El informe de demanda de ACEVIN es **nacional, no por ruta**: sirve de *benchmark* y de
  **plantilla validada de cuestionario** (628 encuestas, 95% confianza).

### 2. Objetivos de la memoria + categorías SEGITTUR en cada pestaña
- `config.OBJETIVOS_INTELIGENCIAS`: objetivo literal (memoria p.5), categoría SEGITTUR e
  indicadores previstos (Tabla 1) de las 7. Helper `cabecera_inteligencia()`.

### 3. Etiquetado del ORIGEN de cada indicador (rigor)
- `config.ORIGENES_DATO` + helpers `fuente()` / `leyenda_origenes()`. 13 etiquetas:
  🟢 oficial · 🔵 observado · 🟡 estimado. Obliga a confesar las limitaciones (el gasto es
  **provincial**, no enoturístico; la "importancia" del IPA **se infiere**, no se pregunta;
  la sostenibilidad web mide **comunicación**, no desempeño).

### 4. Accesibilidad universal (mayor laguna de la memoria, estaba a CERO)
- **`enolytics/ingesta/accesibilidad.py`**: 8 comprobaciones WCAG sobre el HTML →
  **índice de accesibilidad digital /8** (que la memoria pide literalmente) + señales de
  accesibilidad física/sensorial. `datos/procesado/accesibilidad.csv`.
- **HALLAZGO: 0 de 38 bodegas mencionan apoyo sensorial** (audioguías, braille, signos).
  Solo 4 mencionan accesibilidad física. Media digital 6,4/8; **un tercio bloquea el zoom**
  (`user-scalable=no`) → barrera grave y de **arreglo trivial**.

### 5. Transporte sostenible (OpenStreetMap)
- **`enolytics/ingesta/transporte.py`**: distancia de cada bodega a estación/parada (Overpass).
  ⚠️ Overpass devuelve **406 con User-Agent de navegador**: exige identificarse.
- **HALLAZGO (contrario a lo esperado): el 88% de las bodegas SÍ es accesible en transporte
  público** (34 a pie), pero el 76% de los enoturistas llega en coche (ACEVIN).
  → *"La infraestructura existe, pero no se usa"*: el cuello de botella es **información y
  hábito**, no inversión.

### 6. ⭐ MOTOR DE RECOMENDACIONES ACCIONABLES (el diferencial de la memoria)
- **`enolytics/analitica/recomendaciones.py`**. La memoria promete que ENOLYTICS *"no solo
  recopila datos, sino que los transforma en recomendaciones accionables"*. Ya lo hace.
- Reglas que cruzan las 7 inteligencias; cada una **solo se dispara si el dato la sostiene** y
  declara su **diagnóstico** (evidencia numérica) y su **fuente**.
- **Destino: 8 recomendaciones (5 de prioridad alta)**, sobre las pestañas.
  **Bodega: nueva pestaña 🎯** en la vista individual.
- **HALLAZGO METODOLÓGICO (muy publicable):** el **IPA clásico se equivoca** con
  «Organización y reserva»: lo clasifica como *«Baja prioridad»* porque se menciona poco (233
  menciones), pero **el visitante solo habla de la reserva cuando falla** → el nº de menciones
  **infravalora sistemáticamente** los atributos que solo afloran al fracasar. Y es **el peor
  valorado del Marco: 3,66/5 frente a una media de 4,4**. Se añadió una regla de *desempeño
  crítico absoluto* que sí lo captura. **Es una crítica fundada al IPA sobre reseñas.**

### 7. Playwright: rescate de las webs que bloquean robots
- **`enolytics/ingesta/navegador.py`**: lector en 2 pasos. `requests` (rápido) y, si topa con un
  muro (verificación de edad, JavaScript, texto mínimo), abre **Chromium real**, acepta el aviso
  y lee la página renderizada. Los 3 auditores lo usan y **registran el método en el CSV**.
- **29 → 38 webs auditadas** (15 rescatadas). **Bodegas Tradición (piloto) pasa de 0 a 5/5 en
  madurez digital y 7/8 en accesibilidad.** González Byass 8/8 accesibilidad.
- ⚠️ **Emilio Hidalgo (la otra piloto) sigue sin datos: NO es un bloqueo, su web no responde.**
  Hará falta **Fernando** (es de Emilio Hidalgo y está en el equipo).
- Corregido: `auditoria_web.py` no tenía bloque `__main__` y no hacía nada al ejecutarse.

### ⚠️ RIESGO ABIERTO: las 2 bodegas piloto son las peor cubiertas
La memoria fija el piloto (Fase 3) en **Emilio Hidalgo y Tradición**. Tradición ya está
resuelta con Playwright; **Emilio Hidalgo sigue sin web accesible y sin GPS**. Recoger sus
datos con Fernando (FMH) y Águeda (ACM), que están en el equipo de trabajo.

### PRÓXIMOS PASOS sugeridos (ver `docs/plan_profundizacion.md`)
1. **Índice de Competitividad Enoturística (ICE)** — la memoria menciona *"índices de
   competitividad que comparan destinos"*. Salida académica.
2. **Estacionalidad** — alineado con FEDER **P4A** ("reducir la estacionalidad") y **no se mide**.
   Datos ya disponibles (fechas de 10.972 reseñas + Trends semanal).
3. **NLP prometido**: modelado de temas (LDA/BERT) y **sentimiento con modelo real** (hoy se
   deriva de las estrellas) + multilingüe (1/3 de reseñas no están en español).
4. **Accesibilidad física real** (Google Maps) y **precios entre rutas** (Civitatis/GetYourGuide).
5. **Redactar los hallazgos** para JCR (hay material de sobra: la crítica al IPA, la paradoja
   competitiva, la brecha de monetización, el vacío de accesibilidad sensorial).
6. ⭐ **AFLUENCIA + DESPLAZAMIENTOS** (pedido expreso de Antonio, 13/07). **Son dos cosas
   distintas y no hay que confundirlas** (ni con el transporte sostenible, que ya está hecho):
   - **(a) AFLUENCIA — Google Places.** *Cuánta gente hay* en cada bodega: curvas de ocupación
     por hora y día de la semana (*"popular times"*), estacionalidad y detección de saturación.
     Proxy de visitantes **sin sensores**. Vías: Outscraper (campo `popular_times`) o la
     librería `populartimes`. ⚠️ No es un dato de la API oficial de Places: validar cobertura y
     términos de uso. → Alimenta **Clientes** y **Negocios**, y da la **estacionalidad** que
     exige FEDER P4A. Encaja con el hallazgo "1º en visitantes, 7º en oferta" (¿saturación?).
   - **(b) DESPLAZAMIENTOS Y PROCEDENCIA.** *De dónde viene* y *cómo se mueve* el visitante:
     · **Dataestur / INE — estudios de movilidad** (telefonía móvil): flujos entre provincias.
     · **Idioma de las reseñas** → nacional vs. internacional, y cruzarlo con el IPA
       (indicador ya previsto: *IPA/IPCA por procedencia*).
     · **Google Trends por región/país** (ya tenemos el origen por CCAA; ampliar a internacional).
     → Alimenta **Clientes** (perfil) y **Mercado** (procedencia).
   - **(c) ⭐ IDIOMA DE LAS RESEÑAS → procedencia.** *La más barata de las tres: los datos ya los
     tenemos.* Detectar el idioma de las 10.972 reseñas (`langdetect`) → columna `idioma` y
     segmento **nacional vs. internacional**. Permite el **IPA/IPCA por procedencia** (¿valora
     lo mismo el turista internacional que el nacional?) y mide el peso del visitante extranjero
     por bodega. **Además corrige un sesgo actual**: el léxico de atributos es solo español, así
     que ~1/3 de las reseñas se analizan mal → **el IPA de hoy está sesgado hacia el nacional**.
     ⚠️ El idioma es un *proxy* de la procedencia, no la procedencia real → etiquetar 🟡 estimado.
   - Recordatorio de lo que **NO** es: el módulo `transporte.py` (OpenStreetMap) mide si *se
     puede llegar* sin coche, no cuánta gente hay ni de dónde viene.
   - **Estado: las tres (a, b, c) quedan PENDIENTES por decisión de Antonio (13/07).**
7. ⭐⭐ **CONECTIVIDAD AÉREA (Dataestur) — la pieza que nos falta para ser PREDICTIVOS.**
   Aportado por Antonio (13/07):
   https://www.dataestur.es/blog/como-usar-datos-conectividad-aerea-pasajeros-destinos/
   - Ofrece **búsquedas de vuelos, reservas confirmadas y asientos programados con hasta
     3 MESES DE PROYECCIÓN**, además del tráfico de pasajeros.
   - **Por qué es la pieza clave:** la memoria promete *"capacidad predictiva"*, *"datos en
     tiempo real"* y *"simulaciones y proyecciones de escenarios"*. **Hoy TODOS nuestros
     indicadores miran al pasado** (reseñas, visitantes del año anterior, auditorías). Esta es
     la **primera fuente que mira al futuro** y permitiría cumplir esa promesa de la memoria.
   - Jerez **tiene aeropuerto propio** (lo detectamos en OSM). Comprobar si está entre los 23
     destinos con informe mensual; si no, aproximar con Sevilla.
   - Indicadores: conversión búsqueda→reserva, **antelación de compra por mercado emisor**,
     estancia media, ocupación estimada → **Mercado**, **Clientes** y **estacionalidad (P4A)**.
   - Acceso por la **API de Dataestur** (ya tenemos cliente en `enolytics/ingesta/dataestur.py`).
8. ⭐⭐ **BLOG DE DATAESTUR — mina de fuentes** (aportado por Antonio, 13/07).
   https://www.dataestur.es/blog/ → **`docs/fuentes_blog_dataestur.md`** cruza cada artículo con
   la laguna concreta que tapa. Revisadas las páginas 1-4 (faltan 5-9).
   **Tapa indicadores de la Tabla 1 que hoy están a CERO:**
   - **Empleo turístico** (empresas + empleo, DIRCE) → Económica y Negocios.
   - **Rentabilidad del sector** (hostelería: beneficios, ventas, trabajadores) → **alternativa
     pública y gratuita a SABI**, que sigue pendiente de acceso.
   - **Redes sociales** → Mercado (la memoria las cita expresamente y no las tenemos).
   - **Impacto de un gran evento en los desplazamientos** → desplazamientos **+ eventos
     enoturísticos** (medir el efecto de la **Vendimia** en las llegadas).
   - **⭐ Índice de sentimiento oficial de SEGITTUR** → **benchmark para validar nuestro
     análisis de sentimiento**, que hoy se deriva de **las estrellas** y no de un modelo NLP.
     **Muy valioso para la publicación JCR** (comparar nuestro índice con el oficial).
   - **Calendario de publicación de datos 2026** → imprescindible para la **automatización
     periódica** (el "tiempo real" que promete la memoria).

---

### Inteligencia de Sostenibilidad: auditoría web (2026-07-09)
- Módulo `enolytics/ingesta/sostenibilidad.py`: `auditar_bodega(url)` / `auditar_todas()`.
  Consolida catálogo + FEV (leído del CSV previo) + **auditoría web por 7 ejes**
  (ecológico, clima, energía, agua, residuos, biodiversidad, general). Sigue home + hasta
  2 subpáginas de sostenibilidad (enlaces con "sosteni/compromiso/medioambiente/ecolog...").
- `datos/procesado/sostenibilidad.csv` reescrito con columnas nuevas: `eje_*`,
  `menciona_ecologico`, `web_ok`, `indice_sostenibilidad` (0-7), además de FEV.
- **Resultado:** 42 bodegas · FEV 4 · **10 comunican ecológico** · destacada **Miguel Domecq
  (Entrechuelos) 7/7**. ~12 con web:0 (bloquean bot o sin web accesible → falsos negativos,
  ej. González Byass, Tradición). Es un proxy de *comunicación*, no certificación.
- **CAAE descartado como fuente automática:** su buscador (certificados.caae.es, Angular →
  API AWS `wz7mdd1v1k.execute-api.eu-west-3.amazonaws.com/caae/caae-listado-operadores`,
  auth Basic pública en el bundle + cabeceras Origin/Referer) solo devuelve 792 operadores
  **internacionales** (Perú 567, España 115...), no el registro andaluz. Por criaderas/solera,
  los vinos de Jerez tradicionales no pueden certificar "vino ecológico".
- Dashboard (📈 pestaña 🌱 Sostenibilidad): métricas FEV + ecológico + índice medio;
  barras de adopción por eje; ranking top-10; distintivos en ficha de bodega (FEV + ecológico).
  Loader `cargar_sostenibilidad` sin cambios (lee el CSV). Verificado con AppTest (sin excepciones).

### Inteligencia de Mercado: Google Trends (2026-07-09)
- Módulo `enolytics/ingesta/google_trends.py` (pytrends, en requirements-dev). Descarga:
  `interes_temporal.csv` (interés semanal 5 años, remuestreado a mes en el dashboard) e
  `interes_regiones.csv` (interés por CCAA del término foco). En `datos/procesado/google_trends/`.
- Términos comparativos en `config.TERMINOS_TRENDS`: **"bodegas Jerez"** vs Rioja / Ribera del
  Duero / Rías Baixas (proxy de intención de visita; "enoturismo X" salía casi a 0 por bajo volumen).
- **Hallazgo:** Jerez **2º de 4** en interés de búsqueda (media 37; líder Rioja 56; Ribera 16;
  Rías Baixas ~0). Tendencia **−15%** (primeros 2 años vs últimos 2). Demanda concentrada en
  Andalucía (100), Ceuta, Extremadura, La Rioja.
- Dashboard (pestaña 📈 Mercado): 3 métricas (posición, interés medio, tendencia) + evolución
  suavizada (media móvil 6 meses) + barras de origen por CCAA. Loaders `cargar_trends_temporal/regiones`.
- Notas técnicas: pytrends con urllib3>=2 falla si se le pasan `retries` (arg `method_whitelist`
  eliminado) → cliente sin reintentos internos; Google limita con 429, se resuelve con backoff
  propio (20s, 40s...). Verificado con `streamlit.testing` (AppTest): app sin excepciones, 7 pestañas.

### Despliegue permanente ✅ PUBLICADO (2026-07-09)
- **El dashboard está EN LÍNEA 24/7:** 👉 **https://enolytics-feder-uca.streamlit.app**
  (Streamlit Community Cloud, gratis). El equipo lo ve con el Mac apagado.
- **Repositorio GitHub:** `Antonio-Ramos-UCA/enolytics` → https://github.com/Antonio-Ramos-UCA/enolytics
  **PÚBLICO** (se decidió hacerlo público para evitar la fricción del OAuth de repos privados
  en Streamlit; no hay secretos: `.env`/corpus xlsx están en `.gitignore`, las reseñas son
  públicas de Google). Cuenta usada: `Antonio-Ramos-UCA`.
- **Requisitos:** `requirements.txt` ligero (streamlit, pandas, plotly) para el deploy; el
  completo está en `requirements-dev.txt`. Fichero principal: `enolytics/dashboard/app.py`,
  rama `main`.
- **CÓMO ACTUALIZAR la app publicada:** basta con `git push` a `main` → Streamlit Cloud
  **redespliega solo** en 1-2 min. (Push con token: ver nota abajo.)
  - Push seguro sin guardar el token en `.git/config`:
    `git push "https://x-access-token:TOKEN@github.com/Antonio-Ramos-UCA/enolytics.git" main:main`
    (config `http.postBuffer 524288000` ya puesta para el repo de 6 MB).
- **Token GitHub (PAT classic, scope `repo`):** lo crea el usuario en
  github.com/settings/tokens. Es como una contraseña; se puede revocar ahí al terminar.
- Pendiente opcional: restringir QUIÉN ve la app (por correo) desde el panel de Streamlit
  (Settings → Sharing) si se quiere privacidad de visualización.

### Dashboard: 7 pestañas = 7 inteligencias (2026-07-07)
- Vista Gestor reorganizada: cabecera de métricas + **7 pestañas, una por inteligencia**
  (💶 Económica · 📈 Mercado · 🥊 Competidores · 😊 Clientes · 🏛️ Negocios · 🖥️ Tecnológica ·
  🌱 Sostenibilidad), en el orden de la memoria. Cada una indica fuente y pendientes.
- Reparto: Económica=gasto Dataestur; Mercado=procedencia gasto + percepción; Competidores=
  censo/reputación; Clientes=IPA+DIPA; Negocios=oferta 167 + mapa + directorio;
  Tecnológica=auditoría web; Sostenibilidad=certificaciones. (IPCA/DIPCA por bodega siguen
  en la vista Bodega individual.)

### Inteligencia Tecnológica: auditoría web (2026-07-07)
- Módulo `enolytics/ingesta/auditoria_web.py`: `auditar_bodega(url)`, `auditar_todas()`.
  Detecta HTTPS, viewport móvil, inglés (hreflang), reserva online (keywords/plataformas),
  tecnología inmersiva (360/virtual) → índice `madurez_digital` /5.
- `datos/procesado/auditoria_web.csv`: 29/42 webs auditadas (madurez media 3,5/5; móvil 100%,
  HTTPS 83%, reserva 66%, inglés 52%, inmersiva 52%). **13 no auditables** (sin web o bloqueo
  anti-bot/verificación de edad — falsos negativos, ej. González Byass, Tradición). Se excluyen.
- Dashboard: nueva pestaña Gestor **🖥️ Tecnológica** (métricas + adopción + ranking + aviso).
- **LAS 7 INTELIGENCIAS ya están representadas en el dashboard** (con datos públicos, sin encuestas).

### Inteligencia en Sostenibilidad: certificaciones (2026-07-07)
- Cruzado el catálogo con el listado oficial FEV **Sustainable Wineries for Climate
  Protection** (134 bodegas en España). Matching estricto (todas las palabras distintivas
  del sello en el nombre de la bodega, para evitar falsos positivos tipo Barón≠Barón de Ley).
- **4 bodegas del Marco certificadas:** Barbadillo, González Byass, Lustau, Osborne (10%).
  En `datos/procesado/sostenibilidad.csv`.
- Dashboard: nueva pestaña Gestor **🌱 Sostenibilidad** (nº/% + listado) y distintivo verde
  en la Ficha de bodega. Loader `cargar_sostenibilidad()`.
- Pendiente: CAAE ecológico, consumos (estimados por sector), transporte sostenible.

### Inteligencia de Negocios: oferta enoturística (2026-07-07)
- Scraper generalizado: `ruta_jerez.descargar_catalogo(categoria)` +
  `descargar_oferta_completa()` recorren las 11 categorías de la Ruta. Config:
  `CATEGORIAS_RUTA`, `RUTA_JEREZ_CATEGORIA_BASE`.
- **167 recursos** en `datos/procesado/oferta_enoturistica.csv` (bodegas 41, restaurantes 27,
  recursos culturales 27, naturales 20, actividades 19, alojamientos 14, museos 7,
  turismo accesible 6, enotecas 3, caterings 2, agencias 1).
- Integrado en dashboard (Gestor → Visión general): sección "Oferta enoturística" con
  total, nº categorías y barras por categoría. Loader `cargar_oferta()`.

### Dashboard reorganizado en pestañas (2026-07-07)
- Vista **Gestor**: 3 pestañas (📊 Visión general · 😊 Clientes y experiencia · 💶 Económica
  y mercado). Vista **Bodega**: 2 pestañas (🏭 Ficha · 😊 Reseñas y análisis). Estructura
  lista para añadir pestañas por inteligencia.
- **Backlog completo del proyecto en `docs/pendientes.md`** (fuentes, NLP, 7 inteligencias,
  dashboard, cuestionarios, salidas académicas). Consultarlo al retomar.

### Integración de Dataestur (API oficial) (2026-07-07)
- **API de Dataestur (SEGITTUR) es ABIERTA (sin clave)** y gratuita. Base:
  `https://www.dataestur.es/API-SEGITTUR-v2`. 124 conjuntos oficiales (INE, AEAT, SS,
  Banco de España, SEPE). Spec: `.../mini-mandrake/apidata/openapi.json`. Devuelve CSV
  (sep `;`, decimal `,`, encoding cp1252). Filtro por año/mes y territorio (client-side).
- Módulo **`enolytics/ingesta/dataestur.py`**: `consultar(endpoint, provincia, desde_anio,
  hasta_anio)` → DataFrame; `guardar()`. Catálogo `CONJUNTOS_RELEVANTES`.
- Datos ya descargados en `datos/procesado/dataestur/`:
  - Gasto con tarjeta en **Cádiz** (2024-26, mensual, por origen). Ej.: 342,8 M€ total
    nacional 2024, 91,2 M€ internacional.
  - **Satisfacción/percepción del visitante en Andalucía** (índices: percepción global
    81, productos 66, seguridad 96, clima 96).
- Endpoints útiles: GASTO_TPV_*, IND_SATISFACCION_PERCEPCION_DL, DIRCE_EMPRESAS_TURISMO_DL,
  FRONTUR_DL, EGATUR_DL, TURISMO_RECEPTOR_PROV_PAIS_DL, IPC_CCAA_DL, MUSEO_DL.
  (AFILIACION_TURISMO_DL falló al decodificar — revisar formato.)
- **Integrado en el dashboard (vista Gestor):** sección "💶 Inteligencia Económica y de
  Mercado — Cádiz" con gasto turístico (métricas + evolución mensual + por procedencia) e
  índices de percepción del visitante. Loaders `cargar_gasto_cadiz()`,
  `cargar_satisfaccion_cadiz()` en app.py.
- **Próximo:** más conjuntos Dataestur (empleo, empresas turísticas DIRCE, procedencia
  FRONTUR/EGATUR); confirmar acceso a SABI; organizar el dashboard en pestañas por
  inteligencia. Ver `docs/fuentes_publicas.md` y `docs/plan_7_inteligencias.md`.

### Compartir el dashboard (2026-07-07)
- El dashboard se comparte con el equipo mediante **túnel temporal de Cloudflare**
  (`cloudflared`, binario en el scratchpad de la sesión, sin cuenta). Enlace de esta
  sesión: https://ceiling-corps-provide-batteries.trycloudflare.com
- **TEMPORAL:** solo funciona mientras el Mac esté encendido y corran a la vez el
  dashboard (`streamlit run ...`, puerto 8501) y el túnel. Al reiniciar cambia la URL.
- Para un enlace **permanente** (sin depender del equipo del usuario): pendiente
  publicar en **Streamlit Community Cloud** (gratis, requiere GitHub; se puede
  restringir a los correos del equipo). Ojo al desplegar: crear un `requirements.txt`
  ligero (streamlit, pandas, plotly, openpyxl) — NO subir torch/transformers/playwright.
- Cómo relanzar el túnel: tener el dashboard vivo y ejecutar
  `cloudflared tunnel --url http://localhost:8501` (el binario está en el scratchpad;
  si se borró, se descarga de github.com/cloudflare/cloudflared/releases).

### DIPCA — familia de modelos completa (2026-07-07)
- `enolytics/analitica/ipa.py`: `calcular_dipca(brecha_inicial, brecha_final)` →
  evolución de la brecha competitiva (Gana/Pierde terreno/Estable). **Los 4 modelos
  IPA/IPCA/DIPA/DIPCA de la memoria están implementados y en el dashboard.**
- Dashboard (vista Bodega): sección DIPCA (tabla brecha antes/después + tendencia),
  solo para bodegas con ≥60 reseñas datadas; parte por la mediana de fecha. Helper
  `dipca_bodega()` en app.py.
- Ejemplo: Tío Pepe pierde terreno vs el Marco con el tiempo (brecha Organización
  −0,55 → −1,25), aunque gana en Personal.
- Siguientes mejoras posibles (no imprescindibles): BERT multilingüe, LDA, TripAdvisor,
  otras inteligencias/cuestionarios, automatización incremental por API.

### DIPA temporal (2026-07-07)
- `enolytics/nlp/analisis.py`: `evolucion_atributos(an, freq='Y', min_menciones)` →
  desempeño/menciones por año y atributo (2016-2026). `enolytics/analitica/ipa.py`:
  `calcular_dipa(perf_ini, perf_fin)` → variación + tendencia (Mejora/Estable/Empeora).
- Dashboard (vista Gestor): sección "Evolución temporal (DIPA)" con gráfico de líneas
  por atributo + tabla de tendencias. Helpers `cargar_evolucion()`, `resumen_dipa()`.
- ⚠️ **CORREGIDO EL 10/09/2026 — ESTE HALLAZGO ESTABA MAL ATRIBUIDO.** Decía: *«"Organización
  y reserva" EMPEORA (3,87→3,55 de 2018-20 a 2024-26)»*. **Se habían cruzado dos atributos.**
  Recalculado sobre `sentimiento_atributos.csv` cruzado con el año de la reseña:
  · **"Precio y valor" es el que EMPEORA: 3,87 → 3,70 (−0,18)** — la única variación que supera
    la banda de indiferencia del sentimiento (0,07), y además es el 2.º atributo más importante
    (14,9 %) y el 2.º peor valorado (3,78).
  · **"Organización y reserva" está ESTABLE: 3,47 → 3,54 (+0,07).** Sigue siendo **el peor
    valorado en absoluto (3,52)** y el 3.º más importante (14,8 %), pero **no empeora**.
  · El resto, dentro de la banda: Entorno −0,07 · Gastronomía +0,13 · Instalaciones −0,01 ·
    Personal +0,05 · Vino −0,02 · Visita +0,07.
  **No repetir la versión antigua en ninguna charla ni informe.**
- **Los 4 modelos IPA/IPCA/DIPA de la memoria ya funcionan.** Falta DIPCA (dinámico+
  competitivo) y mejoras NLP (BERT multilingüe, LDA).

### IPCA competitivo por bodega (2026-07-07)
- `enolytics/analitica/ipa.py`: implementado **`calcular_ipca()`** (Albayrak 2015):
  compara desempeño de una bodega vs. media del resto del Marco; brecha + 4 cuadrantes
  (Actuar/Fortaleza/Ventaja menor/Debilidad menor). `PuntoIPCA`, `clasificar_cuadrante_ipca`.
- Dashboard (vista Bodega): sección IPCA con gráfico (importancia vs brecha) y tabla
  (bodega vs media Marco). Helpers `ipca_desde_anotadas()`, `figura_ipca()` en app.py.
- Ejemplos reales: Tradición casi todo +brecha (fortalezas); González Byass/Tío Pepe
  todo −brecha (por detrás del Marco). Modelos IPA que faltan: DIPA/DIPCA (temporal).

### IPA por bodega (2026-07-07)
- Dashboard (vista Bodega) ahora muestra, por bodega: reseñas con texto, gráfico de
  sentimiento, **su propio gráfico de cuadrantes IPA**, y desplegable de reseñas con
  atributos detectados. Helpers en `app.py`: `cargar_resenas_anotadas()` (cache),
  `ipa_desde_anotadas()`, `figura_ipa()`. Guard: IPA por bodega solo si ≥3 atributos.
- Contrastes reales: Tradición 4,78-5,00 (boutique) vs González Byass/Tío Pepe 3,8-3,97
  (volumen alto, notas más bajas). Finca La Pintora solo 6 reseñas → avisa de muestra escasa.

### CORPUS COMPLETO descargado y analizado (2026-07-07)
- **10.972 reseñas** reales de Google (41 bodegas, 7.258 con texto), 2011→2026. En
  `datos/crudo/resenas/corpus_google_completo.xlsx`; normalizado a `datos/procesado/resenas.csv`.
- Coste real de la descarga: ~36 $ (dentro del saldo de 40 $).
- **NLP+IPA sobre el corpus:** 90,2 % sentimiento positivo. Importancia/desempeño:
  Visita 4,61 · Instalaciones 4,57 · Vino 4,58 · Personal 4,67 · Precio 4,03 ·
  **Organización/reserva 3,66 (punto débil claro)** · Entorno 4,74.
- **Insight clave:** la logística de la visita (reservas, esperas) es el talón de
  Aquiles del Marco; coherente con Meneses et al. citado en la memoria.
- Dashboard actualizado con el corpus real (censo + cuadrantes IPA en vivo).
- Pendiente de afinar: léxico ES vs reseñas multilingües → BERT multilingüe mejorará.

### Limpieza previa al corpus completo (2026-07-07)
- **Emilio Hidalgo añadida al catálogo** (bodega piloto que faltaba; ahora 42 bodegas).
  Identidad Google confirmada ("Emilio Hidalgo", nota 4,7). Datos de ficha por completar.
- **AC Wines excluida** de la descarga automática: sin listado propio claro en Google
  (se confundía con Barón / "Alucinante wine"). Marcada en catálogo con `nota_datos`. Revisar a mano.
- **Descarga del corpus por place_id** (más fiable que por nombre): fichero
  `datos/crudo/resenas/consultas_corpus_completo.txt` = 40 place_ids + Emilio Hidalgo por
  nombre. Mapa `datos/procesado/mapa_placeid_bodega.csv` (place_id → bodega) para reconstruir.
- Normalizador ETL actualizado: mapea la bodega por place_id (si la consulta fue un
  place_id) o por texto. Estimación corpus: ~10.900 reseñas ≈ 33 $.
- **LANZADO (2026-07-07):** cargados 40 $ y confirmada la descarga del corpus completo
  en Outscraper (41 consultas, ~12.300 reseñas estimadas, ~36 $, tarda 2-10 h). Corre en
  segundo plano; el resultado quedará en la pestaña "Tareas" (disponible 30 días).
- **PRÓXIMO al retomar:** el usuario descarga el XLSX del corpus desde Tareas → yo lo
  normalizo (`etl.procesar_y_guardar`) → reejecuto NLP+IPA sobre las ~12k reseñas →
  actualizo dashboard + añado IPA por bodega. Tras ello: rellenar place_id de Emilio
  Hidalgo en el mapa, y resolver AC Wines a mano.

### NLP + IPA end-to-end (prueba de concepto) (2026-07-07)
- **Módulo NLP** `enolytics/nlp/analisis.py`: sentimiento por estrellas + extracción de
  atributos por léxico (aspect-based). 7 atributos: Vino y cata, Personal y trato,
  Visita y experiencia, Instalaciones, Precio y valor, Entorno y viñedo, Organización.
  `anotar_resenas()`, `tabla_importancia_desempeno()` (importancia=nº menciones,
  desempeño=nota media).
- **Pipeline completo funcionando**: reseñas → atributos → importancia/desempeño →
  `ipa.calcular_ipa()` → cuadrantes. Integrado en el dashboard (vista Gestor) con
  **gráfico de cuadrantes IPA** (plotly scatter con líneas de umbral).
- Resultado POC (154 reseñas con texto): fortalezas = Vino/Visita/Instalaciones
  (nota 4,6-4,75); señales de mejora = Precio y Organización (nota 4,0). Válido como
  demostración del método, NO como conclusión (muestra pequeña, sesgo positivo, léxico ES).
- Con corpus completo + BERT multilingüe se afinará; la forma del pipeline es la misma.

### Pipeline de reseñas + dashboard integrado (2026-07-07)
- **Normalizador ETL** `enolytics/etl/resenas.py`: convierte el export de Outscraper
  en dataset limpio (`datos/procesado/resenas.csv`, 197 reseñas de muestra) + censo
  (`datos/procesado/censo_google.csv`). Vincula cada reseña con la bodega del catálogo
  por la consulta. Funciones: `procesar_y_guardar()`, `cargar_resenas()`, `cargar_censo()`.
- **Dashboard ampliado** (`enolytics/dashboard/app.py`): vista Gestor con métrica de
  reseñas totales, mapa, censo (gráficos nº reseñas y nota) y tabla; vista Bodega con
  nota/total/muestra y listado de reseñas con estrellas y texto. Validado con el usuario.
- Reseñas son **multilingües** (ES, EN, DE, IT…) → el NLP necesitará modelo multilingüe.
- Decisión del usuario: **seguir gratis con la muestra**, avanzar en NLP/dashboard como
  prueba de concepto; bajar el corpus completo (~35 $) más adelante.
- **Próximo paso:** montar NLP (sentimiento + temas/atributos) sobre la muestra con
  sklearn (ya instalado, sin coste), como base de los futuros IPA. transformers/torch
  aún NO instalados (para BERT cuando toque el corpus completo).

### Censo de reseñas de Google hecho (2026-07-07)
- Vía **panel web de Outscraper (plan gratuito, 0 €)**, servicio "Google Maps Reviews",
  límite 5 reseñas/bodega. Las 41 bodegas resueltas.
- **11.084 reseñas** totales en Google, nota media ponderada **4,56**. Censo en
  `datos/procesado/censo_google.csv`. Muestra en `datos/crudo/resenas/censo_google_41bodegas.xlsx`.
- Export de Outscraper trae 32 columnas (nombre, place_id, rating, reviews total,
  y por reseña: texto, autor, puntuación, fecha, respuesta del propietario, likes…).
- **Hallazgo clave:** descargar TODAS las reseñas de Google costaría ≈ **33 $**
  (Google Maps Reviews a ~$3/1000). Trivial frente a los 4.000 €. → merece la pena
  bajar el corpus completo, no solo muestras.
- **A corregir:** (1) "Bodegas AC Wines & Spirits" se confundió con Bodegas Barón
  (mismo place_id) → afinar su consulta; (2) Viñedos El Piraña tiene 0 reseñas.
- Método de consulta que funciona: texto "Nombre, Localidad, España", uno por línea
  (fichero `datos/crudo/resenas/consultas_41_bodegas.txt`). Subir CSV es premium 👑.
- Nota: la **API** de Outscraper exige saldo (mín. 10 $); el **panel web** es gratis
  hasta 500 registros. Para el corpus completo habrá que añadir crédito.

### Dónde nos quedamos (2026-07-01, fin de sesión)
- **Cuenta de Outscraper creada** (plan gratuito, sin tarjeta, saldo $0.00).
- **Pendiente:** al ir a "API & integraciones" para generar el token, aparece el
  aviso *"Activar acceso a API — Añade créditos a tu cuenta para usar la API"*. Falta
  comprobar si el token se genera sin meter saldo (haciendo clic en el recuadro
  "Haga clic para generar token de API").
- **Plan A:** si el token funciona sin pagar → pasar `OUTSCRAPER_API_KEY` y montar la
  descarga por API.
- **Plan B (si la API exige saldo):** usar el **panel web gratis** (Servicios →
  Google Maps Reviews) con los 500 registros gratis, ejecutar las 41 bodegas,
  **descargar CSV/Excel** y cargarlo en el pipeline (mismo resultado, 0 €).
- Retomar por aquí en la próxima sesión.

### Decisiones abiertas pendientes
- ¿Alcance = solo las 41 bodegas de la Ruta, o ampliar a todo el universo de bodegas
  del Marco (Consejo Regulador, Google Maps)?
- Scraper de reseñas: ¿propio o API de terceros?
- ¿Añadir Bodegas Emilio Hidalgo (piloto) al catálogo manualmente?
