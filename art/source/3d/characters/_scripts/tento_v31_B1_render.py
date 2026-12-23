# Tento v3 concept — 04 cinematic render. blender -b file --python this -- <view> <out.png> [samples]
import bpy, sys, math, time
from mathutils import Vector
view, outp = sys.argv[sys.argv.index('--')+1], sys.argv[sys.argv.index('--')+2]
samples = int(sys.argv[sys.argv.index('--')+3]) if len(sys.argv) > sys.argv.index('--')+3 else 96
sc = bpy.context.scene
sc.render.engine = 'CYCLES'
pr = bpy.context.preferences.addons['cycles'].preferences
pr.compute_device_type = 'OPTIX'; pr.get_devices()
for d in pr.devices: d.use = (d.type == 'OPTIX')
sc.cycles.device = 'GPU'; sc.cycles.samples = samples; sc.cycles.use_denoising = True
sc.cycles.max_bounces = 6; sc.cycles.transparent_max_bounces = 8
sc.render.film_transparent = False
sc.view_settings.view_transform = 'AgX' if 'AgX' in [i.identifier for i in bpy.types.ColorManagedViewSettings.bl_rna.properties['view_transform'].enum_items] else 'Standard'
sc.view_settings.look = 'None'; sc.view_settings.exposure = 0.0
# world: near black + faint cold
w = bpy.data.worlds.new('w'); w.use_nodes = True; sc.world = w
bg = w.node_tree.nodes['Background']; bg.inputs['Color'].default_value = (0.012, 0.016, 0.024, 1); bg.inputs['Strength'].default_value = 0.35
# floor: dark wet concrete with tile joints hint
fl = bpy.data.meshes.new('floor'); fo = bpy.data.objects.new('floor', fl); sc.collection.objects.link(fo)
import bmesh
bmf = bmesh.new(); bmesh.ops.create_grid(bmf, x_segments=2, y_segments=2, size=8); bmf.to_mesh(fl); bmf.free()
fm = bpy.data.materials.new('floor'); fm.use_nodes = True; nt = fm.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
b.inputs['Base Color'].default_value = (0.006, 0.0055, 0.0055, 1); b.inputs['Roughness'].default_value = 0.35
nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 3.0; nz.inputs['Detail'].default_value = 8
mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = 0.4; mr.inputs['From Max'].default_value = 0.7; mr.inputs['To Min'].default_value = 0.5; mr.inputs['To Max'].default_value = 0.85
tc = nt.nodes.new('ShaderNodeTexCoord'); nt.links.new(tc.outputs['Object'], nz.inputs['Vector']); nt.links.new(nz.outputs['Fac'], mr.inputs['Value']); nt.links.new(mr.outputs['Result'], b.inputs['Roughness'])
bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.3; nz2 = nt.nodes.new('ShaderNodeTexNoise'); nz2.inputs['Scale'].default_value = 40
nt.links.new(tc.outputs['Object'], nz2.inputs['Vector']); nt.links.new(nz2.outputs['Fac'], bp.inputs['Height']); nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
fl.materials.append(fm)
# lights
def light(name, kind, loc, target, energy, color, size, spot=None, blend=0.5):
    ld = bpy.data.lights.new(name, kind); ld.energy = energy; ld.color = color
    if kind == 'AREA': ld.size = size; ld.shape = 'DISK'
    if kind == 'SPOT': ld.spot_size = math.radians(spot); ld.spot_blend = blend; ld.shadow_soft_size = size
    ob = bpy.data.objects.new(name, ld); sc.collection.objects.link(ob); ob.location = loc; ob.visible_camera = False
    ob.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); return ob
T = (0, -0.1, 0.65)
if view == 'front':
    camloc, look, lens, res = (0.0, -3.9, 0.66), (0, 0, 0.62), 85, (1200, 1600)
    key = (2.3, -1.6, 1.25)
elif view == '34':
    camloc, look, lens, res = (2.3, -3.2, 0.95), (-0.08, -0.12, 0.62), 85, (1200, 1600)
    key = (2.4, -1.9, 1.1)
else:  # C02: behind right shoulder, 3 m, pitch -22, fov 50
    # A8i: same direction/fov as before, camera slid (tento_v31_B1_frame.py -- 0.50 0.333 0.52): figure = 50 % of frame height, centred on the left third line. Lights untouched.
    camloc = (-0.8917, 2.7604, 1.8663); look = (-0.8917, -0.0284, 0.6800)
    lens, res = 0, (1920, 1080)
    key = (2.3, 0.6, 1.2)
