# T-630.5d: ensambla tiny_human_v3d_clothes desde stage2.blend: texturas v3d en a/b/c, ajuste de holgura de tirantes (0.05-0.6 mm), poke-through, medidas. SIN glb.
import bpy, os, re, math, numpy as np, bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
M = 0.001; TXD = "./art/source/2d/textures/"
OUTB = "./art/source/3d/characters/tiny_human_v3d_clothes.blend"
bpy.ops.wm.open_mainfile(filepath="C:/Users/usuario/humano_lab/t5d/stage2.blend")
sc = bpy.context.scene; body = bpy.data.objects['TinyHuman_body']; rig = bpy.data.objects['TinyHuman_body.rig']; ad = rig.animation_data
for a in bpy.data.actions: a.use_fake_user = True
for mn, tag in (('v3_clothes_a', 'clothes_a'), ('v3_clothes_b', 'clothes_b'), ('v3_clothes_c', 'clothes_c')):
    for n in bpy.data.materials[mn].node_tree.nodes:
        if n.type == 'TEX_IMAGE':
            suf = 'albedo' if n.image.colorspace_settings.name == 'sRGB' else ('normal' if 'normal' in n.image.filepath else 'orm')
            new = TXD + "tiny_human_v3d_clothes_" + tag + "_" + suf + ".png"; n.image.filepath = new; n.image.reload(); print("img", mn, suf, os.path.basename(new), n.image.size[:])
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
def strap_gap(o, bvh, dg):
    eo = o.evaluated_get(dg); me = eo.to_mesh(); N = nring(o); mw = eo.matrix_world; out = []
    for i in range(N):
        best = None
        for k in range(6):
            co = mw @ me.vertices[i * 6 + k].co; loc, nr, idx, d = bvh.find_nearest(co)
            sd = (co - loc).dot(nr); sd = d if sd >= 0 else -d
            if best is None or sd < best[0]: best = (sd, nr.copy())
        out.append(best)
    eo.to_mesh_clear(); return out
def rep(label, fix=False):
    dg = bpy.context.evaluated_depsgraph_get(); bvh = under(); res = {}
    for nm in ('outfit_strap_R', 'outfit_strap_L'):
        o = bpy.data.objects[nm]; g = strap_gap(o, bvh, dg); a = np.array([x[0] for x in g]) / M
        res[nm] = (round(a.max(), 3), round(a.min(), 3), int((a < 0).sum()), int((a > 0.6).sum()), len(a))
        if fix:
            N = len(a); sh = np.clip(a - 0.30, -9, 9)   # mm a bajar (positivo = alejar menos)
            sh[(a >= 0.05) & (a <= 0.55)] = 0.0
            for _ in range(2): sh = np.concatenate(([sh[0]], (sh[:-2] + 2 * sh[1:-1] + sh[2:]) / 4, [sh[-1]]))
            mwi = o.matrix_world.inverted()
            for i in range(N):
                if abs(sh[i]) < 1e-4: continue
                d_ = mwi.to_3x3() @ (-g[i][1] * sh[i] * M)
                for k in range(6): o.data.vertices[i * 6 + k].co += d_
            o.data.update()
    print("TIRANTES", label, "(max, min, bajo-superficie, >0.6, n)", res); return res
rig.data.pose_position = 'REST'; bpy.context.view_layer.update()
for it in range(4):
    r = rep("reposo it%d" % it, fix=True); bpy.context.view_layer.update()
    if all(v[0] <= 0.6 and v[1] >= 0 for v in r.values()): break
rep("reposo final")
rig.data.pose_position = 'POSE'
for an in ('relaxed_pose', 'relaxed_pose_outfit'): setact(an); rep(an)
# ---- poke de la ropa contra el cuerpo (reposo, con correcciones) y acciones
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
setact('relaxed_pose_outfit'); P = rig.pose.bones
ow = bpy.data.objects['equip_winch']; wv = [rig.matrix_world.inverted() @ ow.matrix_world @ v.co for v in ow.data.vertices]
top = [v for v in wv if v.z > 51.2 * M]; Hh = sum(top, Vector()) / len(top)
print("MANO-MANIVELA muneca-asa", round((P['hand_l'].head - Hh).length / M, 2), "mm | dedos", {pb.name: round((pb.tail - Hh).length / M, 2) for pb in P if re.match(r'(thumb|index|middle|ring|pinky)_03_l', pb.name)})
tr = lambda os_: sum(len(p.vertices) - 2 for o in os_ for p in o.data.polygons)
meshes = [o for o in bpy.data.objects if o.type == 'MESH']; hair = [o for o in meshes if o.name in ('hair_cards', 'beard_cards', 'brow_cards')]
print("TRIS cuerpo", tr([body]), "ropa", tr(outf), "equipo", tr(equ), "pelo", tr(hair), "total", tr(meshes), "sin pelo", tr(meshes) - tr(hair), "huesos", len(rig.data.bones))
setact('relaxed_pose_outfit'); bpy.ops.wm.save_as_mainfile(filepath=OUTB)
bpy.ops.wm.open_mainfile(filepath=OUTB); print("reabierto; acciones", [a.name for a in bpy.data.actions], "huesos", len(bpy.data.objects['TinyHuman_body.rig'].data.bones))
print("objetos", sorted(o.name for o in bpy.data.objects if o.type == 'MESH'))
