"""Paso 3: imágenes (fichas de personajes + una imagen por escena).

Dos maneras:
- automática: el programa las pide a Nano Banana por la API (se paga por imagen);
- manual: el programa escribe un archivo con los prompts y tú creas las imágenes
  gratis en la app de Gemini, y las guardas con el nombre que te indica.
"""

import re
import unicodedata
from pathlib import Path

from .config import Config, mostrar
from .guion import NARRADOR
from .gemini import con_reintentos, crear_cliente, decodificar, imagen_a_parte

EXTENSIONES = (".png", ".jpg", ".jpeg", ".webp")
EXT_VIDEO = (".mp4", ".mov", ".webm", ".m4v")


def nombre_archivo(texto: str) -> str:
    """«Limón» → «limon» (sin tildes, fácil de escribir en la tableta)."""
    sin_tildes = unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode()
    limpio = "".join(c if c.isalnum() else "_" for c in sin_tildes.lower())
    return limpio.strip("_") or "personaje"


def coincide(nombre_archivo_sin_ext: str, buscado: str) -> bool:
    """«escena_01» también acepta «1», «01», «escena1», «Escena 1»… (fácil de renombrar en la tableta)."""
    a, b = nombre_archivo(nombre_archivo_sin_ext.strip()), nombre_archivo(buscado)
    if a == b:
        return True
    num_buscado = re.fullmatch(r"escena_(\d+)", b)
    num_archivo = re.fullmatch(r"(?:escena)?[ _-]?0*(\d+)", a)
    return bool(num_buscado and num_archivo and int(num_buscado.group(1)) == int(num_archivo.group(1)))


def buscar_imagen(carpeta: Path, nombre: str, extensiones=EXTENSIONES) -> Path | None:
    """Busca nombre.png / .jpg / .jpeg / .webp (sin importar mayúsculas)."""
    if not carpeta.exists():
        return None
    for archivo in sorted(carpeta.iterdir()):
        if archivo.suffix.lower() in extensiones and coincide(archivo.stem, nombre):
            return archivo
    return None


def buscar_clip(carpeta: Path, nombre: str) -> Path | None:
    return buscar_imagen(carpeta, nombre, EXT_VIDEO)


def carpeta_ficha(personaje: dict, carpeta: Path, carpeta_serie: Path) -> Path:
    return carpeta_serie if personaje.get("recurrente") else carpeta


# ---------- prompts (los mismos para la API y para el modo manual) ----------

def prompt_ficha(guion: dict, personaje: dict) -> str:
    return (
        f"Character reference sheet of the character {personaje['nombre']}. "
        f"{personaje['descripcion_visual']}. Full body, front view and three-quarter view side by side, "
        f"neutral expression, plain light background, no text, no labels. Art style: {guion['estilo_visual']}."
    )


def detalles_escena(escena: dict) -> str:
    """Detalles de dirección (encuadre, luz, ambiente, actuación) si el guion los trae."""
    partes = []
    for clave, etiqueta in (("encuadre", "Camera"), ("iluminacion", "Lighting"),
                            ("ambiente", "Setting and props"), ("actuacion", "Acting")):
        valor = (escena.get(clave) or "").strip().rstrip(".")
        if valor:
            partes.append(f"{etiqueta}: {valor}.")
    return (" ".join(partes) + " ") if partes else ""


def prompt_escena(guion: dict, escena: dict, proporcion: str, con_referencias: bool) -> str:
    consistencia = (
        "Keep every character exactly as in their reference image (same face, hair, clothes and colors). "
        if con_referencias and escena["personajes"] else ""
    )
    if proporcion == "16:9":
        encuadre = "Wide cinematic horizontal composition, 16:9 aspect ratio"
    else:
        encuadre = ("Vertical 9:16 aspect ratio for a phone screen, main subject centered, "
                    "leave the bottom quarter calm for subtitles")
    return (
        f"Create one scene of an animated short film. Scene: {escena['descripcion_visual']} "
        f"{detalles_escena(escena)}{consistencia}Art style: {guion['estilo_visual']}. {encuadre}. "
        "Highly detailed, cinematic lighting, no text, no letters, no watermark."
    )


