# T-626.1 (Paco): tarjetas de pelo (hair cards) skineadas sobre Tento_game. Blender sin interfaz:
#   blender.exe -b tento_v31_flag_throw_base.blend --python tento_T626_cards.py -- [--n 740] [--save] [--seed 626]
# Reentrante: borra Tento_fur_cards y su malla/material antes de crearlos. No toca huesos, acciones ni banderas.
import bpy, bmesh, sys, math, json
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
def opt(k, d): return type(d)(ARGS[ARGS.index(k) + 1]) if k in ARGS else d
NCARDS = opt("--n", 740); SEED = opt("--seed", 626)
TEX = "./game/assets/textures/tento_v31/"
rng = np.random.default_rng(SEED)

body = bpy.data.objects["Tento_game"]; arm = bpy.data.objects["Tento_rig"]
for n in ("Tento_fur_cards",):
    o = bpy.data.objects.get(n)
    if o: bpy.data.objects.remove(o, do_unlink=True)
for m in list(bpy.data.meshes):
    if m.name.startswith("Tento_fur_cards") and m.users == 0: bpy.data.meshes.remove(m)
for m in list(bpy.data.materials):
    if m.name.startswith("tento_fur_cards") and m.users == 0: bpy.data.materials.remove(m)

def img(name, mode):
    im = bpy.data.images.load(TEX + name, check_existing=False)
    im.colorspace_settings.name = "Non-Color"
    w, h = im.size; a = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(a); a = a.reshape(h, w, 4)[::-1]  # fila 0 = arriba
    bpy.data.images.remove(im)
    return a[..., 0] if mode == "L" else a
dens = img("tento_t626_hairdens.png", "L"); flow = img("tento_v31_flow.png", "RGBA")
S = dens.shape[0]
def sample(a, uv):  # bilineal; fila 0 = v 1
    x = uv[0] * S - 0.5; y = (1 - uv[1]) * S - 0.5
    x0 = int(math.floor(x)); y0 = int(math.floor(y)); fx = x - x0; fy = y - y0
    def g(xx, yy): return a[min(max(yy, 0), S - 1), min(max(xx, 0), S - 1)]
    return (g(x0, y0) * (1 - fx) * (1 - fy) + g(x0 + 1, y0) * fx * (1 - fy) + g(x0, y0 + 1) * (1 - fx) * fy + g(x0 + 1, y0 + 1) * fx * fy)

me = body.data
me.calc_loop_triangles()
uvl = me.uv_layers.active
nv = len(me.vertices)
co = np.empty(nv * 3, np.float32); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3).astype(np.float64)
vn = np.empty(nv * 3, np.float32); me.vertices.foreach_get("normal", vn); vn = vn.reshape(-1, 3).astype(np.float64)
tris = me.loop_triangles
nt = len(tris)
tv = np.empty(nt * 3, np.int32); tris.foreach_get("vertices", tv); tv = tv.reshape(-1, 3)
tl = np.empty(nt * 3, np.int32); tris.foreach_get("loops", tl); tl = tl.reshape(-1, 3)
uvs = np.empty(len(me.loops) * 2, np.float32); uvl.data.foreach_get("uv", uvs); uvs = uvs.reshape(-1, 2).astype(np.float64)
P = co[tv]; U = uvs[tl]
e1, e2 = P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]
d1, d2 = U[:, 1] - U[:, 0], U[:, 2] - U[:, 0]
area = 0.5 * np.linalg.norm(np.cross(e1, e2), axis=1)
det = d1[:, 0] * d2[:, 1] - d2[:, 0] * d1[:, 1]; det = np.where(np.abs(det) < 1e-14, 1e-14, det)[:, None]
Tt = (e1 * d2[:, 1:2] - e2 * d1[:, 1:2]) / det; Bt = (e2 * d1[:, 0:1] - e1 * d2[:, 0:1]) / det
Nf = np.cross(e1, e2); Nf /= np.maximum(np.linalg.norm(Nf, axis=1, keepdims=True), 1e-20)
for V in (Tt, Bt):
    V -= Nf * (V * Nf).sum(1, keepdims=True); V /= np.maximum(np.linalg.norm(V, axis=1, keepdims=True), 1e-20)

