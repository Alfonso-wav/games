"""T-629.14c rotura del suelo del estudio v3 (solo la abierta; la tapa cerrada no se toca):
blender -b --factory-startup --python build_breach.py -- <dir_glb_crudo>
Ejes locales = ejes de la casa; origen = centro de la abertura, en la superficie del suelo (z=0). Abertura 0,35 (X) x 0,25 (Y).
Grosor del suelo 35 mm (medido en house_interior.blend).
v3: cada tabla es plana, de ancho constante y se levanta como palanca girando sobre su borde superior en el canto de la abertura.
El extremo libre se parte a lo largo de la veta en tiras (astillas) de ancho y largo distintos; la cara de corte es el grosor de la tabla.
El reborde de tierra son montones desiguales con huecos y terrones sueltos."""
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


# ------------------------------------------------------------------ levantado de la tabla
class Bend:
    """Linea media de la tabla: angulo theta(s) casi constante (palanca). z se mide desde la cara superior (pivote)."""

    def __init__(self, L, th0, r0, p, sgn):
        self.sgn = sgn
        N = 260
        self.ds = L * 1.5 / N
        self.PX, self.PZ, self.TH = [], [], []
        px = pz = 0.0
        for i in range(N + 1):
            s = i * self.ds
            u = min(s / L, 1.0)
            th = th0 * (r0 + (1 - r0) * u ** p)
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
        return Vector((self.sgn * (px - z * math.sin(th)), y, pz + z * math.cos(th) + T / 2))


def flat(x, y, z):
    """Pieza suelta plana: z desde la cara superior; el origen queda a media altura del grosor."""
    return Vector((x, y, z + T / 2))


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


# ------------------------------------------------------------------ tira de madera (astilla larga)
def mk_end(side, xb, ln, up, pw=1.0, cext=0.03, dxe=0.0):
    """Extremo roto. side=+1 en x1, -1 en x0. xb = donde empieza la rotura; ln = largo de la cuna de astilla
    (0 = corte romo y oblicuo); up = 1 conserva la cara superior (la cuna baja por abajo), 0 la inferior."""
    return dict(side=side, xb=xb, xe=xb + side * ln, len=ln, up=up, pw=pw, cext=cext, dxe=dxe)


