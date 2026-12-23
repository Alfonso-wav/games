# T-630.5c: tirantes de v2 (solo lectura): bbox y vertices por fila z, para copiar su forma.
import bpy, numpy as np
M = 0.001
bpy.ops.wm.open_mainfile(filepath="./art/source/3d/characters/tiny_human_v2.blend")
for o in sorted(bpy.data.objects, key=lambda o: o.name):
    if o.type == 'MESH' and ('strap' in o.name or 'peto' in o.name or 'tie' in o.name):
        co = np.array([v.co[:] for v in o.data.vertices]) / M
        print(o.name, len(co), "bbox x[%.1f,%.1f] y[%.1f,%.1f] z[%.1f,%.1f]" % (co[:, 0].min(), co[:, 0].max(), co[:, 1].min(), co[:, 1].max(), co[:, 2].min(), co[:, 2].max()), [m.type for m in o.modifiers])
        if 'strap' in o.name:
            for p in co[np.argsort(co[:, 1])][::6]: print("   ", p.round(1).tolist())
