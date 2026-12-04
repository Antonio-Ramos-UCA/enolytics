# Cómo trabajar en ENOLYTICS desde tu ordenador

**Guía de instalación para Windows · Paula Lechuga Sancho · diciembre de 2026**

Con esta guía tendrás en tu ordenador lo mismo que tiene Antonio. Podrás ver la plataforma
funcionando en local, pedirle cambios a Claude y publicarlos en la web
<https://enolytics-feder-uca.streamlit.app>.

No hace falta saber programar. Claude hace el trabajo técnico y tú le dices qué quieres. Lo único
que hay que aprender son cuatro o cinco frases y dos reglas, que están al final.

La instalación se hace **una sola vez** y lleva alrededor de una hora.

---

## 1. Cómo funciona, en una página

Hay tres piezas:

| Pieza | Qué es | Dónde está |
|---|---|---|
| **El proyecto** | El código y los datos de la plataforma | En **GitHub**, un servicio que guarda el proyecto y su historial de cambios |
| **La web** | La plataforma que ve todo el mundo | En **Streamlit Cloud**, que se actualiza sola cada vez que cambia el proyecto en GitHub |
| **Tu copia** | Una copia del proyecto en tu ordenador | La descargas una vez y luego la mantienes al día |

Antonio y tú trabajáis cada uno en vuestra copia. **GitHub es el punto de encuentro**:

- **Al empezar**, te traes lo último que haya en GitHub. Así tienes lo que haya cambiado Antonio.
- **Al terminar**, subes lo tuyo a GitHub. Así Antonio lo tiene, y la web se actualiza en unos
  minutos.

En esto hay dos palabras que vas a oír mucho:

- **Commit**: guardar una versión de los cambios, con una frase que dice qué se hizo. Queda en tu
  ordenador.
- **Push**: subir esos commits a GitHub. Desde ese momento los ve Antonio y **se publican en la
  web**.

---

## 2. Qué necesitas antes de empezar

- Un ordenador con **Windows 10 u 11** y permiso para instalar programas.
- Una **cuenta de Claude** con plan Pro o superior. Claude Code no funciona con la cuenta
  gratuita.
- Una **cuenta de GitHub**. Si no la tienes, se crea en el paso 3.

---

## 3. Crear la cuenta de GitHub y aceptar la invitación

1. Entra en <https://github.com/signup> y crea una cuenta. Vale el correo de la universidad.
2. **Envíale a Antonio tu nombre de usuario de GitHub.** Él te invitará al proyecto.
3. Te llegará un correo de GitHub con la invitación al repositorio `enolytics`. Pulsa **Accept
   invitation**.

Hasta que no aceptes la invitación podrás descargar el proyecto, pero no subir cambios.

---

## 4. Instalar los programas

Instálalos **en este orden**. En todos, si no se dice otra cosa, deja las opciones que vienen
marcadas y pulsa *Next* hasta terminar.

### 4.1 Git

Es el programa que lleva el historial de versiones.

1. Descárgalo de <https://git-scm.com/download/win> (el instalador de 64 bits).
2. Instálalo con las opciones que trae. Incluye lo necesario para conectarte a GitHub sin tener
   que escribir contraseñas a mano: la primera vez se abrirá el navegador para que inicies sesión.

### 4.2 Python

Es el lenguaje en el que está hecha la plataforma.

1. Descarga **Python 3.11.9** de <https://www.python.org/downloads/release/python-3119/>. Al final
   de la página, en la tabla de archivos, elige **Windows installer (64-bit)**. Es la versión con
   la que funciona la plataforma en la web. Las 3.11 posteriores no traen instalador para Windows.
2. ⚠️ En la **primera pantalla** del instalador, **marca la casilla «Add python.exe to PATH»**
   antes de pulsar *Install Now*. Es la que más se olvida y la que más problemas da después.

### 4.3 Visual Studio Code

Es el programa desde el que se trabaja. Es parecido a un editor de textos, con Claude dentro.

1. Descárgalo de <https://code.visualstudio.com/> e instálalo.
2. Si el instalador ofrece **«Agregar a PATH»**, déjalo marcado.

### 4.4 Claude Code

1. Abre Visual Studio Code.
2. Pulsa el icono de **Extensiones** en la barra de la izquierda (cuatro cuadraditos), o
   `Ctrl + Shift + X`.
3. Busca **Claude Code** e instala la extensión cuyo editor es **Anthropic**.
4. Aparecerá el icono de Claude. Pulsa en él e **inicia sesión con tu cuenta de Claude**.

**Cuando termines, cierra Visual Studio Code y vuelve a abrirlo.** Así reconoce los programas que
acabas de instalar.

---

## 5. Descargar el proyecto

⚠️ **Dónde guardarlo.** Guarda el proyecto en una carpeta que **no** esté sincronizada con
**Dropbox ni con OneDrive**. Windows suele sincronizar con OneDrive las carpetas *Documentos* y
*Escritorio*, así que mejor crea una carpeta nueva fuera de ellas, por ejemplo **`C:\Proyectos`**.

El motivo: el historial de versiones y la sincronización de Dropbox u OneDrive chocan entre sí y
pueden estropear la copia.