def strip(bm, rr, hw0, yc0, Tp, xf, e0=None, e1=None, x0=0.0, x1=None, gmax=0.0012, pitch_deg=6.0):
    """Tira de ancho CONSTANTE y grosor Tp. Cada extremo roto: el grosor baja en cuna lineal hasta una punta fina
    (ancho constante, solo se afila los ultimos 7 mm) o termina romo con corte oblicuo de grosor Tp.
    Material 0 = madera sana, 1 = madera partida, 2 = clavo."""
    if e1:
        x1 = e1["xe"]
    if e0:
        x0 = e0["xe"]
    ends = [e for e in (e0, e1) if e]
    pitch = {id(e): math.tan(ra(rr.uniform(-pitch_deg, pitch_deg))) for e in ends}
    lat = {id(e): rr.uniform(-0.3, 0.3) * hw0 for e in ends}
    seedn = rr.uniform(0, 100)
    thmin = min(0.0012, Tp * 0.35)

    def info(x):
        best = None
        for e in ends:
            d = e["side"] * (x - e["xb"])
            if d > -e["cext"] and (best is None or d > best[0]):
                best = (d, e)
        if best is None:
            return dict(f=0.0, rx=0.0, gap=0.0, up=1.0, e=None, d=-1.0, crack=False)
        d, e = best
        ln = e["len"]
        f = (min(max(d / ln, 0.0), 1.0) ** e["pw"]) if ln > 1e-5 else 0.0
        total = e["cext"] + ln
        gap = gmax * min(max((d + e["cext"]) / max(total, 1e-6), 0.0), 1.0) ** 0.9
        return dict(f=f, rx=max(d, 0.0), gap=gap, up=e["up"], e=e, d=d, crack=True)

    def sec(x):
        i = info(x)
        f, e = i["f"], i["e"]
        jag = 1.0 + 0.10 * noise.noise(Vector((x * 170.0, seedn, 0.0))) if f > 0 else 1.0
        th = max(Tp * (1 - f) * jag, thmin) if f > 0 else Tp
        hw = hw0 - i["gap"] / 2
        yc = yc0
        dz = 0.0
        if e is not None:
            if e["len"] > 0.01:
                dt = e["side"] * (e["xe"] - x)
                if dt < 0.007:
                    hw *= 0.35 + 0.65 * max(dt, 0.0) / 0.007
            yc += lat[id(e)] * min(i["rx"] / 0.05, 1.5) ** 2
            dz = i["rx"] * pitch[id(e)]
        hw = max(hw, 0.00035)
        zt = -(1 - i["up"]) * (Tp - th) + dz
        return hw, yc, zt, zt - th

    xs = {x0, x1}
    n = max(1, int(round((x1 - x0) / 0.03)))
    for k in range(1, n):
        xs.add(x0 + (x1 - x0) * k / n)
    for e in ends:
        s_ = e["side"]
        xs.add(e["xb"])
        xs.add(e["xb"] - s_ * e["cext"])
        if e["len"] > 0.002:
            kk = max(2, int(e["len"] / 0.012))
            for q in range(1, kk + 1):
                xs.add(e["xb"] + s_ * e["len"] * q / kk)
            xs.add(e["xe"] - s_ * 0.007)
    xs = sorted(x for x in xs if x0 - 1e-9 <= x <= x1 + 1e-9)
    nodes = [xs[0]]
    for x in xs[1:]:
        if x - nodes[-1] > 0.0008:
            nodes.append(x)
        elif x == x1:
            nodes[-1] = x
    rings = []
    for idx, x in enumerate(nodes):
        hw, yc, zt, zb = sec(x)
        dxt = 0.0
        for e in ends:
            if e["len"] <= 1e-5 and abs(x - e["xe"]) < 1e-9:
                dxt = e["dxe"]
        yl, yr = yc - hw, yc + hw
        rings.append([bm.verts.new(xf(x + dxt, yl, zt)), bm.verts.new(xf(x + dxt, yr, zt)),
                      bm.verts.new(xf(x, yr, zb)), bm.verts.new(xf(x, yl, zb))])
    fs = []
    for i in range(len(nodes) - 1):
        a, b = rings[i], rings[i + 1]
        m = info(0.5 * (nodes[i] + nodes[i + 1]))
        top_m = 1 if (m["f"] > 0.2 and m["up"] < 0.5) else 0
        bot_m = 1 if m["d"] > 0 else 0
        dm = max(e["side"] * (0.5 * (nodes[i] + nodes[i + 1]) - e["xb"]) for e in ends) if ends else -1.0
        side_m = 1 if (m["crack"] or dm > -0.11) else 0
        spec = [([a[0], a[1], b[1], b[0]], top_m), ([a[1], a[2], b[2], b[1]], side_m),
                ([a[2], a[3], b[3], b[2]], bot_m), ([a[3], a[0], b[0], b[3]], side_m)]
        for vs, mm in spec:
            f = bm.faces.new(vs)
            f.material_index = mm
            fs.append(f)
    for ring in (rings[0], rings[-1]):
        f = bm.faces.new(ring)
        f.material_index = 1 if (e0 if ring is rings[0] else e1) else 0
        fs.append(f)
    bmesh.ops.recalc_face_normals(bm, faces=fs)
    return fs


def partition(rr, w, n):
    ws = [rr.uniform(0.45, 1.7) for _ in range(n)]
    tot = sum(ws)
    e = [-w / 2]
    for q in ws:
        e.append(e[-1] + q / tot * w)
    return e


def free_end(rr, xb):
    """Extremo libre de una astilla: mezcla de dientes romos, astillas medias y astillas largas."""
    r = rr.random()
    if r < 0.18:
        ln, dxe = 0.0, rr.choice([-1, 1]) * rr.uniform(0.008, 0.02)
    elif r < 0.38:
        ln, dxe = rr.uniform(0.008, 0.02), 0.0
    elif r < 0.70:
        ln, dxe = rr.uniform(0.022, 0.05), 0.0
    else:
        ln, dxe = rr.uniform(0.055, 0.11), 0.0
    up = rr.uniform(0.85, 1.0) if rr.random() < 0.62 else rr.uniform(0.0, 0.3)
    return mk_end(1, xb, ln, up, rr.uniform(0.8, 1.3), rr.uniform(0.012, 0.05), dxe)


def broken_board(L0, w, nstr, bend, seed, Tp=T, both_ends=False, xf=None):
    """Tabla = nstr tiras a lo largo de la veta; la rotura cae cerca de L0 desde el pivote, con +-1,4 cm de desorden."""
    bm = bmesh.new()
    rr = random.Random(seed)
    edges = partition(rr, w, nstr)
    xf = xf or bend
    for j in range(nstr):
        ya, yb = edges[j], edges[j + 1]
        hw0 = 0.5 * (yb - ya) - 0.00012
        yc0 = 0.5 * (ya + yb)
        xb = L0 + rr.uniform(-0.014, 0.012)
        e1 = free_end(rr, xb)
        e0 = None
        if both_ends:
            x0b = rr.uniform(0.018, 0.04)
            e0 = mk_end(-1, x0b, rr.choice([0.0, rr.uniform(0.012, 0.03), rr.uniform(0.03, 0.065)]),
                        rr.uniform(0.85, 1.0) if rr.random() < 0.6 else rr.uniform(0.0, 0.3), rr.uniform(0.8, 1.3),
                        rr.uniform(0.012, 0.04), rr.choice([-1, 1]) * rr.uniform(0.008, 0.02))
            if e0["len"] > 1e-5:
                e0["dxe"] = 0.0
        strip(bm, rr, hw0, yc0, Tp, xf, e0=e0, e1=e1, x0=0.0, gmax=rr.uniform(0.0008, 0.0025))
    return bm


