# depuracion: donde acierta el rayo radial en el plano x = const (T-630.5d)
import bpy, bmesh, math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
M = 0.001
bpy.ops.wm.open_mainfile(filepath="./art/source/3d/characters/tiny_human_v3c.blend")
import numpy as np
for n in ('outfit_peto_front', 'outfit_peto_back', 'outfit_jersey'):
    o = bpy.data.objects[n]; co = np.array([o.matrix_world @ v.co for v in o.data.vertices]) / M
    print("DBG", n, "n", len(co))
    for z in range(50, 90, 3):
        s = co[(co[:, 2] > z - 1.5) & (co[:, 2] <= z + 1.5)]
        if n == 'outfit_jersey': s = s[np.abs(s[:, 0]) < 16]
        if len(s): print("DBG", n, z, "x[%.1f,%.1f] y[%.1f,%.1f] n%d" % (s[:, 0].min(), s[:, 0].max(), s[:, 1].min(), s[:, 1].max(), len(s)))
