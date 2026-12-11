# 🎬 Series de videos animados para TikTok, Reels y YouTube

Eliges una **serie** y escribes de qué trata el episodio. El programa hace todo solo:

1. ✍️ **Guion**: Gemini escribe la historia en español con el tono de la serie, la divide en escenas y crea una **ficha fija de cada personaje**.
2. 🎨 **Imágenes**: Nano Banana dibuja primero a cada personaje y luego cada escena usando esas fichas, para que los personajes se vean **iguales en todo el video** (y en todos los episodios).
3. 🎙️ **Voces**: un narrador, o diálogos donde **cada personaje tiene su propia voz** y actúa con emoción.
4. 🎥 **Montaje**: FFmpeg arma el video con movimiento de cámara suave, fundidos, subtítulos grandes y música opcional.
5. ✨ **Animación con IA (opcional)**: Gemini Omni puede convertir algunas escenas en clips animados de verdad.

Vienen tres series listas para usar:

| Serie | Nombre para el comando | Cómo es |
|---|---|---|
| 📖 Historias bíblicas | `biblicas` *(la que se usa si no eliges otra)* | Narrador cálido, estilo película 3D, fiel a la Biblia |
| 🏮 Leyendas y fábulas chinas | `chinas` | Narrador sabio, estilo 3D con pintura china en tinta, moraleja final |
| 🍓 Frutinovelas | `frutinovelas` | Telenovela dramática con frutas que hablan, diálogos con voces distintas, final con suspenso y episodios que continúan la historia |

Y puedes **crear tus propias series** sin programar (ver más abajo).

Resultado: un video **vertical 9:16** (TikTok, Reels, Shorts) y/o **horizontal 16:9** (YouTube), más un texto con título, descripción y hashtags listo para publicar.

---

## 📱 Desde la tableta, sin computadora (GitHub Actions)

Puedes hacer todo desde el navegador de la tableta: GitHub ejecuta el programa en sus computadoras, gratis. Tú solo creas las imágenes (o clips) en la app de Gemini o Flow y las subes.

> 💡 En la tableta, abre GitHub en el navegador (Chrome o Safari) y activa **"Sitio para computadoras"** / **"Solicitar sitio de escritorio"** en el menú del navegador. Así aparecen todos los botones.

### Preparación (solo una vez)

**A. Aprobar los cambios del programa.** Abre el pull request del programa en GitHub, baja hasta el final y presiona **Merge pull request** → **Confirm merge**. Hasta que no lo hagas, las acciones no aparecen.

**B. Guardar tu clave de Gemini como secreto** (para que nadie la vea):
1. En tu repositorio, entra a **Settings** (Configuración, la pestaña con un engranaje).
2. En el menú de la izquierda: **Secrets and variables** → **Actions**.
3. Presiona **New repository secret**.
4. En *Name* escribe exactamente: `GEMINI_API_KEY`
5. En *Secret* pega tu clave (la que empieza con `AIza...`, ver el paso 3 de la instalación).
6. Presiona **Add secret**. ¡Listo!

### 🎨 Imágenes automáticas con Google Colab (incluido en tu plan Google AI Pro)

En vez de crear las imágenes una por una en la app de Gemini, Colab puede dibujarlas **todas solas** con el modelo abierto **FLUX.2 [klein] 4B** (licencia Apache 2.0: puedes usarlas en videos monetizados) y subirlas a GitHub. Hasta puede armar el video al terminar.

