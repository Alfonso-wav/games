# blender -b --factory-startup --python bake_t227_test.py -- out_dir tag
import bpy, sys, os
a = sys.argv[sys.argv.index("--")+1:]; out = os.path.abspath(a[0]); tag = a[1]
exec(open(r"./tools/lib/blender/bake.py", encoding="utf-8").read())
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.mesh.primitive_cube_add(size=1.0); low = bpy.context.active_object; low.name = "low"
bpy.ops.mesh.primitive_cube_add(size=1.0); high = bpy.context.active_object; high.name = "high"
high.modifiers.new("bev", 'BEVEL').width = 0.1; high.modifiers["bev"].segments = 3
s = high.modifiers.new("sub", 'SUBSURF'); s.levels = 2; s.render_levels = 2
tex = bpy.data.textures.new("noise", 'CLOUDS'); tex.noise_scale = 0.15
d = high.modifiers.new("dis", 'DISPLACE'); d.texture = tex; d.strength = 0.03; d.mid_level = 0.5
bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.75,0,0.1), scale=(0.5,1.0,0.3)); led = bpy.context.active_object
bpy.ops.object.select_all(action='DESELECT'); led.select_set(True); high.select_set(True); bpy.context.view_layer.objects.active = high; bpy.ops.object.join()
high = bpy.context.active_object; high.name = "high"  # saliente: da oclusion al AO
for rep in (1, 2):
    r = bake_maps(low, high, out, f"{tag}_r{rep}", size=512)
    for k, v in r.items(): print("T227", tag, rep, k, v)
    print("T227 nodes", len(low.active_material.node_tree.nodes))
n = r["NORMAL"]; ao = r["AO"]
print("T227 PASS_NORMAL", n["mean"][2] > 0.7 and n["std"][0] > 0.01 and n["std"][1] > 0.01)
print("T227 PASS_AO", sum(ao["mean"])/3 < 0.98)
