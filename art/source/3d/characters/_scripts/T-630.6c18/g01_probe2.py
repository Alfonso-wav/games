# T-630.6c18 g01: por que el radio de dedo sale 4 mm. Solo lectura.
import sys, bpy
sys.path.insert(0, "./art/source/3d/characters/_scripts/T-630.6c18")
from g18lib import *
a = sys.argv[sys.argv.index('--') + 1:]; bpy.ops.wm.open_mainfile(filepath=a[0])
rig = bpy.data.objects['TinyHuman_body.rig']; gl = bpy.data.objects['c17_guantes']; sk = Skin(rig); W = vweights(gl); P = sk.posed(gl, W)
print('[S] rig scale', tuple(rig.scale), 'mw scale', tuple(rig.matrix_world.to_scale()), 'glove mw', tuple(gl.matrix_world.to_scale()))
for f in ('index', 'middle'):
    ch = chain(rig, f, 'l'); print('[C]', f, [(tuple(round(x * 1000, 2) for x in h), tuple(round(x * 1000, 2) for x in t)) for h, t in ch])
    idx = [i for i in range(len(P)) if sum(x for k, x in W[i].items() if k.startswith(f + '_') and k.endswith('_l')) > .5]
    xs = [P[i] for i in idx]; print('[V]', f, 'n', len(idx), 'min', [round(min(p[k] for p in xs) * 1000, 2) for k in range(3)], 'max', [round(max(p[k] for p in xs) * 1000, 2) for k in range(3)])
    ds = sorted(min(seg_dist(P[i], a_, b_)[0].length for a_, b_ in ch) * 1000 for i in idx); print('[D]', f, [round(ds[int(len(ds) * q)], 2) for q in (0, .1, .25, .5, .75, .9, .99)])
print('[PB]', [(b.name, round(b.length * 1000, 2)) for b in rig.pose.bones if b.name.endswith('_l') and 'index' in b.name])
