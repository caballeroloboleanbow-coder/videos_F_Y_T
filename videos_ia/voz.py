"""Paso 2: voces. Narrador o diálogos, cada personaje con su propia voz.

Cada línea se graba aparte y luego se unen las de cada escena en un solo audio,
guardando cuándo empieza cada línea para sincronizar los subtítulos.
"""

import json
import subprocess
import wave
from pathlib import Path

from .config import Config
from .gemini import con_reintentos, crear_cliente, decodificar
from .guion import NARRADOR
from .montaje import duracion

PAUSA_ENTRE_LINEAS = 0.25  # segundos


def _guardar_audio_gemini(salida, destino: Path) -> None:
    datos = decodificar(salida.data)
    if datos[:4] == b"RIFF":  # ya viene como WAV completo
        destino.write_bytes(datos)
        return
    # Si viene como PCM "crudo" (16 bits), le ponemos la cabecera WAV
    frecuencia = getattr(salida, "sample_rate", None) or 24000
    canales = getattr(salida, "channels", None) or 1
    with wave.open(str(destino), "wb") as wav:
        wav.setnchannels(canales)
        wav.setsampwidth(2)
        wav.setframerate(frecuencia)
        wav.writeframes(datos)


class Locutor:
    """Elige el motor y la voz de cada línea y la graba."""

    def __init__(self, cfg: Config, serie: dict, guion: dict, demo: bool = False):
        self.cfg, self.serie, self.demo = cfg, serie, demo
        self.voces = {p["nombre"]: p["voz"] for p in guion["personajes"]}
        self.elevenlabs = bool(cfg.elevenlabs_api_key and cfg.elevenlabs_voice_id) and not demo
        self._cliente = None

    def extension(self, linea: dict) -> str:
        return "mp3" if self.elevenlabs and linea["habla"] == NARRADOR else "wav"

    def grabar(self, linea: dict, destino: Path, descripcion: str) -> None:
        if self.demo:
            segundos = max(len(linea["texto"].split()) / 2.5, 1.2)
            frecuencia = 300 + 40 * (sum(map(ord, linea["habla"])) % 10)
            subprocess.run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-f", "lavfi",
                            "-i", f"sine=frequency={frecuencia}:duration={segundos:.2f}",
                            "-af", "volume=0.15", "-ar", "24000", "-ac", "1", str(destino)], check=True)
        elif destino.suffix == ".mp3":
            self._elevenlabs(linea["texto"], destino, descripcion)
        else:
            self._gemini(linea, destino, descripcion)

    def _gemini(self, linea: dict, destino: Path, descripcion: str) -> None:
        self._cliente = self._cliente or crear_cliente(self.cfg)
        es_narrador = linea["habla"] == NARRADOR
        voz = self.serie["voz_narrador"] if es_narrador else self.voces.get(linea["habla"], self.serie["voz_narrador"])
        indicacion = self.serie["estilo_voz"]
        if not es_narrador:
            indicacion += f'. Eres el personaje {linea["habla"]}'
        if linea.get("emocion"):
            indicacion += f'. Dilo con esta emoción: {linea["emocion"]}'

        def pedir():
            return self._cliente.interactions.create(
                model=self.cfg.modelo_voz,
                input=f"{indicacion}:\n\n{linea['texto']}",
                response_format={"type": "audio"},
                generation_config={"speech_config": [{"voice": voz, "language": "es"}]},
            )

        respuesta = con_reintentos(pedir, descripcion)
        salida = getattr(respuesta, "output_audio", None)
        if salida is None or not getattr(salida, "data", None):
            raise RuntimeError(f"Gemini no devolvió audio para {descripcion}.")
        _guardar_audio_gemini(salida, destino)

    def _elevenlabs(self, texto: str, destino: Path, descripcion: str) -> None:
        import requests

        cfg = self.cfg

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


def _unir_lineas(audios: list[Path], destino: Path) -> None:
    entradas, filtros = [], []
    for i, audio in enumerate(audios):
        entradas += ["-i", str(audio)]
        pausa = PAUSA_ENTRE_LINEAS if i < len(audios) - 1 else 0
        filtros.append(f"[{i}:a]aresample=48000,aformat=channel_layouts=stereo,apad=pad_dur={pausa}[a{i}]")
    union = "".join(f"[a{i}]" for i in range(len(audios))) + f"concat=n={len(audios)}:v=0:a=1[s]"
    resultado = subprocess.run(
        ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", *entradas,
         "-filter_complex", ";".join(filtros + [union]), "-map", "[s]", str(destino)],
        capture_output=True, text=True,
    )
    if resultado.returncode != 0:
        raise RuntimeError("FFmpeg falló al unir las voces:\n" + resultado.stderr[-1500:])


def crear_voces(cfg: Config, serie: dict, guion: dict, carpeta: Path, demo: bool = False) -> list[Path]:
    carpeta.mkdir(parents=True, exist_ok=True)
    locutor = Locutor(cfg, serie, guion, demo)
    rutas = []
    for escena in guion["escenas"]:
        numero = escena["numero"]
        audio_escena = carpeta / f"escena_{numero:02d}.wav"
        tiempos = audio_escena.with_suffix(".json")
        rutas.append(audio_escena)
        if audio_escena.exists() and tiempos.exists():
            print(f"   ✓ voces escena {numero} (ya existían)")
            continue
        print(f"   … voces escena {numero}/{len(guion['escenas'])}")
        sub = carpeta / f"escena_{numero:02d}"
        sub.mkdir(exist_ok=True)
        audios, marcas, inicio = [], [], 0.0
        for j, linea in enumerate(escena["lineas"], 1):
            ruta = sub / f"linea_{j:02d}.{locutor.extension(linea)}"
            if not ruta.exists():
                locutor.grabar(linea, ruta, f"la voz de la escena {numero}, línea {j}")
            largo = duracion(ruta)
            audios.append(ruta)
            marcas.append({"habla": linea["habla"], "texto": linea["texto"], "inicio": inicio, "fin": inicio + largo})
            inicio += largo + PAUSA_ENTRE_LINEAS
        _unir_lineas(audios, audio_escena)
        tiempos.write_text(json.dumps(marcas, ensure_ascii=False, indent=2), encoding="utf-8")
    return rutas
