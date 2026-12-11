"""Paso 2: voces. Narrador o diálogos, cada personaje con su propia voz.

Cada línea se graba aparte y luego se unen las de cada escena en un solo audio,
guardando cuándo empieza cada línea para sincronizar los subtítulos.
"""

import json
import subprocess
import wave
from pathlib import Path

from .config import Config, mostrar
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

    def __init__(self, cfg: Config, serie: dict, guion: dict, demo: bool = False, motor: str = "gemini"):
        self.cfg, self.serie, self.demo, self.motor = cfg, serie, demo, motor
        self.voces = {p["nombre"]: p["voz"] for p in guion["personajes"]}
        self.elevenlabs = (bool(cfg.elevenlabs_api_key and cfg.elevenlabs_voice_id)
                           and not demo and motor == "gemini")
        self._cliente = None
        self.piper = None
        if motor == "piper" and not demo:
            from .piper_voz import AsignadorPiper
            self.piper = AsignadorPiper(serie, guion)

    def extension(self, linea: dict) -> str:
        return "mp3" if self.elevenlabs and linea["habla"] == NARRADOR else "wav"

    def grabar(self, linea: dict, destino: Path, descripcion: str) -> None:
        if self.demo:
            segundos = max(len(linea["texto"].split()) / 2.5, 1.2)
            frecuencia = 300 + 40 * (sum(map(ord, linea["habla"])) % 10)
            subprocess.run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-f", "lavfi",
                            "-i", f"sine=frequency={frecuencia}:duration={segundos:.2f}",
                            "-af", "volume=0.15", "-ar", "24000", "-ac", "1", str(destino)], check=True)
        elif self.piper:
            from . import piper_voz
            piper_voz.grabar(self.piper.voz(linea["habla"]), linea["texto"], destino)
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


EXT_AUDIO = (".mp3", ".wav", ".m4a", ".ogg", ".aac", ".opus")


def _buscar_audio(carpeta: Path, nombre: str) -> Path | None:
    from .imagenes import buscar_imagen

    return buscar_imagen(carpeta, nombre, EXT_AUDIO)


def _marcas_proporcionales(escena: dict, total: float) -> list[dict]:
    """Reparte la duración del audio entre las líneas según su largo (para los subtítulos)."""
    largos = [len(l["texto"]) for l in escena["lineas"]]
    suma = sum(largos) or 1
    marcas, inicio = [], 0.0
    for linea, largo in zip(escena["lineas"], largos):
        fin = inicio + total * largo / suma
        marcas.append({"habla": linea["habla"], "texto": linea["texto"], "inicio": inicio, "fin": fin})
        inicio = fin
    return marcas


def _convertir(origen: Path, destino: Path, segundos_silencio: float | None = None) -> None:
    if segundos_silencio is not None:
        entrada = ["-f", "lavfi", "-i", f"anullsrc=r=48000:cl=stereo", "-t", f"{segundos_silencio:.2f}"]
    else:
        entrada = ["-i", str(origen)]
    resultado = subprocess.run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", *entrada,
                                "-ar", "48000", "-ac", "2", str(destino)], capture_output=True, text=True)
    if resultado.returncode != 0:
        raise RuntimeError(f"No pude leer el audio {origen}:\n" + resultado.stderr[-800:])


def escribir_guion_para_grabar(guion: dict, carpeta_manual: Path, destino: Path) -> None:
    t = [f"GUION PARA GRABAR «{guion['titulo']}»", "=" * 60,
         "Graba cada escena en un archivo aparte (con el celular o la computadora) y guárdalo en:",
         f"   {mostrar(carpeta_manual)}",
         "con el nombre 1, 2, 3... (o escena_01, escena_02...). Puede ser .mp3, .m4a, .wav u .ogg.",
         "Deja medio segundo de silencio al empezar y al terminar cada grabación.", ""]
    for escena in guion["escenas"]:
        t.append(f"--- escena_{escena['numero']:02d} ---")
        for l in escena["lineas"]:
            emocion = f" ({l['emocion']})" if l.get("emocion") else ""
            t.append(f"{l['habla']}{emocion}: {l['texto']}")
        t.append("")
    destino.write_text("\n".join(t), encoding="utf-8")


