# T-391 can_0417 - construye la lata (Blender sin interfaz, reentrante: parte de cero y sobrescribe).
#   blender.exe -b --python can_0417_build.py
# Requiere las texturas de can_0417_tex.py. Escribe el .blend y el .glb. Ejes de Blender: Z arriba, etiqueta a -Y.
import bpy, bmesh, math, os, sys, json, random
from mathutils import Vector, Matrix
HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else "./art/source/3d/props/_scripts"
sys.path.insert(0, HERE)
from can_0417_common import *
ROOT = "."
V2 = "--v2" in sys.argv     # T-494: variante en _wip, texturas desde art/source/2d/textures (no toca lo que revisa el CEO)
BLEND = ROOT + ("/art/source/3d/props/_wip/can_0417_v2.blend" if V2 else "/art/source/3d/props/can_0417.blend")
GLB = ROOT + ("/art/source/3d/props/_wip/can_0417_v2.glb" if V2 else "/game/assets/models/props/can_0417.glb")
TEX = ROOT + ("/art/source/2d/textures/can_0417_v2_" if V2 else "/game/assets/textures/can_0417_")
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.unit_settings.system = "METRIC"; sc.unit_settings.scale_length = 1.0
rng = random.Random(417)
D2R = math.radians
ang = lambda k: D2R(15.0 * k)
tileuv = lambda tile, x, y: ((TILE_CX[tile] + x * PXM) / ATLAS, 1 - (TILE_Y - y * PXM) / ATLAS)


def make(name, verts, faces, origin=(0, 0, 0), parent=None):
    """verts en mundo; faces = [[(vi, u, v), ...]]; el objeto queda con origen en `origin`, rot 0, escala 1."""
    me = bpy.data.meshes.new(name)
    o = bpy.data.objects.new(name, me)
    sc.collection.objects.link(o)
    ox = Vector(origin)
    bm = bmesh.new()
    bv = [bm.verts.new(Vector(v) - ox) for v in verts]
    uvl = bm.loops.layers.uv.new("UVMap")
    for f in faces:
        fc = bm.faces.new([bv[i] for i, _, _ in f])
        fc.smooth = True
        for lp, (_, u, v) in zip(fc.loops, f):
            lp[uvl].uv = (u, v)
    bm.to_mesh(me); bm.free()
    o.location = ox
    if parent:
        o.parent = parent
    return o


# ---------------------------------------------------------------- cuerpo
def ring_pts(r, z, k_mod=None):
    return [Vector((r * math.cos(ang(k)), r * math.sin(ang(k)), z)) for k in range(N)]

rings = [ring_pts(r, z) for _, z, r in RINGS]
RI = {n: i for i, (n, _, _) in enumerate(RINGS)}
# abolladuras en geometria (pisoton, costura de abajo): radio hacia dentro
dent_k = int(round(DENT_ANG / 15))
disp = {}   # (anillo, k) -> mm hacia dentro; la pared interior los sigue (si no, la exterior atraviesa la interior)
for ri, wgt in (("M1", 0.28), ("M2", 1.0), ("M3", 0.28)):
    for dk, f in ((0, 1.0), (1, 0.55), (-1, 0.55), (2, 0.18), (-2, 0.18)):
        k = (dent_k + dk) % N
        p = rings[RI[ri]][k]
        disp[(ri, k)] = DENT_DEPTH * wgt * f
        s = (math.hypot(p.x, p.y) - DENT_DEPTH * wgt * f) / math.hypot(p.x, p.y)
        rings[RI[ri]][k] = Vector((p.x * s, p.y * s, p.z))
