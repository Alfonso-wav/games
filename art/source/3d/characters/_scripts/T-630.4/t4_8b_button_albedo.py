# T-630.4 fase 8b (python del sistema): oscurece y ensucia el boton de hueso en clothes_b_albedo usando una mascara con sus triangulos UV.
import numpy as np, shutil, os
from PIL import Image, ImageDraw, ImageFilter
z = np.load("C:/Users/usuario/humano_lab/t4/t4_tris.npz", allow_pickle=True); names = [str(n) for n in z['names']]
P = "./art/source/2d/textures/tiny_human_v2_clothes_b_albedo.png"; B = "C:/Users/usuario/humano_lab/t4/clothes_b_albedo_orig.png"
if not os.path.exists(B): shutil.copy(P, B)
im = Image.open(B).convert("RGB"); T = im.size[0]; m = Image.new("L", im.size, 0); d = ImageDraw.Draw(m)
for t in np.where((z['A'] == 1) & (z['I'] == names.index('outfit_button')))[0]:
    d.polygon([(float(u * T), float((1 - v) * T)) for u, v in z['U'][t]], fill=255)
m = np.array(m.filter(ImageFilter.MaxFilter(3))).astype(np.float32)[..., None] / 255
a = np.array(im).astype(np.float32); rng = np.random.default_rng(7)
n = np.array(Image.fromarray((rng.random((T // 8, T // 8)) * 255).astype(np.uint8)).resize((T, T), Image.BICUBIC)).astype(np.float32)[..., None] / 255
tgt = a * 0.62 * (0.8 + 0.4 * n) * np.array([1.0, 0.94, 0.84], np.float32)
out = a * (1 - m) + tgt * m
Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save(P); print("boton px", int((m > 0.5).sum()), "media antes", a[m[..., 0] > 0.5].mean(0).round(0), "despues", out[m[..., 0] > 0.5].mean(0).round(0))