# ---------- modo automático (API) ----------

def _generar(cliente, cfg: Config, partes: list, proporcion: str, destino: Path, descripcion: str) -> None:
    def pedir():
        return cliente.interactions.create(
            model=cfg.modelo_imagen,
            input=partes,
            response_format={
                "type": "image",
                "aspect_ratio": proporcion,
                "image_size": cfg.tamano_imagen,
                "mime_type": "image/png",
            },
        )

    respuesta = con_reintentos(pedir, descripcion)
    imagen = getattr(respuesta, "output_image", None)
    if imagen is None or not getattr(imagen, "data", None):
        raise RuntimeError(
            f"Gemini no devolvió imagen para {descripcion}. Puede que el contenido haya sido "
            "bloqueado: suaviza la descripción en guion.json y vuelve a ejecutar."
        )
    destino.write_bytes(decodificar(imagen.data))


def crear_fichas_personajes(cfg: Config, guion: dict, carpeta: Path, carpeta_serie: Path) -> dict[str, Path]:
    """Una imagen de referencia por personaje. Así cada escena los dibuja igual.

    Los personajes fijos de la serie se guardan en series/<serie>/personajes/ y se
    reutilizan en todos los episodios.
    """
    cliente = None
    fichas = {}
    for personaje in guion["personajes"]:
        destino = carpeta_ficha(personaje, carpeta, carpeta_serie)
        destino.mkdir(parents=True, exist_ok=True)
        existente = buscar_imagen(destino, nombre_archivo(personaje["nombre"]))
        if existente:
            fichas[personaje["nombre"]] = existente
            print(f"   ✓ ficha de {personaje['nombre']} (ya existía)")
            continue
        ruta = destino / f"{nombre_archivo(personaje['nombre'])}.png"
        fichas[personaje["nombre"]] = ruta
        cliente = cliente or crear_cliente(cfg)
        print(f"   … creando ficha de {personaje['nombre']}")
        _generar(cliente, cfg, [{"type": "text", "text": prompt_ficha(guion, personaje)}], "16:9", ruta,
                 f"la ficha de {personaje['nombre']}")
    return fichas


def crear_imagenes_escenas(cfg: Config, guion: dict, fichas: dict[str, Path], carpeta: Path, proporcion: str) -> list[Path]:
    carpeta.mkdir(parents=True, exist_ok=True)
    cliente = None
    rutas = []
    for escena in guion["escenas"]:
        existente = buscar_imagen(carpeta, f"escena_{escena['numero']:02d}")
        if existente:
            rutas.append(existente)
            print(f"   ✓ escena {escena['numero']} (ya existía)")
            continue
        ruta = carpeta / f"escena_{escena['numero']:02d}.png"
        rutas.append(ruta)
        cliente = cliente or crear_cliente(cfg)
        partes = []
        for nombre in escena["personajes"][:4]:
            partes.append({"type": "text", "text": f"Reference image of the character {nombre}:"})
            partes.append(imagen_a_parte(fichas[nombre]))
        partes.append({"type": "text", "text": prompt_escena(guion, escena, proporcion, con_referencias=True)})
        print(f"   … creando escena {escena['numero']}/{len(guion['escenas'])} ({proporcion})")
        _generar(cliente, cfg, partes, proporcion, ruta, f"la imagen de la escena {escena['numero']}")
    return rutas


# ---------- modo manual (app de Gemini, gratis) ----------

