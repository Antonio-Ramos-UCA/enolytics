# Seminario Nexus (diciembre 2026): DatosTuristicos.com — qué aprendemos para ENOLYTICS

> **Fuente:** `SEMINARIO NEXUS DIC 2026/Seminario Nexus Dic 26.docx`, que no tiene texto: son
> 18 capturas de pantalla del seminario web. Todo lo que sigue sale de lo que se ve en ellas. No
> hay transcripción, así que lo que los ponentes dijeron de viva voz no está recogido, y las
> siglas que no se explican en pantalla quedan marcadas como tales.
>
> **Estudiado el 03/12/2026.**

---

## 1. Ficha del seminario

| | |
|---|---|
| **Título** | «Datos turísticos powered by IA. Indicadores, alertas e IA: cómo entender qué está pasando en tu destino» |
| **Organiza** | Nexus |
| **Ponentes** | Jesús Campos Alcaide (fundador y CEO) y Jorge Marín Beltrán (fundador y director de desarrollo), de **DatosTuristicos.com** |
| **En pantalla también** | José Luis Córdoba Leiva (presentación o moderación; su papel no se ve en las capturas) |
| **Producto** | DatosTuristicos.com — «Inteligencia turística y análisis»; contacto: contacto@datosturisticos.com |
| **Formato** | Demostración en directo de la plataforma + diapositivas del método (estas, hechas con NotebookLM, según la marca de agua de la última) |

---

## 2. Qué es la plataforma

Una plataforma web de cuadros de mando de turismo **a escala provincial** (las 52 provincias),
alimentada con estadística oficial. En la barra de marcadores del ponente aparece **Metabase**, lo
que sugiere que los cuadros se construyen con esa herramienta de BI.

### 2.1 Organización: cuatro categorías de cuadros de mando

| Categoría | Cuadros | Qué contiene (lo visto) |
|---|---|---|
| **Dinamismo turístico** | 12 | Demanda: viajeros, pernoctaciones, estancia, ocupación, llegadas |
| **Competitividad turística** | 7 | No se abre en las capturas |
| **Pronóstico** | 4 | No se abre en las capturas |
| **Síntesis** | 4 | No se abre en las capturas; previsiblemente los índices sintéticos |

### 2.2 Cuadros de «Dinamismo turístico» y sus fuentes

| Cuadro | Fuente |
|---|---|
| Viajeros y pernoctaciones por provincias | INE, Encuesta de Ocupación Hotelera (EOH) |
| Viajeros y pernoctaciones por **puntos y zonas turísticas** | INE, EOH |
| Estancia media provincial | INE, EOH |
| Grado de ocupación provincial | INE, EOH |
| Llegadas de viajeros a aeropuertos nacionales | AENA |
| Llegadas de viajeros a puertos nacionales | Puertos del Estado |
| Concentración territorial de viajeros nacionales / extranjeros / ambos | **INE, estudio de movilidad a partir de la telefonía móvil** |

Cada tarjeta de la portada de la categoría dice **«Disponible»**, la categoría y la **fuente**.

### 2.3 Anatomía de un cuadro de mando

Ejemplo: «Concentración territorial de viajeros nacionales», Granada, septiembre de 2026.

- **Filtros** arriba: provincia, año, mes y botón «Actualizar».
- **Botones** «Informe PDF» e «Índice» (volver a la categoría).
- **Tarjetas de cifra**: un número grande (1.918.379 viajeros acumulados; 193.751 en el mes), la
  fecha de corte y la **variación interanual** con flecha y color (↓ −9,25 % frente a
  30/9/2025: 2.113.890).
- **Gráfico mensual**: barras del periodo anterior y del seleccionado, una junto a otra, más una
  **línea de variación %** en el eje secundario.
- Cada tarjeta tiene su menú «···».

### 2.4 El Índice de Dinamismo Turístico (IDT)

Ejemplo: Málaga, octubre de 2026.

