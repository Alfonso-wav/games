"""T-129: genera los .npy que lee T117_tear_metric.py (se habian perdido).
Uso: blender -b --factory-startup --python t117_measure.py -- <glb|blend> <prefijo> [--clips walk_limp,walk_limp_slow] [--step 2] [--mesh Tento_game]
Escribe <prefijo>_rest.npy ({mesh: Nx3 reposo, mundo}), <prefijo>_data.npy ({clip: (frames, {frame: {"verts": {mesh: Nx3}}})}) y <prefijo>_edges.npy (Ex2).
Despues:  blender -b --python T117_tear_metric.py -- ... o `python T117_tear_metric.py <prefijo>` en un Python con mathutils (usar Blender)."""
import sys
import bpy
import numpy as np

a = sys.argv[sys.argv.index("--") + 1:]
src, prefix = a[0], a[1]
opt = lambda k, d: a[a.index(k) + 1] if k in a else d
clips = opt("--clips", "walk_limp,walk_limp_slow").split(",")
step = int(opt("--step", "2"))
mesh = opt("--mesh", "Tento_game")
if src.lower().endswith((".glb", ".gltf")):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=src)
else:
    bpy.ops.wm.open_mainfile(filepath=src)
ob = next(o for o in bpy.data.objects if o.type == "MESH" and o.name.split(".")[0] == mesh)
rig = next(o for o in bpy.data.objects if o.type == "ARMATURE")
rig.animation_data_create()


def verts():
    dg = bpy.context.evaluated_depsgraph_get()
    ev = ob.evaluated_get(dg)
    m = ev.to_mesh()
    arr = np.array([(ob.matrix_world @ v.co)[:] for v in m.vertices], dtype=float)
    ev.to_mesh_clear()
    return arr


rig.animation_data.action = None
for pb in rig.pose.bones:
    pb.matrix_basis.identity()
bpy.context.view_layer.update()
rest = verts()
edges = np.array([tuple(e.vertices) for e in ob.data.edges], dtype=int)
data = {}
for c in clips:
    act = bpy.data.actions.get(c)
    if act is None:
        print("T129_SKIP", c)
        continue
    rig.animation_data.action = act
    f0, f1 = (int(round(x)) for x in act.frame_range)
    frames = list(range(f0, f1 + 1, step))
    d = {}
    for fr in frames:
        bpy.context.scene.frame_set(fr)
        bpy.context.view_layer.update()
        d[fr] = {"verts": {mesh: verts()}}
    data[c] = (frames, d)
np.save(prefix + "_rest.npy", {mesh: rest}, allow_pickle=True)
np.save(prefix + "_data.npy", data, allow_pickle=True)
np.save(prefix + "_edges.npy", edges)
print("T129_MEASURE_OK", prefix, len(rest), len(edges), list(data))
