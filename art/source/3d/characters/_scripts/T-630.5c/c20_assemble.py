# T-630.5c: ensambla tiny_human_v3b desde stage2.blend: texturas v3b en los materiales a/b/c, boton de hueso envejecido (material propio),
# poke-through (reposo + 2 Actions), medidas, guarda tiny_human_v3b.blend y exporta tiny_human_v3b.glb (JPEG para reducir peso). Reentrante.
import bpy, os, re, math, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
M = 0.001; TXD = "./art/source/2d/textures/"
OUTB = "./art/source/3d/characters/tiny_human_v3b.blend"; GLB = "./art/source/3d/characters/_export/tiny_human_v3b.glb"
bpy.ops.wm.open_mainfile(filepath="C:/Users/usuario/humano_lab/t5c/stage2.blend")
sc = bpy.context.scene; body = bpy.data.objects['TinyHuman_body']; rig = bpy.data.objects['TinyHuman_body.rig']; ad = rig.animation_data
for a in bpy.data.actions: a.use_fake_user = True
# ---- texturas v3b
for mn, tag in (('v3_clothes_a', 'clothes_a'), ('v3_clothes_b', 'clothes_b'), ('v3_clothes_c', 'clothes_c')):
    mat = bpy.data.materials[mn]
    for n in mat.node_tree.nodes:
        if n.type == 'TEX_IMAGE':
            suf = 'albedo' if n.image.colorspace_settings.name == 'sRGB' else ('normal' if 'normal' in n.image.filepath else 'orm')
            old = n.image.filepath; new = TXD + "tiny_human_v3b_" + tag + "_" + suf + ".png"
            n.image.filepath = new; n.image.reload(); print("img", mn, suf, "<-", os.path.basename(new), n.image.size[:])
