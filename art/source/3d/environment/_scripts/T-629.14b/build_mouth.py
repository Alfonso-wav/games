"""T-629.14 boca de topera con marco: blender -b --factory-startup --python build_mouth.py
Ejes locales: origen = centro del frente de la topera a ras de suelo; la boca mira a -Y; el tunel entra hacia +Y."""
import sys
import math
import random

sys.path.insert(0, r"./art/source/3d/environment/_scripts/T-629.14b")
import bpy
import bmesh
from mathutils import Vector, noise, Matrix
import t629_14_common as C

random.seed(629)
noise.seed_set(629)

bpy.ops.wm.read_factory_settings(use_empty=True)
M = C.make_materials()
SOIL, BLACK = M["soil"], M["black"]

HW, HH = 0.07, 0.11           # paso: 140 de ancho x 110 de alto
WID, DEP, HGT = 0.30, 0.36, 0.15125
NX, NY, NZ = 30, 18, 13
DX, DY, DZ = WID / NX, DEP / NY, HGT / (NZ - 2 * 0 + 0) * 0 + 0.01375
Z0 = -0.0275
sm = C.smooth

# ---------------------------------------------------------------- terrazo de suelo + montículo + tunel + terrones (una malla)
bm = bmesh.new()


def quad(vs):
    try:
        return bm.faces.new(vs)
    except ValueError:
        return None


# ---- monticulo (cascaron de 5 caras)
mverts = {}


def mv(i, j, k):
    key = (i, j, k)
    if key not in mverts:
        mverts[key] = bm.verts.new((-WID / 2 + i * DX, j * DY, Z0 + k * DZ))
    return mverts[key]


mfaces = []
hole = lambda i, k: 5 <= i - 15 + 10 and False  # (sin uso)
# cara frontal y=0 (j=0): con hueco en i 8..22, k 2..10
for i in range(NX):
    for k in range(NZ):
        if 8 <= i < 22 and 2 <= k < 10:
            continue
        mfaces.append(quad([mv(i, 0, k), mv(i + 1, 0, k), mv(i + 1, 0, k + 1), mv(i, 0, k + 1)]))
for i in range(NX):
    for k in range(NZ):
        mfaces.append(quad([mv(i, NY, k), mv(i + 1, NY, k), mv(i + 1, NY, k + 1), mv(i, NY, k + 1)]))
for j in range(NY):
    for k in range(NZ):
        mfaces.append(quad([mv(0, j, k), mv(0, j + 1, k), mv(0, j + 1, k + 1), mv(0, j, k + 1)]))
        mfaces.append(quad([mv(NX, j, k), mv(NX, j + 1, k), mv(NX, j + 1, k + 1), mv(NX, j, k + 1)]))
for i in range(NX):
    for j in range(NY):
        mfaces.append(quad([mv(i, j, NZ), mv(i + 1, j, NZ), mv(i + 1, j + 1, NZ), mv(i, j + 1, NZ)]))
mfaces = [f for f in mfaces if f]
bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-5)
# referencias del anillo del hueco (vertices interiores de la cara frontal; no se sueldan)
ring_idx = []
for i in range(8, 22):
    ring_idx.append((i, 2))
for k in range(2, 10):
    ring_idx.append((22, k))
for i in range(22, 8, -1):
    ring_idx.append((i, 10))
for k in range(10, 2, -1):
    ring_idx.append((8, k))
ring_idx = [(i, k) for (i, k) in ring_idx]
# el anillo recorre: abajo (->), derecha (^), arriba (<-), izquierda (v); falta el vertice (22,10) -> ya esta; (8,2) esta como inicio
ring_verts = [mverts[(i, 0, k)] for (i, k) in ring_idx]
mound_faces_set = set(f for f in bm.faces)
mcenter = Vector((0, 0.18, 0.04))
for f in mound_faces_set:
    f.normal_update()
    if f.normal.dot(f.calc_center_median() - mcenter) < 0:
        f.normal_flip()


