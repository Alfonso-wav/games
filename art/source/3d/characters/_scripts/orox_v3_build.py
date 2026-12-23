"""T-209.3 fase a: Orox v3, forma (variante B, capucha de neopreno, D-028).
Reentrante: parte de un Blender vacio y siempre reescribe orox_v3.blend.
    blender.exe -b --factory-startup --python orox_v3_build.py
Cuerpo completo de retopo limpia (loft de anillos), cuencas con ojos esfericos, rig v2 intacto (36 huesos),
pesos transferidos del v2, 7 sockets sobre la tela, shape keys del v2 + hood_low.
Unidades: 1 u = 1 m, origen en la base, mira a -Y."""
import bpy, bmesh, math, json, os
import numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

ROOT = "./art/source/3d/characters/"
V2 = ROOT + "orox_v2.blend"
OUT = ROOT + "orox_v3.blend"
LOG = ROOT + "_scripts/orox_v3_build.log.json"
bpy.ops.wm.read_factory_settings(use_empty=True)


def log(*a):
    print(*a, flush=True)


def pchip(xs, ys):
    xs = np.array(xs, float); ys = np.array(ys, float)
    h = np.diff(xs); d = np.diff(ys) / h
    m = np.zeros(len(xs))
    for i in range(1, len(xs) - 1):
        if d[i - 1] * d[i] > 0:
            w1 = 2 * h[i] + h[i - 1]; w2 = h[i] + 2 * h[i - 1]
            m[i] = (w1 + w2) / (w1 / d[i - 1] + w2 / d[i])
    m[0] = d[0]; m[-1] = d[-1]

    def f(x):
        x = np.clip(np.asarray(x, float), xs[0], xs[-1])
        i = np.clip(np.searchsorted(xs, x) - 1, 0, len(xs) - 2)
        t = (x - xs[i]) / h[i]
        h00 = 2 * t**3 - 3 * t**2 + 1; h10 = t**3 - 2 * t**2 + t
        h01 = -2 * t**3 + 3 * t**2; h11 = t**3 - t**2
        return h00 * ys[i] + h10 * h[i] * m[i] + h01 * ys[i + 1] + h11 * h[i] * m[i + 1]
    return f


def sstep(a, b, x):
    t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def gauss(x, c, s):
    return np.exp(-((np.asarray(x, float) - c) / s) ** 2)


def sp(v, n):
    return np.sign(v) * np.abs(v) ** (2.0 / n)


def make_mesh(name, rings, close_start=True, close_end=True):
    n = len(rings[0])
    verts = [tuple(p) for r in rings for p in r]
    faces = []
    for i in range(len(rings) - 1):
        for j in range(n):
            a = i * n + j; b = i * n + (j + 1) % n
            faces.append((a, b, b + n, a + n))
    if close_start:
        c = len(verts); verts.append(tuple(np.mean(rings[0], axis=0)))
        faces += [(j, c, (j + 1) % n) for j in range(n)]
    if close_end:
        c = len(verts); verts.append(tuple(np.mean(rings[-1], axis=0)))
        o = (len(rings) - 1) * n
        faces += [(o + j, o + (j + 1) % n, c) for j in range(n)]
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.update()
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def recalc(ob):
    bm = bmesh.new(); bm.from_mesh(ob.data)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(ob.data); bm.free()


# ------------------------------------------------------------ rig v2
with bpy.data.libraries.load(V2, link=False) as (src, dst):
    dst.objects = [o for o in src.objects if o in ("Orox_rig", "Orox_body") or o.endswith("_viz")]
rig = bpy.data.objects["Orox_rig"]
old_body = bpy.data.objects["Orox_body"]
for o in dst.objects:
    if o is not None:
        bpy.context.scene.collection.objects.link(o)
log("rig cargado", len(rig.data.bones), "huesos")
BONE = {b.name: (np.array(b.head_local), np.array(b.tail_local)) for b in rig.data.bones}
REST_V2 = {k: (v[0].tolist(), v[1].tolist()) for k, v in BONE.items()}

