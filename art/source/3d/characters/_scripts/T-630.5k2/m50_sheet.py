# T-630.5k2 m50: hoja de contacto de clothes5 (idle_pose) con antes de clothes4. Uso: python -I m50_sheet.py <out.png>
import sys
from PIL import Image, ImageDraw
F = "C:/tmp5k2/s_full/"; C = "C:/tmp5k2/s_close/"; B = "C:/tmp5k2/b0/"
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
    row([("clothes5 idle_pose: frente", F + "front.png"), ("3/4", F + "front3.png"), ("perfil", F + "side.png"), ("espalda", F + "back.png")], 600),
    row([("ANTES (clothes4) perfil", B + "side.png"), ("ANTES espalda 3/4", B + "back34.png"), ("DESPUES dedal de lado", C + "dedal_side.png"), ("dedal espalda 3/4", C + "dedal_back34.png"), ("correas en el hombro", C + "shoulder.png")], 420),
    row([("ANTES cuello", B + "neck.png"), ("DESPUES cuello", C + "neck.png"), ("cuello 3/4", C + "neck34.png"), ("mano derecha", C + "hand_r.png"), ("pantalon delante", C + "pants.png"), ("pantalon detras", C + "pants_back.png")], 420),
]
W = max(r.width for r in rows); H = sum(r.height for r in rows)
S = Image.new("RGB", (W, H), (12, 12, 14)); y = 0
for r in rows: S.paste(r, (0, y)); y += r.height
S.save(sys.argv[1]); print(S.size)
