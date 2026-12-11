"""Paso 1: escribir el guion (escenas, narración o diálogos, ficha de personajes) con Gemini."""

import json
from pathlib import Path

from .config import Config
from .gemini import con_reintentos, crear_cliente
from .series import VOCES, episodios_anteriores

NARRADOR = "Narrador"


def esquema(serie: dict) -> dict:
    nombres_permitidos = "Narrador" if serie["modo"] == "narrador" else "Narrador o el nombre de un personaje"
    return {
        "type": "object",
        "properties": {
            "titulo": {"type": "string", "description": "Título atractivo para redes, máximo 60 caracteres"},
            "referencia": {"type": "string", "description": "Fuente de la historia (p. ej. 1 Samuel 17) o número de capítulo"},
            "resumen": {"type": "string", "description": "Resumen de 2 o 3 frases de lo que pasa, para dar continuidad a próximos episodios"},
            "personajes": {
                "type": "array",
                "items": {
                    "type": "object",
                    "properties": {
                        "nombre": {"type": "string"},
                        "descripcion_visual": {
                            "type": "string",
                            "description": "Ficha fija en inglés: edad, cara, pelo, piel o textura, contextura, ropa y colores exactos",
                        },
                        "voz": {"type": "string", "description": "Una voz de esta lista que le quede al personaje: " + ", ".join(VOCES)},
                    },
                    "required": ["nombre", "descripcion_visual", "voz"],
                },
            },
            "escenas": {
                "type": "array",
                "items": {
                    "type": "object",
                    "properties": {
                        "lineas": {
                            "type": "array",
                            "items": {
                                "type": "object",
                                "properties": {
                                    "habla": {"type": "string", "description": nombres_permitidos},
                                    "texto": {"type": "string", "description": "Lo que dice, en español"},
                                    "emocion": {"type": "string", "description": "Cómo lo dice, p. ej. furiosa, entre lágrimas, susurrando"},
                                },
                                "required": ["habla", "texto", "emocion"],
                            },
                        },
                        "descripcion_visual": {
                            "type": "string",
                            "description": "Qué se ve, en inglés: lugar, acción, encuadre, luz, emoción. Sin texto en la imagen",
                        },
                        "encuadre": {"type": "string", "description": "En inglés: tipo de plano (close-up, medium shot, wide, low angle, over-the-shoulder…), lente (p. ej. 35mm, 85mm) y profundidad de campo"},
                        "iluminacion": {"type": "string", "description": "En inglés: fuente de luz, hora del día, colores y ambiente de la luz"},
                        "ambiente": {"type": "string", "description": "En inglés: lugar y utilería concreta (objetos, fondo) y texturas (gotas, brillo, mármol…)"},
                        "actuacion": {"type": "string", "description": "En inglés: pose, gesto y expresión de la cara de cada personaje visible"},
                        "sonido": {"type": "string", "description": "En inglés: efectos de sonido ambiente para el clip (sin música)"},
                        "personajes": {"type": "array", "items": {"type": "string"}, "description": "Personajes que se ven en la escena"},
                        "movimiento_camara": {"type": "string", "description": "acercar, alejar, izquierda o derecha"},
                        "animacion": {
                            "type": "string",
                            "description": "En inglés: cómo se moverían los personajes y la cámara si se anima la escena (5-8 s)",
                        },
                    },
                    "required": ["lineas", "descripcion_visual", "encuadre", "iluminacion", "ambiente", "actuacion",
                                 "sonido", "personajes", "movimiento_camara", "animacion"],
                },
            },
            "descripcion_redes": {"type": "string", "description": "Descripción corta para TikTok/YouTube en español"},
            "hashtags": {"type": "array", "items": {"type": "string"}},
        },
        "required": ["titulo", "referencia", "resumen", "personajes", "escenas", "descripcion_redes", "hashtags"],
    }


