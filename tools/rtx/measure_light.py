"""Mide si Tento se separa del fondo en los fotogramas de stills= (T-628.5).

uso: python tools/rtx/measure_light.py <carpeta_buena> <carpeta_mask>
La carpeta_mask se graba con los mismos stills= y mask=1 (Tento magenta emisivo, sale blanco quemado).
Mascara = mayor mancha quemada del render mask que no lo esta en el bueno. Tento = mascara erosionada 3 px;
fondo inmediato = anillo de 6 a 40 px. Luminancia = 0.2126R+0.7152G+0.0722B sobre el PNG tal cual (0-255).
borde = % del contorno (trozos de 24 px) con |dL*| >= 12 entre 4-12 px dentro y 6-14 px fuera. neg = % de cuadro con L* < 3.
"""
import glob
import os
import sys

import numpy as np
from PIL import Image
from scipy import ndimage as nd

FPS = 30


def lum(path):
    return np.asarray(Image.open(path).convert("RGB")).astype(float) @ [0.2126, 0.7152, 0.0722]


def lstar(y):
    c = y / 255.0
    lin = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    return np.where(lin > 0.008856, 116 * np.cbrt(lin) - 16, 903.3 * lin)


def main(good, mask_dir):
    print("seg    tento  fondo  borde%  neg%  quemado%  cuadro  area_px")
    for path in sorted(glob.glob(os.path.join(good, "0*.png"))):
        name = os.path.basename(path)
        y = lum(path)
        head = "%5.2f" % (int(name[:8]) / FPS)
        tail = "%5.1f  %6.2f   %6.1f" % ((lstar(y) < 3).mean() * 100, (y > 250).mean() * 100, y.mean())
        mp = os.path.join(mask_dir, name)
        hot = (lum(mp) > 235) & (y < 235) if os.path.exists(mp) else np.zeros(y.shape, bool)
        lab, n = nd.label(nd.binary_closing(hot, iterations=2))
        if n == 0 or nd.sum(hot, lab, range(1, n + 1)).max() < 200:
            print(head, "   sin Tento en cuadro   ", tail)
            continue
        sizes = nd.sum(hot, lab, range(1, n + 1))
        m = lab == 1 + int(np.argmax(sizes))
        d_out, d_in = nd.distance_transform_edt(~m), nd.distance_transform_edt(m)
        body = d_in > 3 if (d_in > 3).any() else m
        ring = (d_out >= 6) & (d_out <= 40)
        ls = lstar(y)
        ok = tot = 0
        ys, xs = np.nonzero((d_out > 0) & (d_out <= 1))
        for cy, cx in {(a // 24, b // 24) for a, b in zip(ys, xs)}:
            sl = np.s_[max(cy * 24 - 8, 0):cy * 24 + 32, max(cx * 24 - 8, 0):cx * 24 + 32]
            i, o = (d_in[sl] >= 4) & (d_in[sl] <= 12), (d_out[sl] >= 6) & (d_out[sl] <= 14)
            if i.sum() > 20 and o.sum() > 20:
                tot += 1
                ok += abs(ls[sl][i].mean() - ls[sl][o].mean()) >= 12
        print(head, " %5.1f  %5.1f  %5.0f " % (y[body].mean(), y[ring].mean(), 100 * ok / max(tot, 1)), tail, " %d" % m.sum())


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