# ---- boton: material propio de hueso envejecido (sin textura; el UV de 5a era plano y degenerado en la pared)
bm_ = bpy.data.materials.new('v3_button_bone'); bm_.use_nodes = True; bs = next(n for n in bm_.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
bs.inputs['Base Color'].default_value = (0.27, 0.22, 0.155, 1); bs.inputs['Roughness'].default_value = 0.72; bs.inputs['Metallic'].default_value = 0.0
ob = bpy.data.objects['outfit_button']; ob.data.materials.clear(); ob.data.materials.append(bm_)
for p in ob.data.polygons: p.material_index = 0
# ---- hilo: quitar las puntas que asoman por detras/lado del boton (proyeccion sobre el eje del boton por debajo de su cara trasera)
import bmesh
th = bpy.data.objects['outfit_btnthread']; cb = np.array([v.co[:] for v in ob.data.vertices]); cc = cb.mean(0)
w_, vec = np.linalg.eigh(np.cov((cb - cc).T)); ax = vec[:, 0]
front = np.array([p.normal[:] for p in ob.data.polygons]).mean(0)
if np.dot(front, ax) < 0: ax = -ax
pr = (cb - cc) @ ax; back = pr.min(); print("boton eje", ax.round(2).tolist(), "grosor mm", round((pr.max() - back) / M, 2))
bmt = bmesh.new(); bmt.from_mesh(th.data); bmt.verts.ensure_lookup_table()
kill = [v for v in bmt.verts if (np.array(v.co[:]) - cc) @ ax < back + 0.15 * M]
print("hilo verts", len(bmt.verts), "se quitan", len(kill))
bmesh.ops.delete(bmt, geom=kill, context='VERTS'); bmt.to_mesh(th.data); bmt.free(); th.data.update()
outf = [o for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith('outfit_')]; equ = [o for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith('equip_')]
def setact(nm):
    ad.action = bpy.data.actions[nm]; ad.action_slot = ad.action.slots[0]; sc.frame_set(1); bpy.context.view_layer.update()
def poke(label):
    dg = bpy.context.evaluated_depsgraph_get(); bvh = BVHTree.FromObject(body, dg); bad = {}; res = {}
    for o in outf:
        eo = o.evaluated_get(dg); me = eo.to_mesh(); n = 0; w = 0.0; bad[o.name] = []; mw = eo.matrix_world
        for v in me.vertices:
            co = mw @ v.co; loc, nr, idx, d = bvh.find_nearest(co)
            if loc is not None and d < 1.5 * M and (co - loc).dot(nr) < -0.02 * M: n += 1; w = max(w, d / M); bad[o.name].append((v.index, nr * (d + 0.15 * M)))
        res[o.name] = (n, round(w, 3)); eo.to_mesh_clear()
    print("poke", label, {k: v for k, v in res.items() if v[0]} or "0 en todas"); return bad
rig.data.pose_position = 'REST'; bpy.context.view_layer.update()
for it in range(6):
    bad = poke("reposo it%d" % it)
    if not any(bad.values()): break
    for nm_, idx in bad.items():
        for i, dl in idx: bpy.data.objects[nm_].data.vertices[i].co += dl
    bpy.context.view_layer.update()
rig.data.pose_position = 'POSE'
for an in ('relaxed_pose', 'relaxed_pose_outfit'): setact(an); poke("accion " + an)
# ---- medidas
setact('relaxed_pose_outfit'); P = rig.pose.bones
ow = bpy.data.objects['equip_winch']; wv = [rig.matrix_world.inverted() @ ow.matrix_world @ v.co for v in ow.data.vertices]
top = [v for v in wv if v.z > 51.2 * M]; Hh = sum(top, Vector()) / len(top)
print("MANO-MANIVELA muneca-asa", round((P['hand_l'].head - Hh).length / M, 2), "mm | dedos", {pb.name: round((pb.tail - Hh).length / M, 2) for pb in P if re.match(r'(thumb|index|middle|ring|pinky)_03_l', pb.name)})
tr = lambda os_: sum(len(p.vertices) - 2 for o in os_ for p in o.data.polygons)
meshes = [o for o in bpy.data.objects if o.type == 'MESH']; hair = [o for o in meshes if o.name in ('hair_cards', 'beard_cards', 'brow_cards')]
print("TRIS cuerpo", tr([body]), "ropa", tr(outf), "equipo", tr(equ), "pelo", tr(hair), "total", tr(meshes), "sin pelo", tr(meshes) - tr(hair), "huesos", len(rig.data.bones))
bb = bpy.data.objects['outfit_button']; print("BOTON centro", (sum((v.co for v in bb.data.vertices), Vector()) / len(bb.data.vertices) / M).to_tuple(3))
# ---- guardar y exportar
for o in meshes: o.color = (0.8, 0.8, 0.8, 1)
setact('relaxed_pose_outfit'); bpy.ops.wm.save_as_mainfile(filepath=OUTB)
for nm_ in ('relaxed_pose', 'relaxed_pose_outfit'):
    a = bpy.data.actions[nm_]; ad.action = None; tk = ad.nla_tracks.new(); tk.name = nm_; st = tk.strips.new(nm_, 1, a)
    try: st.action_slot = a.slots[0]
    except Exception as e: print("strip slot", e)
ad.action = None; sel = [rig] + meshes; bpy.ops.object.select_all(action='DESELECT')
for o in sel: o.select_set(True)
bpy.context.view_layer.objects.active = rig; os.makedirs(os.path.dirname(GLB), exist_ok=True)
bpy.ops.export_scene.gltf(filepath=GLB, export_format='GLB', use_selection=True, export_apply=False, export_animations=True, export_yup=True, export_animation_mode='NLA_TRACKS', export_image_format='JPEG', export_jpeg_quality=88)
print("glb bytes", os.path.getsize(GLB), "objetos", len(sel))
bpy.ops.wm.open_mainfile(filepath=OUTB); print("blend reabierto; acciones", [a.name for a in bpy.data.actions], "huesos", len(bpy.data.objects['TinyHuman_body.rig'].data.bones))
