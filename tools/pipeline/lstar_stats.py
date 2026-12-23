"""T-624.1: p5/p50/p95/p99.5 de L* y % de pixeles con L*<12 de uno o mas PNG (solo lectura). python tools/pipeline/lstar_stats.py a.png [b.png ...]"""
import sys
import numpy as np
from PIL import Image

def lstar(path):
    a = np.asarray(Image.open(path).convert("RGB"), dtype=np.float64) / 255.0
    lin = np.where(a <= 0.04045, a / 12.92, ((a + 0.055) / 1.055) ** 2.4)
    y = 0.2126 * lin[..., 0] + 0.7152 * lin[..., 1] + 0.0722 * lin[..., 2]
    return np.where(y > 216 / 24389, 116 * np.cbrt(y) - 16, y * 24389 / 27)

for p in sys.argv[1:]:
    L = lstar(p)
    print("%s p5=%.1f p50=%.1f p95=%.1f p99.5=%.1f pct<12=%.1f%%" % (p.split("/")[-1], *np.percentile(L, [5, 50, 95, 99.5]), 100 * (L < 12).mean()))
