# quick shape preview: blender -b file --python this -- <out_prefix>  (clay, ortho, front/side/back, no hair)
import bpy, sys, math, bmesh
from mathutils import Vector
pre = sys.argv[sys.argv.index('--')+1]
sc = bpy.context.scene; sc.render.engine = 'BLENDER_EEVEE' if False else 'CYCLES'
pr = bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type = 'OPTIX'; pr.get_devices()
for d in pr.devices: d.use = (d.type == 'OPTIX')
sc.cycles.device = 'GPU'; sc.cycles.samples = 16; sc.cycles.use_denoising = True
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
w.node_tree.nodes['Background'].inputs['Color'].default_value = (0.5, 0.5, 0.52, 1); w.node_tree.nodes['Background'].inputs['Strength'].default_value = 1.0
for ob in bpy.data.objects:
    if ob.type == 'MESH':
        for m in ob.modifiers:
            if m.type == 'PARTICLE_SYSTEM': m.show_render = False
sun = bpy.data.lights.new('s', 'SUN'); sun.energy = 3.0; so = bpy.data.objects.new('s', sun); sc.collection.objects.link(so); so.rotation_euler = (math.radians(55), 0, math.radians(35))
cd = bpy.data.cameras.new('c'); cd.type = 'ORTHO'; cd.ortho_scale = 2.0
co = bpy.data.objects.new('c', cd); sc.collection.objects.link(co); sc.camera = co
sc.render.resolution_x, sc.render.resolution_y = 560, 560
for name, loc in (('front', (0, -4, 0.72)), ('side', (4, 0, 0.72)), ('q34', (2.8, -2.8, 1.3))):
    co.location = loc; co.rotation_euler = (Vector((0, 0, 0.72)) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = pre + '_' + name + '.png'; bpy.ops.render.render(write_still=True)
