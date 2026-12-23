import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from rlib import *
argv = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.open_mainfile(filepath=argv[0]); setup_render(32, 560, 560); stage_studio(0.5, True); cam = make_cam()
tg = Vector((float(argv[2]), float(argv[3]), float(argv[4])))
for nm, dv in (('a', (0.6, -1, 0.35)), ('b', (-0.8, -0.4, 0.5))):
    d = Vector(dv).normalized(); shoot(cam, f"/tmp/{argv[1]}_{nm}.png", tg + d * 0.07, tg, 85)
