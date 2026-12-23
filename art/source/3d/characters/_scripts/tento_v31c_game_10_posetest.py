# pose test of the rig: blender -b tento_v31_game_rig.blend --python this -- out_prefix
import bpy, sys, math
from mathutils import Vector, Euler
pre = sys.argv[sys.argv.index('--') + 1]
sc = bpy.context.scene; sc.render.engine = 'BLENDER_WORKBENCH'
rig = bpy.data.objects['Tento_rig']; lo = bpy.data.objects['Tento_game']
for ob in bpy.data.objects:
    if ob.name.startswith('Tento_high'): ob.hide_render = True
for m in lo.modifiers:
    if m.type == 'PARTICLE_SYSTEM': m.show_viewport = False; m.show_render = False
sh = sc.display.shading; sh.light = 'STUDIO'; sh.color_type = 'SINGLE'; sh.single_color = (0.62, 0.6, 0.6)
sc.view_settings.view_transform = 'Standard'; w = bpy.data.worlds.new('w'); sc.world = w; w.color = (0.92, 0.92, 0.95)
cd = bpy.data.cameras.new('c'); cd.type = 'ORTHO'; cd.ortho_scale = 2.0; co = bpy.data.objects.new('c', cd); sc.collection.objects.link(co); sc.camera = co
sc.render.resolution_x, sc.render.resolution_y = 900, 1100
POSE = {'LeftLowerArm': (-40, 0, 0), 'LeftUpperArm': (0, 0, 20), 'RightUpperArm': (-25, 0, 0), 'LeftUpperLeg': (-20, 0, 0), 'LeftLowerLeg': (30, 0, 0), 'RightUpperLeg': (25, 0, 0), 'Head': (0, 0, 25), 'Spine': (0, 0, 10), 'LeftToes': (25, 0, 0), 'snout': (15, 0, 0)}
def render(tag):
    for name, loc, tgt in (('front', (0, -4, 0.68), (0, 0, 0.68)), ('q34', (2.8, -2.8, 1.1), (0, 0, 0.68))):
        co.location = loc; co.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
        sc.render.filepath = '%s_%s_%s.png' % (pre, tag, name); bpy.ops.render.render(write_still=True)
render('rest')
for n, e in POSE.items(): rig.pose.bones[n].rotation_mode = 'XYZ'; rig.pose.bones[n].rotation_euler = Euler([math.radians(a) for a in e])
bpy.context.view_layer.update(); render('pose')
