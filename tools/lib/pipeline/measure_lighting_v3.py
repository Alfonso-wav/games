"""Mide F1, F2, R1, R2, R3, R5, R7, R10 de la guia v1.8 §6.3.9 sobre una carpeta de capturas T-027 (1280x720).
    python tools/lib/pipeline/measure_lighting_v3.py <carpeta> [prefijo] [gain_grid.png]
    (o:  python tools/lib/pipeline/measure_lighting.py <carpeta> <prefijo> v3 [gain_grid.png])
CIELAB, mediana 9x9. Coordenadas de sonda fijas del escenario shots/t023_minesweeper3d.gd.
F1: trazo = mediana del 12 % mas oscuro de una ventana alrededor del numero; halo = percentil 95 de la
ventana. Los 8 colores salen de gain_grid.png (una fila, parches planos unshaded, mismo Environment)."""
import math
import os
import sys

from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from colorprobe import de2000, hex2rgb, lab, lch, lum, probe, wcag

NUM_HEX = ["1F5FD0", "00695C", "C93C20", "4B2A8A", "6E3A00", "9C2F8F", "1E1E1E", "7D7D7D"]
# (valor, x, y) de los numeros de 02_board_full (semilla 11, camara de juego)
NUMS_02 = [(1, 698, 397), (1, 550, 535), (1, 465, 683), (1, 925, 628), (1, 1010, 590), (1, 852, 345), (1, 778, 370),
           (2, 738, 472), (2, 780, 562), (2, 902, 415), (2, 958, 495), (2, 828, 665), (2, 445, 575), (2, 524, 450),
           (2, 504, 375), (2, 484, 313)]
OPEN_LIT, LID_LIT, SHADOW = (780, 330), (300, 460), (697, 293)


