# T-630.5f: reimporta el glb en un Blender vacio y cuenta/mide. Uso: blender -b --factory-startup --python f20_check.py -- <glb>
import bpy, sys, json, struct, os, math
from mathutils import Vector
GLB = sys.argv[sys.argv.index("--") + 1]
# --- json del glb (alphaMode, extensiones, nodos, animaciones)
with open(GLB, "rb") as f:
    f.read(12); ln, tp = struct.unpack("<II", f.read(8)); J = json.loads(f.read(ln))
print("[C] glb extensionsUsed", J.get("extensionsUsed"))
print("[C] glb animaciones", [a["name"] for a in J.get("animations", [])], "| skins", len(J.get("skins", [])), "joints", [len(s["joints"]) for s in J.get("skins", [])])
for m in J["materials"]: print("[C] mat", m.get("name"), "alpha", m.get("alphaMode"), "doubleSided", m.get("doubleSided"), "tex", [k for k in ("baseColorTexture", "metallicRoughnessTexture", "normalTexture") if k in m.get("pbrMetallicRoughness", {}) or k in m])
print("[C] imagenes", len(J["images"]), sorted(set(i.get("mimeType") for i in J["images"])))
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=GLB)
sc = bpy.context.scene
rig = [o for o in bpy.data.objects if o.type == 'ARMATURE']; print("[C] armatures", [o.name for o in rig], "huesos", [len(o.data.bones) for o in rig])
rig = rig[0]
print("[C] actions", [a.name for a in bpy.data.actions])
meshes = [o for o in bpy.data.objects if o.type == 'MESH' and not o.name.startswith('Icosphere')]
tr = lambda o: sum(len(p.vertices) - 2 for p in o.data.polygons)
HAIRN = ('hair_cards', 'brow_strands', 'beard_strands', 'beard_cards', 'brow_cards')
hair = [o for o in meshes if o.name.split('.')[0] in HAIRN or o.name in HAIRN]
print("[C] meshes", len(meshes), {o.name: tr(o) for o in meshes})
print("[C] TRIS total", sum(tr(o) for o in meshes), "pelo", sum(tr(o) for o in hair), "sin pelo", sum(tr(o) for o in meshes) - sum(tr(o) for o in hair))
imgs = [i for i in bpy.data.images if i.name not in ('Render Result',)]
print("[C] imagenes cargadas", [(i.name, tuple(i.size)) for i in imgs])
# altura: bbox de la malla evaluada con la pose de la accion
for an in ('relaxed_pose', 'relaxed_pose_outfit', 'idle_pose'):
    a = bpy.data.actions.get(an)
    if a is None: continue
    rig.animation_data_create(); rig.animation_data.action = a
    try: rig.animation_data.action_slot = a.slots[0]
    except Exception as e: print("slot", e)
    sc.frame_set(1); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
    zs = []; ys = []
    for o in meshes:
        eo = o.evaluated_get(dg); me = eo.to_mesh()
        for v in me.vertices: w = eo.matrix_world @ v.co; zs.append(w.z); ys.append(w.y)
        eo.to_mesh_clear()
    print("[C] altura (z) accion", an, "min %.4f max %.4f alto %.4f m" % (min(zs), max(zs), max(zs) - min(zs)))
# --- px/mm: sqrt(area_uv*W*H / area3d_mm2) por pieza (rest, sin pose)
rig.data.pose_position = 'REST'; bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
def texsize(o, slot=0):
    m = o.material_slots[slot].material if o.material_slots else None
    if m and m.node_tree:
        for n in m.node_tree.nodes:
            if n.type == 'TEX_IMAGE' and n.image and ('albedo' in n.image.name.lower() or 'base' in n.image.name.lower()): return n.image.size[0], n.image.size[1], n.image.name
    return None
