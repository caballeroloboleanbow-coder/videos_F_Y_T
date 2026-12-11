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
python crear_video.py "David y Goliat" --imagenes manual --voz manual
```
Para no escribirlo siempre, pon `MODO_IMAGENES=manual` y `MODO_VOZ=manual` en tu `.env`.

**2.** El programa se detiene y te avisa qué falta. Abre el archivo `INSTRUCCIONES_IMAGENES.txt` que aparece en la carpeta del proyecto. Ahí tienes, en orden:
- **Paso A, fichas de personajes:** un texto para pegar en <https://gemini.google.com> por cada personaje. Guarda cada imagen en la carpeta y con el nombre que dice (por ejemplo `personajes\david.png`).
- **Paso B, escenas:** un texto por escena. Antes de enviarlo, **adjunta la ficha** de los personajes que salen (botón **+**), así se ven iguales. Guarda cada imagen como `escena_01.png`, `escena_02.png`… en la carpeta indicada. También sirven en `.jpg`.

**3.** Vuelve a ejecutar el mismo comando. Si ya están todas las imágenes, el programa arma el video. Si falta alguna, te dice cuál (el archivo de instrucciones marca con ✓ las que ya tienes).

**¿Y la voz?**
- `--voz manual` (gratis): **grabas tu propia voz**. El programa crea `GUION_PARA_GRABAR.txt` con lo que debes decir en cada escena. Graba cada escena con el celular y guarda los audios en la carpeta `voz_manual` como `escena_01.mp3`, `escena_02.m4a`, etc.
- `--voz ninguna` (gratis): video sin voz, solo con subtítulos y música (agrega `--musica`).
- `--voz gemini`: voz con IA. **Necesita facturación activada**: con la clave gratuita Google no ofrece los modelos de voz (da error 404).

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
| Grabar mi propia voz / sin voz | `--voz manual` / `--voz ninguna` |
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
- **Error 404 en la voz**: tu clave gratuita no incluye la voz con IA. Usa `--voz manual` o `--voz ninguna`, o activa la facturación.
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
| **Modo mixto** (`--imagenes manual` y `--voz manual` o `ninguna`) | **0 USD** (el guion entra en el nivel gratuito) |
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
  voz.py                  ← paso 2: narrador o diálogos (Gemini TTS o ElevenLabs)
  imagenes.py             ← paso 3: fichas de personajes y escenas (Nano Banana)
  animacion.py            ← opcional: clips animados (Gemini Omni)
  montaje.py              ← paso 4: video final con FFmpeg
  subtitulos.py           ← subtítulos sincronizados
  demo.py                 ← la prueba gratis sin IA
```

Modelos usados por defecto (puedes cambiarlos en el `.env` sin tocar el código):

| Uso | Modelo |
|---|---|
| Guion | `gemini-3.8-flash` |
| Imágenes | `gemini-nano-banana-2.1` (Nano Banana 2.1) |
| Voz | `gemini-3.8-flash-tts` |
| Animación | `gemini-omni-1.1-flash` (reemplaza a Veo 3.1 en la API, que Google retiró en octubre de 2026) |
