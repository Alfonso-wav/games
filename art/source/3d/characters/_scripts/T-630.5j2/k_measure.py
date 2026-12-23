# T-630.5j2: distancia de los vertices de las tarjetas de pelo al craneo (malla del cuerpo, en REST). Uso: blender -b --python k_measure.py -- a.blend [b.blend ...]
import bpy, sys, numpy as np
from mathutils import bvhtree
for path in sys.argv[sys.argv.index("--") + 1:]:
    bpy.ops.wm.open_mainfile(filepath=path)
    body = bpy.data.objects["TinyHuman_body"]; arm = bpy.data.objects["TinyHuman_body.rig"]; arm.data.pose_position = 'REST'
    dg = bpy.context.evaluated_depsgraph_get(); bvh = bvhtree.BVHTree.FromObject(body, dg)
    hc = bpy.data.objects["hair_cards"]; mw = hc.matrix_world
    d = []; z = []
    for v in hc.data.vertices:
        p = mw @ v.co; h = bvh.find_nearest(p); d.append(h[3] * 1e3); z.append(p.z * 1e3)
    d = np.array(d); z = np.array(z); tr = sum(len(p.vertices) - 2 for p in hc.data.polygons)
    print("[M]", path.split("/")[-1], "verts", len(d), "tris", tr, "max %.2f" % d.max(), "p95 %.2f" % np.percentile(d, 95), "p50 %.2f" % np.percentile(d, 50), "mm; >0.45:", int((d > 0.45).sum()), ">1:", int((d > 1).sum()))