# ------------------------------------------------------------ tronco + cabeza
zs = np.concatenate([np.arange(0.42, 1.0, 0.02), np.arange(1.0, 1.09, 0.01), np.arange(1.09, 1.21, 0.005),
                     np.arange(1.21, 1.30, 0.012)])
zs = zs[zs < 1.299]
zs = np.concatenate([zs, [1.30]])
# T-209.4 f3: arange repetia los anillos z=1.00 y z=1.09 (flotantes): caras de area 0 y diedros de 60 grados
zs = zs[np.concatenate([[True], np.diff(zs) > 1e-6])]
SCAP = [0.2, 0.4, 0.6, 0.75, 0.86, 0.94, 0.985]
ZTOP = 1.40
zs = np.concatenate([zs, 1.30 + (ZTOP - 1.30) * np.array(SCAP)])

HW = pchip([.42, .46, .50, .56, .62, .70, .76, .80, .83, .86, .89, .92, .98, 1.06, 1.14, 1.22, 1.30],
           [.200, .210, .190, .136, .138, .165, .188, .196, .165, .128, .115, .128, .176, .226, .256, .272, .266])
RY = pchip([.42, .46, .50, .56, .62, .70, .78, .83, .87, .90, .95, 1.0, 1.08, 1.18, 1.26, 1.30],
           [.112, .118, .110, .092, .098, .118, .125, .112, .098, .105, .150, .190, .220, .230, .230, .224])
YC = pchip([.42, .50, .56, .70, .80, .86, .90, 1.0, 1.10, 1.20, 1.30],
           [.050, .035, .015, -.002, -.020, -.055, -.088, -.095, -.098, -.096, -.088])
NX = pchip([.42, .56, .80, .90, 1.0, 1.1, 1.2, 1.3], [2.7, 2.7, 2.8, 2.5, 2.5, 2.6, 2.6, 2.5])

# T-209.4 f3: probado un paso angular graduado (2->5 grados) y NO arregla la escalera de la sien (ver libreta); se mantiene el original.
# T-209.4 f4: la zona de 2 grados se amplia a la sien (x~0.18, t~-41): la escalera era el salto de densidad angular en t=-50
t_front = np.arange(-155, -25, 2.0)
t_rest = np.arange(-25, 205, 5.0)
TH = np.radians(np.concatenate([t_front, t_rest]))
NS = len(TH)
log("segmentos por anillo", NS, "anillos", len(zs))


def ring_params(z):
    z = float(z)
    zc = min(z, 1.30)
    hw, ry, yc, n = float(HW(zc)), float(RY(zc)), float(YC(zc)), float(NX(zc))
    if z > 1.30:
        s = (z - 1.30) / (ZTOP - 1.30)
        k = (1 - s**1.8) ** (1 / 1.8)
        hw *= k; ry *= k; yc += 0.07 * s**2
    return hw, ry, yc, n


def relief(x, y, z, cy, ry):
    wf = np.clip(-(y - cy) / max(ry, 1e-6), 0, 1)
    wb = np.clip((y - cy) / max(ry, 1e-6), 0, 1)
    ax = np.abs(x)
    d = 0.014 * gauss(z, 1.235, 0.024) * wf**1.3 * (1 - sstep(0.17, 0.24, ax))
    d = d + 0.008 * gauss(z, 1.082, 0.03) * gauss(ax, 0.15, 0.04) * wf
    d = d - 0.009 * gauss(z, 1.19, 0.035) * gauss(ax, 0.235, 0.035)
    d = d + 0.012 * gauss(z, 1.16, 0.07) * wb**2
    d = d - 0.006 * gauss(z, 1.02, 0.03) * wf * (1 - sstep(0.0, 0.1, ax))
    d = d + 0.010 * gauss(z, 0.905, 0.016)
    return d * (np.asarray(z) > 0.88)