sd_k = int(round(SEAMDENT_ANG / 15))
for ri, wgt in (("C", 1.0), ("B", 0.7), ("G1", 0.3)):
    for dk, f in ((0, 1.0), (1, 0.5), (-1, 0.5)):
        k = (sd_k + dk) % N
        p = rings[RI[ri]][k]
        disp[(ri, k)] = disp.get((ri, k), 0) + SEAMDENT_DEPTH * wgt * f
        s = (math.hypot(p.x, p.y) - SEAMDENT_DEPTH * wgt * f) / math.hypot(p.x, p.y)
        rings[RI[ri]][k] = Vector((p.x * s, p.y * s, p.z))
# filo de apertura (J): dentado e irregular; la bisagra (filas 4..8) en una cuerda recta
J = []
jit = []
for k in range(N):
    if HINGE_ROWS[0] <= k <= HINGE_ROWS[1]:
        r, dz = J_R, 0.0
        x, y = r * math.cos(ang(k)), r * math.sin(ang(k))
        if HINGE_ROWS[0] < k < HINGE_ROWS[1]:
            y = HINGE_Y
        J.append(Vector((x, y, J_Z))); jit.append(0.0)
    else:
        dr = rng.uniform(-0.0009, 0.0007)
        dz = -rng.choice([0.0, 0.0012, 0.0019, 0.0026, 0.0012, 0.0029])
        r = J_R + dr
        J.append(Vector((r * math.cos(ang(k)), r * math.sin(ang(k)), J_Z + dz))); jit.append(dz)
INNER = [("i95", 0.095, 0.0357, None), ("i75", 0.075, 0.0368, "M3"), ("i565", 0.0565, 0.0368, "M2"), ("i38", 0.038, 0.0368, "M1"), ("i165", 0.0165, 0.0360, "G1")]
inner_rings = []
for nm_, z_, r_, ref in INNER:
    pts = []
    for k in range(N):
        rr = r_ - (disp.get((ref, k), 0.0) if ref else 0.0)
        pts.append(Vector((rr * math.cos(ang(k)), rr * math.sin(ang(k)), z_)))
    inner_rings.append((nm_, z_, pts))
FL = ring_pts(FL_R, FL_Z)
verts, idx = [], {}
def addv(key, p):
    idx[key] = len(verts); verts.append(p); return idx[key]
for ri in range(len(RINGS)):
    for k in range(N):
        addv(("w", ri, k), rings[ri][k])
for k in range(N):
    addv(("j", k), J[k]); addv(("f", k), FL[k])
    for nm_, z_, pts in inner_rings:
        addv((nm_, k), pts[k])
cb = addv("cbase", Vector((0, 0, 0)))
cf = addv("cfloor", Vector((0, 0, FL_Z)))
faces = []
wv = lambda z: wall_v(z)
for ri in range(len(RINGS) - 1):
    z0, z1 = RINGS[ri][1], RINGS[ri + 1][1]
    for k in range(N):
        a, b = k, (k + 1) % N
        faces.append([(idx[("w", ri, a)], k / N, wv(z0)), (idx[("w", ri, b)], (k + 1) / N, wv(z0)),
                      (idx[("w", ri + 1, b)], (k + 1) / N, wv(z1)), (idx[("w", ri + 1, a)], k / N, wv(z1))])
for k in range(N):                       # base plana
    a, b = k, (k + 1) % N
    pa, pb = rings[0][a], rings[0][b]
    faces.append([(cb, *tileuv("base", 0, 0)), (idx[("w", 0, b)], *tileuv("base", pb.x, pb.y)), (idx[("w", 0, a)], *tileuv("base", pa.x, pa.y))])
H_ = len(RINGS) - 1
for k in range(N):                       # corona plana H -> J (cara superior)
    a, b = k, (k + 1) % N
    vt = 1 - 6 / ATLAS
    faces.append([(idx[("w", H_, a)], k / N, 1.0), (idx[("w", H_, b)], (k + 1) / N, 1.0), (idx[("j", b)], (k + 1) / N, vt), (idx[("j", a)], k / N, vt)])
