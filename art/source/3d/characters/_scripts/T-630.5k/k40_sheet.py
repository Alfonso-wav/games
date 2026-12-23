# T-630.5k hoja de contacto: despues (glb reimportado, idle_pose) junto al antes.
# Uso: python -I k40_sheet.py <out.png>
import sys
from PIL import Image, ImageDraw
R1 = "C:/tmp5k/r1/"; B = "C:/tmp5k/before/"
def load(p, h):
    im = Image.open(p).convert("RGB"); w = int(im.width * h / im.height); return im.resize((w, h), Image.LANCZOS)
def row(items, h):
    ims = [(t, load(p, h)) for t, p in items]
    W = sum(i.width for _, i in ims); out = Image.new("RGB", (W, h + 22), (12, 12, 14)); x = 0
    d = ImageDraw.Draw(out)
    for t, i in ims:
        out.paste(i, (x, 22)); d.text((x + 6, 5), t, fill=(230, 230, 230)); x += i.width
    return out
rows = [
    row([("DESPUES front idle_pose", R1 + "front.png"), ("DESPUES 3/4", R1 + "front3.png"), ("DESPUES perfil", R1 + "side.png"), ("DESPUES espalda", R1 + "back.png")], 560),
    row([("ANTES perfil (relaxed_pose_outfit)", B + "side.png"), ("ANTES espalda 3/4", B + "back34.png"), ("ANTES dedal", B + "thimble_side.png"), ("DESPUES dedal lado", R1 + "thimble_side.png"), ("DESPUES dedal espalda", R1 + "thimble_back.png")], 440),
    row([("ANTES cuello", B + "neck.png"), ("ANTES cuello 3/4", B + "neck34.png"), ("DESPUES cuello", R1 + "neck.png")], 440),
]
W = max(r.width for r in rows); H = sum(r.height for r in rows)
S = Image.new("RGB", (W, H), (12, 12, 14)); y = 0
for r in rows: S.paste(r, (0, y)); y += r.height
S.save(sys.argv[1]); print(S.size)
