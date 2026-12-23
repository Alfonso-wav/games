"""T-629.14b rotura del suelo del estudio v2, abierta y cerrada:
blender -b --factory-startup --python build_breach.py
Ejes locales = ejes de la casa; origen = centro de la abertura, en la superficie del suelo (z=0). Abertura 0,35 (X) x 0,25 (Y).
Grosor medido en house_interior.blend: 35 mm (study_shell_*), se mantiene.
Tablas = tiras (astillas) que arrancan en la bisagra y acaban en cuna afilada, combadas por una curva de angulo."""
import sys
import math
import random

sys.path.insert(0, r"./art/source/3d/environment/_scripts/T-629.14b")
import bpy
import bmesh
from mathutils import Vector, noise, Matrix
import t629_14_common as C

sm = C.smooth
HX, HY = 0.175, 0.125
T = 0.035
ra = math.radians


# ------------------------------------------------------------------ utilidades (cerrada)
def shell(bm, nx, ny, nz, fn):
    V = {}

    def v(i, j, k):
        key = (i, j, k)
        if key not in V:
            V[key] = bm.verts.new(fn(i, j, k))
        return V[key]

    fs = []
    for j in range(ny):
        for k in range(nz):
            fs.append(bm.faces.new([v(0, j, k), v(0, j + 1, k), v(0, j + 1, k + 1), v(0, j, k + 1)]))
            fs.append(bm.faces.new([v(nx, j, k), v(nx, j + 1, k), v(nx, j + 1, k + 1), v(nx, j, k + 1)]))
    for i in range(nx):
        for k in range(nz):
            fs.append(bm.faces.new([v(i, 0, k), v(i + 1, 0, k), v(i + 1, 0, k + 1), v(i, 0, k + 1)]))
            fs.append(bm.faces.new([v(i, ny, k), v(i + 1, ny, k), v(i + 1, ny, k + 1), v(i, ny, k + 1)]))
    for i in range(nx):
        for j in range(ny):
            fs.append(bm.faces.new([v(i, j, 0), v(i + 1, j, 0), v(i + 1, j + 1, 0), v(i, j + 1, 0)]))
            fs.append(bm.faces.new([v(i, j, nz), v(i + 1, j, nz), v(i + 1, j + 1, nz), v(i, j + 1, nz)]))
    bmesh.ops.recalc_face_normals(bm, faces=fs)
    return fs


def prism(bm, p0, p1, r, mat):
    d = (Vector(p1) - Vector(p0))
    ax = d.normalized()
    up = Vector((0, 0, 1)) if abs(ax.z) < 0.9 else Vector((1, 0, 0))
    a = ax.cross(up).normalized() * r
    b = ax.cross(a).normalized() * r
    ring0 = [bm.verts.new(Vector(p0) + s) for s in (a + b, -a + b, -a - b, a - b)]
    ring1 = [bm.verts.new(Vector(p1) + s * 0.55) for s in (a + b, -a + b, -a - b, a - b)]
    fs = [bm.faces.new([ring0[i], ring0[(i + 1) % 4], ring1[(i + 1) % 4], ring1[i]]) for i in range(4)]
    fs.append(bm.faces.new(ring0[::-1]))
    fs.append(bm.faces.new(ring1))
    bmesh.ops.recalc_face_normals(bm, faces=fs)
    for f in fs:
        f.material_index = mat


def straight_board(L, w, sgn):
    bm = bmesh.new()

    def fn(i, j, k):
        return Vector((sgn * L * i, -w / 2 + w * j, -T / 2 + T * k))

    fs = shell(bm, 1, 1, 1, fn)
    for f in fs:
        f.material_index = 0
    return bm