def crear_voces(cfg: Config, serie: dict, guion: dict, carpeta: Path, demo: bool = False,
                modo: str = "gemini") -> list[Path]:
    """modo: "gemini" (voz con IA), "piper" (voz gratis), "manual" (tus grabaciones) o "ninguna"."""
    carpeta.mkdir(parents=True, exist_ok=True)
    if modo == "manual" and not demo:
        return _voces_manuales(guion, carpeta)
    if modo == "ninguna" and not demo:
        return _sin_voz(guion, carpeta)
    if modo == "piper" and not demo:
        return _voces_ia(cfg, serie, guion, carpeta.parent / "voz_piper", demo, motor="piper")
    try:
        return _voces_ia(cfg, serie, guion, carpeta, demo)
    except Exception as error:  # noqa: BLE001
        raise RuntimeError(
            f"{error}\n\nLa voz con IA necesita facturación activada (con la clave gratuita da error 404). Gratis puedes:\n"
            "  • grabar tu propia voz:      agrega --voz manual\n"
            "  • usar la voz gratis Piper:  agrega --voz piper\n"
            "  • hacer el video sin voz:    agrega --voz ninguna  (solo subtítulos y música)"
        ) from error


def _voces_manuales(guion: dict, carpeta: Path) -> list[Path]:
    manual = carpeta.parent / "voz_manual"
    manual.mkdir(exist_ok=True)
    escribir_guion_para_grabar(guion, manual, carpeta.parent / "GUION_PARA_GRABAR.txt")
    faltan = [f"escena_{e['numero']:02d}" for e in guion["escenas"]
              if not _buscar_audio(manual, f"escena_{e['numero']:02d}")]
    if faltan:
        raise SystemExit(
            f"\n🎙️  Faltan tus grabaciones: {', '.join(faltan)}\n"
            f"   Lee el guion en: {mostrar(carpeta.parent / 'GUION_PARA_GRABAR.txt')}\n"
            f"   Guarda los audios en: {mostrar(manual)}\n"
            "   Luego vuelve a ejecutar el mismo comando."
        )
    rutas = []
    for escena in guion["escenas"]:
        nombre = f"escena_{escena['numero']:02d}"
        origen = _buscar_audio(manual, nombre)
        destino = carpeta / f"manual_{nombre}.wav"
        tiempos = destino.with_suffix(".json")
        # se vuelve a convertir si cambiaste la grabación
        if not destino.exists() or origen.stat().st_mtime > destino.stat().st_mtime:
            _convertir(origen, destino)
            tiempos.write_text(json.dumps(_marcas_proporcionales(escena, duracion(destino)), ensure_ascii=False, indent=2),
                               encoding="utf-8")
        rutas.append(destino)
    print(f"   ✓ uso tus grabaciones de {manual}")
    return rutas


def _sin_voz(guion: dict, carpeta: Path) -> list[Path]:
    rutas = []
    for escena in guion["escenas"]:
        destino = carpeta / f"escena_{escena['numero']:02d}_silencio.wav"
        palabras = sum(len(l["texto"].split()) for l in escena["lineas"])
        segundos = max(palabras / 2.3, 2.5)  # tiempo para leer los subtítulos
        if not destino.exists():
            _convertir(destino, destino, segundos_silencio=segundos)
        destino.with_suffix(".json").write_text(
            json.dumps(_marcas_proporcionales(escena, segundos), ensure_ascii=False, indent=2), encoding="utf-8")
        rutas.append(destino)
    print("   ✓ video sin voz (solo subtítulos); te recomiendo agregar --musica")
    return rutas


def _voces_ia(cfg: Config, serie: dict, guion: dict, carpeta: Path, demo: bool = False,
              motor: str = "gemini") -> list[Path]:
    carpeta.mkdir(parents=True, exist_ok=True)
    locutor = Locutor(cfg, serie, guion, demo, motor)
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
