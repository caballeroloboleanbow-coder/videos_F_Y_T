"""Prueba el cuaderno de Colab sin GPU: reemplaza el modelo FLUX por uno falso.

Uso:  python pruebas/prueba_colab.py   (crea un capítulo simulado y dibuja sus imágenes "falsas")
"""

import ast
import json
import shutil
import sys
import types
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))

# 1. El cuaderno es JSON válido y su código es Python válido
cuaderno = json.loads((RAIZ / "colab" / "crear_imagenes.ipynb").read_text(encoding="utf-8"))
for celda in cuaderno["cells"]:
    if celda["cell_type"] == "code":
        ast.parse("".join(celda["source"]))
print("✓ cuaderno válido")

# El script que se envía a Kaggle es Python válido una vez puestos los parámetros
plantilla = (RAIZ / "kaggle" / "kernel_plantilla.py").read_text(encoding="utf-8")
assert "PARAMETROS = {}" in plantilla
ast.parse(plantilla.replace("PARAMETROS = {}", 'PARAMETROS = {"serie": "biblicas"}', 1))
print("✓ script de Kaggle válido")

# 2. Generación con un modelo falso
torch_falso = types.ModuleType("torch")
torch_falso.Generator = lambda *a: types.SimpleNamespace(manual_seed=lambda s: None)
sys.modules.setdefault("torch", torch_falso)

from PIL import Image  # noqa: E402

from colab import generar_imagenes as gi  # noqa: E402

base = RAIZ / "entradas_prueba"
capitulo = base / "frutinovelas" / "prueba-colab"
capitulo.mkdir(parents=True, exist_ok=True)
guion = {
    "titulo": "Prueba", "referencia": "", "resumen": "",
    "personajes": [{"nombre": "Limón", "descripcion_visual": "x", "voz": "Gacrux"},
                   {"nombre": "Mango", "descripcion_visual": "an old mango", "voz": "Orus"}],
    "escenas": [
        {"lineas": [{"habla": "Narrador", "texto": "Hola", "emocion": ""}], "descripcion_visual": "a",
         "personajes": ["Limón", "Mango"], "movimiento_camara": "acercar", "animacion": ""},
        {"lineas": [{"habla": "Narrador", "texto": "Chau", "emocion": ""}], "descripcion_visual": "b",
         "personajes": [], "movimiento_camara": "alejar", "animacion": ""},
    ],
    "descripcion_redes": "", "hashtags": [],
}
(capitulo / "guion.json").write_text(json.dumps(guion, ensure_ascii=False), encoding="utf-8")

llamadas = []


class ModeloFalso:
    def __call__(self, **kw):
        llamadas.append((kw["width"], kw["height"], len(kw.get("image") or [])))
        assert kw["width"] % 16 == 0 and kw["height"] % 16 == 0
        return types.SimpleNamespace(images=[Image.new("RGB", (kw["width"], kw["height"]))])


serie_personajes = RAIZ / "series" / "frutinovelas" / "personajes"
ficha_limon = serie_personajes / "limon.png"
ya_existia = ficha_limon.exists()
try:
    nuevas = gi.generar(ModeloFalso(), "frutinovelas", "Prueba Colab", ["vertical"], base)
    esperado = (0 if ya_existia else 1) + 1 + 2  # ficha de Limón (fija), ficha de Mango, 2 escenas
    assert len(nuevas) == esperado, (len(nuevas), esperado)
    assert llamadas[-2][2] == 2 and llamadas[-1][2] == 0, llamadas  # escena 1 usa 2 referencias
    assert gi.generar(ModeloFalso(), "frutinovelas", "prueba-colab", ["vertical"], base) == []
    # Si cambias una escena a mano (hecha en Gemini), Colab no la toca aunque pidas rehacer todas
    escena1 = capitulo / "imagenes_vertical" / "escena_01.png"
    Image.new("RGB", (50, 50), (0, 255, 0)).save(escena1)
    rehechas = gi.generar(ModeloFalso(), "frutinovelas", "prueba-colab", ["vertical"], base,
                          rehacer_escenas="todas")
    assert [r.name for r in rehechas] == ["escena_02.png"], rehechas
    assert Image.open(escena1).size == (50, 50)
    assert gi.generar(ModeloFalso(), "frutinovelas", "prueba-colab", ["vertical"], base,
                      rehacer_escenas="2")[0].name == "escena_02.png"
    instrucciones = (capitulo / "INSTRUCCIONES_IMAGENES.txt").read_text(encoding="utf-8")
    assert "ESCENAS RECOMENDADAS PARA ANIMAR EN FLOW" in instrucciones
    print("✓ generación simulada:", llamadas)
finally:
    shutil.rmtree(base, ignore_errors=True)
    if not ya_existia:
        ficha_limon.unlink(missing_ok=True)
