"""Error del JPEG embebido frente al PNG fuente. python -I jpg_vs_png.py jpg png"""
import sys, numpy as np
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
a = np.asarray(Image.open(sys.argv[1]).convert("RGB")).astype(np.int16)
b = np.asarray(Image.open(sys.argv[2]).convert("RGB")).astype(np.int16)
print("shape", a.shape, b.shape)
e = np.abs(a - b)
for c, n in enumerate("RGB"):
    print(n, "mean", round(float(e[..., c].mean()), 2), "p99", int(np.percentile(e[..., c], 99)), "max", int(e[..., c].max()), "src mean", round(float(b[..., c].mean()), 1))
