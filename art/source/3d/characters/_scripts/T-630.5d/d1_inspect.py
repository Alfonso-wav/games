# T-630.5d paso 1: inspeccion de v3c (solo lectura): objetos, tris, materiales, malla del pantalon, UV por atlas.
import bpy, numpy as np, math
M = 0.001
bpy.ops.wm.open_mainfile(filepath="./art/source/3d/characters/tiny_human_v3c.blend")
rig = bpy.data.objects['TinyHuman_body.rig']; rig.data.pose_position = 'REST'; bpy.context.view_layer.update()
tot = 0
for o in sorted(bpy.data.objects, key=lambda o: o.name):
    if o.type != 'MESH': continue
    me = o.data; t = sum(len(p.vertices) - 2 for p in me.polygons); tot += t
    co = np.array([v.co[:] for v in me.vertices]) / M
    print("%-20s v=%5d tris=%5d mats=%s uv=%s vg=%d attr=%s hide=%s" % (o.name, len(co), t, [m.name if m else None for m in me.materials], [u.name for u in me.uv_layers], len(o.vertex_groups), [a.name for a in me.attributes if a.name in ('aux',)], o.hide_render))
print("TOTAL", tot)
for mn in ('v3_clothes_a', 'v3_clothes_b', 'v3_clothes_c'):
    m = bpy.data.materials[mn]
    print(mn, [(n.type, n.image.name, n.image.size[:], n.image.filepath) for n in m.node_tree.nodes if n.type == 'TEX_IMAGE'])
tr = bpy.data.objects['outfit_trousers']; co = np.array([v.co[:] for v in tr.data.vertices]) / M
for side in (-1, 1):
    s = co[co[:, 0] * side > 0]; zs = np.unique(np.round(s[:, 2], 1)); print("pant lado", side, "n", len(s), "z min/max", s[:, 2].min().round(1), s[:, 2].max().round(1), "niveles z", len(zs))
ed = np.array([[e.vertices[0], e.vertices[1]] for e in tr.data.edges]); L = np.linalg.norm(co[ed[:, 0]] - co[ed[:, 1]], axis=1); print("arista med", np.median(L).round(2), "max", L.max().round(2))
dz = np.abs(co[ed[:, 0], 2] - co[ed[:, 1], 2]); vert = ed[dz > 0.7 * L]; print("aristas ~verticales", len(vert), "long media", L[dz > 0.7 * L].mean().round(2))
# slices a z de 1mm: radio medio y n vertices
for z in (4, 8, 12, 16, 20, 24, 28, 32, 36, 40, 44):
    m = (np.abs(co[:, 2] - z) < 0.5) & (co[:, 0] > 0); 
    if m.any(): print("z", z, "n", m.sum(), "x[%.1f,%.1f] y[%.1f,%.1f]" % (co[m, 0].min(), co[m, 0].max(), co[m, 1].min(), co[m, 1].max()))
for k in ('hand_l', 'hand_r', 'upperarm_l', 'upperarm_r', 'lowerarm_l', 'calf_l', 'calf_r', 'thigh_l', 'thigh_r', 'foot_l'):
    b = rig.data.bones[k]; print(k, (np.array(b.head_local) / M).round(1).tolist(), (np.array(b.tail_local) / M).round(1).tolist())
for n in ('outfit_strap_R', 'outfit_strap_L', 'outfit_button', 'outfit_peto_front', 'outfit_peto_back', 'outfit_jersey'):
    o = bpy.data.objects[n]; c = np.array([v.co[:] for v in o.data.vertices]) / M; print(n, "bbox x[%.1f,%.1f] y[%.1f,%.1f] z[%.1f,%.1f]" % (c[:, 0].min(), c[:, 0].max(), c[:, 1].min(), c[:, 1].max(), c[:, 2].min(), c[:, 2].max()), [m.type for m in o.modifiers], o.parent.name if o.parent else None)
print("acciones", [a.name for a in bpy.data.actions], "frames", [tuple(a.frame_range) for a in bpy.data.actions])
for n in ('outfit_peto_front', 'outfit_jersey'):
    o = bpy.data.objects[n]; print(n, "attrs", [(a.name, a.domain) for a in o.data.attributes])
