# T-630.6c1 d00: diagnostico de los siete defectos. blender -b --python d00_diag.py -- <fichero.blend> <prefijo>
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from rlib import *
a = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.open_mainfile(filepath=a[0])
PX = a[1]
sc = bpy.context.scene
rig = bpy.data.objects['TinyHuman_body.rig']
bp = lambda n, t=False: (rig.matrix_world @ (rig.pose.bones[n].tail if t else rig.pose.bones[n].head))
for o in bpy.data.objects:
    if o.type == 'MESH' and 'hombrera' in o.name: pass
setup_render(64, 500, 500); stage_studio(1.0, True); cam = make_cam()
def look(name, tgt, d, dist, lens):
    shoot(cam, PX + name + ".png", Vector(tgt) + Vector(d).normalized() * dist, tgt, lens)
look('boot', (0.0, -0.002, 0.006), (1, -0.9, 0.35), 0.075, 85)
look('belt', (0.0, -0.01, 0.0485), (0.1, -1, 0.12), 0.075, 85)
look('neckL', (0.0005, -0.0008, 0.0855), (1, -0.5, 0.1), 0.05, 85)
look('neckF', (0.0005, -0.0008, 0.0855), (0.0, -1, 0.15), 0.05, 85)
look('knee', tuple(bp('calf_l')), (0.4, -1, 0.1), 0.06, 85)
look('shoulder', tuple(bp('upperarm_r')), (-1, -0.5, 0.4), 0.06, 85)
look('torso', (0, 0, 0.065), (0.5, -1, 0.15), 0.11, 85)
print("[D] listo")
