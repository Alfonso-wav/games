"""T-391 can_0417: genera el atlas 1024 (albedo, normal, rough ORM) en espacio UV. Python del sistema (numpy, scipy, Pillow).
    python can_0417_tex.py [--label-albedo ruta --label-rough ruta]   (reentrante: misma semilla, mismo resultado)
Salida: art/source/2d/textures/can_0417_*.png (fuente) copiada a game/assets/textures/ + art/source/3d/_previews/T-391_texture_stats.json"""
import json, math, os, shutil, sys
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
from scipy.spatial import cKDTree
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from can_0417_common import *
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", "..", ".."))
W = ATLAS
SRC = os.path.join(ROOT, "art/source/2d/textures")
DST = os.path.join(ROOT, "game/assets/textures")
yy, xx = np.mgrid[0:W, 0:W].astype(np.float32)
sm = lambda a, b, x: np.clip((x - a) / (b - a), 0, 1) ** 2 * (3 - 2 * np.clip((x - a) / (b - a), 0, 1))


def fbm(seed, scales=(2, 5, 14, 40), wts=(.25, .3, .3, .35)):
    r = np.random.default_rng(seed)
    out = np.zeros((W, W), np.float32)
    for s, w in zip(scales, wts):
        f = ndi.gaussian_filter(r.standard_normal((W, W)).astype(np.float32), s, mode="wrap")
        out += w * f / f.std()
    return out / out.std()


def streaks(seed, sx, sy):
    f = ndi.gaussian_filter(np.random.default_rng(seed).standard_normal((W, W)).astype(np.float32), (sy, sx), mode="wrap")
    return f / f.std()


# ---- regiones del atlas
wall = yy < WALL_ROWS
inw = (yy >= INWALL[0]) & (yy < INWALL[1])
reg = {}
for k, cx in TILE_CX.items():
    reg[k] = np.hypot(xx - cx, yy - TILE_Y) <= TILE_R
handle = yy >= HANDLE_ROWS[0]
used = wall | inw | handle | reg["base"] | reg["floor"] | reg["lid_in"] | reg["lid_out"]
zw = H * (1 - yy / WALL_ROWS)                                  # z en la pared exterior
zi = J_Z - (yy - INWALL[0]) / (INWALL[1] - INWALL[0]) * (J_Z - FL_Z)
ang = xx / W * 360.0
RW = 0.0375
arc = lambda a0: np.abs((ang - a0 + 180) % 360 - 180) * math.pi / 180 * RW   # distancia en arco a un angulo (m)
n1, n2, n3, n4 = fbm(1), fbm(2), fbm(3), fbm(4)
fine = fbm(5, (1, 2, 4), (.4, .35, .25))
brush = streaks(6, 40, 0.6)                                    # rayas circunferenciales
vert = streaks(7, 0.8, 30)                                     # churretes verticales
tex_rust = np.asarray(Image.open(os.path.join(DST, "can_tin_rust_albedo.png")).convert("L").resize((512, 512), Image.LANCZOS), np.float32) / 255.0
tex_rust = np.tile(tex_rust, (2, 2))
tex_rust = (tex_rust - tex_rust.mean()) / (tex_rust.std() + 1e-6)

# ---- altura (m)
h = np.zeros((W, W), np.float32)
zz = np.where(wall, zw, 0.0)
for zg in (RINGS[3][1], RINGS[7][1]):
    h -= 0.0008 * np.exp(-((zz - zg) / 0.0016) ** 2) * wall
    h += 0.0003 * np.exp(-((np.abs(zz - zg) - 0.0035) / 0.0010) ** 2) * wall
