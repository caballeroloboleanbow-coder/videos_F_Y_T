"""Crea las fichas de personajes y las imágenes de las escenas con FLUX.2 [klein] 4B.

Pensado para Google Colab (con GPU), pero funciona en cualquier computadora con GPU NVIDIA.
Modelo: black-forest-labs/FLUX.2-klein-4B, licencia Apache 2.0 (permite uso comercial).
Acepta imágenes de referencia, así que cada escena se dibuja mirando las fichas de los
personajes que aparecen: así se ven iguales en todo el capítulo.
"""

import hashlib
import json
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))

from videos_ia.guion import cargar_guion  # noqa: E402
from videos_ia.imagenes import (  # noqa: E402
    buscar_imagen, carpeta_ficha, nombre_archivo, prompt_escena, prompt_ficha,
)
from videos_ia.series import cargar_serie, listar_series  # noqa: E402

MODELO = "black-forest-labs/FLUX.2-klein-4B"

# Tamaños múltiplos de 16 (lo que pide el modelo), cerca de Full HD
TAMANOS = {
    "vertical": (1088, 1920, "9:16"),
    "horizontal": (1920, 1088, "16:9"),
}
TAMANO_FICHA = (1344, 768)
MAX_REFERENCIAS = 4


def nombre_carpeta(texto: str) -> str:
    """Igual que en crear_video.py (se copia para no depender de él)."""
    import unicodedata

    sin_tildes = unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode()
    return "-".join("".join(c if c.isalnum() else " " for c in sin_tildes.lower()).split())[:60] or "historia"


def encontrar_capitulo(serie_id: str, capitulo: str, carpeta_proyectos: Path) -> Path:
    if serie_id not in listar_series():
        raise SystemExit(f"No existe la serie «{serie_id}». Series: {', '.join(listar_series())}")
    base = carpeta_proyectos / serie_id
    candidatos = [base / capitulo.strip(), base / nombre_carpeta(capitulo)]
    for c in candidatos:
        if (c / "guion.json").exists():
            return c
    disponibles = sorted(p.parent.name for p in base.glob("*/guion.json")) if base.exists() else []
    raise SystemExit(
        f"No encuentro el guion de «{capitulo}» en {base}.\n"
        f"Capítulos con guion: {', '.join(disponibles) or '(ninguno: primero ejecuta «1) Crear guion»)'}"
    )


class Registro:
    """Recuerda qué imágenes hizo Colab. Las que tú reemplaces a mano nunca se sobrescriben."""

    def __init__(self, carpeta: Path):
        self.ruta = carpeta / "colab_generadas.json"
        self.datos = json.loads(self.ruta.read_text(encoding="utf-8")) if self.ruta.exists() else {}

    @staticmethod
    def _huella(ruta: Path) -> str:
        return hashlib.sha1(ruta.read_bytes()).hexdigest()

    def hecha_por_colab(self, ruta: Path) -> bool:
        clave = ruta.resolve().as_posix()
        return any(clave.endswith(k) for k, h in self.datos.items() if self._huella(ruta) == h)

    def anotar(self, ruta: Path, raiz: Path) -> None:
        self.datos[ruta.resolve().relative_to(raiz.resolve()).as_posix()] = self._huella(ruta)
        self.ruta.write_text(json.dumps(self.datos, indent=1, ensure_ascii=False), encoding="utf-8")


def escenas_elegidas(texto: str, total: int) -> set[int]:
    """«3,5» → {3, 5}; «todas» → todas; vacío → ninguna."""
    texto = (texto or "").strip().lower()
    if texto in ("todas", "todo", "all"):
        return set(range(1, total + 1))
    return {int(n) for n in texto.replace(" ", "").split(",") if n.isdigit()}


def cargar_modelo(token_hf: str | None = None):
    import torch
    from diffusers import Flux2KleinPipeline

    print(f"… cargando {MODELO} (la primera vez descarga unos 16 GB, tarda unos minutos)")
    pipe = Flux2KleinPipeline.from_pretrained(MODELO, torch_dtype=torch.bfloat16, token=token_hf or None)
    memoria = torch.cuda.get_device_properties(0).total_memory / 1024**3 if torch.cuda.is_available() else 0
    if memoria >= 30:
        pipe.to("cuda")
    else:
        pipe.enable_model_cpu_offload()  # para GPUs de 16-24 GB (T4, L4)
    print(f"✓ modelo listo (GPU con {memoria:.0f} GB)")
    return pipe