rings = []
for z in zs:
    hw, ry, yc, n = ring_params(z)
    pts = np.zeros((NS, 3))
    pts[:, 0] = hw * sp(np.cos(TH), n)
    pts[:, 1] = yc + ry * sp(np.sin(TH), n)
    pts[:, 2] = z
    if z > 0.88:
        nx_ = pts[:, 0]; ny_ = pts[:, 1] - yc
        nrm = np.sqrt(nx_**2 / max(hw, 1e-6)**4 + ny_**2 / max(ry, 1e-6)**4) + 1e-9
        dxn, dyn = nx_ / max(hw, 1e-6)**2 / nrm, ny_ / max(ry, 1e-6)**2 / nrm
        dd = relief(pts[:, 0], pts[:, 1], z, yc, ry) * (1 if z < 1.30 else 1 - sstep(1.30, 1.36, z))
        pts[:, 0] += dxn * dd; pts[:, 1] += dyn * dd
    rings.append(pts)

# ojos (E1-E2)
EX, EZ, ER = 0.075, 1.165, 0.029


def surf_front(x, z):
    hw, ry, yc, n = ring_params(z)
    dy = -ry * max(1 - abs(x / hw) ** n, 0) ** (1 / n)
    y = yc + dy
    r = float(relief(np.array([x]), np.array([y]), z, yc, ry)[0]) if z > .88 else 0
    return y - r


y_brow = surf_front(EX, 1.235); y_chk = surf_front(EX, 1.082)
y_plane = y_brow + (y_chk - y_brow) * (EZ - 1.235) / (1.082 - 1.235)
TIP = y_plane + 0.002
CY = TIP + 1.03 * ER
YL = CY + 0.4 * 2 * ER - ER
log("plano ceja-pomulo y=%.4f  centro ojo y=%.4f  borde y=%.4f" % (y_plane, CY, YL))
OA, OB, OZ = 0.0258, 0.0183, EZ - 0.0044


def carve(P, ex):
    dx = (P[:, 0] - ex) / OA; dz = (P[:, 2] - OZ) / OB
    rn = np.sqrt(dx**2 + dz**2)
    front = P[:, 1] < (CY + 0.02)
    ynew = P[:, 1].copy()
    k = 1 - sstep(1.0, 2.5, rn)
    outer = (rn >= 1.0) & (rn < 2.5) & front
    dd = np.sqrt((P[:, 0] - ex)**2 + (P[:, 2] - EZ)**2)
    ysph = CY - np.sqrt(np.maximum(ER**2 - np.minimum(dd, ER)**2, 0))
    yedge = np.minimum(YL, ysph - 0.0015)          # el borde de la cuenca cubre la esfera (parpados)
    ynew[outer] = P[outer, 1] + (yedge[outer] - P[outer, 1]) * k[outer]
    inner = (rn < 1.0) & front
    d = np.sqrt((P[:, 0] - ex)**2 + (P[:, 2] - EZ)**2)
    ynew[inner] = CY - np.sqrt(np.maximum(ER**2 - np.minimum(d[inner], ER)**2, 0)) + 0.003
    return ynew, rn


def smooth_loft(flat, nz, ns, iters=24, lam=0.5):
    """T-209.4 f3: suaviza en y el loft entre el borde de la cuenca y la mejilla (anillo exterior rn 1.15-3.4).
    No toca la cuenca (rn < 1.1: el ojo aprobado) ni la zona lejana. Laplaciano en la rejilla anillo x angulo."""
    Y = flat[:, 1].reshape(nz, ns).copy(); X = flat[:, 0].reshape(nz, ns); Zg = flat[:, 2].reshape(nz, ns)
    S = np.zeros_like(Y)
    for ex in (EX, -EX):
        _, rn = carve(flat, ex)
        rn = rn.reshape(nz, ns)
        s = sstep(1.1, 1.5, rn) * (1 - sstep(2.9, 3.4, rn))
        s = s * (np.sign(X) == np.sign(ex)) * (np.abs(X) > 0.02) * (Y < CY + 0.02)
        S = np.maximum(S, s)
    for _ in range(iters):
        nb = (np.roll(Y, 1, 1) + np.roll(Y, -1, 1) + np.vstack([Y[:1], Y[:-1]]) + np.vstack([Y[1:], Y[-1:]])) / 4.0
        Y = Y + S * lam * (nb - Y)
    out = flat.copy(); out[:, 1] = Y.reshape(-1)
    return out


