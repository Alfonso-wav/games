# T-630.6b b11: render rapido de vistas de una variante. Uso: blender -b --python b11_render.py -- <blend> <prefijo> <vistas separadas por coma> [res]
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rlib import *
argv = sys.argv[sys.argv.index('--') + 1:]
blend, pre, views = argv[0], argv[1], argv[2].split(',')
res = int(argv[3]) if len(argv) > 3 else 520
bpy.ops.wm.open_mainfile(filepath=blend)
setup_render(32, res, int(res * 1.25))
stage_studio(0.5, True)
cam = make_cam()
for v in views:
    d, t, lens, dist = VIEWS[v]
    dv = Vector(d).normalized()
    shoot(cam, f"/tmp/{pre}_{v}.png", Vector(t) + dv * dist, t, lens)
