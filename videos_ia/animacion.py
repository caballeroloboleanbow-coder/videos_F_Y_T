"""Paso opcional: animar cada imagen con IA (Gemini Omni Flash, sucesor de Veo en la API).

Cuesta bastante más que las imágenes (se cobra por segundo de video), por eso solo
se usa si ejecutas el programa con --animar.
"""

from pathlib import Path

from .config import Config
from .gemini import con_reintentos, crear_cliente, decodificar, imagen_a_parte


def animar_escenas(cfg: Config, guion: dict, imagenes: list[Path], carpeta: Path, proporcion: str,
                   escenas_elegidas: set[int] | None = None) -> dict[int, Path]:
    carpeta.mkdir(parents=True, exist_ok=True)
    cliente = None
    clips = {}
    for escena, imagen in zip(guion["escenas"], imagenes):
        numero = escena["numero"]
        if (escenas_elegidas and numero not in escenas_elegidas) or imagen is None:
            continue
        ruta = carpeta / f"escena_{numero:02d}.mp4"
        clips[numero] = ruta
        if ruta.exists():
            print(f"   ✓ clip animado escena {numero} (ya existía)")
            continue
        cliente = cliente or crear_cliente(cfg)
        prompt = (
            f"Animate this image as a scene of an animated short film. {escena['animacion']} "
            "Keep the characters, faces, clothes and art style exactly as in the image. "
            "Smooth cinematic camera movement. No text, no subtitles, no dialogue, no music."
        )

        def pedir():
            return cliente.interactions.create(
                model=cfg.modelo_video,
                input=[imagen_a_parte(imagen), {"type": "text", "text": prompt}],
                response_format={"type": "video", "aspect_ratio": proporcion, "resolution": cfg.resolucion_video},
                timeout=900,
            )

        print(f"   … animando escena {numero} (puede tardar unos minutos)")
        respuesta = con_reintentos(pedir, f"animar la escena {numero}")
        video = getattr(respuesta, "output_video", None)
        if video is None:
            print(f"   ⚠ no se pudo animar la escena {numero}; se usará la imagen con movimiento suave")
            clips.pop(numero)
            continue
        if getattr(video, "data", None):
            ruta.write_bytes(decodificar(video.data))
        elif getattr(video, "uri", None):
            cliente.files.download(file=video.uri, destination=str(ruta))
        else:
            clips.pop(numero)
    return clips