# ------------------------------------------------------------------ tablas rotas
class Bend:
    """Linea media de la tabla: angulo theta(s) que crece desde la bisagra (combado) + pliegues."""

    def __init__(self, L, th0, r0, p, sgn, kinks=()):
        self.sgn = sgn
        N = 260
        self.ds = L * 1.25 / N
        self.PX, self.PZ, self.TH = [], [], []
        px = pz = 0.0
        for i in range(N + 1):
            s = i * self.ds
            u = min(s / L, 1.0)
            th = th0 * (r0 + (1 - r0) * u ** p)
            for (xm, d, wd) in kinks:
                th += d * sm(xm - wd, xm + wd, s)
            self.PX.append(px)
            self.PZ.append(pz)
            self.TH.append(th)
            px += math.cos(th) * self.ds
            pz += math.sin(th) * self.ds

    def __call__(self, x, y, z):
        f = max(x, 0.0) / self.ds
        i = min(int(f), len(self.PX) - 2)
        t = f - i
        px = self.PX[i] * (1 - t) + self.PX[i + 1] * t
        pz = self.PZ[i] * (1 - t) + self.PZ[i + 1] * t
        th = self.TH[i] * (1 - t) + self.TH[i + 1] * t
        return Vector((self.sgn * (px - z * math.sin(th)), y, pz + z * math.cos(th)))


def ident(x, y, z):
    return Vector((x, y, z))


def piece(bm, rr, x0, x1, yc0, hw0, Tp, tl0, tl1, xf, cext=0.03, gmax=0.0012, neck=None, tsplit=None,
          pitch_deg=8.0, roll_deg=5.0):
    """Tira de madera de x0 a x1; los extremos con taper>0 acaban en cuna afilada (ancho y grosor -> ~0).
    Material 0 = madera sana, 1 = madera partida (solo en la fractura). Grietas que se abren hacia la punta."""
    qw = rr.uniform(0.55, 1.0)
    qh = rr.uniform(0.45, 0.9)
    up = rr.uniform(0.1, 1.0)
    shift = rr.uniform(-0.18, 0.18) * hw0 * 2
    pitch = math.tan(ra(rr.uniform(-pitch_deg, pitch_deg)))
    roll = math.tan(ra(rr.uniform(-roll_deg, roll_deg)))
    lat = rr.uniform(-0.2, 0.2) * hw0 * 2
    tsp = rr.uniform(0.3, 0.7) if tsplit is None else tsplit
    seedn = rr.uniform(0, 100)
    cs1 = x1 - tl1 - cext if tl1 > 0 else None
    cs0 = x0 + tl0 + cext if tl0 > 0 else None

    def sec(x):
        s = 0.0
        gap = 0.0
        rx = 0.0
        if tl1 > 0:
            if x > x1 - tl1:
                s = (x - (x1 - tl1)) / tl1
            if x > cs1:
                r = (x - cs1) / max(x1 - cs1, 1e-6)
                gap = max(gap, gmax * r ** 0.9)
                rx = max(rx, x - cs1)
        if tl0 > 0:
            if x < x0 + tl0:
                s = max(s, ((x0 + tl0) - x) / tl0)
            if x < cs0:
                r = (cs0 - x) / max(cs0 - x0, 1e-6)
                gap = max(gap, gmax * r ** 0.9)
                rx = max(rx, cs0 - x)
        s = min(max(s, 0.0), 1.0)
        jag = 1.0 + 0.22 * noise.noise(Vector((x * 160.0, seedn, 0.0))) * (1.0 if s > 0 else 0.0)
        fw = (1 - s) ** qw * jag
        fh = (1 - s) ** qh
        if neck:
            e = math.exp(-((x - neck[0]) / neck[2]) ** 2)
            fh *= 1 - neck[1] * e
            fw *= 1 - 0.55 * neck[1] * e
        hw = max(hw0 * fw - gap / 2, 0.00012)
        th = max(Tp * fh, 0.0004)
        zt = Tp / 2 - (1 - up) * (Tp - th)
        zb = zt - th
        rf = min(1.0, rx / 0.04)
        yc = yc0 + shift * s ** 1.5 + lat * (rx / 0.05) ** 2
        dz = rx * pitch
        return s, hw, yc, zt, zb, dz, rf, gap

    xs = {x0, x1}
    if tl1 > 0:
        for k in range(0, 6):
            xs.add(x1 - tl1 + tl1 * k / 5)
        xs.add(cs1)
    if tl0 > 0:
        for k in range(0, 6):
            xs.add(x0 + tl0 * k / 5)
        xs.add(cs0)
    if neck:
        for q in (-2.2, -1.2, -0.5, 0.5, 1.2, 2.2):
            xs.add(neck[0] + q * neck[2])
    n = max(1, int((x1 - x0) / 0.03))
    for k in range(1, n):
        xs.add(x0 + (x1 - x0) * k / n)
    xs = sorted(x for x in xs if x0 - 1e-9 <= x <= x1 + 1e-9)
    nodes = [xs[0]]
    for x in xs[1:]:
        if x - nodes[-1] > 0.0007 or x == x1:
            if x == x1 and x - nodes[-1] <= 0.0007 and len(nodes) > 1:
                nodes[-1] = x
            else:
                nodes.append(x)
    rings = []
    secs = []
    for x in nodes:
        s, hw, yc, zt, zb, dz, rf, gap = sec(x)
        secs.append((s, hw, yc, zt, zb))
        zl = lambda zz, yy: zz + dz + (yy - yc) * roll * rf
        yl, yr = yc - hw, yc + hw
        rings.append([bm.verts.new(xf(x, yl, zl(zt, yl))), bm.verts.new(xf(x, yr, zl(zt, yr))),
                      bm.verts.new(xf(x, yr, zl(zb, yr))), bm.verts.new(xf(x, yl, zl(zb, yl)))])
    fs = []
    for i in range(len(nodes) - 1):
        a, b = rings[i], rings[i + 1]
        xm = 0.5 * (nodes[i] + nodes[i + 1])
        s_m = sec(xm)[0]
        crack = (cs1 is not None and xm > cs1) or (cs0 is not None and xm < cs0)
        nk = neck is not None and abs(xm - neck[0]) < neck[2] * 2.2
        side_m = 1 if (crack or nk) else 0
        top_m = 1 if ((s_m >= tsp and s_m > 0) or nk) else 0
        spec = [([a[0], a[1], b[1], b[0]], top_m), ([a[1], a[2], b[2], b[1]], side_m),
                ([a[2], a[3], b[3], b[2]], side_m), ([a[3], a[0], b[0], b[3]], side_m)]
        for vs, m in spec:
            f = bm.faces.new(vs)
            f.material_index = m
            fs.append(f)
    for ring in (rings[0], rings[-1]):
        f = bm.faces.new(ring)
        f.material_index = 1
        fs.append(f)
    bmesh.ops.recalc_face_normals(bm, faces=fs)
    return fs


