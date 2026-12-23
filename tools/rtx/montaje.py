"""Monta 'antes' y 'despues' en una imagen rotulada. Uso: python -I montaje.py off.png on.png salida.png"""
import sys
from PIL import Image, ImageDraw, ImageFont
a, b, o = (Image.open(sys.argv[1]).convert("RGB"), Image.open(sys.argv[2]).convert("RGB"), sys.argv[3])
w, h = a.size; s = 0.5
a = a.resize((int(w*s), int(h*s))); b = b.resize((int(w*s), int(h*s)))
W, H = a.width*2, a.height+50
im = Image.new("RGB", (W, H), (10, 10, 10)); d = ImageDraw.Draw(im)
try: f = ImageFont.truetype("arial.ttf", 28)
except Exception: f = ImageFont.load_default()
im.paste(a, (0, 50)); im.paste(b, (a.width, 50))
d.text((20, 10), "PATH TRACING OFF (raster Forward+)", fill=(230, 230, 230), font=f)
d.text((a.width+20, 10), "PATH TRACING ON (3 rebotes, DLSS-RR)", fill=(255, 190, 90), font=f)
im.save(o)
