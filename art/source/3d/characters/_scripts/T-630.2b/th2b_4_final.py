# T-630.2b fase 4: limpieza, medidas, guardado tiny_human_v0b.blend y glb.
import bpy, bmesh, math, json, struct, os, sys
import numpy as np
from mathutils import Vector
sys.path.insert(0, "./art/source/3d/characters/_scripts/T-630.2b")
from th_common import WORK, CH, LM, S
def log(*a): print("[F4]", *a, flush=True)
bpy.ops.wm.open_mainfile(filepath=WORK + "/th2_3.blend")
sc = bpy.context.scene; mm = 1e-3
body = bpy.data.objects["TinyHuman_body"]; arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE'); me = body.data
if "dec" in body.vertex_groups: body.vertex_groups.remove(body.vertex_groups["dec"])
V = np.array([v.co[:] for v in me.vertices]) / mm
def vg(name):
    w = np.zeros(len(V))
    if name in body.vertex_groups:
        gi = body.vertex_groups[name].index
        for v in me.vertices:
            for g in v.groups:
                if g.group == gi: w[v.index] = g.weight
    return w
log("REPOSO: z min/max cuerpo (mm)", round(V[:, 2].min(), 2), round(V[:, 2].max(), 2))
chin = LM["chin"] * S * 1e3; crown = V[(np.abs(V[:, 0]) < 2.5) & (V[:, 2] > 90), 2].max()
log("H cabeza (corona-mentón) mm", round(crown - chin, 2), "cabezas", round((V[:, 2].max() - V[:, 2].min()) / (crown - chin), 2), "ojo z", 94.35)
ex = V[(V[:, 2] > 88) & (V[:, 2] < 101), 0]; log("ancho cabeza (mm, z>88)", round(ex.max() - ex.min(), 2) if False else round(np.ptp(V[(V[:, 2] > 90) & (V[:, 2] < 99) & (np.abs(V[:, 0]) < 6), 0]), 2))
yy = V[(V[:, 2] > 90) & (V[:, 2] < 99) & (np.abs(V[:, 0]) < 3), 1]; log("fondo cabeza (mm)", round(np.ptp(yy), 2))
sh = V[(V[:, 2] > 78) & (V[:, 2] < 84), 0]; log("ancho hombros (mm, z 78-84, rest)", round(np.ptp(sh), 2))
# fingers
fing = {}
gname = {g.index: g.name for g in body.vertex_groups}
for side in ("_l", "_r"):
    cnt = {}
    for v in me.vertices:
        if not v.groups: continue
        bg = [g for g in v.groups if gname[g.group].endswith(("_l","_r")) or gname[g.group] in ("head","pelvis") or gname[g.group].startswith(("spine","neck"))]
        if not bg: continue
        gmax = max(bg, key=lambda g: g.weight); n = gname[gmax.group]
        if n.endswith(side) and any(n.startswith(k) for k in ("thumb", "index", "middle", "ring", "pinky")):
            cnt[n.split("_")[0]] = cnt.get(n.split("_")[0], 0) + 1
    fing[side] = cnt
log("dedos (vertices por dedo, hueso dominante): izq", fing["_l"], "der", fing["_r"])
# nariz y orejas
we = vg("ears")
nz = V[(V[:,2]>90.0)&(V[:,2]<94.0)&(np.abs(V[:,0])<2.2)&(V[:,1]<V[(V[:,2]>90)&(V[:,2]<94)&(np.abs(V[:,0])<2.2),1].min()+1.6)]; zs = np.arange(nz[:, 2].min(), nz[:, 2].max(), 0.15); ridge = []
for z in zs:
    s_ = nz[np.abs(nz[:, 2] - z) < 0.12]
    if len(s_): i = np.argmin(s_[:, 1]); ridge.append((s_[i, 0], z))
ridge = np.array(ridge); sl = np.polyfit(ridge[:, 1], ridge[:, 0], 1)[0] if len(ridge) > 3 else float("nan")
log("nariz: inclinacion del dorso (grados, + = hacia +x = su izquierda)", round(math.degrees(math.atan(sl)), 2), "n", len(ridge))
def earbox(sgn):
    e = V[(we > 0.3) & (np.sign(V[:, 0]) == sgn)]; return (np.ptp(e[:, 1]) * np.ptp(e[:, 2])), np.ptp(e[:, 1]), np.ptp(e[:, 2])
aL, aR = earbox(1), earbox(-1); log("oreja izq/der: area", round(aL[0] / aR[0], 3), "alto", round(aL[2] / aR[2], 3), "ancho(prof)", round(aL[1] / aR[1], 3))
mx = 0
for b in arm.data.bones:
    if b.name.endswith("_l"):
        r = arm.data.bones[b.name[:-2] + "_r"]; mx = max(mx, abs(b.head_local.x + r.head_local.x), abs(b.head_local.y - r.head_local.y), abs(b.head_local.z - r.head_local.z))
log("asimetria huesos (mm)", round(mx / mm, 4), "huesos", len(arm.data.bones))
bm = bmesh.new(); bm.from_mesh(me)
nm = sum(1 for e in bm.edges if not e.is_manifold); ng = sum(1 for f in bm.faces if len(f.verts) > 4)
seen = set(); comps = 0
for v in bm.verts:
    if v in seen: continue
    comps += 1; st = [v]
    while st:
        x = st.pop()
        if x in seen: continue
        seen.add(x); st += [e.other_vert(x) for e in x.link_edges]
tris = sum(len(f.verts) - 2 for f in bm.faces); bm.free()
log("CUERPO tris", tris, "ngons", ng, "aristas no manifold", nm, "componentes", comps)
for o in bpy.data.objects:
    if o.type == 'MESH' and o != body: log(o.name, "tris", sum(len(p.vertices) - 2 for p in o.data.polygons), "mats", [m.name for m in o.data.materials])
# guardado y glb
sc.frame_set(1)
os.makedirs(CH + "/_export", exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=CH + "/tiny_human_v0b.blend")
for o in bpy.data.objects: o.select_set(True)
bpy.ops.export_scene.gltf(filepath=CH + "/_export/tiny_human_v0b.glb", export_format='GLB', use_selection=False, export_animations=True, export_skins=True, export_yup=True, export_image_format='AUTO')
f = open(CH + "/_export/tiny_human_v0b.glb", "rb"); f.read(12); L, _ = struct.unpack("<II", f.read(8)); j = json.loads(f.read(L))
log("glb bytes", os.path.getsize(CH + "/_export/tiny_human_v0b.glb"), "imgs", len(j.get("images", [])), "anims", [a["name"] for a in j.get("animations", [])])
log("mats", [(m["name"], m.get("alphaMode", "OPAQUE"), "occ" if "occlusionTexture" in m else "") for m in j["materials"]])
log("OK")