def partition(rr, w, n):
    ws = [rr.uniform(0.6, 1.5) for _ in range(n)]
    tot = sum(ws)
    e = [-w / 2]
    for q in ws:
        e.append(e[-1] + q / tot * w)
    return e


def broken_board(L, w, nstr, bend, seed, fold=None, both_ends=False, Tp=T):
    """Tabla = nstr tiras. fold=(xm, threads) -> partida a medias, con hebras que aun la unen."""
    bm = bmesh.new()
    rr = random.Random(seed)
    edges = partition(rr, w, nstr)
    for j in range(nstr):
        ya, yb = edges[j], edges[j + 1]
        yc0 = 0.5 * (ya + yb)
        hw0 = 0.5 * (yb - ya) - 0.00012
        x1 = L - rr.uniform(0.0, 0.03)
        tl1 = min(rr.uniform(0.02, 0.07), x1 * 0.7)
        cext = rr.uniform(0.01, 0.05)
        gmax = rr.uniform(0.0006, 0.002)
        tl0 = rr.uniform(0.02, 0.05) if both_ends else 0.0
        if fold is None:
            piece(bm, rr, 0.0, x1, yc0, hw0, Tp, tl0, tl1, bend, cext, gmax)
        else:
            xm, threads = fold
            xmj = xm + rr.uniform(-0.012, 0.012)
            if j in threads:
                piece(bm, rr, 0.0, x1, yc0, hw0, Tp, 0.0, tl1, bend, cext, gmax, neck=(xmj, 0.82, 0.011))
            else:
                x1n = xmj + rr.uniform(0.0, 0.028)
                tln = rr.uniform(0.03, 0.055)
                piece(bm, rr, 0.0, x1n, yc0, hw0, Tp, 0.0, tln, bend, 0.02, gmax)
                x0f = x1n + rr.uniform(0.004, 0.010)
                tl0f = rr.uniform(0.03, 0.05)
                tl1f = max(0.0, min(tl1, x1 - x0f - tl0f - 0.006))
                piece(bm, rr, x0f, x1, yc0, hw0, Tp, tl0f, tl1f, bend, 0.015, gmax)
    return bm


