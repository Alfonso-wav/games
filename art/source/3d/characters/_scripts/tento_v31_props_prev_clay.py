# Workbench clay preview of the low props over the game body (reads the rig file, does not touch it).
# blender -b <file with Tento_* low objects> --python this -- <out_prefix> [views csv]
import bpy, sys, math
from mathutils import Vector
a = sys.argv[sys.argv.index('--') + 1:]; pre = a[0]; views = a[1].split(',') if len(a) > 1 else ['front', 'q34', 'back', 'head', 'leg']
RIG = './art/source/3d/characters/tento_v31_game_rig.blend'
sc = bpy.context.scene; sc.render.engine = 'BLENDER_WORKBENCH'
if 'Tento_game' not in bpy.data.objects:
    with bpy.data.libraries.load(RIG, link=False) as (src, dst): dst.objects = ['Tento_game', 'Tento_toes']
    for o in dst.objects:
        sc.collection.objects.link(o); o.parent = None
        for m in list(o.modifiers): o.modifiers.remove(m)
body = [bpy.data.objects[n] for n in ('Tento_game', 'Tento_toes')]
cols = {'Tento_harness': (0.35, 0.25, 0.15), 'Tento_tag': (0.8, 0.7, 0.3), 'Tento_splint': (0.2, 0.5, 0.8), 'Tento_stick': (0.7, 0.2, 0.1), 'Tento_quiver': (0.2, 0.7, 0.3),
        'Tento_flags': (0.9, 0.1, 0.5), 'Tento_claws_hand': (1, 1, 0.6), 'Tento_claws_foot': (1, 0.8, 0.2), 'Tento_eyes': (0, 0, 0), 'Tento_lids': (0.9, 0.4, 0.4)}
for o in bpy.data.objects:
    if o.name in cols: o.color = cols[o.name] + (1,); o.hide_render = False
    elif o in body: o.color = (0.62, 0.62, 0.64, 1)
    elif o.type == 'MESH': o.hide_render = True; o.hide_viewport = True
sh = sc.display.shading; sh.light = 'STUDIO'; sh.color_type = 'OBJECT'; sh.show_cavity = True; sh.cavity_type = 'WORLD'
sc.view_settings.view_transform = 'Standard'; w = bpy.data.worlds.new('w'); sc.world = w; w.color = (0.92, 0.92, 0.94)
cd = bpy.data.cameras.new('c'); cd.type = 'ORTHO'; co = bpy.data.objects.new('c', cd); sc.collection.objects.link(co); sc.camera = co
sc.render.resolution_x, sc.render.resolution_y = 900, 1100
V = {'front': ((0, -4, 0.68), (0, 0, 0.68), 1.9), 'q34': ((2.8, -2.8, 1.1), (0, 0, 0.68), 1.9), 'back': ((-2.0, 3.4, 1.0), (0, 0.1, 0.68), 1.9), 'side': ((4, 0, 0.68), (0, 0, 0.68), 1.9),
     'head': ((0.9, -2.6, 1.12), (0, -0.35, 1.1), 0.5), 'leg': ((3.0, -1.5, 0.3), (0.2, 0.15, 0.3), 0.7), 'stick': ((-1.6, -3, 0.4), (-0.45, -0.2, 0.35), 1.0)}
for name in views:
    loc, tgt, s = V[name]; co.location = loc; cd.ortho_scale = s
    d = Vector(tgt) - Vector(loc); co.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = '%s_%s.png' % (pre, name); bpy.ops.render.render(write_still=True)
print('PREV done')
