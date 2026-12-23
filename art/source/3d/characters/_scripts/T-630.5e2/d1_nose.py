import bpy, numpy as np, sys
sys.path.insert(0, "./art/source/3d/characters/_scripts/T-630.5e2")
from e_common import *
bpy.ops.wm.open_mainfile(filepath=LAB + "/stageS_test.blend")
me = bpy.data.objects["TinyHuman_body"].data; uv = me.uv_layers.active.data
V = np.array([v.co[:] for v in me.vertices]) * 1e3
tz = LM["tipz"] * S * 1e3; print("tipz mm", tz, "Ymin", V[:, 1].min())
sel = set(np.where((np.abs(V[:, 2] - tz) < 1.6) & (np.abs(V[:, 0]) < 3.0) & (V[:, 1] < -0.5 * 0 + np.percentile(V[:, 1][V[:, 2] > 80], 4) + 1.2))[0])
print("n", len(sel))
us = np.array([tuple(uv[l.index].uv) for l in me.loops if l.vertex_index in sel])
print("uvmin", us.min(0), "uvmax", us.max(0))