1. En el Explorador de archivos, crea la carpeta `C:\Proyectos`.
2. En Visual Studio Code, pulsa `Ctrl + Shift + P`, escribe **Git: Clone** y pulsa Intro.
3. Pega esta dirección y pulsa Intro:

   ```
   https://github.com/Antonio-Ramos-UCA/enolytics.git
   ```

4. Elige la carpeta `C:\Proyectos`.
5. Cuando termine, pulsa **Abrir**. Si pregunta si confías en los autores de la carpeta, responde
   que sí.

Ya tienes el proyecto en `C:\Proyectos\enolytics`.

---

## 6. Dejarlo todo listo con Claude

A partir de aquí, el trabajo técnico lo hace Claude. Abre el panel de Claude en Visual Studio Code y
escríbele, tal cual:

> Soy Paula Lechuga, investigadora principal de ENOLYTICS junto con Antonio. Es la primera vez que
> abro el proyecto en este ordenador, que es un Windows. Lee CONTEXTO.md y, después:
> configura git con mi nombre y mi correo [escribe aquí tu correo];
> crea un entorno de Python con las dependencias de requirements.txt;
> y arranca la plataforma en local para comprobar que funciona.

Claude te irá pidiendo permiso para ejecutar cada cosa. Léelo y acepta. Al final, la plataforma se
abrirá en tu navegador en una dirección del tipo `http://localhost:8501`. Esa es **tu copia
local**: puedes probar lo que quieras sin que lo vea nadie.

---

## 7. El día a día

### Las frases que vas a usar

| Cuándo | Qué le dices a Claude | Qué hace |
|---|---|---|
| **Al empezar** | «Retoma contexto y trae lo último de GitHub» | Lee CONTEXTO.md y descarga los cambios de Antonio |
| Para ver la plataforma | «Arranca la plataforma en local» | La abre en tu navegador |
| Para trabajar | Lo que quieras, en tus palabras: «En la ficha de bodega, cambia…» | Hace el cambio y te lo explica |
| Para guardar | «Haz el commit» | Guarda una versión en tu ordenador |
| **Para publicar** | «Súbelo a GitHub» | Hace el push: lo ve Antonio y **se publica en la web** |
| **Al terminar** | «Guarda contexto» | Apunta en CONTEXTO.md lo que se ha hecho, para que Antonio lo sepa |

### Por qué importa «guarda contexto»

Claude no recuerda nada de una sesión a otra, y lo que recuerda en el ordenador de Antonio no
llega al tuyo. **Lo que se comparte es el archivo CONTEXTO.md.** Si al terminar no le pides que
guarde contexto, Antonio (y el Claude de Antonio) no sabrán qué has hecho ni por qué.

---

## 8. Las dos reglas

### Regla 1. El proyecto es público

El repositorio de GitHub lo puede ver cualquiera. **Nunca subas datos de personas** (nombres,
correos, teléfonos, datos de estudiantes) ni documentos con licencia, como los artículos de la
bibliografía o las normas UNE.

Si tienes dudas sobre si algo se puede subir, **pregúntaselo a Claude antes del push**. Ya sabe
qué carpetas no deben subirse.

### Regla 2. Trae antes de empezar y sube al terminar

- **Siempre** «trae lo último de GitHub» antes de tocar nada.
- **Siempre** sube lo tuyo al terminar la sesión. Si te lo guardas varios días, más fácil es que tú
  y Antonio toquéis lo mismo.
- **Antes de un cambio grande** (una pestaña nueva, cambiar un método), avisa a Antonio para no
  trabajar los dos en lo mismo.

Si aun así coincidís en un archivo, git lo detecta y avisa. No se pierde nada: dile a Claude
«resuelve el conflicto» y te explicará qué ha pasado.

---

## 9. Lo que no está en GitHub

Algunas carpetas se quedan en el Dropbox de Antonio y **no** están en GitHub, por licencia o por
protección de datos:

- **BIBLIOGRAFIA**: los artículos en PDF.
- **NORMAS UNE**: las normas en PDF.
- **Las reseñas en bruto**.

Antonio te las puede compartir por Dropbox **solo para consultarlas**. No las copies dentro de
`C:\Proyectos\enolytics`.

---

## 10. Si algo falla

| Lo que ves | Qué hacer |
|---|---|
| «git no se reconoce como un comando» o «python no se reconoce» | Cierra Visual Studio Code y vuelve a abrirlo. Si sigue, reinstala Python marcando **«Add python.exe to PATH»**. |
| «La ejecución de scripts está deshabilitada en este sistema» | Es una protección de Windows. Díselo a Claude: sabe arrancar la plataforma sin ese paso. |
| Al hacer push, pide iniciar sesión en GitHub | Normal la primera vez. Inicia sesión en la ventana del navegador que se abre. |
| «Permission denied» o «403» al hacer push | No has aceptado la invitación de GitHub (paso 3). Revisa el correo. |
| Cualquier otra cosa | Copia el mensaje de error y pégaselo a Claude. Y si no se arregla, escribe a Antonio. |

---

*ENOLYTICS es un proyecto cofinanciado por la Unión Europea (FEDER).*
