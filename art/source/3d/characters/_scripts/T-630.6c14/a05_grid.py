# T-630.6c14 a05: mapa de ocupacion en el plano del bastidor (y 9.2..10.5) y eje del tubo de gas (solo lectura)
import sys, math
sys.path.insert(0, "./art/source/3d/characters/_scripts/T-630.6c10")
from c10lib import *
bpy.ops.wm.open_mainfile(filepath=sys.argv[sys.argv.index('--') + 1]); ob('TinyHuman_body.rig').data.pose_position = 'POSE'; bpy.context.view_layer.update()
MS = ob('barrena_socket').matrix_world; M = [o for o in bpy.data.objects if ismesh(o)]
D = [o for o in M if o.name.startswith('carburo_')]; T = tree_of(D)[0]
C = tree_of([o for o in M if not o.name.startswith(('carburo_', 'c7_gasogeno', 'c14_', 'hair', 'beard', 'brow', 'stage'))])[0]
print('[G] x de -20 a 4 cada 0.5; # barrena entre y 9.2 y 10.5, r ropa por encima de 9.2')
for z in range(82, 38, -1):
    s = ''
    for k in range(49):
        x = -20 + k * .5; h = T.ray_cast(Vector((x, 9.2, z)), Vector((0, 1, 0)), 1.3)[0]; r = C.ray_cast(Vector((x, 40, z)), Vector((0, -1, 0)), 30.8)[0]
        s += 'r' if r is not None else ('#' if h is not None else '.')
    print('[G] %3d %s' % (z, s))
for yy in (-22.95, -5, -2.75, -1, 0, 2, 5.2, 7):
    for zz in (0, -4, -8): print('[W] local y %.2f z %.0f -> (%.1f, %.1f, %.1f)' % (yy, zz, *(MS @ (Vector((0, yy, zz)) * MM) / MM)))
P, TT = evm(ob('c7_gasogeno_tubo')); n = len(P)
import collections
adj = collections.defaultdict(set)
for t in TT:
    for i in t: adj[i] |= set(t)
seen = set(); isl = []
for i in range(n):
    if i in seen: continue
    st = [i]; c = []; seen.add(i)
    while st:
        v = st.pop(); c.append(v)
        for w in adj[v]:
            if w not in seen: seen.add(w); st.append(w)
    isl.append(sorted(c))
for c in isl:
    print('[T] isla', len(c), 'v')
    for k in range(0, len(c) - 7, 24): q = sum((P[i] for i in c[k:k + 8]), Vector()) / 8; print('[T]   %d (%.1f, %.1f, %.1f) r %.2f' % (k, *q, max((P[i] - q).length for i in c[k:k + 8])))
