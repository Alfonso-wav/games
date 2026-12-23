# T-630.6c19 x19: recortes 1:1 de los albedo para buscar escalones cuadrados. Salida: una imagen con 4 recortes de 384 px (C, C, B, B).
import sys
import numpy as np
from PIL import Image
D = "./art/source/3d/characters/textures/T-630.6c19/"; OUT = "C:/Users/usuario/AppData/Local/Temp/c19/crops.png"
C = Image.open(D + "c19_metal_equipo_albedo.png").convert("RGB"); B = Image.open(D + "c19_tela_cuero_albedo.png").convert("RGB")
def densest(im, s=384):
    a = np.asarray(im).astype(np.float32).sum(-1) > 30; best = (0, 0, 0)
    for y in range(0, 2048 - s, 128):
        for x in range(0, 2048 - s, 128):
            v = a[y:y + s, x:x + s].mean()
            if v > best[0]: best = (v, x, y)
    return best
import os
os.makedirs(os.path.dirname(OUT), exist_ok=True); S = 384; canvas = Image.new("RGB", (S * 4, S))
pos = []
for im in (C, B):
    a = np.asarray(im).astype(np.float32).sum(-1) > 30; scored = []
    for y in range(0, 2048 - S, 128):
        for x in range(0, 2048 - S, 128): scored.append((a[y:y + S, x:x + S].mean(), x, y))
    scored.sort(reverse=True); pos.append(scored[:2])
for i, (im, ps) in enumerate(((C, pos[0]), (B, pos[1]))):
    for j, (v, x, y) in enumerate(ps):
        canvas.paste(im.crop((x, y, x + S, y + S)), ((i * 2 + j) * S, 0)); print("[X]", "CB"[i], x, y, round(float(v), 2))
canvas.save(OUT); print("[X] guardado", OUT)
