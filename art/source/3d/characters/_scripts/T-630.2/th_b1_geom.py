# T-630.2 fase B1: geometria del humano diminuto sobre th_a.blend (cuerpo MPFB CC0).
# Proporciones de 7 cabezas, nariz rota, oreja izquierda encogida, mano izquierda sin anular ni menique,
# reduccion de poligonos, ropa interior provisional (la definitiva es T-630.3), ojos y gorro de pelo.
# Reentrante: siempre carga th_a.blend y escribe th_b1.blend.
import bpy, bmesh, math
from mathutils import Vector, noise
WORK = "C:/Users/usuario/humano_lab/work"
TARGET_TRIS = 16000
EYE_DEPTH = 0.0135
def log(*a): print("[B1]", *a, flush=True)
def sstep(a, b, x):
    t = max(0.0, min(1.0, (x - a) / (b - a))); return t * t * (3 - 2 * t)

bpy.ops.wm.open_mainfile(filepath=WORK + "/th_a.blend")
body = bpy.data.objects["TinyHuman_body"]
arm = bpy.data.objects["TinyHuman_body.rig"]
log("escalas", tuple(body.scale), tuple(arm.scale), "parent", body.parent.name)
# Normaliza: mesh a coordenadas de mundo
bpy.ops.object.select_all(action='DESELECT')
body.select_set(True); bpy.context.view_layer.objects.active = body
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
me = body.data
names = [g.name for g in body.vertex_groups]
bone_names = set(b.name for b in arm.data.bones)
W = arm.matrix_world
def bone_head(n): return W @ arm.data.bones[n].head_local
lsign = 1.0 if bone_head("clavicle_l").x > 0 else -1.0     # lado "suyo" izquierdo en X
log("lsign", lsign, "pelvis z", bone_head("pelvis").z, "head bone", tuple(bone_head("head")))

def dominant():
    d = []
    for v in me.vertices:
        best, bn = 0, None
        for g in v.groups:
            n = names[g.group]
            if n in bone_names and g.weight > best: best, bn = g.weight, n
        d.append(bn)
    return d

def gw(vname):
    idx = body.vertex_groups[vname].index
    out = {}
    for v in me.vertices:
        for g in v.groups:
            if g.group == idx and g.weight > 0.01: out[v.index] = g.weight
    return out

co = [v.co.copy() for v in me.vertices]
dom = dominant()
zs = [c.z for c in co]
T = max(zs) - min(zs); zmin = min(zs)
head_ids = [i for i, n in enumerate(dom) if n == "head"]
htop = max(co[i].z for i in head_ids)
# barbilla: punto mas bajo de la cara (cerca del plano medio, delante)
face_ids = [i for i in head_ids if abs(co[i].x) < 0.02]
ymin_head = min(co[i].y for i in face_ids)
chin = min((co[i].z for i in face_ids if co[i].y < ymin_head + 0.045))
hh = htop - chin
log("T", T, "cabeza", hh, "cabezas", T / hh, "chin z", chin)

# 1) cabeza a 7,0 cabezas: escala vertical y algo en planta, anclada en el cuello
s = (T - hh) / (hh * 6.0)
neck = bone_head("head"); pz = chin - 0.02
sxy = 1.0 + (s - 1.0) * 0.6
for i, v in enumerate(me.vertices):
    w = sstep(pz - 0.05, pz + 0.04, co[i].z)
    if w <= 0: continue
    p = co[i]
    nz = pz + (p.z - pz) * (1 + (s - 1) * w)
    nx = p.x * (1 + (sxy - 1) * w)
    ny = neck.y + (p.y - neck.y) * (1 + (sxy - 1) * w)
    v.co = Vector((nx, ny, nz))
log("escala cabeza", s)
co = [v.co.copy() for v in me.vertices]
zs = [c.z for c in co]; T = max(zs) - min(zs)
htop = max(co[i].z for i in head_ids); chin = min(co[i].z for i in face_ids if co[i].y < ymin_head + 0.045)
hh = htop - chin
log("T", T, "cabeza", hh, "cabezas", T / hh)

