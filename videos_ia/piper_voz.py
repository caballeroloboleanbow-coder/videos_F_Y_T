"""Voz gratis con Piper (funciona sin internet una vez descargadas las voces, y en GitHub Actions).

Las voces se descargan solas la primera vez (unos 60 MB cada una) en la carpeta voces_piper/.
"""

import subprocess
import sys
import wave
from pathlib import Path

from .config import RAIZ

CARPETA_VOCES = RAIZ / "voces_piper"

# Voces de Piper en español (https://huggingface.co/rhasspy/piper-voices)
NARRADOR = "es_MX-claude-high"
HOMBRES = ["es_MX-ald-medium", "es_ES-davefx-medium", "es_MX-claude-high"]
MUJERES = ["es_AR-daniela-high", "es_ES-sharvard-medium:1"]

# Voces de Gemini que son femeninas (para elegir una voz de Piper parecida)
GEMINI_FEMENINAS = {
    "Zephyr", "Kore", "Leda", "Aoede", "Callirrhoe", "Autonoe", "Despina", "Erinome",
    "Laomedeia", "Achernar", "Gacrux", "Pulcherrima", "Vindemiatrix", "Sulafat",
}

_cargadas: dict = {}


def _cargar(nombre: str):
    from piper import PiperVoice

    if nombre not in _cargadas:
        CARPETA_VOCES.mkdir(exist_ok=True)
        modelo = CARPETA_VOCES / f"{nombre}.onnx"
        if not modelo.exists():
            print(f"   … descargando la voz {nombre} (solo la primera vez)")
            subprocess.run([sys.executable, "-m", "piper.download_voices", nombre,
                            "--download-dir", str(CARPETA_VOCES)], check=True)
        _cargadas[nombre] = PiperVoice.load(str(modelo))
    return _cargadas[nombre]


class AsignadorPiper:
    """Da a cada personaje una voz de Piper distinta (según si su voz de Gemini es de hombre o mujer)."""

    def __init__(self, serie: dict, guion: dict):
        self.asignadas = {"Narrador": serie.get("voz_piper_narrador", NARRADOR)}
        fijas = {p["nombre"]: p.get("voz_piper") for p in serie.get("personajes_recurrentes", [])}
        cuenta = {"h": 0, "m": 0}
        for p in guion["personajes"]:
            if fijas.get(p["nombre"]):
                self.asignadas[p["nombre"]] = fijas[p["nombre"]]
                continue
            if p.get("voz") in GEMINI_FEMENINAS:
                lista, clave = MUJERES, "m"
            else:
                lista, clave = HOMBRES, "h"
            self.asignadas[p["nombre"]] = lista[cuenta[clave] % len(lista)]
            cuenta[clave] += 1

    def voz(self, habla: str) -> str:
        return self.asignadas.get(habla, self.asignadas["Narrador"])


def grabar(voz_y_hablante: str, texto: str, destino: Path, lento: float = 1.05) -> None:
    """voz_y_hablante: "es_MX-claude-high" o "es_ES-sharvard-medium:1" (voz con varios hablantes)."""
    from piper import SynthesisConfig

    nombre, _, hablante = voz_y_hablante.partition(":")
    voz = _cargar(nombre)
    ajustes = SynthesisConfig(speaker_id=int(hablante) if hablante else None, length_scale=lento,
                              sentence_silence=0.2)
    with wave.open(str(destino), "wb") as wav:
        voz.synthesize_wav(texto, wav, syn_config=ajustes)
