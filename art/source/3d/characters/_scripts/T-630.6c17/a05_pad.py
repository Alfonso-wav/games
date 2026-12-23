# T-630.6c17 a05: forma del respaldo c14_pad y de las piezas del bastidor (solo lectura)
import sys, collections
sys.path.insert(0, "./art/source/3d/characters/_scripts/T-630.6c10")
from c10lib import *
import bmesh
a = sys.argv[sys.argv.index('--') + 1:]; bpy.ops.wm.open_mainfile(filepath=a[0])
for n in ('c14_pad', 'c14_frame'):
    o = ob(n); me = o.data; print('[%s] verts %d faces %d' % (n, len(me.vertices), len(me.polygons)), 'matrix identity', o.matrix_world == Matrix.Identity(4))
    bm = bmesh.new(); bm.from_mesh(me); bm.edges.ensure_lookup_table()
    print(' ang hist', collections.Counter(round(__import__('math').degrees(e.calc_face_angle(0))/15)*15 for e in bm.edges if len(e.link_faces) == 2), 'len mm min/max', round(min(e.calc_length() for e in bm.edges)/MM, 3), round(max(e.calc_length() for e in bm.edges)/MM, 3))
    if n == 'c14_pad':
        for v in me.vertices[:24]: print('  ', tuple(round(c / MM, 2) for c in v.co))
