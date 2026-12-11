# 🎬 Videos animados de historias bíblicas (TikTok, Reels y YouTube)

Escribes el nombre de una historia, por ejemplo **"David y Goliat"**, y el programa hace todo solo:

1. ✍️ **Guion**: Gemini escribe la narración en español, la divide en escenas y crea una **ficha fija de cada personaje**.
2. 🎨 **Imágenes**: Nano Banana dibuja primero a cada personaje y luego cada escena usando esas fichas, para que David se vea **igual en todo el video**.
3. 🎙️ **Voz**: la voz de Gemini narra cada escena (o ElevenLabs, si lo prefieres).
4. 🎥 **Montaje**: FFmpeg arma el video con movimiento de cámara suave, fundidos, subtítulos grandes y música opcional.
5. ✨ **Animación con IA (opcional)**: Gemini Omni puede convertir algunas escenas en clips animados de verdad.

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
3. **Activa la facturación**: las imágenes no tienen plan gratis. En AI Studio, entra a la sección de facturación (*Billing*) y vincula una tarjeta. Te recomiendo poner un **límite de gasto** mensual (por ejemplo, 10 dólares) para estar tranquilo.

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
Crea un video de prueba con colores y tonos (sin IA) en `proyectos\demo\salida\`. Si lo puedes abrir, ¡la instalación está lista! 🎉

---

## 🚀 Cómo crear un video

Cada vez que abras una terminal nueva, primero activa el entorno (dentro de la carpeta del programa):
```
.venv\Scripts\activate
```
(En Mac: `source .venv/bin/activate`)

### Forma recomendada: en dos pasos

**1. Crea solo el guion y revísalo**
```
python crear_video.py "David y Goliat" --solo-guion
```
Abre `proyectos\david-y-goliat\guion.json` con el Bloc de notas. Puedes cambiar cualquier frase de la narración (`"narracion"`) o la descripción de una escena. Guarda.

**2. Crea el video**
```
python crear_video.py "David y Goliat"
```
Al terminar, tu video está en `proyectos\david-y-goliat\salida\`.

### Opciones útiles

| Quiero… | Comando |
|---|---|
| Video vertical (TikTok, Reels, Shorts) | *(es lo normal, no hace falta nada)* |
| Video horizontal para YouTube | `--formato horizontal` |
| Los dos formatos | `--formato ambos` |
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
- **¿No te gusta una imagen?** Borra ese archivo (por ejemplo `proyectos\david-y-goliat\imagenes_vertical\escena_03.png`) y ejecuta otra vez: solo se rehace esa.
- **¿Un personaje sale mal en todas las escenas?** Borra su ficha en la carpeta `personajes` y las imágenes de escenas, y ejecuta otra vez.
- **¿No te gusta una frase de la voz?** Corrige la frase en `guion.json`, borra el audio de esa escena en la carpeta `voz` y ejecuta otra vez.
- **"Falta la clave GEMINI_API_KEY"**: revisa que el archivo se llame exactamente `.env` y que la clave esté pegada sin espacios.
- **"No encuentro FFmpeg"**: repite el paso 2 y cierra y abre la terminal.
- **Error 429 o "RESOURCE_EXHAUSTED"**: llegaste al límite de uso o falta activar la facturación (paso 3).

---

## 💰 ¿Cuánto cuesta un video?

Precios aproximados de Google en diciembre de 2026, para un video de 1 minuto con 8 escenas y 2 personajes. Revisa los precios actuales en <https://ai.google.dev/gemini-api/docs/pricing>.

| Parte | Costo aproximado |
|---|---|
| Guion | menos de 0,01 USD |
| 10 imágenes en 2K (2 fichas + 8 escenas) | unos 1,00 USD |
| Voz de Gemini | unos 0,05 USD |
| **Total sin animación** | **alrededor de 1 USD** |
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
biblia_videos/
  config.py               ← lee tu .env (clave, modelos, voz)
  guion.py                ← paso 1: guion con Gemini
  imagenes.py             ← paso 2: fichas de personajes y escenas (Nano Banana)
  voz.py                  ← paso 3: narración (Gemini TTS o ElevenLabs)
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
