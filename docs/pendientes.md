# ENOLYTICS — Tareas pendientes (backlog)

> Lista viva de todo lo que queda por hacer, para no perder el hilo entre sesiones.
> Marca con [x] lo completado. Última actualización: 2026-12-11 (plan de mejora tras la evaluación como gestor). Antes: 2026-10-28 (pase de registro
> profesional, logos FEDER al área principal, y frecuencia MENSUAL decidida para la
> automatización de reseñas).

## 🎯 PLAN DE MEJORA TRAS LA EVALUACIÓN COMO GESTOR (11/12/2026)

Origen: dos ejercicios de rol, como gestor de destino y como gestor de enoturismo de bodega.
Detalle en `docs/evaluacion_gestor_destino.md` y `docs/evaluacion_gestor_bodega.md`.
Conclusión común: cifras coherentes, menos método a la vista, recomendaciones sin plantilla,
seguimiento de actuaciones; el destino ve datos agregados y la bodega, su ficha en privado.

**1. Coherencia de cifras ✅ HECHO el 11/12 (sin commit todavía)**
- [x] Una sola cifra por atributo. **Hecho:** «Aspectos valorados» usa ya el sentimiento
  (`reputacion.aspectos(..., sentimiento=)`, umbrales 4,00 / 3,70) y la tarjeta del Resumen
  redondea igual que la recomendación. «Aspectos valorados» da la nota media en estrellas de las
  reseñas que mencionan el atributo (`reputacion.aspectos`); el resto da el sentimiento BERT.
  Ejemplos: Organización y reserva 3,53 / 3,54 / 4,05; Personal y trato 4,33 / 4,66.
- [x] Cruceristas: el último año en todas las vistas. **Hecho:** tarjetas con 2025; la
  comparación con ACEVIN sigue en 2024, rotulada, y el hallazgo y la recomendación dicen lo de
  2025. Mercado y la recomendación usan 2024
  (696.151, +2,4 %); Escenarios usa 2025 (624.540, −10 %).
- [x] (**Hecho:** se calcula, ya no está escrito a mano) Porcentaje de 5★: 76 % en el Resumen y 79 % en la nota del perfil de atributos.
- [x] (**Hecho:** Resumen y fichas usan los últimos 12 meses frente a los 12 anteriores; la
  media histórica queda como dato secundario. «Qué ha cambiado» sigue con su referencia de 24
  meses, rotulada) Nota del destino: 4,57 global, 4,68 en 12 meses y 4,65 en 2025. Dejar una cifra
  principal y el resto como detalle.
- [x] (**Hecho**, ahora «2,95 / 5 · últimos 12 meses») Ficha de bodega: «Valoración global 4,68» con «−1,95» debajo parece una caída a 2,73.
- [x] (**Hecho:** los «pierde terreno» sin otra señal van en una sola recomendación de
  prioridad baja, que avisa si la bodega mejora en 12 meses; las dos bodegas revisadas pasan
  de 8 a 5 recomendaciones) Bodega que mejora: «Qué ha cambiado» dice «mejora excepcional» y las recomendaciones dicen
  «pierde terreno» en 4 atributos. No pueden contradecirse.
- [x] (**Hecho:** `_num_es`, separadores de Plotly y `_coma_decimal` en las
  recomendaciones) Decimales con coma en toda la app y en las recomendaciones (40.4 €, 3.54/5).

**2. Confidencialidad (bloqueante para enseñarla a las bodegas)**
- [ ] Vistas del destino sin nombres de bodegas: la recomendación de respuesta a reseñas
  nombra a una bodega, y Competencia tiene un gráfico de 15 bodegas con nota.
- [ ] Acceso privado por bodega a su ficha.
- [ ] Sin nombre de autor en las reseñas (enlaza con el bloque RGPD de abajo).

**3. Recortar ✅ casi todo HECHO el 11/12 (sin commit todavía)**
- [x] (**Hecho**) Llevar a Metodología los desplegables «Categoría SEGITTUR · Indicadores previstos».
- [x] (**Hecho:** una línea y el resto plegado) Reducir el perfil nacional de ACEVIN a una línea.
- [x] (**Hecho:** frase de conclusión y gráfico plegado en IPA, perfil, DIPA y co-ocurrencias; en la ficha de bodega, una lista «por delante / en línea / por detrás del Marco» antes del desplegable) Gráficos de método (co-ocurrencias, Kano, DIPA, IPA/IPCA/DIPCA de bodega): dejar una
  frase de conclusión y mover el gráfico a un desplegable o a Metodología.
- [x] (**Hecho en parte:** máximo 3 de prioridad alta por lista, ordenadas por evidencia; «Organización y reserva» ya no se repite; el zoom pasa a prioridad media. **Falta:** reducir el número total en el destino, hoy 12) Recomendaciones: de 3 a 5 por destino o bodega, sin repeticiones (Organización y reserva
  sale 3 veces), sin «pierde terreno» con diferencias mínimas, ordenadas por impacto (hoy el
  zoom de la web sale en rojo).
- [x] (**Hecho:** quitado del Resumen, decisión de Antonio) Semáforo por área: hoy cuenta recomendaciones (circular). Replantearlo o quitarlo.
- [x] (**Hecho:** simulador combinado de tres palancas con la descomposición en cascada; fuera «Respuesta a críticas» y «Calidad percibida». **Falta:** coste y plazo) Escenarios: combinados, con coste y plazo, o quitarlo.
- [ ] Ficha de bodega: convertirla en «revisa tu ficha» (qué falta o está desactualizado).
- [x] (**Hecho en parte:** «Núcleo» en vez de «Core», nota frente a la media del grupo y mapa plegado. **Falta:** comparar atributos y precio con el grupo) Grupo competitivo: explicar por qué es competidor, etiquetas en español y comparar la
  bodega con su grupo, no con la media del Marco.

**4. Diagnósticos poco creíbles ✅ HECHO el 11/12 (sin commit todavía)**
- [x] (**Hecho:** nueva descarga `capacidad_puertas.csv` de Dataestur; la recomendación pasa a «Atraer desde Sevilla y Málaga…», prioridad media: los 7 países sin vuelo a Jerez sí vuelan a Sevilla o Málaga) Vuelos: incluir Sevilla y Málaga como puertas de entrada; no proponer rutas directas a
  Jerez desde EE. UU. o Italia.
- [x] (**Hecho:** «Explorar el crucerista como cliente de otoño», hipótesis, prioridad media) Cruceristas: dato 2025; presentar como hipótesis mientras no haya dato de conversión.
- [~] Google Trends: añadir «sherry» para la demanda internacional. **Hecho en parte:** el diagnóstico y la fuente dicen ya «búsquedas desde España». **Falta:** consulta mundial («sherry wine» frente a «rioja wine»…); `pytrends` no está instalado en el iMac (está en `requirements-dev.txt`).
- [x] (**Hecho**) Rioja Alta frente al Marco: avisar de que son solo 3 rutas con dato de ingresos.

**5. Lo que falta (por orden de valor)**
- [x] (**Hecho el 11/12:** `ingesta/demanda_ine.py` y panel al principio de Visitantes; Jerez, El Puerto y Chiclana, Sanlúcar no es punto turístico del INE) Pernoctaciones y ocupación (INE, Encuesta de Ocupación Hotelera) de Jerez, El Puerto y
  Sanlúcar, y las viviendas turísticas.
- [x] (**Hecho el 11/12:** turismo receptor por país y turismo interno por municipio de origen, nueve municipios del Marco, 2019-2026. **Falta:** usarlo en el motor de recomendaciones y en lugar del idioma de las reseñas) Movilidad INE por telefonía móvil (ya en la lista).
- [~] (**Hecho el 11/12:** `analitica/bandeja.py` y panel en Análisis por bodega → Reseñas; orden, filtros y borradores por plantilla en 7 idiomas, que el equipo revisa antes de publicar. **Falta:** aviso por correo, y marcar como contestada desde la app; hoy hay que esperar a la siguiente descarga de Google) Bandeja de reseñas por bodega: nuevas y críticas sin contestar arriba, filtros, borrador
  de respuesta en el idioma del cliente y aviso por correo.
- [ ] Temas concretos sacados de las reseñas: horarios, idioma de la visita, precio
  mencionado, tamaño del grupo, guía.
