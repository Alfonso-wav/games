"""Hoja 3x2 + fila extra antes/despues. python -I sheet14c.py <dir_renders> <dir_renders_antes> <salida.png>"""
import sys
from PIL import Image, ImageDraw

d, db, out = sys.argv[1], sys.argv[2], sys.argv[3]
cells = [(d, "breach_close", "1 rotura, cerca"), (d, "breach_juego", "2 rotura, camara de juego"),
         (d, "breach_dark", "3 rotura, solo luz del casco"), (d, "mouth_close", "4 boca, cerca"),
         (d, "mouth_dark", "5 boca, luz del casco"), (d, "closed_vs_suelo", "6 tapa cerrada junto al suelo"),
         (db, "breach_close", "ANTES (T-629.16), cerca"), (db, "breach_juego", "ANTES, camara de juego"),
         (db, "breach_dark", "ANTES, luz del casco")]
ims = [Image.open(f"{p}/{n}.png").convert("RGB") for p, n, _ in cells]
w, h = ims[0].size
sheet = Image.new("RGB", (w * 3, h * 3))
dr = ImageDraw.Draw(sheet)
for i, (im, (_, _, t)) in enumerate(zip(ims, cells)):
    x, y = (i % 3) * w, (i // 3) * h
    sheet.paste(im, (x, y))
    dr.text((x + 8, y + 6), t, fill=(255, 255, 255))
sheet.save(out)
print(sheet.size)
