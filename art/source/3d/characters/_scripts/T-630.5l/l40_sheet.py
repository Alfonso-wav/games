# T-630.5l: hoja de contacto del humano completo (glb reimportado, idle_pose).
# Uso: python -I l40_sheet.py <dir_studio> <dir_scale> <salida.png>
import sys
from PIL import Image, ImageDraw, ImageFont
S, C, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
ld = lambda d, n: Image.open(f"{d}/{n}.png").convert("RGB")
try: F = ImageFont.truetype("arial.ttf", 24)
except Exception: F = ImageFont.load_default()
fb = [ld(S, n) for n in ("front", "front3", "side", "back")]
W = sum(i.width for i in fb); w = fb[0].width
cl = [ld(S, n) for n in ("head", "head34", "thimble_back", "thimble_34")]
cl = [i.resize((w, int(i.height * w / i.width)), Image.LANCZOS) for i in cl]
big = ld(C, "floor"); neck = ld(S, "neck")
nw = W - big.width; nh = int(neck.height * nw / neck.width); neck = neck.resize((nw, nh), Image.LANCZOS)
h3 = big.height; top = (nh - h3) // 2 if nh > h3 else 0; neck = neck.crop((0, top, nw, top + min(nh, h3)))
H = 34 + fb[0].height + 34 + cl[0].height + 34 + h3
sheet = Image.new("RGB", (W, H), (8, 8, 10)); d = ImageDraw.Draw(sheet); col = (220, 200, 170); y = 0
d.text((10, y + 5), "tiny_human_v3d (head4 + clothes5, glb reimportado, idle_pose) - cuerpo entero: frente, 3/4, perfil, espalda", fill=col, font=F); y += 34
for i, im in enumerate(fb): sheet.paste(im, (i * w, y))
y += fb[0].height
d.text((10, y + 5), "retrato frente, retrato 3/4, dedal y espalda (atras), dedal y espalda (3/4 trasero)", fill=col, font=F); y += 34
for i, im in enumerate(cl): sheet.paste(im, (i * w, y))
y += cl[0].height
d.text((10, y + 5), "escala real (0,10 m junto al pie de Tento) | cuello y barbilla contra el jersey", fill=col, font=F); y += 34
sheet.paste(big, (0, y)); sheet.paste(neck, (big.width, y))
sheet.save(OUT); print("hoja", sheet.size)
