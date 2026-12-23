# T-223 prueba cubo de horneado. blender -b --factory-startup --python bake_cube_test.py -- out_dir [tag]
import bpy, sys, os, hashlib, math
import numpy as np
a = sys.argv[sys.argv.index("--")+1:]
out = os.path.abspath(a[0]); tag = a[1] if len(a) > 1 else "run"
os.makedirs(out, exist_ok=True)
print("T223 version", bpy.app.version_string)
print("T223 bake ops type enum", [i.identifier for i in bpy.ops.object.bake.get_rna_type().properties['type'].enum_items])
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; vl = bpy.context.view_layer
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 32

# bajo
bpy.ops.mesh.primitive_cube_add(size=1.0); low = bpy.context.active_object; low.name = "low"
low.data.materials.append(bpy.data.materials.new("lowmat"))
# alto: bevel + subsurf + displace
bpy.ops.mesh.primitive_cube_add(size=1.0); high = bpy.context.active_object; high.name = "high"
b = high.modifiers.new("bev", 'BEVEL'); b.width = 0.1; b.segments = 3
s = high.modifiers.new("sub", 'SUBSURF'); s.levels = 2; s.render_levels = 2
tex = bpy.data.textures.new("noise", 'CLOUDS'); tex.noise_scale = 0.15
d = high.modifiers.new("dis", 'DISPLACE'); d.texture = tex; d.strength = 0.03; d.mid_level = 0.5
if os.environ.get("T223_LEDGE"):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.75,0,0.1), scale=(0.5,1.0,0.3)); led = bpy.context.active_object; led.name="ledge"
    bpy.ops.object.select_all(action='DESELECT'); led.select_set(True); high.select_set(True); bpy.context.view_layer.objects.active = high; bpy.ops.object.join()
    high = bpy.context.active_object; high.name = "high"
sc.world = bpy.data.worlds.new("w"); sc.world.use_nodes = True
sc.world.light_settings.distance = 0.5

def bake(kind, size, name):
    img = bpy.data.images.new(name, size, size, alpha=False)
    img.colorspace_settings.name = 'Non-Color'
    mat = low.active_material; mat.use_nodes = True; nt = mat.node_tree
    node = nt.nodes.new('ShaderNodeTexImage'); node.image = img
    nt.nodes.active = node; node.select = True
    for o in bpy.data.objects: o.select_set(False)
    high.hide_render = False; high.hide_set(False); high.select_set(True)
    low.select_set(True); vl.objects.active = low
    kw = dict(type=kind, use_clear=True, margin=16, margin_type='EXTEND')
    if kind == 'NORMAL':
        bpy.ops.object.bake(use_selected_to_active=True, use_cage=True, cage_extrusion=0.15, normal_space='TANGENT', **kw)
    else:
        # AO sin selected-to-active: AO del propio objeto bajo (receta §5 usa selected_to_active; se prueba tambien)
        bpy.ops.object.bake(use_selected_to_active=True, use_cage=True, cage_extrusion=0.15, **kw)
    img.filepath_raw = os.path.join(out, f"{tag}_{name}.png"); img.file_format = 'PNG'; img.save()
    nt.nodes.remove(node)
    px = np.array(img.pixels[:], dtype=np.float32).reshape(-1, 4)[:, :3]
    cov = px.sum(axis=1) > 0
    print(f"T223 {tag} {name} covered={cov.mean():.3f} masked_mean={px[cov].mean(axis=0).round(4)} masked_std={px[cov].std(axis=0).round(4)} min={px[cov].min():.3f}")
    return img, px

res = {}
for rep in (1, 2):
    for kind, name in (('NORMAL', 'normal'), ('AO', 'ao')):
        img, px = bake(kind, 512, f"t_{name}_{rep}")
        h = hashlib.md5(px.tobytes()).hexdigest()[:10]
        res[(rep, name)] = (px.std(axis=0), px.mean(axis=0), h)
        print(f"T223 {tag} rep{rep} {name} std={px.std(axis=0).round(4)} mean={px.mean(axis=0).round(4)} md5={h} nodes_in_mat={len(low.active_material.node_tree.nodes)}")
for name in ('normal', 'ao'):
    same = np.allclose(res[(1,name)][1], res[(2,name)][1], atol=1e-4) and res[(1,name)][2] == res[(2,name)][2]
    print(f"T223 {tag} reentry {name} identical_md5={same}")
n_std, n_mean, _ = res[(2,'normal')]; ao_std, ao_mean, _ = res[(2,'ao')]
ok_n = n_std[0] > 0.01 and n_std[1] > 0.01 and n_mean[2] > 0.7 and not np.allclose(n_mean, (0.5,0.5,1.0), atol=0.003)
ok_ao = ao_mean.mean() < 0.98 and ao_std.mean() > 0.005
print(f"T223 {tag} PASS_NORMAL={ok_n} PASS_AO={ok_ao}")
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, f"{tag}_cube_bake.blend"))