seamw = 0.0016 * (1 + 0.25 * n2)
h += 0.0006 * np.exp(-(arc(0) / seamw) ** 2) * wall * (zz > 0.004) * (zz < 0.109)       # costura lateral +X
h += 0.0005 * sm(0.1085, 0.1105, zz) * wall * (0.8 + 0.2 * n3) + 0.0005 * (1 - sm(0.0030, 0.0045, zz)) * wall   # dobles costuras
# pisoton + pliegues anulares entre nervios
dd = np.hypot(arc(DENT_ANG) / 0.017, (zz - DENT_Z) / 0.021)
h -= DENT_DEPTH * np.exp(-dd ** 2) * wall
h += 0.00035 * np.sin((zz - DENT_Z) / 0.0085 * 2 * math.pi + n2) * np.exp(-(dd * 1.2) ** 2) * wall
dd2 = np.hypot(arc(SEAMDENT_ANG) / 0.014, (zz - 0.004) / 0.010)
h -= SEAMDENT_DEPTH * np.exp(-dd2 ** 2) * wall
# etiqueta: papel +0,3 mm con borde roto
l0, l1 = LABEL_Z
edge_n = 0.0010 * n3
label = wall & (zz > l0 + edge_n) & (zz < l1 + edge_n * 0.8)
# T-494: el alfa de la tira de T-433 recorta la etiqueta; donde es 0 se ve la hojalata (y su oxido)
V2 = "--v2" in sys.argv
_la = [a for a in sys.argv if a.startswith("--label-albedo=")]
A_full = np.ones((W, W), np.float32)
if _la:
    _al = np.asarray(Image.open(_la[0].split("=", 1)[1]).convert("RGBA").getchannel("A").resize((W, LABEL_ROWS[1] - LABEL_ROWS[0]), Image.LANCZOS), np.float32) / 255.0
    A_full[LABEL_ROWS[0]:LABEL_ROWS[1]] = np.roll(_al, W // 4, axis=1)
tear = 1 - A_full
tear_g = ndi.gaussian_filter(tear, 5.0)
lab_f = ndi.gaussian_filter(label.astype(np.float32) * (A_full if _la else 1.0), 0.8)
h += 0.0003 * lab_f
# piezas de metal picado en el oxido (se anade tras calcular la mascara)
# ---- mascara de oxido
prox = np.zeros((W, W), np.float32)
prox = np.maximum(prox, np.exp(-(zz / 0.0045) ** 2) * wall)
prox = np.maximum(prox, np.exp(-((zz - H) / 0.0050) ** 2) * wall)
for zg in (RINGS[3][1], RINGS[7][1]):
    prox = np.maximum(prox, 0.8 * np.exp(-((zz - zg) / 0.0035) ** 2) * wall)
prox = np.maximum(prox, 0.9 * np.exp(-(arc(0) / 0.007) ** 2) * wall)
for a0 in (0, 180):
    hole = np.hypot(arc(a0), zz - HOLE_Z)
    prox = np.maximum(prox, 1.3 * np.exp(-(hole / 0.0085) ** 2) * wall)
prox = np.maximum(prox, 0.55 * np.exp(-dd ** 2) * wall)
rust_w = sm(0.35, 0.95, 0.62 * prox + 0.20 * n1 + 0.10 * n2 + 0.08 * fine - 0.04 + 0.5 * prox ** 2) * wall * (1 - lab_f)
if _la:
    rim = sm(0.30, 0.95, 0.55 * tear_g / max(tear_g.max(), 1e-6) + 0.30 * n1 + 0.14 * n3 - 0.05) * wall * (1 - lab_f)
    rust_w = np.maximum(rust_w, 0.45 * rim)   # leve: tope 0,45, solo pasa a oxido oscuro donde ya habia
# interior: oxido en el fondo y en el borde de corte
rr_f = np.hypot(xx - TILE_CX["floor"], yy - TILE_Y) / PXM
rust_floor = sm(0.2, 0.9, 0.9 * sm(0.020, 0.0345, rr_f) + 0.25 * n1 + 0.1 * n3) * reg["floor"]
rust_in = sm(0.3, 0.9, 0.9 * np.exp(-((zi - J_Z) / 0.010) ** 2) + 0.9 * np.exp(-((zi - FL_Z) / 0.008) ** 2) + 0.28 * n2) * inw
rr_b = np.hypot(xx - TILE_CX["base"], yy - TILE_Y) / PXM
rust_base = sm(0.15, 0.85, 0.75 * sm(0.022, 0.0365, rr_b) + 0.35 * n1 + 0.18 * n3 + 0.1) * reg["base"]
rr_lo = np.hypot(xx - TILE_CX["lid_out"], yy - TILE_Y) / PXM
rust_lo = sm(0.25, 0.9, 0.75 * sm(0.022, 0.036, rr_lo) + 0.35 * n1 + 0.15 * n4) * reg["lid_out"]
rr_li = np.hypot(xx - TILE_CX["lid_in"], yy - TILE_Y) / PXM
rust_li = sm(0.45, 1.0, 0.6 * sm(0.026, 0.0365, rr_li) + 0.3 * n2) * reg["lid_in"]
rust_h = sm(-0.2, 0.9, 0.55 * n1 + 0.25 * n3 + 0.1) * handle                        # alambre: casi todo oxidado
rust = np.clip(rust_w + rust_floor + rust_in + rust_base + rust_lo + rust_li + rust_h, 0, 1)
h += 0.00035 * rust * (0.5 * fine + 0.5 * n4)                                          # picado
# craquelado del almibar (Voronoi): distancia a bordes de celdas
pts = np.random.default_rng(417).random((1300, 2)) * W
tr = cKDTree(pts)
g = np.stack([xx.ravel(), yy.ravel()], 1)
dist, _ = tr.query(g, k=2)
cracks = (1 - sm(0.8, 2.6, (dist[:, 1] - dist[:, 0]).reshape(W, W)))
varn = (inw | reg["floor"] | reg["lid_in"]).astype(np.float32)
h -= 0.0002 * cracks * varn

# ---- suciedad / mugre
dirt = np.clip(0.9 * np.exp(-dd ** 2) + 0.7 * np.exp(-dd2 ** 2) + 0.5 * np.exp(-(zz / 0.006) ** 2) + 0.35 * sm(0.6, 1.4, n2 + 0.3 * n4), 0, 1) * wall
dirt += 0.5 * (reg["base"] | reg["lid_out"]) * sm(0.2, 1.2, n3)
dirt = np.clip(dirt + 0.15 * handle * sm(0.0, 1.0, n2), 0, 1)

# ---- albedo
tin = np.stack([108, 107, 102], -1).astype(np.float32)[None, None, :] / 255.0
tin_c = tin * (1 + 0.045 * n2[..., None] + 0.03 * brush[..., None] + 0.015 * fine[..., None])
tin_c = tin_c * (1 - 0.08 * sm(1.4, 2.4, brush)[..., None]) + 0.05 * sm(1.6, 3.0, -brush)[..., None]    # rayones claros / marcas
rcol0, rcol1, rdark = np.array([107, 58, 31], np.float32) / 255, np.array([154, 90, 46], np.float32) / 255, np.array([38, 22, 14], np.float32) / 255
t = np.clip(0.5 + 0.28 * n3 + 0.12 * tex_rust, 0, 1)[..., None]
rust_c = rcol0 * (1 - t) + rcol1 * t
rust_c = rust_c * (1 + 0.12 * np.clip(tex_rust, -2, 2)[..., None])
rust_c = rust_c * (1 - sm(0.55, 0.95, rust * (0.5 + 0.35 * n4 + 0.25 * prox))[..., None]) + rdark * sm(0.55, 0.95, rust * (0.5 + 0.35 * n4 + 0.25 * prox))[..., None]
alb = tin_c * (1 - rust[..., None]) + rust_c * rust[..., None]
alb = alb * (1 - 0.45 * dirt[..., None] * (1 - 0.5 * rust[..., None]))
# barniz interior
amber0, amber1, syr = np.array([150, 98, 34], np.float32) / 255, np.array([104, 62, 22], np.float32) / 255, np.array([62, 33, 13], np.float32) / 255
depth = np.where(inw, (J_Z - zi) / (J_Z - FL_Z), 0.7)
va = amber0 * (1 - depth[..., None]) + amber1 * depth[..., None]
va = va * (1 + 0.1 * n2[..., None] - 0.12 * cracks[..., None])
patch = sm(0.7, 1.5, 0.8 * n1 + depth * 0.9)
va = va * (1 - patch[..., None] * 0.55) + syr * patch[..., None] * 0.55
# goteo seco por la pared (angulo ~100 grados)
drip = np.exp(-(arc(100) / 0.0022) ** 2) * sm(0.0, 0.3, 1 - ((zi - FL_Z) / (J_Z - FL_Z)) * 1.1) * inw * (0.6 + 0.4 * sm(-0.3, 0.8, vert))
va = va * (1 - 0.65 * drip[..., None]) + syr * 0.65 * drip[..., None]
vmask = np.clip(varn * (1 - rust), 0, 1)
alb = alb * (1 - vmask[..., None]) + va * vmask[..., None]
# agujeros del asa (oscuros)
for a0 in (0, 180):
    hl = np.hypot(arc(a0), zz - HOLE_Z)
    alb = alb * (1 - 0.92 * sm(0.0026, 0.0018, hl)[..., None] * wall[..., None])
# alambre
iron = np.array([54, 44, 38], np.float32) / 255
hc = iron * (1 + 0.15 * n2[..., None]) * (1 - rust_h[..., None]) + rust_c * 0.8 * rust_h[..., None]
alb = np.where(handle[..., None], hc, alb)
# etiqueta
paper = np.array([178, 163, 130], np.float32) / 255
pc = paper * (1 + 0.06 * n2[..., None] + 0.03 * fine[..., None])
stain = sm(0.5, 1.6, n1 * 0.6 + n3 * 0.4)[..., None]
pc = pc * (1 - 0.40 * stain) + np.array([112, 88, 56], np.float32) / 255 * 0.40 * stain          # manchas de humedad
pc = pc * (1 - 0.35 * sm(0.5, 1.4, -n4)[..., None] * np.exp(-((zz - l0) / 0.008) ** 2)[..., None])  # moho en el borde bajo
pc = pc * (1 - 0.45 * np.clip(dirt * 1.2, 0, 1)[..., None] * 0.6)
worn = sm(0.9, 1.8, 0.45 * n4 + 1.5 * np.maximum(np.exp(-((zz - l0) / 0.004) ** 2), np.exp(-((l1 - zz) / 0.004) ** 2))) * 0.8  # desgaste en bordes
pc = pc * (1 - 0.7 * worn[..., None]) + alb * 0.7 * worn[..., None]
# texto 0417: segmentos tipo plantilla, centrado en -Y (angulo 270 -> u = 0,75)
txt = Image.new("L", (W, WALL_ROWS), 0)
dr = ImageDraw.Draw(txt)
SEG = {"a": ((0, 0), (1, 0)), "b": ((1, 0), (1, 1)), "c": ((1, 1), (1, 2)), "d": ((0, 2), (1, 2)), "e": ((0, 1), (0, 2)), "f": ((0, 0), (0, 1)), "g": ((0, 1), (1, 1))}
DIG = {"0": "abcdef", "4": "fgbc", "1": "bc", "7": "abc"}
dw, dh, gap, lw = 72, 128, 34, 17
x0 = int(W * 0.75 - (4 * dw + 3 * gap) / 2)
y0 = int((LABEL_ROWS[0] + LABEL_ROWS[1]) / 2 - dh / 2)
rj = np.random.default_rng(9)
for i, ch in enumerate("0417"):
    ox = x0 + i * (dw + gap)
    for s in DIG[ch]:
        (ax, ay), (bx, by) = SEG[s]
        p = [(ox + ax * dw, y0 + ay * dh / 2), (ox + bx * dw, y0 + by * dh / 2)]
        vx, vy = p[1][0] - p[0][0], p[1][1] - p[0][1]
        L = math.hypot(vx, vy)
        a = (p[0][0] + vx / L * 7 + rj.normal(0, 1.2), p[0][1] + vy / L * 7 + rj.normal(0, 1.2))
        b = (p[1][0] - vx / L * 7 + rj.normal(0, 1.2), p[1][1] - vy / L * 7 + rj.normal(0, 1.2))
        dr.line([a, b], fill=255, width=lw)
        for q in (a, b):
            dr.ellipse([q[0] - lw / 2, q[1] - lw / 2, q[0] + lw / 2, q[1] + lw / 2], fill=255)
ink = ndi.gaussian_filter(np.asarray(txt, np.float32) / 255.0, 0.9)
ink_full = np.zeros((W, W), np.float32)
ink_full[:WALL_ROWS] = ink
ink_full *= 1 - sm(1.0, 2.1, n2 + 0.5 * n4 + 0.35 * fine)                                     # gastado
pc = pc * (1 - 0.88 * ink_full[..., None]) + np.array([34, 28, 25], np.float32) / 255 * 0.88 * ink_full[..., None]
# PNG de T-433 si existen
lab_alb = lab_rough = None
la = [a for a in sys.argv if a.startswith("--label-albedo=")]
if la:
    lab_alb = np.asarray(Image.open(la[0].split("=", 1)[1]).convert("RGB").resize((W, LABEL_ROWS[1] - LABEL_ROWS[0]), Image.LANCZOS), np.float32) / 255.0
    # T-486: la tira de T-433 trae el texto en u=0,5, pero en este UV u=0,5 es -X y -Y es u=0,75 -> giro de W/4 (texto a -Y, bordes rasgados atras en +Y)
    lab_alb = np.roll(lab_alb, W // 4, axis=1)
    pc[LABEL_ROWS[0]:LABEL_ROWS[1]] = lab_alb
alb = alb * (1 - lab_f[..., None]) + pc * lab_f[..., None]
alb = np.where(used[..., None], alb, 0.02)
# ---- rugosidad / metalico
rough = np.full((W, W), 0.62, np.float32) + 0.06 * n2 * 0.5 + 0.03 * fine
rough = np.clip(rough, 0.55, 0.70)
rough = rough * (1 - rust) + (0.87 + 0.05 * np.clip(n3, -1.5, 1.5)) * rust
rough = np.maximum(rough, 0.86 * np.clip(dirt * 1.4, 0, 1))
rough = np.clip(rough, 0.55, 0.95)
rough = np.where(rust < 0.05, np.minimum(rough, 0.70), rough)
metal = 0.85 * (1 - rust) + 0.12 * rust
metal = metal * (1 - 0.7 * np.clip(dirt, 0, 1))
vr = np.clip(0.42 + 0.05 * np.clip(n1, -1.5, 1.5) - 0.06 * cracks + 0.04 * patch - 0.03 * drip, 0.36, 0.49)
rough = np.where(vmask > 0.5, vr, rough)
rough = rough * (1 - vmask) + vr * vmask
metal = metal * (1 - vmask)
rough = np.where(handle, np.clip(0.82 + 0.06 * n3, 0.75, 0.95), rough)
metal = np.where(handle, 0.15 * rust_h + 0.3 * (1 - rust_h), metal)
lr = np.clip(0.87 + 0.04 * n2 + 0.03 * fine, 0.8, 0.95)
if la and len(sys.argv):
    lp = [a for a in sys.argv if a.startswith("--label-rough=")]
    if lp:
        lr_img = np.asarray(Image.open(lp[0].split("=", 1)[1]).convert("L").resize((W, LABEL_ROWS[1] - LABEL_ROWS[0]), Image.LANCZOS), np.float32) / 255.0
        lr = lr.copy(); lr[LABEL_ROWS[0]:LABEL_ROWS[1]] = np.roll(lr_img, W // 4, axis=1)
rough = rough * (1 - lab_f) + lr * lab_f
rough = np.where((rust < 0.05) & (vmask < 0.1) & (lab_f < 0.05) & ~handle & (dirt < 0.1), np.minimum(rough, 0.695), rough)  # L8: hojalata <= 0,70 tras mezclar con etiqueta
metal = metal * (1 - lab_f)
rough = np.where(used, rough, 0.9)
metal = np.where(used, metal, 0.0)
# ---- normal desde la altura (OpenGL, Y arriba; v arriba = filas decrecientes)
pm = np.full((W, W), 0.00024, np.float32)
pm[yy >= INWALL[0]] = 0.0003
pm[inw] = 0.0003
hs = ndi.gaussian_filter(h, 0.7)
dhdy_row, dhdx = np.gradient(hs)
sx = np.where(inw, 1.0, 1.0)
nx, ny, nz = -dhdx / pm * 1.6, dhdy_row / pm * 1.6, np.ones_like(h)
nl = np.sqrt(nx ** 2 + ny ** 2 + nz ** 2)
normal = np.stack([nx / nl, ny / nl, nz / nl], -1) * 0.5 + 0.5
normal = np.where(used[..., None], normal, np.array([0.5, 0.5, 1.0], np.float32))
to8 = lambda a: np.clip(np.rint(a * 255), 0, 255).astype(np.uint8)
orm = np.stack([np.ones_like(rough), rough, metal], -1)
os.makedirs(SRC, exist_ok=True)
PFX = "can_0417_v2_" if V2 else "can_0417_"     # T-494: v2 solo en art/source (no toca game/assets/textures)
Image.fromarray(to8(alb), "RGB").save(os.path.join(SRC, PFX + "albedo.png"))
Image.fromarray(to8(normal), "RGB").save(os.path.join(SRC, PFX + "normal.png"))
Image.fromarray(to8(orm), "RGB").save(os.path.join(SRC, PFX + "rough.png"))
if not V2:
    for n in ("albedo", "normal", "rough"):
        shutil.copyfile(os.path.join(SRC, "can_0417_%s.png" % n), os.path.join(DST, "can_0417_%s.png" % n))
np.save(os.path.join(os.environ.get("TEMP", "."), "can_0417_tear_mask.npy"), (tear > 0.5)) if V2 else None
# ---- medidas (L7, L8, L9)
def srgb_L(rgb):  # rgb 0..1 sRGB -> L* CIE
    lin = np.where(rgb <= 0.04045, rgb / 12.92, ((rgb + 0.055) / 1.055) ** 2.4)
    Y = lin @ np.array([0.2126, 0.7152, 0.0722], np.float32)
    return np.where(Y > 0.008856, 116 * np.cbrt(Y) - 16, 903.3 * Y)
tin_px = used & (rust < 0.05) & (vmask < 0.1) & (lab_f < 0.05) & ~handle & (dirt < 0.1)
alb8 = np.rint(np.clip(alb, 0, 1) * 255)
Lstar = srgb_L(np.clip(alb, 0, 1))
metal_vis = used & (lab_f < 0.5) & (varn < 0.5)
rb = (rust > 0.5)
stats = {
    "L7_oxido_pct_superficie_usada": round(100 * float((rb & used).sum() / used.sum()), 1),
    "L7_oxido_pct_solo_metal_exterior": round(100 * float((rb & metal_vis).sum() / metal_vis.sum()), 1),
    "L7_oxido_pct_con_etiqueta_excl": round(100 * float((rb & used & (lab_f < 0.5)).sum() / (used & (lab_f < 0.5)).sum()), 1),
    "L7_oxido_por_region_pct": {k: round(100 * float((rb & m).sum() / m.sum()), 1) for k, m in
                                {"pared_ext(sin etiqueta)": wall & (lab_f < 0.5), "pared_int": inw, "base": reg["base"], "fondo": reg["floor"],
                                 "tapa_int": reg["lid_in"], "tapa_ext": reg["lid_out"], "asa": handle}.items()},
    "L7_oxido_cerca_costura_filo_agujeros_pct": round(100 * float((rb & wall & (prox > 0.3)).sum() / max(1, (rb & wall).sum())), 1),
    "L8_rough_barniz_min_max": [round(float(rough[vmask > 0.5].min()), 3), round(float(rough[vmask > 0.5].max()), 3)],
    "L8_rough_exterior_min": round(float(rough[used & (vmask < 0.1)].min()), 3),
    "L8_rough_hojalata_min_max": [round(float(rough[tin_px].min()), 3), round(float(rough[tin_px].max()), 3)],
    "L9_albedo_hojalata_srgb_p5_mediana_p95": [int(np.percentile(alb8[tin_px], 5)), int(np.median(alb8[tin_px])), int(np.percentile(alb8[tin_px], 95))],
    "L9_Lstar_hojalata_max_p99": round(float(np.percentile(Lstar[tin_px], 99)), 1),
    "L9_Lstar_hojalata_max": round(float(Lstar[tin_px].max()), 1),
    "tin_px": int(tin_px.sum()),
    "texto_0417_px": int((ink_full > 0.5).sum()), "texto_centro_u": 0.75, "etiqueta_filas": list(LABEL_ROWS),
}
json.dump(stats, open(os.path.join(ROOT, "art/source/3d/_previews/T-494_texture_stats.json" if V2 else "art/source/3d/_previews/T-391_texture_stats.json"), "w"), indent=1, ensure_ascii=False)
print(json.dumps(stats, indent=1, ensure_ascii=False))