- **IDT base 100** en un indicador de aguja (110,46).
- **Posición en el ranking**: 26/52 provincias.
- **Z-score del IDT**: 0,04 (distancia a la media nacional en desviaciones típicas).
- **Serie del IDT provincial frente a la media nacional**, mes a mes.

### 2.5 Informe PDF con IA

Al pulsar «Informe PDF» se elige entre el informe estándar o añadir dos capas de IA:

- **«Incluir analítica IA por tarjeta»**: una sección con el análisis de cada tarjeta visible.
- **«Incluir resumen global IA»**: una síntesis ejecutiva a partir de la analítica de las tarjetas.

El sistema «captura» el cuadro (tarjetas y mapas) y compone el documento.

---

## 3. El método que presentan

### 3.1 La escalera de la decisión: de la observación a la recomendación

| Escalón | Pregunta | Herramienta |
|---|---|---|
| 1. **Información** | ¿Qué está ocurriendo? | Recopilación estructurada de datos, evolución y síntesis |
| 2. **Inteligencia** | ¿Por qué está ocurriendo? | **Matriz causal** |
| 3. **Predicción** | ¿Qué va a pasar? | Modelos de previsión y escenarios de evolución |
| 4. **Recomendaciones** | ¿Qué debemos hacer? | **Matriz de decisión**: propuestas de actuación |

Los escalones 2 a 4 forman las «decisiones basadas en evidencia».

### 3.2 Arquitectura en tres capas

1. **Datos.**
2. **Indicadores**: un *sistema de indicadores* con dos ramas:
   - **Índices sintéticos**: IDT, ICD, IDTERR, y debajo IPG, IPT, IRT. Solo el IDT se explica en
     las capturas (Índice de Dinamismo Turístico). Por el nombre, IDTERR parece territorial; el
     resto no se puede deducir con seguridad.
   - **Indicadores base.**
3. **Inteligencia (IA)**, que se alimenta de las dos ramas.

### 3.3 Fase 1 — ¿Qué ocurre? El sistema de indicadores como sistema de alerta

La primera frase de la diapositiva es la idea más importante del seminario:
**«Aquí no necesitamos IA generativa todavía.»** Primero, un **motor automático de detección de
cambios**. Para cada indicador calculan **media histórica, desviación y umbrales**, y clasifican:

| Situación | Regla |
|---|---|
| 🟢 **Normal** | Dentro del comportamiento histórico |
| 🟡 **Atención** | Desviación moderada |
| 🔴 **Alerta** | Desviación elevada |
| 🔵 **Oportunidad** | Evolución positiva excepcional |

> «Los umbrales concretos deberán calcularse **estadísticamente para cada serie**, no imponer un
> ±5 % universal. Utilizamos la distribución histórica de cada variable para establecer los
> niveles de anomalía.»

La fase tiene tres pasos:

0. **Validación estadística**: confirmar que la anomalía es real.
1. **Descomposición**: qué componentes generan el cambio.
2. **Localización y segmentación**: dónde, cuándo y en quién se manifiesta.

**Ejemplo (datos simulados):**
- El IDT cae a 92,8, 11,8 puntos desde marzo, y salta la **alerta activa** con un código de tipo:
  **«A03. Tendencia persistente»** (deterioro continuado que requiere investigación).
- **Del síntoma a la evidencia**: viajeros −8 %, pernoctaciones −10 %, estancia media −2,2 %,
  capacidad alojativa +2 %. Los nacionales están en 0 % y los internacionales en −20 %.
- **Segmentación por mercado emisor**: Alemania −35 % (−4.200 viajeros), Reino Unido −24 %,
  Francia −5 %, Italia −10 %. El problema está en el turista alemán.

### 3.4 Fase 2 — ¿Por qué ocurre? Un método cerrado en tres pasos

1. **Identificar el síntoma** (p. ej., viajeros ↓ 8,4 %).
2. **Buscar variables asociadas**: solo las **definidas de antemano** como potencialmente
   explicativas.
3. **Clasificar la explicación** — «evidencia, no suposiciones»:

