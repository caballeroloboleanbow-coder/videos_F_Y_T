"""Archivos de prompts en lote para extensiones de Chrome de Google Flow (Auto Flow, Veo Automation…).

Formato: un prompt por línea, sin saltos de línea dentro, y una línea en blanco entre prompts.
Así sirve tanto para las extensiones que leen «uno por línea» como para las que separan por línea en blanco.
Cada prompt es autocontenido: repite la descripción de los personajes y el estilo, porque en lote
no se pueden adjuntar fichas.
"""

import re
from pathlib import Path

from .guion import NARRADOR

ENCUADRE = {
    "9:16": "Vertical 9:16 aspect ratio for a phone screen, main subject centered, bottom quarter calm for subtitles",
    "16:9": "Wide cinematic horizontal 16:9 composition",
}


def _una_linea(texto: str) -> str:
    return re.sub(r"\s+", " ", texto).strip()


def _personajes(guion: dict, nombres: list[str]) -> str:
    por_nombre = {p["nombre"]: p for p in guion["personajes"]}
    partes = [f"{n}: {por_nombre[n]['descripcion_visual'].rstrip('.')}" for n in nombres if n in por_nombre]
    return ("Characters (keep them exactly like this): " + "; ".join(partes) + ". ") if partes else ""


def prompt_ficha_lote(guion: dict, personaje: dict) -> str:
    return _una_linea(
        f"Character reference sheet of {personaje['nombre']}: {personaje['descripcion_visual']}. "
        "Full body, front view and three-quarter view side by side, neutral expression, plain light "
        f"background, no text, no labels. Art style: {guion['estilo_visual']}. 16:9 aspect ratio."
    )


MAX_PALABRAS_CLIP = 14  # lo que cabe hablado con calma en un clip de 8 segundos


def _detalles(escena: dict, sonido: bool = False) -> str:
    partes = []
    claves = [("encuadre", "Camera"), ("iluminacion", "Lighting"), ("ambiente", "Setting and props"),
              ("actuacion", "Acting")]
    if sonido:
        claves.append(("sonido", "Ambient sound effects"))
    for clave, etiqueta in claves:
        valor = (escena.get(clave) or "").strip().rstrip(".")
        if valor:
            partes.append(f"{etiqueta}: {valor}.")
    return (" ".join(partes) + " ") if partes else ""


def prompt_imagen_lote(guion: dict, escena: dict, proporcion: str) -> str:
    formato = "vertical 9:16" if proporcion == "9:16" else "horizontal 16:9"
    return _una_linea(
        f"Only one single image, {formato} (not a grid, not a collage, no split screen). "
        f"A scene from an animated short film. {escena['descripcion_visual']} {_detalles(escena)}"
        f"{_personajes(guion, escena['personajes'])}Art style: {guion['estilo_visual']}. "
        f"{ENCUADRE.get(proporcion, ENCUADRE['9:16'])}. Highly detailed, cinematic lighting, "
        "no text, no letters, no watermark."
    )


def _partir_texto(texto: str, maximo: int) -> list[str]:
    """Parte una frase larga en trozos de hasta `maximo` palabras, cortando de preferencia en signos."""
    palabras = texto.split()
    if len(palabras) <= maximo:
        return [texto]
    trozos, actual = [], []
    for palabra in palabras:
        actual.append(palabra)
        corte = palabra[-1] in ".,;:!?…" and len(actual) >= maximo // 2
        if len(actual) >= maximo or corte:
            trozos.append(" ".join(actual))
            actual = []
    if actual:
        if trozos and len(actual) <= 3:
            trozos[-1] += " " + " ".join(actual)
        else:
            trozos.append(" ".join(actual))
    return trozos


def partes_dialogo(escena: dict, maximo: int = MAX_PALABRAS_CLIP) -> list[list[dict]]:
    """Reparte las líneas de la escena en grupos que caben en un clip de 8 s (máx. `maximo` palabras)."""
    piezas = []
    for linea in escena.get("lineas", []):
        texto = linea.get("texto", "").strip()
        for trozo in (_partir_texto(texto, maximo) if texto else []):
            piezas.append({**linea, "texto": trozo})
    grupos, actual, cuenta = [], [], 0
    for pieza in piezas:
        n = len(pieza["texto"].split())
        if actual and cuenta + n > maximo:
            grupos.append(actual)
            actual, cuenta = [], 0
        actual.append(pieza)
        cuenta += n
    if actual:
        grupos.append(actual)
    return grupos or [[]]


def dialogos(escena: dict, lineas: list[dict] | None = None) -> str:
    partes = []
    for linea in (escena.get("lineas", []) if lineas is None else lineas):
        texto = linea.get("texto", "").strip()
        if not texto:
            continue
        emocion = linea.get("emocion", "").strip()
        como = f" (emotion: {emocion})" if emocion else ""
        quien = "A narrator voice-over" if linea.get("habla", NARRADOR) == NARRADOR else linea["habla"]
        partes.append(f'{quien} says in Spanish{como}: "{texto}"')
    if not partes:
        return ""
    return ("Dialogue: " + " Then ".join(partes) +
            " Natural Latin American Spanish voices, clear lip-sync, speak calmly so every word fits in 8 seconds, "
            "no background music.")


