# python -I crop.py entrada salida x0 y0 x1 y1 [escala]
import sys
from PIL import Image
a = sys.argv; im = Image.open(a[1]).convert('RGB'); c = im.crop(tuple(map(int, a[3:7]))); s = float(a[7]) if len(a) > 7 else 1
c = c.resize((int(c.width * s), int(c.height * s)), Image.NEAREST); c.save(a[2]); print(im.size, c.size)
