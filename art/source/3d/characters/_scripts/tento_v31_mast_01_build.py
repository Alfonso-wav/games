# tento_v31_mast_01_build.py - T-037.A14cc / Bruno. Telescopic beacon mast of Tento (2 sections, collar, contera, grip tape, burnt flag, one broken neon).
#   blender -b --python tento_v31_mast_01_build.py          (starts from the empty default scene; saves a NEW file, never touches rigs)
# Out: art/source/3d/characters/tento_v31_mast.blend (mesh Tento_mast + armature Tento_mast_rig with mast_root/mast_ext/mast_flag),
#      art/source/2d/textures/tento_v31_mast_{albedo,orm,emit}.png (512), _scripts/tento_v31_mast_bones.json (for tento_v31_mast_merge.py).
# REST STATE = FOLDED inside the quiver (axis of the bone 'quiver' from tento_v31_props_bones.json, base at +0.0 m on the axis).
# Deploy: mast_ext slides +0.67 m along its own Y (local loc.y = +0.67). Total deployed length = 0.72 + 0.78 - 0.05 overlap = 1.45 m.
# Furled flag in idle: pose mast_flag scale (0.22, 0.15, 1.0) (bone X = width, Y = length, Z = depth).
import bpy, bmesh, math, random, json, os
import numpy as np
from mathutils import Vector, Matrix

D = './art/source/3d/characters'
TEX = './art/source/2d/textures'
LOG = open('./art/source/3d/characters/_scripts/tento_v31_mast_build.log', 'w', encoding='utf-8')
def P(*a):
    s = ' '.join(str(x) for x in a); print(s, flush=True); LOG.write(s + '\n'); LOG.flush()

R = random.Random(14)
W = {'mast_root': 0, 'mast_ext': 1, 'mast_flag': 2}
LOW_L, UP_L, SLIDE = 0.82, 0.88, 0.77   # A14hh: total 1.65 m (overlap 0.05); LOW_L/UP_L +0.10 each, SLIDE +0.10 to keep the overlap
BAR_Z, BAR_Y = 0.842, -0.06           # crossbar height in the upper tube frame, and its offset to the FRONT (-Y local)
# UV bands in the 512 atlas (v0, v1), u 0..1
BANDS = {'steel': (0.77, 0.99), 'brass': (0.65, 0.75), 'tape': (0.525, 0.63), 'neon': (0.47, 0.505), 'cloth': (0.01, 0.45)}

# ---- local frame from the quiver bone
qb = json.load(open(D + '/_scripts/tento_v31_props_bones.json'))['bones']['quiver']
qh, qt = Vector(qb['head']), Vector(qb['tail'])
Zl = (qt - qh).normalized()
Xl = (Vector((1, 0, 0)) - Vector((1, 0, 0)).dot(Zl) * Zl).normalized()
Yl = Zl.cross(Xl)
B = qh + Zl * 0.15     # folded: base 0.23 m up the quiver axis so the grip (asa) shows >= 0.25 m above the mouth (mouth ~ a 0.625)
MW = Matrix(((Xl.x, Yl.x, Zl.x, B.x), (Xl.y, Yl.y, Zl.y, B.y), (Xl.z, Yl.z, Zl.z, B.z), (0, 0, 0, 1)))
P('FRAME B', tuple(round(x, 3) for x in B), 'Z', tuple(round(x, 3) for x in Zl), 'X', tuple(round(x, 3) for x in Xl), 'Y', tuple(round(x, 3) for x in Yl))

bm = bmesh.new()
dl = bm.verts.layers.deform.verify()
uvl = bm.loops.layers.uv.verify()
tri_count = {}

def setw(v, g, w=1.0):
    v[dl][W[g]] = w

def band_uv(band, u, v):
    v0, v1 = BANDS[band]
    return Vector((0.01 + 0.98 * u, v0 + (v1 - v0) * v))

def mk_face(verts, uvs, smooth, part):
    f = bm.faces.new(verts); f.smooth = smooth
    for lp, uv in zip(f.loops, uvs): lp[uvl].uv = uv
    tri_count[part] = tri_count.get(part, 0) + len(verts) - 2
    return f

