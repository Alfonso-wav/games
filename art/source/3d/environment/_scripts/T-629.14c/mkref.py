"""Crea los suelos de referencia del render a partir de las texturas re-tonadas de la rotura. python -I mkref.py <dir_tex> <dir_ref>"""
import sys
from pathlib import Path
from PIL import Image

tex, ref = Path(sys.argv[1]), Path(sys.argv[2])
ref.mkdir(parents=True, exist_ok=True)
for a, b in (("breach_wood_oak_albedo", "_ref_oak_albedo"), ("breach_wood_walnut_albedo", "_ref_walnut_albedo")):
    Image.open(tex / (a + ".jpg")).convert("RGB").save(ref / (b + ".png"))
    print("ok", b)
