"""Modo demo: crea imágenes y audios de prueba SIN usar la API (gratis).

Sirve para comprobar que Python y FFmpeg están bien instalados antes de gastar dinero.
"""

import subprocess
from pathlib import Path

GUION_DEMO = {
    "titulo": "David y Goliat (demo)",
    "referencia_biblica": "1 Samuel 17",
    "estilo_visual": "demo",
    "personajes": [],
    "escenas": [
        {"narracion": "¿Puede un joven pastor vencer a un gigante? Esta es la historia de David y Goliat.",
         "descripcion_visual": "", "personajes": [], "movimiento_camara": "acercar", "animacion": ""},
        {"narracion": "Goliat, un guerrero enorme, desafiaba cada día al ejército de Israel. Todos tenían miedo.",
         "descripcion_visual": "", "personajes": [], "movimiento_camara": "izquierda", "animacion": ""},
        {"narracion": "Pero David confiaba en Dios. Tomó su honda y cinco piedras lisas del arroyo.",
         "descripcion_visual": "", "personajes": [], "movimiento_camara": "derecha", "animacion": ""},
        {"narracion": "Con una sola piedra, el gigante cayó. La fe en Dios es más fuerte que cualquier gigante.",
         "descripcion_visual": "", "personajes": [], "movimiento_camara": "alejar", "animacion": ""},
    ],
    "descripcion_redes": "Video de prueba.",
    "hashtags": ["#demo"],
}

COLORES = [((40, 30, 80), (230, 150, 60)), ((20, 50, 40), (200, 190, 120)),
           ((70, 20, 20), (240, 200, 120)), ((10, 30, 70), (120, 200, 240))]


def crear_imagenes(guion: dict, carpeta: Path, ancho: int, alto: int) -> list[Path]:
    from PIL import Image, ImageDraw

    carpeta.mkdir(parents=True, exist_ok=True)
    rutas = []
    for escena in guion["escenas"]:
        ruta = carpeta / f"escena_{escena['numero']:02d}.png"
        rutas.append(ruta)
        if ruta.exists():
            continue
        arriba, abajo = COLORES[(escena["numero"] - 1) % len(COLORES)]
        img = Image.new("RGB", (ancho, alto))
        dibujo = ImageDraw.Draw(img)
        for y in range(alto):
            t = y / alto
            dibujo.line([(0, y), (ancho, y)], fill=tuple(int(a + (b - a) * t) for a, b in zip(arriba, abajo)))
        lado = min(ancho, alto)
        for i in range(12):  # cuadrícula para notar el movimiento de cámara
            x = i * ancho // 12
            dibujo.line([(x, 0), (x, alto)], fill=(255, 255, 255), width=2)
        dibujo.ellipse([ancho / 2 - lado / 5, alto / 3 - lado / 5, ancho / 2 + lado / 5, alto / 3 + lado / 5],
                       fill=(255, 240, 200))
        dibujo.text((40, 40), f"ESCENA {escena['numero']}", fill=(255, 255, 255), font_size=lado // 12)
        img.save(ruta)
    return rutas


def crear_audios(guion: dict, carpeta: Path) -> list[Path]:
    """Un tono suave con la duración aproximada de la narración (2,5 palabras por segundo)."""
    carpeta.mkdir(parents=True, exist_ok=True)
    rutas = []
    for escena in guion["escenas"]:
        ruta = carpeta / f"escena_{escena['numero']:02d}.wav"
        rutas.append(ruta)
        if ruta.exists():
            continue
        segundos = max(len(escena["narracion"].split()) / 2.5, 2)
        subprocess.run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-f", "lavfi",
                        "-i", f"sine=frequency={300 + 60 * escena['numero']}:duration={segundos:.2f}",
                        "-af", "volume=0.15", "-ar", "24000", "-ac", "1", str(ruta)], check=True)
    return rutas