def lathe(part, grp, band, prof, nseg, xf=None, bend=0.0, bend_ax=0, noise=0.0, cap0=False, cap1=False, dents=0):
    zmin, zmax = prof[0][0], prof[-1][0]; L = (zmax - zmin) or 1.0
    rings = []
    dent_set = set()
    for _ in range(dents): dent_set.add((R.randint(2, max(2, len(prof) - 3)), R.randrange(nseg)))
    for i, (z, r) in enumerate(prof):
        t = (z - zmin) / L; c = bend * math.sin(math.pi * t); ring = []
        for k in range(nseg):
            a = 2 * math.pi * k / nseg
            rr = r * (1 + noise * (R.random() * 2 - 1)) if noise else r
            if (i, k) in dent_set: rr *= 0.9
            p = Vector((rr * math.cos(a) + (c if bend_ax == 0 else 0), rr * math.sin(a) + (c if bend_ax == 1 else 0), z))
            if xf: p = xf @ p
            v = bm.verts.new(p); setw(v, grp); ring.append(v)
        rings.append(ring)
    for i in range(len(prof) - 1):
        u0 = (prof[i][0] - zmin) / L; u1 = (prof[i + 1][0] - zmin) / L
        for k in range(nseg):
            k1 = (k + 1) % nseg
            mk_face([rings[i][k], rings[i][k1], rings[i + 1][k1], rings[i + 1][k]],
                    [band_uv(band, u0, k / nseg), band_uv(band, u0, (k + 1) / nseg), band_uv(band, u1, (k + 1) / nseg), band_uv(band, u1, k / nseg)], True, part)
    mid = band_uv(band, 0.5, 0.5)
    if cap0: mk_face(list(reversed(rings[0])), [mid] * nseg, False, part)
    if cap1: mk_face(list(rings[-1]), [mid] * nseg, False, part)
    return rings

def box(part, grp, band, uv, size, xf):
    sx, sy, sz = [s / 2 for s in size]
    vs = [bm.verts.new(xf @ Vector(p)) for p in [(-sx, -sy, -sz), (sx, -sy, -sz), (sx, sy, -sz), (-sx, sy, -sz), (-sx, -sy, sz), (sx, -sy, sz), (sx, sy, sz), (-sx, sy, sz)]]
    for v in vs: setw(v, grp)
    q = band_uv(band, uv[0], uv[1])
    for idx in [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (2, 3, 7, 6), (1, 2, 6, 5), (3, 0, 4, 7)]:
        mk_face([vs[i] for i in idx], [q] * 4, False, part)

# ---------------- LOWER SECTION (mast_root): 9 cm tube, contera, collar 11 cm, locking knob
prof = [(0.0 + LOW_L * i / 8, 0.045) for i in range(9)]
lathe('lower_tube', 'mast_root', 'steel', prof, 12, bend=0.003, bend_ax=0, noise=0.012, cap0=True, cap1=True, dents=3)
lathe('contera', 'mast_root', 'steel', [(-0.034, 0.034), (-0.028, 0.046), (-0.004, 0.049), (0.0, 0.046)], 10, noise=0.01, cap0=True)
lathe('collar', 'mast_root', 'brass', [(0.755, 0.046), (0.762, 0.056), (0.822, 0.056), (0.832, 0.047), (0.838, 0.041)], 12, noise=0.012)
box('collar_knob', 'mast_root', 'brass', (0.5, 0.5), (0.034, 0.022, 0.026), Matrix.Translation((0.062, 0.0, 0.79)) @ Matrix.Rotation(0.12, 4, 'Z'))
# ---------------- UPPER SECTION (mast_ext): 8 cm tube (rest = folded, base at z=0), cinta, bracket, arm, crossbar
lathe('upper_tube', 'mast_ext', 'steel', [(UP_L * i / 8, 0.040) for i in range(9)] + [(UP_L - 0.003, 0.036), (UP_L, 0.036)], 12,
      bend=0.002, bend_ax=1, noise=0.01, cap0=True, cap1=True, dents=2)
