"""T-027 cuarta vuelta (v4): medidas de los cambios 1 a 7 de la revision de Carla sobre capturas 1280x720.
    python tools/lib/pipeline/measure_lighting_v4.py <carpeta_v4> <carpeta_sin_vigneta>
La carpeta sin vigneta se genera con T027_NOVIG=1 (misma partida, misma camara). Coordenadas de sondeo del escenario
shots/t023_minesweeper3d.gd. Imprime lineas 'cambio N ...' (el resto de F1/F2/R lo da measure_lighting.py ... v3)."""
import os
import sys

from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from colorprobe import lab, lch, probe

d, dn = sys.argv[1], sys.argv[2]
im2 = Image.open(f"{d}/02_board_full.png").convert("RGB")
im2b = Image.open(f"{d}/02b_board_yaw90.png").convert("RGB")
nv = Image.open(f"{dn}/02_board_full.png").convert("RGB")
L = lambda im, x, y, s=9: lab(probe(im, x, y, s))[0]
out = []
# 1. franja de sombra de las tapadas sobre la abierta vecina (perfil y=455, tapada->abierta): pixeles tras la junta mas
#    oscuros que la abierta; anchura de la losa en pantalla en ese punto: de junta a junta (aprox. 87 px).
prof = [lab(im2.getpixel((x, 455)))[0] for x in range(900, 1000)]
seam = [i for i, v in enumerate(prof) if v < 20]  # v5: junta con emision, fondo L* 13-17
end = seam[0]
while end < len(prof) and prof[end] < 20:
    end += 1  # primer tramo de junta: pasa de tapada a abierta
open_l = sorted(prof[end + 12:end + 60])[len(prof[end + 12:end + 60]) // 2]
strip = 0
while end + strip < len(prof) and prof[end + strip] < open_l - 8:
    strip += 1
tile_px = 87
out.append(f"cambio 1  franja tras la junta mas oscura que la abierta (8 L*): {strip} px = {100*strip/tile_px:.1f} % de la losa (objetivo >= 12 %); abierta {open_l:.1f}")
out.append("cambio 1  sombra de Tento: casco a 1,43 m, pies a 0,05 m: 1,38 m / tan(28 deg) = 2,60 m = 1,30 losas (objetivo >= 1)")
# 3. pie de losas y bordillo
out.append(f"cambio 3  pie de tapada: franja de 2-4 px tras la junta L*={prof[end+2]:.0f}/{prof[end+3]:.0f}/{prof[end+4]:.0f} frente a abierta {open_l:.1f}: diferencia minima {open_l-max(prof[end+2:end+5]):.1f} L* (objetivo >= 8)")
cp = [lab(im2.getpixel((x, 300)))[0] for x in range(1040, 1120)]
ci = cp.index(min(cp))
j = next(i for i in range(ci, len(cp)) if cp[i] > 55)
bo = sorted(cp[j + 10:])[len(cp[j + 10:]) // 2]
out.append(f"cambio 3  pie del bordillo: franja de 2-4 px del tablero L*={cp[j]:.0f}/{cp[j+1]:.0f}/{cp[j+2]:.0f} (el bordillo L* {min(cp):.0f}) frente a la losa vecina {bo:.1f}: {bo-max(cp[j:j+3]):.1f} L*")
# 4. cesped y croma
Lg, Cg, hg = lch(probe(im2, 100, 200, 9))
out.append(f"cambio 4  cesped C*={Cg:.1f} L*={Lg:.1f} (objetivo C* <= 42 y L* <= 70)")
# 5. vineta: la misma zona con y sin capa, en las cuatro esquinas (parche 11x11 a 6 px)
for nm, (x, y) in {"inferior izquierda": (6, 713), "inferior derecha": (1273, 713), "superior izquierda": (6, 6), "superior derecha": (1273, 6), "centro": (640, 360)}.items():
    out.append(f"cambio 5  vineta {nm}: dL* = {L(nv, x, y, 11) - L(im2, x, y, 11):.1f}")
# 6. barniz del bordillo: control con roughness 0,40 (T027_CURBR=0.4, carpeta opcional 3): mayor subida de L* en pixeles de bordillo
if len(sys.argv) > 3:
    for n in ("02_board_full", "02b_board_yaw90"):
        a_ = Image.open(f"{d}/{n}.png").convert("RGB")
        b_ = Image.open(f"{sys.argv[3]}/{n}.png").convert("RGB")
        best, cnt, ls = (0, None), 0, []
        for y in range(70, 720):
            for x in range(1280):
                l, c, h = lch(b_.getpixel((x, y)))
                if 38 <= h <= 68 and c >= 10 and l <= 60 and not (l > 50 and c > 28):
                    la = lab(a_.getpixel((x, y)))[0]
                    ls.append(la)
                    if la - l > best[0]:
                        best = (la - l, (x, y))
                    cnt += la - l >= 12
        ls.sort()
        out.append(f"cambio 6  {n}: mayor subida del brillo con roughness 0,30 frente a 0,40 = {best[0]:+.1f} L* en {best[1]}; pixeles con >= +12: {cnt}; mediana del bordillo L*={ls[len(ls)//2]:.1f}")
# 7. contraluz de Tento en 07: hombro frente al pelaje de al lado
im7 = Image.open(f"{d}/07_tento_34.png").convert("RGB")
a, b = L(im7, 668, 352, 5), L(im7, 655, 368, 5)
out.append(f"cambio 7  07 contraluz: hombro L*={a:.1f} frente al pelaje de al lado {b:.1f}: dL* = {a-b:+.1f} (objetivo >= 8)")
print("\n".join(out))