flat = np.concatenate(rings)
for ex in (EX, -EX):
    yn, rn = carve(flat, ex)
    m = (rn < 2.5) & (flat[:, 1] < CY + .02) & (np.sign(flat[:, 0]) == np.sign(ex)) & (np.abs(flat[:, 0]) > 0.02)
    flat[m, 1] = yn[m]
rings = [flat[i * NS:(i + 1) * NS].copy() for i in range(len(zs))]

torso = make_mesh("tmp_torso", rings, True, True)
recalc(torso)


# ------------------------------------------------------------ limbos
def tube(name, pts, rad_u, rad_v, nring=16, seg=20, n=2.4, vec_u=(1, 0, 0)):
    pts = np.array(pts, float)
    t = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))])
    tt = np.linspace(0, t[-1], nring)
    cl = np.stack([pchip(t, pts[:, i])(tt) for i in range(3)], axis=1)
    ru = pchip([a * t[-1] for a, b in rad_u], [b for a, b in rad_u])(tt)
    rv = pchip([a * t[-1] for a, b in rad_v], [b for a, b in rad_v])(tt)
    rr = []
    ang = np.linspace(0, 2 * np.pi, seg, endpoint=False)
    for i in range(nring):
        T = cl[min(i + 1, nring - 1)] - cl[max(i - 1, 0)]; T /= np.linalg.norm(T)
        u = np.array(vec_u, float); u = u - T * np.dot(u, T); u /= np.linalg.norm(u)
        v = np.cross(T, u)
        rr.append(np.array([cl[i] + u * ru[i] * sp(np.cos(a), n) + v * rv[i] * sp(np.sin(a), n) for a in ang]))
    ob = make_mesh(name, rr, True, True)
    recalc(ob)
    return ob


parts = [torso]
B = BONE
for side, sx in (("L", 1), ("R", -1)):
    sh = B["shoulder_" + side][0]; ua = B["upper_arm_" + side]; fa = B["forearm_" + side]; ha = B["hand_" + side]
    pts = [sh + np.array([-sx * 0.04, 0, 0.0]), ua[0], 0.5 * (ua[0] + ua[1]) + np.array([sx * .004, -.004, 0]), ua[1],
           0.5 * (fa[0] + fa[1]), fa[1], 0.5 * (ha[0] + ha[1]), ha[1] + np.array([sx * 0.004, -0.012, 0.0])]
    rad_u = [(0, .056), (.12, .054), (.30, .050), (.46, .0415), (.55, .048), (.64, .052), (.80, .036), (.86, .040), (.95, .040), (1.0, .02)]
    rad_v = [(0, .052), (.12, .050), (.30, .046), (.46, .038), (.55, .044), (.64, .046), (.80, .032), (.86, .026), (.95, .022), (1.0, .01)]
    parts.append(tube("tmp_arm_" + side, pts, rad_u, rad_v, nring=26, seg=20))
    th = B["thigh_" + side]; sn = B["shin_" + side]
    lp = [th[0] + np.array([0, -.005, .03]), 0.5 * (th[0] + th[1]), th[1], 0.5 * (sn[0] + sn[1]) + np.array([0, .01, 0]), sn[1] + np.array([0, 0, .02])]
    lu = [(0, .092), (.2, .088), (.45, .072), (.55, .060), (.64, .062), (.8, .050), (1.0, .039)]
    lv = [(0, .094), (.2, .090), (.45, .074), (.55, .058), (.64, .064), (.8, .050), (1.0, .039)]
    parts.append(tube("tmp_leg_" + side, lp, lu, lv, nring=24, seg=20))
    fx = sx * 0.085
    ys = np.linspace(0.036, -0.134, 12)
    ztop = pchip([-.134, -.10, -.05, 0.0, .02, .036], [.030, .042, .058, .082, .100, .104])
    fhw = pchip([-.134, -.10, -.05, 0.0, .02, .036], [.020, .032, .035, .035, .033, .028])
    ang = np.linspace(0, 2 * np.pi, 20, endpoint=False)
    fr = []
    for y in ys:
        zt = float(ztop(y)); zb = 0.0065
        cz = 0.5 * (zt + zb); hz = 0.5 * (zt - zb)
        fr.append(np.array([[fx + float(fhw(y)) * sp(np.cos(a), 2.6), y, cz + hz * sp(np.sin(a), 2.6)] for a in ang]))
    foot = make_mesh("tmp_foot_" + side, fr, True, True); recalc(foot); parts.append(foot)
    shw = pchip([-.136, -.10, -.05, 0.0, .02, .040], [.024, .034, .037, .037, .034, .029])
    sr = []
    for y in np.linspace(0.040, -0.136, 12):
        sr.append(np.array([[fx + float(shw(y)) * sp(np.cos(a), 3.2), y, 0.0035 + 0.0035 * sp(np.sin(a), 3.0)] for a in ang]))
    sole = make_mesh("tmp_sole_" + side, sr, True, True); recalc(sole); parts.append(sole)