lathe('bracket', 'mast_ext', 'brass', [(0.818, 0.042), (0.824, 0.047), (0.858, 0.047), (0.864, 0.042)], 12, noise=0.015)
lathe('arm', 'mast_ext', 'steel', [(0.0, 0.009), (-0.03, 0.009), (BAR_Y, 0.009)], 6, xf=Matrix.Translation((0, 0, BAR_Z)) @ Matrix.Rotation(-math.pi / 2, 4, 'X'), cap1=True)
xfb = Matrix.Translation((0, BAR_Y, BAR_Z)) @ Matrix.Rotation(math.pi / 2, 4, 'Y')
lathe('crossbar', 'mast_ext', 'steel', [(-0.205, 0.008), (-0.200, 0.016), (-0.185, 0.016), (-0.180, 0.011), (0.180, 0.011), (0.185, 0.016), (0.200, 0.016), (0.205, 0.008)], 8,
      xf=xfb, noise=0.02, cap0=True, cap1=True)
# grip tape (helical ribbon) on the upper tube: deployed 0.80-1.10 m = local z 0.13-0.43
def tape(grp='mast_ext', z0=0.13, z1=0.43, r=0.0425, wd=0.036, per=8, pitch=0.028, part='tape', fray_r=0.0035):
    turns = (z1 - z0) / pitch; S = int(turns * per)
    cols = []
    for s in range(S + 1 + 4):
        th = 2 * math.pi * s / per; extra = max(0, s - S)
        zc = z0 + pitch * th / (2 * math.pi) - 0.016 * extra
        rr = r + 0.0012 * math.sin(th * 3.1) + fray_r * extra
        w2 = wd / 2 * (1 - 0.18 * extra)
        a = th + 0.25 * extra
        c = 0.002 * math.sin(math.pi * s / (S + 5))
        pa = Vector((rr * math.cos(a) + 0, rr * math.sin(a) + c, zc - w2)); pb = Vector((rr * math.cos(a), rr * math.sin(a) + c, zc + w2))
        va, vb = bm.verts.new(pa), bm.verts.new(pb); setw(va, grp); setw(vb, grp); cols.append((va, vb))
    n = len(cols)
    for s in range(n - 1):
        u0, u1 = s / (n - 1), (s + 1) / (n - 1)
        mk_face([cols[s][0], cols[s + 1][0], cols[s + 1][1], cols[s][1]], [band_uv('tape', u0, 0), band_uv('tape', u1, 0), band_uv('tape', u1, 1), band_uv('tape', u0, 1)], True, part)
tape(z0=0.04, z1=0.34, fray_r=0.0)
# ASA: second rag grip on the LOWER tube (local 0.25-0.645) = the part that shows above the quiver mouth when folded (>= 0.25 m)
tape('mast_root', 0.35, 0.745, 0.0462, 0.05, 8, 0.045, 'asa')

# ---------------- BANNER (mast_flag): 0.40 top -> 0.45 bottom x 0.30, 2 sides, rips, burnt corner
NX, NZ, TOP, H = 9, 6, BAR_Z - 0.010, 0.30
SLITS = {2: 2, 5: 3, 7: 2}                  # column -> depth in rows from the bottom
jit = [[(R.random() - 0.5, R.random() - 0.5, R.random() - 0.5) for j in range(NZ + 1)] for i in range(NX + 1)]
REMOVE = {(8, 5, 0), (8, 5, 1), (7, 5, 1), (8, 4, 1), (0, 5, 0)}
def banner(side):
    y_off = 0.0 if side == 'front' else 0.004
    verts = {}
    def vert(i, j, s):
        key = (i, j, s)
        if key in verts: return verts[key]
        t = j / NZ; half = 0.20 + 0.025 * t
        x = -half + 2 * half * i / NX + 0.007 * jit[i][j][0]
        z = TOP - H * t + (0.022 * jit[i][j][1] * (1 if j == NZ else 0)) + 0.004 * jit[i][j][2]
        y = BAR_Y + y_off + 0.010 * math.sin(x * 22 + 0.7) * (0.25 + 0.75 * t) + 0.004 * jit[i][j][2]
        if s:
            k = (j - (NZ - SLITS[i])) / SLITS[i]
            x += (-1 if s == 'L' else 1) * (0.006 + 0.010 * k); y += (-1 if s == 'L' else 1) * 0.012 * k; z += 0.01 * k * (1 if s == 'R' else -0.6)
        v = bm.verts.new(Vector((x, y, z))); v[dl][W['mast_flag']] = 0.5 if j == 0 else 1.0
        if j == 0: v[dl][W['mast_ext']] = 0.5
        verts[key] = v; return v
    def corner(ci, cj, a, b):
        i, j = ci + a, cj + b
        s = None
        if i in SLITS and j >= NZ - SLITS[i]: s = 'L' if a == 1 else 'R'
        return vert(i, j, s), band_uv('cloth', i / NX, 1 - j / NZ)
    for ci in range(NX):
        for cj in range(NZ):
            tl, bl, br, tr = corner(ci, cj, 0, 0), corner(ci, cj, 0, 1), corner(ci, cj, 1, 1), corner(ci, cj, 1, 0)
            for n, tri in enumerate(((tl, bl, br), (tl, br, tr))):
                if (ci, cj, n) in REMOVE: continue
                tr_ = tri if side == 'front' else tuple(reversed(tri))
                mk_face([t[0] for t in tr_], [t[1] for t in tr_], True, 'banner_' + side)
