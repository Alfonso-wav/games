# T-630.6c3: montaje de paneles PNG en rejilla (Pillow, Python del sistema).
# python -I montage.py <salida.png> <columnas> <panel1.png> <panel2.png> ...
import sys
from PIL import Image
out, cols, files = sys.argv[1], int(sys.argv[2]), sys.argv[3:]
ims = [Image.open(f).convert('RGB') for f in files]
w, h = ims[0].size; rows = (len(ims) + cols - 1) // cols
sh = Image.new('RGB', (w * cols, h * rows))
for i, im in enumerate(ims): sh.paste(im, ((i % cols) * w, (i // cols) * h))
sh.save(out); print("ok", out, sh.size)