def front_dist(x, z):
    return max(abs(x) - HW, abs(z - HH / 2) - HH / 2)


# ---- deformacion del monticulo
for v in list(bm.verts):
    x, y, z = v.co
    c = 0.0 if z <= 0 else min(z / HGT, 0.93)
    k = 3.2 + (2.0 - 3.2) * sm(0.0, 0.2, y)
    w = math.sqrt(max(1 - c ** k, 0.02))
    # el ancho del paso (|x|<=HW) no se deforma; solo la tierra de fuera se redondea
    ax = abs(x)
    x2 = math.copysign(ax if ax <= HW + 1e-6 else HW + (ax - HW) * w, x)
    # los lados se cierran hacia atras: cupula, no caja
    x2 *= 1 - 0.38 * sm(0.04, 0.36, y)
    y2 = y * (1 - 0.30 * c ** 2)
    z2 = z * (1 - 0.62 * sm(0.0, 0.36, y) ** 0.8) if z > 0 else z
    v.co = Vector((x2, y2, z2))
# ---- T-629.14b: topera amontonada, no lapida. Planta redondeada, cupula y faldon de tierra que se funde con el barro
for v in list(bm.verts):
    x, y, z = v.co
    if y < 0.02:
        wgt = sm(0.012, 0.075, front_dist(x, z)) * 1.0
    else:
        wgt = 1.0
    cc = max(z, 0.0) / HGT
    # planta: del rectangulo a un ovalo (superelipse 3 -> elipse)
    px, py = x / 0.16, (y - 0.19) / 0.20
    r3 = (abs(px) ** 3 + abs(py) ** 3) ** (1 / 3)
    r2 = math.sqrt(px * px + py * py)
    sc_ = (r3 / r2) if r2 > 1e-6 else 1.0
    nx_, ny_ = px * sc_ * 0.16, 0.19 + py * sc_ * 0.20
    # faldon: la base se ensancha y se funde con el suelo (mas a los lados y detras que delante)
    flare = max(1.0 - min(cc, 1.0) * 1.7, 0.0) ** 1.5
    fx = 1 + 0.55 * flare
    fy_front = -0.07 * flare if y < 0.1 else 0.0
    fy_back = 0.10 * flare if y >= 0.1 else 0.0
    # cupula: la altura cae hacia los bordes de la planta
    rho = min(math.sqrt(px * px + py * py), 1.15)
    domef = 0.52 + 0.48 * max(1 - rho ** 2.0, 0.0)
    if z > 0:
        nz_ = z * domef * (1 + 0.45 * sm(0.0, 0.14, y))
    else:
        nz_ = z
    tx, ty = nx_ * fx * (1 + 0.28 * sm(0.02, 0.16, y)), ny_ + fy_front + fy_back
    v.co = Vector((x + (tx - x) * wgt, y + (ty - y) * wgt, z + (nz_ - z) * wgt))
bm.normal_update()
for v in list(bm.verts):
    x, y, z = v.co
    ramp = 1.0
    if y < 0.003:
        ramp = sm(0.012, 0.045, front_dist(x, z))
    n = noise.fractal(Vector((x * 22, y * 22, z * 22 + 3.1)), 0.6, 2.0, 4)
    n2 = noise.noise(Vector((x * 60, y * 60 + 9, z * 60)))
    d = (0.010 * n + 0.003 * n2) * ramp
    if z <= 0.0:
        d *= 0.2
    v.co = v.co + v.normal * d

