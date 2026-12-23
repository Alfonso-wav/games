# T-630.6b2: render rapido de vistas arbitrarias.
# Uso: blender -b --python rview.py -- <blend> <prefijo> <res> <vista> [<vista>...]
# vista = nombre:tx,ty,tz(mm):dx,dy,dz:dist(mm):lente   (target en mm, direccion hacia la camara)
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__))))
from rlib import *
argv = sys.argv[sys.argv.index('--') + 1:]
blend, pre, res = argv[0], argv[1], int(argv[2])
bpy.ops.wm.open_mainfile(filepath=blend)
setup_render(32, res, res)
stage_studio(0.5, True)
cam = make_cam()
for spec in argv[3:]:
    nm, t, d, dist, lens = spec.split(':')
    t = Vector([float(x) for x in t.split(',')]) * MM
    d = Vector([float(x) for x in d.split(',')]).normalized()
    shoot(cam, f"C:/tmp/{pre}_{nm}.png", t + d * float(dist) * MM, t, float(lens))
