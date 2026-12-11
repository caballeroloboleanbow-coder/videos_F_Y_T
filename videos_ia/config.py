"""Configuración: lee las claves y los nombres de modelos desde el archivo .env.

Los nombres de los modelos cambian seguido. Si Google cambia uno, no hace falta
tocar el código: basta con cambiar la línea correspondiente en tu archivo .env.
"""

import os
from dataclasses import dataclass
from pathlib import Path

try:
    from dotenv import load_dotenv
except ImportError:  # el modo demo funciona aunque falte python-dotenv
    load_dotenv = None

RAIZ = Path(__file__).resolve().parent.parent

if load_dotenv:
    load_dotenv(RAIZ / ".env")


def _env(nombre: str, por_defecto: str) -> str:
    valor = os.getenv(nombre, "").strip()
    return valor or por_defecto


@dataclass
class Config:
    # Clave de la API de Gemini (https://aistudio.google.com/apikey)
    api_key: str = _env("GEMINI_API_KEY", "")

    # Modelos (verificados en la documentación de Google en diciembre de 2026)
    modelo_texto: str = _env("MODELO_TEXTO", "gemini-3.8-flash")
    modelo_imagen: str = _env("MODELO_IMAGEN", "gemini-nano-banana-2.1")
    modelo_voz: str = _env("MODELO_VOZ", "gemini-3.8-flash-tts")
    modelo_video: str = _env("MODELO_VIDEO", "gemini-omni-1.1-flash")

    # Modo mixto (gratis): "manual" = tú creas las imágenes en la app de Gemini
    modo_imagenes: str = _env("MODO_IMAGENES", "auto")
    # Voz: "gemini", "manual" (tus grabaciones) o "ninguna"
    modo_voz: str = _env("MODO_VOZ", "gemini")

    # Calidad de las imágenes: 1K, 2K o 4K
    tamano_imagen: str = _env("TAMANO_IMAGEN", "2K")
    # Resolución de los clips animados (Gemini Omni): 360p, 720p o 1080p
    resolucion_video: str = _env("RESOLUCION_VIDEO", "720p")

    # ElevenLabs (opcional): si pones la clave, se usa en vez de la voz de Gemini
    elevenlabs_api_key: str = _env("ELEVENLABS_API_KEY", "")
    elevenlabs_voice_id: str = _env("ELEVENLABS_VOICE_ID", "")
    elevenlabs_modelo: str = _env("ELEVENLABS_MODELO", "eleven_multilingual_v2")

    # Dónde se guardan los proyectos (en GitHub Actions se usa la carpeta "entradas")
    carpeta_proyectos: Path = Path(_env("CARPETA_PROYECTOS", str(RAIZ / "proyectos")))
    if not carpeta_proyectos.is_absolute():
        carpeta_proyectos = RAIZ / carpeta_proyectos

    # Volumen de la música de fondo (0.0 a 1.0)
    volumen_musica: float = float(_env("VOLUMEN_MUSICA", "0.12"))


FORMATOS = {
    # nombre: (ancho, alto, proporción para la IA)
    "vertical": (1080, 1920, "9:16"),
    "horizontal": (1920, 1080, "16:9"),
}


def mostrar(ruta: Path) -> str:
    """Ruta corta y fácil de leer (relativa a la carpeta del programa), con / como separador."""
    try:
        return Path(ruta).resolve().relative_to(RAIZ).as_posix()
    except ValueError:
        return str(ruta)
