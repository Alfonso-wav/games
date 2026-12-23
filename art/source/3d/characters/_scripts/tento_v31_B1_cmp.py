# A/B shape check: blender -b file --python this  -> prints widths per z band (|y|<0.35 excluded arms: x within +-0.30 of body), min z, dome width
import bpy, numpy as np
dg = bpy.context.evaluated_depsgraph_get()
P = []
for ob in bpy.data.objects:
    if ob.type != 'MESH' or ob.name in ('floor', 'haze'): continue
    e = ob.evaluated_get(dg); me = e.to_mesh()
    P.append(np.array([ob.matrix_world @ v.co for v in me.vertices])); e.to_mesh_clear()
P = np.vstack(P)
print('CMP min_z %.4f max_z %.3f' % (P[:,2].min(), P[:,2].max()))
for z0 in (1.10, 1.15, 1.20, 1.25, 1.30):
    s = P[(P[:,2] > z0) & (P[:,2] < z0 + 0.05) & (np.abs(P[:,0]) < 0.45)]
    print('CMP band z%.2f width %.3f (x %.3f..%.3f)' % (z0, s[:,0].max()-s[:,0].min(), s[:,0].min(), s[:,0].max()))
for z0 in (0.60, 0.70, 0.80, 0.90, 1.00, 1.05):
    s = P[(P[:,2] > z0) & (P[:,2] < z0 + 0.05)]
    print('CMP full-width z%.2f %.3f (x %.3f..%.3f)' % (z0, s[:,0].max()-s[:,0].min(), s[:,0].min(), s[:,0].max()))
