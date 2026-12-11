"""Crea un video animado para redes sociales, de principio a fin.

Ejemplos:
    python crear_video.py --demo
    python crear_video.py --listar-series
    python crear_video.py "David y Goliat" --solo-guion
    python crear_video.py "David y Goliat"
    python crear_video.py "La leyenda de la Serpiente Blanca" --serie chinas
    python crear_video.py "Capítulo 1: Fresa descubre la traición de Limón" --serie frutinovelas
    python crear_video.py "David y Goliat" --formato ambos --musica musica/epica.mp3 --animar-escenas 1

Todo se guarda en proyectos/<serie>/<historia>/. Si algo falla a mitad de camino,
vuelve a ejecutar el mismo comando: lo que ya se creó no se vuelve a pagar. Para
rehacer una imagen o un audio, borra ese archivo y ejecuta otra vez.
"""

import argparse
import copy
import sys
import unicodedata
from pathlib import Path

from videos_ia import demo, montaje
from videos_ia.config import FORMATOS, RAIZ, Config
from videos_ia.series import cargar_serie, guardar_episodio, listar_series

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")  # para que Windows muestre bien tildes y símbolos


def nombre_carpeta(texto: str) -> str:
    sin_tildes = unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode()
    return "-".join("".join(c if c.isalnum() else " " for c in sin_tildes.lower()).split())[:60] or "historia"


def leer_argumentos():
    p = argparse.ArgumentParser(description="Crea videos animados para TikTok, Reels y YouTube.")
    p.add_argument("historia", nargs="?", help='De qué trata el video, p. ej. "David y Goliat"')
    p.add_argument("--serie", default="biblicas", help="Serie a la que pertenece (por defecto: biblicas)")
    p.add_argument("--listar-series", action="store_true", help="Muestra las series disponibles")
    p.add_argument("--escenas", type=int, default=8, help="Cantidad aproximada de escenas (por defecto 8)")
    p.add_argument("--segundos", type=int, default=60, help="Duración aproximada en segundos (por defecto 60)")
    p.add_argument("--formato", choices=["vertical", "horizontal", "ambos"], default="vertical",
                   help="vertical = TikTok/Reels/Shorts, horizontal = YouTube normal")
    p.add_argument("--solo-guion", action="store_true", help="Solo escribe el guion para que lo revises")
    p.add_argument("--animar", action="store_true", help="Anima TODAS las escenas con IA (cuesta más)")
    p.add_argument("--animar-escenas", type=str, default="", help="Anima solo algunas escenas, p. ej. 1,4,8")
    p.add_argument("--musica", type=Path, help="Archivo de música de fondo (mp3/wav), libre de derechos")
    p.add_argument("--imagenes", choices=["auto", "manual"], default=Config().modo_imagenes,
                   help="auto = Nano Banana por API (se paga); manual = tú las creas gratis en la app de Gemini")
    p.add_argument("--voz", choices=["gemini", "manual", "ninguna"], default=Config().modo_voz,
                   help="gemini = voz con IA; manual = tus grabaciones; ninguna = solo subtítulos")
    p.add_argument("--demo", action="store_true", help="Prueba gratis, sin API, para revisar la instalación")
    return p.parse_args()