for o in bpy.context.scene.objects:
    o.select_set(False)
for p in parts:
    p.select_set(True)
bpy.context.view_layer.objects.active = torso
bpy.ops.object.join()
body = bpy.context.view_layer.objects.active
body.name = "Orox_body"; body.data.name = "Orox_body"
# hombro izquierdo mas bajo (0,02 respecto al derecho): se aplica al cuerpo unido, brazo incluido
for v in body.data.vertices:
    x, z = v.co.x, v.co.z
    if x > 0.0:
        v.co.z = z - 0.0205 * float(sstep(0.02, 0.12, x)) * float(gauss(z, 0.84, 0.08))
# el cuerpo v2 ocupa ese nombre: renombrarlo antes de que choque
log("cuerpo", body.name)


for _m in list(bpy.data.materials):
    _m.name = "old_" + _m.name


def srgb2lin(v):
    v /= 255.0
    return v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4


def mat(name, srgb, rough):
    m = bpy.data.materials.new(name); m.use_nodes = True
    bsdf = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    c = srgb2lin(srgb)
    bsdf.inputs["Base Color"].default_value = (c, c, c * 1.03, 1)
    bsdf.inputs["Roughness"].default_value = rough
    if "Sheen Weight" in bsdf.inputs:
        bsdf.inputs["Sheen Weight"].default_value = 0.0
    return m


for m in (mat("ms_orox_cloth", 27, .90), mat("ms_orox_knit", 29, .88),
          mat("ms_orox_neoprene", 31, .78), mat("ms_orox_rubber", 25, .75)):
    body.data.materials.append(m)
bm = bmesh.new(); bm.from_mesh(body.data)
bm.faces.ensure_lookup_table()
for f in bm.faces:
    c = f.calc_center_median()
    idx = 0
    if 0.9 < c.z < 1.43 and abs(c.x) < 0.3 and abs(c.y) < 0.4 and f.calc_area() < 0.01:
        idx = 1
        if c.y < -0.24 and 1.07 < c.z < 1.30 and abs(c.x) < 0.17:
            idx = 2
    if c.z < 0.012 and abs(c.x) > 0.04:
        idx = 3
    f.material_index = idx
bm.to_mesh(body.data); bm.free()
for p in body.data.polygons:
    p.use_smooth = True


# ------------------------------------------------------------ ojos
def eye_sphere(name, ex, r):
    bmx = bmesh.new()
    bmesh.ops.create_uvsphere(bmx, u_segments=16, v_segments=12, radius=r)
    bmesh.ops.rotate(bmx, verts=bmx.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(math.radians(90), 3, 'X'))
    for v in bmx.verts:
        v.co += Vector((ex, CY, EZ))
    me = bpy.data.meshes.new(name); bmx.to_mesh(me); bmx.free()
    for p in me.polygons:
        p.use_smooth = True
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def basic(name, col, rough, alpha=1.0, emit=None):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = col; b.inputs["Roughness"].default_value = rough
    b.inputs["Alpha"].default_value = alpha
    if "Sheen Weight" in b.inputs:
        b.inputs["Sheen Weight"].default_value = 0.0
    if emit:
        b.inputs["Emission Color"].default_value = emit; b.inputs["Emission Strength"].default_value = 1.0
    return m


