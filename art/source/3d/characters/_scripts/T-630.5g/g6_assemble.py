# T-630.5g paso 6: ensambla tiny_human_v3d_clothes2 desde stage_g.blend (tirantes aplanados, arreglo de pose y UV del atlas B ya hechos en g3).
# Apunta a y b a las texturas clothes2; c se queda con la de v3d (no cambia). Poke-through, tris, huesos y acciones. SIN glb.
# Uso: blender -b --python g6_assemble.py -- <salida.blend> [probar]   ("probar" = guarda en la carpeta de laboratorio, sin tocar el entregable)
import bpy, os, sys, numpy as np, bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
M = 0.001; TXD = "./art/source/2d/textures/"
args = sys.argv[sys.argv.index("--") + 1:]; OUTB = args[0]
bpy.ops.wm.open_mainfile(filepath="C:/Users/usuario/humano_lab/t5g/stage_g.blend")
sc = bpy.context.scene; body = bpy.data.objects['TinyHuman_body']; rig = bpy.data.objects['TinyHuman_body.rig']; ad = rig.animation_data
for a in bpy.data.actions: a.use_fake_user = True
for mn, tag, pre in (('v3_clothes_a', 'a', 'tiny_human_v3d_clothes2_'), ('v3_clothes_b', 'b', 'tiny_human_v3d_clothes2_'), ('v3_clothes_c', 'clothes_c', 'tiny_human_v3d_clothes_')):
    for n in bpy.data.materials[mn].node_tree.nodes:
        if n.type == 'TEX_IMAGE':
            suf = 'albedo' if n.image.colorspace_settings.name == 'sRGB' else ('normal' if 'normal' in n.image.filepath else 'orm')
            new = TXD + pre + (tag if tag in ('a', 'b') else 'clothes_c') + "_" + suf + ".png"
            if tag == 'clothes_c': new = TXD + "tiny_human_v3d_clothes_clothes_c_" + suf + ".png"
            assert os.path.exists(new), new
            n.image.filepath = new; n.image.reload(); print("img", mn, suf, os.path.basename(new), n.image.size[:], n.image.colorspace_settings.name)
outf = [o for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith('outfit_')]; equ = [o for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith('equip_')]
def setact(nm):
    ad.action = bpy.data.actions[nm]; ad.action_slot = ad.action.slots[0]; sc.frame_set(1); bpy.context.view_layer.update()
def under():
    dg = bpy.context.evaluated_depsgraph_get(); bm = bmesh.new()
    for n in ('outfit_jersey', 'outfit_peto_front', 'outfit_peto_back'):
        o = bpy.data.objects[n]; eo = o.evaluated_get(dg); me = eo.to_mesh(); me.transform(eo.matrix_world); bm.from_mesh(me); eo.to_mesh_clear()
    b = BVHTree.FromBMesh(bm); bm.free(); return b
def nring(o):
    at = o.data.attributes['aux']; z = np.array([d.vector[2] for d in at.data]); return int((z == 0).sum()) // 6
def strap_gap(label):
    dg = bpy.context.evaluated_depsgraph_get(); bvh = under(); res = {}
    for nm in ('outfit_strap_R', 'outfit_strap_L'):
        o = bpy.data.objects[nm]; eo = o.evaluated_get(dg); me = eo.to_mesh(); N = nring(o); mw = eo.matrix_world; out = []
        for i in range(N):
            best = None
            for k in range(6):
                co = mw @ me.vertices[i * 6 + k].co; loc, nr, idx, d = bvh.find_nearest(co); sd = (co - loc).dot(nr); sd = d if sd >= 0 else -d
                if best is None or sd < best: best = sd
            out.append(best / M)
        eo.to_mesh_clear(); a = np.array(out); res[nm] = (round(a.max(), 3), round(a.min(), 3), int((a < 0).sum()), N)
    print("TIRANTES", label, "(max, min, bajo-superficie, n)", res)
rig.data.pose_position = 'REST'; bpy.context.view_layer.update(); strap_gap("reposo")
rig.data.pose_position = 'POSE'
for an in ('relaxed_pose', 'relaxed_pose_outfit'): setact(an); strap_gap(an)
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
tr = lambda os_: sum(len(p.vertices) - 2 for o in os_ for p in o.data.polygons)
meshes = [o for o in bpy.data.objects if o.type == 'MESH']; hair = [o for o in meshes if o.name in ('hair_cards', 'beard_cards', 'brow_cards')]
print("TRIS cuerpo", tr([body]), "ropa", tr(outf), "equipo", tr(equ), "pelo", tr(hair), "total", tr(meshes), "sin pelo", tr(meshes) - tr(hair), "huesos", len(rig.data.bones))
setact('relaxed_pose_outfit'); bpy.ops.wm.save_as_mainfile(filepath=OUTB)
bpy.ops.wm.open_mainfile(filepath=OUTB); print("reabierto; acciones", [a.name for a in bpy.data.actions], "huesos", len(bpy.data.objects['TinyHuman_body.rig'].data.bones))
print("objetos", sorted(o.name for o in bpy.data.objects if o.type == 'MESH'))
for mn in ('v3_clothes_a', 'v3_clothes_b', 'v3_clothes_c'): print(mn, [os.path.basename(n.image.filepath) for n in bpy.data.materials[mn].node_tree.nodes if n.type == 'TEX_IMAGE'])