# ---- tunel: anillos desde el hueco
N = 28
STEP = 0.0107
p_rel = [(v.co.x, v.co.z - HH / 2) for v in ring_verts]
rings = [list(ring_verts)]
for s in range(1, N + 1):
    y = s * STEP
    t = sm(0.0, 0.07, y)
    drop = -0.09 * (y / 0.30) ** 1.3
    cx = 0.018 * math.sin(y * 9.0) * sm(0.05, 0.3, y)
    f = 1.0 - 0.14 * (y / 0.30)
    if s >= N - 1:
        f *= 0.62 if s == N else 0.8
    ring = []
    for idx, (rx, rz) in enumerate(p_rel):
        e = ((abs(rx) / HW) ** 2.6 + (abs(rz) / (HH / 2)) ** 2.6) ** (1 / 2.6)
        ex, ez = (rx / e, rz / e) if e > 1e-6 else (rx, rz)
        px = rx + (ex - rx) * t
        pz = rz + (ez - rz) * t
        lump = noise.fractal(Vector((px * 30, y * 30, pz * 30 + 5)), 0.6, 2.0, 3) * 0.005 * sm(0.02, 0.1, y)
        ring.append(bm.verts.new((cx + px * f + lump, y, HH / 2 + drop + pz * f + lump)))
    rings.append(ring)
tube_faces = []
n_ring = len(p_rel)
for s in range(N):
    for i in range(n_ring):
        a, b = rings[s][i], rings[s][(i + 1) % n_ring]
        c2, d2 = rings[s + 1][(i + 1) % n_ring], rings[s + 1][i]
        f = quad([a, b, c2, d2])
        if f:
            tube_faces.append((f, s))
for f, s in tube_faces:
    f.normal_update()
    ctr = Vector((0, f.calc_center_median().y, HH / 2 - 0.09 * (f.calc_center_median().y / 0.30) ** 1.3))
    if f.normal.dot(ctr - f.calc_center_median()) < 0:
        f.normal_flip()
    f.material_index = 1 if s >= 19 else 0
cap = bm.faces.new(rings[N][::-1])
cap.normal_update()
if cap.normal.y > 0:
    cap.normal_flip()
cap.material_index = 1

# ---- parche de suelo (rejilla no uniforme, fina en el centro)
NPX, NPY = 40, 40
LX, LY, Y0 = 0.62, 0.66, -0.05


def pmap(s):
    return 0.4 * s + 0.6 * s ** 3


pv = {}


def ground_h(x, y):
    h = 0.010 * noise.fractal(Vector((x * 13, y * 13, 0.5)), 0.6, 2.0, 4) + 0.016 * noise.fractal(Vector((x * 5, y * 5, 7.3)), 0.6, 2.0, 3)
    for (bx, by, r, a) in ((0.21, -0.13, 0.12, 0.028), (-0.23, -0.10, 0.13, 0.024), (0.30, 0.10, 0.13, 0.03), (-0.31, 0.12, 0.12, 0.026),
                           (0.08, -0.33, 0.10, 0.014), (-0.12, -0.36, 0.09, 0.012)):
        h += a * math.exp(-((x - bx) ** 2 + (y - by) ** 2) / (r * r))
    # roce de salida: surco gastado delante del hueco
    if y < 0.02:
        h -= 0.009 * math.exp(-(x / 0.06) ** 2) * sm(-0.45, -0.05, y)
    return h


def pvert(i, j):
    key = (i, j)
    if key in pv:
        return pv[key]
    s, u = -1 + 2 * i / NPX, -1 + 2 * j / NPY
    x, y = LX * pmap(s), Y0 + LY * pmap(u)
    edge = min(i, j, NPX - i, NPY - j)
    if edge == 0:
        z = -0.06 if False else -0.012
    else:
        fade = sm(0, 3.0, edge)
        z = ground_h(x, y) * fade - 0.012 * (1 - fade)
    v = bm.verts.new((x, y, z))
    pv[key] = v
    return v


gfaces = []
for i in range(NPX):
    for j in range(NPY):
        xm = LX * pmap(-1 + 2 * (i + 0.5) / NPX)
        ym = Y0 + LY * pmap(-1 + 2 * (j + 0.5) / NPY)
        if abs(xm) < 0.082 and ym > 0.004 and ym < DEP - 0.03:
            continue
        gfaces.append(quad([pvert(i, j), pvert(i + 1, j), pvert(i + 1, j + 1), pvert(i, j + 1)]))
