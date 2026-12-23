# T-630.5c paso 1: compara outfit_peto_front/back/ties entre v2, t5_a (tras t5_1_geom) y v3 (tras poke-through). Solo lectura.
import bpy, numpy as np
M = 0.001
C = "./art/source/3d/characters/"
files = {"v2": C + "tiny_human_v2.blend", "t5a": "C:/Users/usuario/humano_lab/t5/t5_a.blend", "v3": C + "tiny_human_v3.blend"}
data = {}
for k, f in files.items():
    bpy.ops.wm.open_mainfile(filepath=f)
    rig = bpy.data.objects['TinyHuman_body.rig']; rig.data.pose_position = 'REST'; bpy.context.view_layer.update()
    d = {}
    for n in ('outfit_peto_front', 'outfit_peto_back', 'outfit_peto_ties'):
        o = bpy.data.objects.get(n)
        if not o: continue
        me = o.data
        co = np.array([v.co[:] for v in me.vertices]) / M
        ed = np.array([[e.vertices[0], e.vertices[1]] for e in me.edges])
        L = np.linalg.norm(co[ed[:, 0]] - co[ed[:, 1]], axis=1)
        d[n] = (co, L, len(me.polygons), [m.name for m in o.modifiers], [s for s in (me.shape_keys.key_blocks.keys() if me.shape_keys else [])])
        print(k, n, "verts", len(co), "polys", len(me.polygons), "arista med %.3f max %.3f ratio %.1f" % (np.median(L), L.max(), L.max() / np.median(L)), "mods", d[n][3], "sk", d[n][4])
    data[k] = d
for a, b in (("v2", "t5a"), ("t5a", "v3"), ("v2", "v3")):
    for n in ('outfit_peto_front', 'outfit_peto_back'):
        ca, cb = data[a][n][0], data[b][n][0]
        if len(ca) != len(cb): print(a, b, n, "distinto numero de vertices", len(ca), len(cb)); continue
        dd = np.linalg.norm(ca - cb, axis=1)
        print(a, "->", b, n, "desplaz max %.3f mm, >0.5mm: %d, >2mm: %d" % (dd.max(), (dd > 0.5).sum(), (dd > 2).sum()))