def add_nails(bm, rr, bend, L, w, n):
    for _ in range(n):
        x = L * rr.uniform(0.18, 0.55)
        y = rr.uniform(-w * 0.3, w * 0.3)
        p0 = bend(x, y, -0.001)
        p1 = bend(x + rr.uniform(-0.004, 0.004), y + rr.uniform(-0.004, 0.004), -T - rr.uniform(0.012, 0.024))
        prism(bm, p0, p1, 0.0014, 2)


def make_board_obj(name, bm, mat_wood, M, loc, rot):
    C.uv_world(bm, 0.25, "wood")
    o = C.new_obj(bm, name, [mat_wood, M["split"], M["nail"]])
    for p in o.data.polygons:
        p.use_smooth = False
    o.location = loc
    o.rotation_euler = rot
    return o


# ------------------------------------------------------------------ tierra: montones y terrones con huecos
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


def fb(x, y, s, off):
    return noise.noise(Vector((x * s + off, y * s, off * 0.37)))


NE = 200
ESAMP = rrect_samples(NE)
D0 = -0.004
EHk, EDk, MASK = [], [], []
for (p, n) in ESAMP:
    m = fb(p.x, p.y, 11, 5.0) * 0.8 + fb(p.x, p.y, 27, 2.0) * 0.5
    mk = sm(0.05, 0.55, m)
    south = 1.0 + 0.3 * sm(0.0, -0.10, p.y)
    MASK.append(mk)
    EDk.append(0.005 + 0.085 * mk ** 0.8 * (0.8 + 0.35 * fb(p.x, p.y, 19, 8.0)))
    EHk.append((0.0004 + 0.021 * mk ** 1.1) * south)


def ez(k, t, qx, qy):
    if t >= 0.99:
        return 0.0006
    hf = min(max(0.55 + 0.9 * fb(qx, qy, 60, 9.0) + 0.35 * fb(qx, qy, 150, 3.0), 0.0), 1.5)
    return EHk[k] * (1 - max(t, 0.0)) ** 1.3 * hf + 0.0006


def earth_h(x, y):
    best, bd = 0, 9.0
    for k, (p, n) in enumerate(ESAMP):
        dd = (p.x - x) ** 2 + (p.y - y) ** 2
        if dd < bd:
            bd, best = dd, k
    p, n = ESAMP[best]
    d = (x - p.x) * n.x + (y - p.y) * n.y
    t = (d - D0) / (EDk[best] - D0)
    if t > 1:
        return 0.0006
    return ez(best, t, x, y)


def build_earth(M):
    bm = bmesh.new()
    TR = [0.0, 0.14, 0.30, 0.50, 0.72, 0.90, 1.0]
    rings = []
    for k, (p, n) in enumerate(ESAMP):
        ring = []
        for t in TR:
            q = p + n * (D0 + (EDk[k] - D0) * t)
            ring.append(bm.verts.new((q.x, q.y, ez(k, t, q.x, q.y))))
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
        f.smooth = True
    rng = random.Random(3)
    for n_ in range(46):
        while True:
            k = rng.randrange(NE)
            if rng.random() < 0.15 + 0.85 * MASK[k]:
                break
        p, nn = ESAMP[k]
        d = rng.uniform(-0.002, EDk[k] * 1.15)
        q = p + nn * d + Vector((rng.uniform(-0.008, 0.008), rng.uniform(-0.008, 0.008), 0))
        sz = 0.0035 + 0.010 * rng.random() ** 2
        res = bmesh.ops.create_uvsphere(bm, u_segments=6, v_segments=4, radius=1.0)
        rot = Matrix.Rotation(rng.uniform(0, 6.28), 3, "Z")
        h0 = earth_h(q.x, q.y)
        sx, sy = rng.uniform(0.9, 1.5), rng.uniform(0.8, 1.2)
        for v in res["verts"]:
            pp = Vector((v.co.x * sz * sx, v.co.y * sz * sy, v.co.z * sz * 0.6))
            pp += pp.normalized() * 0.45 * sz * noise.noise(Vector((pp.x * 90 + n_, pp.y * 90, pp.z * 90)))
            v.co = rot @ pp + Vector((q.x, q.y, h0 + sz * 0.22))
        for f in {f for v in res["verts"] for f in v.link_faces}:
            f.smooth = False
    C.uv_world(bm, 0.25, "tri")
    return C.new_obj(bm, "breach_earth", [M["soil"]])