light('key_warm', 'SPOT', key, T, 560, (1.0, 0.6, 0.3), 0.06, spot=42, blend=0.7)
light('rim_cold', 'AREA', (-1.6, 2.6, 2.1) if view != 'C02' else (-1.8, -2.4, 1.9), T, 240, (0.45, 0.62, 1.0), 0.8)
light('kick_cold2', 'AREA', (1.6, 2.0, 1.6) if view != 'C02' else (1.9, -1.4, 1.5), T, 80, (0.4, 0.55, 0.95), 0.6)
cd = bpy.data.cameras.new('cam'); co = bpy.data.objects.new('cam', cd); sc.collection.objects.link(co); sc.camera = co
co.location = camloc; co.rotation_euler = (Vector(look) - Vector(camloc)).to_track_quat('-Z', 'Y').to_euler()
if lens: cd.lens = lens
else: cd.sensor_fit = 'VERTICAL'; cd.lens_unit = 'FOV'; cd.angle = math.radians(50)
cd.dof.use_dof = True; cd.dof.focus_object = bpy.data.objects['Tento_body'] if False else None
cd.dof.focus_distance = (Vector(camloc) - Vector(look)).length; cd.dof.aperture_fstop = 4.0 if view != 'C02' else 5.6
# volumetric haze limited to a box
vb = bpy.data.meshes.new('haze'); vo = bpy.data.objects.new('haze', vb); sc.collection.objects.link(vo)
bmv = bmesh.new(); bmesh.ops.create_cube(bmv, size=1.0); bmv.to_mesh(vb); bmv.free(); vo.scale = (7, 7, 3.2); vo.location = (0, 0, 1.5); vo.display_type = 'WIRE'
vm = bpy.data.materials.new('haze'); vm.use_nodes = True; n2 = vm.node_tree
for n in list(n2.nodes): n2.nodes.remove(n)
o_ = n2.nodes.new('ShaderNodeOutputMaterial'); pv = n2.nodes.new('ShaderNodeVolumeScatter'); pv.inputs['Density'].default_value = (0.004 if view == 'C02' else 0.016); pv.inputs['Anisotropy'].default_value = 0.5
n2.links.new(pv.outputs['Volume'], o_.inputs['Volume']); vb.materials.append(vm)
sc.cycles.volume_bounces = 1; sc.cycles.volume_step_rate = 2.0
import os
if os.environ.get('SIL'):
    # flat black silhouette on white: material override, no lights, no floor, Standard view
    sc.view_settings.view_transform = 'Standard'
    bg.inputs['Color'].default_value = (1, 1, 1, 1); bg.inputs['Strength'].default_value = 1.0
    for o_ in list(bpy.data.objects):
        if o_.type == 'LIGHT' or o_.name == 'floor': o_.hide_render = True
    bm_ = bpy.data.materials.new('blk'); bm_.use_nodes = True; nt_ = bm_.node_tree
    for n_ in list(nt_.nodes): nt_.nodes.remove(n_)
    eo_ = nt_.nodes.new('ShaderNodeOutputMaterial'); em_ = nt_.nodes.new('ShaderNodeEmission'); em_.inputs['Color'].default_value = (0, 0, 0, 1)
    nt_.links.new(em_.outputs['Emission'], eo_.inputs['Surface']); bpy.context.view_layer.material_override = bm_
    sc.cycles.use_denoising = False; sc.cycles.samples = max(samples, 32)
if os.environ.get('NEUTRAL'):
    # neutral key for the L*a*b* test of the fur (criterion 4): grey world + neutral white key, Standard view
    sc.view_settings.view_transform = 'Standard'
    bg.inputs['Color'].default_value = (0.5, 0.5, 0.5, 1); bg.inputs['Strength'].default_value = 1.0
    for o_ in list(bpy.data.objects):
        if o_.type == 'LIGHT': o_.hide_render = True
        if o_.name == 'floor': o_.hide_render = True
    ld_ = bpy.data.lights.new('nk', 'AREA'); ld_.energy = 150; ld_.size = 1.5; ob_ = bpy.data.objects.new('nk', ld_); sc.collection.objects.link(ob_)
    ob_.location = key; ob_.rotation_euler = (Vector(T) - Vector(key)).to_track_quat('-Z', 'Y').to_euler()
if os.environ.get('NOHAIR'):
    for m in bpy.data.objects['Tento_body'].modifiers:
        if m.type == 'PARTICLE_SYSTEM': m.show_render = False
scale = float(os.environ.get('RS','1'))
res = (int(res[0]*scale), int(res[1]*scale))
vo.hide_render = bool(os.environ.get('NOHAZE')) or bool(os.environ.get('SIL')) or bool(os.environ.get('NEUTRAL'))
sc.render.resolution_x, sc.render.resolution_y = res; sc.render.resolution_percentage = 100
sc.render.filepath = outp; sc.render.image_settings.file_format = 'PNG'
t0 = time.time(); bpy.ops.render.render(write_still=True); print('render', view, round(time.time()-t0, 1), 's')