def armar_prompt(serie: dict, historia: str, escenas: int, segundos: int) -> str:
    partes = [
        serie["instrucciones_guion"],
        f'\nEscribe el guion de: "{historia}".\n',
        "Reglas generales:",
        "- Video para TikTok, Facebook Reels y YouTube. Español latinoamericano.",
        "- El primer segundo debe enganchar con una frase gancho o pregunta poderosa.",
        f"- Unas {escenas} escenas y unos {segundos} segundos de audio en total (unas 2,5 palabras por segundo).",
        f'- La última escena termina con esta invitación (dicha a tu manera): "{serie["cierre"]}"',
        "- Las descripciones visuales e indicaciones de animación van en inglés. Nada de texto ni letras dentro de las imágenes.",
        "- En cada escena, 'personajes' solo puede tener nombres de la lista de personajes.",
        "- Cada escena se describe como para un director de cine, con mucho detalle concreto: encuadre y lente,"
        " iluminación y hora, lugar y objetos, texturas, pose y expresión de cada personaje, y sonido ambiente.",
    ]
    if serie["modo"] == "narrador":
        partes.append('- Todo lo cuenta un narrador: cada línea tiene habla = "Narrador". 1 a 3 frases por escena.')
    else:
        partes.append('- La historia se cuenta con diálogos: habla = nombre exacto del personaje (o "Narrador" para breves introducciones).')
        partes.append("- Cada línea de diálogo es corta (máximo 12 palabras) y tiene una emoción clara. Máximo 2 líneas"
                      " por escena: cada escena debe caber en un clip de video de 8 segundos.")
    if serie["personajes_recurrentes"]:
        partes.append("\nPersonajes fijos de la serie (usa estos nombres exactos; puedes agregar personajes nuevos si la historia lo pide):")
        for p in serie["personajes_recurrentes"]:
            partes.append(f'- {p["nombre"]}: {p["descripcion_visual"]}')
    else:
        partes.append("- Personajes: los principales (máximo 4), con una ficha visual fija y muy concreta para que se vean iguales en todas las escenas.")
    anteriores = episodios_anteriores(serie)[-5:]
    if anteriores and serie["continuidad"]:
        partes.append("\nEpisodios anteriores (continúa la historia de forma coherente con ellos):")
        for e in anteriores:
            partes.append(f'- {e["titulo"]}: {e["resumen"]}')
    return "\n".join(partes)


def escribir_guion(cfg: Config, serie: dict, historia: str, escenas: int, segundos: int, destino: Path) -> dict:
    cliente = crear_cliente(cfg)
    prompt = armar_prompt(serie, historia, escenas, segundos)

    def pedir():
        return cliente.interactions.create(
            model=cfg.modelo_texto,
            input=prompt,
            response_format={"type": "text", "mime_type": "application/json", "schema": esquema(serie)},
        )

    try:
        respuesta = con_reintentos(pedir, "escribir el guion")
        texto = respuesta.output_text
    except Exception as error:  # noqa: BLE001
        if "400" not in str(error):
            raise
        # Algunas claves/modelos rechazan el esquema por complejo: se pide el JSON solo con instrucciones
        print("   ⚠ Google rechazó el formato estricto; lo pido de otra manera…")
        ejemplo = json.dumps(esquema(serie), ensure_ascii=False)

        def pedir_simple():
            return cliente.interactions.create(
                model=cfg.modelo_texto,
                input=(prompt + "\n\nResponde SOLO con un objeto JSON válido (sin ``` ni texto extra) que siga "
                       "este esquema JSON:\n" + ejemplo),
                response_format={"type": "text", "mime_type": "application/json"},
            )

        texto = con_reintentos(pedir_simple, "escribir el guion").output_text
    guion = json.loads(_limpiar_json(texto))
    validar_guion(guion, serie)
    destino.write_text(json.dumps(guion, ensure_ascii=False, indent=2), encoding="utf-8")
    return guion


def _limpiar_json(texto: str) -> str:
    texto = texto.strip()
    if texto.startswith("```"):
        texto = texto.split("\n", 1)[1].rsplit("```", 1)[0]
    inicio, fin = texto.find("{"), texto.rfind("}")
    return texto[inicio:fin + 1] if inicio >= 0 else texto


def validar_guion(guion: dict, serie: dict) -> None:
    """Deja el guion listo y coherente, aunque Gemini o una edición a mano haya dejado algo raro."""
    guion.setdefault("referencia", guion.pop("referencia_biblica", ""))
    guion.setdefault("resumen", "")
    guion["estilo_visual"] = serie["estilo_visual"]
    # los personajes fijos de la serie siempre se ven y suenan igual
    fijos = {p["nombre"]: p for p in serie["personajes_recurrentes"]}
    personajes = {p["nombre"]: p for p in guion.get("personajes", [])}
    for nombre, fijo in fijos.items():
        if nombre in personajes:
            personajes[nombre].update(descripcion_visual=fijo["descripcion_visual"], voz=fijo["voz"], recurrente=True)
    for p in personajes.values():
        if p.get("voz") not in VOCES:
            p["voz"] = serie["voz_narrador"]
    guion["personajes"] = list(personajes.values())

    for i, escena in enumerate(guion["escenas"], 1):
        escena["numero"] = i
        if "lineas" not in escena:  # guiones antiguos con un solo texto de narración
            escena["lineas"] = [{"habla": NARRADOR, "texto": escena.pop("narracion", ""), "emocion": ""}]
        for linea in escena["lineas"]:
            if linea.get("habla") not in personajes:
                linea["habla"] = NARRADOR
            linea.setdefault("emocion", "")
        escena["lineas"] = [l for l in escena["lineas"] if l.get("texto", "").strip()]
        escena["personajes"] = [n for n in escena.get("personajes", []) if n in personajes]
        if escena.get("movimiento_camara") not in ("acercar", "alejar", "izquierda", "derecha"):
            escena["movimiento_camara"] = "acercar"
        escena.setdefault("animacion", "")


def cargar_guion(ruta: Path, serie: dict) -> dict:
    guion = json.loads(ruta.read_text(encoding="utf-8"))
    validar_guion(guion, serie)
    return guion