# ------------------------------------------------------------------ astillas sueltas
def build_splinters(M):
    bm = bmesh.new()
    rr = random.Random(5)
    specs = []
    for _ in range(17):
        specs.append((rr.uniform(0.006, 0.11), rr.choice([rr.uniform(0.03, 0.06), rr.uniform(0.05, 0.11), rr.uniform(0.012, 0.03)])))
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

        def xf(x, y, z, R=R, base=base, ln=ln, th=th):
            return R @ Vector((x - ln / 2, y, z + th / 2)) + base

        e1 = mk_end(1, ln * rr.uniform(0.3, 0.5), 0.0, 0, 1.0, 0.0)
        e1["len"] = ln - e1["xb"]
        e1["xe"] = ln
        e1["up"] = rr.uniform(0.0, 1.0)
        e0 = None
        if rr.random() < 0.4:
            xb0 = ln * rr.uniform(0.15, 0.3)
            e0 = dict(side=-1, xb=xb0, xe=0.0, len=xb0, up=rr.uniform(0.0, 1.0), pw=1.0, cext=0.0, dxe=0.0)
        strip(bm, rr, hw, 0.0, th, xf, e0=e0, e1=e1, x0=0.0, gmax=0.0)
    C.uv_world(bm, 0.25, "wood")
    spl = C.new_obj(bm, "breach_splinters", [M["oak"], M["split"], M["nail"]])
    for p in spl.data.polygons:
        p.use_smooth = False
    return spl


# ------------------------------------------------------------------ construccion
def build(rawdir):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    noise.seed_set(1429)
    M = C.make_materials()
    name = "study_floor_breach"
    root = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(root)
    objs = []
    L = 0.21  # longitud de referencia de la curva de levantado
    # cuatro tablas: cada una gira sobre su borde superior en el canto de la abertura (pivote) y se parte en astillas
    bA = Bend(L, ra(34), 0.55, 1.4, 1)
    bm = broken_board(0.125, 0.136, 11, bA, 21)
    add_nails(bm, random.Random(61), bA, 0.125, 0.136, 3)
    objs.append(make_board_obj("board_A_L", bm, M["walnut"], M, (-HX, -0.047, -T / 2), (ra(1.5), 0, ra(-3.5))))
    bA2 = Bend(L, ra(23), 0.55, 1.4, -1)
    bm = broken_board(0.100, 0.136, 11, bA2, 22)
    add_nails(bm, random.Random(62), bA2, 0.100, 0.136, 2)
    objs.append(make_board_obj("board_A_R", bm, M["oak"], M, (HX, -0.047, -T / 2), (ra(-1.5), 0, ra(-3.0))))
    bB = Bend(L, ra(41), 0.55, 1.3, 1)
    bm = broken_board(0.140, 0.095, 8, bB, 23)
    add_nails(bm, random.Random(63), bB, 0.140, 0.095, 3)
    objs.append(make_board_obj("board_B_L", bm, M["walnut"], M, (-HX, 0.0775, -T / 2), (ra(-2), 0, ra(3.5))))
    bB2 = Bend(L, ra(15), 0.6, 1.2, -1)
    bm = broken_board(0.085, 0.095, 8, bB2, 24)
    add_nails(bm, random.Random(64), bB2, 0.085, 0.095, 2)
    objs.append(make_board_obj("board_B_R", bm, M["walnut"], M, (HX, 0.0775, -T / 2), (ra(1.5), 0, ra(3.0))))
    # trozo de tabla (roto por los dos extremos) tirado sobre el suelo, y otro caido en el pozo
    bm = broken_board(0.115, 0.058, 4, flat, 25, both_ends=True, xf=flat)
    h0 = earth_h(0.215, 0.20)
    objs.append(make_board_obj("board_C_loose", bm, M["oak"], M, (0.215, 0.20, h0 + T / 2 + 0.002), (ra(1.5), ra(-3), ra(24))))
    bm = broken_board(0.15, 0.08, 5, flat, 26, both_ends=True, xf=flat)
    objs.append(make_board_obj("board_D_fallen", bm, M["walnut"], M, (-0.14, -0.06, -0.03), (0, ra(62), ra(-16))))

    # ---------------- pozo (igual que T-629.14b)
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
    print("LAMP", tuple(round(c, 4) for c in lamp.location))
    if rawdir:
        C.export_selected(rawdir + "/" + name + ".glb", [o.name for o in bpy.data.objects])
        print("EXPORTED", rawdir)


args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
build(args[0] if args else None)
