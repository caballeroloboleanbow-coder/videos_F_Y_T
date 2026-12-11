"""Paso 3: narración en español (voz de Gemini, o ElevenLabs si pusiste su clave)."""

import wave
from pathlib import Path

from .config import Config
from .gemini import con_reintentos, crear_cliente, decodificar


def _guardar_audio_gemini(salida, destino: Path) -> None:
    datos = decodificar(salida.data)
    if datos[:4] == b"RIFF":  # ya viene como WAV completo
        destino.write_bytes(datos)
        return
    # Si viene como PCM "crudo" (16 bits, mono), le ponemos la cabecera WAV
    frecuencia = getattr(salida, "sample_rate", None) or 24000
    canales = getattr(salida, "channels", None) or 1
    with wave.open(str(destino), "wb") as wav:
        wav.setnchannels(canales)
        wav.setsampwidth(2)
        wav.setframerate(frecuencia)
        wav.writeframes(datos)


def _voz_gemini(cliente, cfg: Config, texto: str, destino: Path, descripcion: str) -> None:
    def pedir():
        return cliente.interactions.create(
            model=cfg.modelo_voz,
            input=f"{cfg.estilo_voz}:\n\n{texto}",
            response_format={"type": "audio"},
            generation_config={"speech_config": [{"voice": cfg.voz, "language": "es"}]},
        )

    respuesta = con_reintentos(pedir, descripcion)
    salida = getattr(respuesta, "output_audio", None)
    if salida is None or not getattr(salida, "data", None):
        raise RuntimeError(f"Gemini no devolvió audio para {descripcion}.")
    _guardar_audio_gemini(salida, destino)


def _voz_elevenlabs(cfg: Config, texto: str, destino: Path, descripcion: str) -> None:
    import requests

    def pedir():
        r = requests.post(
            f"https://api.elevenlabs.io/v1/text-to-speech/{cfg.elevenlabs_voice_id}",
            params={"output_format": "mp3_44100_128"},
            headers={"xi-api-key": cfg.elevenlabs_api_key},
            json={"text": texto, "model_id": cfg.elevenlabs_modelo},
            timeout=180,
        )
        if r.status_code != 200:
            raise RuntimeError(f"{r.status_code} {r.text[:300]}")
        return r.content

    destino.write_bytes(con_reintentos(pedir, descripcion))


def crear_narracion(cfg: Config, guion: dict, carpeta: Path) -> list[Path]:
    carpeta.mkdir(parents=True, exist_ok=True)
    usar_elevenlabs = bool(cfg.elevenlabs_api_key and cfg.elevenlabs_voice_id)
    extension = "mp3" if usar_elevenlabs else "wav"
    cliente = None
    rutas = []
    for escena in guion["escenas"]:
        ruta = carpeta / f"escena_{escena['numero']:02d}.{extension}"
        rutas.append(ruta)
        if ruta.exists():
            print(f"   ✓ voz escena {escena['numero']} (ya existía)")
            continue
        descripcion = f"la voz de la escena {escena['numero']}"
        print(f"   … narrando escena {escena['numero']}/{len(guion['escenas'])}")
        if usar_elevenlabs:
            _voz_elevenlabs(cfg, escena["narracion"], ruta, descripcion)
        else:
            cliente = cliente or crear_cliente(cfg)
            _voz_gemini(cliente, cfg, escena["narracion"], ruta, descripcion)
    return rutas