# 2) nariz rota: la punta se va 4 grados a su derecha (-lsign en X)
eye_z = (htop + chin) / 2 + 0.0   # ojos a media altura de la cabeza
tip = min((i for i in face_ids if abs(co[i].x) < 0.02 and chin + 0.35 * hh < co[i].z < eye_z), key=lambda i: co[i].y)
tipz = co[tip].z; ytip = co[tip].y
nlen = (eye_z + 0.012) - tipz
dx_max = nlen * math.tan(math.radians(4.0))
for i in head_ids:
    p = co[i]
    if abs(p.x) < 0.045 and p.y < ytip + 0.035 and tipz - 0.012 < p.z < eye_z + 0.012:
        t = max(0.0, min(1.0, ((eye_z + 0.012) - p.z) / nlen))
        wy = sstep(ytip + 0.035, ytip + 0.005, p.y)
        me.vertices[i].co.x += -lsign * dx_max * t * t * wy
log("nariz: largo", nlen, "desvio punta", dx_max, "angulo", math.degrees(math.atan(dx_max / nlen)))

# 3) oreja izquierda al 60 por ciento, pegada al craneo
ears = gw("ears")
lear = {i: w for i, w in ears.items() if co[i].x * lsign > 0}
rear = {i: w for i, w in ears.items() if co[i].x * lsign < 0}
def zext(d): return max(co[i].z for i in d) - min(co[i].z for i in d)
log("oreja izq/dcha alto antes", zext(lear), zext(rear))
inner = sorted(lear, key=lambda i: abs(co[i].x))[: max(6, len(lear) // 5)]
piv = sum((co[i] for i in inner), Vector()) / len(inner)
for i, w in lear.items():
    p = me.vertices[i].co.copy()
    q = piv + (p - piv) * 0.6
    q.x -= lsign * 0.004 * (1 - 0.6)  # pegada al craneo
    me.vertices[i].co = p.lerp(q, min(1.0, w))
cur = [v.co.copy() for v in me.vertices]
log("oreja izq/dcha alto despues", max(cur[i].z for i in lear) - min(cur[i].z for i in lear), zext(rear))

# 4) mano izquierda sin anular ni menique (desde el nudillo)
gone = {f"{f}_{k:02d}_l" for f in ("ring", "pinky") for k in (1, 2, 3)}
bm = bmesh.new(); bm.from_mesh(me)
dl = bm.verts.layers.deform.verify()
gid = {body.vertex_groups[n].index: n for n in names if n in gone}
kill = []
for v in bm.verts:
    best, bn = 0, None
    for gi, w in v[dl].items():
        n = names[gi]
        if n in bone_names and w > best: best, bn = w, n
    if bn in gone: kill.append(v)
bmesh.ops.delete(bm, geom=kill, context='VERTS')
bm.edges.ensure_lookup_table()
hand_l = bone_head("hand_l")
bnd = [e for e in bm.edges if e.is_boundary and (e.verts[0].co - hand_l).length < 0.14]
if bnd:
    r = bmesh.ops.holes_fill(bm, edges=bnd, sides=0)
    log("agujero de munones cerrado, caras", len(r["faces"]))
bm.to_mesh(me); bm.free(); me.update()
log("tras mano:", len(me.vertices), "verts")

# 5) reduccion de poligonos: protege cabeza y manos
dec_grp = body.vertex_groups.new(name="keep_detail")
for v in me.vertices:
    b = max(((names[g.group], g.weight) for g in v.groups if names[g.group] in bone_names), key=lambda t: t[1], default=(None, 0))[0]
    if b and (b == "head" or b.startswith(("hand", "index", "middle", "thumb", "pinky", "ring", "neck"))):
        dec_grp.add([v.index], 1.0, 'REPLACE')
# el modificador de armadura se pone detras
while body.modifiers: body.modifiers.remove(body.modifiers[0])
tri0 = sum(len(p.vertices) - 2 for p in me.polygons)
ratio = TARGET_TRIS / tri0
mod = body.modifiers.new("dec", 'DECIMATE'); mod.decimate_type = 'COLLAPSE'; mod.ratio = ratio
mod.vertex_group = "keep_detail"; mod.vertex_group_factor = 1.0
mod.use_collapse_triangulate = False
bpy.context.view_layer.objects.active = body
bpy.ops.object.modifier_apply(modifier="dec")
tri1 = sum(len(p.vertices) - 2 for p in me.polygons)
log("tris", tri0, "->", tri1, "ratio", ratio)
body.vertex_groups.remove(body.vertex_groups["keep_detail"]) if "keep_detail" in body.vertex_groups else None
am = body.modifiers.new("Armature", 'ARMATURE'); am.object = arm

# 6) ropa interior provisional (placeholder de T-630.3) extraida del cuerpo
co = [v.co.copy() for v in me.vertices]; dom = dominant()
head_ids = [i for i, n in enumerate(dom) if n == "head"]
def mk_garment(name, vert_ok, off, thick, wr):
    bm2 = bmesh.new(); bm2.from_mesh(me)
    bm2.verts.ensure_lookup_table()
    killf = [f for f in bm2.faces if not all(vert_ok(v.index) for v in f.verts)]
    bmesh.ops.delete(bm2, geom=killf, context='FACES')
    bm2.verts.ensure_lookup_table(); bm2.normal_update()
    for v in bm2.verts:
        n = v.normal
        d = off + wr * noise.noise(v.co * 38.0) + 0.0015 * noise.noise(v.co * 90.0)
        v.co += n * d
    gm = bpy.data.meshes.new(name); bm2.to_mesh(gm); bm2.free()
    go = bpy.data.objects.new(name, gm); bpy.context.scene.collection.objects.link(go)
    for g in body.vertex_groups: go.vertex_groups.new(name=g.name)
    return go, gm
# los vertices del garment conservan indices del cuerpo? No: se borran vertices. Se copian pesos por posicion despues.
def top_ok(i):
    b = dom[i]; z = co[i].z
    return (b in ("spine_01", "spine_02", "spine_03", "clavicle_l", "clavicle_r", "upperarm_l", "upperarm_r") and z > 0.0) or (b == "pelvis" and z > hem_top)
def pants_ok(i):
    b = dom[i]; z = co[i].z
    return b in ("pelvis", "thigh_l", "thigh_r", "calf_l", "calf_r") and hem_pants < z < waist
crot = min(co[i].z for i, b in enumerate(dom) if b and b.startswith("thigh") and abs(co[i].x) < 0.03) if any(b and b.startswith("thigh") for b in dom) else 0.8
hem_top = crot + 0.10; waist = crot + 0.22; hem_pants = zmin + 0.42
log("crotch", crot, "hem_top", hem_top, "waist", waist, "hem_pants", hem_pants)
top, topm = mk_garment("underwear_top_PLACEHOLDER", top_ok, 0.0040, 0.0, 0.0012)
pan, panm = mk_garment("underwear_pants_PLACEHOLDER", pants_ok, 0.0030, 0.0, 0.0010)
# transferir pesos por vecino mas cercano del cuerpo
from mathutils.kdtree import KDTree
kd = KDTree(len(me.vertices))
for v in me.vertices: kd.insert(v.co, v.index)
kd.balance()
src = {v.index: {names[g.group]: g.weight for g in v.groups} for v in me.vertices}
for go in (top, pan):
    for v in go.data.vertices:
        # los verts se han desplazado ~4 mm: vecino cercano en el cuerpo
        c, idx, d = kd.find(v.co)
        for gn, w in src[idx].items(): go.vertex_groups[gn].add([v.index], w, 'REPLACE')
    sm = go.modifiers.new("solid", 'SOLIDIFY'); sm.thickness = 0.0025; sm.offset = 1.0
    bpy.context.view_layer.objects.active = go
    bpy.ops.object.modifier_apply(modifier="solid")
    go.parent = arm
    a2 = go.modifiers.new("Armature", 'ARMATURE'); a2.object = arm

yc = sum(co[i].y for i in head_ids) / len(head_ids)
# 7) ojos: el cuerpo base trae las cuencas como bolsillos cerrados; se colocan las esferas dentro
# (centros a partir del plano medio y la superficie de la cara a la altura de los ojos).
cands = []
for sgn in (1.0, -1.0):
    ex = sgn * 0.0325
    near = [p.co for p in me.vertices if abs(p.co.x - ex) < 0.012 and abs(p.co.z - eye_z) < 0.012 and p.co.y < yc]
    ys = min(q.y for q in near)
    cands.append((Vector((ex, ys + EYE_DEPTH, eye_z)), None))
    log("ojo", tuple(round(x, 4) for x in cands[-1][0]), "n", len(near))
eyes = []
R = 0.0118
for c, comp in cands:
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=R, location=(c.x, c.y, c.z))
    e = bpy.context.object; e.name = "eye_" + ("L" if c.x * lsign > 0 else "R")
    e.rotation_euler = (math.radians(90 - 5), 0, 0)   # iris hacia -Y, 5 grados por encima del horizonte
    bpy.ops.object.transform_apply(rotation=True)
    bpy.ops.object.shade_smooth()
    e.data.polygons.foreach_set("use_smooth", [True] * len(e.data.polygons))
    hv = e.vertex_groups.new(name="head"); hv.add(list(range(len(e.data.vertices))), 1.0, 'REPLACE')
    e.parent = arm; m2 = e.modifiers.new("Armature", 'ARMATURE'); m2.object = arm
    eyes.append(e)
log("ojos", len(eyes))

# 8) gorro de pelo: caras del cuero cabelludo con linea de nacimiento segun brief
bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table()
sc = gw("scalp")
def hair_ok(i):
    p = me.vertices[i].co
    if dom[i] not in ("head", "neck_01") or ears.get(i, 0) > 0.05: return False
    front = sstep(yc - 0.03, yc - 0.09, p.y)   # 1 delante
    cen = 1 - sstep(0.015, 0.05, abs(p.x))     # 1 en el centro
    limit = htop - (0.24 * hh * cen + 0.15 * hh * (1 - cen)) * front - (1 - front) * 0.55 * hh
    return p.z > limit
okset = set(i for i in range(len(me.vertices)) if hair_ok(i))
log("verts de pelo", len(okset))
killf = [f for f in bm.faces if not all(v.index in okset for v in f.verts)]
bmesh.ops.delete(bm, geom=killf, context='FACES')
bm.verts.ensure_lookup_table(); bm.normal_update()
for v in bm.verts:
    back = sstep(yc - 0.02, yc + 0.09, v.co.y)
    h = 0.010 + 0.012 * back + 0.007 * (noise.noise(v.co * 25.0) + 0.5) + 0.004 * noise.noise(v.co * 60.0)
    v.co += v.normal * h
hm = bpy.data.meshes.new("hair_cap"); bm.to_mesh(hm); bm.free()
hair = bpy.data.objects.new("hair_cap", hm); bpy.context.scene.collection.objects.link(hair)
hv = hair.vertex_groups.new(name="head"); hv.add(list(range(len(hm.vertices))), 1.0, 'REPLACE')
hair.parent = arm; m3 = hair.modifiers.new("Armature", 'ARMATURE'); m3.object = arm
log("pelo tris", sum(len(p.vertices) - 2 for p in hm.polygons))

body.parent = arm
for o in bpy.data.objects:
    if o.type == 'MESH': log(o.name, "tris", sum(len(p.vertices) - 2 for p in o.data.polygons), "uv", [u.name for u in o.data.uv_layers])
bpy.context.scene["lm"] = {"htop": htop, "chin": chin, "hh": hh, "eye_z": eye_z, "ytip": ytip, "tipz": tipz, "yc": yc, "lsign": lsign, "T": T}
bpy.ops.wm.save_as_mainfile(filepath=WORK + "/th_b1.blend")
log("OK")