| Resultado | Interpretación |
|---|---|
| 🟢 **Evidencia fuerte** | Varias señales coherentes |
| 🟡 **Evidencia moderada** | Una señal consistente |
| 🔴 **Hipótesis** | Relación plausible pero insuficiente |

> **Regla de lenguaje para la IA:** no afirma «la causa es X» si X e Y bajan a la vez. Dice «la
> evidencia disponible apunta principalmente a X» o «X es una hipótesis explicativa, pero sin
> evidencia suficiente para establecerla como causa».

**Catálogo codificado de factores explicativos**, en tres familias:

| Familia | Códigos y ejemplos |
|---|---|
| **3. Directos** (mecanismos próximos) | E01 intención turística (IITD −18 %) · E02 conectividad aérea (plazas −25 %, frecuencias −20 %) · E03–E05 otros modos de transporte · E06 precios turísticos (hoteleros +10 %) |
| **4. Estructurales** (características del destino que condicionan o amplifican) | E12 competencia turística (destinos comparables +6 % de alemanes) · E13 competitividad en precios (destino +10 %, competidores +3 %) · E14–E15 recursos y producto (oferta cultural poco diversificada) · E16 posicionamiento digital (pérdida de visibilidad) |
| **5. Externos** (ajenos al destino) | Economía del emisor · inflación y poder adquisitivo · tipos de cambio · costes energéticos · (además: geopolítica, regulación, clima, acontecimientos extraordinarios) |

Cada fila lleva **evidencia hipotética** y **mecanismo o interpretación**.

### 3.5 Fases 3 y 4 — Objetivos estratégicos y matriz de decisiones

**Ocho objetivos estratégicos codificados:**

| Código | Objetivo | Para qué |
|---|---|---|
| O01 | Recuperación | Revertir la pérdida de actividad |
| O02 | Crecimiento | Materializar oportunidades de demanda |
| O03 | Competitividad | Mejorar cuota, posicionamiento y rendimiento |
| O04 | Diversificación | Redistribuir mercados, productos y territorios |
| O05 | Desestacionalización | Distribuir la actividad a lo largo del año |
| O06 | Gestión de presión | Equilibrar demanda y capacidad de acogida |
| O07 | Prevención | Reducir riesgos y vulnerabilidades |
| O08 | Desarrollo turístico | Transformar recursos en productos y oportunidades |

**Selección según el diagnóstico**, con justificación y prioridad (muy alta, alta, secundaria,
condicionada, **transversal**, complementaria). Ejemplo: la gestión de presión «debe actuar como
restricción de las políticas de recuperación», es decir, como límite, no como objetivo.

**Matriz de decisiones del objetivo** (ejemplo O01), con cuatro columnas encadenadas:

| Código | Diagnóstico | Factor explicativo **respaldado** | Condición predictiva | Decisión del destino |
|---|---|---|---|---|
| MD01 | Disminuyen los viajeros | Reducción de la intención turística | Descenso persistente | Plan de recuperación del mercado emisor |
| MD02 | ídem | Reducción de conectividad aérea | Accesibilidad insuficiente próximos meses | Negociar rutas y frecuencias |
| MD03 | ídem | Reducción de conectividad terrestre | Restricciones persistentes | Mejorar alternativas ferroviarias y por carretera |
| MD04 | ídem | Precios relativos elevados | Pérdida continuada de demanda | Revisar posicionamiento y calidad-precio |
| MD05 | ídem | Presencia digital insuficiente | Interés potencial recuperable | Reforzar promoción y comercialización |
| MD06 | ídem | Pérdida de atractivo del producto | Deterioro estructural | Renovar y adaptar el producto |
| MD07 | **Deterioro de un mercado emisor** | Crisis económica del emisor | Recuperación improbable a corto plazo | Diversificar mercados y adaptar la oferta |
| MD08 | Disminuyen los viajeros | **Causa indeterminada** | Pronóstico desfavorable | **Intensificar la investigación y adoptar medidas preventivas reversibles** |

