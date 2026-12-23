# T-630.5k: tira de contacto simple con PIL. Uso: python -I kc_contact.py <salida.png> <img1> <img2> ...
import sys
from PIL import Image
ims = [Image.open(p).convert("RGB") for p in sys.argv[2:]]
h = max(i.size[1] for i in ims); W = sum(i.size[0] for i in ims)
s = Image.new("RGB", (W, h)); x = 0
for i in ims: s.paste(i, (x, 0)); x += i.size[0]
s.save(sys.argv[1]); print(s.size)