# grupos de hueso (los 4 primeros son atributos de pelo, no deforman)
SKIP = {"fur_dens", "fur_len", "guard_dens", "matt_dens"}
vg_names = [g.name for g in body.vertex_groups]
vgi = {g.index: g.name for g in body.vertex_groups}
W = [dict() for _ in range(nv)]
for v in me.vertices:
    for ge in v.groups:
        nm = vgi[ge.group]
        if nm not in SKIP and ge.weight > 0: W[v.index][nm] = ge.weight
def wsum(group):
    return np.array([W[i].get(group, 0.0) for i in range(nv)])
w_head, w_snout = wsum("Head"), wsum("snout")
w_toes = np.maximum(wsum("LeftToes"), wsum("RightToes")); w_hand = np.maximum(wsum("LeftHand"), wsum("RightHand"))

# posiciones de ojos (en reposo) para no poner pelo encima
arm.data.pose_position = "REST"; bpy.context.view_layer.update()
eye_pts = []
for o in bpy.data.objects:
    if "eye" in o.name.lower() and o.type == "MESH" and "lid" not in o.name.lower():
        c = sum((o.matrix_world @ Vector(b) for b in o.bound_box), Vector()) / 8; eye_pts.append(np.array(c))
arm.data.pose_position = "POSE"; bpy.context.view_layer.update()

# muestreo ponderado por area x densidad x silueta
cent_uv = U.mean(1)
dcent = np.array([sample(dens, u) for u in cent_uv])
vnt = vn[tv].mean(1); vnt /= np.maximum(np.linalg.norm(vnt, axis=1, keepdims=True), 1e-9)
wt_head = w_head[tv].mean(1); wt_snout = w_snout[tv].mean(1); wt_ext = np.maximum(w_toes[tv].mean(1), w_hand[tv].mean(1))
sil = 1.0 + 0.9 * np.clip(vnt[:, 2], 0, 1) + 0.5 * (1 - np.abs(vnt[:, 1]))       # lomo y flancos pesan mas
prob = area * (dcent ** 1.5) * sil * (1 - np.clip(wt_snout * 2.5, 0, 1)) * (1 - 0.85 * np.clip(wt_ext * 1.5, 0, 1))
prob = np.where(area > 0, prob, 0); prob /= prob.sum()
chosen = rng.choice(nt, size=NCARDS * 3, p=prob)
dirs_info = []
cards = []
for ti in chosen:
    if len(cards) >= NCARDS: break
    r1, r2 = rng.random(2)
    if r1 + r2 > 1: r1, r2 = 1 - r1, 1 - r2
    bary = np.array([1 - r1 - r2, r1, r2])
    pos = (P[ti] * bary[:, None]).sum(0)
    uv = (U[ti] * bary[:, None]).sum(0)
    if any(np.linalg.norm(pos - e) < 0.07 for e in eye_pts): continue
    if rng.random() > sample(dens, uv) ** 1.2: continue
    n = (vn[tv[ti]] * bary[:, None]).sum(0); n /= max(np.linalg.norm(n), 1e-9)
    f = sample(flow, uv); fx, fy = f[0] * 2 - 1, f[1] * 2 - 1
    d = fx * Tt[ti] + fy * Bt[ti]
    if np.hypot(fx, fy) < 0.05: d = np.array([0, 0, -1.0])
    d = d - n * (d @ n); d /= max(np.linalg.norm(d), 1e-9)
    headf = float((w_head[tv[ti]] * bary).sum())
    L = rng.uniform(0.062, 0.105) * (0.8 if headf > 0.5 else 1.0)
    Wd = L * rng.uniform(0.45, 0.70)
    # anclaje a hueso: vertice mas cercano por baricentro
    vsel = tv[ti][int(np.argmax(bary))]
    cards.append((pos, n, d, L, Wd, vsel, int(rng.integers(0, 4)), rng.uniform(-0.9, 0.9)))
print("T626 tarjetas generadas", len(cards))

