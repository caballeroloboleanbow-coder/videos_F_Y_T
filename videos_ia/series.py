"""Series: cada carpeta dentro de series/ es una serie con su propio estilo, tono y personajes."""

import json
from pathlib import Path

from .config import RAIZ

CARPETA_SERIES = RAIZ / "series"

VOCES = [
    "Zephyr", "Puck", "Charon", "Kore", "Fenrir", "Leda", "Orus", "Aoede", "Callirrhoe", "Autonoe",
    "Enceladus", "Iapetus", "Umbriel", "Algieba", "Despina", "Erinome", "Algenib", "Rasalgethi",
    "Laomedeia", "Achernar", "Alnilam", "Schedar", "Gacrux", "Pulcherrima", "Achird",
    "Zubenelgenubi", "Vindemiatrix", "Sadachbia", "Sadaltager", "Sulafat",
]

POR_DEFECTO = {
    "modo": "narrador",
    "voz_narrador": "Charon",
    "estilo_voz": "Narra en español latinoamericano neutro, con voz cálida y emocionante",
    "estilo_visual": "cinematic 3D animated film style, rich detail, dramatic lighting",
    "instrucciones_guion": "Eres guionista de videos cortos animados para redes sociales.",
    "cierre": "Sigue el canal para más historias.",
    "hashtags": [],
    "personajes_recurrentes": [],
    "continuidad": False,
}


def listar_series() -> list[str]:
    return sorted(p.parent.name for p in CARPETA_SERIES.glob("*/serie.json"))


def cargar_serie(nombre: str) -> dict:
    ruta = CARPETA_SERIES / nombre / "serie.json"
    if not ruta.exists():
        raise SystemExit(
            f"No existe la serie «{nombre}». Series disponibles: {', '.join(listar_series())}.\n"
            "Para crear una nueva, mira la sección «Crear una serie nueva» del README."
        )
    try:
        datos = json.loads(ruta.read_text(encoding="utf-8"))
    except json.JSONDecodeError as error:
        raise SystemExit(
            f"El archivo {ruta} tiene un error de formato en la línea {error.lineno}: {error.msg}.\n"
            "Revisa que no falten comas o comillas."
        ) from error
    serie = {**POR_DEFECTO, **datos}
    serie["id"] = nombre
    serie["carpeta"] = ruta.parent
    for personaje in serie["personajes_recurrentes"]:
        if personaje.get("voz") not in VOCES:
            personaje["voz"] = serie["voz_narrador"]
    if serie["modo"] not in ("narrador", "dialogos"):
        raise SystemExit(f'En {ruta}, "modo" debe ser "narrador" o "dialogos".')
    return serie


def ruta_episodios(serie: dict) -> Path:
    return serie["carpeta"] / "episodios.json"


def episodios_anteriores(serie: dict) -> list[dict]:
    ruta = ruta_episodios(serie)
    if not ruta.exists():
        return []
    return json.loads(ruta.read_text(encoding="utf-8"))


def guardar_episodio(serie: dict, historia: str, guion: dict) -> None:
    """Guarda un resumen de cada episodio para que los siguientes tengan continuidad."""
    episodios = [e for e in episodios_anteriores(serie) if e["historia"] != historia]
    episodios.append({"historia": historia, "titulo": guion["titulo"], "resumen": guion.get("resumen", "")})
    ruta_episodios(serie).write_text(json.dumps(episodios, ensure_ascii=False, indent=2), encoding="utf-8")
