# T-070 — etiqueta limpia (sin envejecer) de la lata. Python del sistema + PIL.
# Tira 1930x488: x 0..1450 va al cuerpo, 1450..1930 a la solapa despegada.
# Marca y texto inventados.
from PIL import Image, ImageDraw, ImageFont
import os
ROOT = r"."
OUT = os.path.join(ROOT, "art/source/2d/textures/can_peach_label_base.png")
W, H = 1930, 488
F = "C:/Windows/Fonts/"
img = Image.new("RGB", (W, H), (232, 205, 140))
d = ImageDraw.Draw(img)

def font(n, s): return ImageFont.truetype(F + n, s)
def fit(text, fn, target):
    s = 20
    while font(fn, s + 2).getlength(text) < target: s += 2
    return font(fn, s)
def center(text, f, cx, y, fill):
    w = f.getlength(text); d.text((cx - w / 2, y), text, font=f, fill=fill)

RED = (150, 38, 28); DARK = (70, 28, 22); GOLD = (196, 150, 52)
# bandas
d.rectangle([0, 0, W, 52], fill=RED); d.rectangle([0, H - 52, W, H], fill=RED)
d.rectangle([0, 52, W, 58], fill=GOLD); d.rectangle([0, H - 58, W, H - 52], fill=GOLD)
for x in range(0, W, 46):  # festón de la banda
    d.ellipse([x, 36, x + 30, 66], fill=RED)
    d.ellipse([x, H - 66, x + 30, H - 36], fill=RED)

# melocotón entero + mitad
def peach(cx, cy, r):
    for k in range(60):
        t = k / 59
        c = (int(208 + 40 * t), int(80 + 100 * t), int(40 + 56 * t))
        rr = r * (1 - 0.8 * t)
        ox, oy = -0.25 * r * t, -0.25 * r * t
        d.ellipse([cx + ox - rr, cy + oy - rr * 0.94, cx + ox + rr, cy + oy + rr * 0.94], fill=c)
    d.arc([cx - r * 0.7, cy - r * 0.9, cx + r * 0.5, cy + r * 0.9], 250, 120, fill=(150, 50, 28), width=4)
    d.polygon([(cx + 5, cy - r * 0.92), (cx + r * 0.9, cy - r * 1.25), (cx + r * 0.7, cy - r * 0.8), (cx + 12, cy - r * 0.88)], fill=(70, 96, 38))
    d.line([(cx + 5, cy - r * 0.92), (cx + r * 0.75, cy - r * 1.05)], fill=(40, 60, 24), width=3)
peach(655, 235, 118)
cx, cy = 810, 300
d.ellipse([cx - 76, cy - 70, cx + 76, cy + 70], fill=(226, 120, 52))
d.ellipse([cx - 62, cy - 56, cx + 62, cy + 56], fill=(246, 190, 96))
d.ellipse([cx - 22, cy - 28, cx + 22, cy + 28], fill=(116, 66, 40))

# título
t1 = fit("MELOCOTÓN", "georgiab.ttf", 540)
center("MELOCOTÓN", t1, 1150, 92, RED)
t2 = fit("EN ALMÍBAR", "georgiaz.ttf", 420)
center("EN ALMÍBAR", t2, 1150, 218, DARK)
d.rectangle([900, 316, 1400, 321], fill=GOLD)
center("PESO NETO  1 KG", font("arialbd.ttf", 36), 1150, 336, DARK)
center("CALIDAD EXTRA · PELADO Y SIN HUESO", font("arial.ttf", 22), 1150, 388, DARK)

# marca (inventada)
center("CONSERVAS", font("georgiab.ttf", 36), 270, 100, DARK)
center("LA PEÑA", fit("LA PEÑA", "georgiab.ttf", 300), 270, 146, RED)
center("ROTA", fit("ROTA", "georgiab.ttf", 190), 270, 236, RED)
center("fundada en 1952", font("georgiai.ttf", 26), 270, 338, DARK)
for i, line in enumerate(["INGREDIENTES: MELOCOTÓN, AGUA,", "AZÚCAR, ACIDULANTE (E-330).", "CONSÉRVESE EN LUGAR FRESCO.", "LOTE 07 C/94   CONS. PREF. 2031"]):
    d.text((90, 380 + i * 14), line, font=font("arial.ttf", 11), fill=DARK)

# solapa: 1 KG grande
center("1 KG", fit("1 KG", "impact.ttf", 330), 1690, 120, RED)
center("PESO NETO", font("arialbd.ttf", 34), 1690, 70 + 0, DARK) if False else None
center("EN SU JUGO DE ALMÍBAR", font("arialbd.ttf", 26), 1690, 330, DARK)
d.ellipse([1560, 360, 1820, 424], outline=RED, width=5)
center("LA PEÑA ROTA", font("georgiab.ttf", 30), 1690, 374, RED)
img.save(OUT)
print("ok", OUT, img.size)
