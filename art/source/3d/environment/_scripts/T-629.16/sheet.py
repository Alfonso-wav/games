"""Monta la hoja 3x2. python -I sheet.py <dir_renders> <salida.png>"""
import sys
from PIL import Image, ImageDraw

d, out = sys.argv[1], sys.argv[2]
cells = [("breach_close", "1 rotura, cerca"), ("breach_juego", "2 rotura, camara de juego"),
         ("breach_dark", "3 rotura, solo luz del casco"), ("mouth_close", "4 boca, cerca"),
         ("mouth_dark", "5 boca, luz del casco"), ("closed_vs_suelo", "6 tapa cerrada junto al suelo")]
ims = [Image.open(f"{d}/{n}.png").convert("RGB") for n, _ in cells]
w, h = ims[0].size
sheet = Image.new("RGB", (w * 3, h * 2))
dr = ImageDraw.Draw(sheet)
for i, (im, (_, t)) in enumerate(zip(ims, cells)):
    x, y = (i % 3) * w, (i // 3) * h
    sheet.paste(im, (x, y))
    dr.text((x + 8, y + 6), t, fill=(255, 255, 255))
sheet.save(out)
print(sheet.size)