eyes = {}
for side, ex in (("L", EX), ("R", -EX)):
    e = eye_sphere("orox_eye_" + side, ex, ER)
    e.data.materials.append(basic("orox_eye_" + side, (0.02, 0.10, 0.30, 1), 0.2, emit=(0.05, 0.3, 1.0, 1)))
    c = eye_sphere("orox_cornea_" + side, ex, ER * 1.03)
    c.data.materials.append(basic("orox_cornea_" + side, (1, 1, 1, 1), 0.02, alpha=0.08))
    eyes[side] = (e, c)

# ------------------------------------------------------------ shape keys
body.shape_key_add(name="Basis", from_mix=False)
co0 = np.array([tuple(v.co) for v in body.data.vertices])


def key(name, fn):
    sk = body.shape_key_add(name=name, from_mix=False)
    co = co0.copy(); fn(co)
    for i, v in enumerate(co):
        sk.data[i].co = v


def eye_zone(ex):
    dx = (co0[:, 0] - ex) / OA; dz = (co0[:, 2] - OZ) / OB
    rn = np.sqrt(dx**2 + dz**2)
    w = 1 - sstep(1.0, 2.6, rn)
    w = np.where((np.sign(co0[:, 0]) == np.sign(ex)) & (co0[:, 1] < CY + 0.02) & (rn < 2.6), w, 0.0)
    return w, dx


def lids(co, ex, up=0.0, low=0.0, close=0.0, slope=0.0):
    w, dx = eye_zone(ex)
    upper = (co0[:, 2] > OZ).astype(float)
    inner = np.clip(-(1 if ex > 0 else -1) * dx, -1, 1)
    co[:, 2] += w * (upper * (up - close * 0.0377 + slope * inner * 0.006) + (1 - upper) * low)
    co[:, 1] += w * upper * (-close * 0.010)


def k_sq(ex):
    def f(co):
        w, dx = eye_zone(ex)
        u = (co0[:, 2] > OZ).astype(float)
        co[:, 2] += w * (u * -0.007 + (1 - u) * 0.008)
    return f


key("eye_blink", lambda co: [lids(co, ex, close=1.0) for ex in (EX, -EX)])
key("eye_squint_L", k_sq(EX))
key("eye_squint_R", k_sq(-EX))
key("eye_wide", lambda co: [lids(co, ex, up=0.006, low=-0.004) for ex in (EX, -EX)])
key("eye_angry", lambda co: [lids(co, ex, slope=-1.0, up=-0.003) for ex in (EX, -EX)])
key("eye_sad", lambda co: [lids(co, ex, slope=1.0, up=-0.001) for ex in (EX, -EX)])
key("eye_tic", lambda co: lids(co, EX, close=0.45))


def k_hood(co):
    wf = np.clip(-(co0[:, 1] + 0.1) / 0.236, 0, 1)
    w = sstep(1.115, 1.2, co0[:, 2]) * (1 - sstep(1.30, 1.38, co0[:, 2])) * wf * (co0[:, 2] > OZ + .01)
    co[:, 2] -= 0.014 * w
    co[:, 1] -= 0.004 * w


key("hood_low", k_hood)
for sk in body.data.shape_keys.key_blocks:
    sk.value = 0.0

# ------------------------------------------------------------ pesos + armature
old_body.name = "old_v2_body"
body.name = "Orox_body"
for g in old_body.vertex_groups:
    body.vertex_groups.new(name=g.name)
