# T-627: renders antes/despues de las zonas de choque pelo<->ropa. Proxy de pelo de auditoria: briznas triangulares a partir del mapa
# de densidad (misma semilla antes y despues) + tarjetas reales del .blend abierto. Luz oscura y lateral, brizna en tono arena (solo para leer).
#   blender.exe -b <blend> --python tento_T627_preview.py -- --dens <png> --out <dir> --tag before|after --cams <json> [--make-cams <hit.npy>]
import bpy, sys, json, math, os
import numpy as np
from mathutils import Vector
A = sys.argv[sys.argv.index("--") + 1:]
def opt(k, d=None): return A[A.index(k) + 1] if k in A else d
DENS = opt("--dens"); OUT = opt("--out"); TAG = opt("--tag"); CAMS = opt("--cams"); HIT = opt("--make-cams"); NK = 6
POSE = ("idle_limp", 20); L = 0.022; NCAND = 450000
os.makedirs(OUT, exist_ok=True)
sc = bpy.context.scene; arm = bpy.data.objects["Tento_rig"]; body = bpy.data.objects["Tento_game"]
a = bpy.data.actions[POSE[0]]; arm.animation_data_create(); arm.animation_data.action = a
try: arm.animation_data.action_slot = a.slots[0]
except Exception: pass
sc.frame_set(POSE[1]); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
ev = body.evaluated_get(dg); m = ev.to_mesh(); m.calc_loop_triangles()
nv = len(m.vertices); co = np.empty(nv * 3, np.float32); m.vertices.foreach_get("co", co); co = co.reshape(-1, 3).astype(np.float64)
vn = np.empty(nv * 3, np.float32); m.vertices.foreach_get("normal", vn); vn = vn.reshape(-1, 3).astype(np.float64)
nt = len(m.loop_triangles); tv = np.empty(nt * 3, np.int32); m.loop_triangles.foreach_get("vertices", tv); tv = tv.reshape(-1, 3)
tl = np.empty(nt * 3, np.int32); m.loop_triangles.foreach_get("loops", tl); tl = tl.reshape(-1, 3)
uvs = np.empty(len(m.loops) * 2, np.float32); m.uv_layers.active.data.foreach_get("uv", uvs); uvs = uvs.reshape(-1, 2).astype(np.float64)
ev.to_mesh_clear()
# ---- camaras por cluster de choque (solo la primera vez)
if HIT:
    h = np.load(HIT); R = h.shape[0]; pts = []; nrm = []
    for t in range(nt):
        u = uvs[tl[t]].mean(0); x = min(int(u[0] * R), R - 1); y = min(int((1 - u[1]) * R), R - 1)
        if h[y, x] >= 0.99: pts.append(co[tv[t]].mean(0)); nrm.append(vn[tv[t]].mean(0))
    pts = np.array(pts); nrm = np.array(nrm); rng0 = np.random.default_rng(1)
    cen = pts[rng0.choice(len(pts), NK, replace=False)]
    for _ in range(25):
        lab = np.argmin(((pts[:, None] - cen[None]) ** 2).sum(2), 1)
        cen = np.array([pts[lab == k].mean(0) if (lab == k).any() else cen[k] for k in range(NK)])
    order = np.argsort(-np.bincount(lab, minlength=NK)); cams = []
    for k in order:
        n = nrm[lab == k].mean(0); n /= np.linalg.norm(n)
        cams.append({"n": int((lab == k).sum()), "target": cen[k].tolist(), "eye": (cen[k] + n * 0.42 + np.array([0, 0, 0.06])).tolist()})
    json.dump(cams, open(CAMS, "w"), indent=1); print("T627 camaras", [c["n"] for c in cams])