def pxmm(o, sel=None):
    eo = o.evaluated_get(dg); me = eo.to_mesh(); uv = me.uv_layers.active.data; a3 = 0.0; au = 0.0
    for p in me.polygons:
        if sel and not sel(me, p, eo): continue
        vs = [eo.matrix_world @ me.vertices[i].co for i in p.vertices]; us = [uv[l].uv for l in p.loop_indices]
        for k in range(1, len(vs) - 1):
            a3 += ((vs[k] - vs[0]).cross(vs[k + 1] - vs[0])).length / 2
            au += abs((us[k][0] - us[0][0]) * (us[k + 1][1] - us[0][1]) - (us[k + 1][0] - us[0][0]) * (us[k][1] - us[0][1])) / 2
    eo.to_mesh_clear(); ts = texsize(o)
    if not ts or a3 == 0: return None
    return round(math.sqrt(au * ts[0] * ts[1] / (a3 * 1e6)), 2), ts[2], ts[0]
body = [o for o in meshes if o.name.startswith('TinyHuman_body')][0]
hb = rig.data.bones.get('head') or rig.data.bones.get('head_01') or [b for b in rig.data.bones if 'head' in b.name.lower()][0]
zc = (rig.matrix_world @ hb.head_local).z; print("[C] hueso cabeza", hb.name, "z", round(zc, 4))
for zt in (0.080, 0.084, 0.0875):
    print("[C] PX/MM cabeza z>", zt, pxmm(body, lambda me, p, eo, zt=zt: all((eo.matrix_world @ me.vertices[i].co).z > zt for i in p.vertices)))
tie = [o for o in meshes if o.name.startswith('outfit_peto_ties')][0]; uu = [l.uv[:] for l in tie.data.uv_layers.active.data]
print("[C] ties UV bbox", min(u[0] for u in uu), max(u[0] for u in uu), min(u[1] for u in uu), max(u[1] for u in uu), "n", len(uu))
print("[C] PX/MM cabeza (caras con z>hueso cabeza)", pxmm(body, lambda me, p, eo: all((eo.matrix_world @ me.vertices[i].co).z > zc for i in p.vertices)))
print("[C] PX/MM cuerpo entero", pxmm(body))
res = {}
for o in sorted(meshes, key=lambda x: x.name):
    if o.name.startswith(('outfit_', 'equip_')): res[o.name] = pxmm(o)
for k, v in res.items(): print("[C] PX/MM", k, v)
print("[C] PX/MM ropa min (jersey,trousers,boots,peto_front,peto_back,strap)", min(v[0] for k, v in res.items() if v and k.split('.')[0] in ('outfit_jersey', 'outfit_trousers', 'outfit_boots', 'outfit_peto_front', 'outfit_peto_back', 'outfit_strap_L', 'outfit_strap_R')))
print("[C] OK")
# --- T-630.5l extra: cabeza = textura head4 (nombre y contenido), huesos y animaciones
import numpy as np
rig.data.pose_position = 'POSE'
for i in bpy.data.images:
    if i.name.startswith('tiny_human_v3d_head4') or 'head' in i.name.lower(): print("[C] imagen cabeza", i.name, tuple(i.size))
src = {"albedo": "tiny_human_v3d_head4_albedo", "normal": "tiny_human_v3d_head4_normal", "orm": "tiny_human_v3d_head4_orm"}
for k, nm in src.items():
    g = [i for i in bpy.data.images if i.name.startswith(nm)]
    if not g: print("[C] FALTA imagen glb", nm); continue
    s = bpy.data.images.load("./art/source/2d/textures/%s.png" % nm, check_existing=False)
    a = np.array(g[0].pixels[:], dtype=np.float32).reshape(-1, 4)[:, :3]; b = np.array(s.pixels[:], dtype=np.float32).reshape(-1, 4)[:, :3]
    if a.shape != b.shape: print("[C] head4", k, "TAMANO distinto", a.shape, b.shape); continue
    print("[C] head4 %s glb(JPEG) vs png: media glb %s png %s, MAE %.4f" % (k, np.round(a.mean(0), 4), np.round(b.mean(0), 4), float(np.abs(a - b).mean())))