def escenas_para_animar(guion: dict, cuantas: int = 3) -> list[dict]:
    """Elige las escenas que más lucen animadas: el gancho, el clímax y la de más personajes."""
    escenas = guion["escenas"]
    if len(escenas) <= cuantas:
        return list(escenas)
    elegidas = [escenas[0]]  # el primer segundo engancha
    climax = escenas[-2] if len(escenas) > 2 else escenas[-1]  # la última suele ser la despedida
    centro = [e for e in escenas[1:-2] if e is not climax]
    if centro and cuantas >= 3:
        elegidas.append(max(centro, key=lambda e: (len(e["personajes"]), len(e["lineas"]))))
    elegidas.append(climax)
    return sorted(elegidas[:cuantas], key=lambda e: e["numero"])


def prompt_animacion(guion: dict, escena: dict) -> str:
    return (f"{escena.get('animacion') or 'Gentle cinematic camera movement.'} "
            "Keep the characters, faces, colors and art style exactly as in the image. "
            "Smooth cinematic motion, no text, no subtitles.")


def prompt_flow(guion: dict, escena: dict) -> str:
    """Prompt para Flow/Veo con el movimiento y los diálogos exactos en español, para que el clip ya hable."""
    partes = [prompt_animacion(guion, escena)]
    dialogos = []
    for linea in escena.get("lineas", []):
        texto = linea.get("texto", "").strip()
        if not texto:
            continue
        emocion = linea.get("emocion", "").strip()
        como = f" (emotion: {emocion})" if emocion else ""
        if linea.get("habla", NARRADOR) == NARRADOR:
            dialogos.append(f'A narrator voice-over says in Spanish{como}: "{texto}"')
        else:
            dialogos.append(f'{linea["habla"]} says in Spanish{como}: "{texto}"')
    if dialogos:
        partes.append("Audio: " + " Then ".join(dialogos) + " Natural Latin American Spanish voices, "
                      "lip-sync, no background music.")
    return " ".join(partes)


