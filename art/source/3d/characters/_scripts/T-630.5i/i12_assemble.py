# T-630.5i: ensambla tiny_human_v3d_clothes3.blend desde stage_i.blend (malla suavizada, winch y poke ya corregidos en i5). a/b -> clothes3, c y equip sin cambios. SIN glb.
# Uso: blender -b --python i12_assemble.py -- <salida.blend>
import bpy, os, sys, bmesh
from mathutils.bvhtree import BVHTree
M = 0.001; TXD = "./art/source/2d/textures/"; OUTB = sys.argv[sys.argv.index("--") + 1]
bpy.ops.wm.open_mainfile(filepath="C:/Users/usuario/humano_lab/t5i/stage_i.blend")
sc = bpy.context.scene; body = bpy.data.objects['TinyHuman_body']; rig = bpy.data.objects['TinyHuman_body.rig']; ad = rig.animation_data
for a in bpy.data.actions: a.use_fake_user = True
for mn, tag in (('v3_clothes_a', 'a'), ('v3_clothes_b', 'b')):
    for n in bpy.data.materials[mn].node_tree.nodes:
        if n.type == 'TEX_IMAGE':
            suf = 'albedo' if n.image.colorspace_settings.name == 'sRGB' else ('normal' if 'normal' in n.image.filepath else 'orm')
            new = TXD + "tiny_human_v3d_clothes3_" + tag + "_" + suf + ".png"; assert os.path.exists(new), new
            n.image.filepath = new; n.image.reload(); print("img", mn, suf, os.path.basename(new), n.image.size[:], n.image.colorspace_settings.name)
outf = [o for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith('outfit_')]; equ = [o for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith('equip_')]
def setact(nm): ad.action = bpy.data.actions[nm]; ad.action_slot = ad.action.slots[0]; sc.frame_set(1); bpy.context.view_layer.update()
def poke(label):
    dg = bpy.context.evaluated_depsgraph_get(); bvh = BVHTree.FromObject(body, dg); res = {}
    for o in outf:
        eo = o.evaluated_get(dg); me = eo.to_mesh(); n = 0; w = 0.0; mw = eo.matrix_world
        for v in me.vertices:
            co = mw @ v.co; loc, nr, idx, d = bvh.find_nearest(co)
            if loc is not None and d < 1.5 * M and (co - loc).dot(nr) < -0.02 * M: n += 1; w = max(w, d / M)
        res[o.name] = (n, round(w, 3)); eo.to_mesh_clear()
    print("poke", label, {k: v for k, v in res.items() if v[0]} or "0 en todas")
rig.data.pose_position = 'REST'; bpy.context.view_layer.update(); poke("reposo")
rig.data.pose_position = 'POSE'
for an in ('relaxed_pose', 'relaxed_pose_outfit'): setact(an); poke("accion " + an)
tr = lambda os_: sum(len(p.vertices) - 2 for o in os_ for p in o.data.polygons)
meshes = [o for o in bpy.data.objects if o.type == 'MESH']; hair = [o for o in meshes if o.name in ('hair_cards', 'beard_cards', 'brow_cards')]
print("TRIS ropa", tr(outf), "equipo", tr(equ), "pelo", tr(hair), "sin pelo", tr(meshes) - tr(hair), "huesos", len(rig.data.bones))
setact('relaxed_pose_outfit'); rig.data.pose_position = 'POSE'; bpy.ops.wm.save_as_mainfile(filepath=OUTB)
bpy.ops.wm.open_mainfile(filepath=OUTB); print("reabierto; acciones", [a.name for a in bpy.data.actions], "huesos", len(bpy.data.objects['TinyHuman_body.rig'].data.bones))
print("objetos", sorted(o.name for o in bpy.data.objects if o.type == 'MESH'))
for mn in ('v3_clothes_a', 'v3_clothes_b', 'v3_clothes_c', 'v3_equip'):
    if mn in bpy.data.materials: print(mn, [os.path.basename(n.image.filepath) for n in bpy.data.materials[mn].node_tree.nodes if n.type == 'TEX_IMAGE'])
