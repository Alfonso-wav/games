# T-628.2b: hoja de contacto etiquetada. Uso: python -I hoja_tento.py <carpeta_stills> <salida.png>
import sys, os
from PIL import Image, ImageDraw
src, dst = sys.argv[1], sys.argv[2]
cells = [("r_fur8","Raster 8 capas"),("r_fur16","Raster 16"),("r_fur32","Raster 32"),("r_fur64","Raster 64"),
         ("p_fur8","PT 4spp 8 capas"),("p_fur16","PT 16"),("p_fur32","PT 32"),("p_fur64","PT 64"),
         ("r_nofur","Raster SIN pelo"),("p_nofur","PT SIN pelo")]
W, H, L = 640, 360, 26
cols = 4; rows = (len(cells)+cols-1)//cols
sheet = Image.new("RGB", (cols*W, rows*(H+L)), (12,12,14))
d = ImageDraw.Draw(sheet)
for i,(k,t) in enumerate(cells):
    x, y = (i%cols)*W, (i//cols)*(H+L)
    p = os.path.join(src, k+".png")
    if os.path.exists(p):
        sheet.paste(Image.open(p).convert("RGB").resize((W,H), Image.LANCZOS), (x, y+L))
    d.text((x+8, y+7), t + ("" if os.path.exists(p) else " (falta)"), fill=(235,225,200))
sheet.save(dst)
