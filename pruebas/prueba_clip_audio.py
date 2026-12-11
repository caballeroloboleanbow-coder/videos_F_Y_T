"""Prueba: un clip con sonido propio (Flow) conserva su audio; uno mudo usa la voz."""
import json, subprocess, sys, tempfile
from pathlib import Path
sys.path.insert(0, '.')
from videos_ia import montaje
d = Path(tempfile.mkdtemp()); d.mkdir(exist_ok=True)
subprocess.run(f"ffmpeg -y -v error -f lavfi -i testsrc=s=540x960:d=3 -f lavfi -i sine=f=880:d=3 -shortest {d}/clip_con.mp4", shell=True, check=True)
subprocess.run(f"ffmpeg -y -v error -f lavfi -i testsrc=s=540x960:d=3 {d}/clip_sin.mp4", shell=True, check=True)
subprocess.run(f"ffmpeg -y -v error -f lavfi -i sine=f=220:d=5 {d}/voz.wav", shell=True, check=True)
(d / 'voz.json').write_text(json.dumps([{"inicio":0,"fin":5,"texto":"Hola Fresa, te traicioné"}]))
subprocess.run(f"ffmpeg -y -v error -f lavfi -i color=red:s=540x960:d=1 -frames:v 1 {d}/img.png", shell=True, check=True)
for nombre in ["clip_con", "clip_sin"]:
    clip = d / f'{nombre}.mp4'
    print(nombre, montaje.tiene_audio(clip))
    s, l, t = montaje.montar_escena((d / 'img.png'), (d / 'voz.wav'), clip, 'acercar', 540, 960, d / nombre, 1)
    print(' total', round(t,2), 'dur', round(montaje.duracion(s),2), 'sub fin', round(l[-1][1],2))
    if nombre == "clip_con":
        assert abs(t - 3.7) < 0.1 and l[-1][1] <= 3.01, "el clip con sonido debe durar lo del clip"
    else:
        assert abs(t - 5.7) < 0.1, "el clip mudo debe durar lo de la voz"
print("✓ clips con sonido propio OK")