def _dibujar(pipe, prompt: str, ancho: int, alto: int, semilla: int, referencias=None):
    import torch

    generador = torch.Generator("cpu").manual_seed(semilla)
    argumentos = dict(prompt=prompt, width=ancho, height=alto, num_inference_steps=4,
                      guidance_scale=1.0, generator=generador)
    if referencias:
        argumentos["image"] = referencias
    return pipe(**argumentos).images[0]


def generar(pipe, serie_id: str, capitulo: str, formatos: list[str], carpeta_proyectos: Path,
            rehacer_fichas: bool = False, rehacer_escenas: str = "", semilla: int = 1234) -> list[Path]:
    """Crea lo que falte y devuelve la lista de imágenes nuevas.

    rehacer_escenas: "" (solo las que faltan), "3,5" o "todas". Nunca se sobrescribe una imagen
    que reemplazaste a mano: solo las que hizo Colab.
    """
    from PIL import Image

    serie = cargar_serie(serie_id)
    proyecto = encontrar_capitulo(serie_id, capitulo, carpeta_proyectos)
    guion = cargar_guion(proyecto / "guion.json", serie)
    print(f"📖 «{guion['titulo']}»: {len(guion['personajes'])} personajes, {len(guion['escenas'])} escenas")
    nuevas = []
    registro = Registro(proyecto)
    raiz = carpeta_proyectos.resolve().parent
    rehacer = escenas_elegidas(rehacer_escenas, len(guion["escenas"]))

    def se_puede_rehacer(ruta: Path, nombre: str) -> bool:
        if registro.hecha_por_colab(ruta):
            return True
        print(f"   ✋ {nombre}: la cambiaste tú a mano, no la toco")
        return False

    # 1. Fichas de personajes
    fichas = {}
    for i, personaje in enumerate(guion["personajes"]):
        carpeta = carpeta_ficha(personaje, proyecto / "personajes", serie["carpeta"] / "personajes")
        carpeta.mkdir(parents=True, exist_ok=True)
        existente = buscar_imagen(carpeta, nombre_archivo(personaje["nombre"]))
        if existente and not (rehacer_fichas and se_puede_rehacer(existente, f"ficha de {personaje['nombre']}")):
            print(f"   ✓ ficha de {personaje['nombre']} (ya existía)")
            fichas[personaje["nombre"]] = existente
            continue
        ruta = existente or carpeta / f"{nombre_archivo(personaje['nombre'])}.png"
        print(f"   … ficha de {personaje['nombre']}")
        imagen = _dibujar(pipe, prompt_ficha(guion, personaje), *TAMANO_FICHA, semilla + 1000 + i)
        imagen.save(ruta)
        registro.anotar(ruta, raiz)
        fichas[personaje["nombre"]] = ruta
        nuevas.append(ruta)

    # 2. Escenas, mirando las fichas de quienes aparecen
    for formato in formatos:
        ancho, alto, proporcion = TAMANOS[formato]
        carpeta = proyecto / f"imagenes_{formato}"
        carpeta.mkdir(parents=True, exist_ok=True)
        for escena in guion["escenas"]:
            nombre = f"escena_{escena['numero']:02d}"
            existente = buscar_imagen(carpeta, nombre)
            if existente and not (escena["numero"] in rehacer
                                  and se_puede_rehacer(existente, f"escena {escena['numero']}")):
                print(f"   ✓ escena {escena['numero']} {formato} (ya existía)")
                continue
            quienes = [n for n in escena["personajes"] if n in fichas][:MAX_REFERENCIAS]
            referencias = [Image.open(fichas[n]).convert("RGB") for n in quienes]
            presentacion = " ".join(f"Image {k} shows the character {n}." for k, n in enumerate(quienes, 1))
            prompt = (presentacion + " " if presentacion else "") + prompt_escena(
                guion, escena, proporcion, con_referencias=bool(quienes))
            print(f"   … escena {escena['numero']}/{len(guion['escenas'])} {formato}"
                  + (f" (con {', '.join(quienes)})" if quienes else ""))
            imagen = _dibujar(pipe, prompt, ancho, alto, semilla + escena["numero"], referencias)
            ruta = existente or carpeta / f"{nombre}.png"
            imagen.save(ruta)
            registro.anotar(ruta, raiz)
            nuevas.append(ruta)

    # Actualiza las instrucciones (marca lo que ya está hecho y las escenas para animar en Flow)
    from videos_ia.config import FORMATOS
    from videos_ia.imagenes import escribir_instrucciones
    escribir_instrucciones(guion, proyecto, serie["carpeta"], {f: FORMATOS[f][2] for f in formatos},
                           proyecto / "INSTRUCCIONES_IMAGENES.txt")
    print(f"✅ {len(nuevas)} imágenes nuevas en {proyecto}")
    return nuevas