def escribir_instrucciones(guion: dict, carpeta_proyecto: Path, carpeta_serie: Path,
                           formatos: dict[str, str], destino: Path) -> None:
    """Escribe un archivo con los prompts, en orden, y dónde guardar cada imagen.

    formatos: {"vertical": "9:16", ...}
    """
    t = []
    t.append(f"CÓMO CREAR LAS IMÁGENES DE «{guion['titulo']}» EN LA APP DE GEMINI (gratis)")
    t.append("=" * 70)
    t.append("1. Abre https://gemini.google.com (o la app de Gemini en el celular).")
    t.append("2. Para cada imagen: copia el texto entre las líneas ---, pégalo en Gemini y envíalo.")
    t.append("   Si te pide adjuntar una ficha, súbela con el botón + antes de enviar.")
    t.append("3. Descarga la imagen y guárdala en la carpeta que se indica. Para las escenas basta con")
    t.append("   llamarlas 1, 2, 3... (o escena_01, escena_02...). Pueden ser .png, .jpg o .webp.")
    t.append("4. Cuando tengas todas, vuelve a ejecutar el mismo comando y el programa arma el video.")
    t.append("")
    t.append("¿Quieres escenas animadas? En vez de (o además de) la imagen, puedes subir un clip de video")
    t.append("hecho en Flow, Veo, Kling u otra app. Crea primero la imagen, anímala en esa app con el texto")
    t.append("de «Movimiento» de cada escena y guarda el clip en la carpeta clips_... como escena_01.mp4.")
    t.append("Si una escena tiene clip, se usa el clip; si no, la imagen con movimiento suave.")
    t.append("")
    destacadas = escenas_para_animar(guion)
    if destacadas:
        primer_formato = next(iter(formatos))
        t.append("⭐ ESCENAS RECOMENDADAS PARA ANIMAR EN FLOW (opcional, las que más lucen)")
        t.append("-" * 70)
        t.append("En Flow elige «Imagen a video» (Frames to video), sube la imagen de la escena, pega el texto")
        t.append(f"de abajo y guarda el clip en la carpeta clips_{primer_formato} con el número de la escena.")
        t.append("El texto ya trae los diálogos exactos en español: Flow los dice con voz natural y el programa")
        t.append("usa el sonido del clip en esa escena (no le pone la voz de Piper encima). Los subtítulos salen")
        t.append("del guion. Flow hace clips de 8 segundos: si un diálogo no cabe, pide «más lento» o córtalo.")
        for escena in destacadas:
            carpeta_clips = carpeta_proyecto / f"clips_{primer_formato}"
            nombre = f"escena_{escena['numero']:02d}"
            hecho = "✓ YA TIENES CLIP" if buscar_clip(carpeta_clips, nombre) else "pendiente"
            t.append(f"[{hecho}] Escena {escena['numero']} → guardar como {mostrar(carpeta_clips / (nombre + '.mp4'))}")
            from .lotes_flow import prompts_video_escena
            partes = prompts_video_escena(guion, escena, formatos[primer_formato])
            for i, prompt in enumerate(partes, 1):
                if len(partes) > 1:
                    t.append(f"   Clip {i} de {len(partes)} (el diálogo no cabe en 8 s):")
                t.append("---")
                t.append(prompt)
                t.append("---")
        t.append("")
    t.append("Consejos: si una imagen no te gusta, pide «otra versión» en el mismo chat. Si un personaje")
    t.append("sale distinto, adjunta de nuevo su ficha y escribe «igual a la imagen adjunta».")
    t.append("")

    personajes = guion["personajes"]
    if personajes:
        t.append("PASO A: FICHAS DE PERSONAJES (hazlas primero; sirven para que salgan iguales en todas las escenas)")
        t.append("-" * 70)
        for p in personajes:
            carpeta = carpeta_ficha(p, carpeta_proyecto / "personajes", carpeta_serie / "personajes")
            nombre = nombre_archivo(p["nombre"])
            hecha = buscar_imagen(carpeta, nombre)
            estado = "✓ YA LA TIENES" if hecha else "FALTA"
            t.append(f"[{estado}] Ficha de {p['nombre']}")
            t.append(f"   Guardar como: {mostrar(carpeta / (nombre + '.png'))}")
            if p.get("recurrente"):
                t.append("   (Personaje fijo de la serie: esta ficha se usa en todos los episodios.)")
            t.append("---")
            t.append(prompt_ficha(guion, p) + " 16:9 aspect ratio.")
            t.append("---")
            t.append("")

    for formato, proporcion in formatos.items():
        carpeta = carpeta_proyecto / f"imagenes_{formato}"
        carpeta_clips = carpeta_proyecto / f"clips_{formato}"
        t.append(f"PASO B: ESCENAS EN FORMATO {formato.upper()} ({proporcion})")
        t.append("-" * 70)
        for escena in guion["escenas"]:
            nombre = f"escena_{escena['numero']:02d}"
            if buscar_clip(carpeta_clips, nombre):
                estado = "✓ TIENES CLIP"
            elif buscar_imagen(carpeta, nombre):
                estado = "✓ YA LA TIENES"
            else:
                estado = "FALTA"
            t.append(f"[{estado}] Escena {escena['numero']}")
            t.append(f"   Guardar imagen como: {mostrar(carpeta / (nombre + '.png'))}")
            t.append(f"   (o clip animado como: {mostrar(carpeta_clips / (nombre + '.mp4'))})")
            if escena["personajes"]:
                t.append(f"   Adjunta antes la ficha de: {', '.join(escena['personajes'])}")
            dicho = " / ".join(f"{l['habla']}: {l['texto']}" for l in escena["lineas"])
            t.append(f"   (En esta escena se escucha: {dicho})")
            t.append("---")
            t.append(prompt_escena(guion, escena, proporcion, con_referencias=bool(escena["personajes"])))
            t.append("---")
            if escena.get("animacion"):
                t.append(f"   Movimiento (para animarla en Flow/Kling): {escena['animacion']}")
            t.append("")
    destino.write_text("\n".join(t), encoding="utf-8")
    from .lotes_flow import escribir_lotes
    escribir_lotes(guion, carpeta_proyecto, formatos)


