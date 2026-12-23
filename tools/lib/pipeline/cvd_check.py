#!/usr/bin/env python
"""Comprobador de daltonismo (T-046, L-086): Machado 2009 (deut/prot/trit) + dE00 en todos los pares.

Uso: python tools/lib/pipeline/cvd_check.py <board.json> [--threshold 10] [--override 1=#hex ...] [--dim 8=0.7 ...]
Lee "number_colors" (ignora claves que empiezan por _). Lista pares por debajo del umbral en cada
vision (norm incluida). Sale con 1 si alguno falla. --override prueba un HEX sin editar el json.
--dim N=f multiplica la luz lineal del color N por f (emision atenuada, p. ej. 1,2/1,7 = 0,7);
el par se evalua con el color ya atenuado. Sin --dim se evalua sin atenuar.
"""
import argparse
import json
import math
import sys

M = {
    "deut": [[0.367322, 0.860646, -0.227968], [0.280085, 0.672501, 0.047413], [-0.011820, 0.042940, 0.968881]],
    "prot": [[0.152286, 1.052583, -0.204868], [0.114503, 0.786281, 0.099216], [-0.003882, -0.048116, 1.051998]],
    "trit": [[1.255528, -0.076749, -0.178779], [-0.078411, 0.930809, 0.147602], [0.004733, 0.691367, 0.303900]],
}
VISIONS = ["norm", "deut", "prot", "trit"]


def lin(c):
    c /= 255
    return ((c + 0.055) / 1.055) ** 2.4 if c > 0.04045 else c / 12.92


def lab(rgb):
    r, g, b = [min(1, max(0, x)) for x in rgb]
    X = 0.4124 * r + 0.3576 * g + 0.1805 * b
    Y = 0.2126 * r + 0.7152 * g + 0.0722 * b
    Z = 0.0193 * r + 0.1192 * g + 0.9505 * b
    f = lambda t: t ** (1 / 3) if t > 0.008856 else 7.787 * t + 16 / 116
    x, y, z = f(X / 0.95047), f(Y), f(Z / 1.08883)
    return 116 * y - 16, 500 * (x - y), 200 * (y - z)


def de00(a, b):
    L1, a1, b1 = a
    L2, a2, b2 = b
    C1 = math.hypot(a1, b1)
    C2 = math.hypot(a2, b2)
    Cb = (C1 + C2) / 2
    G = 0.5 * (1 - math.sqrt(Cb ** 7 / (Cb ** 7 + 25 ** 7)))
    a1p, a2p = a1 * (1 + G), a2 * (1 + G)
    C1p, C2p = math.hypot(a1p, b1), math.hypot(a2p, b2)
    h1 = math.degrees(math.atan2(b1, a1p)) % 360
    h2 = math.degrees(math.atan2(b2, a2p)) % 360
    dL = L2 - L1
    dC = C2p - C1p
    dh = h2 - h1
    if C1p * C2p == 0:
        dh = 0
    elif dh > 180:
        dh -= 360
    elif dh < -180:
        dh += 360
    dH = 2 * math.sqrt(C1p * C2p) * math.sin(math.radians(dh / 2))
    Lb = (L1 + L2) / 2
    Cbp = (C1p + C2p) / 2
    if C1p * C2p == 0:
        hb = h1 + h2
    elif abs(h1 - h2) <= 180:
        hb = (h1 + h2) / 2
    else:
        hb = (h1 + h2 + 360) / 2 if h1 + h2 < 360 else (h1 + h2 - 360) / 2
    T = (1 - 0.17 * math.cos(math.radians(hb - 30)) + 0.24 * math.cos(math.radians(2 * hb))
         + 0.32 * math.cos(math.radians(3 * hb + 6)) - 0.2 * math.cos(math.radians(4 * hb - 63)))
    SL = 1 + 0.015 * (Lb - 50) ** 2 / math.sqrt(20 + (Lb - 50) ** 2)
    SC = 1 + 0.045 * Cbp
    SH = 1 + 0.015 * Cbp * T
    dT = 30 * math.exp(-(((hb - 275) / 25) ** 2))
    RC = 2 * math.sqrt(Cbp ** 7 / (Cbp ** 7 + 25 ** 7))
    RT = -math.sin(math.radians(2 * dT)) * RC
    return math.sqrt((dL / SL) ** 2 + (dC / SC) ** 2 + (dH / SH) ** 2 + RT * (dC / SC) * (dH / SH))


def simulate(hexcol, vision, dim=1.0):
    h = hexcol.lstrip("#")
    rgb = [lin(int(h[i:i + 2], 16)) * dim for i in (0, 2, 4)]
    if vision != "norm":
        m = M[vision]
        rgb = [sum(m[r][c] * rgb[c] for c in range(3)) for r in range(3)]
    return lab(rgb)


def check(cols, threshold=10.0, dims=None):
    """Devuelve {vision: [(dE, a, b), ...]} ordenado, todos los pares."""
    dims = dims or {}
    out = {}
    for v in VISIONS:
        L = {k: simulate(h, v, dims.get(k, 1.0)) for k, h in cols.items()}
        ks = sorted(L)
        out[v] = sorted((de00(L[a], L[b]), a, b) for i, a in enumerate(ks) for b in ks[i + 1:])
    return out


def kv(items, conv=str):
    d = {}
    for it in items or []:
        k, _, val = it.partition("=")
        d[k] = conv(val)
    return d


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("board")
    ap.add_argument("--threshold", type=float, default=10.0)
    ap.add_argument("--override", action="append", metavar="N=#hex")
    ap.add_argument("--dim", action="append", metavar="N=factor")
    a = ap.parse_args()
    with open(a.board, encoding="utf-8") as f:
        cols = {k: v for k, v in json.load(f)["number_colors"].items() if not k.startswith("_")}
    cols.update(kv(a.override))
    dims = kv(a.dim, float)
    res = check(cols, a.threshold, dims)
    fails = 0
    for v in VISIONS:
        bad = [(d, x, y) for d, x, y in res[v] if d < a.threshold]
        fails += len(bad)
        print(f"{v}: min {res[v][0][0]:.1f} ({res[v][0][1]}-{res[v][0][2]}), bajo {a.threshold:g}: {len(bad)}")
        for d, x, y in bad:
            print(f"   {x}-{y}  dE00 {d:.1f}")
    print("OK" if not fails else f"FALLA: {fails} pares bajo {a.threshold:g}")
    return 1 if fails else 0


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    sys.exit(main())
