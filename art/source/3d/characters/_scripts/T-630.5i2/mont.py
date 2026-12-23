# montaje rapido: python -I mont.py salida.png ancho_celda ruta1 ruta2 ...   (etiqueta = ruta)
import sys
from PIL import Image, ImageDraw
out, cw = sys.argv[1], int(sys.argv[2]); ps = sys.argv[3:]
ims = [Image.open(p).convert('RGB') for p in ps]; ch = int(ims[0].height * cw / ims[0].width)
S = Image.new('RGB', (cw * len(ims), ch)); d = ImageDraw.Draw(S)
for i, (p, im) in enumerate(zip(ps, ims)): S.paste(im.resize((cw, ch), Image.LANCZOS), (i * cw, 0)); d.text((i * cw + 6, 6), p.split('humano_lab/')[-1], fill=(255, 255, 255))
S.save(out)
