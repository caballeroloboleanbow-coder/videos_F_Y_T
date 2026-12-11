"""Paso 4: montar el video final con FFmpeg (movimiento de cámara, voz, subtítulos y música)."""

import json
import shutil
import subprocess
from pathlib import Path

from . import subtitulos

FPS = 30
PAUSA_FINAL = 0.7  # segundos de respiro al final de cada escena
FUNDIDO = 0.35


def verificar_ffmpeg() -> None:
    if not shutil.which("ffmpeg") or not shutil.which("ffprobe"):
        raise SystemExit(
            "No encuentro FFmpeg. Instálalo (mira el paso 2 del README) y vuelve a abrir la terminal."
        )


def _ejecutar(comando: list[str], cwd: Path | None = None) -> None:
    resultado = subprocess.run(comando, cwd=cwd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if resultado.returncode != 0:
        raise RuntimeError("FFmpeg falló:\n" + resultado.stderr[-2000:])


def duracion(ruta: Path) -> float:
    salida = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", str(ruta)],
        capture_output=True, text=True,
    )
    return float(salida.stdout.strip())


def tiene_audio(ruta: Path) -> bool:
    """True si el clip trae sonido propio (por ejemplo, diálogos hechos en Flow/Veo)."""
    salida = subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries", "stream=index",
         "-of", "csv=p=0", str(ruta)],
        capture_output=True, text=True,
    )
    return bool(salida.stdout.strip())


def _movimiento(tipo: str, cuadros: int) -> str:
    n = max(cuadros - 1, 1)
    centro_x, centro_y = "iw/2-(iw/zoom/2)", "ih/2-(ih/zoom/2)"
    if tipo == "alejar":
        return f"z='1.18-0.18*on/{n}':x='{centro_x}':y='{centro_y}'"
    if tipo == "izquierda":
        return f"z='1.15':x='(iw-iw/zoom)*(1-on/{n})':y='{centro_y}'"
    if tipo == "derecha":
        return f"z='1.15':x='(iw-iw/zoom)*on/{n}':y='{centro_y}'"
    return f"z='1+0.18*on/{n}':x='{centro_x}':y='{centro_y}'"  # acercar


def montar_escena(imagen: Path, audio: Path, clip: Path | None, movimiento: str,
                  ancho: int, alto: int, carpeta: Path, numero: int) -> tuple[Path, list, float]:
    carpeta.mkdir(parents=True, exist_ok=True)
    voz = duracion(audio)
    # Si el clip trae su propio sonido (voces de Flow), se respeta ese audio y no se pone la voz encima.
    audio_del_clip = bool(clip) and tiene_audio(clip)
    if audio_del_clip:
        largo = duracion(clip)
        escala = largo / voz if voz > 0 else 1.0  # los subtítulos se estiran o encogen al largo del clip
    else:
        largo, escala = voz, 1.0
    total = largo + PAUSA_FINAL
    cuadros = int(round(total * FPS))

    lineas = []
    for marca in json.loads(audio.with_suffix(".json").read_text(encoding="utf-8")):
        inicio, fin = marca["inicio"] * escala, marca["fin"] * escala
        for a, b, t in subtitulos.tiempos(marca["texto"], fin - inicio, vertical=alto > ancho):
            lineas.append((a + inicio, b + inicio, t))
    nombre_ass = f"escena_{numero:02d}.ass"
    subtitulos.escribir_ass(lineas, ancho, alto, carpeta / nombre_ass)

    cubrir = f"scale={ancho}:{alto}:force_original_aspect_ratio=increase,crop={ancho}:{alto}"
    if clip:
        # si el clip es más corto que la voz, se queda quieto en su último cuadro (no se repite)
        entrada = ["-i", str(clip.resolve())]
        video = f"[0:v]{cubrir},fps={FPS},setsar=1,tpad=stop_mode=clone:stop_duration={total:.3f}"
    else:
        entrada = ["-i", str(imagen.resolve())]
        grande = f"scale={ancho * 2}:{alto * 2}:force_original_aspect_ratio=increase,crop={ancho * 2}:{alto * 2}"
        video = f"[0:v]{grande},zoompan={_movimiento(movimiento, cuadros)}:d={cuadros}:s={ancho}x{alto}:fps={FPS},setsar=1"
    video += (
        f",fade=t=in:st=0:d={FUNDIDO},fade=t=out:st={total - FUNDIDO:.3f}:d={FUNDIDO}"
        f",ass={nombre_ass},format=yuv420p[v]"
    )
    sonido = (
        f"[{0 if audio_del_clip else 1}:a]aresample=48000,aformat=channel_layouts=stereo,apad,atrim=0:{total:.3f},"
        f"afade=t=out:st={total - FUNDIDO:.3f}:d={FUNDIDO}[a]"
    )
    salida = carpeta / f"escena_{numero:02d}.mp4"
    _ejecutar(
        ["ffmpeg", "-y", "-hide_banner", *entrada, "-i", str(audio.resolve()),
         "-filter_complex", f"{video};{sonido}", "-map", "[v]", "-map", "[a]", "-t", f"{total:.3f}",
         "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-r", str(FPS),
         "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", salida.name],
        cwd=carpeta,
    )
    if audio_del_clip:
        print(f"     (escena {numero}: uso el sonido original del clip)")
    return salida, lineas, total


def unir(escenas: list[Path], destino: Path, musica: Path | None, volumen_musica: float) -> None:
    carpeta = escenas[0].parent
    lista = carpeta / "lista.txt"
    lista.write_text("".join(f"file '{e.name}'\n" for e in escenas), encoding="utf-8")
    sin_musica = carpeta / "unido.mp4"
    _ejecutar(["ffmpeg", "-y", "-hide_banner", "-f", "concat", "-safe", "0", "-i", "lista.txt",
               "-c", "copy", "-movflags", "+faststart", sin_musica.name], cwd=carpeta)
    if not musica:
        shutil.copyfile(sin_musica, destino)
        return
    largo = duracion(sin_musica)
    mezcla = (
        f"[1:a]volume={volumen_musica},atrim=0:{largo:.3f},afade=t=in:d=1.5,"
        f"afade=t=out:st={max(largo - 2.5, 0):.3f}:d=2.5[m];"
        "[0:a][m]amix=inputs=2:duration=first:normalize=0[a]"
    )
    _ejecutar(["ffmpeg", "-y", "-hide_banner", "-i", str(sin_musica.resolve()), "-stream_loop", "-1",
               "-i", str(musica.resolve()), "-filter_complex", mezcla, "-map", "0:v", "-map", "[a]",
               "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(destino.resolve())])


def montar_video(guion: dict, imagenes: list[Path], audios: list[Path], clips: dict[int, Path],
                 ancho: int, alto: int, carpeta_trabajo: Path, destino: Path,
                 musica: Path | None, volumen_musica: float) -> Path:
    verificar_ffmpeg()
    partes, todas_lineas, desfase = [], [], 0.0
    for escena, imagen, audio in zip(guion["escenas"], imagenes, audios):
        numero = escena["numero"]
        print(f"   … montando escena {numero}/{len(guion['escenas'])}")
        parte, lineas, total = montar_escena(
            imagen, audio, clips.get(numero), escena["movimiento_camara"],
            ancho, alto, carpeta_trabajo, numero,
        )
        partes.append(parte)
        todas_lineas += [(a + desfase, b + desfase, t) for a, b, t in lineas]
        desfase += total
    print("   … uniendo todo" + (" y agregando música" if musica else ""))
    unir(partes, destino, musica, volumen_musica)
    subtitulos.escribir_srt(todas_lineas, destino.with_suffix(".srt"))
    return destino