cams = json.load(open(CAMS))
# ---- briznas proxy
im = bpy.data.images.load(DENS, check_existing=False); im.colorspace_settings.name = "Non-Color"
S = im.size[0]; dm = np.empty(S * S * 4, np.float32); im.pixels.foreach_get(dm); dm = dm.reshape(S, S, 4)[::-1, :, 0].copy(); bpy.data.images.remove(im)
rng = np.random.default_rng(627)
P0, P1, P2 = co[tv[:, 0]], co[tv[:, 1]], co[tv[:, 2]]
area = 0.5 * np.linalg.norm(np.cross(P1 - P0, P2 - P0), axis=1); pr = area / area.sum()
tri = rng.choice(nt, NCAND, p=pr); r1 = np.sqrt(rng.random(NCAND)); r2 = rng.random(NCAND)
w = np.stack([1 - r1, r1 * (1 - r2), r1 * r2], 1)
P = (co[tv[tri]] * w[..., None]).sum(1); N = (vn[tv[tri]] * w[..., None]).sum(1); N /= np.linalg.norm(N, axis=1, keepdims=True)
uv = (uvs[tl[tri]] * w[..., None]).sum(1)
d = dm[np.clip(((1 - uv[:, 1]) * S).astype(int), 0, S - 1), np.clip((uv[:, 0] * S).astype(int), 0, S - 1)]
acc = rng.random(NCAND) < d
lenr = 0.55 + 0.45 * rng.random(NCAND); tilt = rng.normal(0, 0.25, (NCAND, 3))
P, N, lenr, tilt = P[acc], N[acc], lenr[acc], tilt[acc]
B = np.cross(N, rng.normal(size=N.shape)); B /= np.linalg.norm(B, axis=1, keepdims=True)
tip = P + (N + tilt * 0.5) * (L * lenr)[:, None] + np.array([0, 0, -0.004]) * (lenr ** 2)[:, None]
ns = len(P); verts = np.concatenate([P - B * 0.0006, P + B * 0.0006, tip], 0)
faces = np.stack([np.arange(ns), np.arange(ns) + ns, np.arange(ns) + 2 * ns], 1)
sm = bpy.data.meshes.new("t627_strands"); sm.from_pydata(verts.tolist(), [], faces.tolist()); sm.update()
so = bpy.data.objects.new("t627_strands", sm); sc.collection.objects.link(so)
mat = bpy.data.materials.new("t627_strand_mat"); mat.use_nodes = True
bs = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED"); bs.inputs["Base Color"].default_value = (0.42, 0.32, 0.22, 1); bs.inputs["Roughness"].default_value = 0.55
mat.use_backface_culling = False; so.data.materials.append(mat)
print("T627 briznas", ns, "de", NCAND)
# ---- escena
sc.render.engine = "BLENDER_EEVEE"; sc.render.resolution_x = 480; sc.render.resolution_y = 480
try: sc.eevee.taa_render_samples = 24
except Exception: pass
wd = bpy.data.worlds.new("t627w"); wd.use_nodes = True
bg = next(n for n in wd.node_tree.nodes if n.type == "BACKGROUND"); bg.inputs[0].default_value = (0.02, 0.022, 0.03, 1); bg.inputs[1].default_value = 1.0; sc.world = wd
for o in list(bpy.data.objects):
    if o.type == "LIGHT" or o.name.startswith("A3ground"): o.hide_render = True
body.hide_render = False
def light(name, kind, rot, energy, color):
    dd = bpy.data.lights.new(name, kind); dd.energy = energy; dd.color = color; dd.angle = 0.1
    o = bpy.data.objects.new(name, dd); sc.collection.objects.link(o); o.rotation_euler = rot
cam = bpy.data.objects.new("t627cam", bpy.data.cameras.new("t627cam")); sc.collection.objects.link(cam); sc.camera = cam
cam.data.lens = 70; cam.data.clip_start = 0.01
for i, c in enumerate(cams):
    eye = Vector(c["eye"]); tg = Vector(c["target"])
    for o in [o for o in bpy.data.objects if o.name.startswith("t627k")]: bpy.data.objects.remove(o)
    # luz lateral rasante respecto a la direccion de la camara
    fwd = (tg - eye).normalized(); side = fwd.cross(Vector((0, 0, 1))).normalized()
    ldir = (-(side * 0.9) + Vector((0, 0, -0.35)) + fwd * 0.25).normalized()
    light("t627key", "SUN", ldir.to_track_quat("-Z", "Y").to_euler(), 4.0, (1.0, 0.78, 0.6)); bpy.data.objects["t627key"].name = "t627k_key"
    light("t627rim", "SUN", (-fwd).to_track_quat("-Z", "Y").to_euler(), 1.2, (0.5, 0.6, 0.95)); bpy.data.objects["t627rim"].name = "t627k_rim"
    cam.location = eye; cam.rotation_euler = (tg - eye).to_track_quat("-Z", "Y").to_euler()
    sc.render.filepath = "%s/%s_%d.png" % (OUT, TAG, i + 1); bpy.ops.render.render(write_still=True)
print("T627 preview ok", TAG)