# faldon exterior (baja bajo el barro existente)
skirt = []
for (a, b) in [((i, 0), (i + 1, 0)) for i in range(NPX)] + [((i, NPY), (i + 1, NPY)) for i in range(NPX)] + \
        [((0, j), (0, j + 1)) for j in range(NPY)] + [((NPX, j), (NPX, j + 1)) for j in range(NPY)]:
    va, vb = pvert(*a), pvert(*b)
    la = bm.verts.new((va.co.x, va.co.y, -0.07))
    lb = bm.verts.new((vb.co.x, vb.co.y, -0.07))
    f = quad([va, vb, lb, la])
    if f:
        skirt.append(f)
for f in gfaces:
    if f:
        f.normal_update()
        if f.normal.z < 0:
            f.normal_flip()
for f in skirt:
    f.normal_update()
    if (f.calc_center_median() - Vector((0, 0.25, 0))).dot(f.normal) < 0:
        f.normal_flip()
    f.material_index = 0

# ---- terrones sueltos
clods = []
rng = random.Random(7)
for n in range(34):
    ang = rng.uniform(0, math.tau)
    r = rng.uniform(0.13, 0.5)
    x, y = r * math.cos(ang) * 0.9, 0.05 + r * math.sin(ang) * 0.9
    if abs(x) < 0.15 and 0 < y < 0.38:
        y = -abs(y) - 0.08
    if abs(x) < 0.09 and y < 0.0:
        x += math.copysign(0.1, x if x else 1)
    sz = rng.uniform(0.008, 0.026)
    z = ground_h(x, y)
    if abs(x) < 0.55 and -0.6 < y < 0.5:
        r_ = bmesh.ops.create_uvsphere(bm, u_segments=8, v_segments=5, radius=1.0)
        vs = r_["verts"]
        sx, sy, sz_ = sz * rng.uniform(0.9, 1.5), sz * rng.uniform(0.9, 1.5), sz * rng.uniform(0.55, 0.9)
        rot = Matrix.Rotation(rng.uniform(0, 6.28), 3, "Z")
        for v in vs:
            p = Vector((v.co.x * sx, v.co.y * sy, v.co.z * sz_))
            p += p.normalized() * 0.18 * sz * noise.noise(Vector((p.x * 90 + n, p.y * 90, p.z * 90)))
            v.co = rot @ p + Vector((x, y, z + sz_ * 0.35))
        for f in set(f for v in vs for f in v.link_faces):
            f.material_index = 0

# ---- UV triplanar y a objeto
C.uv_world(bm, 0.25, "tri")
for f in bm.faces:
    if f.material_index != 1 and f.material_index != 0:
        f.material_index = 0
soil_obj = C.new_obj(bm, "burrow_soil", [SOIL, BLACK])
for p in soil_obj.data.polygons:
    p.use_smooth = True


# ---------------------------------------------------------------- marco de madera y laton
def jag_box(bmx, cx, cy, cz, sx, sy, sz, cuts, jit, seed, grain_axis, tilt=(0, 0, 0), broken_head=False):
    t = bmesh.new()
    r = bmesh.ops.create_cube(t, size=1.0)
    edges = list(set(e for v in r["verts"] for e in v.link_edges))
    bmesh.ops.subdivide_edges(t, edges=edges, cuts=cuts, use_grid_fill=True)
    verts = list(t.verts)
    rr = random.Random(seed)
    rot = Matrix.Rotation(tilt[0], 3, "X") @ Matrix.Rotation(tilt[1], 3, "Y") @ Matrix.Rotation(tilt[2], 3, "Z")
    for v in verts:
        p = Vector((v.co.x * sx, v.co.y * sy, v.co.z * sz))
        p += Vector((rr.uniform(-jit, jit), rr.uniform(-jit, jit), rr.uniform(-jit, jit)))
        v.co = rot @ p + Vector((cx, cy, cz))
    if broken_head:
        top = max(v.co.z for v in verts)
        for v in verts:
            if v.co.z > top - 0.003:
                v.co.z += rr.uniform(-0.006, 0.002)
                v.co.x += rr.uniform(-0.002, 0.002)
    tm = bpy.data.meshes.new("_tmp")
    t.to_mesh(tm)
    t.free()
    bmx.from_mesh(tm)
    bpy.data.meshes.remove(tm)