def imagenes_manuales(guion: dict, carpeta: Path, carpeta_clips: Path) -> tuple[list, dict, list[str]]:
    """Devuelve (imagen o None por escena, clips por número de escena, nombres que faltan)."""
    for c, que in ((carpeta, "las imágenes"), (carpeta_clips, "los clips de video (opcional)")):
        c.mkdir(parents=True, exist_ok=True)
        leeme = c / "LEEME.txt"
        if not leeme.exists():
            leeme.write_text(f"Sube aquí {que} de cada escena con el nombre 1, 2, 3... "
                             "(o escena_01, escena_02...).\n", encoding="utf-8")
    imagenes, clips, faltan = [], {}, []
    for escena in guion["escenas"]:
        nombre = f"escena_{escena['numero']:02d}"
        imagen, clip = buscar_imagen(carpeta, nombre), buscar_clip(carpeta_clips, nombre)
        imagenes.append(imagen)
        if clip:
            clips[escena["numero"]] = clip
    # Archivos con el nombre de la descarga (sin número de escena): si hay justo tantos como escenas
    # sin archivo, se reparten en orden de nombre. Si no coinciden, no se adivina (hay que renombrar).
    sueltas = _sin_numero(carpeta, EXTENSIONES, imagenes)
    if len(sueltas) != sum(1 for i in imagenes if i is None):
        sueltas = []
    for i, escena in enumerate(guion["escenas"]):
        if imagenes[i] is None and sueltas:
            imagenes[i] = sueltas.pop(0)
            print(f"   ↳ escena {escena['numero']}: uso {imagenes[i].name} (por orden de nombre)")
    sueltos = _sin_numero(carpeta_clips, EXT_VIDEO, list(clips.values()))
    if len(sueltos) != len(guion["escenas"]) - len(clips):
        sueltos = []
    for escena in guion["escenas"]:
        if escena["numero"] not in clips and sueltos:
            clips[escena["numero"]] = sueltos.pop(0)
            print(f"   ↳ escena {escena['numero']}: uso el clip {clips[escena['numero']].name} (por orden de nombre)")
    for c, ext, usados in ((carpeta, EXTENSIONES, imagenes), (carpeta_clips, EXT_VIDEO, list(clips.values()))):
        for suelto in _sin_numero(c, ext, usados):
            print(f"   ⚠️ No sé a qué escena va {mostrar(suelto)}: renómbralo con su número (por ejemplo 5{suelto.suffix}).")
    for escena, imagen in zip(guion["escenas"], imagenes):
        if not imagen and escena["numero"] not in clips:
            faltan.append(f"escena_{escena['numero']:02d}")
    return imagenes, clips, faltan


def _orden_natural(ruta: Path) -> list:
    return [int(t) if t.isdigit() else t.lower() for t in re.split(r"(\d+)", ruta.name)]


def _sin_numero(carpeta: Path, extensiones, usados: list) -> list[Path]:
    """Archivos de la carpeta que no se llaman como una escena (1, escena_01…) y que aún no se usaron."""
    if not carpeta.exists():
        return []
    usados = {u for u in usados if u}
    libres = [a for a in carpeta.iterdir()
              if a.suffix.lower() in extensiones and a not in usados
              and not re.fullmatch(r"(?:escena)?[ _-]?0*\d+", nombre_archivo(a.stem))]
    return sorted(libres, key=_orden_natural)


def preparar_carpetas_fichas(guion: dict, carpeta_proyecto: Path, carpeta_serie: Path) -> None:
    for p in guion["personajes"]:
        carpeta = carpeta_ficha(p, carpeta_proyecto / "personajes", carpeta_serie / "personajes")
        carpeta.mkdir(parents=True, exist_ok=True)
        leeme = carpeta / "LEEME.txt"
        if not leeme.exists():
            leeme.write_text("Sube aquí la ficha de cada personaje con su nombre en minúsculas, "
                             "por ejemplo fresa.png\n", encoding="utf-8")
