"""Montage de imagenes: python -I montage.py out.png size a.png b.png ..."""
import sys
from PIL import Image
out, s = sys.argv[1], int(sys.argv[2])
ims = [Image.open(p).convert("RGB").resize((s, s)) for p in sys.argv[3:]]
W = Image.new("RGB", (s * len(ims), s))
for i, im in enumerate(ims):
    W.paste(im, (i * s, 0))
W.save(out)
