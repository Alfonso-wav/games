"""Mide los criterios A1-A13 de la guia 6.3.9 sobre las capturas T-027 (CIELAB, mediana 9x9).
    python tools/lib/pipeline/measure_lighting.py game/tests/captures/T-027 after_      (o before_)
Las coordenadas son de los encuadres fijos de tools/lib/pipeline/shots/t023_minesweeper3d.gd a 1280x720."""
import math
import os
import sys

from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from colorprobe import de2000, hex2rgb, lab, lch, lum, probe, wcag

d, pre = sys.argv[1], sys.argv[2]
if len(sys.argv) > 3 and sys.argv[3] == "v3":  # guia v1.8: F1, F2, R1-R10 (measure_lighting_v3.py)
    import measure_lighting_v3
    measure_lighting_v3.main(d, pre, sys.argv[4] if len(sys.argv) > 4 else None)
    sys.exit(0)
img = {n: Image.open(f"{d}/{pre}{n}.png").convert("RGB") for n in ("01_start", "02_board_full", "03_tento_close", "04b_tento_front", "05_defeat")}
P = lambda n, x, y, s=9: probe(img[n], x, y, s)
out = []


def row(k, crit, val, ok):
    out.append(f"{k:4s} {'PASA ' if ok else 'FALLA'} {crit}: {val}")


# A1
f = P("04b_tento_front", 626, 332)
row("A1", "cara frontal L*>=22 y canales>=0x20", f"L*={lab(f)[0]:.1f} rgb={f}", lab(f)[0] >= 22 and min(f) >= 0x20)
# A2
fur, snout, eye = P("04b_tento_front", 648, 330), P("04b_tento_front", 661, 333), P("04b_tento_front", 634, 322, 3)
row("A2", "snout/pelaje y ojo/pelaje >=3:1 (04b)", f"hocico {wcag(snout, fur):.1f}:1, ojo {wcag(eye, fur):.1f}:1", wcag(snout, fur) >= 3 and wcag(eye, fur) >= 3)
# A3 (lado de la clave vs lado del relleno en el pelaje del cuerpo, 03: usa el lado izquierdo y derecho del torso)
a, b = P("03_tento_close", 606, 366, 5), P("03_tento_close", 678, 350, 5)
row("A3", "volumen: dL* entre 10 y 25 (aprox. 2 puntos del pelaje)", f"{lab(a)[0]:.1f} vs {lab(b)[0]:.1f} -> {abs(lab(a)[0]-lab(b)[0]):.1f}", 10 <= abs(lab(a)[0] - lab(b)[0]) <= 25)
# A7 contacto: sombra vs losa abierta iluminada
lit, sh = P("03_tento_close", 827, 373), P("03_tento_close", 703, 347)
row("A7", "sombra/losa iluminada <=60% (Y)", f"{lum(sh)/lum(lit):.2f}", lum(sh) / lum(lit) <= 0.60)
# A9 y A10 sobre 02 sin el HUD (esquinas superiores)
for n in ("02_board_full", "03_tento_close", "04b_tento_front", "05_defeat"):
    im = img[n]
    burn = dark = tot = 0
    minL = 100
    for y in range(80, 720, 2):
        for x in range(0, 1280, 2):
            r, g, bb = im.getpixel((x, y))
            tot += 1
            if min(r, g, bb) >= 250:
                burn += 1
            if max(r, g, bb) <= 8:
                dark += 1
    row("A9/10", f"{n}: >=250 en 3 canales (<0,5%) y negro puro <=0x08", f"quemado {100*burn/tot:.2f}%  negro {100*dark/tot:.2f}%", burn / tot < 0.005 and dark / tot < 0.002)
tile = P("02_board_full", 780, 330)
row("A9b", "losa abierta al sol L*<=92", f"L*={lab(tile)[0]:.1f}", lab(tile)[0] <= 92)
# A11
HEX = {"pal_tile_open": ("EBD9B4", (780, 330)), "pal_tile_lid": ("4E8B8A", (300, 460)), "pal_grass": ("8AA761", (100, 200)), "pal_table": ("A8784E", (1100, 120))}
for k, (hx, xy) in HEX.items():
    if xy is None:
        continue
    L0, C0, h0 = lch(hex2rgb(hx))
    L, C, h = lch(P("02_board_full", *xy))
    dh = abs((h - h0 + 180) % 360 - 180)
    hi = {"pal_tile_lid": 8, "pal_table": 10}.get(k, 5)
    dhm = 15 if k == "pal_tile_lid" else 8
    ok = -8 <= L - L0 <= hi and dh <= dhm and C >= 0.70 * C0
    row("A11", f"{k} dL*[-8,+{hi}], dh<={dhm}, C>=70% (v1.7)", f"dL*={L-L0:+.1f} dh={dh:.0f} C={C:.1f}/{C0:.1f} ({100*C/C0:.0f}%)", ok)
# A12
t_, l_ = P("02_board_full", 780, 330), P("02_board_full", 300, 460)
row("A12", "losa abierta/tapada al sol >=2,2:1 (v1.7)", f"{wcag(t_, l_):.2f}:1", wcag(t_, l_) >= 2.2)
dl = lab(t_)[0] - lab(l_)[0]
row("A17a", "02: dL* abierta/tapada >=30", f"{dl:.1f}", dl >= 30)
op, shd = P("02_board_full", 780, 330), P("02_board_full", 697, 293, 3)
row("A17b", "02: sombra de Tento / losa abierta (Y) 38-45%", f"{lum(shd)/lum(op):.2f}", 0.38 <= lum(shd) / lum(op) <= 0.45)
row("A9c", "losa abierta al sol L* 84-88", f"{lab(op)[0]:.1f}", 84 <= lab(op)[0] <= 88)
# A13 marco fx_target en 04b: pixel del marco
fr = P("04b_tento_front", 648, 600, 3)
L0, C0, h0 = lch(hex2rgb("FFD23F"))
L, C, h = lch(fr)
row("A13", "marco: tono +-10 de #FFD23F, no quemado", f"rgb={fr} h={h:.0f} (obj {h0:.0f}) C={C:.1f} L*={L:.1f}", abs(h - h0) <= 10 and min(fr) < 250)
# Fondo (A10, 04b): ninguna zona negra en la franja superior
top = [P("04b_tento_front", x, y) for x in range(100, 1200, 200) for y in (100, 150)]
row("A10b", "fondo 04b: L* minimo de la franja superior >=12", f"min L*={min(lab(p)[0] for p in top):.1f}", min(lab(p)[0] for p in top) >= 12)
print("\n".join(out))
