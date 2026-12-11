"""Conexión con la API de Gemini (Interactions API del SDK google-genai)."""

import base64
import time
from pathlib import Path

from .config import Config


class ErrorGemini(RuntimeError):
    pass


def crear_cliente(cfg: Config):
    if not cfg.api_key:
        raise ErrorGemini(
            "Falta la clave GEMINI_API_KEY. Cópiala en tu archivo .env "
            "(mira el paso 3 del README)."
        )
    from google import genai

    return genai.Client(api_key=cfg.api_key)


def con_reintentos(funcion, descripcion: str, intentos: int = 4):
    """Repite la llamada si Google responde con un error pasajero (límite, servidor ocupado)."""
    espera = 10
    for intento in range(1, intentos + 1):
        try:
            return funcion()
        except Exception as error:  # noqa: BLE001
            texto = str(error)
            pasajero = any(c in texto for c in ("429", "500", "502", "503", "504", "RESOURCE_EXHAUSTED", "UNAVAILABLE", "timed out"))
            if not pasajero or intento == intentos:
                raise ErrorGemini(f"Falló {descripcion}: {texto}") from error
            print(f"   ⚠ {descripcion}: error pasajero, reintento en {espera} s ({intento}/{intentos - 1})")
            time.sleep(espera)
            espera *= 2


def imagen_a_parte(ruta: Path) -> dict:
    mime = "image/png" if ruta.suffix.lower() == ".png" else "image/jpeg"
    return {"type": "image", "data": base64.b64encode(ruta.read_bytes()).decode(), "mime_type": mime}


def decodificar(dato) -> bytes:
    if isinstance(dato, bytes):
        return dato
    return base64.b64decode(dato)