bpy.ops.object.select_all(action='DESELECT')
bpy.context.view_layer.objects.active = body
body.select_set(True)
dt = body.modifiers.new("dt", 'DATA_TRANSFER')
dt.object = old_body
dt.use_vert_data = True
dt.data_types_verts = {'VGROUP_WEIGHTS'}
dt.vert_mapping = 'POLYINTERP_NEAREST'
# con shape keys, el modificador no se puede aplicar: se evalua y se vuelcan los pesos
dg = bpy.context.evaluated_depsgraph_get()
ev = body.evaluated_get(dg)
vgn = [g.name for g in body.vertex_groups]
W = {}
for v in ev.data.vertices:
    W[v.index] = {vgn[g.group]: g.weight for g in v.groups}
body.modifiers.remove(dt)
for i, d in W.items():
    for n, w in d.items():
        if w > 0:
            body.vertex_groups[n].add([i], w, 'REPLACE')
for side, (e, c) in eyes.items():
    for ob in (e, c):
        g = ob.vertex_groups.new(name="eye_" + side)
        g.add(list(range(len(ob.data.vertices))), 1.0, 'REPLACE')
        ob.parent = rig
        am = ob.modifiers.new("Armature", 'ARMATURE'); am.object = rig
body.parent = rig
am = body.modifiers.new("Armature", 'ARMATURE'); am.object = rig
vg = {g.name: g for g in body.vertex_groups}
for v in body.data.vertices:
    if sum(g.weight for g in v.groups) < 0.5:
        vg["head" if v.co.z > 0.9 else "hips"].add([v.index], 1.0, 'REPLACE')
bpy.data.objects.remove(old_body)
for _m in [m for m in bpy.data.materials if m.name.startswith("old_")]:
    bpy.data.materials.remove(_m)

# ------------------------------------------------------------ sockets
bm2 = bmesh.new(); bm2.from_mesh(body.data)
tree = BVHTree.FromBMesh(bm2)
bpy.ops.object.select_all(action='DESELECT')
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode='EDIT')
SOCK = {}
for b in rig.data.edit_bones:
    if not b.name.startswith("socket_"):
        continue
    h = Vector(b.head); d = (Vector(b.tail) - Vector(b.head)).normalized()
    best = None
    start = h - d * 0.25
    for _ in range(8):
        loc, nrm, idx, dist = tree.ray_cast(start, d)
        if loc is None:
            break
        if nrm.dot(d) > 0.5 and (best is None or (loc - h).length < (best[0] - h).length):
            best = (loc.copy(), nrm.copy())
        start = loc + d * 1e-4
    if best is None:
        loc, nrm, idx, dist = tree.find_nearest(h)
        best = (loc.copy(), nrm.copy())
    loc, nrm = best
    old_h = np.array(b.head)
    b.head = loc
    b.tail = loc + nrm * 0.05
    SOCK[b.name] = round(float(np.abs(np.array(loc) - old_h).max() * 1000), 1)
bm2.free()
bpy.ops.object.mode_set(mode='OBJECT')
log("sockets (mm movido)", SOCK)
for o in bpy.data.objects:
    if o.name.endswith("_viz"):
        o.hide_viewport = True; o.hide_render = True

bpy.ops.object.select_all(action='DESELECT')
bpy.ops.wm.save_as_mainfile(filepath=OUT)
tris = sum(len(p.vertices) - 2 for p in body.data.polygons)
eye_tris = sum(len(p.vertices) - 2 for e, c in eyes.values() for o in (e, c) for p in o.data.polygons)
torso_w = {"%.2f" % r[0, 2]: round(float(np.ptp(r[:, 0])), 4) for r in rings if abs((r[0, 2] * 50) - round(r[0, 2] * 50)) < 1e-6 and r[0, 2] < 1.0}
info = {"torso_w": torso_w, "tris_body": tris, "tris_eyes_corneas": eye_tris, "sockets_mm": SOCK,
        "eye": {"ER": ER, "EX": EX, "EZ": EZ, "CY": CY, "TIP": TIP, "YL": YL, "y_plane": y_plane},
        "bones": len(rig.data.bones), "shape_keys": [k.name for k in body.data.shape_keys.key_blocks],
        "materials_body": [m.name for m in body.data.materials], "rest_v2": REST_V2}
json.dump(info, open(LOG, "w"), indent=1)
log("OK", {k: v for k, v in info.items() if k != "rest_v2"})