banner('front'); banner('back')
# the 3 neon segments on the front face: left leg dead, right leg LIT, bottom bar dead (a broken triangle: the beacon mark)
ZN = TOP - 0.15
for name, cx, cz, ang, ln, lit in (('neon_dead_L', -0.050, ZN + 0.045, 48, 0.105, 0), ('neon_LIT_R', 0.050, ZN + 0.045, -48, 0.105, 1), ('neon_dead_B', 0.005, ZN - 0.052, 0, 0.125, 0)):
    box(name, 'mast_flag', 'neon', (0.75 if lit else 0.25, 0.5), (ln, 0.010, 0.010), Matrix.Translation((cx, BAR_Y - 0.013, cz)) @ Matrix.Rotation(math.radians(-ang), 4, 'Y'))

bmesh.ops.transform(bm, matrix=MW, verts=bm.verts)
total = sum(tri_count.values())
P('TRIS', total, json.dumps(tri_count))
me = bpy.data.meshes.new('Tento_mast'); bm.to_mesh(me); bm.free()
col = bpy.context.scene.collection
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
ob = bpy.data.objects.new('Tento_mast', me)
for g in W: ob.vertex_groups.new(name=g)
col.objects.link(ob)

# ---------------- armature (same world frame)
arm = bpy.data.armatures.new('Tento_mast_rig'); ao = bpy.data.objects.new('Tento_mast_rig', arm); col.objects.link(ao)
bpy.context.view_layer.objects.active = ao; ao.select_set(True)
bpy.ops.object.mode_set(mode='EDIT')
def Lw(x, y, z): return MW @ Vector((x, y, z))
bones = {
    'mast_root': (Lw(0, 0, 0.0), Lw(0, 0, LOW_L), None, -Yl),
    'mast_ext': (Lw(0, 0, 0.0), Lw(0, 0, UP_L), 'mast_root', -Yl),
    'mast_flag': (Lw(0, BAR_Y, BAR_Z), Lw(0, BAR_Y, BAR_Z - 0.30), 'mast_ext', Yl),
}
eb = arm.edit_bones
for n, (h, t, par, rv) in bones.items():
    b = eb.new(n); b.head = h; b.tail = t; b.align_roll(rv)
    if par: b.parent = eb[par]
bpy.ops.object.mode_set(mode='OBJECT')
ob.parent = ao
md = ob.modifiers.new('Armature', 'ARMATURE'); md.object = ao
json.dump({'bones': {n: {'head': list(h), 'tail': list(t), 'parent': par, 'roll_to': list(rv)} for n, (h, t, par, rv) in bones.items()},
           'frame': {'B': list(B), 'X': list(Xl), 'Y': list(Yl), 'Z': list(Zl)}, 'slide_m': SLIDE, 'folded_flag_scale': [0.22, 0.15, 1.0],
           'tris': total, 'objects': ['Tento_mast']}, open(D + '/_scripts/tento_v31_mast_bones.json', 'w'), indent=1)

# ---------------- textures 512 (numpy, sRGB values written raw)
Hh = Ww = 512
rng = np.random.default_rng(14)
def noise(cy, cx):
    g = rng.random((cy + 1, cx + 1)); ys = np.linspace(0, cy, Hh, endpoint=False); xs = np.linspace(0, cx, Ww, endpoint=False)
    y0 = ys.astype(int); x0 = xs.astype(int); fy = (ys - y0)[:, None]; fx = (xs - x0)[None, :]
    fy = fy * fy * (3 - 2 * fy); fx = fx * fx * (3 - 2 * fx)
    return g[y0][:, x0] * (1 - fx) * (1 - fy) + g[y0][:, x0 + 1] * fx * (1 - fy) + g[y0 + 1][:, x0] * (1 - fx) * fy + g[y0 + 1][:, x0 + 1] * fx * fy
