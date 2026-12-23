# T-630.5b: recorte del albedo/normal/orm de clothes_c en la zona UV del tajo para ver si es pintura.
import sys
from PIL import Image
N = 3072
x0, x1, y0, y1 = [float(v) for v in sys.argv[1:5]]
for suf in ("albedo", "normal", "orm"):
    im = Image.open(f"./art/source/2d/textures/tiny_human_v3b_clothes_c_{suf}.png").convert("RGB")
    # UV v hacia arriba: fila = (1-v)*N
    box = (int(x0 * N), int((1 - y1) * N), int(x1 * N), int((1 - y0) * N))
    c = im.crop(box); c = c.resize((c.width * 3, c.height * 3), Image.LANCZOS); c.save(f"C:/Users/usuario/humano_lab/t5b/crop_{suf}.png"); print(suf, box, c.size)