def add_nails(bm, rr, bend, L, w, n):
    for _ in range(n):
        x = L * rr.uniform(0.18, 0.5)
        y = rr.uniform(-w * 0.3, w * 0.3)
        p0 = bend(x, y, -T / 2 + 0.001)
        p1 = bend(x + rr.uniform(-0.004, 0.004), y + rr.uniform(-0.004, 0.004), -T / 2 - rr.uniform(0.012, 0.024))
        prism(bm, p0, p1, 0.0014, 2)


def make_board_obj(name, bm, mat_wood, M, loc, rot):
    C.uv_world(bm, 0.25, "wood")
    o = C.new_obj(bm, name, [mat_wood, M["split"], M["nail"]])
    for p in o.data.polygons:
        p.use_smooth = False
    o.location = loc
    o.rotation_euler = rot
    return o


# ------------------------------------------------------------------ tierra (reborde bajo)
def rrect_samples(N, rc=0.010):
    a = 2 * HX - 2 * rc
    b = 2 * HY - 2 * rc
    arc = math.pi / 2 * rc
    segs = [("L", a), ("A", arc), ("L", b), ("A", arc), ("L", a), ("A", arc), ("L", b), ("A", arc)]
    P = sum(s[1] for s in segs)
    out = []
    for k in range(N):
        t = k / N * P
        i = 0
        while t > segs[i][1]:
            t -= segs[i][1]
            i += 1
        kind, ln = segs[i]
        u = t / ln
        if i == 0:
            p, n = Vector((-HX + rc + u * a, -HY, 0)), Vector((0, -1, 0))
        elif i == 2:
            p, n = Vector((HX, -HY + rc + u * b, 0)), Vector((1, 0, 0))
        elif i == 4:
            p, n = Vector((HX - rc - u * a, HY, 0)), Vector((0, 1, 0))
        elif i == 6:
            p, n = Vector((-HX, HY - rc - u * b, 0)), Vector((-1, 0, 0))
        else:
            cen = {1: (HX - rc, -HY + rc, -90), 3: (HX - rc, HY - rc, 0), 5: (-HX + rc, HY - rc, 90),
                   7: (-HX + rc, -HY + rc, 180)}[i]
            ang = ra(cen[2] + 90 * u)
            n = Vector((math.cos(ang), math.sin(ang), 0))
            p = Vector((cen[0], cen[1], 0)) + n * rc
        out.append((p, n))
    return out


NE = 190
ESAMP = rrect_samples(NE)
D0 = -0.004
EH, ED = [], []
for (p, n) in ESAMP:
    n1 = noise.noise(Vector((p.x * 13 + 5, p.y * 13, 1.7)))
    n2 = noise.noise(Vector((p.x * 9 + 2, p.y * 9 + 7, 4.1)))
    south = 1.0 + 0.3 * sm(0.0, -0.10, p.y)
    ED.append(min(max(0.040 + 0.030 * n1 + 0.012 * (south - 1.0), 0.022), 0.078))
    EH.append((0.0075 + 0.0045 * n2) * south)


