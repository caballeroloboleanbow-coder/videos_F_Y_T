"""Subtítulos: divide la narración en frases cortas y las sincroniza con la voz."""

import re


def dividir_en_frases(texto: str, max_palabras: int = 6, max_letras: int = 34) -> list[str]:
    palabras = texto.split()
    trozos, actual = [], []
    for palabra in palabras:
        propuesta = " ".join(actual + [palabra])
        if actual and (len(actual) >= max_palabras or len(propuesta) > max_letras):
            trozos.append(" ".join(actual))
            actual = []
        actual.append(palabra)
        # corta después de un signo de puntuación fuerte si ya hay algo de texto
        if re.search(r"[.!?;:]$", palabra) and len(actual) >= 3:
            trozos.append(" ".join(actual))
            actual = []
    if actual:
        trozos.append(" ".join(actual))
    return trozos


def tiempos(texto: str, duracion: float, vertical: bool = True) -> list[tuple[float, float, str]]:
    """Reparte la duración del audio entre las frases según su largo."""
    frases = dividir_en_frases(texto, 5, 26) if vertical else dividir_en_frases(texto, 7, 40)
    total = sum(len(f) for f in frases) or 1
    resultado, inicio = [], 0.0
    for frase in frases:
        fin = inicio + duracion * len(frase) / total
        resultado.append((inicio, fin, frase))
        inicio = fin
    return resultado


def _t_ass(segundos: float) -> str:
    cs = int(round(segundos * 100))
    h, cs = divmod(cs, 360000)
    m, cs = divmod(cs, 6000)
    s, cs = divmod(cs, 100)
    return f"{h}:{m:02d}:{s:02d}.{cs:02d}"


def _t_srt(segundos: float) -> str:
    ms = int(round(segundos * 1000))
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def escribir_ass(lineas: list[tuple[float, float, str]], ancho: int, alto: int, destino) -> None:
    vertical = alto > ancho
    tamano = 74 if vertical else 62
    margen_inferior = 420 if vertical else 70  # en vertical, por encima de los botones de TikTok/Reels
    cabecera = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {ancho}
PlayResY: {alto}
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Default,Arial,{tamano},&H00FFFFFF,&H00FFFFFF,&H00000000,&H80000000,-1,0,0,0,100,100,0,0,1,5,2,2,90,90,{margen_inferior},1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    eventos = []
    for inicio, fin, texto in lineas:
        limpio = texto.replace("{", "(").replace("}", ")").replace("\n", " ")
        eventos.append(f"Dialogue: 0,{_t_ass(inicio)},{_t_ass(fin)},Default,,0,0,0,,{limpio}")
    destino.write_text(cabecera + "\n".join(eventos) + "\n", encoding="utf-8")


def escribir_srt(lineas: list[tuple[float, float, str]], destino) -> None:
    bloques = [f"{i}\n{_t_srt(a)} --> {_t_srt(b)}\n{t}\n" for i, (a, b, t) in enumerate(lineas, 1)]
    destino.write_text("\n".join(bloques), encoding="utf-8")
