# T-630.5j2: hoja con N filas. Uso: python -I k_sheet.py <salida.png> <vistas coma> <etiqueta=dir> [<etiqueta=dir> ...]
import sys, hashlib
from PIL import Image, ImageDraw
out, views = sys.argv[1], sys.argv[2].split(","); rows = [a.split("=", 1) for a in sys.argv[3:]]
names = {"front": "frente", "l34": "3/4 izq", "r34": "3/4 der", "lprof": "perfil izq", "rprof": "perfil der", "lclose": "quemadura", "nape": "nuca", "back": "espalda", "top": "cenital"}
ims = [[Image.open(f"{d}/{v}.png").convert("RGB") for v in views] for _, d in rows]
w, h = ims[0][0].size
sheet = Image.new("RGB", (w * len(views), h * len(rows))); dr = ImageDraw.Draw(sheet)
for r, (tag, _) in enumerate(rows):
    for c, v in enumerate(views):
        sheet.paste(ims[r][c], (c * w, r * h)); dr.text((c * w + 8, r * h + 6), f"{tag}  {names.get(v, v)}", fill=(235, 225, 205))
sheet.save(out); print(out, sheet.size, hashlib.sha256(open(out, "rb").read()).hexdigest())
