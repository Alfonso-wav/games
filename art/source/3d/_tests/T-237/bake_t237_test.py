# blender -b --factory-startup --python bake_t237_test.py -- out_dir
import bpy, sys, os, hashlib
out = os.path.abspath(sys.argv[sys.argv.index("--")+1])
exec(open(r"./tools/lib/blender/bake.py", encoding="utf-8").read())
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.mesh.primitive_cube_add(size=1.0); low = bpy.context.active_object; low.name = "low"
bpy.ops.mesh.primitive_cube_add(size=1.0); high = bpy.context.active_object; high.name = "high"
high.modifiers.new("bev", 'BEVEL').width = 0.1; high.modifiers["bev"].segments = 3
s = high.modifiers.new("sub", 'SUBSURF'); s.levels = 2; s.render_levels = 2
tex = bpy.data.textures.new("noise", 'CLOUDS'); tex.noise_scale = 0.15
d = high.modifiers.new("dis", 'DISPLACE'); d.texture = tex; d.strength = 0.03; d.mid_level = 0.5
# 1) llamada antigua: sin curvatura, sin CURVATURE ni fichero
old = bake_maps(low, high, out, "old", size=512)
print("T237 old keys", sorted(old), "curv_file", os.path.exists(os.path.join(out, "old_curvature.png")))
# 2) con curvatura, dos veces
runs = []
for rep in (1, 2):
    r = bake_maps(low, high, out, "new", maps=("NORMAL", "AO"), size=512, curvature=True)
    runs.append(r); print("T237 new", rep, sorted(r), r["CURVATURE"]["md5"], r["CURVATURE"]["mean"], r["CURVATURE"]["std"], r["CURVATURE"]["scale_p99"])
print("T237 normal md5 same as old", runs[0]["NORMAL"]["md5"] == old["NORMAL"]["md5"])
print("T237 reentry curv", runs[0]["CURVATURE"]["md5"] == runs[1]["CURVATURE"]["md5"], "normal", runs[0]["NORMAL"]["md5"] == runs[1]["NORMAL"]["md5"])
print("T237 file sha", hashlib.sha256(open(runs[1]["CURVATURE"]["path"], "rb").read()).hexdigest())
# 3) solo curvatura: no guarda ni devuelve NORMAL
r3 = bake_maps(low, high, out, "only", maps=("AO",), size=512, curvature=True)
print("T237 only keys", sorted(r3), "normal_file", os.path.exists(os.path.join(out, "only_normal.png")))
print("T237 nodes", len(low.active_material.node_tree.nodes))
