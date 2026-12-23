"""T-027 v4, cambio 3: oscuridad del pie de losas y bordillo. Perfil de L* a lo largo de lineas que cruzan
tapada->abierta (y=455) y bordillo->tablero. Imprime min en la franja de 2-4 px fuera de la junta y la losa abierta vecina.
    python tools/lib/pipeline/measure_foot.py <02_board_full.png>"""
import os
import sys

from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from colorprobe import lab

im = Image.open(sys.argv[1]).convert("RGB")
L = lambda x, y: lab(im.getpixel((x, y)))[0]
# perfiles horizontales: (nombre, y, x0, x1) cruzando de losa tapada a abierta, y de abierta a bordillo
for name, y, x0, x1 in (("tapada->abierta", 455, 900, 960), ("curb derecha->tablero", 300, 1040, 1120)):
    p = [round(L(x, y)) for x in range(x0, x1)]
    i = p.index(min(p))
    print(name, "minimo", min(p), "en x", x0 + i, "| perfil", p[max(0, i - 8):i + 14])