verts, faces, uvl_out, wts = [], [], [], []
for (pos, n, d, L, Wd, vsel, col, twist) in cards:
    up = np.array([0, 0, 1.0])
    seg1 = n * 0.55 + d * 0.45; seg1 /= np.linalg.norm(seg1)
    seg2 = n * 0.15 + d * 0.80 - up * 0.35; seg2 /= np.linalg.norm(seg2)
    p0 = pos - n * 0.004; p1 = p0 + seg1 * L * 0.5 + n * 0.004; p2 = p1 + seg2 * L * 0.5
    # eje del ancho: perpendicular a la direccion y girado alrededor de ella (tarjetas no todas planas al mismo lado)
    w0 = np.cross(n, d); 
    if np.linalg.norm(w0) < 1e-6: w0 = np.cross(up, d)
    w0 /= np.linalg.norm(w0)
    nn = np.cross(d, w0)
    wd = w0 * math.cos(twist) + nn * math.sin(twist)
    base = len(verts)
    for p, w in ((p0, Wd), (p1, Wd * 0.85), (p2, Wd * 0.45)):
        verts.append(tuple(p - wd * w * 0.5)); verts.append(tuple(p + wd * w * 0.5))
    u0 = col / 4 + 0.004; u1 = (col + 1) / 4 - 0.004
    for vv in (0.0, 0.5, 1.0):
        uvl_out.append((u0, vv)); uvl_out.append((u1, vv))
    faces += [(base, base + 1, base + 3, base + 2), (base + 2, base + 3, base + 5, base + 4)]
    wts += [vsel] * 6

cm = bpy.data.meshes.new("Tento_fur_cards")
cm.from_pydata(verts, [], faces)
cm.update()
uvlay = cm.uv_layers.new(name="UVMap")
for poly in cm.polygons:
    for li in poly.loop_indices:
        uvlay.data[li].uv = uvl_out[cm.loops[li].vertex_index]
co_obj = bpy.data.objects.new("Tento_fur_cards", cm)
bpy.context.scene.collection.objects.link(co_obj)
co_obj.parent = body.parent; co_obj.parent_type = body.parent_type
co_obj.matrix_parent_inverse = body.matrix_parent_inverse.copy()
co_obj.matrix_basis = body.matrix_basis.copy()
for c in body.users_collection:
    if co_obj.name not in c.objects: c.objects.link(co_obj)
if co_obj.name in bpy.context.scene.collection.objects and body.users_collection[0] != bpy.context.scene.collection:
    bpy.context.scene.collection.objects.unlink(co_obj)
# grupos de vertices copiando los pesos del vertice de cuerpo mas cercano
for nm in vg_names:
    if nm not in SKIP: co_obj.vertex_groups.new(name=nm)
vgmap = {g.name: g for g in co_obj.vertex_groups}
for i, vsel in enumerate(wts):
    tot = sum(W[vsel].values()) or 1.0
    for nm, w in W[vsel].items(): vgmap[nm].add([i], w / tot, "REPLACE")
mod = co_obj.modifiers.new("Armature", "ARMATURE"); mod.object = arm
# material
mat = bpy.data.materials.new("tento_fur_cards"); mat.use_nodes = True
nt_ = mat.node_tree; bs = next(n for n in nt_.nodes if n.type == "BSDF_PRINCIPLED")
tex = nt_.nodes.new("ShaderNodeTexImage")
im = bpy.data.images.load(TEX + "tento_t626_cards_atlas.png", check_existing=True); tex.image = im
nt_.links.new(tex.outputs["Color"], bs.inputs["Base Color"]); gt = nt_.nodes.new("ShaderNodeMath"); gt.operation = "GREATER_THAN"; gt.inputs[1].default_value = 0.5
nt_.links.new(tex.outputs["Alpha"], gt.inputs[0]); nt_.links.new(gt.outputs["Value"], bs.inputs["Alpha"])
bs.inputs["Roughness"].default_value = 0.85; bs.inputs["Metallic"].default_value = 0.0
try: mat.surface_render_method = "DITHERED"
except Exception: pass
try: mat.blend_method = "CLIP"
except Exception: pass
mat.use_backface_culling = False
cm.materials.append(mat)
for p in cm.polygons: p.use_smooth = False
cm.validate()
print("T626 cards: verts %d tris %d  grupos %d" % (len(cm.vertices), len(cm.polygons) * 2, len(co_obj.vertex_groups)))
b = [co_obj.bound_box[i] for i in range(8)]
print("T626 dims", tuple(co_obj.dimensions))
if "--save" in ARGS:
    bpy.ops.wm.save_mainfile(); print("T626 saved")
