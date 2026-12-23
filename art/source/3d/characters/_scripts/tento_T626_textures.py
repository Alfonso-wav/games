# T-626.1 (Paco, artista-3d): texturas de pelaje de Tento mucho mas oscuras y trabajadas.
# Python normal (numpy + scipy + PIL), sin Blender: python tento_T626_textures.py [--res 4096]
# Entradas : game/assets/textures/tento_v31/ (flow, c_leg_density, d_albedo, d_orm, d_normal, d_tip) -- copia previa en
#            art/source/2d/textures/_bak_t626/ (si existe se lee de ahi: asi el script se puede repetir sin acumular capas).
# Salidas  : tento_v31d_albedo / _orm / _normal (RES), tento_v31d_tip y tento_v31c_leg_density (2048, mismos nombres),
#            tento_t626_hairdir / _hairdens / _strand (grises, 2048).
import os, sys, time
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

ROOT = "."
TEX = ROOT + "/game/assets/textures/tento_v31"
BAK = ROOT + "/art/source/2d/textures/_bak_t626"
SRC2D = ROOT + "/art/source/2d/textures/tento_t626"
RES = int(sys.argv[sys.argv.index("--res") + 1]) if "--res" in sys.argv else 4096
H = 2048  # resolucion nativa de los mapas de pelo
rng = np.random.default_rng(626)
t0 = time.time()

def log(*a): print("T626 %5.0fs" % (time.time() - t0), *a, flush=True)

def src(name):
    p = os.path.join(BAK, name)
    return p if os.path.exists(p) else os.path.join(TEX, name)

def load(name, mode=None):
    im = Image.open(src(name))
    if mode: im = im.convert(mode)
    return np.asarray(im).astype(np.float32) / 255.0

def up(a, n):  # reescala a n x n (bilineal/bicubico)
    if a.shape[0] == n: return a
    z = n / a.shape[0]
    if a.ndim == 3: return np.stack([ndi.zoom(a[..., c], z, order=1) for c in range(a.shape[2])], -1)
    return ndi.zoom(a, z, order=1)

def lowfreq(cells, n, seed, octaves=1):
    r = np.random.default_rng(seed); out = 0; amp = 1.0; tot = 0
    for o in range(octaves):
        c = cells * (2 ** o)
        g = r.standard_normal((c, c)).astype(np.float32)
        g = ndi.zoom(g, n / c, order=3, mode="wrap") if c < n else g
        out = out + g * amp; tot += amp; amp *= 0.5
    out = out / tot
    return (out - out.mean()) / (out.std() + 1e-8)

def smooth(x, a, b):
    t = np.clip((x - a) / (b - a + 1e-9), 0, 1); return t * t * (3 - 2 * t)

def lic(noise, dx, dy, L, step=1.0):
    R = noise.shape[0]
    acc = noise.copy()
    yy, xx = np.mgrid[0:R, 0:R].astype(np.float32)
    for sgn in (1.0, -1.0):
        x = xx.copy(); y = yy.copy()
        for _ in range(L):
            ix = np.clip(np.rint(x), 0, R - 1).astype(np.int32); iy = np.clip(np.rint(y), 0, R - 1).astype(np.int32)
            x += sgn * step * dx[iy, ix]; y += sgn * step * dy[iy, ix]
            acc += ndi.map_coordinates(noise, [y, x], order=1, mode="nearest", prefilter=False).astype(np.float32)
    return acc / (2 * L + 1)

def norm01(x, lo=1, hi=99):
    a, b = np.percentile(x[::4, ::4], [lo, hi]); return np.clip((x - a) / (b - a + 1e-9), 0, 1)

def fill_nearest(arrs, valid):
    idx = ndi.distance_transform_edt(~valid, return_distances=False, return_indices=True)
    return [a[idx[0], idx[1]] for a in arrs]