for k in range(N):                       # pared interior (hacia dentro), por tramos que siguen las abolladuras
    a, b = k, (k + 1) % N
    chain = [("j", J_Z)] + [(nm_, z_) for nm_, z_, _ in inner_rings] + [("f", FL_Z)]
    for (n0, z0), (n1, z1) in zip(chain[:-1], chain[1:]):
        faces.append([(idx[(n0, a)], k / N, inwall_v(z0)), (idx[(n0, b)], (k + 1) / N, inwall_v(z0)), (idx[(n1, b)], (k + 1) / N, inwall_v(z1)), (idx[(n1, a)], k / N, inwall_v(z1))])
    pa, pb = FL[a], FL[b]
    faces.append([(cf, *tileuv("floor", 0, 0)), (idx[("f", a)], *tileuv("floor", pa.x, pa.y)), (idx[("f", b)], *tileuv("floor", pb.x, pb.y))])
# solapa de etiqueta (3 filas x 2 columnas), arriba pegada y abajo levantada
fl_rows = [(0.0003, 0.0370), (0.0042, 0.0318), (0.0100, 0.0262)]
fl_cols = (26.0, 38.0)   # T-486: solapa pintada en u 0,80-0,88 de la tira, girada +0,25 -> 0,05-0,13 (antes 294-306)
fi = {}
for ri_, (dr_, z_) in enumerate(fl_rows):
    for ci, a0 in enumerate(fl_cols):
        r = 0.0375 + dr_
        fi[(ri_, ci)] = addv(("fl", ri_, ci), Vector((r * math.cos(D2R(a0)), r * math.sin(D2R(a0)), z_)))
for ri_ in range(2):
    f = []
    for (rr, cc) in ((ri_, 0), (ri_, 1), (ri_ + 1, 1), (ri_ + 1, 0)):
        zz_ = fl_rows[rr][1] if rr == 0 else LABEL_Z[0] + (fl_rows[rr][1] - fl_rows[2][1]) + 0.0  # uv sobre la etiqueta
        f.append((fi[(rr, cc)], fl_cols[cc] / 360.0, wall_v(min(max(fl_rows[rr][1] - 0.0, 0.0), H))))
    # orientar hacia fuera
    p = [verts[i] for i, _, _ in f]
    n = (p[1] - p[0]).cross(p[2] - p[0])
    c = sum(p, Vector()) / 4
    if n.dot(Vector((c.x, c.y, 0))) < 0:
        f = f[::-1]
    faces.append(f)
root = bpy.data.objects.new("can_0417", None)
root.empty_display_type = "PLAIN_AXES"; root.empty_display_size = 0.02
sc.collection.objects.link(root)
body = make("can_0417_body", verts, faces, parent=root)

# ---------------------------------------------------------------- tapa (origen en la bisagra, rotacion horneada)
def lid_pts():
    r1 = [Vector((0.0175 * math.cos(ang(k)), 0.0175 * math.sin(ang(k)), 0.0)) for k in range(N)]
    r2 = []
    for k in range(N):
        if HINGE_ROWS[0] <= k <= HINGE_ROWS[1]:
            x, y = J_R * math.cos(ang(k)), J_R * math.sin(ang(k))
            if HINGE_ROWS[0] < k < HINGE_ROWS[1]:
                y = HINGE_Y
            r2.append(Vector((x, y, 0.0)))
        else:
            r = 0.0343 + rng.choice([-0.0016, -0.0007, 0.0, 0.0006, 0.0011, -0.0021, 0.0009])
            r2.append(Vector((r * math.cos(ang(k)), r * math.sin(ang(k)), 0.0)))
    return r1, r2
r1, r2 = lid_pts()
# abolladura de la tapa (3 mm hacia abajo, lado lejano)
for k, f in ((18, 1.0), (17, 0.6), (19, 0.6)):
    r1[k] = r1[k] + Vector((0, 0, -0.0032 * f))
    r2[k] = r2[k] + Vector((0, 0, -0.0013 * f))
