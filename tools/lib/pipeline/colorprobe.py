"""Medidas de color sobre capturas (T-027, guia 6.3.5 / 6.3.9). Solo Pillow, sin numpy.

    from colorprobe import probe, lab, de2000, wcag, hex2rgb
    probe("img.png", 640, 300)          # mediana 9x9 -> (r,g,b)
    python tools/lib/pipeline/colorprobe.py img.png x y [x y ...]   # imprime RGB, Lab, LCh
"""
import math
import sys

from PIL import Image


def hex2rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def probe(path_or_img, x, y, size=9):
    im = Image.open(path_or_img).convert("RGB") if isinstance(path_or_img, str) else path_or_img
    h = size // 2
    px = [im.getpixel((min(max(x + dx, 0), im.width - 1), min(max(y + dy, 0), im.height - 1)))
          for dy in range(-h, h + 1) for dx in range(-h, h + 1)]
    return tuple(sorted(p[c] for p in px)[len(px) // 2] for c in range(3))


def _lin(c):
    c /= 255.0
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def lab(rgb):
    r, g, b = (_lin(c) for c in rgb)
    X = (0.4124564 * r + 0.3575761 * g + 0.1804375 * b) / 0.95047
    Y = 0.2126729 * r + 0.7151522 * g + 0.0721750 * b
    Z = (0.0193339 * r + 0.1191920 * g + 0.9503041 * b) / 1.08883

    def f(t):
        return t ** (1 / 3) if t > 216 / 24389 else (24389 / 27 * t + 16) / 116
    fx, fy, fz = f(X), f(Y), f(Z)
    return (116 * fy - 16, 500 * (fx - fy), 200 * (fy - fz))


def lch(rgb):
    L, a, b = lab(rgb)
    return (L, math.hypot(a, b), math.degrees(math.atan2(b, a)) % 360)


def lum(rgb):
    r, g, b = (_lin(c) for c in rgb)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def wcag(rgb1, rgb2):
    a, b = lum(rgb1), lum(rgb2)
    if a < b:
        a, b = b, a
    return (a + 0.05) / (b + 0.05)


def de2000(l1, l2):
    L1, a1, b1 = l1
    L2, a2, b2 = l2
    C1, C2 = math.hypot(a1, b1), math.hypot(a2, b2)
    Cm = (C1 + C2) / 2
    G = 0.5 * (1 - math.sqrt(Cm ** 7 / (Cm ** 7 + 25 ** 7)))
    a1p, a2p = (1 + G) * a1, (1 + G) * a2
    C1p, C2p = math.hypot(a1p, b1), math.hypot(a2p, b2)
    h1p = math.degrees(math.atan2(b1, a1p)) % 360
    h2p = math.degrees(math.atan2(b2, a2p)) % 360
    dLp, dCp = L2 - L1, C2p - C1p
    if C1p * C2p == 0:
        dhp = 0
    else:
        dhp = h2p - h1p
        if dhp > 180:
            dhp -= 360
        elif dhp < -180:
            dhp += 360
    dHp = 2 * math.sqrt(C1p * C2p) * math.sin(math.radians(dhp / 2))
    Lpm, Cpm = (L1 + L2) / 2, (C1p + C2p) / 2
    if C1p * C2p == 0:
        hpm = h1p + h2p
    elif abs(h1p - h2p) <= 180:
        hpm = (h1p + h2p) / 2
    else:
        hpm = (h1p + h2p + 360) / 2 if h1p + h2p < 360 else (h1p + h2p - 360) / 2
    T = (1 - 0.17 * math.cos(math.radians(hpm - 30)) + 0.24 * math.cos(math.radians(2 * hpm))
         + 0.32 * math.cos(math.radians(3 * hpm + 6)) - 0.20 * math.cos(math.radians(4 * hpm - 63)))
    dth = 30 * math.exp(-(((hpm - 275) / 25) ** 2))
    Rc = 2 * math.sqrt(Cpm ** 7 / (Cpm ** 7 + 25 ** 7))
    Sl = 1 + 0.015 * (Lpm - 50) ** 2 / math.sqrt(20 + (Lpm - 50) ** 2)
    Sc, Sh = 1 + 0.045 * Cpm, 1 + 0.015 * Cpm * T
    Rt = -math.sin(math.radians(2 * dth)) * Rc
    return math.sqrt((dLp / Sl) ** 2 + (dCp / Sc) ** 2 + (dHp / Sh) ** 2 + Rt * (dCp / Sc) * (dHp / Sh))


if __name__ == "__main__":
    img = Image.open(sys.argv[1]).convert("RGB")
    nums = list(map(int, sys.argv[2:]))
    for x, y in zip(nums[0::2], nums[1::2]):
        p = probe(img, x, y)
        L, C, h = lch(p)
        print(f"({x},{y}) rgb={p} #{p[0]:02X}{p[1]:02X}{p[2]:02X} L={L:.1f} C={C:.1f} h={h:.0f}")
