# quick workbench preview: blender -b file --python tento_v3_prev.py -- out_prefix
import bpy, sys, math
from mathutils import Vector
out = sys.argv[sys.argv.index('--')+1]
sc = bpy.context.scene
sc.render.engine = 'BLENDER_WORKBENCH'
sc.display.shading.light='STUDIO'; sc.display.shading.color_type='OBJECT'
sc.render.resolution_x = 700; sc.render.resolution_y = 700
cam = bpy.data.objects.new('pc', bpy.data.cameras.new('pc')); sc.collection.objects.link(cam); sc.camera = cam
cam.data.lens = 50
views = {'front': (0,-4,0.65), 'side': (4,0,0.65), 'q': (3,-3,1.5), 'back': (0,4,0.65)}
for k,pos in views.items():
    cam.location = pos
    d = Vector((0,-0.05,0.62)) - cam.location
    cam.rotation_euler = d.to_track_quat('-Z','Y').to_euler()
    sc.render.filepath = f'{out}_{k}.png'
    bpy.ops.render.render(write_still=True)