bm2 = bmesh.new()
jag_box(bm2, -0.077, -0.004, 0.058, 0.014, 0.015, 0.128, 3, 0.0007, 1, 2, tilt=(0.01, 0.0, 0.015), broken_head=True)
jag_box(bm2, 0.077, -0.005, 0.057, 0.015, 0.014, 0.126, 3, 0.0007, 2, 2, tilt=(-0.012, 0.0, -0.02), broken_head=True)
jag_box(bm2, 0.001, -0.005, 0.1175, 0.178, 0.014, 0.013, 5, 0.0007, 3, 0, tilt=(0, 0.012, 0))
jag_box(bm2, 0.0, -0.012, -0.0015, 0.176, 0.026, 0.009, 4, 0.0009, 4, 0, tilt=(0, -0.01, 0.0))
# astillas largas en los extremos del dintel
for sx_, sg in ((-0.092, -1), (0.091, 1)):
    for q in range(2):
        jag_box(bm2, sx_ + sg * 0.006 * (q + 1), -0.006 - 0.004 * q, 0.1195 - 0.004 * q, 0.016 - 0.005 * q, 0.004, 0.0022, 2, 0.0002, 10 + q, 0)
C.uv_world(bm2, 0.25, "wood")
for f in bm2.faces:
    f.material_index = 0
frame = C.new_obj(bm2, "burrow_frame_wood", [M["oak"]])
for p in frame.data.polygons:
    p.use_smooth = False

bm3 = bmesh.new()
# escuadras de laton en las dos esquinas superiores + placa central
for sg in (-1, 1):
    jag_box(bm3, sg * 0.0775, -0.0125, 0.103, 0.011, 0.0016, 0.045, 1, 0.0002, 20 + sg, 2)
    jag_box(bm3, sg * 0.0575, -0.0125, 0.1185, 0.040, 0.0016, 0.011, 1, 0.0002, 22 + sg, 0)
    for (rx, rz) in ((sg * 0.0775, 0.090), (sg * 0.0775, 0.118), (sg * 0.050, 0.1185)):
        r = bmesh.ops.create_cone(bm3, cap_ends=True, segments=6, radius1=0.0024, radius2=0.0021, depth=0.002,
                                  matrix=Matrix.Translation((rx, -0.0138, rz)) @ Matrix.Rotation(math.pi / 2, 4, "X"))
jag_box(bm3, 0.0, -0.0125, 0.1175, 0.030, 0.0015, 0.012, 1, 0.0002, 31, 0)
C.uv_world(bm3, 0.1, "tri")
brass = C.new_obj(bm3, "burrow_frame_brass", [M["brass"]])
for p in brass.data.polygons:
    p.use_smooth = False

# ---------------------------------------------------------------- raiz, lampara y guardado
root = bpy.data.objects.new("garden_burrow_mouth", None)
bpy.context.scene.collection.objects.link(root)
root.empty_display_type = "PLAIN_AXES"
lamp = bpy.data.objects.new("lamp_point", None)
bpy.context.scene.collection.objects.link(lamp)
lamp.empty_display_type = "SPHERE"
lamp.empty_display_size = 0.01
lamp.location = (0.0, 0.16, 0.03)
for o in (soil_obj, frame, brass, lamp):
    o.parent = root

bpy.context.view_layer.update()
out = C.ENVDIR + "/garden_burrow_mouth.blend"
bpy.ops.wm.save_as_mainfile(filepath=out)
mesh_objs = [soil_obj, frame, brass]
print("MOUTH tris", C.tri_count(mesh_objs), "soil", C.tri_count([soil_obj]), "frame", C.tri_count([frame, brass]))
# medidas de la topera (el cascaron) y del paso
print("MOUTH saved", out)
