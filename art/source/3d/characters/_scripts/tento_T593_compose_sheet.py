"""T-593: compone la hoja de contacto del clip settle a partir de los paneles de `tento_T593_settle.py --sheet` y de
rows.json de `--measure` (ambos en TMP). Uso: python tento_T593_compose_sheet.py
Paneles laterales (ortografica, 466,7 px/m, z=0,6 en y=280): linea cian = altura del pecho en idle; roja = pecho en ese frame."""
import json
from PIL import Image, ImageDraw
TMP = "C:/Users/usuario/AppData/Local/Temp/t593"
OUT = "./art/source/3d/_previews/T-593_settle_contact.png"
rows = json.load(open(TMP + "/rows.json"))
PXM, CZ, CHEST0 = 466.7, 0.6, 0.846
W = 420; S = W / 560.0
frames = [(0, "f0 idle (ref)"), (2, "f2 pico pierna sana"), (4, "f4 pico pierna mala"), (5, "f5 rebote")]
sheet = Image.new("RGB", (W * 4, W * 2 + 260), (14, 14, 18))
d = ImageDraw.Draw(sheet)
for i, (f, lab) in enumerate(frames):
    side = Image.open(f"{TMP}/side_f{f}.png").convert("RGB").resize((W, W))
    dz = rows[f]["chest_dz_cm"]
    dd = ImageDraw.Draw(side)
    y0 = (280 - (CHEST0 - CZ) * PXM) * S; y1 = (280 - (CHEST0 + dz / 100.0 - CZ) * PXM) * S
    dd.line([(0, y0), (W, y0)], fill=(0, 200, 220), width=1)
    dd.line([(0, y1), (W, y1)], fill=(230, 60, 50), width=1)
    sheet.paste(side, (i * W, 0))
    d.text((i * W + 6, 6), f"lateral {lab}  pecho {dz:+.2f} cm", fill=(235, 235, 235))
    fr = Image.open(f"{TMP}/front_f{f}.png").convert("RGB").resize((W, W))
    sheet.paste(fr, (i * W, W))
    d.text((i * W + 6, W + 6), f"3/4 {lab}", fill=(235, 235, 235))
# panel de curvas
y_top = W * 2; H = 260; x0 = 60; x1 = W * 4 - 30
d.text((6, y_top + 4), "settle: 30 fps, f0..f6 = 0,20 s. Pecho / cadera (cm) por frame. Pies, mano y vara clavados <0,01 mm. Raiz 0 m.", fill=(235, 235, 235))
vmin, vmax = -2.2, 0.6
def X(f): return x0 + (x1 - x0) * f / 6.0
def Y(v): return y_top + 30 + (H - 50) * (vmax - v) / (vmax - vmin)
d.line([(x0, Y(0)), (x1, Y(0))], fill=(90, 90, 100))
for v in (-1, -2): d.line([(x0, Y(v)), (x1, Y(v))], fill=(40, 40, 50)); d.text((8, Y(v) - 6), f"{v} cm", fill=(160, 160, 170))
d.text((8, Y(0) - 6), "0", fill=(160, 160, 170))
d.rectangle([x0, Y(-1.0), x1, Y(-2.0)], outline=(70, 110, 70))
d.text((x1 - 170, Y(-2.0) + 2), "banda objetivo 1-2 cm", fill=(110, 170, 110))
for key, col, name in (("chest_dz_cm", (230, 60, 50), "pecho"), ("hips_dz_cm", (230, 180, 60), "cadera")):
    pts = [(X(r["f"]), Y(r[key])) for r in rows]
    d.line(pts, fill=col, width=2)
    for px, py in pts: d.ellipse([px - 3, py - 3, px + 3, py + 3], fill=col)
    d.text((x1 - 60, pts[-1][1] - 14 if key == "chest_dz_cm" else pts[-1][1] + 4), name, fill=col)
for f in range(7): d.text((X(f) - 6, y_top + H - 14), f"f{f}", fill=(160, 160, 170))
sheet.save(OUT); print("OK", OUT, sheet.size)
