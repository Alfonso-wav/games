# T-630.6c1 d32: vertices del pie del cuerpo que quedan fuera de la bota (reposo y pose). Solo lectura.
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from rlib import *
bpy.ops.wm.open_mainfile(filepath="./art/source/3d/characters/tiny_human_v4_common.blend")
ob = lambda n: bpy.data.objects[n]
rig = ob('TinyHuman_body.rig'); body = ob('TinyHuman_body')
for pose in ('REST', 'POSE'):
    rig.data.pose_position = pose; bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
    Tb = BVHTree.FromObject(ob('outfit_boots'), dg); Ts = BVHTree.FromObject(ob('outfit_soles'), dg)
    oe = body.evaluated_get(dg); me = oe.to_mesh(); out = []
    for v in me.vertices:
        p = oe.matrix_world @ v.co
        if p.z > 9 * MM: continue
        ok = False
        for T in (Tb, Ts):
            h = T.find_nearest(p)
            if h[0] is not None and (p - h[0]).dot(h[1]) < 0: ok = True
        if not ok: out.append((round(p.x / MM, 1), round(p.y / MM, 1), round(p.z / MM, 1)))
    oe.to_mesh_clear()
    print("[Q]", pose, "vertices del pie fuera de bota+suela:", len(out), sorted(out, key=lambda t: t[1])[:12])
    bb = [(oe.matrix_world @ v.co) for v in body.data.vertices]
for n in ('outfit_boots', 'outfit_soles'):
    o = ob(n); print("[Q]", n, "parent", o.parent.name if o.parent else None, "mods", [m.type for m in o.modifiers], "ymin pose", None)