base_pts = [Vector((0, 0, 0))] + r1 + r2     # indices: 0 centro, 1..24 anillo1, 25..48 anillo2
planar = [(v.x, v.y) for v in base_pts]      # uv sobre la posicion cerrada
def lid_world(p, layer_z):
    q = Vector((p.x, p.y, J_Z + layer_z + p.z))
    if p.y < -1e-6:                           # pliegue a media tapa: la mitad lejana se abre FOLD_DEG mas
        a = -D2R(FOLD_DEG)
        dy, dz = q.y, q.z - J_Z
        q = Vector((q.x, dy * math.cos(a) - dz * math.sin(a), J_Z + dy * math.sin(a) + dz * math.cos(a)))
    a = -D2R(LID_OPEN_DEG)                    # bisagra: cuerda y = HINGE_Y, z = J_Z (rotacion negativa sobre X = hacia +Y)
    dy, dz = q.y - HINGE_Y, q.z - J_Z
    return Vector((q.x, HINGE_Y + dy * math.cos(a) - dz * math.sin(a), J_Z + dy * math.sin(a) + dz * math.cos(a)))
lverts, lfaces = [], []
for layer, tile, dz_, flip in (("out", "lid_out", 0.0002, False), ("in", "lid_in", -0.0002, True)):
    off = len(lverts)
    for p in base_pts:
        lverts.append(lid_world(p, dz_))
    uv = [tileuv(tile, x, y) for x, y in planar]
    tri = lambda a, b, c: [(off + a, *uv[a]), (off + b, *uv[b]), (off + c, *uv[c])]
    for k in range(N):
        a, b = 1 + k, 1 + (k + 1) % N
        A, B = 25 + k, 25 + (k + 1) % N
        t = tri(0, a, b)
        q = [(off + a, *uv[a]), (off + A, *uv[A]), (off + B, *uv[B]), (off + b, *uv[b])]
        lfaces += [t[::-1] if flip else t, q[::-1] if flip else q]
lid = make("can_0417_lid", lverts, lfaces, origin=(0, HINGE_Y, J_Z), parent=root)

# ---------------------------------------------------------------- asa de alambre
a_ = 0.0372; zh = 0.1000; zt = GRIP_Z
path = []
path.append(Vector((a_ - 0.0032, 0.0, zh)))                 # extremo dentro del agujero (+X)
NT = 11
for i in range(NT):
    t = math.pi * i / (NT - 1)
    path.append(Vector((a_ * math.cos(t) + 0.0012 * math.sin(t), 0.0042 * math.sin(2 * t) + 0.0011 * math.sin(t), zh + (zt - zh) * math.sin(t))))
path.append(Vector((-a_ + 0.0032, 0.0, zh)))
gi = 1 + NT // 2
grip_pos = path[gi]
hverts, hfaces = [], []
SIDES = 5
for i, p in enumerate(path):
    T = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized()
    n1 = T.cross(Vector((0, 1, 0))).normalized()
    n2 = T.cross(n1).normalized()
    for j in range(SIDES):
        th = 2 * math.pi * j / SIDES
        hverts.append(p + 0.001 * (math.cos(th) * n1 + math.sin(th) * n2))
L_ = len(path) - 1
for i in range(L_):
    for j in range(SIDES):
        j2 = (j + 1) % SIDES
        ids = [i * SIDES + j, i * SIDES + j2, (i + 1) * SIDES + j2, (i + 1) * SIDES + j]
        vv = [(i / L_ * 0.98 + 0.01), (i + 1) / L_ * 0.98 + 0.01]
        v0 = 1 - (934 + 80 * j / SIDES) / ATLAS; v1 = 1 - (934 + 80 * (j + 1) / SIDES) / ATLAS
        f = [(ids[0], vv[0], v0), (ids[1], vv[0], v1), (ids[2], vv[1], v1), (ids[3], vv[1], v0)]
        p0 = [hverts[a] for a, _, _ in f]
        cen = sum(p0, Vector()) / 4
        axis = (path[i] + path[i + 1]) / 2
        n = (p0[1] - p0[0]).cross(p0[2] - p0[0])
        if n.dot(cen - axis) < 0:
            f = f[::-1]
        hfaces.append(f)