def fbm(base, octv=5):
    s = 0; a = 1; tot = 0
    for o in range(octv): s = s + a * noise(base * 2 ** o, base * 2 ** o); tot += a; a *= 0.5
    return s / tot
def hexc(h): return np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float) / 255.0
def rows(band): return int(BANDS[band][0] * Hh), int(BANDS[band][1] * Hh)
YY, XX = np.mgrid[0:Hh, 0:Ww]; U = XX / (Ww - 1.0)
alb = np.zeros((Hh, Ww, 3)); orm = np.zeros((Hh, Ww, 3)); emi = np.zeros((Hh, Ww, 3))
orm[..., 0] = 1.0; orm[..., 1] = 0.9
n1, n2, n3 = fbm(4), fbm(9), fbm(20)
def band_ix(band):
    a, b = rows(band); return slice(a - 3, b + 3)
# steel: blackened scaffold tube, edge scratches, rust at the ends / joints
s = band_ix('steel'); base = hexc('#2B2D30'); sc = hexc('#5A5E63'); rust = hexc('#6B3A24')
c = base[None, None, :] * (0.82 + 0.36 * n2[s][..., None])
scr = np.zeros(c.shape[:2])
for _ in range(120):
    r0 = rng.integers(0, c.shape[0]); x0 = rng.integers(0, Ww); ln = rng.integers(30, 260)
    scr[r0:r0 + rng.integers(1, 3), x0:x0 + ln] = rng.random() * 0.8