def earth_h(x, y):
    best, bd = 0, 9.0
    for k, (p, n) in enumerate(ESAMP):
        dd = (p.x - x) ** 2 + (p.y - y) ** 2
        if dd < bd:
            bd, best = dd, k
    p, n = ESAMP[best]
    d = (x - p.x) * n.x + (y - p.y) * n.y
    t = (d - D0) / (ED[best] - D0)
    if t < 0 or t > 1:
        return 0.0006 if t > 1 else EH[best]
    return EH[best] * (1 - t) ** 1.5 + 0.0006


def build_earth(M):
    bm = bmesh.new()
    TR = [0.0, 0.10, 0.26, 0.46, 0.68, 0.87, 1.0]
    rings = []
    for k, (p, n) in enumerate(ESAMP):
        ring = []
        for t in TR:
            d = D0 + (ED[k] - D0) * t
            q = p + n * d
            hf = 1.0 + 0.45 * noise.noise(Vector((q.x * 70, q.y * 70, 9.0)))
            z = EH[k] * (1 - t) ** 1.5 * hf + 0.0006
            if t > 0.99:
                z = 0.0006
            ring.append(bm.verts.new((q.x, q.y, z)))
        rings.append(ring)
    fs = []
    for k in range(NE):
        k2 = (k + 1) % NE
        for r in range(len(TR) - 1):
            fs.append(bm.faces.new([rings[k][r], rings[k2][r], rings[k2][r + 1], rings[k][r + 1]]))
    bmesh.ops.recalc_face_normals(bm, faces=fs)
    for f in fs:
        if f.normal.z < 0:
            f.normal_flip()
    rng = random.Random(3)
    for n_ in range(14):
        k = rng.randrange(NE)
        p, nn = ESAMP[k]
        d = rng.uniform(0.01, min(ED[k] + 0.03, 0.095))
        q = p + nn * d + Vector((rng.uniform(-0.01, 0.01), rng.uniform(-0.01, 0.01), 0))
        sz = rng.uniform(0.003, 0.010)
        res = bmesh.ops.create_uvsphere(bm, u_segments=7, v_segments=4, radius=1.0)
        rot = Matrix.Rotation(rng.uniform(0, 6.28), 3, "Z")
        h0 = earth_h(q.x, q.y)
        for v in res["verts"]:
            pp = Vector((v.co.x * sz * rng.uniform(1.0, 1.4), v.co.y * sz, v.co.z * sz * 0.65))
            pp += pp.normalized() * 0.25 * sz * noise.noise(Vector((pp.x * 80 + n_, pp.y * 80, pp.z * 80)))
            v.co = rot @ pp + Vector((q.x, q.y, h0 + sz * 0.25))
    C.uv_world(bm, 0.25, "tri")
    earth = C.new_obj(bm, "breach_earth", [M["soil"]])
    for p in earth.data.polygons:
        p.use_smooth = True
    return earth


# ------------------------------------------------------------------ astillas sueltas
def build_splinters(M):
    bm = bmesh.new()
    rr = random.Random(5)
    specs = []
    # (d, longitud, ancho, grosor) -> la mayoria pegadas al hueco, pocas lejos
    for _ in range(19):
        specs.append((rr.uniform(0.006, 0.11) ** 1.0, rr.choice([rr.uniform(0.03, 0.06), rr.uniform(0.05, 0.11), rr.uniform(0.012, 0.03)])))
    for _ in range(4):
        specs.append((rr.uniform(0.14, 0.30), rr.uniform(0.04, 0.10)))
    for d, ln in specs:
        k = rr.randrange(NE)
        p, nn = ESAMP[k]
        q = p + nn * d + Vector((rr.uniform(-0.012, 0.012), rr.uniform(-0.012, 0.012), 0))
        hw = rr.uniform(0.0016, 0.005)
        th = rr.uniform(0.0015, 0.0045)
        yaw = math.atan2(nn.y, nn.x) + rr.uniform(-1.5, 1.5)
        tilt = ra(rr.uniform(0, 9))
        roll = ra(rr.uniform(-14, 14))
        R = Matrix.Rotation(yaw, 3, "Z") @ Matrix.Rotation(-tilt, 3, "Y") @ Matrix.Rotation(roll, 3, "X")
        z0 = earth_h(q.x, q.y) + 0.0005
        base = Vector((q.x, q.y, z0 + th * 0.5 + abs(ln / 2 * math.sin(tilt))))

        def xf(x, y, z, R=R, base=base, ln=ln):
            return R @ Vector((x - ln / 2, y, z)) + base

        tl0 = rr.uniform(0.15, 0.3) * ln if rr.random() < 0.4 else 0.0
        piece(bm, rr, 0.0, ln, 0.0, hw, th, tl0, ln * rr.uniform(0.55, 0.8), xf, cext=0.0, gmax=0.0, tsplit=0.0)
    C.uv_world(bm, 0.25, "wood")
    spl = C.new_obj(bm, "breach_splinters", [M["oak"], M["split"], M["nail"]])
    for p in spl.data.polygons:
        p.use_smooth = False
    return spl


