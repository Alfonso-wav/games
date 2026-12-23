# T-630.5c paso 3: lista de objetos de v3 con bbox, aristas y pesos (solo lectura) y los de v2 que no estan.
import bpy, numpy as np
M = 0.001
C = "./art/source/3d/characters/"
for k, f in (("v2", C + "tiny_human_v2.blend"), ("v3", C + "tiny_human_v3.blend")):
    bpy.ops.wm.open_mainfile(filepath=f)
    for o in sorted(bpy.data.objects, key=lambda o: o.name):
        if o.type != 'MESH': continue
        me = o.data; co = np.array([v.co[:] for v in me.vertices]) / M
        ed = np.array([[e.vertices[0], e.vertices[1]] for e in me.edges]); L = np.linalg.norm(co[ed[:, 0]] - co[ed[:, 1]], axis=1)
        print(k, "%-22s v=%5d f=%5d  bbox x[%.1f,%.1f] y[%.1f,%.1f] z[%.1f,%.1f]  arist med %.2f max %.2f r %.1f  hide=%s vg=%d" % (
            o.name, len(co), len(me.polygons), co[:, 0].min(), co[:, 0].max(), co[:, 1].min(), co[:, 1].max(), co[:, 2].min(), co[:, 2].max(), np.median(L), L.max(), L.max() / np.median(L), o.hide_render, len(o.vertex_groups)))
