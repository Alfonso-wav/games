# T-630.6c14 a03: radios de la barrena en las zonas de abrazadera y alambres del guardamonte (solo lectura)
import sys, math
sys.path.insert(0, "./art/source/3d/characters/_scripts/T-630.6c10")
from c10lib import *
bpy.ops.wm.open_mainfile(filepath=sys.argv[sys.argv.index('--') + 1]); ob('TinyHuman_body.rig').data.pose_position = 'POSE'; bpy.context.view_layer.update()
S = ob('barrena_socket').matrix_world.inverted(); D = [o for o in bpy.data.objects if ismesh(o) and o.name.startswith('carburo_')]
def cuts(o, y):
    P, T = evm(o); P = [S @ (p * MM) / MM for p in P]; R = []
    for t in T:
        q = [P[i] for i in t]
        for a, b in ((0, 1), (1, 2), (2, 0)):
            a, b = q[a], q[b]
            if (a.y - y) * (b.y - y) < 0: R.append(a.lerp(b, (y - a.y) / (b.y - a.y)))
    return R
for y in (-24.2, -23.6, -23.4, -23.2, -23, -22.8, -22.6, -22.4, -22.2, -4.2, -3.6, -3.4, -3.2, -3, -2.6, -2.2, -1.8, -1.4, -1, 0, 2, 4):
    for o in D:
        R = cuts(o, y)
        if R: rr = [math.hypot(p.x, p.z) for p in R]; far = [p for p in R if math.hypot(p.x, p.z) > 3.6]; print('[Y] %.1f %-32s r %.2f..%.2f x %.1f..%.1f z %.1f..%.1f' % (y, o.name, min(rr), max(rr), min(p.x for p in R), max(p.x for p in R), min(p.z for p in R), max(p.z for p in R)))
print('[H] alambres con z local < -3.6')
for y in range(-20, 2, 1):
    s = []
    for o in D:
        R = [p for p in cuts(o, y + .01) if p.z < -3.6]
        if R: s.append('%s x %s z %.1f..%.1f' % (o.name[8:], sorted(set(round(p.x * 2) / 2 for p in R)), min(p.z for p in R), max(p.z for p in R)))
    print('[H] y', y, ' | '.join(s))