[![Abrir en Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/caballeroloboleanbow-coder/videos_F_Y_T/blob/main/colab/crear_imagenes.ipynb)

**Preparación (solo una vez): crear tu token de GitHub** (es como una contraseña que solo sirve para este repositorio)
1. Abre <https://github.com/settings/personal-access-tokens/new> (sitio de escritorio).
2. *Token name*: `colab`. *Expiration*: 90 días (o lo que prefieras).
3. *Repository access*: **Only select repositories** → elige `videos_F_Y_T`.
4. *Permissions* → *Repository permissions*: **Contents** → *Read and write*, y **Actions** → *Read and write*.
5. Presiona **Generate token** y copia el token (empieza con `github_pat_`). Solo se muestra una vez.
6. En Colab, toca la **🔑 llave** del menú izquierdo → **Agregar nuevo secreto** → nombre `GITHUB_TOKEN`, valor: tu token → activa **Acceso al cuaderno**.

**Cada capítulo:**
1. Ejecuta **1) Crear guion** en GitHub (como siempre).
2. Abre el cuaderno con el botón **Abrir en Colab** de arriba.
3. **Entorno de ejecución → Cambiar tipo de entorno de ejecución → GPU** (L4 o A100 si aparecen; si no, T4).
4. Escribe la serie y el capítulo (igual que en el paso 1) y presiona **Entorno de ejecución → Ejecutar todo**.
5. La primera vez tarda unos 10 minutos (descarga el modelo); después, menos de un minuto por imagen. Al final verás las imágenes y el enlace al video.

**Flow en lote con una extensión de Chrome (en PC):** cada episodio trae la carpeta `flow_lotes/` con tres archivos listos para pegar o importar en extensiones como *Auto Flow* o *Veo Automation*: `1_fichas_personajes.txt`, `2_imagenes_vertical.txt` (una imagen por escena) y `3_videos_vertical.txt` (un clip por escena, con los diálogos en español). Cada archivo tiene un prompt por línea, en orden, con una línea en blanco entre prompts. Cada prompt repite la descripción de los personajes para que salgan iguales. Sube las descargas a `imagenes_vertical` o `clips_vertical`. Si subes justo tantas como escenas faltan, el programa las reparte en orden de nombre, aunque no las renombres. Si subes solo algunas, renómbralas con su número de escena. Las extensiones de Chrome no funcionan en la tableta; se necesita una computadora.

**Combinar Colab + Gemini + Flow (recomendado):**
- **¿No te gustó una imagen de Colab?** Dos opciones: escribe su número en *escenas a rehacer* (por ejemplo `3,5`) y vuelve a ejecutar el cuaderno (cambia la *semilla* para otra versión), o hazla tú en Gemini y súbela con el mismo número (`3.png`). Las imágenes que subes tú **nunca** se sobrescriben.
- **Escenas animadas:** en `INSTRUCCIONES_IMAGENES.txt`, la sección ⭐ te dice qué 2 o 3 escenas conviene animar en Flow y trae el texto de movimiento listo para pegar. Sube cada clip a `clips_vertical` con el número de la escena. El texto ya trae los diálogos exactos en español, con quién habla y con qué emoción, para que Flow los diga con voz natural. Si el clip trae sonido, el programa usa **el sonido del clip** en esa escena y no le pone la voz de Piper encima; los subtítulos salen del guion. Si el clip es mudo (por ejemplo, de Kling), se usa la voz de Piper, y si el clip es más corto que la voz se queda quieto en su último cuadro.
- Después ejecuta **2) Armar video** otra vez para tener la versión final.

> Si Colab dice que el modelo necesita permiso (error 401), crea una cuenta gratis en <https://huggingface.co>, acepta las condiciones del modelo FLUX.2-klein-4B y guarda tu token de Hugging Face como secreto `HF_TOKEN` en Colab.

### 🤖 Imágenes 100% automáticas con Kaggle (gratis, sin abrir nada)

GitHub no tiene tarjeta gráfica, así que manda a dibujar las imágenes a **Kaggle** (de Google), que da **30 horas de GPU gratis por semana**. Un capítulo usa unos 15 a 30 minutos. Usa el mismo modelo que Colab (FLUX.2 klein, uso comercial permitido) y respeta las imágenes y clips que subas tú.

