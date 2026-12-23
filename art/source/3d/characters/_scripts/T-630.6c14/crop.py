# T-630.6c14 crop: junta recortes de imagenes en una tira. python -I crop.py <salida> <escala> <img:x0:y0:x1:y1> ...   (separador '|')
import sys
from PIL import Image
o, k = sys.argv[1], float(sys.argv[2]); L = []
for s in sys.argv[3:]:
    f, x0, y0, x1, y1 = s.split('|'); im = Image.open(f).convert('RGB').crop((int(x0), int(y0), int(x1), int(y1))); L.append(im.resize((int(im.width * k), int(im.height * k)), Image.LANCZOS))
W = Image.new('RGB', (sum(i.width for i in L) + 8 * (len(L) - 1), max(i.height for i in L)), (255, 0, 255)); x = 0
for i in L: W.paste(i, (x, 0)); x += i.width + 8
W.save(o); print(W.size)
