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


def prompt_imagen_lote(guion: dict, escena: dict, proporcion: str) -> str:
    return _una_linea(
        f"Scene {escena['numero']} of an animated short film. {escena['descripcion_visual']} "
        f"{_personajes(guion, escena['personajes'])}Art style: {guion['estilo_visual']}. "
        f"{ENCUADRE.get(proporcion, ENCUADRE['9:16'])}. Highly detailed, cinematic lighting, "
        "no text, no letters, no watermark."
    )


def dialogos(escena: dict) -> str:
    partes = []
    for linea in escena.get("lineas", []):
        texto = linea.get("texto", "").strip()
        if not texto:
            continue
        emocion = linea.get("emocion", "").strip()
        como = f" (emotion: {emocion})" if emocion else ""
        quien = "A narrator voice-over" if linea.get("habla", NARRADOR) == NARRADOR else linea["habla"]
        partes.append(f'{quien} says in Spanish{como}: "{texto}"')
    if not partes:
        return ""
    return ("Audio: " + " Then ".join(partes) +
            " Natural Latin American Spanish voices, lip-sync, no background music.")


def prompt_video_lote(guion: dict, escena: dict, proporcion: str) -> str:
    movimiento = escena.get("animacion") or "Gentle cinematic camera movement."
    return _una_linea(
        f"Animated short film scene. {escena['descripcion_visual']} Action: {movimiento} "
        f"{_personajes(guion, escena['personajes'])}Art style: {guion['estilo_visual']}. "
        f"{ENCUADRE.get(proporcion, ENCUADRE['9:16'])}. Smooth cinematic motion, no text, no subtitles. "
        f"{dialogos(escena)}"
    )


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
        _escribir(destino, [prompt_video_lote(guion, e, proporcion) for e in guion["escenas"]])
        hechos.append(destino)
    (carpeta / "LEEME.txt").write_text(
        "PROMPTS EN LOTE PARA GOOGLE FLOW (extensiones de Chrome como Auto Flow o Veo Automation)\n"
        "====================================================================================\n"
        "Cada archivo trae un prompt por línea, en orden (escena 1, 2, 3…), con una línea en blanco entre ellos.\n"
        "Pega el contenido o importa el .txt en la extensión.\n\n"
        "1_fichas_personajes.txt  → opcional: fichas para usar como «ingredientes» en Flow.\n"
        "2_imagenes_<formato>.txt → una imagen por escena (Nano Banana).\n"
        "3_videos_<formato>.txt   → un clip por escena (Veo), con los diálogos exactos en español.\n"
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