**Preparación (solo una vez, unos 5 minutos):**
1. Crea una cuenta en <https://www.kaggle.com> (puedes entrar con tu cuenta de Google).
2. **Verifica tu celular:** en Kaggle, toca tu foto → **Settings** → **Phone verification**. Sin esto Kaggle no presta la GPU.
3. En la misma página **Settings**, sección **API**, presiona **Generate New Token** y copia el token.
4. En GitHub, crea dos secretos (como hiciste con `GEMINI_API_KEY`, en *Settings → Secrets and variables → Actions → New repository secret*):
   - `KAGGLE_USERNAME`: tu nombre de usuario de Kaggle (aparece en la dirección de tu perfil: kaggle.com/**tu-usuario**).
   - `KAGGLE_API_TOKEN`: el token que copiaste.

**Cada capítulo:**
1. **1) Crear guion** (como siempre).
2. **3) Imágenes automáticas (Kaggle) + video** con la misma historia y serie. Espera unos 30 minutos y listo: imágenes y video. El enlace de descarga aparece al final de la ejecución, igual que en «2) Armar video».
3. ¿Alguna imagen no te gustó? Hazla en Gemini y súbela con su número, o ejecuta otra vez la acción 3 escribiendo esos números en *escenas a rehacer* (por ejemplo `3,5`). ¿Animaste escenas en Flow? Súbelas a `clips_vertical` y ejecuta **2) Armar video**.

### Crear un episodio

**Paso 1: el guion**
1. Entra a la pestaña **Actions** de tu repositorio.
2. A la izquierda, elige **1) Crear guion**.
3. Presiona el botón **Run workflow** (a la derecha), llena los datos (historia, serie, escenas…) y presiona el botón verde **Run workflow**.
4. Espera 1 o 2 minutos hasta que salga ✅. Entra a esa ejecución: abajo verás **enlaces directos** a las instrucciones de las imágenes, a la carpeta para subirlas y al guion por si quieres corregirlo.

**Paso 2: las imágenes (o clips)**
1. Abre el enlace de **Instrucciones para crear las imágenes**. Para cada personaje y escena hay un texto para copiar.
2. En la app de **Gemini** pega cada texto y crea la imagen (para las escenas, adjunta antes la ficha del personaje con el botón **+**, así sale igual). Descarga cada imagen a tu galería.
3. Cambia el nombre de las imágenes de las escenas a **1**, **2**, **3**… (en la app *Archivos* de la tableta: mantén presionado → *Cambiar nombre*).
4. Abre el enlace **Sube aquí las imágenes**, elige tus imágenes y presiona **Commit changes**.
   Las fichas de los personajes súbelas a su carpeta `personajes` con el nombre del personaje en minúsculas (por ejemplo `fresa.png`). Son opcionales, pero ayudan a que salgan iguales.

**¿Escenas animadas?** Si animas una imagen en **Flow**, **Veo** o **Kling** (el texto de *Movimiento* de cada escena está en las instrucciones), sube el clip a la carpeta `clips_vertical` con el número de la escena (`1.mp4`, `2.mp4`…). Esa escena usará el clip en vez de la imagen. Cada archivo puede pesar hasta 25 MB.

**Paso 3: armar el video**
1. En **Actions**, elige **2) Armar video** → **Run workflow**.
2. Pon **la misma historia y la misma serie** del paso 1. Voz: **piper** (gratis), **manual** (tus grabaciones) o **ninguna**.
3. Espera unos minutos. Si falta alguna imagen, la ejecución sale con ❌ y te dice cuál falta: súbela y vuelve a ejecutar.
4. Cuando salga ✅, entra a la ejecución y presiona **Abrir y descargar el video**. Ahí puedes ver o descargar el `.mp4` directo en la tableta, junto con el texto para publicar.

**Música (opcional):** sube una canción libre de derechos a una carpeta `musica` del repositorio (*Add file* → *Upload files*) y escribe su ruta en el campo música, por ejemplo `musica/epica.mp3`.

**Voz con tus grabaciones:** en el paso 1 elige voz **manual**. Te deja un guion para leer y una carpeta `voz_manual` donde subes tus audios grabados con la tableta (`1.m4a`, `2.m4a`…, uno por escena).

> ℹ️ Si tu repositorio es **público**, las acciones son gratis sin límite, pero cualquiera puede ver el guion y las imágenes que subas (tu clave secreta NO se ve). Si lo pones **privado** (Settings → General → Change visibility), GitHub da 2000 minutos gratis al mes; cada video usa unos 5 minutos.

---

## 📋 Lo que necesitas

| Qué | Para qué | Precio |
|---|---|---|
| Una computadora (Windows o Mac) | Ejecutar el programa | — |
| Python 3.11 o más nuevo | Es el lenguaje del programa | Gratis |
| FFmpeg | Arma el video | Gratis |
| Clave de la API de Gemini | Guion, imágenes, voz y animación | Se paga por uso (ver abajo) |

> ⚠️ **Importante:** la API de Gemini se cobra **aparte** de tu suscripción Google AI Pro. La suscripción sirve para usar Gemini, Flow y Veo en la web; la API es otra cosa y se paga por lo que uses.

---

## 🛠️ Instalación (solo la primera vez)

### Paso 1: Instalar Python

**Windows**
1. Entra a <https://www.python.org/downloads/> y presiona el botón amarillo **Download Python**.
2. Abre el archivo descargado.
3. ✅ **MUY IMPORTANTE:** marca la casilla **"Add python.exe to PATH"** abajo en la ventana.
4. Presiona **Install Now** y espera.

**Mac**: descarga e instala desde la misma página.

### Paso 2: Instalar FFmpeg

**Windows**
1. Presiona la tecla Windows, escribe **PowerShell** y ábrelo.
2. Copia y pega esto y presiona Enter:
   ```
   winget install --id Gyan.FFmpeg -e
   ```
3. Cierra PowerShell y vuelve a abrirlo (si no, no lo reconoce).

**Mac** (en la app Terminal): instala Homebrew desde <https://brew.sh> y luego `brew install ffmpeg`.

Para comprobar que todo está bien, escribe en la terminal:
```
python --version
ffmpeg -version
```
Si los dos muestran un número de versión, ¡perfecto! (En Mac usa `python3` en lugar de `python` en todos los comandos.)

### Paso 3: Conseguir tu clave de Gemini

1. Entra a <https://aistudio.google.com/apikey> con tu cuenta de Google.
2. Presiona **Create API key** (Crear clave de API) y copia la clave (empieza con `AIza...`).
3. **¿Facturación?** Con la clave gratuita solo se puede hacer el **guion** (con límites diarios). La voz con IA y las imágenes automáticas necesitan facturación activada. En el **modo mixto** (más abajo) no pagas nada: tú haces las imágenes en la app de Gemini y grabas la voz o haces el video sin voz.
   Si más adelante quieres que el programa haga la voz o las imágenes solo, activa la facturación: en AI Studio, entra a la sección de facturación (*Billing*) y vincula una tarjeta. Te recomiendo poner un **límite de gasto** mensual (por ejemplo, 10 dólares).

> 🔒 Tu clave es como una contraseña: no la compartas ni la subas a GitHub.

### Paso 4: Descargar este programa

1. En la página de este repositorio en GitHub, presiona el botón verde **Code** → **Download ZIP**.
2. Descomprime el ZIP en una carpeta fácil, por ejemplo `Documentos\videos_f_y_t`.

### Paso 5: Preparar la carpeta

1. Abre la carpeta `videos_f_y_t`.
2. **Windows:** haz clic en la barra de dirección de arriba, escribe `powershell` y presiona Enter. Se abre una terminal ya ubicada en esa carpeta.
3. Copia y pega estos comandos uno por uno:
   ```
   python -m venv .venv
   .venv\Scripts\activate
   pip install -r requirements.txt
   ```
   En Mac:
   ```
   python3 -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```
   > Si PowerShell dice que *la ejecución de scripts está deshabilitada*, escribe esto una sola vez, presiona Enter, responde `S` y repite el comando de activar:
   > ```
   > Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
   > ```
4. Copia el archivo `.env.example`, pega la copia y renómbrala a **`.env`** (sin nada antes del punto).
5. Ábrelo con el Bloc de notas y pega tu clave después del `=`:
   ```
   GEMINI_API_KEY=AIzaTuClaveAqui
   ```
   Guarda y cierra.

> Si Windows no te deja crear un archivo que empieza con punto, guárdalo desde el Bloc de notas con "Guardar como", tipo "Todos los archivos", nombre `.env`.

### Paso 6: Prueba gratis

Antes de gastar un centavo, prueba que todo funciona:
```
python crear_video.py --demo
```
Crea un video de prueba con colores y tonos (sin IA) en `proyectos\biblicas\demo\salida\`. Si lo puedes abrir, ¡la instalación está lista! 🎉

---

## 🚀 Cómo crear un video

Cada vez que abras una terminal nueva, primero activa el entorno (dentro de la carpeta del programa):
```
.venv\Scripts\activate
```
(En Mac: `source .venv/bin/activate`)

### 🆓 Modo mixto (sin pagar)

El programa escribe el guion con tu clave gratuita, **tú creas las imágenes gratis en la app de Gemini** y pones tu propia voz (o haces el video sin voz). El programa te dice exactamente qué escribir y con qué nombre guardar cada imagen.

**1.** Ejecuta con `--imagenes manual`:
```
python crear_video.py "David y Goliat" --imagenes manual --voz piper
```
Para no escribirlo siempre, pon `MODO_IMAGENES=manual` y `MODO_VOZ=piper` en tu `.env`.

**2.** El programa se detiene y te avisa qué falta. Abre el archivo `INSTRUCCIONES_IMAGENES.txt` que aparece en la carpeta del proyecto. Ahí tienes, en orden:
- **Paso A, fichas de personajes:** un texto para pegar en <https://gemini.google.com> por cada personaje. Guarda cada imagen en la carpeta y con el nombre que dice (por ejemplo `personajes\david.png`).
- **Paso B, escenas:** un texto por escena. Antes de enviarlo, **adjunta la ficha** de los personajes que salen (botón **+**), así se ven iguales. Guarda cada imagen como `escena_01.png`, `escena_02.png`… en la carpeta indicada. También sirven en `.jpg`.

**3.** Vuelve a ejecutar el mismo comando. Si ya están todas las imágenes, el programa arma el video. Si falta alguna, te dice cuál (el archivo de instrucciones marca con ✓ las que ya tienes).

**¿Y la voz?**
- `--voz piper` (gratis): voz automática con **Piper**, que funciona en tu computadora. Suena más robótica que la de Gemini, pero no cuesta nada. La primera vez descarga las voces (unos 60 MB cada una).
- `--voz manual` (gratis): **grabas tu propia voz**. El programa crea `GUION_PARA_GRABAR.txt` con lo que debes decir en cada escena. Graba cada escena con el celular y guarda los audios en la carpeta `voz_manual` como `escena_01.mp3`, `escena_02.m4a`, etc.
- `--voz ninguna` (gratis): video sin voz, solo con subtítulos y música (agrega `--musica`).
- `--voz gemini`: voz con IA. **Necesita facturación activada**: con la clave gratuita Google no ofrece los modelos de voz (da error 404).

Las escenas también se pueden llamar simplemente `1.png`, `2.jpg`… y las grabaciones `1.m4a`, `2.m4a`…

Si te equivocas en una grabación, vuelve a grabar ese archivo con el mismo nombre y ejecuta otra vez: el programa usa la versión nueva.

### Forma recomendada: en dos pasos

**1. Crea solo el guion y revísalo**
```
python crear_video.py "David y Goliat" --solo-guion
```
Abre `proyectos\biblicas\david-y-goliat\guion.json` con el Bloc de notas. Puedes cambiar cualquier frase (lo que está en `"texto"`), quién la dice (`"habla"`), la emoción o la descripción de una escena. Guarda.

**2. Crea el video**
```
python crear_video.py "David y Goliat"
```
Al terminar, tu video está en `proyectos\biblicas\david-y-goliat\salida\`.

### Usar otra serie

Agrega `--serie` y el nombre de la serie:
```
python crear_video.py "La leyenda de la Serpiente Blanca" --serie chinas
python crear_video.py "El Rey Mono desafía al cielo" --serie chinas
```

**Frutinovelas:** escribe el capítulo y una idea de lo que pasa. Cada capítulo recuerda lo que pasó en los anteriores, así la historia continúa:
```
python crear_video.py "Capítulo 1: Fresa descubre que Limón le robó a su novio Plátano" --serie frutinovelas
python crear_video.py "Capítulo 2: Plátano tiene un secreto que nadie imagina" --serie frutinovelas
```
Fresa, Plátano y Limón son los personajes fijos: se ven y suenan igual en todos los capítulos. Si en un capítulo aparece un personaje nuevo que te gusta (por ejemplo, Mango), agrégalo a los personajes fijos (ver "Crear una serie nueva").

Para ver todas las series que tienes: `python crear_video.py --listar-series`

### Opciones útiles

| Quiero… | Comando |
|---|---|
| Video vertical (TikTok, Reels, Shorts) | *(es lo normal, no hace falta nada)* |
| Video horizontal para YouTube | `--formato horizontal` |
| Los dos formatos | `--formato ambos` |
| Otra serie | `--serie chinas` |
| Hacer yo las imágenes gratis en la app de Gemini | `--imagenes manual` |
| Voz gratis automática / mi propia voz / sin voz | `--voz piper` / `--voz manual` / `--voz ninguna` |
| Más o menos escenas | `--escenas 10` |
| Video más largo (en segundos) | `--segundos 90` |
| Música de fondo | `--musica musica\epica.mp3` |
| Animar con IA algunas escenas | `--animar-escenas 1,5,8` |
| Animar con IA todas las escenas | `--animar` |

Ejemplo completo:
```
python crear_video.py "Daniel en el foso de los leones" --escenas 10 --formato ambos --musica musica\epica.mp3 --animar-escenas 1
```

**Música:** crea una carpeta `musica` y pon ahí canciones **libres de derechos**. Puedes descargarlas gratis de la Biblioteca de audio de YouTube (YouTube Studio → Biblioteca de audio). Si usas música con derechos, TikTok o YouTube pueden silenciar o bloquear tu video.

### Si algo sale mal

- **Vuelve a ejecutar el mismo comando.** El programa guarda todo lo que ya hizo y continúa desde donde se quedó, sin volver a cobrarte.
- **¿No te gusta una imagen?** Borra ese archivo (por ejemplo `proyectos\biblicas\david-y-goliat\imagenes_vertical\escena_03.png`) y ejecuta otra vez: solo se rehace esa.
- **¿Un personaje sale mal en todas las escenas?** Borra su ficha (en la carpeta `personajes` del proyecto, o en `series\<serie>\personajes` si es un personaje fijo) y las imágenes de escenas, y ejecuta otra vez.
- **¿No te gusta una frase de la voz?** Corrige la frase en `guion.json`. Luego, en la carpeta `voz`, borra `escena_03.wav`, `escena_03.json` y la carpeta `escena_03`, y ejecuta otra vez.
- **"Falta la clave GEMINI_API_KEY"**: revisa que el archivo se llame exactamente `.env` y que la clave esté pegada sin espacios.
- **Error 404 en la voz**: tu clave gratuita no incluye la voz con IA. Usa `--voz piper`, `--voz manual` o `--voz ninguna`, o activa la facturación.
- **"No encuentro FFmpeg"**: repite el paso 2 y cierra y abre la terminal.
- **Error 429 o "RESOURCE_EXHAUSTED"**: llegaste al límite del nivel gratuito (espera unas horas o al día siguiente) o, si usas imágenes automáticas, falta activar la facturación (paso 3).

---

## 🆕 Crear una serie nueva

Cada serie es una carpeta dentro de `series` con un archivo `serie.json`. Para crear una nueva:

1. Copia una carpeta parecida a lo que quieres (por ejemplo `series\chinas`) y ponle otro nombre corto, sin espacios ni tildes. Ejemplo: `series\mitos-griegos`.
2. Abre `serie.json` con el Bloc de notas y cambia los textos entre comillas:

| Campo | Qué es |
|---|---|
| `nombre` | Nombre bonito de la serie |
| `modo` | `"narrador"` (una voz cuenta todo) o `"dialogos"` (los personajes hablan entre ellos) |
| `continuidad` | `true` si los episodios continúan la historia (como una novela), `false` si cada video es independiente |
| `voz_narrador` | Voz del narrador. Ejemplos: `Charon` (grave), `Orus` (firme), `Kore` (mujer, firme), `Leda` (joven), `Puck` (alegre), `Gacrux` (madura), `Sulafat` (cálida) |
| `estilo_voz` | Cómo deben actuar las voces |
| `estilo_visual` | Estilo de las imágenes, **en inglés** (Nano Banana entiende mejor). Ejemplo: `"Studio Ghibli inspired 2D anime style, soft watercolor colors"` |
| `instrucciones_guion` | Explícale al guionista de qué trata la serie y qué reglas seguir |
| `cierre` | La frase de despedida de cada video |
| `hashtags` | Hashtags que siempre se agregan |
| `personajes_recurrentes` | Personajes fijos: `nombre`, `descripcion_visual` (en inglés, muy concreta: colores, ropa, detalles) y `voz` |

3. Guarda y úsala: `python crear_video.py "Hércules y el león de Nemea" --serie mitos-griegos`

Ojo con el formato: cada texto va entre comillas `" "` y los elementos se separan con comas. Si te equivocas, el programa te dice en qué línea está el error.

---

## 💰 ¿Cuánto cuesta un video?

Precios aproximados de Google en diciembre de 2026, para un video de 1 minuto con 8 escenas y 2 personajes. Revisa los precios actuales en <https://ai.google.dev/gemini-api/docs/pricing>.

| Parte | Costo aproximado |
|---|---|
| Guion | menos de 0,01 USD |
| 10 imágenes en 2K (2 fichas + 8 escenas) | unos 1,00 USD |
| Voz de Gemini | unos 0,05 USD |
| **Total sin animación** | **alrededor de 1 USD** |
| **Modo mixto** (`--imagenes manual` y `--voz piper`, `manual` o `ninguna`) | **0 USD** (el guion entra en el nivel gratuito) |
| Cada escena animada con IA (unos 8 segundos) | unos 0,50 USD o más |
| Formato extra (`--formato ambos`) | +0,80 USD (se dibujan las escenas de nuevo en el otro formato) |

Para ahorrar: pon `TAMANO_IMAGEN=1K` en el `.env`, y anima con IA solo la primera escena (la que engancha).

Para **máxima calidad** de imagen, pon `MODELO_IMAGEN=gemini-3-pro-image` (Nano Banana Pro) en el `.env`. Cuesta un poco más.

---

## 📤 Publicar

- En `salida\publicacion.txt` tienes el título, la descripción y los hashtags.
- Junto al video hay un archivo `.srt` con los subtítulos, por si los quieres subir aparte en YouTube.
- Para programar publicaciones en TikTok, Facebook e Instagram a la vez puedes usar **Metricool** o **Buffer**.
- Si quieres retocar a mano (agregar efectos o transiciones), abre el video o las imágenes en **CapCut**.

---

## 🧩 ¿Cómo está hecho? (para curiosos)

```
crear_video.py            ← el programa que ejecutas
series/
  biblicas/serie.json     ← configuración de cada serie
  chinas/serie.json
  frutinovelas/serie.json
videos_ia/
  config.py               ← lee tu .env (clave y modelos)
  series.py               ← carga las series y recuerda los episodios anteriores
  guion.py                ← paso 1: guion con Gemini
  voz.py                  ← paso 2: narrador o diálogos (Gemini, Piper, ElevenLabs o tu voz)
  piper_voz.py            ← voz gratis con Piper
  imagenes.py             ← paso 3: fichas de personajes y escenas (Nano Banana)
  animacion.py            ← opcional: clips animados (Gemini Omni)
  montaje.py              ← paso 4: video final con FFmpeg
  subtitulos.py           ← subtítulos sincronizados
  demo.py                 ← la prueba gratis sin IA
pruebas/simulacion.py     ← prueba completa con Gemini simulado (no gasta)
colab/crear_imagenes.ipynb ← cuaderno de Colab que dibuja las imágenes con FLUX.2 klein
kaggle/kernel_plantilla.py ← lo que corre en Kaggle (lo envía la acción 3)
.github/workflows/        ← las acciones para usarlo desde la tableta
entradas/                 ← episodios hechos con GitHub Actions (guion, tus imágenes y clips)
```

Modelos usados por defecto (puedes cambiarlos en el `.env` sin tocar el código):

| Uso | Modelo |
|---|---|
| Guion | `gemini-3.8-flash` |
| Imágenes | `gemini-nano-banana-2.1` (Nano Banana 2.1) |
| Voz | `gemini-3.8-flash-tts` |
| Animación | `gemini-omni-1.1-flash` (reemplaza a Veo 3.1 en la API, que Google retiró en octubre de 2026) |
