"""Prueba completa SIN gastar: reemplaza a Gemini por respuestas falsas y arma un video de verdad.

Uso:  python pruebas/simulacion.py "Capítulo de prueba" --serie frutinovelas --voz piper
(acepta las mismas opciones que crear_video.py). La usa GitHub Actions para revisar que todo funcione.
"""

import base64
import io
import json
import os
import runpy
import sys
import types
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))

from PIL import Image  # noqa: E402

GUION = {
    "titulo": "Fresa descubre todo", "referencia": "Capítulo de prueba",
    "resumen": "Fresa descubre que Limón le robó el frutero.",
    "personajes": [
        {"nombre": "Fresa", "descripcion_visual": "x", "voz": "Leda"},
        {"nombre": "Mango", "descripcion_visual": "an old wise mango", "voz": "Algenib"},
    ],
    "escenas": [
        {"lineas": [{"habla": "Narrador", "texto": "En el frutero más lujoso de la ciudad, nada es lo que parece.", "emocion": "misterioso"}],
         "descripcion_visual": "a luxurious fruit bowl", "personajes": ["Fresa"], "movimiento_camara": "acercar", "animacion": "slow push in"},
        {"lineas": [{"habla": "Fresa", "texto": "¡Abuelo Mango, me traicionaron!", "emocion": "llorando"},
                    {"habla": "Mango", "texto": "Hija, la verdad siempre madura.", "emocion": "sabio"}],
         "descripcion_visual": "Fresa hugs Mango", "personajes": ["Fresa", "Mango"], "movimiento_camara": "derecha", "animacion": "hug"},
        {"lineas": [{"habla": "Narrador", "texto": "¿Qué pasará en el próximo capítulo?", "emocion": "dramático"}],
         "descripcion_visual": "dramatic close up", "personajes": ["Mango"], "movimiento_camara": "alejar", "animacion": "zoom"},
    ],
    "descripcion_redes": "Prueba", "hashtags": ["#prueba"],
}


def _png():
    b = io.BytesIO()
    Image.new("RGB", (900, 1600), (150, 60, 60)).save(b, "PNG")
    return base64.b64encode(b.getvalue()).decode()


class _Interacciones:
    def create(self, **kw):
        tipo = kw["response_format"]["type"]
        if tipo == "text":
            return types.SimpleNamespace(output_text=json.dumps(GUION))
        if tipo == "image":
            return types.SimpleNamespace(output_image=types.SimpleNamespace(data=_png()))
        if tipo == "audio":
            pcm = base64.b64encode(b"\x00\x00" * 24000 * 2).decode()
            return types.SimpleNamespace(output_audio=types.SimpleNamespace(data=pcm, sample_rate=None, channels=None))
        raise RuntimeError("video no simulado")


class _Cliente:
    def __init__(self, api_key):
        self.interactions = _Interacciones()


import google.genai as genai  # noqa: E402

genai.Client = _Cliente
os.environ.setdefault("GEMINI_API_KEY", "simulada")
sys.argv = [str(RAIZ / "crear_video.py")] + sys.argv[1:]
runpy.run_path(str(RAIZ / "crear_video.py"), run_name="__main__")