handle = make("can_0417_handle", hverts, hfaces, parent=root)
grip = bpy.data.objects.new("can_0417_grip", None)
grip.empty_display_type = "SPHERE"; grip.empty_display_size = 0.004
sc.collection.objects.link(grip)
grip.parent = root
grip.location = grip_pos

# ---------------------------------------------------------------- material unico + atlas
def img(name, cs):
    im = bpy.data.images.load(TEX + name.replace("can_0417_", "", 1))
    im.name = name
    im.colorspace_settings.name = cs
    im.pack()
    return im
mat = bpy.data.materials.new("ms_can_0417")
mat.use_nodes = True
nt = mat.node_tree
nt.nodes.clear()
out = nt.nodes.new("ShaderNodeOutputMaterial"); out.location = (700, 0)
bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled"); bsdf.location = (400, 0)
nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
ta = nt.nodes.new("ShaderNodeTexImage"); ta.image = img("can_0417_albedo.png", "sRGB"); ta.location = (-300, 300)
tn = nt.nodes.new("ShaderNodeTexImage"); tn.image = img("can_0417_normal.png", "Non-Color"); tn.location = (-500, -100)
tr = nt.nodes.new("ShaderNodeTexImage"); tr.image = img("can_0417_rough.png", "Non-Color"); tr.location = (-500, -420)
for t in (ta, tn, tr):
    t.interpolation = "Linear"; t.extension = "EXTEND"
nm = nt.nodes.new("ShaderNodeNormalMap"); nm.location = (0, -200); nm.uv_map = "UVMap"; nm.inputs["Strength"].default_value = 1.0
sp = nt.nodes.new("ShaderNodeSeparateColor"); sp.location = (-200, -420)
nt.links.new(ta.outputs["Color"], bsdf.inputs["Base Color"])
nt.links.new(tn.outputs["Color"], nm.inputs["Color"]); nt.links.new(nm.outputs["Normal"], bsdf.inputs["Normal"])
nt.links.new(tr.outputs["Color"], sp.inputs["Color"])
nt.links.new(sp.outputs["Green"], bsdf.inputs["Roughness"]); nt.links.new(sp.outputs["Blue"], bsdf.inputs["Metallic"])
mat.use_backface_culling = False
for o in (body, lid, handle):
    o.data.materials.append(mat)
bpy.ops.object.select_all(action="DESELECT")
# ---------------------------------------------------------------- guardar + exportar
os.makedirs(os.path.dirname(BLEND), exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=BLEND)
rep = {"grip": [round(c, 5) for c in grip.matrix_world.translation], "J_tooth_z_mm": [round(1000 * z, 2) for z in jit]}
sel = [o for o in sc.objects]
for o in sel:
    o.select_set(True)
bpy.context.view_layer.objects.active = root
bpy.ops.export_scene.gltf(filepath=GLB, export_format="GLB", export_yup=True, export_apply=True, use_visible=True,
                          export_animations=False, export_cameras=False, export_lights=False, export_materials="EXPORT", export_image_format="AUTO")
dg = bpy.context.evaluated_depsgraph_get()
tris = 0
for o in sc.objects:
    if o.type == "MESH":
        me = o.evaluated_get(dg).to_mesh(); tris += sum(len(p.vertices) - 2 for p in me.polygons); o.evaluated_get(dg).to_mesh_clear()
rep["tris"] = tris; rep["glb_bytes"] = os.path.getsize(GLB)
print("BUILD_OK", json.dumps(rep))