# ------------------------------------------------------------------ construccion
def build(opened):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    noise.seed_set(1429)
    M = C.make_materials()
    name = "study_floor_breach" + ("" if opened else "_closed")
    root = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(root)
    objs = []
    zc = -T / 2
    if opened:
        L = HX
        # A_L: nogal, combada y levantada; A_R: roble, partida a medias; B_L: nogal muy levantada; B_R: nogal casi plana
        bA = Bend(L, ra(32), 0.12, 1.5, 1)
        bm = broken_board(L, 0.136, 8, bA, 11)
        add_nails(bm, random.Random(61), bA, L, 0.136, 3)
        objs.append(make_board_obj("board_A_L", bm, M["walnut"], M, (-HX, -0.047, zc), (ra(2), 0, ra(-5))))
        bA2 = Bend(L, ra(20), 0.15, 1.3, -1, kinks=[(0.078, ra(38), 0.03)])
        bm = broken_board(L, 0.136, 8, bA2, 12, fold=(0.078, (1, 4, 6)))
        add_nails(bm, random.Random(62), bA2, L, 0.136, 2)
        objs.append(make_board_obj("board_A_R", bm, M["oak"], M, (HX, -0.047, zc), (ra(-2), 0, ra(-5))))
        bB = Bend(L, ra(46), 0.10, 1.2, 1)
        bm = broken_board(L, 0.095, 6, bB, 13)
        add_nails(bm, random.Random(63), bB, L, 0.095, 3)
        objs.append(make_board_obj("board_B_L", bm, M["walnut"], M, (-HX, 0.0775, zc), (ra(-3), 0, ra(5))))
        bB2 = Bend(L, ra(15), 0.2, 1.8, -1)
        bm = broken_board(L, 0.095, 6, bB2, 14)
        add_nails(bm, random.Random(64), bB2, L, 0.095, 2)
        objs.append(make_board_obj("board_B_R", bm, M["walnut"], M, (HX, 0.0775, zc), (ra(2), 0, ra(4))))
        # trozo de tabla partido por los dos extremos, apoyado en la tierra, y tablon caido en el pozo
        bm = broken_board(0.16, 0.055, 4, ident, 15, both_ends=True)
        h0 = earth_h(0.215, 0.20)
        objs.append(make_board_obj("board_C_loose", bm, M["oak"], M, (0.215, 0.20, h0 + T / 2 + 0.002), (ra(3), ra(-6), ra(24))))
        bm = broken_board(0.22, 0.08, 5, ident, 16, both_ends=True)
        objs.append(make_board_obj("board_D_fallen", bm, M["walnut"], M, (-0.14, -0.06, -0.03), (0, ra(62), ra(-16))))
    else:
        Lc = HX - 0.0015
        for nm, w, sgn, y0, mat in (("board_A_L", 0.136, 1, -0.047, M["walnut"]), ("board_A_R", 0.136, -1, -0.047, M["oak"]),
                                    ("board_B_L", 0.095, 1, 0.0775, M["walnut"]), ("board_B_R", 0.095, -1, 0.0775, M["walnut"])):
            bm = straight_board(Lc, w, sgn)
            objs.append(make_board_obj(nm, bm, mat, M, (-sgn * HX, y0, zc), (0, 0, 0)))
        bm = bmesh.new()
        shell(bm, 1, 1, 1, lambda i, j, k: Vector((-0.20 + 0.40 * i, -0.15 + 0.30 * j, -0.05 + 0.006 * k)))
        C.uv_world(bm, 0.25, "tri")
        objs.append(C.new_obj(bm, "closed_underlay", [M["black"]]))

    if opened:
        # ---------------- pozo (igual que T-629.14)
        bm = bmesh.new()
        NS, NK = 64, 13
        depths = [0.0, -0.035] + [-0.035 - 0.265 * q / (NK - 2) for q in range(1, NK - 1)]

        def perim(s):
            P = 2 * (2 * HX + 2 * HY)
            d = s * P
            if d < 2 * HX:
                return Vector((-HX + d, -HY, 0)), Vector((0, 1, 0))
            d -= 2 * HX
            if d < 2 * HY:
                return Vector((HX, -HY + d, 0)), Vector((-1, 0, 0))
            d -= 2 * HY
            if d < 2 * HX:
                return Vector((HX - d, HY, 0)), Vector((0, -1, 0))
            d -= 2 * HX
            return Vector((-HX, HY - d, 0)), Vector((1, 0, 0))

        rings = []
        for k in range(NK):
            ring = []
            for q in range(NS):
                p, n = perim(q / NS)
                z = depths[k]
                if k >= 2:
                    dd = (-z - 0.035) / 0.265
                    shrink = 0.028 * dd + 0.020 * dd * dd
                    nz_ = noise.fractal(Vector((p.x * 14, p.y * 14, z * 14 + 2)), 0.6, 2.0, 3)
                    p = p + n * (shrink + 0.018 * nz_ * sm(0.0, 0.2, dd))
                ring.append(bm.verts.new((p.x, p.y, z)))
            rings.append(ring)
        pf = []
        for k in range(NK - 1):
            for q in range(NS):
                f = bm.faces.new([rings[k][q], rings[k][(q + 1) % NS], rings[k + 1][(q + 1) % NS], rings[k + 1][q]])
                f.material_index = 2 if k == 0 else 0
                pf.append(f)
        cap = bm.faces.new(rings[-1][::-1])
        cap.material_index = 1
        bmesh.ops.recalc_face_normals(bm, faces=pf + [cap])
        ctr = Vector((0, 0, -0.1))
        for f in pf:
            if f.normal.dot(f.calc_center_median() - Vector((ctr.x, ctr.y, f.calc_center_median().z))) > 0:
                f.normal_flip()
        if cap.normal.z < 0:
            cap.normal_flip()
        C.uv_world(bm, 0.25, "tri")
        pit = C.new_obj(bm, "breach_pit", [M["soil"], M["black"], M["oak"]])
        for p in pit.data.polygons:
            p.use_smooth = (p.material_index == 0)
        objs.append(pit)
        objs.append(build_earth(M))
        objs.append(build_splinters(M))

    lamp = bpy.data.objects.new("lamp_point", None)
    bpy.context.scene.collection.objects.link(lamp)
    lamp.empty_display_type = "SPHERE"
    lamp.empty_display_size = 0.01
    lamp.location = (0.02, -0.02, -0.14)
    objs.append(lamp)
    for o in objs:
        o.parent = root
    bpy.context.view_layer.update()
    bpy.ops.wm.save_as_mainfile(filepath=C.ENVDIR + "/" + name + ".blend")
    print("BREACH", name, "tris", C.tri_count([o for o in objs if o.type == "MESH"]))
    for o in objs:
        if o.type == "MESH":
            print("  ", o.name, C.tri_count([o]))


build(True)
build(False)
