"""T-350.1: pega el glifo 4 de C_base_next (sin Orox) sobre una captura del ojo v3 en la misma posicion (559,399),
para medir E8 con tools/lib/pipeline/cvd_e8_measure.py (el glifo y el ojo son independientes en la imagen).
Uso: python t350_compose.py eye_v3.png C_base_next.png salida.png"""
import sys
from PIL import Image
eye, base, out = sys.argv[1:4]
a = Image.open(eye).convert("RGB"); b = Image.open(base).convert("RGB")
box = (519, 359, 599, 439)
a.paste(b.crop(box), box[:2]); a.save(out)