- [ ] Precios y catálogo de visitas (ya pendiente como «precios A/B»).
- [ ] Objetivos y metas del plan estratégico, con su avance.
- [ ] Seguimiento de actuaciones: hecha, cuándo y qué efecto ha tenido.
- [ ] Informe del destino periódico y descargable; vista por municipio.
- [ ] Calendario de eventos y su efecto en la demanda.
- [ ] Otras plataformas: TripAdvisor, GetYourGuide, Civitatis.
- [ ] Datos propios de cada bodega (visitas, ventas, reservas), si los quiere aportar.
- [ ] **Visitantes del SIIT de Jerez** (https://siit.jerez.es/, idea de Antonio del 15/12):
  sacar las cifras de visitantes que publica el SIIT, el sistema de información turística del
  Ayuntamiento de Jerez, y **cruzarlas con la movilidad por telefonía móvil del INE** (ya descargada en
  `datos/procesado/demanda_ine/`). Sirve para contrastar las dos fuentes y acercarse a cuántos
  visitantes recibe el Marco y cada bodega, porque hoy la app no estima visitantes por bodega
  (solo el total del Marco de ACEVIN).
- [ ] **Estimar los visitantes de cada bodega** (petición de Antonio del 16/12). Hoy la app solo
  tiene el total del Marco (ACEVIN: 340.309 visitas a bodegas en 2024) y usa las reseñas para la
  estacionalidad, no para el volumen. Propuesta, tomada del prototipo v3:
  1. Repartir las visitas de ACEVIN según la parte de reseñas de Google de cada bodega.
  2. Repartirlas por meses con el calendario de visitas a bodegas del SIIT de Jerez (tarea anterior).
  3. Ajustar el reparto con las cifras reales de las bodegas que quieran darlas («Datos propios de
     cada bodega»). Así se corrige el sesgo: las bodegas con mucho visitante extranjero reseñan más.
  4. Mostrarlo siempre como **estimación**, con un intervalo, nunca como recuento. Que cada bodega vea
     solo la suya; nada de ordenar bodegas por visitantes con su nombre.
  5. Después, añadir el reparto por municipio (tabla «El Marco por municipio» del prototipo v3).
- [ ] **Pedir las respuestas de Jerez de la encuesta de ACEVIN** (petición de Antonio del 16/12).
  La encuesta «#ILOVEENOTURISMO» (Qualtrics, gestionada por Eurecat) alimenta el informe de perfil
  de la demanda, pero ACEVIN solo publica cifras de España. Pedir a la Ruta del Vino y Brandy del
  Marco de Jerez o a ACEVIN las respuestas del Marco (sin datos personales: sin correos del
  sorteo) para tener el perfil del visitante de Jerez en lugar de la referencia nacional, y
  contrastar sus notas de 0 a 10 con los temas de las reseñas.
- [ ] **Pedir los resultados del caso de uso de enoturismo de SEGITTUR** (petición de Antonio del
  21/12). La Plataforma Inteligente de Destinos de SEGITTUR tiene un caso de uso de enoturismo que
  se probó en **Jerez de la Frontera** y Logroño. Solo está publicado el diagnóstico (estado del
  arte de 2023, que respalda el planteamiento de ENOLYTICS: no hay cuadros de mando de enoturismo
  ni datos actualizados, de escucha activa o de intención de viaje). Pedir a SEGITTUR o al
  Ayuntamiento de Jerez el **modelo de medición** (E5), los **resultados de la validación en
  Jerez** (E6) y el **cuadro de mando** (E7), para alinear nuestros indicadores con el modelo
  oficial. Ver si hay sitio en el grupo de trabajo de Enoturismo Inteligente (creado en julio de
  2025, incluye universidades). Resumen y documentos en `docs/caso_uso_enoturismo_segittur.md` y
  `docs/caso_uso_enoturismo_segittur/`.
- [ ] **Actualizar todos los datos de la plataforma** (petición de Antonio del 15/12). Hoy solo las
  **reseñas** se actualizan solas (`.github/workflows/actualizar-corpus.yml`, el día 1 de cada mes).
  El resto se descargó a mano en su día y se queda viejo: INE (hoteles, viviendas, telefonía),
  Dataestur (gasto con tarjeta, satisfacción), ACEVIN, cruceros, vuelos, Google Trends, oferta de
  la Ruta, precios, accesibilidad, sostenibilidad y auditoría web. **La conexión con la API de
  Dataestur ya existe** (`enolytics/ingesta/dataestur.py`), pero solo se usa al descargar a mano:
  la app lee los CSV guardados (más rápida y no se cae si la API falla). Ejemplo: el gasto con
  tarjeta y la satisfacción son del 07/07/2026. Lo que haría falta:
  1. **Inventario** de cada fuente: qué archivo genera, de dónde sale, cada cuánto publica datos
     nuevos la fuente y si se descarga sola o hay que hacerlo a mano (ACEVIN publica una vez al
     año en informe; INE y Dataestur, cada mes).
  2. **Un guion que lo actualice todo** (`scripts/actualizar_datos.py`) llamando a las funciones
     `descargar_todo` que ya existen en `enolytics/ingesta/` (acevin, conectividad_aerea,
     cruceros, demanda_ine, google_trends, ruta_jerez), con `--simular` como el de las reseñas.
  3. **Automatizarlo** en GitHub Actions con la frecuencia de cada fuente, igual que las reseñas.
  4. **Fecha de cada dato a la vista** en la app («datos de octubre de 2026») y un aviso cuando
     una fuente lleve demasiado tiempo sin actualizarse.
  5. Lo que no se puede descargar solo (informes en PDF, precios que verifica el equipo):
     recordatorio en el calendario y una nota de cómo hacerlo.

  ✅ **Hecho el 16/12: Dataestur e INE se actualizan solos.** `scripts/actualizar_dataestur.py`
  (con `--simular`) y `.github/workflows/actualizar-dataestur.yml`, el día 15 de cada mes. Renueva
  gasto con tarjeta, satisfacción, ocupación hotelera, viviendas turísticas y telefonía (receptor e
  interno). Solo escribe si hay meses nuevos y la descarga pasa las comprobaciones (columnas, no
  retroceder, no perder filas); deja registro en `datos/procesado/historial_datos_oficiales.csv`.
  Primera pasada en local: gasto hasta 06/2026 y satisfacción hasta 10/2026 (Dataestur había
  revisado de paso valores antiguos de satisfacción y el gasto provisional de 05/2026). Pruebas en
  `tests/test_actualizar_dataestur.py`. Límite conocido: si no hay meses nuevos, no recoge las
  revisiones de meses antiguos.

  ✅ **Ampliado el 16/12 (tarde):** el guion pasa a llamarse `scripts/actualizar_datos.py` y el
  proceso `.github/workflows/actualizar-datos.yml`. Ahora también actualiza **cruceros, vuelos**
  (tráfico, asientos a Jerez/Sevilla/Málaga, búsquedas, reservas y resumen por mercado) y
  **Google Trends** (opcional: si Google lo bloquea desde GitHub, queda «no disponible» sin hacer
  fallar la pasada). Primera pasada: cruceros y tráfico hasta 10/2026, asientos hasta 01/2027,
  búsquedas y reservas hasta 12/2026, Trends hasta 12/2026. De paso:
  - **Dataestur cambió la tabla de puertos:** sin filtro ya solo da el total de España; ahora se
    pide puerto a puerto (`cruceros.descargar_puertos`). La descarga a mano también estaba rota.
  - **Reintentos** ante errores pasajeros del servidor de Dataestur (un 502 el mismo día).
  - **Fecha de cada dato a la vista (puntos 1 y 4):** registro de fuentes en `enolytics/fuentes.py`
    (qué es, quién lo publica, cómo se actualiza, retraso normal). Cada pestaña del análisis del
    destino dice hasta cuándo llegan sus datos, y Metodología tiene la tabla completa con estado
    🟢 al día · 🟡 revisar · 🔴 atrasada.

  **Queda a mano (punto 5):**
  - **ACEVIN** (sale 🟡): el informe de 2025 debería estar publicado (el de 2024 salió en
    octubre de 2025). Buscarlo en el Observatorio de las Rutas del Vino, añadir su dirección a
    `enolytics/ingesta/acevin.py` y ejecutar `acevin.descargar_todo()`. A 16/12 aún no está
    en la web del Observatorio (el último es el de 2024).
    ✅ Desde el 16/12, el día 15 de cada mes el flujo «Actualizar datos oficiales y de
    mercado» revisa la página del Observatorio y, si hay un PDF nuevo, abre un aviso
    («issue») en GitHub que llega por correo. No lo descarga: una persona revisa las cifras.
  - ✅ **Perfil del enoturista de ACEVIN** actualizado el 16/12 a la edición 2025-2026
    (1.477 encuestas de 19 Rutas; antes era la de 2023). Cada edición cambia el formato del
    PDF: para la siguiente (septiembre de 2027) añadir su dirección y sus patrones en
    `acevin.py`; si falta algún indicador, el programa no escribe nada y avisa.
  - **Capturas de las webs de las bodegas, la Ruta y OpenStreetMap** (auditoría, accesibilidad,
    sostenibilidad, catálogo, transporte): revisar cada 6 meses (la próxima, enero de 2027).
    Al rehacerlas, poner la fecha nueva en `fecha_captura` de `enolytics/fuentes.py`.
  - **Precios:** revisión anual del equipo (la próxima, julio de 2027).
  - Que la app diga «hace falta revisar» a una persona concreta (correo o aviso), no solo en
    Metodología.
- [ ] **Caja para preguntar a Claude en la portada (Resumen)** (idea de Antonio del 15/12; sin
  empezar). El usuario escribe una pregunta y Claude responde con los datos de la plataforma.
  Antes de hacerla hay que decidir:
  - **Clave de la API de Anthropic:** irá en los «secrets» de Streamlit Cloud, nunca en el
    repositorio. La pone Antonio (o quien gestione la cuenta), no Claude.
  - **Acceso:** la web es pública y cada pregunta cuesta dinero. Proteger la caja con un código
    de acceso y limitar el número de preguntas por sesión.
  - **Qué datos se le pasan:** solo cifras agregadas (destino, recomendaciones, sentimiento por
    atributo, INE, reseñas y nota por bodega), nunca nombres de autores de reseñas.
  - **Reglas de respuesta:** en español, citando de dónde sale cada cifra, sin inventar datos y
    sin rankings públicos de bodegas con nombre.
  - Técnica: paquete `anthropic` en `requirements.txt`, modelo `claude-opus-5-5`, respuesta
    mostrada poco a poco (streaming) y aviso si la clave no está configurada.
- [ ] **Ideas tomadas de enolytics.com** (plataforma comercial de EE. UU. para bodegas, revisada
  el 15/12; el análisis está en Dropbox, fuera del repositorio). Solo las que sirven al enoturismo:
  - **«Tus tres prioridades de este mes»** al abrir la vista de bodega: las tres acciones más
    importantes, sacadas de las recomendaciones ya priorizadas.
  - **Informe mensual corto del destino** (como su SNAPSHOT gratuito): una página con lo que ha
    cambiado en el mes. Va con el punto «informe periódico del destino».
  - **Comparación anónima de cada bodega con su grupo** (tamaño, tipo de visita, zona), sin
    nombres de las demás. Va con el bloque 2 de confidencialidad.
  - **Menú de informes por correo:** cada bodega elige qué recibe y cada cuánto (críticas nuevas,
    resumen mensual). Va con el aviso por correo de la bandeja de reseñas.
  - **Registro de visitantes en la bodega:** de dónde vienen y cómo reservan. Es el dato propio
    que más falta; va con «datos propios de cada bodega».
  - **Casos de éxito con cifras** de las bodegas piloto (qué hicieron con ENOLYTICS y qué pasó),
    útiles para la transferencia y la justificación FEDER.
- [ ] **Integrar el prototipo de Paula** (artefacto de Claude hecho en local; aviso del 15/12).
  **En espera: Paula quiere mejorarlo antes.** Cuando esté:
  1. Pedirle el código (archivo `.html` o `.jsx` descargado del artefacto) o el enlace
     compartido, y que indique qué datos usa (reales o de ejemplo) y qué le gusta más.
  2. Hacer una tabla de su prototipo frente al nuestro: ya lo tenemos, ella lo resuelve mejor,
     no lo tenemos. Decidir con Paula qué entra.
  3. Rehacer en Streamlit lo elegido, con nuestros datos reales (no se puede pegar el código
     tal cual). Las cifras de ejemplo de un artefacto se toman como diseño, no como dato.
- [ ] Resto de la Ruta (restaurantes, tabancos, hoteles) y reputación comparada con otras
  rutas.
- [ ] Algo útil para las 25 bodegas sin muestra suficiente (perfil de Google, grupo, lecturas
  conjuntas).

## 🚨 RGPD — DATOS PERSONALES EN UN REPOSITORIO PÚBLICO (detectado el 18/11/2026)

- [ ] **`datos/procesado/resenas.csv` está versionado en un repositorio público y contiene
  10.971 nombres de autor (10.159 personas distintas), el texto de cada reseña y el enlace
  directo a ella.** Confirmado: la API de GitHub da `"visibility": "public"` para
  `Antonio-Ramos-UCA/enolytics`.

  **Atenuante:** son reseñas que ya son públicas en Google Maps.
  **Agravante:** está también en el **historial de git**, así que borrar el fichero hoy no lo
  retira de las versiones anteriores. Y lo publica un proyecto universitario con financiación
  pública, que es el contexto en que peor sienta.

  `sentimiento_atributos.csv` **sí está limpio**: solo `resena_id`, sin nombres.

  **Por qué no se arregló en el momento:** no es una corrección de un minuto.
  1. El cuadro de mando **lee ese fichero y enseña el nombre del autor** en las reseñas de
     ejemplo (`app.py`, expander «Ver reseñas con texto»). Quitar la columna obliga a tocar la app.
  2. Hacer privado el repositorio **rompe el despliegue**: Streamlit Community Cloud gratuito
     exige repositorio público.
  3. Limpiar el historial exige `git filter-repo` y un `force-push`.

  **Plan propuesto (un par de horas):** quitar `autor` y `enlace_resena` del CSV versionado ·
  sustituir el nombre por un seudónimo estable derivado del `resena_id` en la app · decidir
  aparte si se reescribe el historial.

  ⚠️ **Mientras no se arregle**, cualquier extracto que salga del proyecto —empezando por el de
  Daniela— va seudonimizado sin excepción.

- [ ] **Residuo: hay nombres de personas DENTRO del texto de las reseñas** (detectado el
  18/11/2026 al verificar el extracto de Daniela). Seudonimizar la columna `autor` no los quita:
  el visitante menciona a su guía («nuestra guía Lucía») o firma la reseña. **No se pueden borrar
  automáticamente sin destrozar el corpus**, porque un filtro de nombres se llevaría *Pedro
  Ximénez* (un vino), *Pedro Romero* y *Luis Pérez* (bodegas) o *González Byass*. De 12
  coincidencias examinadas, 5 eran marcas o fundadores históricos y 7 personas reales.
  **Mitigación aplicada:** aviso explícito en el material de Daniela y en su plan, con la regla
  de sustituir por `[guía]` o `[visitante]` al citar. **Si algún día se quiere resolver de
  verdad**, haría falta reconocimiento de entidades con una lista blanca del dominio.

## Datos y fuentes
- [ ] **SABI** — confirmar acceso de la UCA (biblioteca) para facturación/empleo por bodega (inteligencia económica y de negocios). Alternativa: Registro Mercantil/BORME.
- [x] 🐛 **BUG DEL CLIENTE DATAESTUR CORREGIDO** — algunos endpoints (`PUERTOS_DL`, `AFILIACION_TURISMO_DL`) **devuelven un fichero Excel, no CSV**. El cliente solo leía CSV y fallaba con "No se pudo decodificar". Ahora detecta el formato por la firma del contenido (`PK` = cabecera zip de xlsx) y el content-type. **Esto desbloquea el empleo turístico (`AFILIACION_TURISMO_DL`), que llevaba semanas atascado y es un indicador de la Tabla 1 a cero.**
- [x] ⭐ **CRUCEROS — puerto de la Bahía de Cádiz** (`enolytics/ingesta/cruceros.py`, idea de Antonio). **HALLAZGO ENORME: 696.151 cruceristas en 2024, MÁS que los 425.652 visitantes de TODAS las bodegas del Marco juntas.** 6º puerto de España. Atracan a **40 min de Jerez** y hacen excursión de día (ACEVIN: ~30% de enoturistas no pernocta). **Y su pico es octubre-noviembre, justo cuando el enoturismo cae** → en **noviembre**: cruceros al 85% de su máximo, enoturismo al 54%. **Es la prioridad FEDER P4A (desestacionalizar) servida en bandeja.** Recomendación de prioridad alta: excursiones de medio día empaquetadas con navieras y receptivos.
- [ ] **Más conjuntos de Dataestur** — empleo turístico (¡ya se puede leer!), empresas turísticas (DIRCE), procedencia de extranjeros (FRONTUR/EGATUR/TURISMO_RECEPTOR), precios (IPC), museos.
- [x] **Google Trends** (pytrends) — interés de búsqueda "bodegas Jerez" vs Rioja/Ribera/Rías Baixas (últimos 5 años) + origen por CCAA. En `datos/procesado/google_trends/`. Hallazgo: Jerez 2º de 4 (media 37; líder Rioja 56), tendencia −15% (2 años vs 2 años). Módulo `enolytics/ingesta/google_trends.py`.
- [x] **Ampliar scraping de la Ruta** — 167 recursos en 11 categorías (bodegas 41, restaurantes 27, recursos culturales 27, naturales 20, actividades 19, alojamientos 14, museos 7, turismo accesible 6, enotecas 3, caterings 2, agencias 1). En `datos/procesado/oferta_enoturistica.csv`. Falta: agenda de eventos + enriquecer fichas (GPS) de no-bodegas.
- [ ] **TripAdvisor** — segunda fuente de reseñas (más visitante internacional), vía Outscraper.
- [ ] Otras plataformas de reseñas: **Civitatis, GetYourGuide** (precios de experiencias, canales de reserva), **Vivino**.
- [~] **Precios de las visitas/experiencias** — módulo `enolytics/ingesta/precios.py` (extractor con **humano en el bucle**: recorre la web propia de cada bodega, localiza páginas de visitas/reservas y saca importes en € **con su contexto** y nivel de confianza; filtra ruido de tienda). Lote sobre 38 webs → `precios_experiencias_candidatos.csv` (148 candidatos: 85 confianza alta, 19 bodegas `ok`). Las webs SPA (W&H, Osborne…) no las lee el scraper → resueltas por **WebFetch/WebSearch** de su página de visitas. Seed curado y verificado en `precios_experiencias.csv` (13 experiencias con precio + fuente/método/confianza; 4 "a consultar"). **Precios de referencia:** W&H 25-80 €, Osborne 25/70 €, Barbadillo 45-90 €, Cayetano 15-50 €, González Byass 25-98 €, Argüeso 15 €, Díez Mérito 9/18 €, Luis Pérez 25 €, Gutiérrez Colosía 15/32 €, Álvaro Domecq 20 €, Tradición hasta 315 €. **Falta:** (1) el equipo verifica los candidatos `alta` del scraper y los pasa al CSV curado; (2) cuestionario para las "a consultar" y cooperativas pequeñas; (3) **cablear el precio al motor de competidores** (dimensión que ya lo espera) y a una métrica real de "Precio y valor".
- [x] **ACEVIN — visitantes por ruta del vino** (`enolytics/ingesta/acevin.py`): descarga los informes oficiales del Observatorio RVE (PDF) y extrae visitantes por ruta 2022-2024 → `datos/procesado/acevin/visitantes_rutas.csv`. **Hallazgo: el Marco de Jerez es 1º de España en 2024 (425.652, +11,2%), adelantando a Rioja Alta (−18,6%).**
- [ ] **Censo de reseñas de otras rutas** (Rioja, Ribera) para comparar *reputación online entre destinos* (requiere Outscraper).
- [x] **Oferta y precios comparados entre rutas** — ACEVIN: `oferta_rutas.csv` (37 rutas), `ingresos_rutas.csv` (parcial). ⚠️ **OJO, hallazgo corregido el 28/10/2026.** Durante meses figuró aquí que «el Marco es 1º en visitantes pero 7º en oferta», y de ahí salía una recomendación. **No es una comparación válida:** el ranking de oferta se calcula sobre las 37 rutas con dato de servicios y el de visitantes sobre las 6 que publican visitantes. Además, con 111 servicios el Marco está en el **percentil 81** de oferta (mediana 67). Y la oferta **no explica** la monetización: Rioja Alta 112 servicios y 70,0 €/visita, Penedès 250 y 52,0 €, Marco 111 y 40,4 € (correlación −0,12). **El hallazgo que sí se sostiene: el Marco ingresa 40,4 € por visita frente a los 70,0 € del líder, con una oferta equivalente. La brecha está dentro de la visita.** Falta: precios de experiencias (Civitatis/GetYourGuide).
- [ ] **Estrategias diferenciadoras** de otras rutas (análisis cualitativo) — indicador de la Tabla 1 aún sin cubrir.
- [x] **Certificaciones de sostenibilidad** — FEV SWfCP cruzado (4: Barbadillo, González Byass, Lustau, Osborne) + **auditoría web de sostenibilidad** por 7 ejes (`enolytics/ingesta/sostenibilidad.py`): 10 bodegas comunican ecológico; Miguel Domecq 7/7. En `datos/procesado/sostenibilidad.csv`. Nota: el buscador público de **CAAE** solo expone su lista internacional (Perú/México), no el registro español; por la solera, los vinos de Jerez tradicionales no certifican "vino ecológico". Falta (opcional): indicadores de consumo (estimados) y transporte sostenible.
- [ ] **Atributos de Google Maps** (accesibilidad, reserva online) vía servicio "Google Maps" de Outscraper (inteligencia tecnológica).
- [ ] **Afluencia con Google Places** — estimar la afluencia/ocupación de cada bodega a partir de los *"popular times"* (horas punta, ocupación por franja/día y "live busyness") de Google Maps/Places. Proxy de visitantes sin sensores: perfiles de estacionalidad y horarios de mayor demanda por bodega y para el destino (inteligencia de clientes/negocios). Vías: Outscraper (campo popular_times) o librería `populartimes`. Ojo: no es un dato oficial de la API estándar de Places; validar cobertura y términos de uso.
- [ ] **Desplazamientos y procedencia del enoturista** (⚠️ *distinto* de la afluencia y del transporte sostenible: aquí se trata de **de dónde viene** y **cómo se mueve** el visitante). Tres vías complementarias:
  - **Dataestur / INE — estudios de movilidad** (basados en telefonía móvil): flujos de viajeros entre provincias/CCAA hacia Cádiz. Fuente oficial.
  - **Procedencia inferida de las reseñas**: detectar el **idioma** de cada reseña (1/3 no están en español) → segmentar nacional vs. internacional, y cruzarlo con el IPA (indicador ya previsto: *IPA/IPCA por procedencia*).
  - **Google Trends por región/país** (ya lo tenemos parcialmente: de dónde se busca "bodegas Jerez" → Andalucía, Ceuta, Extremadura…). Ampliar a interés internacional ("sherry tour").
  - Cubre indicadores de la Tabla 1: *perfil y comportamiento de los visitantes* (Clientes) y *procedencia* (Mercado).
- [x] ✅ ⭐ **CONECTIVIDAD AÉREA (Dataestur)** — `enolytics/ingesta/conectividad_aerea.py`. **EL PRIMER INDICADOR PREDICTIVO DE ENOLYTICS.**
  - **Jerez de la Frontera es ciudad destino propia** en Dataestur (no hace falta aproximar con Sevilla).
  - 4 conjuntos en `datos/procesado/conectividad_aerea/`: búsquedas y reservas **por fecha de inicio de viaje** (miran al futuro), capacidad (asientos programados) y tráfico real. **Datos hasta agosto de 2026** (por delante de hoy). Vienen **por país emisor**, con **antelación de compra** y **estancia media prevista**.
  - 🚨 **HALLAZGO EXCEPCIONAL: 2.631.321 búsquedas de vuelo a Jerez proceden de países SIN UN SOLO ASIENTO DIRECTO** (Italia 634k, EE.UU. 621k, Francia 591k, Países Bajos 422k). Solo **9 países** tienen vuelo directo. **La demanda existe y está medida; lo que falta es el avión.** Es el argumento más fuerte para negociar rutas con aerolíneas y el Patronato.
  - Otros datos: Alemania es el 2º mercado emisor (5,1M búsquedas) y planifica con ~167 días de antelación → **dice cuándo lanzar cada campaña**. EE.UU. es el que mejor convierte (5,87%) y el de estancia más larga.
  - Falta (opcional): estacionalidad mensual y cruce con los meses valle del enoturismo.

- [ ] ⭐ **BLOG DE DATAESTUR — mina de fuentes** (https://www.dataestur.es/blog/). Revisadas las páginas 1-4 y **cruzados los artículos con nuestras lagunas** en **[docs/fuentes_blog_dataestur.md](fuentes_blog_dataestur.md)**. Lo que tapa (todo son indicadores de la Tabla 1 hoy a CERO):
  - **Empleo turístico** (empresas + empleo, DIRCE) → Económica y Negocios.
  - **Rentabilidad** (hostelería: beneficios, ventas, trabajadores) → alternativa **gratuita a SABI**.
  - **Redes sociales** (qué interesa de España en RRSS) → Mercado (la memoria las cita y no las tenemos).
  - **Impacto de un gran evento en los desplazamientos** → desplazamientos + eventos enoturísticos (¡la Vendimia!).
  - **Índice de sentimiento oficial de SEGITTUR** → **benchmark para validar nuestro análisis de sentimiento** (hoy derivado de las estrellas, no de un modelo NLP). Muy útil para el paper.
  - **Calendario de publicación 2026** → imprescindible para la **automatización periódica** ("tiempo real").
  - [ ] Falta revisar las **páginas 5-9** del blog.
- [ ] **Consejo Regulador de Jerez** — memorias anuales (producción, ventas, exportación).
- [ ] 💡 **PLATAFORMA DE DATOS ABIERTOS DEL AYUNTAMIENTO DE JEREZ** (idea de Antonio, 21/07).
  Tiene **información por atractivos turísticos** que puede ser de interés para la inteligencia de
  Negocios/Mercado (afluencia, oferta, eventos, puntos de interés del destino más allá de las
  bodegas). Explorar el portal de datos abiertos: qué conjuntos hay, formato (API / CSV / JSON),
  licencia y frecuencia de actualización. Encaja con el catálogo de oferta enoturística que ya
  tenemos y podría enriquecer el contexto del destino (qué más visita el enoturista en Jerez).

## Calidad del análisis (NLP)
- [x] ⭐ **IDIOMA DE LAS RESEÑAS → procedencia** (`enolytics/nlp/idioma.py`, langdetect con semilla fija para que sea reproducible). Columnas `idioma` y `segmento_idioma` en `resenas.csv`.
  - **Resultado:** 62,3% de reseñas con idioma detectable. **Hispanohablante 5.090 (46,4%) · Internacional 1.750 (15,9%) · Sin determinar 4.132 (37,7%)**. Top idiomas: inglés (905), alemán (290), italiano (180), francés (91). El internacional puntúa **4,46★ frente a 4,58★** del hispanohablante.
  - 🚨 **SESGO MEDIDO (hallazgo clave):** el léxico de atributos está **solo en español**, así que **el 35,8% de las reseñas internacionales no aporta ningún atributo**, frente al 5,1% de las hispanohablantes. **El IPA actual se construye casi solo con la voz del visitante hispanohablante.**
  - ⚠️ **Por eso NO se muestra un IPA comparado por idioma:** la "importancia" del segmento internacional sería un **artefacto del léxico**, no una preferencia real. Requiere primero el léxico multilingüe.
  - **Cautelas declaradas en el dashboard:** idioma ≠ nacionalidad (un mexicano escribe en español y es internacional); 1/3 de reseñas no tienen texto.

- [x] ✅ **LÉXICO MULTILINGÜE** (ES/EN/DE/IT/FR) en `enolytics/nlp/analisis.py`. **Reseñas internacionales sin analizar: 35,8% → 11,4%** (analizables: 64% → 88,6%), sin regresión en las hispanohablantes (5,1%).
  - 🐛 **BUG CORREGIDO de paso:** la clave suelta **"tiempo"** contaminaba «Organización y reserva» (disparaba 118 reseñas españolas, la mayoría sin relación: *"nada de las típicas turistadas"*, ¡reseñas de logística de camiones!). En español es polisémica (el clima, la duración). Sustituida por la locución "tiempo de espera".
  - ⚠️ **CAMBIA UN NÚMERO PUBLICADO:** «Organización y reserva» pasa de **3,66★ a 4,00★** en el destino (al quitar el ruido y sumar el internacional). **Sigue siendo el peor atributo**, pero el dato anterior estaba inflado por ruido. Revisar cualquier borrador que citara 3,66.
  - 🎯 **HALLAZGO nuevo (ya defendible):** el visitante **internacional menciona la reserva 4,6× más** (11,5% vs 2,5%) pero **la puntúa mejor** (4,29★ vs **3,56★** del hispanohablante). El problema de organización lo sufre sobre todo **el visitante nacional**.
  - Cautela declarada en el dashboard: las palabras clave de cada idioma capturan matices distintos (el inglés *booking* es descriptivo; el español *espera*/*cola* ya arrastra queja).
- [x] ✅⭐ **HECHO (17/07) — SENTIMIENTO POR ATRIBUTO CON BERT** (`enolytics/nlp/sentimiento.py`).
  Modelo `nlptown/bert-base-multilingual-uncased-sentiment`: entrenado sobre RESEÑAS en EN/NL/DE/
  FR/ES/IT (incluye el **neerlandés**, que ni está en el léxico) y devuelve **5 clases con
  probabilidades** — justo lo que piden las ec. 2-3 de Zhang. Va **frase a frase**: 7.277 reseñas
  → **14.041 frases** → **16.499 filas reseña-atributo**, en ~3 min con MPS.
  - 🎯 **LA PRUEBA DE QUE FUNCIONA:** con estrellas, la desviación DENTRO de una reseña era
    **0,000 siempre** (todos los atributos recibían la misma nota). Ahora es **0,280**, y en el
    **21%** de las reseñas dos atributos difieren en más de 1 punto. Ejemplo real (reseña de 4★):
    *"Estupenda bodega, visita guiada espectacular. Mi gran decepción fue…"* → **Visita 4,67 ·
    Instalaciones 3,22 · Precio 1,26**. Antes los tres eran 4,0.
  - **No es circular:** correlación sentimiento-del-atributo vs estrellas-de-la-reseña = **0,677**
    (fuerte pero no copia). A nivel de reseña completa es 0,837, que sólo valida el modelo.
  - Arquitectura: se ejecuta EN LOCAL y deja CSV; el dashboard sólo lee. `torch` NO entra en
    `requirements.txt` (Streamlit Cloud tiene ~1 GB de RAM).

- [x] ✅⭐ **HECHO (17/07) — PRCA: IMPORTANCIA POR IMPACTO** (`enolytics/analitica/prca.py`).
  Ecuaciones de Zhang et al. (2021). Precalcula a `datos/procesado/prca_kano.csv` (destino + 16
  bodegas con muestra suficiente); `statsmodels` tampoco entra en producción.
  - 🚨 **ARREGLA EL CONSEJO INVERTIDO, que era el objetivo:** «Precio» (771 men.) y
    «Organización» (331) —los dos PEORES atributos— pasan de ***"Baja prioridad"*** a
    **"CONCÉNTRESE AQUÍ"** (16,9% y 16,1% de importancia). El dashboard dejará de decir "lo que
    peor haces, no lo toques".
  - 💡 **HALLAZGO NUEVO:** «Vino y cata» es lo MÁS mencionado (4.232) pero sólo el **11,1%** de
    importancia → **"Posible exceso"**. Se habla del vino sin parar y no mueve la nota, porque
    siempre es bueno. Es esfuerzo mal repartido.
  - Modelo sano: **R² = 0,55**, F significativa, 465 obs/variable.
  - 🐛 **Bug cazado al vuelo:** sin mínimo de menciones, Barbadillo daba «Entorno y viñedo» con
    **52,6% de importancia sobre 6 menciones** (coeficiente inestable que, al normalizar, se
    comía el reparto). Añadido `MIN_MENCIONES_ATRIBUTO = 8`. Efecto secundario bueno: al haber
    menos variables, **16 bodegas** aguantan la PRCA en vez de 12.

- [x] ✅⭐ **RESUELTO (18/07) — KANO REENFOCADO COMO ESPECTRO HIGIENE↔DELEITE.** La clasificación
  ABSOLUTA de Kano no es rescatable con estos datos (efecto techo, ver abajo), pero **el orden
  relativo de λ sí es robusto**: correlaciona **0,79 (Spearman)** entre OLS y regresión ordinal,
  dos estimadores muy distintos. Se muestra el **espectro relativo** en vez de las 3 cajas.
  - **`prca.py`**: nuevo `_lambda_ordinal()` (respaldo, sólo si n≥400) + `perfil`
    (Higiénico/Mixto/Deleitador) y `perfil_pos` (0-1) por atributo, relativo a su ámbito.
  - **Dashboard**: `figura_perfil()` — espectro horizontal, tamaño = importancia. Con leyenda
    honesta del efecto techo. NO se muestran las etiquetas absolutas de Kano.
  - **Recomendaciones**: si un atributo urgente es *higiénico*, avisa de que arreglarlo evita
    quejas pero no diferencia.
  - **Resultado destino:** Precio = Higiénico (sólo evita dolor); Entorno = Deleitador (crea
    satisfacción); resto Mixto. Cruzado con impacto: Precio y Organización son urgentes PERO con
    techo de recompensa; Personal y Entorno son las palancas de diferenciación.

- [x] 📌 **EFECTO TECHO — documentado (era la decisión pendiente).** Los 7 atributos dan "Básico".
  No es un hallazgo, es aritmética: con **78,7% de cincos**, la nota de referencia ya es 4,61/5,
  así que hablar bien de un atributo sube **+0,23** y hablar mal hunde **−2,56** — **11× de
  asimetría mecánica**. β_penalty >> β_reward para CUALQUIER atributo → λ siempre muy negativo
  (−0,39 a −0,96). **λ absoluto NO es interpretable; su orden relativo quizá sí.**
  - ⚡ **Es la objeción (1) de Bi et al. (2019) CONFIRMADA con nuestros datos**: la nota es una J,
    no una Gaussiana. Zhang y Han nunca la comprobaron (Yelp está más repartido que Google Maps).
  - **Vías:** (a) **regresión ordinal** (ordered logit: modela la satisfacción latente y trata el
    techo como umbral — es el arreglo estándar para variables dependientes acotadas); (b) usar
    sólo el orden relativo de λ; (c) aceptar el resultado negativo y no publicar Kano.
  - 📄 Para el futuro paper esto es material: **nadie ha documentado que el método de Zhang/Han
    se rompe en corpus con techo**, que es el caso normal en enoturismo.

- [x] ✅ **SOLO MÉTODO BUENO (18/07, decisión de Antonio).** Se elimina el respaldo por frecuencia:
  el IPA/perfil/IPCA/DIPCA de una bodega **solo se muestran si tiene muestra para la PRCA** (16
  bodegas); las **24 sin muestra reciben un mensaje honesto** ("N reseñas con atributo; el método
  por impacto necesita ~140; con menos daría un resultado engañoso, se omite") y conservan
  reputación y reseñas. Motivo medido: las 24 tienen **mediana de 26 reseñas** (la mayor, 80),
  ninguna cerca del umbral → el método clásico sobre esas muestras era ruido con pinta de gráfico.
  Función `ipa_desde_anotadas` (clásico) eliminada del dashboard; las recomendaciones tampoco se
  alimentan de atributos si no hay PRCA.
  - [x] ✅ **DEUDA SALDADA (18/07): IPCA y DIPCA migrados al SENTIMIENTO.** `ipca_desde_sentimiento`
    y `dipca_desde_sentimiento`: comparan el **sentimiento** hacia cada atributo (no estrellas) de
    la bodega contra el **RESTO** del Marco (excluyéndola — antes se comparaba contra el todo, que
    la incluía; para González Byass eso era el 14%). Banda de indiferencia recalibrada para la
    escala del sentimiento: **0,07** (percentil 25 de las brechas reales). Resultado más nítido:
    la brecha de «Organización» en Barbadillo pasa de −0,53 (estrellas) a **−0,66** y cae en
    *«Actuar: por detrás del Marco»*. El sentimiento por (reseña, atributo) se une con la fecha
    (de `resenas.csv`) para poder partir el DIPCA por periodos.
  - [x] ✅ **Panel hispanohablante vs internacional migrado** al sentimiento (la columna «Nota»
    era por estrellas). Hallazgo coherente: el internacional puntúa «Organización» **+0,46** mejor
    que el hispanohablante (ya lo veíamos: la menciona más pero la sufre menos). «Menciona %» sigue
    siendo frecuencia de mención (descriptivo, correcto).
  - [x] ✅ **DIPA migrado al sentimiento (18/07): COHERENCIA AL 100%.** `evolucion_sentimiento()`
    (mismas columnas que `evolucion_atributos` pero con sentimiento) alimenta el DIPA del destino
    y el de bodega. **Ya NINGÚN rendimiento por atributo usa estrellas.**
  - 📋 **Auditoría de coherencia FINAL (18/07):** verificado en código que las únicas estrellas que
    quedan son legítimas — **notas GLOBALES** (satisfacción general de bodega/segmento) y
    **recuentos de mención** (frecuencia). Todo el rendimiento POR ATRIBUTO (IPA, DIPA, IPCA,
    DIPCA, panel de idiomas) usa el sentimiento BERT. Importancia = impacto (PRCA) en todo.

- [x] ✅⭐ **HECHO (18/07) — PRCA ENCHUFADA AL DASHBOARD Y A LAS RECOMENDACIONES.**
  - `ipa_desde_prca(ambito)` lee `prca_kano.csv`; el destino y las 16 bodegas con muestra usan la
    importancia por impacto. Las 24 bodegas sin muestra caen al IPA clásico (con aviso en pantalla).
  - `figura_ipa(tabla, metodo=)` rotula bien cada eje ("impacto en la satisfacción" vs "nº menciones").
  - **El consejo invertido ya NO llega al usuario:** «Precio» y «Organización» aparecen en
    *«Concéntrese aquí»* en el gráfico del destino. Verificado en el dashboard (HTTP 200, sin errores).
  - Recomendaciones: `_menciones()` y `_por_impacto()` evitan el "0 menciones" que habría salido al
    ser la importancia una fracción; el texto explica que es impacto, no frecuencia.
  - ⚠️ La columna **Kano** se calcula pero **NO se muestra** aún (todo "Básico" por efecto techo).

- [ ] ~~PRIORIDAD 1 — SENTIMIENTO POR ATRIBUTO~~ (hecho arriba). Queda: validar contra el índice
  de sentimiento oficial de SEGITTUR. Validar contra el índice de sentimiento oficial de SEGITTUR.
  Instalar `transformers`. **NO es una mejora opcional: es el CIMIENTO del núcleo científico.**
  Motivo (auditoría del 17/07, a raíz de la preocupación de Antonio sobre cómo medimos):

  🚨 **EL DESEMPEÑO NO MIDE EL ATRIBUTO, MIDE LA VISITA ENTERA.** `tabla_importancia_desempeno()`
  define *desempeño = nota media (estrellas) de las reseñas que mencionan el atributo*. Pero las
  estrellas son de la experiencia **completa**, no del atributo. Si alguien escribe *"it is
  expensive but a special place"* y pone 5★, registramos **desempeño del Precio = 5,0**.
  - **PRUEBAS EN NUESTROS DATOS:** (1) de las **96 reseñas que se quejan explícitamente del
    precio, el 44% tiene 4-5 estrellas** — y a todas les asignamos su nota global como desempeño
    del precio; (2) **todos los atributos se apiñan entre 4,00 y 4,71** alrededor de la nota
    global (4,573), desviación típica **0,288**. Esa compresión es la huella del sesgo: no
    medimos 7 atributos distintos, medimos 7 veces casi la misma nota global.
  - **QUÉ IMPLICA PARA LO PUBLICADO:** «Organización y reserva = 4,00★» **no significa "qué tal
    funciona la organización"**, sino *"la satisfacción global media de quienes la mencionaron"*.
    El **orden probablemente aguante** (quejarse arrastra la nota global), pero **el número no
    mide lo que decimos que mide**. Es lo que tumbaría el artículo en revisión.
  - ✅ **VERIFICADO QUE NO HAY ERROR NUMÉRICO ADEMÁS:** el DIPA solo usa desempeño, y el IPCA
    compara la importancia solo *dentro* de la misma bodega (umbral = media de sus propios
    atributos). No se comparan recuentos en bruto entre corpus de distinto tamaño.
  - 🎯 **UN SOLO ARREGLO RESUELVE TODO:** con sentimiento por atributo → *desempeño = sentimiento
    hacia ESE atributo* (arregla lo anterior) + *importancia = regresión penalty–reward* (arregla
    la crítica de la frecuencia) + **Kano** de regalo. Ver "MODELO KANO + PRCA" en Modelos
    analíticos. **Sin esto, Kano es imposible** (la PRCA sería circular: explicaría la nota con
    la propia nota).

- [x] 🐛 **BUG DE POLISEMIA CORREGIDO: "cara"** (17/07, hermano del bug de "tiempo"). La clave
  suelta `'cara'` estaba en el léxico de Precio: en español es "costosa" pero también **el
  rostro** (*"se les ilumina la cara"*, *"las explicaciones como la cara han sido magníficas"*) y
  el modismo **"de cara al público/cliente"**. Disparaba **11 falsos positivos de 29** reseñas.
  Sustituida por locuciones ("muy cara", "un poco cara", "algo cara", "cara para"…), que además
  **rescatan el portugués** ("mais cara", "embora cara"). Se pierde 1 acierto ("se hace corta o
  cara"), asumible. `'caro'` en masculino no es ambigua y se mantiene.
  - **Impacto medido: PEQUEÑO.** Precio pasa de 783 menciones / 4,074★ a **771 / 4,088★**
    (+0,014). **No cambia ningún ranking** (Precio sigue 2º peor; Organización sigue la peor).
    A diferencia del bug de "tiempo" (3,66 → 4,00), este era ruido menor. No hay que revisar
    borradores.
  - 💡 Curiosidad detectada: *"con su **cara** de vino"* y *"con **cara** de 4 vinos"* son
    **erratas de "cata"** → el léxico de "Vino y cata" pierde esas menciones. Menor.

- [ ] **Ampliar el léxico a PORTUGUÉS y NEERLANDÉS** (detectado el 17/07 al arreglar "cara").
  Recuento real de idiomas en el corpus: es 5.090 · en 905 · de 290 · it 180 · **fr 91** ·
  **nl 63** · **pt 60** · ca 39 · ru 30 · pl 15. **El neerlandés (63) y el portugués (60) tienen
  ya el mismo orden de magnitud que el francés (91), que sí está en el léxico.** Son ~123 reseñas
  hoy analizadas a medias. El catalán (39) probablemente cae en parte por parecido con el español.
- [~] **Modelado de temas (LDA)** — descubrir atributos automáticamente, más allá del léxico fijo.
  - [x] ✅ **LDA exploratorio hecho (18/07)** sobre las 4.882 reseñas en español (sklearn). Confirmó
    que los 7 atributos existentes mapean bien los temas, pero **destapó un hueco: la gastronomía**
    emergía como tema propio en el **11%** de las reseñas y no estaba cubierta. También asomaron
    "tienda/compra" (3,8%) y "arte/colección" (1,8%), menores. Método: como Zhang et al. (2021),
    LDA propone + criterio humano depura (híbrido supervisado, no automático puro).
  - [x] ✅ **Añadido «Gastronomía y restauración» como 8.º atributo** (léxico multilingüe validado,
    751 reseñas / 11%; descartada "menu" por polisémica). Pipeline regenerado (sentimiento + PRCA).
    **Hallazgo:** 747 menciones en el destino (más que Precio), desempeño **3,88** (3.º peor),
    perfil **higiénico**. Diferencia bien las bodegas (Fundador deleitador 4,23; González Byass 3,29).
  - [ ] Falta (opcional): LDA sobre el inglés/otros idiomas por si emergen temas distintos; y el
    flujo Zhang completo (rederivar TODOS los atributos desde LDA), que es rehacer el cimiento.
- [ ] Validar/afinar el léxico de atributos con criterio experto (Paula / bodegas).
- [x] ✅ **GRAFO DE CO-OCURRENCIAS DE ATRIBUTOS (método co-word) HECHO (22/07)**, idea de Antonio.
  `enolytics/analitica/coocurrencia.py` + grafo de red en el dashboard (pestaña Clientes, "¿De qué
  habla junto el visitante?"). **Dos medidas:** recuento bruto y **equivalencia de Callon**
  (c_ij²/(c_i·c_j), normalizada, para que los atributos grandes no dominen). **Capa de sentimiento:**
  todas / positivas (≥4★) / negativas (≤2★). Grafo Plotly con layout circular (sin dependencias de
  servidor; networkx no está en requirements). Nodos = atributos (tamaño = menciones), aristas =
  vínculo. Expander con matriz (heatmap) + tabla de pares. **Hallazgo:** el núcleo de la experiencia
  (Vino·Visita·Instalaciones·Personal) está muy conectado; Precio/Organización/Gastronomía/Entorno
  quedan en la periferia (se mencionan más sueltos). Verificado: renderiza sin excepciones en los
  3 segmentos × 2 medidas.
  - [ ] Posible v2: llevarlo también a nivel de bodega; detección de comunidades (con 8 nodos es
    limitado); y cruzarlo con el resto del análisis.
  Representar qué atributos se **mencionan juntos** dentro de una misma reseña, con el método
  **co-word** de la bibliometría: matriz de co-ocurrencias + **grafo de red** (nodos = atributos,
  aristas = nº de reseñas que los mencionan a la vez; grosor = frecuencia). Revela la **estructura
  de la experiencia**: p. ej., si «Vino y cata» va casi siempre con «Personal y trato», o si
  «Precio» se menciona junto a «Gastronomía». Muy factible: **el dato ya existe** (la columna
  `atributos` de `resenas.csv` es la lista de atributos por reseña; ya la medimos de pasada al
  auditar «cara»). Detalles: (a) se puede hacer a nivel destino y por bodega; (b) útil clustering
  de comunidades (qué atributos forman "paquetes" de experiencia); (c) opcional cruzar con el
  sentimiento (co-ocurrencias en reseñas positivas vs negativas). Encaja con la línea
  bibliométrica/IPA del proyecto y da un visual potente para el dashboard y la memoria.

## Modelos analíticos
- [ ] 💡 **RED DE RECURSOS DE LA RUTA: CONECTIVIDAD Y ACCESIBILIDAD** (idea de Antonio, 10/12/2026,
  para más adelante). Dejar de mirar cada bodega por separado y tratar la Ruta del Vino como una
  **red de recursos** que el visitante recorre.
  - **Lo que ya existe:**
    · `transporte.py` (OpenStreetMap): distancia **en línea recta** de cada bodega a la parada o
      estación más cercana (88 % accesible en transporte público).
    · `accesibilidad.py`: índice WCAG /8 de la **web** de cada bodega y señales de accesibilidad
      física o sensorial en su texto (0 de 38 mencionan apoyo sensorial).
    · `oferta_enoturistica.csv`: 167 recursos en 11 categorías, 6 de ellos de «turismo
      accesible». **Solo tiene categoría, nombre, localidad y enlace: no hay coordenadas.**
  - **Lo que falta, conectividad:**
    · geolocalizar los 167 recursos (las bodegas ya tienen GPS; el resto no);
    · tiempos **reales** entre recursos a pie, en coche y en transporte público (Google Distance
      Matrix, ya propuesto más abajo, o un motor de rutas sobre OpenStreetMap);
    · qué recursos están cerca entre sí y cuáles **aislados**; qué bodegas tienen alrededor
      oferta complementaria (restaurante, museo, alojamiento);
    · itinerarios posibles de medio día o un día, también **sin coche**.
  - **Lo que falta, accesibilidad:**
    · accesibilidad **física real** de cada recurso (entrada, aseo, aparcamiento) con los
      atributos de Google Maps (ver «Atributos de Google Maps» en Datos y fuentes);
    · accesibilidad del **recorrido completo**: ¿puede una persona con movilidad reducida o con
      discapacidad sensorial hacer un itinerario entero por la Ruta?
    · analizar los 6 recursos de «turismo accesible» del catálogo.
  - **Dependencias:** GPS de los recursos (geocodificación o fichas de la Ruta), Outscraper para
    los atributos de Google Maps, y una fuente de tiempos de viaje.
  - **Encaje:** inteligencias de Sostenibilidad y Tecnológica; la accesibilidad universal es un
    requisito explícito de la memoria.
- [x] 🐛 **TRES ARREGLOS DE PRODUCTO** (17/07, a petición de Antonio: "estoy pensando en mejorar
  ENOLYTICS, no en hacer un paper"). Los tres a nivel de BODEGA; el destino no cambia.
  1. 🚨 **CRASH EN VIVO CORREGIDO:** `tabla_importancia_desempeno()` **petaba con KeyError** si
     ninguna reseña tenía atributos: `pd.DataFrame([])` no tiene columnas y `.sort_values
     ("importancia")` reventaba. **Lo disparaba `Viñedos Bodega El Piraña`** (1 reseña, sin
     texto): seleccionarla en la vista "Bodega individual" **tumbaba el dashboard**.
     `ipa_desde_anotadas()` no lo cazaba porque comprobaba `an.empty` y la bodega SÍ tenía
     reseñas. Ahora devuelve tabla vacía con columnas.
  2. **MÍNIMO DE MUESTRA** (`nlp.MIN_MENCIONES = 8`): un atributo con menos de 8 reseñas no
     tiene media publicable. Lo disparó Barbadillo: *"Entorno y viñedo" = **5,000★ con 6
     reseñas*** (una sola de 3★ lo habría dejado en 4,71). El criterio ya existía disperso e
     inconsistente (`evolucion_atributos` filtraba a 8, el DIPCA a 10, esta función a NADA);
     ahora está unificado en la función base. **Medido:** con 8 se caen 73 de 235 filas
     bodega-atributo y 9 de 41 bodegas quedan con <3 atributos; con 30 se caerían 148 y 23
     bodegas quedarían vacías (inviable). **El destino no se toca** (su atributo menor tiene 208).
     **No se descarta en silencio:** `aviso_omitidos()` dice en pantalla qué se omitió y por qué.
  3. **BANDA DE INDIFERENCIA EN EL IPCA** (`ipa.BANDA_INDIFERENCIA = 0.10`): antes
     `ventaja = brecha >= 0` convertía el ruido en diagnóstico. En Barbadillo: *"Vino y cata"
     con brecha **−0,004** → "Actuar: por detrás del Marco"* y *"Instalaciones" con **+0,001**
     → "Fortaleza competitiva"* — **etiquetas opuestas para diferencias inexistentes**. Nuevo
     cuadrante 5 = **"En línea con el Marco"**. El valor sale de la distribución real de las 162
     brechas bodega-atributo (percentil 25 = 0,093; mediana = 0,202): ±0,10 declara "sin
     diferencia" el 26,5% de los casos, justo el cuartil donde vive el ruido.
  - **Resultado en Barbadillo:** de 4 "fortalezas competitivas" (3 de ellas ruido) a **1
    fortaleza real** (Personal, +0,116), **1 debilidad real** (Organización, −0,532) y el resto
    en línea. Verificado: las 41 bodegas procesan sin fallos y el dashboard arranca limpio.
  - ⚠️ **LO QUE ESTO NO ARREGLA:** «Organización y reserva» sigue saliendo como *"Debilidad
    **menor**"* pese a tener la mayor brecha (−0,532), porque con 18 menciones cae en "baja
    importancia". **El consejo invertido solo lo arregla la importancia por PRCA.**

- [x] IPA (destino + por bodega)
- [x] IPCA (competitivo, por bodega vs. Marco)
- [x] DIPA (evolución temporal del destino)
- [x] DIPCA (evolución de la brecha competitiva por bodega)
- [x] **Perfil Kano (higiene↔deleite) TAMBIÉN por bodega** (18/07). El dato ya se calculaba para
  las 16 bodegas con muestra; ahora `figura_perfil()` se pinta también en la vista de bodega
  individual (antes solo en el destino). Barbadillo, p.ej., tiene «Visita» como deleitador e
  «Instalaciones/Precio» como higiénicos — perfil propio, distinto del destino.
- [x] ✅ **DIPA por bodega HECHO (18/07)** con mínimo de muestra. `dipa_bodega(an_bod,
  min_menciones=8)`: nota media anual de los atributos de la bodega, solo los presentes en ≥2
  años con ≥8 reseñas cada año. **Da DIPA útil en 18 de 40 bodegas** (las de más historia; entra
  Barbadillo, González Byass, Tradición…). Leyenda que lo enmarca como *señal de tendencia sobre
  pocas reseñas, no veredicto*. Reutiliza `evolucion_atributos` + `resumen_dipa` del destino.
  - ⚠️ Como el DIPA del destino, se basa en la **nota media (estrellas)**, no en el sentimiento
    por atributo. Coherente entre niveles; mejorarlo a sentimiento es tarea futura.
- [ ] IPA/IPCA por **atributo cruzado con procedencia** (nacional vs internacional).
- [ ] ⭐ **MODELO KANO + PRCA** (a propuesta de Antonio, 17/07). Fuente: **Han, W., Zhang, C.,
  Zhang, Y.C., Raab, C. y Chen, Z. (2026), "How do robots reshape restaurant service attributes?
  – Evidence from online reviews", *IJCHM*, DOI 10.1108/IJCHM-01-2026-0071** →
  `BIBLIOGRAFIA/ijchm-01-2026-0071en.pdf`. Su pipeline **es el nuestro** (reseñas → NLP →
  atributos → sentimiento → IPA), pero con dos mejoras que nos convienen:
  - 🚨 **ARREGLA NUESTRO TALÓN DE AQUILES — la "importancia".** Hoy usamos
    *importancia = nº de menciones*, que es discutible (que se hable mucho del vino no prueba
    que el vino determine la satisfacción). **Es la crítica más probable de un revisor JCR.**
    Ellos la derivan de una **regresión penalty–reward (PRCA, Brandt 1987)**: cuánto sube la
    nota global cuando el sentimiento hacia el atributo es alto (β_reward) y cuánto baja cuando
    es bajo (β_penalty). Importancia_i = √(β_penalty² + β_reward²) normalizada sobre el
    sumatorio. **Se puede calcular YA con lo que tenemos** (sentimiento por atributo + nota de
    la reseña); no exige datos nuevos.
  - 🎁 **AÑADE EL MODELO KANO** (lo que el IPA solo no dice: no solo *dónde* actuar, sino *qué
    retorno esperar*). De la misma regresión sale λ = (|β_reward| − |β_penalty|) /
    (|β_reward| + |β_penalty|), con λ ∈ [−1, 1]. Umbrales del paper (Pratt et al., 2020):
    **λ > 0,20 = entusiasmo** (deleita si está, no penaliza si falta) · **λ ∈ [−0,20, 0,20] =
    desempeño** (lineal) · **λ < −0,20 = básico** (se da por supuesto; si falla, cabrea; si va
    bien, no suma).
  - 💡 **Por qué importa para Jerez:** si «Organización y reserva» (nuestro peor atributo, 4,00★)
    resultara **básico**, arreglarlo **no subiría la nota** — solo está restando. Cambia la
    recomendación de gestión que damos a las bodegas.
  - ⚠️ **Requisito previo:** ellos miden sentimiento con **RNTN** (Socher et al., 2013) y
    justifican explícitamente por qué es superior a los métodos léxicos. Nosotros lo derivamos
    de las estrellas → **va de la mano de la tarea "Sentimiento con modelo NLP real"**. Ojo: la
    PRCA regresa el sentimiento del atributo contra la nota de la reseña; si el sentimiento SALE
    de la nota, la regresión es circular. **Hay que resolver el sentimiento real ANTES o a la vez.**
  - 🚀 **HUECO DE LITERATURA CON NUESTRO NOMBRE:** en sus limitaciones (pág. 15) piden
    literalmente *"cross-cultural comparisons should be encouraged"*. Ellos son **monolingües,
    un país, una sola cadena**. Nosotros tenemos **corpus multilingüe (ES/EN/DE/IT/FR)** con
    segmentación hispanohablante vs. internacional. **Kano comparado por segmento cultural es
    publicable y ellos no pueden hacerlo.** Enlaza con la tarea de IPA/IPCA por procedencia.
  - Otras ideas suyas aprovechables: **anclar el análisis temporal a un EVENTO** (ellos: antes/
    después de los robots; nosotros podríamos: antes/después de la pandemia, de una reforma,
    de la llegada de cruceros) → daría sentido causal a nuestro DIPA, que hoy es solo evolución.

## Las 7 inteligencias (estado)
- [x] **Clientes** — reseñas (satisfacción, atributos) + índices Dataestur + **perfil del enoturista (ACEVIN, 16 indicadores)** y **volumen de visitas**. ⚠️ El perfil de ACEVIN es NACIONAL (no por ruta): sirve de benchmark y de plantilla de cuestionario.
- [x] **Competidores** — reputación + IPCA. Falta: precios y otras rutas.
- [~] **Económica** — gasto Dataestur (hecho). Falta: por bodega (SABI).
- [x] **Mercado** — gasto/percepción Dataestur + **Google Trends** (interés de búsqueda comparativo vs rutas competidoras + origen por CCAA). Falta (opcional): procedencia internacional (FRONTUR).
- [~] **Negocios** — catálogo de bodegas. Falta: museos/enotecas/eventos + empleo.
- [x] **Tecnológica** — madurez digital (`auditoria_web.csv`: HTTPS, móvil, inglés, reserva, inmersiva → /5) + **accesibilidad universal** (`accesibilidad.csv`: índice WCAG /8 + señales de accesibilidad física/sensorial). 29/42 auditadas. **Hallazgo: 0 de 29 bodegas mencionan apoyo sensorial (audioguías, braille, signos); solo 4 mencionan accesibilidad física.** Falta: accesibilidad física REAL vía Google Maps; contraste/teclado (exige renderizar).
- [x] **Sostenibilidad** — certificación FEV (4) + índice de sostenibilidad comunicada (7 ejes) + **transporte sostenible** (`transporte_sostenible.csv`, OpenStreetMap): 88% de las bodegas accesibles en transporte público. Falta (opcional): consumos estimados (agua/energía/huella).

## Dashboard y producto
- [ ] 💡 **Ideas del seminario Nexus (DatosTuristicos.com, dic. 2026)** — ver
  [`docs/aprendizajes_seminario_nexus_dic2026.md`](aprendizajes_seminario_nexus_dic2026.md).
  Lo prioritario: **motor de alertas estadísticas por serie** (normal · atención · alerta ·
  **oportunidad**), junto con la automatización mensual; **nivel de evidencia** en cada
  recomendación (fuerte · moderada · hipótesis); y explorar la **movilidad con telefonía móvil
  del INE** para la procedencia real del visitante.
- [x] ✅ **Versiones fijadas en `requirements.txt`** (18/07): `streamlit==1.52.2` (antes `>=1.30`,
  abierto). Motivo: `use_container_width` (usado 25 veces) está deprecado y Streamlit Cloud podía
  romper el dashboard al actualizar solo. Ahora el despliegue es reproducible.
  - [ ] Deuda menor: cuando se suba la versión de Streamlit, migrar `use_container_width=True` →
    `width="stretch"` (25 sitios) y quitar el pin exacto.
- [x] ⭐ **REESTRUCTURACIÓN DE LA VISUALIZACIÓN** (a propuesta de Antonio: "abruma tanta información"). El dashboard había crecido a **25 gráficos, 46 métricas, 12 tablas y 20 avisos** en una sola vista. Aplicado el **mantra de Shneiderman** ("primero la panorámica; el detalle, a demanda") y la **regla de los 5 segundos**. Tres niveles:
  1. **🏠 Resumen ejecutivo** (portada): 4 KPIs + **semáforo de las 7 inteligencias** + las **3 recomendaciones más urgentes**. De 67 métricas a **11**.
  2. **🧭 Las 7 inteligencias**: las 7 pestañas de siempre, pero cada una abre con lo esencial y **lo secundario va plegado** (rankings, tablas, gráficos de apoyo).
  3. **🏭 Bodega individual**: sin cambios.
  - 💡 **El semáforo NO se pinta a mano: lo calcula el motor de recomendaciones** (🔴 2+ acciones urgentes · 🟠 1 · 🟡 mejoras · 🟢 sin avisos). Se actualiza solo al cambiar los datos.
- [x] **Ficha de reputación estilo Booking/Amazon** por bodega (`enolytics/analitica/reputacion.py`, idea de Antonio): distribución de estrellas, "lo que dicen los visitantes", aspectos con signo (↗ ~ ↘) y nº de menciones, reseñas representativas y **tasa de respuesta del propietario**. El resumen es **determinista** (se compone de los datos agregados), no lo genera una IA → reproducible y auditable, a diferencia del de Amazon. **Hallazgo: 11 de 33 bodegas no responden a NINGUNA reseña; González Byass acumula 209 críticas sin contestar.**
- [x] **Motor de recomendaciones accionables** (`enolytics/analitica/recomendaciones.py`) — el diferencial que promete la memoria. Reglas que cruzan las 7 inteligencias y generan recomendaciones priorizadas, cada una con su diagnóstico (dato que la justifica) y su fuente. Dos niveles: destino (8 recomendaciones, 5 de prioridad alta) y bodega individual.
- [x] ✅ **Motor de recomendaciones puesto al día (18/07)** para explotar los datos nuevos (PRCA,
  perfil, sentimiento, Gastronomía):
  - 🐛 **Bug arreglado:** la acción del "peor atributo del destino" estaba **hardcodeada a
    'revisar la reserva y la organización'** — sin sentido si el peor era Gastronomía o Precio.
    Ahora `ACCIONES_ATRIBUTO` da una acción **específica por atributo** (verificado: en Hidalgo –
    La Gitana, con Gastronomía crítica, aconseja sobre la oferta gastronómica, no la reserva).
  - ➕ **Palanca de diferenciación** (nueva regla, destino y bodega): surface del atributo
    **deleitador** — dónde se PUEDE destacar, no solo dónde se falla. La cara positiva del perfil.
  - La regla 1 de bodega ahora usa el **perfil** (higiénico → "no diferencia"; deleitador →
    "doble motivo") y acción específica. Fuentes actualizadas (sentimiento/PRCA, no estrellas).
- [x] ✅ **Ficha de bodega más corta: análisis profundo plegado (18/07, mejora UX).** Antes la
  ficha mostraba de golpe recomendaciones + reputación + 5 gráficos (IPA, perfil, DIPA, IPCA,
  DIPCA) + reseñas: mucho scroll. Ahora los **5 gráficos van en un desplegable** *"🔬 Ver el
  análisis por atributos"* (plegado por defecto). Arriba queda lo esencial —**qué hacer** y
  **reputación**—; el detalle, a demanda (mantra de Shneiderman, aplicado también dentro de la
  ficha). `with` no crea ámbito, así que no hubo que extraer función ni tocar variables.
- [x] ✅ **Jerga de siglas fuera de los títulos (18/07, mejora UX).** Los títulos de sección
  hablaban en siglas (*"Análisis avanzado (IPA · perfil · DIPA · IPCA · DIPCA)"*, *"Análisis
  competitivo (IPCA)"*), que el bodeguero no entiende. Ahora son **preguntas en lenguaje llano**
  con la sigla como apunte secundario en cursiva: *"Fortalezas y debilidades según los visitantes"*,
  *"¿Cómo va frente al resto del Marco? (IPCA)"*, *"¿Gana o pierde terreno frente al Marco? (DIPCA)"*,
  *"¿Mejora o empeora con el tiempo? (DIPA)"*. En destino y en bodega.
- [x] ✅ **Recomendaciones de bodega CONSOLIDADAS por atributo (18/07, mejora UX).** Antes IPA,
  IPCA y DIPCA generaban cada uno su tarjeta, así que un mismo atributo débil aparecía **hasta 3
  veces** (peor nota + por detrás del Marco + empeorando). Ahora se tejen en **una sola tarjeta**
  por atributo que combina las señales: *"Precio: mueve mucho la satisfacción, 3,66/5, higiénico;
  va por detrás del Marco (3,66 vs 3,79); y pierde terreno (de +0,07 a −0,34)"*. Barbadillo pasa
  de 7 tarjetas de atributo repetidas a **4 limpias**, sin repetir ninguno. La palanca deleitadora
  ya no repite un atributo que salga como problema.
- [x] **Reorganizar en pestañas** por inteligencia (Gestor: Visión general · Clientes y experiencia · Económica y mercado. Bodega: Ficha · Reseñas y análisis). Añadir más pestañas al sumar inteligencias.
- [x] **Etiquetado del origen de cada indicador** (🟢 oficial · 🔵 observado · 🟡 estimado) con leyenda en el dashboard. 13 etiquetas en las 7 inteligencias. `config.ORIGENES_DATO` + helper `fuente()`.
- [x] **Enlace permanente** — PUBLICADO en **https://enolytics-feder-uca.streamlit.app** (Streamlit Community Cloud, repo público `Antonio-Ramos-UCA/enolytics`). Redespliega solo al hacer `git push`. Falta (opcional): restringir vista por correo desde Settings → Sharing.
- [x] ✅ **AUTOMATIZACIÓN INCREMENTAL DE RESEÑAS — HECHA Y EN MARCHA (24/11/2026).** El cron
  mensual (día 1, 06:00 UTC) descarga, analiza y publica sin intervención. Primera pasada
  ejecutada: corpus de 10.972 → **12.227 reseñas**, con datos del mismo día. Coste real de la
  puesta al día: 10,16 US$ por 3.885 reseñas, de las que solo 1.289 sirvieron (se descargó tres
  veces entre pruebas). En régimen normal, ~270 reseñas al mes dentro del tramo gratuito.
  Detalle completo en la sesión del 24/11 de `CONTEXTO.md`. Queda vigilar la pasada del 1 de
  diciembre, la primera sin nadie delante.

  Lo que sigue el texto es el planteamiento original, que se conserva porque explica por qué se
  hizo así.

- [ ] ⭐ **AUTOMATIZACIÓN INCREMENTAL DE RESEÑAS** — la parte "periódica" de la memoria.
  **Frecuencia decidida el 28/10/2026 (Antonio): MENSUAL.** Entre las 41 bodegas entran ~4,5
  reseñas al día (1.640 al año), así que una pasada diaria gastaría 41 consultas de API para
  traer cuatro reseñas. Mensual trae ~135 por pasada, que ya mueve un indicador.

  **Por qué urge:** la reseña más reciente del corpus es del **06/07/2026**. A 28/10 llevamos
  casi cuatro meses sin actualizar, ~500 reseñas que no estamos viendo.

  **La cadena ya existe y cada paso se ejecuta solo:**
  `ingesta/resenas.py` → `etl/resenas.py` → `nlp/sentimiento.py` → `analitica/prca.py` →
  `analitica/competidores.py`. El dashboard SOLO lee los CSV que deja esa cadena, así que
  actualizar no es descargar: es volver a recorrerla entera.

  **ESTADO AL 24/11/2026 — la cadena ya admite actualización incremental.** Escrito y
  probado. Falta solo la descarga, que depende de una decisión de gasto (más abajo).

  - [x] **Fusión incremental** (`etl/resenas.fusionar_export`). Era un agujero que no estaba
    ni en esta lista: `procesar_y_guardar()` **sobrescribía** `resenas.csv` con lo que trajera
    el export. Descargar solo lo nuevo y pasarlo por ahí habría destruido las 10.972 reseñas.
    Ahora se deduplica por `resena_id` —el identificador de Google, estable entre descargas— y
    **ante un duplicado gana la fila que ya estaba**, porque lleva anotado idioma y segmento.
    Se refrescan `respuesta_propietario` (solo rellenando huecos, nunca borrando) y la nota y
    el total de reseñas de la bodega, que son del establecimiento y no de la reseña.
  - [x] **Idioma solo de lo nuevo** (`nlp/idioma.procesar_y_guardar(solo_nuevas=True)`).
    Necesario porque **langdetect no es determinista** con textos cortos: una pasada completa
    reclasificaría reseñas ya clasificadas y movería las cifras publicadas sin que hubiera
    entrado un solo dato.
  - [x] **BERT incremental** (`nlp/sentimiento.calcular_y_guardar(incremental=True)`).
    Verificado contra la pasada completa: **mismo resultado bit a bit** (diferencia máxima
    0,00 en `sentimiento`) en **15 s frente a ~3 min**. Las reseñas con texto pero sin ningún
    atributo detectado no dejan fila y se vuelven a mirar cada vez: son 735 y cuestan 3 s,
    porque sin frase con atributo no se llega a invocar el modelo.
  - [x] **Guion que recorre la cadena** (`scripts/actualizar_corpus.py`), con `--simular` para
    ver qué entraría sin escribir nada. Los cinco CSV están versionados, de modo que
    `git checkout datos/procesado/` deshace cualquier pasada.

  - [ ] **Lo que sigue faltando: la descarga.** `ingesta/resenas.py::_descargar_google` sigue
    lanzando `NotImplementedError`. Y hay un dato que cambia el plan: **la API de Outscraper
    no entra en el tramo gratuito** (consultado el 24/11/2026 en su página de precios).
    - Tramo gratuito: **500 reseñas cada 30 días**, solo panel web, con exportación CSV/XLSX.
    - De 501 a 100.000: **3 $ por cada 1.000 reseñas**, y es el primer tramo con acceso a API.
    - La cuenta: **recuperar los 140 días de atraso son ~630 reseñas, ~1,90 $**. El ritmo
      mensual futuro, ~135 reseñas, serían **~0,40 $ al mes**. Contra la partida de 4.000 €
      es irrelevante, pero exige dar de alta un medio de pago, que es decisión de Antonio.
    - **No consta en su documentación** un parámetro de corte por fecha; sí ordenación por
      más recientes. Mientras no se confirme, hay que asumir que cada descarga trae también
      reseñas repetidas: por eso la fusión deduplica en vez de fiarse de la fecha.
    - **Vía sin coste, hoy mismo:** el corpus actual salió del **panel web**
      (`datos/crudo/resenas/corpus_google_completo.xlsx`), no de la API. Con las 500 gratuitas
      del tramo libre se cubre una pasada parcial y se prueba el circuito entero sin pagar
      nada. El guion ya está listo para recibir ese XLSX.

  **Dónde se ejecuta: NO en Streamlit Cloud.** `torch`/`transformers` están deliberadamente
  fuera de `requirements.txt` porque Cloud tiene ~1 GB de RAM y el BERT lo ahoga. La salida
  natural son **GitHub Actions**: el repositorio ya está ahí, los runners tienen 7 GB, y al
  hacer commit de los CSV actualizados Streamlit Cloud se redespliega solo. El circuito se
  cierra sin tocar nada más.

  **Decisiones previas a implementar:**
  - La clave de Outscraper va en un **secret de GitHub**, nunca en el repositorio (es público).
  - **Coste**: mirar la tarifa por consulta de Outscraper y echar la cuenta contra la partida
    de 4.000 €. 41 consultas al mes es poco, pero hay que confirmarlo, no suponerlo.
  - **Los umbrales NO se recalibran solos.** La banda de indiferencia del IPCA sale del
    percentil 25 de las brechas actuales. Si se recalculara en cada pasada, cambiaría en
    silencio lo que la plataforma declara, y el principio de la casa es que los umbrales se
    declaran. Se dejan fijos y se re-derivan a conciencia cuando toque.

  **Orden de trabajo:** (1) backend de Outscraper + una pasada MANUAL para comprobar que trae
  bien lo nuevo; (2) modo incremental del BERT; (3) solo entonces el cron mensual. Así en
  ningún momento hay un robot escribiendo en el repositorio sin que hayamos visto antes lo
  que escribe.

## ⭐ SEGUNDA ENTREGA DE PAULA — «Preguntas y observaciones pendientes» (03/09) ✅ APLICADA
> Diez puntos salidos de **usar** el cuadro de mando: 2 errores y 8 observaciones de lectura.
> Originales en `Propuestas de mejora - Paula/04_preguntas_y_observaciones.{html,md}`; el detalle
> de cómo se resolvió cada uno, en la sesión del 03/09 de [`../CONTEXTO.md`](../CONTEXTO.md).

- [x] **1** Recomendaciones duplicadas y descuadradas (14 ≠ 12) → lista priorizada solo en el
  Resumen; cada pestaña de inteligencia cierra con las suyas.
- [x] **2** «Categoría SEGITTUR: Sostenibilidad» en Económica → aclaración de una línea, fuera del
  desplegable. El dato no se toca.
- [x] **3** «Cómo leer los datos» ×3 → recordatorio de una línea en las vistas; guía §1 y §5
  fundidas, con los colores de encabezado y las fuentes colgando de cada uno.
- [x] 🐞 **4** Bodega individual reventaba con el filtro vacío → guarda + «vacío = todas» + filtro
  visible desde la vista con «Quitar filtro».
- [x] 🐞 **5** Viña La Torre («El Puerto / Jerez») contaba como localidad nueva → `separar_localidades()`;
  7 localidades reales, Jerez pasa de 21 a 22.
- [x] **6** «Media nacional» comparaba al revés → la comparación cuelga de la tarjeta juzgada.
- [x] **7** «Diferencia por visitante» → «Ingreso por visitante objetivo».
- [x] **8** «undefined» en los gráficos → **no era la leyenda, era el título del gráfico**:
  `estilo.figura()` fijaba `title` sin `text`. Arreglado en la raíz (29 casos → 0). Kamensky
  recupera además los rótulos de sus ejes.
- [x] **9** Apunte interno («Idea de Paula, Pieza 3») fuera del Simulador.
- [x] **10** Umbrales documentados en la guía y en su PDF, en dos bloques (metodológicos vs.
  criterio del equipo), leyendo los valores de las constantes reales.
- [x] **Extra, de los barridos que pedía Paula:** otra tarjeta invertida como la 6 en *Cruceros*
  («Visitantes a bodegas del Marco» llevaba el delta de los cruceristas, en verde, diciendo lo
  contrario del aviso rojo de debajo).
- [x] **Extra (pregunta de Antonio):** el **filtro de localidad**, fuera de la barra lateral. Solo
  movía 3 cosas de todo el cuadro de mando, pero se veía en las 5 vistas: en la portada convivían
  «Bodegas 22» (filtrado) y «Visitantes 425.652» (el Marco entero) sin decirlo. Ahora es lo que es
  —una ayuda de navegación— y se pinta dentro de las dos vistas que lo usan; la tarjeta «Bodegas»
  dice siempre 42.
- [ ] ⭐ **PRECIOS DE LAS VISITAS — aparcado a propósito el 28/10 («muy interesante», Antonio).**
  Es el hueco de datos más jugoso que queda abierto, y conviene retomarlo con tiempo. Estado:
  **17 experiencias de 11 bodegas ya curadas y verificadas** (`precios_experiencias.csv`, con
  fuente, método y confianza) y **167 candidatos del extractor** sobre 38 bodegas, de los que
  **85 son de confianza alta** y están **sin verificar por el equipo**
  (`precios_experiencias_candidatos.csv`).
  **Lo que desbloquea si se cablea:** (1) el precio en la ficha de bodega; (2) una métrica real de
  «Precio y valor» —hoy el atributo se mide solo por lo que dicen las reseñas, y es el que
  **empeora** (3,87 → 3,70)—; (3) la **dimensión de precio del motor de competidores**, que ya la
  espera y hoy va sin ella; (4) la palanca de monetización del simulador, que podría partir del
  precio real en vez de solo del ingreso medio.
  **La decisión pendiente sigue siendo A o B:** **A)** cablear ya solo lo de confianza alta en la
  ficha; **B)** esperar a que el equipo verifique el CSV y cablear las cuatro cosas de golpe.
  Principio de la casa: no publicar dato sin confirmar, así que B es lo conservador y A exige
  marcar el dato como no verificado.

## ⭐ PROPUESTAS DE PAULA (IP) — convertir el dashboard en PRODUCTO (21/07)
> Paula mandó 3 "piezas" + datos + temas de memoria (artefacto revisado el 21/07). Idea de fondo:
> el análisis ya está y es potente; lo que falta no es más análisis, es **empaquetarlo en
> entregables** y **dejar que el usuario proyecte escenarios**. Ninguna empieza de cero. Alineado
> 100% con el norte (producto que las bodegas quieran usar), ver [[enolytics-objetivo-producto]].

- [x] ✅⭐⭐ **HECHO (22/07) — MOTOR DE COMPETIDORES DIRECTOS** (el corazón de la Pieza 1).
  `enolytics/analitica/competidores.py`, fiel a **Zhou et al. (2026)**, *"A data-driven approach to
  competitor identification and categorization in the hotel industry"*, IJHM 133 (`BIBLIOGRAFIA/
  Zhou_2026_IJHM.pdf`). 3 etapas: (1) rasgos por bodega; (2) **K-prototypes** (librería `kmodes`,
  maneja numérico+categórico) → mismo clúster = competidores; (3) **Kamensky** (core/sustituto/
  marginal/potencial) con **distancia de Gower** en dos ejes: **Mercado (MC)** = perfil de
  sentimiento por atributo + nota + ubicación (haversine) + % internacional; **Recursos (RS)** =
  servicios (one-hot) + certificación FEV + madurez digital + tamaño.
  - **Decisiones (con Antonio):** v1 **sin precio** (Gower degrada, se añade luego); solo bodegas
    con perfil mínimo (≥4 atributos + GPS + servicios) → **37 de 42**; a las 5 pobres, mensaje honesto.
  - k=3 por silueta sobre Gower combinada; umbrales por mediana. **Cara validada:** Barbadillo →
    Osborne (Core), Lustau, González Byass; Tradición → Álvaro Domecq, Cayetano del Pino, Mar 7
    (grupo premium). Reparto de tipos: 121 Core · 30 Marginal · 22 Sustituto · 12 Potencial.
  - En el dashboard: pestaña **🥊 Competidores** de la ficha de bodega, con lista + **mapa de
    terreno competitivo** (cuadrantes de Kamensky). Precalculado a `competidores.csv` (el servidor
    solo lee; `kmodes` no entra en requirements). Verificado (HTTP/AppTest + imagen del mapa).
- [x] ✅⭐ **HECHO (22/07) — INFORME PDF DESCARGABLE POR BODEGA** (completa la Pieza 1).
  `enolytics/dashboard/informe.py` genera el PDF **en vivo con `fpdf2`** (puro Python; weasyprint
  no vale en Streamlit Cloud por sus dependencias de sistema). Una página con la identidad caoba de
  Jerez y la estructura del ejemplo de Paula: Parte A (reputación + KPIs) y Parte B (competidores
  directos, fortalezas/debilidades, presencia digital y sostenibilidad, qué hacer, contexto del
  Marco). Botón **⬇️ Descargar informe (PDF)** en la ficha (pestaña Recomendaciones). Verificado:
  se genera sin errores incluso en bodegas sin datos (Emilio Hidalgo, Díez Mérito) y revisado en
  imagen (diseño limpio, cabe en 1 página). `fpdf2` sí entra en `requirements.txt` (es puro Python).
  - Estructura del PDF (ejemplo de Paula, diseño definitivo): **Parte A «Quién eres»** (reputación
    + procedencia por idioma) + **Parte B «Cómo compites»** (competidores directos —ya calculados—,
    fortalezas/debilidades por atributo, presencia digital y sostenibilidad, recomendaciones,
    contexto del Marco). 7 de 11 secciones ya existen; el motor de competidores, también. Falta el
    volcado a PDF. NOTA: la metodología de competidores NO es el Chen 1996 clásico que se supuso al
    principio, sino **Zhou et al. 2026** (K-prototypes + Kamensky), ya implementado.

- [x] ✅⭐ **HECHO (22/07) — PIEZA 2: GUÍA DE USO / METODOLOGÍA.** Nueva vista **📖 Guía y
  metodología** en el dashboard (4.ª vista del menú), con las 5 secciones del ejemplo de Paula:
  (1) origen de cada indicador (de `config.ORIGENES_DATO`), (2) las formas de mirar la plataforma,
  (3) las 7 inteligencias (de `config.OBJETIVOS_INTELIGENCIAS`), (4) los análisis sin jerga
  (IPA/PRCA/Kano/IPCA/DIPA/DIPCA/co-word/competidores), (5) fuentes. Casi se genera sola del
  catálogo de indicadores, como decía Paula. **+ PDF descargable** (`informe.generar_guia_pdf`) =
  el anexo de metodología para FEDER. Verificado (render + PDF revisado en imagen).
- [ ] ~~PIEZA 2 — GUÍA~~ (hecha, ver arriba). Detalle original:
  Explica qué contiene cada apartado y de dónde sale cada dato. 5 secciones del ejemplo: (1) origen
  de cada indicador (🟢 oficial/🔵 observado/🟡 estimado), (2) las 3 vistas, (3) las 7 inteligencias
  (pregunta + fuente), (4) los análisis sin jerga (IPA/PRCA/Kano/IPCA/DIPA/DIPCA en una frase),
  (5) fuentes. Doble uso: el bodeguero confía + **anexo de metodología para FEDER ya escrito**.
  - 💻 **Casi se genera sola:** ya tenemos `config.ORIGENES_DATO`, `OBJETIVOS_INTELIGENCIAS`, la
    leyenda de orígenes y los títulos en lenguaje llano. Es ensamblar contenido existente.

- [x] ⭐ **PIEZA 3 — SIMULADOR "¿QUÉ PASARÍA SI…?"** ✅ (vista `🎛️ Simulador «¿y si…?»` en app.py).
  Cuatro palancas, cada una con su cifra base **real** y su cálculo explicado:
  - 💶 **Monetización:** ingreso/visitante objetivo → ingresos proyectados (base 2024: 40,4 €/vis,
    17,2 M€; subir a 55 € → +6,2 M€, tal como estimaba Paula).
  - 🚢 **Cruceros:** % de captación → nuevos visitantes + € (base 2025: 624.540 cruceristas Bahía de
    Cádiz; 5% → +31.227 visitantes, +1,26 M€).
  - ⭐ **Respuesta a críticos:** cuántas de las 590 reseñas ≤2★ sin respuesta contestar → nueva tasa
    de respuesta. **Enmarcado como KPI de gestión, NO como predicción de estrellas** (honestidad).
  - 🎯 **Calidad percibida:** subir un atributo X puntos → recoloca en el mapa IPA (umbrales fijos
    del escenario base) y dice si cambia de cuadrante. «Organización» +0,6 → «Concéntrese aquí» →
    «Siga con el buen trabajo».
  - ⚠️ **Honestidad (Paula insiste):** banner fijo "proyecta un escenario, no predice el futuro";
    cada palanca detalla su supuesto lineal. Reutiliza modelos existentes (ACEVIN, Dataestur,
    reseñas, PRCA/IPA). Verificado con AppTest sin excepciones.
  - **Orden sugerido por Paula (COMPLETADO):** informe → simulador → guía.

- [ ] **Datos nuevos que prioriza Paula** (algunos ya en "Datos y fuentes"/"NLP"): **índice de
  presencia digital / redes** (Instagram/Facebook + seguidores, estar en TripAdvisor/Vivino,
  canales de reserva → índice por bodega, destapa las invisibles online) [NUEVO]; **Google Routes /
  Distance Matrix** (tiempos REALES coche y transporte público, arregla la limitación de línea
  recta de transporte sostenible; da rigor al "a 40 min de Jerez") [NUEVO]; **YouTube Data API**
  (nº vídeos/visualizaciones por bodega → alcance de marca, cuota gratuita) [NUEVO]; y ya en lista:
  TripAdvisor+Vivino, precios de experiencias (Civitatis/GetYourGuide), afluencia Google Places,
  atributos de Google Places (accesibilidad física real). ⚠️ Aviso de Paula: scraping tiene
  términos de uso y las APIs de Google Maps tienen coste por consulta (capa gratuita holgada para 42).

- [ ] **Temas de MEMORIA/FEDER que Paula deja para hablar en equipo** (no son producto): justificar
  por escrito el cambio **Power BI → Streamlit**; decidir qué hacer con los **3.500 € de Azure sin
  ejecutar**; decidir si se **restringe el acceso** (la memoria dice "solo autorizados", hoy es
  público); **cuestionarios** (hito Fase 1, sin diseñar); recoger datos del piloto **Emilio Hidalgo**
  con Fernando y Águeda.

## Pendientes menores de datos
- [x] **Superar el bloqueo anti-bot** (`enolytics/ingesta/navegador.py`, Playwright): las webs con verificación de edad se leen abriendo un Chromium real. **29 → 38 webs auditadas** en las 3 auditorías (madurez, accesibilidad, sostenibilidad); 15 rescatadas. **Bodegas Tradición (piloto) recuperada: 5/5 madurez, 7/8 accesibilidad.** Siguen sin web accesible: Emilio Hidalgo (piloto), Yuste, Caydsa, El Piraña.
- [ ] Resolver identidad de **AC Wines** en Google (excluida del corpus).
- [ ] Completar datos de ficha de **Bodegas Emilio Hidalgo** (piloto).

## Cuestionarios (fase piloto, con Paula y bodegas)
- [ ] Diseñar **cuestionario a bodegas** (económica + negocios + tecnológica + sostenibilidad) — solo para lo NO obtenible de fuentes públicas.
- [ ] Diseñar **cuestionario a enoturistas** (perfil, fidelización, canales) — validación de proxies.

## Salidas académicas (memoria)
- [ ] Redactar hallazgos para publicación JCR (el problema de "organización/reserva" que empeora es un buen ángulo).
- [ ] **Ángulo cross-cultural con Kano** (ver "MODELO KANO + PRCA" en Modelos analíticos): Han
  et al. (2026, IJCHM) piden expresamente comparaciones interculturales y no pueden hacerlas
  (corpus monolingüe). Nuestro corpus multilingüe sí. Candidato fuerte a paper.
- [ ] **Revista objetivo:** IJCHM (Emerald, Q1) acepta exactamente este método (reseñas + Kano +
  IPA). Ver el paper de `BIBLIOGRAFIA/` como plantilla de estructura y de nivel exigido.
- [x] **TFG de Daniela — plan cerrado el 18/11/2026: `docs/tfg/daniela/Plan de trabajo TFG - Daniela.md`.**
  Convocatoria de **febrero 2027**; la fecha que manda es la **entrega al tutor el viernes 8 de enero**
  (fijada por ARRR el 19/11; antes se trabajaba con el 4): siete semanas naturales, cinco de trabajo.
  Tema (cambiado el 18/11 a propuesta de ARRR): **IPA SEGMENTADO por procedencia** —
  **turista nacional frente a internacional**, asignado por idioma (castellano y lenguas
  cooficiales = nacional). El sesgo del proxy está **acotado con dato citable**: solo el
  **0,87 %** de las búsquedas de vuelo internacionales hacia Jerez procede de países
  hispanohablantes (Dataestur, 93.918 de 10.836.376). Se descartó el contraste frecuencia-vs-impacto
  porque era una aportación metodológica, y a un tribunal de Turismo le encaja mejor una
  pregunta de gestión de destinos. Tutor único: ARRR.
  **Hallazgos ya verificados:** los 8 atributos comparten cuadrante en los dos segmentos
  (el destino no necesita dos estrategias), pero el peso cambia mucho: «organización y
  reserva» pasa del 2,7 % de menciones al **13,0 %**, y es el atributo con **peor desempeño**
  de los ocho. «Instalaciones» va al revés: 62,3 % frente a 44,1 %.
  **Pendiente de preparar:** el Excel seudonimizado con las dos matrices IPA y su guion de
  interpretación (§7 del plan), en `docs/tfg/daniela/material/`. Listo para el 7 de diciembre.
  **Pendiente de Daniela:** confirmar que tiene todas las básicas y obligatorias aprobadas; si no,
  no puede defender en febrero y habría que pasar a junio.
- [ ] Otros TFG/TFM sobre la misma base. **Guión con 6 temas: `docs/tfg/temas_posibles.md`.**
  Índice de todos los trabajos: `docs/tfg/LEEME.md`.
  TFG principal propuesto: IPA **segmentado** por procedencia del visitante (hispanohablante
  4,58 vs. internacional 4,46) — la pregunta que ENOLYTICS no responde, que es lo que evita
  que el trabajo sea un manual de uso del cuadro de mando. Incluye otros 5 temas posibles
  sobre la misma base (accesibilidad, cruceros, DTI, reputación, conectividad aérea).

- [ ] **Bibliografía de enoturismo en Jerez y adaptación de los contenidos** (pedido por ARRR el
  26/11/2026, sin fecha). Dos mitades. **(1) Revisión:** Scopus, WoS y Dialnet sobre *enoturismo*,
  *Marco de Jerez*, *sherry tourism*, *rutas del vino*; la carpeta `BIBLIOGRAFIA/` ya existe y está
  fuera de git. **(2) Adaptación:** cotejar los atributos que mide la plataforma y los seis ejes del
  IPA con los que la literatura considera determinantes de la experiencia enoturística, y ajustar
  atributos, textos y recomendaciones donde haya hueco.
  **Por qué:** hoy todo eso sale de los datos y de las normas UNE, no de lo publicado sobre el
  sector; anclarlo en la literatura hace defendible la elección de atributos ante Paula, Fernando y
  los tribunales de TFG, y alimenta los trabajos de `docs/tfg/temas_posibles.md`.
  **Ojo:** entra como insumo del producto, **no como paper** — el norte sigue siendo la plataforma.
  Mantener el registro sobrio en el texto visible de la app.
