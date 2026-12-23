# T-630.6c1 d33: primer plano de la puntera. blender -b --python d33_toe.py -- <salida.png> [wire]
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from rlib import *
a = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.open_mainfile(filepath="./art/source/3d/characters/tiny_human_v4_common.blend")
setup_render(64, 700, 520); stage_studio(0.7, True); cam = make_cam()
tgt = Vector((0.010, -0.011, 0.0035))
shoot(cam, a[0], tgt + Vector((0.2, -1, 0.5)).normalized() * 0.035, tgt, 85)
