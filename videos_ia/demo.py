"""Modo demo: crea imágenes y audios de prueba SIN usar la API (gratis).

Sirve para comprobar que Python y FFmpeg están bien instalados antes de gastar dinero.
"""

from pathlib import Path

def _narra(texto):
    return [{"habla": "Narrador", "texto": texto, "emocion": ""}]


GUION_DEMO = {
    "titulo": "Video de prueba",
    "referencia": "demo",
    "resumen": "",
    "personajes": [
        {"nombre": "Fresa", "descripcion_visual": "", "voz": "Leda"},
        {"nombre": "Limón", "descripcion_visual": "", "voz": "Gacrux"},
    ],
    "escenas": [
        {"lineas": _narra("¿Puede un joven pastor vencer a un gigante? Esta es la historia de David y Goliat."),
         "descripcion_visual": "", "personajes": [], "movimiento_camara": "acercar", "animacion": ""},
        {"lineas": _narra("Goliat desafiaba cada día al ejército de Israel. Todos tenían miedo."),
         "descripcion_visual": "", "personajes": [], "movimiento_camara": "izquierda", "animacion": ""},
        {"lineas": [
            {"habla": "Fresa", "texto": "¡No puede ser, Limón! ¿Tú me robaste el frutero?", "emocion": "furiosa"},
            {"habla": "Limón", "texto": "Ay, Fresita... siempre fuiste demasiado dulce.", "emocion": "burlona"},
         ], "descripcion_visual": "", "personajes": [], "movimiento_camara": "derecha", "animacion": ""},
        {"lineas": _narra("¿Qué pasará en el próximo capítulo? Esto fue solo una prueba."),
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