Filas completas según la diapositiva del seminario (captura 17 de `SEMINARIO NEXUS DIC 2026/`);
MD03 y MD07 se añadieron el 04/12/2026. **MD07 es la única fila con otro diagnóstico**: no parte
de que bajen los viajeros en conjunto, sino de que se deteriora **un** mercado emisor.

Lo notable: la decisión depende **a la vez** del factor respaldado por la evidencia y de la
predicción, y existe una fila para cuando **no se sabe la causa**.

---

## 4. Qué ya hace ENOLYTICS de esto

Conviene saberlo antes de copiar nada: en varias cosas vamos por delante, y en otras por el
mismo camino.

| Idea del seminario | En ENOLYTICS |
|---|---|
| Escalera información → recomendación | El **motor de recomendaciones** (`analitica/recomendaciones.py`) ya genera recomendaciones priorizadas con **diagnóstico (el dato que la justifica) y fuente**. Tenemos los escalones 1 y 4; nos faltan el 2 formalizado y el 3. |
| Semáforo | **Semáforo de las 7 inteligencias** calculado por el motor (🔴🟠🟡🟢). Pero cuenta recomendaciones urgentes, no desviaciones de series, y **no tiene categoría de «oportunidad»**. |
| Umbrales estadísticos por serie, no universales | Coincide con nuestro **«criterio metodológico»**: los umbrales se derivan de los datos y se declaran (p. ej., la banda de indiferencia del IPCA sale del percentil 25). |
| Factor E01 «intención turística» | Tenemos **Google Trends** y las **búsquedas de vuelos a Jerez por país** (Dataestur): las llamamos ya «primer indicador predictivo». |
| Factor E02 «conectividad aérea» | Módulo `ingesta/conectividad_aerea.py`. |
| Factor E16 «posicionamiento digital» | **Auditoría web** de madurez digital y propuesta de Paula de un índice de presencia digital. |
| Factor E12 «competencia» | **Motor de competidores directos** (Zhou et al., 2026). |
| Segmentación por mercado emisor | Idioma de las reseñas, FRONTUR/EGATUR y búsquedas de vuelos por país (con las cautelas ya conocidas). |
| Puertos | **Cruceros del puerto de Cádiz** (`ingesta/cruceros.py`). |
| Etiquetar la fuente en cada tarjeta | **Origen de cada indicador** (🟢 oficial · 🔵 observado · 🟡 estimado), con fuente. |
| Informe PDF del cuadro | **Informe PDF por bodega**, deliberadamente **determinista**: «no lo genera una IA». |
| «No afirmar la causa» | Lo aplicamos el 19/11 en el TFG de Daniela: menciones no son quejas, y la explicación de «organización y reserva» quedó como **hipótesis por contrastar**. |

**Diferencia de fondo.** DatosTuristicos trabaja con **estadística oficial agregada por
provincia** y para turismo en general. ENOLYTICS trabaja con **un producto (el enoturismo), un
destino (el Marco de Jerez) y la bodega individual**, y su materia prima propia son **las reseñas
analizadas con NLP** (atributos, sentimiento, IPA). No compiten: lo suyo sería **contexto** para
nosotros (cómo va la provincia de Cádiz), y lo nuestro baja a un nivel que ellos no tocan.

---

## 5. Qué nos puede servir — propuestas para la plataforma

Ordenadas por relación entre utilidad y esfuerzo. Ninguna está decidida; son para discutir con
Paula.

### 5.1 ⭐ Motor de alertas estadísticas por serie (Normal · Atención · Alerta · Oportunidad)

**Qué es:** para cada serie mensual, comparar el último dato con **su propia distribución
histórica** y clasificarlo en cuatro estados. Y, como en su ejemplo, **codificar el tipo de
alerta** (caída puntual, tendencia persistente, cambio de nivel…).

**Series candidatas que ya tenemos:** volumen de reseñas, nota media y **sentimiento por
atributo** (destino y bodega), gasto con tarjeta (TPV), Google Trends, búsquedas de vuelos,
cruceros.

**Por qué ahora:** encaja con la **automatización mensual de reseñas**, que es lo siguiente en el
backlog. Cada pasada mensual podría terminar con «qué ha cambiado este mes».

