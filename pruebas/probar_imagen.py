"""Prueba barata: pide UNA imagen a Nano Banana por la API para ver si tu clave ya lo permite.

Uso:  python pruebas/probar_imagen.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from videos_ia.config import Config  # noqa: E402
from videos_ia.gemini import crear_cliente, decodificar  # noqa: E402

cfg = Config()
cliente = crear_cliente(cfg)
sys.stdout.reconfigure(line_buffering=True)
destino = Path("prueba_imagen.png")
print(f"Pidiendo 1 imagen a {cfg.modelo_imagen} (1K)…")
try:
    r = cliente.interactions.create(
        model=cfg.modelo_imagen,
        input="A cute anthropomorphic strawberry with expressive eyes in a luxurious kitchen, 3D render, no text",
        response_format={"type": "image", "aspect_ratio": "9:16", "image_size": "1K"},
        timeout=120,
    )
    destino.write_bytes(decodificar(r.output_image.data))
    print(f"✅ ¡Funciona! Tu clave puede crear imágenes por API. Imagen guardada en {destino}")
except Exception as error:  # noqa: BLE001
    texto = str(error)
    if "429" in texto or "RESOURCE_EXHAUSTED" in texto or "imeout" in texto or "timed out" in texto:
        print("⏸️  Tu clave todavía no puede crear imágenes por API (429: sin cuota). Sigue con --imagenes manual.")
    print(f"Detalle: {texto[:600]}")
    sys.exit(1)