scr *= (n3[s] > 0.35)
endm = np.clip(1 - np.minimum(U, 1 - U) / 0.16, 0, 1)[s] ** 1.5
rm = np.clip(((n1[s] * 0.55 + n2[s] * 0.45) - 0.6) * 4, 0, 1) * 0.8 + endm * (0.35 + 0.65 * n3[s])
c = c * (1 - scr[..., None] * 0.6) + sc[None, None, :] * (scr[..., None] * 0.6)
c = c * (1 - rm[..., None] * 0.85) + rust[None, None, :] * (rm[..., None] * 0.85)
alb[s] = c; orm[s][..., 1] = np.clip(0.72 + 0.14 * (n2[s] - 0.5) - 0.2 * scr + 0.18 * rm, 0.55, 0.9); orm[s][..., 2] = np.clip(0.55 - 0.45 * rm, 0.05, 1)
orm[s][..., 0] = 1 - 0.35 * np.clip(rm, 0, 1) * n3[s]
# brass collar / bracket
s = band_ix('brass'); base = hexc('#4A3F2E'); green = hexc('#3A4A38')
m = np.clip((n2[s] - 0.55) * 3, 0, 1) * 0.35
c = base[None, None, :] * (0.7 + 0.5 * n3[s][..., None]); c = c * (1 - m[..., None]) + green[None, None, :] * m[..., None]
alb[s] = c; orm[s][..., 1] = 0.7 + 0.15 * (n3[s] - 0.5); orm[s][..., 2] = 0.55
# grip tape: dirty rag, oil, frayed edges
s = band_ix('tape'); base = hexc('#3A332B'); oil = hexc('#1C1512')
vv0 = (YY[s] - rows('tape')[0]) / (rows('tape')[1] - rows('tape')[0])
weave = 0.5 + 0.5 * np.sin(U[s] * 2 * np.pi * 150 + vv0 * 18 + n2[s] * 2)
c = base[None, None, :] * (0.8 + 0.3 * weave[..., None] * n3[s][..., None])
om = np.clip((n1[s] - 0.5) * 3.2, 0, 1) * 0.8
c = c * (1 - om[..., None]) + oil[None, None, :] * om[..., None]
a0, b0 = rows('tape'); vv = ((YY[s] - a0) / (b0 - a0)); fray = np.clip(1 - np.minimum(vv, 1 - vv) / 0.12, 0, 1) * n3[s]
c = np.clip(c * (1 + 0.55 * fray[..., None]), 0, 1)
alb[s] = c; orm[s][..., 1] = 0.93; orm[s][..., 2] = 0.0; orm[s][..., 0] = 0.8 + 0.2 * weave
# neon band: left half dead, right half lit
s = band_ix('neon'); dead = hexc('#7A2E26') * 0.28 + hexc('#1C1512') * 0.72; lit = hexc('#FF2A1A')
isl = (U[s] >= 0.5)[..., None]
alb[s] = np.where(isl, lit[None, None, :] * (0.9 + 0.1 * n3[s][..., None]), dead[None, None, :] * (0.8 + 0.4 * n3[s][..., None]))
orm[s][..., 1] = np.where(isl[..., 0], 0.3, 0.55); orm[s][..., 2] = 0.0
emi[s] = np.where(isl, lit[None, None, :] * 0.55, 0.0)
# cloth: dull red canvas, folds, grime at the bottom, charred bottom-right corner
s = band_ix('cloth'); base = hexc('#7A2E26'); char = hexc('#1C1512')
a0, b0 = rows('cloth'); vv = np.clip((YY[s] - a0) / (b0 - a0), 0, 1)
weave = 0.5 + 0.5 * np.sin(U[s] * 2 * np.pi * 220) * np.sin(vv * 2 * np.pi * 150)
folds = 0.5 + 0.5 * np.sin(U[s] * 2 * np.pi * 7 + n1[s] * 5)
c = base[None, None, :] * (0.78 + 0.35 * n2[s][..., None]) * (0.92 + 0.08 * weave[..., None]) * (0.82 + 0.18 * folds[..., None])
grime = np.clip((0.55 - vv) * 1.6, 0, 1) * (0.4 + 0.6 * n3[s]) * 0.55
c = c * (1 - grime[..., None]) + char[None, None, :] * grime[..., None]
dist = np.sqrt(((1 - U[s]) * 1.5) ** 2 + (vv * 0.9) ** 2) + (n3[s] - 0.5) * 0.35
burn = np.clip((0.40 - dist) / 0.07, 0, 1); rim = np.clip((0.50 - dist) / 0.10, 0, 1) * (1 - burn)
c = c * (1 - rim[..., None] * 0.55) + char[None, None, :] * (rim[..., None] * 0.55); c = c * (1 - burn[..., None]) + char[None, None, :] * burn[..., None]
alb[s] = c; orm[s][..., 1] = 0.95; orm[s][..., 2] = 0.0; orm[s][..., 0] = 0.75 + 0.25 * folds * (0.85 + 0.15 * weave)
def save(name, arr, cs):
    img = bpy.data.images.new(name, Ww, Hh, alpha=False); img.colorspace_settings.name = 'Non-Color'
    px = np.ones((Hh, Ww, 4), dtype=np.float32); px[..., :3] = np.clip(arr, 0, 1)
    img.pixels.foreach_set(px.ravel()); img.filepath_raw = TEX + '/' + name + '.png'; img.file_format = 'PNG'; img.save()
    img.colorspace_settings.name = cs; return img
ia = save('tento_v31_mast_albedo', alb, 'sRGB'); io = save('tento_v31_mast_orm', orm, 'Non-Color'); ie = save('tento_v31_mast_emit', emi, 'sRGB')
P('TEX saved')
mat = bpy.data.materials.new('tento_mast'); mat.use_nodes = True
nt = mat.node_tree; bs = nt.nodes['Principled BSDF']
def timg(img, x, y):
    n = nt.nodes.new('ShaderNodeTexImage'); n.image = img; n.location = (x, y); return n
ta, to, te = timg(ia, -700, 300), timg(io, -700, 0), timg(ie, -700, -300)
nt.links.new(ta.outputs['Color'], bs.inputs['Base Color'])
sep = nt.nodes.new('ShaderNodeSeparateColor'); sep.location = (-400, 0); nt.links.new(to.outputs['Color'], sep.inputs['Color'])
nt.links.new(sep.outputs['Green'], bs.inputs['Roughness']); nt.links.new(sep.outputs['Blue'], bs.inputs['Metallic'])
nt.links.new(te.outputs['Color'], bs.inputs['Emission Color']); bs.inputs['Emission Strength'].default_value = 1.6
me.materials.append(mat)
bpy.ops.wm.save_as_mainfile(filepath=D + '/tento_v31_mast.blend')
# measures
vs = [(ob.matrix_world @ v.co) for v in me.vertices]
P('VERTS', len(vs), 'MASK_TRIS', total)
P('DONE')
