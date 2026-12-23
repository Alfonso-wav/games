# T-630.5e2: hoja unica head2 (fila de arriba) contra head3 (fila de abajo), mismas 7 vistas, mismo tamano, sin huecos.
# Uso: python e_sheet.py <dir_head2> <dir_head3> <salida.png>
import sys, hashlib
from PIL import Image, ImageDraw
a, b, out = sys.argv[1:4]
views = ["front", "l34", "r34", "lprof", "rprof", "lclose"]
names = {"front": "frente", "l34": "3/4 izq", "r34": "3/4 der", "lprof": "perfil izq", "rprof": "perfil der", "lclose": "quemadura"}
ims = [[Image.open(f"{d}/{v}.png").convert("RGB") for v in views] for d in (a, b)]
w, h = ims[0][0].size
assert all(i.size == (w, h) for r in ims for i in r)
sheet = Image.new("RGB", (w * len(views), h * 2))
dr = ImageDraw.Draw(sheet)
for r, tag in enumerate(("head2", "head3")):
    for c, v in enumerate(views):
        sheet.paste(ims[r][c], (c * w, r * h)); dr.text((c * w + 8, r * h + 6), f"{tag}  {names[v]}", fill=(235, 225, 205))
sheet.save(out); print(out, sheet.size, hashlib.sha256(open(out, "rb").read()).hexdigest())