def prompts_video_escena(guion: dict, escena: dict, proporcion: str) -> list[str]:
    """Uno o más clips de 8 s por escena (si el diálogo es largo, se divide en partes)."""
    movimiento = escena.get("animacion") or "Gentle cinematic camera movement."
    grupos = partes_dialogo(escena)
    prompts = []
    for i, grupo in enumerate(grupos, 1):
        parte = f"(Part {i} of {len(grupos)}, continue the same shot.) " if len(grupos) > 1 else ""
        prompts.append(_una_linea(
            f"8-second animated short film clip. {parte}{escena['descripcion_visual']} Action: {movimiento} "
            f"{_detalles(escena, sonido=True)}{_personajes(guion, escena['personajes'])}"
            f"Art style: {guion['estilo_visual']}. {ENCUADRE.get(proporcion, ENCUADRE['9:16'])}. "
            f"Smooth cinematic motion, no text, no subtitles. {dialogos(escena, grupo)}"
        ))
    return prompts


def prompt_video_lote(guion: dict, escena: dict, proporcion: str) -> str:
    return prompts_video_escena(guion, escena, proporcion)[0]


def _escribir(destino: Path, prompts: list[str]) -> None:
    destino.write_text("\n\n".join(prompts) + "\n", encoding="utf-8")


def escribir_lotes(guion: dict, carpeta_proyecto: Path, formatos: dict[str, str]) -> list[Path]:
    """Crea la carpeta flow_lotes/ con un .txt por tipo, listo para pegar o importar en la extensión."""
    carpeta = carpeta_proyecto / "flow_lotes"
    carpeta.mkdir(parents=True, exist_ok=True)
    hechos = []
    if guion["personajes"]:
        destino = carpeta / "1_fichas_personajes.txt"
        _escribir(destino, [prompt_ficha_lote(guion, p) for p in guion["personajes"]])
        hechos.append(destino)
    for formato, proporcion in formatos.items():
        destino = carpeta / f"2_imagenes_{formato}.txt"
        _escribir(destino, [prompt_imagen_lote(guion, e, proporcion) for e in guion["escenas"]])
        hechos.append(destino)
        destino = carpeta / f"3_videos_{formato}.txt"
        videos, mapa = [], []
        for e in guion["escenas"]:
            partes = prompts_video_escena(guion, e, proporcion)
            for i, prompt in enumerate(partes, 1):
                videos.append(prompt)
                mapa.append(f"clip {len(videos)} = escena {e['numero']}" +
                            (f" (parte {i} de {len(partes)})" if len(partes) > 1 else ""))
        _escribir(destino, videos)
        (carpeta / f"3_videos_{formato}_ORDEN.txt").write_text(
            "Qué escena es cada clip (los diálogos largos se dividen en 2 clips de 8 s):\n" + "\n".join(mapa) + "\n",
            encoding="utf-8")
        hechos.append(destino)
    (carpeta / "LEEME.txt").write_text(
        "PROMPTS EN LOTE PARA GOOGLE FLOW (extensiones de Chrome como Auto Flow o Veo Automation)\n"
        "====================================================================================\n"
        "Cada archivo trae un prompt por línea, en orden (escena 1, 2, 3…), con una línea en blanco entre ellos.\n"
        "Pega el contenido o importa el .txt en la extensión.\n\n"
        "1_fichas_personajes.txt  → opcional: fichas para usar como «ingredientes» en Flow.\n"
        "2_imagenes_<formato>.txt → una imagen por escena (Nano Banana).\n"
        "3_videos_<formato>.txt   → clips de 8 s (Veo) con los diálogos exactos en español. Si un diálogo\n"
        "   no cabe en 8 s, la escena se divide en 2 clips: mira 3_videos_<formato>_ORDEN.txt.\n"
        "   Si solo quieres animar 2 o 3 escenas, borra las demás líneas; mira la sección ⭐ de\n"
        "   INSTRUCCIONES_IMAGENES.txt para saber cuáles lucen más.\n\n"
        "CÓMO SUBIR LO DESCARGADO A GITHUB\n"
        "Imágenes → imagenes_<formato>/   Clips → clips_<formato>/\n"
        "Lo más seguro es llamarlas 1, 2, 3… (o escena_01…). Si las subes con el nombre que trae la\n"
        "descarga, el programa las ordena por nombre y las reparte en orden, pero SOLO si subiste justo\n"
        "tantas como escenas faltan (por ejemplo las 8 imágenes, o los 8 clips). Si solo animaste algunas\n"
        "escenas, renombra esos clips con su número de escena (por ejemplo 5.mp4).\n",
        encoding="utf-8")
    return hechos
