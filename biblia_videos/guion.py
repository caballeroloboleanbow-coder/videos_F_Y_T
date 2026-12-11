"""Paso 1: escribir el guion (narración + escenas + ficha de personajes) con Gemini."""

import json
from pathlib import Path

from .config import Config
from .gemini import con_reintentos, crear_cliente

ESQUEMA = {
    "type": "object",
    "properties": {
        "titulo": {"type": "string", "description": "Título atractivo para redes, máximo 60 caracteres"},
        "referencia_biblica": {"type": "string", "description": "Libro y capítulos, p. ej. 1 Samuel 17"},
        "estilo_visual": {
            "type": "string",
            "description": "Estilo artístico único para TODAS las imágenes, en inglés y muy detallado",
        },
        "personajes": {
            "type": "array",
            "maxItems": 4,
            "items": {
                "type": "object",
                "properties": {
                    "nombre": {"type": "string"},
                    "descripcion_visual": {
                        "type": "string",
                        "description": "Ficha fija en inglés: edad, cara, pelo, barba, piel, contextura, ropa y colores exactos",
                    },
                },
                "required": ["nombre", "descripcion_visual"],
            },
        },
        "escenas": {
            "type": "array",
            "minItems": 3,
            "maxItems": 20,
            "items": {
                "type": "object",
                "properties": {
                    "narracion": {
                        "type": "string",
                        "description": "Lo que dice el narrador en esta escena, en español, 1 a 3 frases",
                    },
                    "descripcion_visual": {
                        "type": "string",
                        "description": "Qué se ve, en inglés: lugar, acción, encuadre, luz, emoción. Sin texto en la imagen",
                    },
                    "personajes": {"type": "array", "items": {"type": "string"}},
                    "movimiento_camara": {
                        "type": "string",
                        "enum": ["acercar", "alejar", "izquierda", "derecha"],
                    },
                    "animacion": {
                        "type": "string",
                        "description": "En inglés: cómo se moverían los personajes y la cámara si se anima la escena (5-8 s)",
                    },
                },
                "required": ["narracion", "descripcion_visual", "personajes", "movimiento_camara", "animacion"],
            },
        },
        "descripcion_redes": {"type": "string", "description": "Descripción corta para TikTok/YouTube en español"},
        "hashtags": {"type": "array", "items": {"type": "string"}},
    },
    "required": ["titulo", "referencia_biblica", "estilo_visual", "personajes", "escenas", "descripcion_redes", "hashtags"],
}

INSTRUCCIONES = """Eres guionista de videos cortos animados de historias bíblicas para TikTok, Facebook Reels y YouTube.
Escribe el guion de la historia: "{historia}".

Reglas:
- Sé fiel al texto bíblico; no inventes hechos. Indica la referencia bíblica.
- Narración en español latinoamericano, sencilla, emocionante y apta para toda la familia.
- El primer segundo debe enganchar: empieza con una frase gancho o pregunta poderosa.
- Unas {escenas} escenas. Duración total aproximada: {segundos} segundos de narración (unas 2,5 palabras por segundo).
- Termina con una enseñanza breve y una invitación a seguir el canal para más historias.
- estilo_visual: un solo estilo cinematográfico para todo el video, por ejemplo
  "cinematic 3D animated film style, Pixar-like, warm golden light, rich detail, epic biblical setting".
- personajes: los principales (máximo 4) con una ficha visual fija y muy concreta, para que se vean iguales en todas las escenas.
- En cada escena, "personajes" solo puede contener nombres de la lista de personajes.
- Las descripciones visuales e indicaciones de animación van en inglés. Nada de texto, letras ni subtítulos dentro de las imágenes.
- Representa a Dios con luz, nubes o voz, nunca como una persona. Violencia sin sangre ni detalles gráficos.
"""


def escribir_guion(cfg: Config, historia: str, escenas: int, segundos: int, destino: Path) -> dict:
    cliente = crear_cliente(cfg)
    prompt = INSTRUCCIONES.format(historia=historia, escenas=escenas, segundos=segundos)

    def pedir():
        return cliente.interactions.create(
            model=cfg.modelo_texto,
            input=prompt,
            response_format={"type": "text", "mime_type": "application/json", "schema": ESQUEMA},
        )

    respuesta = con_reintentos(pedir, "escribir el guion")
    guion = json.loads(respuesta.output_text)
    validar_guion(guion)
    destino.write_text(json.dumps(guion, ensure_ascii=False, indent=2), encoding="utf-8")
    return guion


def validar_guion(guion: dict) -> None:
    nombres = {p["nombre"] for p in guion.get("personajes", [])}
    for i, escena in enumerate(guion["escenas"], 1):
        escena["numero"] = i
        # quita nombres que no estén en la ficha (evita errores al buscar la imagen de referencia)
        escena["personajes"] = [n for n in escena.get("personajes", []) if n in nombres]
        escena.setdefault("movimiento_camara", "acercar")
        escena.setdefault("animacion", "")


def cargar_guion(ruta: Path) -> dict:
    guion = json.loads(ruta.read_text(encoding="utf-8"))
    validar_guion(guion)
    return guion
