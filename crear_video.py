"""Crea un video animado de una historia bíblica, de principio a fin.

Ejemplos:
    python crear_video.py --demo
    python crear_video.py "David y Goliat" --solo-guion
    python crear_video.py "David y Goliat"
    python crear_video.py "David y Goliat" --formato ambos --musica musica/epica.mp3
    python crear_video.py "David y Goliat" --animar-escenas 1,5

Todo se guarda en la carpeta proyectos/<nombre-de-la-historia>/. Si algo falla a
mitad de camino, vuelve a ejecutar el mismo comando: lo que ya se creó no se vuelve
a pagar. Para rehacer una imagen o un audio, borra ese archivo y ejecuta otra vez.
"""

import argparse
import sys
import unicodedata
from pathlib import Path

from biblia_videos import demo, montaje
from biblia_videos.config import FORMATOS, RAIZ, Config

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")  # para que Windows muestre bien tildes y símbolos


def nombre_carpeta(texto: str) -> str:
    sin_tildes = unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode()
    return "-".join("".join(c if c.isalnum() else " " for c in sin_tildes.lower()).split()) or "historia"


def leer_argumentos():
    p = argparse.ArgumentParser(description="Crea videos animados de historias bíblicas.")
    p.add_argument("historia", nargs="?", help='Nombre de la historia, p. ej. "David y Goliat"')
    p.add_argument("--escenas", type=int, default=8, help="Cantidad aproximada de escenas (por defecto 8)")
    p.add_argument("--segundos", type=int, default=60, help="Duración aproximada en segundos (por defecto 60)")
    p.add_argument("--formato", choices=["vertical", "horizontal", "ambos"], default="vertical",
                   help="vertical = TikTok/Reels/Shorts, horizontal = YouTube normal")
    p.add_argument("--solo-guion", action="store_true", help="Solo escribe el guion para que lo revises")
    p.add_argument("--animar", action="store_true", help="Anima TODAS las escenas con IA (cuesta más)")
    p.add_argument("--animar-escenas", default="", help="Anima solo algunas escenas, p. ej. 1,4,8")
    p.add_argument("--musica", type=Path, help="Archivo de música de fondo (mp3/wav), libre de derechos")
    p.add_argument("--demo", action="store_true", help="Prueba gratis, sin API, para revisar la instalación")
    return p.parse_args()


def main() -> None:
    args = leer_argumentos()
    if not args.demo and not args.historia:
        raise SystemExit('Escribe el nombre de la historia, por ejemplo: python crear_video.py "David y Goliat"')
    if args.musica and not args.musica.exists():
        raise SystemExit(f"No encuentro el archivo de música: {args.musica}")

    cfg = Config()
    montaje.verificar_ffmpeg()
    formatos = ["vertical", "horizontal"] if args.formato == "ambos" else [args.formato]
    nombre = "demo" if args.demo else nombre_carpeta(args.historia)
    proyecto = RAIZ / "proyectos" / nombre
    proyecto.mkdir(parents=True, exist_ok=True)
    print(f"📁 Carpeta del proyecto: {proyecto}")

    # 1. Guion
    ruta_guion = proyecto / "guion.json"
    if args.demo:
        from biblia_videos.guion import validar_guion
        guion = demo.GUION_DEMO
        validar_guion(guion)
    else:
        from biblia_videos.guion import cargar_guion, escribir_guion
        if ruta_guion.exists():
            print("1) Guion: uso el guion.json que ya existe (bórralo si quieres uno nuevo)")
            guion = cargar_guion(ruta_guion)
        else:
            print("1) Escribiendo el guion con Gemini…")
            guion = escribir_guion(cfg, args.historia, args.escenas, args.segundos, ruta_guion)
        print(f"   «{guion['titulo']}» ({guion['referencia_biblica']}), {len(guion['escenas'])} escenas")
        if args.solo_guion:
            print(f"\n✅ Guion listo. Revísalo y corrígelo si quieres en:\n   {ruta_guion}\n"
                  "   Luego ejecuta el mismo comando sin --solo-guion para crear el video.")
            return

    # 2. Narración (la misma voz sirve para todos los formatos)
    print("2) Narración…")
    if args.demo:
        audios = demo.crear_audios(guion, proyecto / "voz")
    else:
        from biblia_videos.voz import crear_narracion
        audios = crear_narracion(cfg, guion, proyecto / "voz")

    fichas = {}
    if not args.demo and guion["personajes"]:
        from biblia_videos.imagenes import crear_fichas_personajes
        print("3) Fichas de personajes (para que se vean iguales en todas las escenas)…")
        fichas = crear_fichas_personajes(cfg, guion, proyecto / "personajes")

    salida = proyecto / "salida"
    salida.mkdir(exist_ok=True)
    elegidas = {int(n) for n in args.animar_escenas.replace(" ", "").split(",") if n}
    resultados = []
    for formato in formatos:
        ancho, alto, proporcion = FORMATOS[formato]
        print(f"4) Imágenes {formato} ({proporcion})…")
        if args.demo:
            imagenes = demo.crear_imagenes(guion, proyecto / f"imagenes_{formato}", ancho, alto)
        else:
            from biblia_videos.imagenes import crear_imagenes_escenas
            imagenes = crear_imagenes_escenas(cfg, guion, fichas, proyecto / f"imagenes_{formato}", proporcion)

        clips = {}
        if not args.demo and (args.animar or elegidas):
            from biblia_videos.animacion import animar_escenas
            print(f"5) Animando escenas con IA ({formato})…")
            clips = animar_escenas(cfg, guion, imagenes, proyecto / f"clips_{formato}", proporcion,
                                   None if args.animar else elegidas)

        print(f"6) Montaje {formato} con FFmpeg…")
        destino = salida / f"{nombre}_{formato}.mp4"
        montaje.montar_video(guion, imagenes, audios, clips, ancho, alto, proyecto / f"trabajo_{formato}",
                             destino, args.musica, cfg.volumen_musica)
        resultados.append(destino)

    texto = (f"{guion['titulo']}\n\n{guion['descripcion_redes']}\n\n"
             f"📖 {guion['referencia_biblica']}\n\n{' '.join(guion['hashtags'])}\n")
    (salida / "publicacion.txt").write_text(texto, encoding="utf-8")

    print("\n✅ ¡Listo! Tus videos:")
    for r in resultados:
        print(f"   🎬 {r}")
    print(f"   📝 Texto para publicar: {salida / 'publicacion.txt'}")
    print("   💬 Subtítulos sueltos (.srt) junto a cada video, por si los quieres subir a YouTube")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nCancelado.")
    except Exception as error:  # noqa: BLE001
        print(f"\n❌ {error}")
        print("Vuelve a ejecutar el mismo comando: continúa desde donde se quedó.")
        sys.exit(1)
