"""Paso 2: crear las imágenes con Nano Banana (fichas de personajes + una imagen por escena)."""

from pathlib import Path

from .config import Config
from .gemini import con_reintentos, crear_cliente, decodificar, imagen_a_parte


def _nombre_archivo(texto: str) -> str:
    limpio = "".join(c if c.isalnum() else "_" for c in texto.lower())
    return limpio.strip("_") or "personaje"


def _generar(cliente, cfg: Config, partes: list, proporcion: str, destino: Path, descripcion: str) -> None:
    def pedir():
        return cliente.interactions.create(
            model=cfg.modelo_imagen,
            input=partes,
            response_format={
                "type": "image",
                "aspect_ratio": proporcion,
                "image_size": cfg.tamano_imagen,
                "mime_type": "image/png",
            },
        )

    respuesta = con_reintentos(pedir, descripcion)
    imagen = getattr(respuesta, "output_image", None)
    if imagen is None or not getattr(imagen, "data", None):
        raise RuntimeError(
            f"Gemini no devolvió imagen para {descripcion}. Puede que el contenido haya sido "
            "bloqueado: suaviza la descripción en guion.json y vuelve a ejecutar."
        )
    destino.write_bytes(decodificar(imagen.data))


def crear_fichas_personajes(cfg: Config, guion: dict, carpeta: Path, carpeta_serie: Path) -> dict[str, Path]:
    """Una imagen de referencia por personaje. Así cada escena los dibuja igual.

    Los personajes fijos de la serie se guardan en series/<serie>/personajes/ y se
    reutilizan en todos los episodios.
    """
    cliente = None
    fichas = {}
    for personaje in guion["personajes"]:
        destino = carpeta_serie if personaje.get("recurrente") else carpeta
        destino.mkdir(parents=True, exist_ok=True)
        ruta = destino / f"{_nombre_archivo(personaje['nombre'])}.png"
        fichas[personaje["nombre"]] = ruta
        if ruta.exists():
            print(f"   ✓ ficha de {personaje['nombre']} (ya existía)")
            continue
        cliente = cliente or crear_cliente(cfg)
        prompt = (
            f"Character reference sheet of the character {personaje['nombre']}. "
            f"{personaje['descripcion_visual']}. Full body, front view and three-quarter view side by side, "
            f"neutral expression, plain light background, no text, no labels. Art style: {guion['estilo_visual']}."
        )
        print(f"   … creando ficha de {personaje['nombre']}")
        _generar(cliente, cfg, [{"type": "text", "text": prompt}], "16:9", ruta, f"la ficha de {personaje['nombre']}")
    return fichas


def crear_imagenes_escenas(cfg: Config, guion: dict, fichas: dict[str, Path], carpeta: Path, proporcion: str) -> list[Path]:
    carpeta.mkdir(parents=True, exist_ok=True)
    cliente = None
    rutas = []
    horizontal = proporcion == "16:9"
    for escena in guion["escenas"]:
        ruta = carpeta / f"escena_{escena['numero']:02d}.png"
        rutas.append(ruta)
        if ruta.exists():
            print(f"   ✓ escena {escena['numero']} (ya existía)")
            continue
        cliente = cliente or crear_cliente(cfg)
        partes = []
        nombres = escena["personajes"][:4]
        for nombre in nombres:
            partes.append({"type": "text", "text": f"Reference image of the character {nombre}:"})
            partes.append(imagen_a_parte(fichas[nombre]))
        consistencia = (
            "Keep every character exactly as in their reference image (same face, hair, beard, clothes and colors). "
            if nombres else ""
        )
        encuadre = "wide cinematic horizontal composition" if horizontal else (
            "vertical composition for a phone screen, main subject centered, leave the bottom quarter calm for subtitles"
        )
        partes.append({
            "type": "text",
            "text": (
                f"Create one scene of an animated short film. Scene: {escena['descripcion_visual']} "
                f"{consistencia}Art style: {guion['estilo_visual']}. {encuadre}. "
                "Highly detailed, cinematic lighting, no text, no letters, no watermark."
            ),
        })
        print(f"   … creando escena {escena['numero']}/{len(guion['escenas'])} ({proporcion})")
        _generar(cliente, cfg, partes, proporcion, ruta, f"la imagen de la escena {escena['numero']}")
    return rutas
