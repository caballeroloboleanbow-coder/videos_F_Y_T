# Script que corre en Kaggle (GPU gratis). Lo envía la acción «3) Imágenes automáticas (Kaggle)».
# Descarga el repositorio, dibuja las imágenes que falten con FLUX.2 klein y deja en
# /kaggle/working/resultado/ solo los archivos nuevos, para que GitHub los recoja.
PARAMETROS = {}  # la acción reemplaza esta línea con los datos del capítulo

import shutil
import subprocess
import sys
from pathlib import Path

p = PARAMETROS
print("Parámetros:", p)
subprocess.run(["nvidia-smi"], check=False)
subprocess.run(["git", "clone", "-q", "--depth", "1", "-b", p["rama"],
                f"https://github.com/{p['repositorio']}.git", "/kaggle/working/repo"], check=True)
subprocess.run([sys.executable, "-m", "pip", "install", "-q", "-U", "diffusers>=0.43", "transformers",
                "accelerate", "sentencepiece", "python-dotenv"], check=True)

REPO = Path("/kaggle/working/repo")
sys.path.insert(0, str(REPO))
from colab.generar_imagenes import cargar_modelo, encontrar_capitulo, generar  # noqa: E402

pipe = cargar_modelo()
nuevas = generar(pipe, p["serie"], p["capitulo"], p["formatos"], REPO / "entradas",
                 rehacer_fichas=p.get("rehacer_fichas", False), rehacer_escenas=p.get("rehacer_escenas", ""),
                 semilla=int(p.get("semilla", 1234)))

proyecto = encontrar_capitulo(p["serie"], p["capitulo"], REPO / "entradas")
copiar = list(nuevas) + [proyecto / "colab_generadas.json", proyecto / "INSTRUCCIONES_IMAGENES.txt"]
destino = Path("/kaggle/working/resultado")
for archivo in copiar:
    if archivo.exists():
        relativo = archivo.resolve().relative_to(REPO.resolve())
        (destino / relativo).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(archivo, destino / relativo)
shutil.rmtree(REPO)  # que Kaggle no guarde el repositorio entero como salida
print(f"LISTO: {len(nuevas)} imágenes nuevas")
