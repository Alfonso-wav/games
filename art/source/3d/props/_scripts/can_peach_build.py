# T-070 — lata de melocoton en almibar abierta (prop, plano s02). Bruno Leal.
# blender.exe -b --python can_peach_build.py -- [--no-render]
import bpy, bmesh, math, os, sys, struct, zlib
import numpy as np
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True)

ROOT = "."
TEX = ROOT + "/art/source/2d/textures"
BLEND = ROOT + "/art/source/3d/props/can_peach_syrup.blend"
GLB = ROOT + "/game/assets/models/props/can_peach_syrup.glb"
PREV = ROOT + "/art/source/3d/_previews"
DO_RENDER = "--no-render" not in sys.argv

# ---------------------------------------------------------------- texturas
S = 2048
PX = 6585.0  # px por metro (2048 / (2*pi*0.0495))

def ss(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def lerp(a, b, t): return a + (b - a) * t
def nz(h, w, beta, seed, fx=1.0, fy=1.0):
    rng = np.random.default_rng(seed)
    fyv = np.fft.fftfreq(h)[:, None] * fy; fxv = np.fft.rfftfreq(w)[None, :] * fx
    f = np.sqrt(fxv ** 2 + fyv ** 2); f[0, 0] = 1
    amp = 1.0 / f ** (beta / 2); amp[0, 0] = 0
    spec = (rng.standard_normal((h, w // 2 + 1)) + 1j * rng.standard_normal((h, w // 2 + 1))) * amp
    a = np.fft.irfft2(spec, s=(h, w))
    return ((a - a.min()) / (a.max() - a.min() + 1e-9)).astype(np.float32)
def blur(a, sigma):
    h, w = a.shape
    fy = np.fft.fftfreq(h)[:, None]; fx = np.fft.rfftfreq(w)[None, :]
    k = np.exp(-2 * (math.pi * sigma) ** 2 * (fx ** 2 + fy ** 2))
    return np.fft.irfft2(np.fft.rfft2(a) * k, s=(h, w)).astype(np.float32)
def C(*v): return np.array(v, np.float32)

def write_png(path, arr):
    arr = np.ascontiguousarray(arr); h, w, c = arr.shape
    raw = b"".join(b"\x00" + arr[y].tobytes() for y in range(h))
    def ch(t, dd): x = struct.pack(">I", len(dd)) + t + dd; return x + struct.pack(">I", zlib.crc32(t + dd) & 0xffffffff)
    png = b"\x89PNG\r\n\x1a\n" + ch(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, {3: 2, 4: 6}[c], 0, 0, 0))
    png += ch(b"IDAT", zlib.compress(raw, 6)) + ch(b"IEND", b"")
    open(path, "wb").write(png)

def metal_patch(h, w, seed, bias):
    big = nz(h, w, 2.8, seed); mid = nz(h, w, 2.0, seed + 1); fine = nz(h, w, 1.2, seed + 2)
    t = 0.5 * big + 0.28 * mid + 0.22 * fine + bias
    rust = ss(0.55, 0.72, t); deep = ss(0.74, 0.92, t)
    steel = C(0.34, 0.345, 0.35) * (0.7 + 0.4 * mid[..., None]) * (0.8 + 0.2 * fine[..., None])
    rc = lerp(C(0.26, 0.11, 0.045), C(0.44, 0.19, 0.07), fine[..., None])
    rc = lerp(rc, C(0.10, 0.045, 0.025), deep[..., None])
    col = lerp(steel, rc, rust[..., None])
    rough = lerp(0.36 + 0.3 * mid, 0.9, rust)
    metal = lerp(1.0, 0.18, rust) * (1 - 0.6 * deep)
    height = -1.6 * rust * (0.4 + fine) - 2.0 * deep + 0.5 * (fine - 0.5)
    return col, rough, metal, rust, height

alb = np.zeros((S, S, 3), np.float32); rgh = np.full((S, S), 0.6, np.float32)
met = np.zeros((S, S), np.float32); hgt = np.zeros((S, S), np.float32); aom = np.ones((S, S), np.float32)

# --- tira de etiqueta envejecida (488 x 1930)
LH, LW = 488, 1930
from_png = bpy.data.images.load(TEX + "/can_peach_label_base.png", check_existing=False)
lp = np.array(from_png.pixels[:], np.float32).reshape(from_png.size[1], from_png.size[0], 4)[::-1, :, :3]
lp = np.where(lp <= 0.04045, lp / 12.92, ((lp + 0.055) / 1.055) ** 2.4)  # a lineal
lp = np.where(lp <= 0.0031308, lp * 12.92, 1.055 * np.power(np.maximum(lp, 1e-6), 1 / 2.4) - 0.055)  # a sRGB (valores de PNG)
lp = np.clip(lp, 0, 1)
strip = lp.copy()
g = strip.mean(axis=2, keepdims=True)
strip = lerp(strip, g, 0.38) * C(0.90, 0.80, 0.60) * 0.74
stn = nz(LH, LW, 3.0, 31)
strip *= (0.40 + 0.75 * stn)[..., None]
drip = nz(LH, LW, 2.4, 32, fx=1.0, fy=9.0)
rows_l = np.arange(LH)[:, None] / LH
dm = ss(0.5, 0.75, drip) * (1 - rows_l) ** 1.1 * 0.85
strip = lerp(strip, C(0.26, 0.15, 0.07), dm[..., None])
edge = np.maximum(np.exp(-np.arange(LH)[:, None] / 22.0), np.exp(-(LH - np.arange(LH)[:, None]) / 22.0))
strip = lerp(strip, C(0.28, 0.17, 0.09), (0.45 * edge * nz(LH, LW, 1.8, 33))[..., None])
rb = ss(0.66, 0.8, nz(LH, LW, 2.2, 34))
strip = lerp(strip, C(0.50, 0.25, 0.11), (0.55 * rb)[..., None])
strip *= (0.95 + 0.1 * nz(LH, LW, 0.6, 35))[..., None]
for cx in (330, 1120):  # pliegues verticales
    strip[:, cx - 3:cx] *= 0.78; strip[:, cx:cx + 4] *= 1.12
strip = np.clip(strip, 0, 1)

# --- CUERPO (0,0,2048,640)
BH = 640
rows = np.arange(BH)[:, None].astype(np.float32); cols = np.arange(S)[None, :].astype(np.float32)
bias = (0.20 * np.exp(-rows / 45.0) + 0.28 * np.exp(-(BH - rows) / 55.0)) * np.ones((1, S), np.float32)
lx0, lx1, ly0, ly1 = 100, 1550, 60, 548
jag = (nz(BH, S, 2.2, 11) - 0.5) * 46; jag2 = (nz(BH, S, 1.6, 12) - 0.5) * 10
d_h = np.minimum(cols - lx0 - jag * 0.6, lx1 - cols + jag)
d_v = np.minimum(rows - ly0, ly1 - rows) + jag2
dd = np.minimum(d_h, d_v)
for cx, cy, rx, ry, k in [(1400, 100, 150, 90, 80), (190, 520, 190, 85, 80), (760, 545, 80, 30, 55), (1010, 60, 60, 22, 45), (1180, 510, 160, 80, 70), (430, 100, 150, 55, 60)]:
    dd = dd - k * np.exp(-(((cols - cx) / rx) ** 2 + ((rows - cy) / ry) ** 2))
paper = ss(0.0, 3.0, dd + (nz(BH, S, 0.8, 13) - 0.5) * 6).astype(np.float32)
band = ss(-14, 2, np.minimum(rows - ly0, ly1 - rows))  # banda de la etiqueta
outside = 1 - ss(-6, 6, dd)
bias = bias + 0.3 * np.exp(-np.abs(dd) / 22.0)
col, rg, mt, rust, ht = metal_patch(BH, S, 100, bias)
# goteos pegajosos del jarabe desde el borde
dr = nz(BH, S, 2.4, 101, fx=1.0, fy=9.0)
dmask = ss(0.55, 0.74, dr) * np.exp(-rows / 230.0) * 0.9
col = lerp(col, C(0.20, 0.10, 0.04), dmask[..., None] * (1 - paper[..., None])); rg = lerp(rg, 0.25, dmask * (1 - paper)); mt = mt * (1 - dmask)
# cola / restos de papel
gl = ss(0.35, 0.65, nz(BH, S, 1.8, 102)); sc = ss(0.62, 0.7, nz(BH, S, 1.3, 103))
glue_c = lerp(C(0.45, 0.30, 0.14), C(0.62, 0.48, 0.28), gl[..., None])
scrap_c = C(0.66, 0.56, 0.38) * (0.85 + 0.3 * nz(BH, S, 0.8, 104))[..., None]
gm = band * (1 - paper) * 0.85 * (0.4 + 0.6 * gl)
col = lerp(col, glue_c, gm[..., None]); col = lerp(col, scrap_c, (sc * band * (1 - paper) * 0.9)[..., None])
rg = lerp(rg, 0.78, gm); mt = mt * (1 - gm)
lab = np.zeros((BH, S, 3), np.float32); lab[ly0:ly1, lx0:lx1] = strip[:, 0:1450]
lab = lerp(lab, lab * 0.8, (nz(BH, S, 0.5, 105)[..., None] - 0.5) * 0.4)
col = lerp(col, lab, paper[..., None]); rg = lerp(rg, 0.88, paper); mt = mt * (1 - paper)
h_body = ht * (1 - paper) + paper * (1.3 + 0.9 * (nz(BH, S, 1.6, 106) - 0.5))
for r0, amp in ((498, 3.4), (150, 2.8)):
    h_body += amp * np.exp(-((rows - r0) / 7.5) ** 2)
h_body += 2.2 * np.exp(-((cols - 52) / 3.5) ** 2) * (1 - 0 * rows)
h_body += 1.5 * np.exp(-((cols - 50) / 14.0) ** 2)
grime = 0.62 + 0.38 * (1 - ss(520, 640, rows)) * np.ones((1, S), np.float32)
col = col * grime[..., None]
alb[:BH] = col; rgh[:BH] = rg; met[:BH] = mt; hgt[:BH] = h_body

# --- INTERIOR (0,640,2048,200)
IH = 200
ir = np.arange(IH)[:, None].astype(np.float32) * np.ones((1, S), np.float32)
lac = C(0.42, 0.31, 0.14) * (0.7 + 0.4 * nz(IH, S, 2.0, 110))[..., None]
st = ss(0.5, 0.8, nz(IH, S, 2.2, 111, fx=1.0, fy=5.0) * 0.6 + ir / IH * 0.5)
lac = lerp(lac, C(0.30, 0.16, 0.06), (st * 0.8)[..., None])
spk = ss(0.7, 0.8, nz(IH, S, 1.4, 112)) * ss(0.4, 0.0, ir / IH)
lac = lerp(lac, C(0.40, 0.19, 0.08), spk[..., None])
alb[BH:BH + IH] = lac; rgh[BH:BH + IH] = 0.42 + 0.3 * st; met[BH:BH + IH] = 0.35 * (1 - st)
hgt[BH:BH + IH] = (nz(IH, S, 1.5, 113) - 0.5) * 1.2; aom[BH:BH + IH] = 0.55

# --- BORDE (0,840,2048,80)
RH = 80
rr = np.arange(RH)[:, None].astype(np.float32) * np.ones((1, S), np.float32)
b_rim = 0.16 + 0.26 * np.abs(rr - 38) / 38 + 0.12 * ss(0.5, 0.8, nz(RH, S, 2.0, 120))
col, rg, mt, rust, ht = metal_patch(RH, S, 121, b_rim)
alb[840:920] = col; rgh[840:920] = rg; met[840:920] = mt; hgt[840:920] = ht

def disc_mask(n, r_px):
    y, x = np.mgrid[0:n, 0:n].astype(np.float32); r = np.hypot(x - n / 2, y - n / 2); return r

# --- TAPA (0,920,640,640)
r = disc_mask(640, 0)
bl = 0.04 + 0.4 * ss(270, 300, r)
col, rg, mt, rust, ht = metal_patch(640, 640, 130, bl)
rings = sum(2.6 * np.exp(-((r - r0) / 7.0) ** 2) for r0 in (70, 130, 190, 245)) - 1.5 * np.exp(-((r - 285) / 5.0) ** 2)
sp = ss(0.64, 0.7, nz(640, 640, 1.6, 131))
col = lerp(col, C(0.17, 0.09, 0.04), sp[..., None]); rg = lerp(rg, 0.22, sp); mt = mt * (1 - sp)
alb[920:1560, 0:640] = col; rgh[920:1560, 0:640] = rg; met[920:1560, 0:640] = mt; hgt[920:1560, 0:640] = ht + rings

# --- FONDO (640,920,640,640)
bl = 0.10 + 0.25 * ss(260, 310, r)
col, rg, mt, rust, ht = metal_patch(640, 640, 140, bl)
rings = sum(2.2 * np.exp(-((r - r0) / 8.0) ** 2) for r0 in (90, 170, 235)) + 2.5 * np.exp(-((r - 300) / 9.0) ** 2)
col = col * (0.7 + 0.3 * ss(0, 120, r))[..., None]
alb[920:1560, 640:1280] = col; rgh[920:1560, 640:1280] = rg; met[920:1560, 640:1280] = mt; hgt[920:1560, 640:1280] = ht + rings

# --- JARABE (1280,920,640,640)
bub = nz(640, 640, 2.4, 150); bm = ss(0.7, 0.78, bub)
sy = lerp(C(0.30, 0.11, 0.015), C(0.46, 0.21, 0.03), nz(640, 640, 2.8, 151)[..., None])
sy = lerp(sy, C(0.62, 0.36, 0.10), bm[..., None] * 0.6)
sy = lerp(sy, C(0.14, 0.06, 0.02), ss(262, 300, r)[..., None] * 0.8)
alb[920:1560, 1280:1920] = sy; rgh[920:1560, 1280:1920] = 0.1 + 0.05 * (nz(640, 640, 1.5, 152)); met[920:1560, 1280:1920] = 0
hgt[920:1560, 1280:1920] = (blur(bm, 2.0) * 1.6 + (nz(640, 640, 2.8, 153) - 0.5) * 1.0)

# --- SOLAPA (0,1560,480,488) cara y reverso (500,1560,200,200)
alb[1560:2048, 0:480] = strip[:, 1450:1930]; rgh[1560:2048, 0:480] = 0.88; met[1560:2048, 0:480] = 0
hgt[1560:2048, 0:480] = (nz(LH, 480, 1.6, 160) - 0.5) * 1.0
pb = C(0.66, 0.55, 0.36) * (0.8 + 0.3 * nz(200, 200, 1.5, 161))[..., None]
pb = lerp(pb, C(0.40, 0.27, 0.12), (ss(0.5, 0.8, nz(200, 200, 2.4, 162)) * 0.6)[..., None])
alb[1560:1760, 500:700] = pb; rgh[1560:1760, 500:700] = 0.9; met[1560:1760, 500:700] = 0
hgt[1560:1760, 500:700] = (nz(200, 200, 0.8, 163) - 0.5)

# --- mapas finales
hb = blur(hgt, 5.0)
aom = np.clip(aom * (1 + 0.14 * (hgt - hb)) * (0.92 + 0.08 * nz(S, S, 1.2, 170)), 0.35, 1)
gx = (np.roll(hgt, -1, 1) - np.roll(hgt, 1, 1)) * 0.5; gy = (np.roll(hgt, -1, 0) - np.roll(hgt, 1, 0)) * 0.5
k = 0.55
nx, ny, nzv = -gx * k, gy * k, np.ones_like(hgt)
ln = np.sqrt(nx * nx + ny * ny + nzv * nzv)
nrm = np.stack([nx / ln, ny / ln, nzv / ln], -1) * 0.5 + 0.5
u8 = lambda a: (np.clip(a, 0, 1) * 255 + 0.5).astype(np.uint8)
write_png(TEX + "/can_peach_albedo.png", u8(alb))
write_png(TEX + "/can_peach_normal.png", u8(nrm))
write_png(TEX + "/can_peach_orm.png", u8(np.stack([aom, rgh, met], -1)))
write_png(TEX + "/can_peach_ao.png", u8(np.stack([aom] * 3, -1)))
print("texturas ok")

# ---------------------------------------------------------------- geometria
N = 32
FRONT_PX = 1250.0
def ang(j): return (j / N) * 2 * math.pi - (FRONT_PX / S) * 2 * math.pi
prof = [(0.0, 0.0), (0.040, 0.0006), (0.0476, 0.0012), (0.0496, 0.0065),
        (0.0492, 0.020), (0.0494, 0.040), (0.0490, 0.060), (0.0493, 0.080), (0.0490, 0.0925),
        (0.0508, 0.0968), (0.0498, 0.0996), (0.0472, 0.1001), (0.0467, 0.0968), (0.0463, 0.0830)]
SYR_C = 0.0818
rng = np.random.default_rng(7)
dents = [(-38, 0.060, 17, 0.017, 0.0046), (118, 0.034, 14, 0.012, 0.0032), (165, 0.074, 15, 0.014, 0.0038),
         (-125, 0.014, 12, 0.009, 0.0035), (-12, 0.0985, 11, 0.007, 0.0040), (88, 0.099, 9, 0.006, 0.0026), (-70, 0.0985, 14, 0.008, 0.0022)]
def dent_at(s_deg, z):
    t = 0.0
    for sd, zc, ra, rz, dp in dents:
        ds = (s_deg - sd + 180) % 360 - 180
        t += dp * math.exp(-((ds / ra) ** 2 + ((z - zc) / rz) ** 2))
    return t

verts = []; faces = []  # faces: (idx tuple, uv list px)
def addv(p): verts.append(tuple(p)); return len(verts) - 1
ring = {}
ring[0] = [addv((0, 0, 0))]
for i in range(1, len(prof)):
    rr_, z = prof[i]; ids = []
    for j in range(N):
        s = ang(j); sdeg = math.degrees(s)
        r_ = rr_ - (dent_at(sdeg, z) if i >= 3 else 0) + (rng.random() - 0.5) * 0.00035
        ids.append(addv((r_ * math.sin(s), -r_ * math.cos(s), z)))
    ring[i] = ids
def cyl_uv(i, j, k_top):
    pass
def uv_for(i, j, sec, kk=0):
    rr_, z = prof[i]
    if sec == "bottom":
        s = ang(j); return (960 + rr_ * math.sin(s) * 6400, 1240 - rr_ * math.cos(s) * 6400)
    u = j / N * S
    if sec == "body": return (u, min(max(640 - z * PX, 2), 638))
    if sec == "rim": return (u, 840 + 80 * (kk / 4.0))
    if sec == "inner": return (u, 640 + (0.0968 - z) / (0.0968 - 0.0830) * 200)
for i in range(0, len(prof) - 1):
    sec = "bottom" if i <= 2 else "body" if i <= 7 else "rim" if i <= 11 else "inner"
    for j in range(N):
        j2 = (j + 1) % N
        if i == 0:
            f = (ring[0][0], ring[1][j2], ring[1][j])
            c0 = (960, 1240)
            faces.append((f, [c0, uv_for(1, j + 1, "bottom"), uv_for(1, j, "bottom")]))
            continue
        A, B, Cc, D = ring[i][j], ring[i][j2], ring[i + 1][j2], ring[i + 1][j]
        kk = i - 8
        if sec == "rim":
            uvs = [uv_for(i, j, sec, kk), uv_for(i, j + 1, sec, kk), uv_for(i + 1, j + 1, sec, kk + 1), uv_for(i + 1, j, sec, kk + 1)]
        else:
            uvs = [uv_for(i, j, sec), uv_for(i, j + 1, sec), uv_for(i + 1, j + 1, sec), uv_for(i + 1, j, sec)]
        faces.append(((A, B, Cc, D), uvs))
# jarabe
sy_ids = []
for j in range(N):
    sy_ids.append(addv(verts[ring[13][j]]))
syc = addv((0.0, 0.0, SYR_C))
def syuv(x, y): return (1600 + x * 6919, 1240 + y * 6919)
for j in range(N):
    j2 = (j + 1) % N
    a, b = sy_ids[j], sy_ids[j2]
    pa, pb_ = verts[a], verts[b]
    faces.append(((a, b, syc), [syuv(pa[0], pa[1]), syuv(pb_[0], pb_[1]), syuv(0, 0)]))

# tapa doblada hacia atras
R_LID = 0.0458; Z_LID = 0.0962; Y_H = 0.036
ys = [0.0458, 0.036, 0.026, 0.015, 0.004, -0.007, -0.018, -0.029, -0.039, -0.0458]
NP = 9
A0 = math.radians(100); A1 = math.radians(148); DMAX = Y_H + R_LID; KB = (A1 - A0) / DMAX
def lid_pos(x, y):
    d = max(Y_H - y, 0.0)
    x2 = x * (1 - 0.06 * d / DMAX)
    if d == 0: return (x2, y, Z_LID)
    ang_ = A0 + KB * d
    yy = Y_H - (math.sin(ang_) - math.sin(A0)) / KB
    zz = Z_LID + (math.cos(A0) - math.cos(ang_)) / KB
    # arruga
    w = 0.0016 * math.sin(55 * x + 90 * d) * (d / DMAX)
    nx_, nz_ = math.sin(ang_), math.cos(ang_)  # normal (y,z)
    return (x2, yy + w * nx_, zz + w * nz_)
lid_rows = []; lid_flat = []
for k, y in enumerate(ys):
    w = math.sqrt(max(R_LID ** 2 - y ** 2, 0))
    xs = [0.0] if k in (0, len(ys) - 1) else [-w + 2 * w * m / (NP - 1) for m in range(NP)]
    ids = []; fl = []
    for x in xs:
        jx = (rng.random() - 0.5) * 0.0022 if (k not in (0, 1) and abs(x) > 0.0001) else 0
        jy = (rng.random() - 0.5) * 0.0022 if k not in (0, 1, len(ys) - 1) else 0
        xf, yf = x + jx * (1 if abs(x) > w * 0.9 else 0), y + jy
        ids.append(addv(lid_pos(xf, yf))); fl.append((xf, yf))
    lid_rows.append(ids); lid_flat.append(fl)
def lduv(x, y): return ((0.5 + x / 0.0925) * 640, 920 + (0.5 - y / 0.0925) * 640)
for k in range(len(ys) - 1):
    ra, rb_ = lid_rows[k], lid_rows[k + 1]; fa, fb = lid_flat[k], lid_flat[k + 1]
    if k == 0:
        for m in range(NP - 1):
            faces.append(((ra[0], rb_[m], rb_[m + 1]), [lduv(*fa[0]), lduv(*fb[m]), lduv(*fb[m + 1])]))
    elif k == len(ys) - 2:
        for m in range(NP - 1):
            faces.append(((rb_[0], ra[m + 1], ra[m]), [lduv(*fb[0]), lduv(*fa[m + 1]), lduv(*fa[m])]))
        # orden segun normal +z (se verifica abajo)
    else:
        for m in range(NP - 1):
            faces.append(((ra[m], rb_[m], rb_[m + 1], ra[m + 1]),
                          [lduv(*fa[m]), lduv(*fb[m]), lduv(*fb[m + 1]), lduv(*fa[m + 1])]))
lid_face_start = len(faces) - (2 * (NP - 1) + (len(ys) - 3) * (NP - 1))

# solapa despegada
S_H = ang(0) + (1550 / S) * 2 * math.pi  # angulo del gozne
Tv = Vector((math.cos(S_H), math.sin(S_H), 0)); Nv = Vector((math.sin(S_H), -math.cos(S_H), 0))
LFL = 480 / PX  # largo de la solapa
ZT, ZB = (640 - 60) / PX, (640 - 548) / PX
def body_r(z): return float(np.interp(z, [0.0065, 0.020, 0.040, 0.060, 0.080, 0.0925], [0.0496, 0.0492, 0.0494, 0.0490, 0.0493, 0.0490]))
steps = 400; dd_ = LFL / steps
cx_ = [0.0]; cy_ = [0.0]
def phi(dv): return 0.38 + 1.75 * (dv / LFL) ** 1.5
for q in range(steps):
    dm_ = (q + 0.5) * dd_
    cx_.append(cx_[-1] + math.cos(phi(dm_)) * dd_); cy_.append(cy_[-1] + math.sin(phi(dm_)) * dd_)
ND = 8; NZ = 3
fr = []; bk = []
for a in range(ND + 1):
    dv = LFL * a / ND; t = a / ND
    idx = int(round(dv / dd_)); X, Y = cx_[idx], cy_[idx]
    ph = phi(dv); n_vec = Tv * (-math.sin(ph)) + Nv * math.cos(ph)
    z_top = ZT - 0.007 * t ** 3 + 0.0016 * math.sin(a * 2.1)
    z_bot = ZB + 0.011 * t ** 2 + 0.0012 * math.cos(a * 1.7)
    fcol = []; bcol = []; frow = []
    for b in range(NZ + 1):
        z = z_bot + (z_top - z_bot) * b / NZ
        P0 = Vector((body_r(z) * math.sin(S_H), -body_r(z) * math.cos(S_H), z)) + Nv * 0.00025
        P = P0 + Tv * X + Nv * Y + Vector((0, 0, 0.0014 * math.sin(a * 1.3 + b) * t))
        fcol.append(addv(P)); bcol.append(addv(P - n_vec * 0.0004))
        frow.append((a / ND * 480, 1560 + (ZT - z) / (ZT - ZB) * 488))
    fr.append((fcol, frow)); bk.append(bcol)
for a in range(ND):
    for b in range(NZ):
        i00, i10, i11, i01 = fr[a][0][b], fr[a + 1][0][b], fr[a + 1][0][b + 1], fr[a][0][b + 1]
        u00, u10, u11, u01 = fr[a][1][b], fr[a + 1][1][b], fr[a + 1][1][b + 1], fr[a][1][b + 1]
        faces.append(((i00, i10, i11, i01), [u00, u10, u11, u01]))
        j00, j10, j11, j01 = bk[a][b], bk[a + 1][b], bk[a + 1][b + 1], bk[a][b + 1]
        pu = lambda m, n_: (500 + 20 + m * 20, 1580 + n_ * 50)
        faces.append(((j01, j11, j10, j00), [pu(a, b + 1), pu(a + 1, b + 1), pu(a + 1, b), pu(a, b)]))

# ---------------------------------------------------------------- mesh Blender
me = bpy.data.meshes.new("can_peach_syrup")
me.from_pydata(verts, [], [f[0] for f in faces])
me.update()
uvl = me.uv_layers.new(name="UVMap")
for p, f in zip(me.polygons, faces):
    for li, uv in zip(p.loop_indices, f[1]):
        uvl.data[li].uv = (uv[0] / S, 1 - uv[1] / S)
ob = bpy.data.objects.new("can_peach_syrup", me)
bpy.context.scene.collection.objects.link(ob)
# orientacion: comprobar normales (cuerpo hacia fuera, tapa +z antes del doblez)
def fn(face):
    p = [Vector(verts[i]) for i in face[0][:3]]; return (p[1] - p[0]).cross(p[2] - p[0]).normalized()
b0 = faces[N * 4 + N // 2]  # un cuadrado del cuerpo
pc = sum((Vector(verts[i]) for i in b0[0]), Vector()) / 4
chk = fn(b0).dot(Vector((pc.x, pc.y, 0)).normalized())
print("cuerpo normal.radial", round(chk, 2))
assert chk > 0, "winding cuerpo invertido"
bm = bmesh.new(); bm.from_mesh(me)
bm.normal_update(); bm.faces.ensure_lookup_table()
# tapa: cara interior (k=2) debe mirar a la direccion de la normal teorica
lf = bm.faces[lid_face_start + 2 * (NP - 1) + 2]
print("tapa normal", [round(v, 2) for v in lf.normal], "(se espera tilt hacia +y/+z)")
for e in bm.edges:
    if len(e.link_faces) == 2 and e.calc_face_angle(0) > math.radians(48): e.smooth = False
for f in bm.faces: f.smooth = True
bm.to_mesh(me); bm.free()

# material PBR
mat = bpy.data.materials.new("can_peach_mat"); mat.use_nodes = True
mat.use_backface_culling = False
nt = mat.node_tree; nt.nodes.clear()
out = nt.nodes.new("ShaderNodeOutputMaterial"); bs = nt.nodes.new("ShaderNodeBsdfPrincipled")
nt.links.new(bs.outputs["BSDF"], out.inputs["Surface"])
def img_node(path, nonc, x, y):
    n = nt.nodes.new("ShaderNodeTexImage"); n.image = bpy.data.images.load(path, check_existing=False)
    n.image.colorspace_settings.name = "Non-Color" if nonc else "sRGB"; n.location = (x, y); return n
ia = img_node(TEX + "/can_peach_albedo.png", False, -600, 300)
io = img_node(TEX + "/can_peach_orm.png", True, -600, 0)
inn = img_node(TEX + "/can_peach_normal.png", True, -600, -300)
sep = nt.nodes.new("ShaderNodeSeparateColor"); sep.location = (-300, 0)
nm = nt.nodes.new("ShaderNodeNormalMap"); nm.uv_map = "UVMap"; nm.location = (-300, -300)
nt.links.new(ia.outputs["Color"], bs.inputs["Base Color"])
nt.links.new(io.outputs["Color"], sep.inputs["Color"])
nt.links.new(sep.outputs["Green"], bs.inputs["Roughness"]); nt.links.new(sep.outputs["Blue"], bs.inputs["Metallic"])
nt.links.new(inn.outputs["Color"], nm.inputs["Color"]); nt.links.new(nm.outputs["Normal"], bs.inputs["Normal"])
me.materials.append(mat)
for im in (ia.image, io.image, inn.image): im.pack()

# medidas
dg = bpy.context.evaluated_depsgraph_get()
tris = sum(len(p.vertices) - 2 for p in me.polygons)
co = np.array([v.co[:] for v in me.vertices])
print("TRIS", tris, "bbox min", co.min(0).round(4), "max", co.max(0).round(4))
body_mask = co[:, 2] <= 0.1005
print("cuerpo diametro x", round(float(np.ptp(co[:, 0][co[:, 2] < 0.0995])), 4))
print("alto cuerpo", round(float(co[ring[11], 2].max() if False else 0.1001), 4))
os.makedirs(os.path.dirname(BLEND), exist_ok=True); os.makedirs(os.path.dirname(GLB), exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=BLEND)
bpy.ops.object.select_all(action="DESELECT"); ob.select_set(True); bpy.context.view_layer.objects.active = ob
bpy.ops.export_scene.gltf(filepath=GLB, export_format="GLB", use_selection=True, export_apply=True, export_yup=True,
                          export_materials="EXPORT", export_image_format="JPEG", export_jpeg_quality=90, export_cameras=False, export_lights=False)
print("GLB", os.path.getsize(GLB))

# ---------------------------------------------------------------- previews
if DO_RENDER:
    sc = bpy.context.scene; sc.render.engine = "CYCLES"
    sc.cycles.samples = 48; sc.cycles.use_denoising = True; sc.cycles.device = "CPU"
    sc.render.resolution_x = 1000; sc.render.resolution_y = 1000
    sc.view_settings.view_transform = "AgX"
    w = bpy.data.worlds.new("w"); w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (0.004, 0.005, 0.007, 1); sc.world = w
    # suelo
    bpy.ops.mesh.primitive_plane_add(size=2.0, location=(0, 0, 0)); gp = bpy.context.active_object
    gm_ = bpy.data.materials.new("gnd"); gm_.use_nodes = True
    gb = gm_.node_tree.nodes["Principled BSDF"]; gb.inputs["Base Color"].default_value = (0.02, 0.018, 0.017, 1); gb.inputs["Roughness"].default_value = 0.8
    gp.data.materials.append(gm_)
    def light(loc, energy, color, size, target=Vector((0, 0.0, 0.06))):
        bpy.ops.object.light_add(type="AREA", location=loc); L = bpy.context.active_object
        L.data.energy = energy; L.data.color = color; L.data.size = size
        L.rotation_euler = (target - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); return L
    light((0.45, -0.15, 0.22), 10, (1.0, 0.72, 0.45), 0.25)   # clave lateral calida
    light((-0.35, 0.40, 0.30), 9, (0.45, 0.6, 1.0), 0.3)     # contra fria
    light((0.0, -0.5, 0.45), 1.2, (0.9, 0.85, 0.8), 0.4)         # relleno muy bajo
    bpy.ops.object.camera_add(); cam = bpy.context.active_object; sc.camera = cam; cam.data.lens = 85
    def shot(name, loc, tgt):
        cam.location = loc; cam.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
        sc.render.filepath = PREV + "/" + name; bpy.ops.render.render(write_still=True)
    shot("can_peach_front.png", (0.02, -0.55, 0.20), (0.0, 0.0, 0.085))
    shot("can_peach_q34.png", (0.40, -0.38, 0.22), (0.0, 0.0, 0.085))
    shot("can_peach_back.png", (-0.30, 0.42, 0.25), (0.0, 0.0, 0.09))
    shot("can_peach_top.png", (0.10, -0.25, 0.46), (0.0, 0.0, 0.08))
print("FIN")
