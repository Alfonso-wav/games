# T-630.5f: compone la hoja con PIL (python del sistema: python -I f40_sheet.py <dir_studio> <dir_scale> <salida.png>)
import sys
from PIL import Image, ImageDraw, ImageFont
S, C, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
def ld(d, n): return Image.open(f"{d}/{n}.png").convert("RGB")
fb = [ld(S, n) for n in ("front", "front3", "side", "back")]
cl = [ld(S, n) for n in ("head", "head34", "chest")]
big = ld(C, "floor")
try: F = ImageFont.truetype("arial.ttf", 22)
except Exception: F = ImageFont.load_default()
w, h = fb[0].size
cw = w * 4
W = cw
# fila 1: 4 cuerpos entero; fila 2: 3 primeros planos escalados al ancho; fila 3: escala con Tento
r2h = int(cl[0].size[1] * (cw / 3) / cl[0].size[0])
r3h = int(big.size[1] * cw / big.size[0])
sheet = Image.new("RGB", (W, h + r2h + r3h + 3 * 34), (8, 8, 10))
d = ImageDraw.Draw(sheet)
y = 0
d.text((8, y + 6), "tiny_human_v3d (glb reimportado) - cuerpo entero: frente, 3/4, perfil, espalda", fill=(220, 200, 170), font=F); y += 34
for i, im in enumerate(fb): sheet.paste(im, (i * w, y))
y += h
d.text((8, y + 6), "primeros planos: cabeza frente, cabeza 3/4, torso", fill=(220, 200, 170), font=F); y += 34
for i, im in enumerate(cl):
    im2 = im.resize((cw // 3, r2h)); sheet.paste(im2, (i * (cw // 3), y))
y += r2h
d.text((8, y + 6), "escala real: 0,10 m junto al pie de Tento (a ras de suelo)", fill=(220, 200, 170), font=F); y += 34
sheet.paste(big.resize((cw, r3h)), (0, y))
sheet.save(OUT); print("hoja", sheet.size)
