import sys, numpy as np
from PIL import Image
def s2l(x): return np.where(x <= 0.04045, x / 12.92, ((x + 0.055) / 1.055) ** 2.4)
for p in sys.argv[1:]:
    a = np.asarray(Image.open(p).convert("RGB")) / 255.0
    print(p.split("/")[-1], "sRGB", a.reshape(-1,3).mean(0).round(3), "lin", s2l(a).reshape(-1,3).mean(0).round(4), "luma std", a.mean(2).std().round(3))