def num_colors(im, x, y):
    s = 10 if y > 380 else 6
    px = [im.getpixel((xx, yy)) for yy in range(y - s, y + s + 1) for xx in range(x - s, x + s + 1)]
    px.sort(key=lambda p: lab(p)[0])
    n = max(3, len(px) * 12 // 100)
    dark = [sorted(p[c] for p in px[:n])[n // 2] for c in range(3)]
    hi = px[int(len(px) * 0.95)]
    return tuple(dark), hi


def pct(vals, q):
    v = sorted(vals)
    return v[min(len(v) - 1, int(q * (len(v) - 1) + 0.5))]


def main(d, pre, grid):
    out = []

    def row(k, crit, val, ok=None):
        tag = "     " if ok is None else ("PASA " if ok else "FALLA")
        out.append(f"{k:6s} {tag} {crit}: {val}")

    im2 = Image.open(f"{d}/{pre}02_board_full.png").convert("RGB")
    P = lambda im, xy, s=9: probe(im, xy[0], xy[1], s)
    lit, lid, sh = P(im2, OPEN_LIT), P(im2, LID_LIT), P(im2, SHADOW, 3)
    # F1 en 02
    for v in (1, 2):
        st = [num_colors(im2, x, y) for (n, x, y) in NUMS_02 if n == v]
        hx = hex2rgb(NUM_HEX[v - 1])
        L0, C0, h0 = lch(hx)
        wc = [wcag(s, h) for s, h in st]
        dh = [abs((lch(s)[2] - h0 + 180) % 360 - 180) for s, h in st]
        cc = [lch(s)[1] / C0 for s, h in st]
        ls = [lab(s)[0] for s, h in st]
        row("F1a/b", f"numero {v} en 02 ({len(st)} muestras): trazo/halo WCAG min, dh max, C% min, dispersion L*",
            f"{min(wc):.1f}:1, {max(dh):.0f} deg, {100*min(cc):.0f}%, {max(ls)-min(ls):.1f}",
            min(wc) >= 3 and max(dh) <= 20 and min(cc) >= 0.5)
    # F1 con los 8 colores (parches)
    if grid and os.path.exists(grid):
        g = Image.open(grid).convert("RGB")
        scale = 720 / 5.0  # gain_grid con 5 filas iguales: GAINS="1.0/1.0,1.0/1.0,1.0/1.0,1.0/1.0,1.0/1.0"
        cols = []
        halo = probe(g, int(640 + 4 * 0.95 * scale), 360, 9)  # fila central, columna 8 = halo
        for i, h in enumerate(NUM_HEX):
            cols.append(probe(g, int(640 + (i - 4) * 0.95 * scale), 360, 9))
        res = []
        for i, c in enumerate(cols):
            L0, C0, h0 = lch(hex2rgb(NUM_HEX[i]))
            L, C, hh = lch(c)
            dh = abs((hh - h0 + 180) % 360 - 180)
            ok_c = (C <= 10) if i == 7 else (C >= 0.5 * C0 or C0 < 2)  # neutros (C0~0): el cociente es ruido
            ok_h = True if i in (6, 7) else dh <= 20
            res.append((i + 1, wcag(c, halo), dh, C / C0 if C0 else 0, ok_c and ok_h and wcag(c, halo) >= 3))
        row("F1a/b", "8 colores en parche (trazo/halo WCAG, dh, C%)",
            " | ".join(f"{n}: {w:.1f}:1 {dh:.0f}d {100*cr:.0f}%{'' if ok else ' X'}" for n, w, dh, cr, ok in res),
            all(r[4] for r in res))
        des = [(i + 1, j + 1, de2000(lab(cols[i]), lab(cols[j]))) for i in range(8) for j in range(i + 1, 8)]
        hexde = {(i + 1, j + 1): de2000(lab(hex2rgb(NUM_HEX[i])), lab(hex2rgb(NUM_HEX[j]))) for i in range(8) for j in range(i + 1, 8)}
        bad = [(a, b, de, hexde[(a, b)]) for a, b, de in des if de < min(15, hexde[(a, b)])]
        mn = min(des, key=lambda t: t[2])
        row("F1d", "dE00 minimo entre numeros distintos (>=15 o el del HEX si es menor)",
            f"min {mn[2]:.1f} en {mn[0]}-{mn[1]}; por debajo: {bad if bad else 'ninguno'}", not bad)
    else:
        row("F1a-d", "8 colores", "sin gain_grid.png")
    # F2
    dE_a = de2000(lab(lit), lab(lid))
    dL_a = lab(lit)[0] - lab(lid)[0]
    dE_b = de2000(lab(sh), lab(lid))
    row("F2a", "abierta al sol vs tapada al sol: dE00>=25 y dL*>=15", f"dE00 {dE_a:.1f}, dL* {dL_a:.1f}", dE_a >= 25 and dL_a >= 15)
    row("F2b", "abierta en sombra vs tapada al sol: dE00>=15", f"{dE_b:.1f} (sombra L*={lab(sh)[0]:.1f}, tapada L*={lab(lid)[0]:.1f})", dE_b >= 15)
    sm = im2.resize((320, 180), Image.LANCZOS)
    sm.save(f"{d}/{pre}02_mini_320.png")
    row("F2c", "miniatura 320x180", f"guardada en {pre}02_mini_320.png (juicio del revisor)")
    # R1 / R2 / R5
    try:
        im3 = Image.open(f"{d}/{pre}03_tento_close.png").convert("RGB")
        l3, s3 = P(im3, (827, 373)), P(im3, (703, 347))
        r1 = lum(s3) / lum(l3)
        row("R1", "03: sombra bajo Tento / losa iluminada (Y) <=50 %", f"{r1:.2f}", r1 <= 0.50)
        row("R5b", "03: b*(sol) - b*(sombra) >=5", f"{lab(l3)[2]-lab(s3)[2]:.1f} (sombra tira a {'azul/neutra' if lab(s3)[2] < lab(l3)[2] else 'calida'})", lab(l3)[2] - lab(s3)[2] >= 5)
    except FileNotFoundError:
        pass
    r2 = lum(sh) / lum(lit)
    row("R2", "02: sombra de Tento / losa abierta iluminada (Y) 25-40 %", f"{r2:.2f}", 0.25 <= r2 <= 0.40)
    row("R5", "02: b*(sol) - b*(sombra) >=5", f"{lab(lit)[2]-lab(sh)[2]:.1f} (sol b*={lab(lit)[2]:.1f}, sombra b*={lab(sh)[2]:.1f})", lab(lit)[2] - lab(sh)[2] >= 5)
    # R3: percentiles de L* de la escena 3D sin HUD (y>=80)
    Ls = [lab(im2.getpixel((x, y)))[0] for y in range(80, 720, 2) for x in range(0, 1280, 2)]
    p2, p98 = pct(Ls, 0.02), pct(Ls, 0.98)
    row("R3", "02: percentil 2 de L* <=25 y percentil 98 >=85", f"p2={p2:.1f} p98={p98:.1f}", p2 <= 25 and p98 >= 85)
    # R7 en todas
    for n in ("01_start", "02_board_full", "02b_board_yaw90", "03_tento_close", "04b_tento_front", "05_defeat", "07_tento_34", "08_stick_shadow"):
        pth = f"{d}/{pre}{n}.png"
        if not os.path.exists(pth):
            continue
        im = Image.open(pth).convert("RGB")
        burn = dark = tot = 0
        for y in range(80, 720, 2):
            for x in range(0, 1280, 2):
                r, g_, b = im.getpixel((x, y))
                tot += 1
                burn += min(r, g_, b) >= 250
                dark += max(r, g_, b) <= 8
        row("R7", f"{n}: >=250 en 3 canales (<0,5 %) y negro <=0x08 (<0,2 %)", f"quemado {100*burn/tot:.2f} % negro {100*dark/tot:.2f} %", burn / tot < 0.005 and dark / tot < 0.002)
    # R10 marco fx_target: el pixel mas cercano a #FFD23F en tono y de mayor croma en 02 (y>=80)
    L0, C0, h0 = lch(hex2rgb("FFD23F"))
    best = None
    maxC = (0, None)
    for y in range(80, 720):
        for x in range(0, 1280):
            p = im2.getpixel((x, y))
            L, C, h = lch(p)
            if C > maxC[0]:
                maxC = (C, (x, y, p, h))
            if abs((h - h0 + 180) % 360 - 180) <= 15 and L > 60 and (best is None or C > best[0]):
                best = (C, (x, y, p, h, L))
    if best:
        C, (x, y, p, h, L) = best
        row("R10", "02: marco amarillo, tono +-10 de #FFD23F, sin quemar, mas saturado de la pantalla 3D",
            f"({x},{y}) rgb={p} h={h:.0f} (obj {h0:.0f}) C*={C:.1f} L*={L:.1f}; maximo C* de la imagen {maxC[0]:.1f} en {maxC[1][:2]} h={maxC[1][3]:.0f}",
            abs(h - h0) <= 10 and min(p) < 250 and C >= maxC[0] - 0.5)
    # bloques de color (diagnostico, sin limites)
    for k, xy in (("losa abierta al sol", OPEN_LIT), ("losa tapada al sol", LID_LIT), ("cesped", (100, 200)), ("mesa", (1100, 120))):
        L, C, h = lch(P(im2, xy))
        row("info", k, f"L*={L:.1f} C*={C:.1f} h={h:.0f} rgb={P(im2, xy)}")
    print("\n".join(out))


if __name__ == "__main__":
    a = sys.argv
    main(a[1], a[2] if len(a) > 2 else "", a[3] if len(a) > 3 else None)