# ---------------------------------------------------------------- entradas
flow = load("tento_v31_flow.png", "RGBA")            # 2048
alb0 = load("tento_v31d_albedo.png", "RGB")
orm0 = load("tento_v31d_orm.png", "RGB")
nrm0 = load("tento_v31d_normal.png", "RGB")
den0 = load("tento_v31c_leg_density.png", "RGBA")
log("entradas", flow.shape, alb0.shape, nrm0.shape)

valid_h = flow[..., 3] > 0.004
valid_h = ndi.binary_dilation(valid_h, iterations=2)
log("isla cubre %.1f %%" % (100 * valid_h.mean()))
# direccion en pixeles de imagen: x = u (fx), y = -v (fy), fila 0 = v 1
fx = flow[..., 0] * 2 - 1; fy = flow[..., 1] * 2 - 1
dxh, dyh = fx, -fy
ln = np.maximum(np.hypot(dxh, dyh), 1e-4); dxh /= ln; dyh /= ln
bad = (np.hypot(fx, fy) < 0.05) | ~valid_h
dxh[bad] = np.nan
dxh, dyh = fill_nearest([dxh, dyh], ~np.isnan(dxh))
ln = np.maximum(np.hypot(dxh, dyh), 1e-4); dxh /= ln; dyh /= ln
dxh = dxh.astype(np.float32); dyh = dyh.astype(np.float32)
matted_h = flow[..., 2]

