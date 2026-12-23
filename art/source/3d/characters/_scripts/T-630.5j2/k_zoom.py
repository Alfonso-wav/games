# recorte ampliado: python -I k_zoom.py <in.png> <out.png> x0 y0 w h factor
import sys
from PIL import Image
i, o = sys.argv[1:3]; x0, y0, w, h, f = map(int, sys.argv[3:8])
Image.open(i).convert("RGB").crop((x0, y0, x0 + w, y0 + h)).resize((w * f, h * f), Image.LANCZOS).save(o)
