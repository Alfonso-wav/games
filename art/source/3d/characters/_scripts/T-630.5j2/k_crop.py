# recorta la zona de la quemadura de la textura: python -I k_crop.py <dir texturas> <prefijo> <salida.png> [x0 y0 w h]
import sys, numpy as np
from PIL import Image
T, pre, out = sys.argv[1:4]
a = np.asarray(Image.open(f"{T}/{pre}_albedo.png").convert("RGB")).astype(int)
if len(sys.argv) > 4: x0, y0, w, h = map(int, sys.argv[4:8])
else:
    m = (abs(a[..., 0] - 179) < 14) & (abs(a[..., 1] - 154) < 14) & (abs(a[..., 2] - 140) < 14); ys, xs = np.where(m)
    print("mask px", m.sum(), "bbox x", xs.min(), xs.max(), "y", ys.min(), ys.max(), "percentiles x", np.percentile(xs, [5, 50, 95]), "y", np.percentile(ys, [5, 50, 95]))
    x0, y0, w, h = int(np.median(xs)) - 256, int(np.median(ys)) - 256, 512, 512
n = Image.open(f"{T}/{pre}_normal.png").convert("RGB")
A = Image.open(f"{T}/{pre}_albedo.png").convert("RGB")
s = Image.new("RGB", (w * 2, h)); s.paste(A.crop((x0, y0, x0 + w, y0 + h)), (0, 0)); s.paste(n.crop((x0, y0, x0 + w, y0 + h)), (w, 0)); s.save(out); print(x0, y0, w, h)