def main() -> None:
    args = leer_argumentos()
    if args.listar_series:
        for nombre in listar_series():
            print(f"   {nombre:15} → {cargar_serie(nombre)['nombre']}")
        return
    if not args.demo and not args.historia:
        raise SystemExit('Escribe de qué trata el video, por ejemplo: python crear_video.py "David y Goliat"')
    if args.musica and not args.musica.exists():
        raise SystemExit(f"No encuentro el archivo de música: {args.musica}")

    cfg = Config()
    serie = cargar_serie(args.serie)
    montaje.verificar_ffmpeg()
    formatos = ["vertical", "horizontal"] if args.formato == "ambos" else [args.formato]
    nombre = "demo" if args.demo else nombre_carpeta(args.historia)
    proyecto = RAIZ / "proyectos" / serie["id"] / nombre
    proyecto.mkdir(parents=True, exist_ok=True)
    print(f"🎞️  Serie: {serie['nombre']}")
    print(f"📁 Carpeta del proyecto: {proyecto}")

    # 1. Guion
    from videos_ia.guion import cargar_guion, escribir_guion, validar_guion
    ruta_guion = proyecto / "guion.json"
    if args.demo:
        guion = copy.deepcopy(demo.GUION_DEMO)
        validar_guion(guion, serie)
    else:
        if ruta_guion.exists():
            print("1) Guion: uso el guion.json que ya existe (bórralo si quieres uno nuevo)")
            guion = cargar_guion(ruta_guion, serie)
        else:
            print("1) Escribiendo el guion con Gemini…")
            guion = escribir_guion(cfg, serie, args.historia, args.escenas, args.segundos, ruta_guion)
        print(f"   «{guion['titulo']}» ({guion['referencia']}), {len(guion['escenas'])} escenas")
        if args.solo_guion:
            print(f"\n✅ Guion listo. Revísalo y corrígelo si quieres en:\n   {ruta_guion}\n"
                  "   Luego ejecuta el mismo comando sin --solo-guion para crear el video.")
            return

    manual = args.imagenes == "manual" and not args.demo
    pendientes = []
    imagenes_por_formato = {}
    if manual:
        # Modo mixto: tú creas las imágenes en la app de Gemini; el programa te dice cuáles y dónde
        from videos_ia.imagenes import escribir_instrucciones, imagenes_manuales, preparar_carpetas_fichas
        instrucciones = proyecto / "INSTRUCCIONES_IMAGENES.txt"
        preparar_carpetas_fichas(guion, proyecto, serie["carpeta"])
        escribir_instrucciones(guion, proyecto, serie["carpeta"],
                               {f: FORMATOS[f][2] for f in formatos}, instrucciones)
        for formato in formatos:
            encontradas, faltan = imagenes_manuales(guion, proyecto / f"imagenes_{formato}")
            imagenes_por_formato[formato] = encontradas
            if faltan:
                pendientes.append(
                    f"🖼️  Faltan {len(faltan)} imágenes {formato} ({', '.join(faltan)}).\n"
                    f"   Abre este archivo y sigue los pasos: {instrucciones}"
                )

    # 2. Voces (sirven para todos los formatos)
    from videos_ia.voz import crear_voces
    print(f"2) Voces ({args.voz})…")
    try:
        audios = crear_voces(cfg, serie, guion, proyecto / "voz", demo=args.demo, modo=args.voz)
    except SystemExit as aviso:  # faltan grabaciones propias
        pendientes.append(str(aviso).strip())

    if pendientes:
        print("\n⏸️  Casi listo. Antes de armar el video falta esto:\n")
        print("\n\n".join(pendientes))
        print("\nCuando lo tengas, vuelve a ejecutar exactamente el mismo comando.")
        return

    fichas = {}
    if not args.demo and not manual and guion["personajes"]:
        from videos_ia.imagenes import crear_fichas_personajes
        print("3) Fichas de personajes (para que se vean iguales en todas las escenas)…")
        fichas = crear_fichas_personajes(cfg, guion, proyecto / "personajes", serie["carpeta"] / "personajes")

    salida = proyecto / "salida"
    salida.mkdir(exist_ok=True)
    elegidas = {int(n) for n in args.animar_escenas.replace(" ", "").split(",") if n}
    resultados = []
    for formato in formatos:
        ancho, alto, proporcion = FORMATOS[formato]
        print(f"4) Imágenes {formato} ({proporcion})…")
        if manual:
            imagenes = imagenes_por_formato[formato]
            print(f"   ✓ uso tus {len(imagenes)} imágenes")
        elif args.demo:
            imagenes = demo.crear_imagenes(guion, proyecto / f"imagenes_{formato}", ancho, alto)
        else:
            from videos_ia.imagenes import crear_imagenes_escenas
            imagenes = crear_imagenes_escenas(cfg, guion, fichas, proyecto / f"imagenes_{formato}", proporcion)

        clips = {}
        if not args.demo and (args.animar or elegidas):
            from videos_ia.animacion import animar_escenas
            print(f"5) Animando escenas con IA ({formato})…")
            clips = animar_escenas(cfg, guion, imagenes, proyecto / f"clips_{formato}", proporcion,
                                   None if args.animar else elegidas)

        print(f"6) Montaje {formato} con FFmpeg…")
        destino = salida / f"{nombre}_{formato}.mp4"
        montaje.montar_video(guion, imagenes, audios, clips, ancho, alto, proyecto / f"trabajo_{formato}",
                             destino, args.musica, cfg.volumen_musica)
        resultados.append(destino)

    hashtags = list(dict.fromkeys(serie["hashtags"] + guion["hashtags"]))
    texto = (f"{guion['titulo']}\n\n{guion['descripcion_redes']}\n\n"
             + (f"📖 {guion['referencia']}\n\n" if guion["referencia"] else "")
             + " ".join(hashtags) + "\n")
    (salida / "publicacion.txt").write_text(texto, encoding="utf-8")
    if serie["continuidad"] and not args.demo:
        guardar_episodio(serie, args.historia, guion)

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
