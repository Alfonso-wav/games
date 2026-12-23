"""Media sRGB de las texturas. python -I stats.py <dir_tex> nombre..."""
import sys
import numpy as np
from PIL import Image

for n in sys.argv[2:]:
    a = np.asarray(Image.open(f"{sys.argv[1]}/{n}.jpg").convert("RGB"), dtype=np.float32)
    m = a.reshape(-1, 3).mean(0)
    print(n, [round(float(v)) for v in m], "hex #%02X%02X%02X" % tuple(int(round(v)) for v in m))
