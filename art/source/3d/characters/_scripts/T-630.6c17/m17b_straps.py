# T-630.6c17 m17b: contactos de las correas (c14_straps), vertices del cuerpo que asoman del guante, y y-extension total (solo lectura)
import sys, math
sys.path.insert(0, "./art/source/3d/characters/_scripts/T-630.6c10")
from c10lib import *
a = sys.argv[sys.argv.index('--') + 1:]; bpy.ops.wm.open_mainfile(filepath=a[0])
rig = ob('TinyHuman_body.rig'); rig.data.pose_position = 'POSE'; bpy.context.view_layer.update()
S = evm(ob('c14_straps'))[0]
for n in ('c14_frame', 'c14_pad', 'c14_clamp', 'c14_quiver', 'c7_gasogeno_correas', 'c7_gasogeno', 'v4_hombrera', 'v4_coraza', 'v4_yugo', 'TinyHuman_body', 'v4_mangas'):
    if n not in bpy.data.objects: continue
    T = tree_of([ob(n)])[0]; d = sorted(T.find_nearest(p)[3] for p in S); print('[ST] straps a %-20s min %.3f  verts<0.3mm: %d' % (n, d[0], sum(1 for x in d if x < .3)))
# vertices de las correas lejos de todo
SUP = [o for o in bpy.data.objects if ismesh(o) and o.name not in ('c14_straps',) and not o.name.startswith(('hair', 'beard', 'brow'))]
T = tree_of(SUP)[0]; far = [(round(T.find_nearest(p)[3], 2), tuple(round(x, 1) for x in p)) for p in S]; far.sort(reverse=True); print('[ST] mas aisladas (a cualquier pieza):', far[:6], ' verts a >0.3 mm de cualquier pieza:', sum(1 for f in far if f[0] > .3))
if 'c17_guantes' in bpy.data.objects:
    body = ob('TinyHuman_body'); Tg = tree_of([ob('c17_guantes')])[0]; P = evm(body)[0]; out = []
    for p in P:
        h = Tg.find_nearest(p)
        if h[0] is not None and h[3] < 1.6 and (p - h[0]).dot(h[1]) > .01: out.append(p)
    print('[G] verts cuerpo fuera del guante', len(out), 'x', round(min(p.x for p in out), 1), round(max(p.x for p in out), 1), 'z', round(min(p.z for p in out), 1), round(max(p.z for p in out), 1))
    # rayo: del centro del antebrazo hacia fuera hasta el guante; hay piel por delante del guante?
Pall = [p for o in bpy.data.objects if ismesh(o) and not o.name.startswith(('hair', 'beard', 'brow')) for p in evm(o)[0]]
print('[Y] y total del personaje (pose) min', round(min(p.y for p in Pall), 2), 'max', round(max(p.y for p in Pall), 2), 'fondo total', round(max(p.y for p in Pall) - min(p.y for p in Pall), 2))
Pm = [p for o in bpy.data.objects if ismesh(o) and o.name.startswith(('c14_', 'c7_gasogeno')) for p in evm(o)[0]]
Pb = [p for p in evm(ob('TinyHuman_body'))[0] if 50 < p.z < 82]
print('[Y] fondo de mochila: y max mochila', round(max(p.y for p in Pm), 2), ' menos y min del bastidor', round(min(p.y for p in evm(ob('c14_pad'))[0]), 2), '->', round(max(p.y for p in Pm) - min(p.y for p in evm(ob('c14_pad'))[0]), 2))