**Cuidado con:**
- La **estacionalidad**: comparar con el mismo mes de años anteriores, no con el mes anterior.
- Las **series cortas o con pocas observaciones**: por bodega hay meses con 2 o 3 reseñas. Hace
  falta un mínimo de muestra, como el que ya usamos (`MIN_FIABLE`).
- **Declarar los umbrales** y no recalibrarlos en silencio, como ya decidimos para el IPCA.

**Novedad para nosotros:** la categoría **«Oportunidad»**. Nuestro semáforo solo mira lo que va
mal; señalar lo que va excepcionalmente bien también es información de gestión.

### 5.2 ⭐ Índice sintético base 100 con posición y z-score

**Qué es:** como su IDT, un índice compuesto, base 100, con **posición en un ranking** y
**z-score**.

**Aplicaciones para nosotros:**
- **Por bodega:** un índice de reputación o de desempeño enoturístico, con «posición 7/41» y su
  z-score frente al Marco. A una bodega le dice más que una nota aislada.
- **Por destino en el tiempo:** un índice mensual de reputación del Marco, con base 100 en un
  año de referencia. Desde 2022 entran entre 52 y 310 reseñas al mes (mediana 104). Es la serie
  natural del motor de alertas (5.1).
- **Marco frente a otras rutas:** *corregido el 03/12*. **No es viable con lo extraído hoy** de
  ACEVIN: hay visitantes de solo 6 rutas por año, ingresos de 3 y servicios de las 37. Habría
  que ver si los informes dan más cifras.

**Lo que dicen los datos (03/12, Spearman, 41 bodegas):** nota y sentimiento, ρ = 0,73; madurez
digital, accesibilidad y sostenibilidad, ρ = 0,42–0,46 entre sí; un bloque frente al otro,
ρ ≈ 0; volumen frente a nota, ρ = −0,43. Por eso conviene usar **subíndices** (reputación,
preparación de la oferta y visibilidad) y no un único número. Siete bodegas tienen menos de 30
reseñas: requieren una media bayesiana o quedar fuera del ranking.

**Cuidado con:**
- La ponderación de los componentes, que tiene que estar justificada y declarada. Es la crítica
  habitual a cualquier índice sintético.
- El análisis de robustez: dar el rango de posiciones según la ponderación, no solo un puesto.
  La referencia es el *Handbook on Constructing Composite Indicators* (OCDE y JRC, 2008).
- **No publicar un ranking con nombres de bodegas en la vista pública.** Cada bodega vería su
  posición en su ficha.

### 5.3 ⭐ Matriz causal con nivel de evidencia

**Qué es:** que cada recomendación declare **cuánto respaldo tiene**: evidencia fuerte (varias
señales coherentes), moderada (una señal consistente) o hipótesis.

**En ENOLYTICS:** añadir ese campo al motor de recomendaciones. La mayoría de las piezas existen,
porque cada regla ya cita el dato que la justifica. Se trata de contar **cuántas señales
independientes** apuntan en la misma dirección.

**Y la regla de lenguaje**, que conviene adoptar tal cual en textos y PDF: «la evidencia apunta
principalmente a X» o «X es una hipótesis explicativa», nunca «la causa es X».

### 5.4 Catálogo codificado: factores, objetivos y decisiones

**Qué es:** dar **códigos** a todo (factores E01…, alertas A01…, objetivos O01…, decisiones
MD01…) y encadenarlos: **diagnóstico → factor respaldado → condición predictiva → decisión**.

**Por qué nos interesa:** trazabilidad. Cada recomendación de ENOLYTICS podría responder a «¿de
qué diagnóstico sale y con qué evidencia?», algo útil para la justificación FEDER y para un
artículo.

**Objetivos adaptados al enoturismo del Marco** (propuesta de partida):
- **Desestacionalización** (O05): muy pertinente para Jerez.
- **Gestión de presión** (O06): los días de crucero, como restricción transversal, igual que en su
  ejemplo.
