"""Histograma del canal alfa. python -I alpha_hist.py png"""
import sys, numpy as np
from PIL import Image
a = np.asarray(Image.open(sys.argv[1]).convert("RGBA"))[..., 3]
n = a.size
for lo, hi in [(0, 1), (1, 64), (64, 128), (128, 192), (192, 255), (255, 256)]:
    print(f"alpha {lo}-{hi-1}: {100*np.count_nonzero((a>=lo)&(a<hi))/n:.1f}%")
