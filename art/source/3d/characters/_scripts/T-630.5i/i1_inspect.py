# T-630.5i paso 1: inspeccion (solo lectura) de clothes2 y clothes: objetos, topologia, vertices asomando en Actions, cabrestante.
import bpy, numpy as np, bmesh, sys
from mathutils.bvhtree import BVHTree
M = 0.001
path = sys.argv[sys.argv.index("--") + 1]
bpy.ops.wm.open_mainfile(filepath=path)
sc = bpy.context.scene; body = bpy.data.objects['TinyHuman_body']; rig = bpy.data.objects['TinyHuman_body.rig']; ad = rig.animation_data
print("acciones", [a.name for a in bpy.data.actions], "huesos", len(rig.data.bones), "accion activa", ad.action.name if ad.action else None, "pose_position", rig.data.pose_position)
for o in sorted(bpy.data.objects, key=lambda o: o.name):
    if o.type != 'MESH': continue
    me = o.data; me.calc_loop_triangles()
    print("%-22s v %6d tri %6d mats %s mods %s vg %d uv %s parent %s attrs %s" % (o.name, len(me.vertices), len(me.loop_triangles), [m.name if m else None for m in me.materials], [m.type for m in o.modifiers], len(o.vertex_groups), [u.name for u in me.uv_layers], o.parent.name if o.parent else None, [a.name for a in me.attributes if a.domain in ('POINT',) and a.name != 'position']))
def setact(nm):
    ad.action = bpy.data.actions[nm]; ad.action_slot = ad.action.slots[0]; sc.frame_set(1); bpy.context.view_layer.update()
outf = [o for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith('outfit_')]
def poke(label):
    dg = bpy.context.evaluated_depsgraph_get(); bvh = BVHTree.FromObject(body, dg)
    for o in outf:
        eo = o.evaluated_get(dg); me = eo.to_mesh(); mw = eo.matrix_world; res = []
        for v in me.vertices:
            co = mw @ v.co; loc, nr, idx, d = bvh.find_nearest(co)
            if loc is not None and d < 1.5 * M and (co - loc).dot(nr) < -0.02 * M: res.append((v.index, round(d / M, 3), round(((co - loc).dot(nr)) / M, 3), tuple(round(c / M, 2) for c in co)))
        eo.to_mesh_clear()
        if res: print("poke", label, o.name, len(res), res[:6])
rig.data.pose_position = 'REST'; bpy.context.view_layer.update(); poke("reposo")
rig.data.pose_position = 'POSE'
for an in ('relaxed_pose', 'relaxed_pose_outfit'): setact(an); poke(an)
# trousers: altura y radios
tr = bpy.data.objects['outfit_trousers']; co = np.array([v.co[:] for v in tr.data.vertices]) / M
print("trousers bbox", co.min(0).round(2).tolist(), co.max(0).round(2).tolist())
z_levels = np.unique(np.round(co[:, 2], 1)); print("niveles z distintos", len(z_levels))
for n in ('equip_winch',):
    o = bpy.data.objects[n]; me = o.data; cc = np.array([v.co[:] for v in me.vertices]) / M
    print(n, "bbox", cc.min(0).round(2).tolist(), cc.max(0).round(2).tolist(), "mats", [m.name for m in me.materials], "polys por material", np.bincount([p.material_index for p in me.polygons]).tolist())
    u = np.array([l.uv[:] for l in me.uv_layers[0].data]); print(" uv", u.min(0).round(4).tolist(), u.max(0).round(4).tolist(), "uv degenerados (area 0)", sum(1 for p in me.polygons if abs(sum(0 for _ in [0])) == 0 and (lambda uvs: (np.ptp(uvs[:,0]) < 1e-6 and np.ptp(uvs[:,1]) < 1e-6) or (np.ptp(uvs[:,0])*np.ptp(uvs[:,1]) < 1e-12))(np.array([me.uv_layers[0].data[l].uv[:] for l in p.loop_indices]))))
    print(" parent", o.parent.name if o.parent else None, "parent_bone", o.parent_bone, "matrix_world loc", [round(c / M, 2) for c in o.matrix_world.translation])
    for m in me.materials:
        print(" mat", m.name, [(nd.type, nd.name, nd.image.filepath if nd.type == 'TEX_IMAGE' and nd.image else '') for nd in m.node_tree.nodes])