# ---------------------------------------------------------------- patrones orientados
n_f = rng.standard_normal((RES, RES)).astype(np.float32)
n_f = ndi.gaussian_filter(n_f, 0.7)
dxR = np.repeat(np.repeat(dxh, RES // H, 0), RES // H, 1); dyR = np.repeat(np.repeat(dyh, RES // H, 0), RES // H, 1)
fine = lic(n_f, dxR, dyR, 9, 1.0); del n_f, dxR, dyR
fine = (fine - fine.mean()) / (fine.std() + 1e-8)
log("hebras finas")
n_l = ndi.gaussian_filter(rng.standard_normal((H, H)).astype(np.float32), 2.2)
lock_h = lic(n_l, dxh, dyh, 26, 1.0); del n_l
lock_h = (lock_h - lock_h.mean()) / (lock_h.std() + 1e-8)
n_m = ndi.gaussian_filter(rng.standard_normal((H, H)).astype(np.float32), 6.0)
clump_h = lic(n_m, dxh, dyh, 40, 1.5); del n_m
clump_h = (clump_h - clump_h.mean()) / (clump_h.std() + 1e-8)
lock = up(lock_h, RES); clump = up(clump_h, RES)
log("mechones")

valid = up(valid_h.astype(np.float32), RES) > 0.5
# ---------------------------------------------------------------- piel vs pelo (del albedo viejo, que ya trae las zonas de piel)
lum0 = ndi.gaussian_filter(alb0[..., 0], 3)
skin_h = smooth(lum0, 0.20, 0.30) * valid_h
log("piel: %.1f %% de las islas" % (100 * skin_h[valid_h].mean()))
skin = up(skin_h, RES)

# ---------------------------------------------------------------- calvas, cicatrices, suciedad, apelmazado
lf1 = lowfreq(48, RES, 11, 2); lf2 = lowfreq(24, RES, 12, 2); lf3 = lowfreq(96, RES, 13, 2)
bald = smooth(lf1 + 0.35 * lf3, 2.35, 2.9) * valid * (1 - skin)
log("calvas %.2f %% del pelo" % (100 * bald[valid].mean()))
scar = np.zeros((RES, RES), np.float32)
vy, vx = np.nonzero(valid[::8, ::8] & (skin[::8, ::8] < 0.1))
pick = rng.choice(len(vy), 22, replace=False)
dxs = np.repeat(np.repeat(dxh, RES // H, 0), RES // H, 1)[::8, ::8]; dys = np.repeat(np.repeat(dyh, RES // H, 0), RES // H, 1)[::8, ::8]
for k in pick:
    cy, cx = vy[k] * 8, vx[k] * 8
    ang = np.arctan2(dys[vy[k], vx[k]], dxs[vy[k], vx[k]]) + rng.normal(0, 0.9)   # cicatriz cruzada a las hebras
    Ls = rng.uniform(50, 150) * RES / 4096
    wob = rng.uniform(0.01, 0.05)
    tt = np.linspace(-0.5, 0.5, 48)
    px = cx + np.cos(ang) * tt * Ls + np.sin(ang) * np.sin(tt * 9 + k) * Ls * wob * 6
    py = cy + np.sin(ang) * tt * Ls - np.cos(ang) * np.sin(tt * 9 + k) * Ls * wob * 6
    r = int(Ls * 0.6) + 8
    y0, y1, x0, x1 = max(0, int(py.min()) - r), min(RES, int(py.max()) + r), max(0, int(px.min()) - r), min(RES, int(px.max()) + r)
    gy, gx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
    d = np.full(gy.shape, 1e9, np.float32)
    for i in range(len(tt)): d = np.minimum(d, np.hypot(gy - py[i], gx - px[i]))
    w = rng.uniform(1.8, 3.2) * RES / 4096
    scar[y0:y1, x0:x1] = np.maximum(scar[y0:y1, x0:x1], smooth(-d, -w, -w * 0.35).astype(np.float32))
scar *= valid * (1 - skin)
scar_soft = ndi.gaussian_filter(scar, 2.5)
log("cicatrices", int(len(pick)))
dirt = smooth(lf2 * 0.8 + lowfreq(200, RES, 14, 2) * 0.6, 0.3, 1.8) * (1 - 0.5 * skin)
matted = np.clip(up(ndi.gaussian_filter(matted_h, 3), RES) * 1.4 + smooth(lf3, 1.2, 2.4) * 0.5, 0, 1) * (1 - skin)

# ---------------------------------------------------------------- albedo (sRGB 8 bit; casi negro, marron-negro sutil)
tone = np.clip(0.5 + 0.35 * lowfreq(32, RES, 15, 2), 0, 1)[..., None]
warm = np.array([27, 20, 16], np.float32) / 255; cold = np.array([15, 15, 18], np.float32) / 255
base = warm * tone + cold * (1 - tone)
sf = np.clip(fine * 0.55 + lock * 0.35, -3, 3)
modu = np.clip(0.80 + 0.22 * sf, 0.38, 1.6)[..., None]
alb = base * modu * 1.3
alb = alb * (0.80 + 0.12 * np.clip(clump, -2, 2)[..., None])
# brillo muy sutil solo en las puntas de hebra mas altas
tipmask = smooth(fine, 1.2, 3.2)[..., None]
alb += tipmask * np.array([13, 10, 8], np.float32) / 255 * (1 - skin[..., None])
# apelmazado: pardo sucio y mate; suciedad: tierra desaturada
alb = alb * (1 - 0.55 * matted[..., None]) + matted[..., None] * 0.55 * np.array([30, 23, 18], np.float32) / 255 * (0.7 + 0.5 * np.clip(lock, -2, 2)[..., None] * 0.5)
alb = alb * (1 - 0.40 * dirt[..., None]) + 0.40 * dirt[..., None] * np.array([38, 31, 24], np.float32) / 255 * (0.6 + 0.3 * np.clip(fine, -2, 2)[..., None])
# piel: parte del albedo viejo, mas oscuro y con grano
alb0u = up(alb0, RES)
skin_col = np.clip(alb0u * 0.58, 0, 1) * (0.88 + 0.10 * np.clip(lowfreq(300, RES, 16, 1), -2, 2)[..., None])
alb = alb * (1 - skin[..., None]) + skin_col * skin[..., None]
# calva: piel gris-rosada oscura; cicatriz: tejido palido
bald_col = np.array([58, 44, 42], np.float32) / 255 * (0.85 + 0.12 * np.clip(fine, -2, 2)[..., None])
alb = alb * (1 - bald[..., None] * 0.92) + bald[..., None] * 0.92 * bald_col
scar_col = np.array([86, 66, 62], np.float32) / 255
alb = alb * (1 - scar_soft[..., None] * 0.85) + scar_soft[..., None] * 0.85 * scar_col
# ocultacion de raiz: AO viejo oscurece
ao0 = up(orm0[..., 0], RES)
alb *= (0.55 + 0.45 * ao0[..., None])
alb = np.clip(alb, 0, 1)
log("albedo medio fur %.1f /255" % (alb[valid & (skin < 0.1)].mean() * 255))

# ---------------------------------------------------------------- altura -> normal (OpenGL, Y+)
hgt = 0.55 * fine + 1.6 * lock * (0.5 + 0.5 * matted) + 1.0 * clump * 0.6
hgt = hgt * (1 - 0.8 * bald) * (1 - 0.6 * skin)
hgt = hgt - 3.2 * scar_soft + 1.1 * ndi.gaussian_filter(scar, 6.0) * 4
hgt = ndi.gaussian_filter(hgt, 0.6)
gy_, gx_ = np.gradient(hgt)
k = 0.55
nx = -gx_ * k; ny = gy_ * k       # fila crece hacia abajo = Y- en OpenGL
n0 = up(nrm0, RES) * 2 - 1
nx = nx + n0[..., 0]; ny = ny + n0[..., 1]
nz = np.sqrt(np.maximum(1 - nx ** 2 - ny ** 2, 0.05))
inv = 1 / np.sqrt(nx ** 2 + ny ** 2 + nz ** 2)
nrm = np.stack([nx * inv, ny * inv, nz * inv], -1) * 0.5 + 0.5
del gx_, gy_, hgt

# ---------------------------------------------------------------- ORM: R AO, G rugosidad variable alta, B 0
rough = 0.80 + 0.07 * np.clip(lowfreq(40, RES, 17, 2), -2, 2) - 0.07 * np.clip(fine, -2.5, 2.5) + 0.05 * np.clip(lock, -2, 2)
rough = rough + 0.10 * matted + 0.06 * dirt
rough = rough * (1 - skin) + (0.58 + 0.06 * np.clip(fine, -2, 2)) * skin
rough = rough * (1 - bald) + 0.60 * bald
rough = rough * (1 - scar_soft * 0.9) + 0.48 * scar_soft * 0.9
rough = np.clip(rough, 0.45, 0.99)
ao = np.clip(ao0 * (0.88 + 0.07 * np.clip(fine, -2, 2)) * (1 - 0.12 * matted), 0, 1)
orm = np.stack([ao, rough, np.zeros_like(ao)], -1)
log("rugosidad media %.2f" % rough[valid].mean())

# relleno de bordes (pad) para que los mipmaps no sangren
alb, nrm, orm = [f for f in fill_nearest([alb, nrm, orm], valid)] if False else (alb, nrm, orm)

def save_rgb(arr, name, to_dirs):
    im = Image.fromarray((np.clip(arr, 0, 1) * 255 + 0.5).astype(np.uint8), "RGB")
    for d in to_dirs:
        os.makedirs(d, exist_ok=True); im.save(os.path.join(d, name), optimize=False, compress_level=3)

os.makedirs(SRC2D, exist_ok=True)
save_rgb(alb, "tento_v31d_albedo.png", [TEX, SRC2D]); log("albedo guardado")
save_rgb(nrm, "tento_v31d_normal.png", [TEX, SRC2D]); log("normal guardado")
save_rgb(orm, "tento_v31d_orm.png", [TEX, SRC2D]); log("orm guardado")

# ---------------------------------------------------------------- mapas a 2048: tip, densidad, direccion, strand
def dn(a):  # RES -> H por promedio de bloques
    f = RES // H
    return a.reshape(H, f, H, f, *a.shape[2:]).mean((1, 3)) if f > 1 else a
bald_h, scar_h, dirt_h, matt_h = dn(bald), dn(scar_soft), dn(dirt), dn(matted)
fine_h = dn(fine)
skin_hh = skin_h

tip0 = load("tento_v31d_tip.png", "RGB")
tbase = np.array([32, 26, 23], np.float32) / 255
tsun = np.array([54, 43, 34], np.float32) / 255
mix = smooth(lowfreq(24, H, 21, 2), 0.9, 2.4)[..., None] * 0.55 + smooth(fine_h, 1.0, 2.6)[..., None] * 0.35
tip = tbase * (0.85 + 0.2 * np.clip(fine_h, -2, 2)[..., None]) * (1 - mix) + tsun * mix
tip = tip * (1 - 0.35 * dirt_h[..., None]) + 0.35 * dirt_h[..., None] * np.array([36, 29, 22], np.float32) / 255
tip = tip * (1 - bald_h[..., None]) + bald_h[..., None] * np.array([44, 34, 33], np.float32) / 255
tip = tip * (1 - skin_hh[..., None]) + skin_hh[..., None] * tip0
save_rgb(tip, "tento_v31d_tip.png", [TEX, SRC2D])

mod = np.clip((1 - bald_h) * (1 - 0.85 * scar_h) * (1 - 0.35 * skin_hh) * (1 - 0.10 * matt_h) * (0.85 + 0.15 * np.clip(lock_h, -2, 2) * 0.5 + 0.075), 0, 1)
den_old = den0[..., 0]
den_new = den0.copy(); den_new[..., 0] = np.clip(den_old * mod * 1.0, 0, 1)
im = Image.fromarray((den_new * 255 + 0.5).astype(np.uint8), "RGBA"); im.save(os.path.join(TEX, "tento_v31c_leg_density.png")); im.save(os.path.join(SRC2D, "tento_v31c_leg_density.png"))

# hairdens: densidad suave (0..1), sin grano; calvas/cicatrices a 0; piel baja
dsm = ndi.gaussian_filter(den_old, 5)
valid_d = valid_h & (den0[..., 0] > 0)
ref = np.percentile(dsm[valid_h], 95) + 1e-6
hd = np.clip(dsm / ref, 0, 1)
hd = np.maximum(hd, 0.35 * valid_h) * mod
hd = np.where(valid_h, hd * (1 - 0.8 * skin_hh), 0)
hd = np.clip(hd, 0, 1)
# hairdir: angulo en tangente (atan2(fy,fx)) -> [0,1]; 0 = fuera de isla
ang = np.arctan2(fy, fx)
hdir = np.where(valid_h, (ang / (2 * np.pi) + 0.5) * 0.99 + 0.01, 0)
strand = norm01(fine_h, 2, 98) * valid_h
for arr, nm in ((hd, "tento_t626_hairdens.png"), (hdir, "tento_t626_hairdir.png"), (strand, "tento_t626_strand.png")):
    im = Image.fromarray((np.clip(arr, 0, 1) * 255 + 0.5).astype(np.uint8), "L")
    im.save(os.path.join(TEX, nm)); im.save(os.path.join(SRC2D, nm))
log("mapas 2048 guardados; media densidad %.2f" % hd[valid_h].mean())

# hoja de depuracion (reducida)
def th(a, n=512):
    a = np.clip(a, 0, 1)
    if a.ndim == 2: a = np.stack([a] * 3, -1)
    return np.asarray(Image.fromarray((a * 255).astype(np.uint8)).resize((n, n), Image.LANCZOS))
sheet = np.concatenate([np.concatenate([th(np.clip(alb * 3, 0, 1)), th(nrm), th(orm)], 1),
                        np.concatenate([th(tip * 3), th(hd), th(strand)], 1)], 0)
Image.fromarray(sheet).save("C:/Users/usuario/AppData/Local/Temp/t626/new_tex_sheet.png")
log("fin")