- **Diversificación** (O04): dependencia de mercados emisores y de unas pocas bodegas grandes.
- **Competitividad** (O03): reputación frente a otras rutas.
- **Desarrollo turístico** (O08): convertir patrimonio (las «catedrales del vino») en producto.

**Y la fila MD08:** cuando la causa no se conoce, la decisión es **investigar más y tomar medidas
reversibles**. Es una buena salida honesta para el motor de recomendaciones.

### 5.5 Fuentes nuevas que usan y nosotros no

| Fuente | Qué nos daría | Nota |
|---|---|---|
| **INE, movilidad con telefonía móvil** | Cuántos visitantes **y de dónde** llegan a cada municipio | Es la mejor candidata para la tarea pendiente **«Desplazamientos y procedencia del enoturista»**: datos reales de procedencia, no inferidos del idioma. Comprobar qué nivel territorial y qué periodicidad ofrece para Jerez, Sanlúcar y El Puerto. |
| **INE, EOH por puntos turísticos** | Viajeros, pernoctaciones, estancia y ocupación por municipio | Comprobar qué municipios del Marco figuran como punto turístico. |
| **AENA** | Llegadas al **aeropuerto de Jerez** | Complementa las búsquedas de vuelos: la intención frente a la llegada real. |
| **Puertos del Estado** | Llegadas a puertos | Ya tenemos los cruceros de Cádiz; mirar si añade algo. |

### 5.6 Pronóstico

**Qué es:** su categoría «Pronóstico» (4 cuadros). En ENOLYTICS no hay ninguna previsión.

**Propuesta modesta:** previsión estacional sencilla (por ejemplo, suavizado exponencial) de 2 o 3
series mensuales, con su intervalo. Las búsquedas de vuelos ya funcionan como indicador
adelantado. Es también la «condición predictiva» que su matriz de decisión necesita.

### 5.7 Informe PDF con capa de IA opcional

**Qué es:** su PDF permite añadir, **a elección del usuario**, un análisis por tarjeta y un
resumen ejecutivo generados por IA.

**Para nosotros es una decisión de principio, no técnica.** Nuestro PDF es determinista a
propósito: reproducible y sin posibilidad de inventar. Una vía intermedia sería mantener el
informe estándar como está y ofrecer la capa de IA **opcional, marcada como tal**, limitada a los
datos del propio informe y obligada a la regla de lenguaje de la evidencia (5.3). Requiere decidir
con Paula, mirar el coste y vigilar la memoria del proyecto.

### 5.8 Detalles de diseño de los cuadros

- **Variación interanual en cada cifra**, con flecha, color y el valor de comparación («vs.
  30/9/2025: 2.113.890»).
- **Barras del periodo anterior frente al actual + línea de variación %**: una forma compacta de
  enseñar estacionalidad y cambio a la vez.
- **Aguja base 100** para índices.
- **Cada tarjeta dice su fuente**, como ya hacemos.

---

## 6. Cautelas

- Es una **presentación comercial**: «solicite una demostración». Enseña la plataforma en su mejor
  luz y los ejemplos del método usan **datos simulados**.
- Las capturas no muestran **cómo calculan** los umbrales, el IDT ni los demás índices, ni qué
  modelo de IA usan, ni cómo controlan que la IA respete la regla de lenguaje.
- No sabemos qué contienen las categorías «Competitividad», «Pronóstico» y «Síntesis».

---

## 7. Siguiente paso sugerido

1. **Motor de alertas (5.1)** junto con la automatización mensual de reseñas: es la pieza que más
   valor añade y la que mejor encaja con lo que ya está en marcha.
2. **Nivel de evidencia en las recomendaciones (5.3)**: poco esfuerzo, mucha mejora de rigor.
3. **Explorar la fuente de movilidad del INE (5.5)**: puede resolver la procedencia real del
   visitante, la limitación que hoy arrastramos con el idioma.
4. Lo demás (índice sintético, catálogo codificado, pronóstico, IA en el PDF), para hablar con
   Paula.
