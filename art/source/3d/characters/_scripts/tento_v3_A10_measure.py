# analytic measures from geo constants: blender -b --python this
import math, numpy as np
from mathutils import Vector
D = r'.\art\source\3d\characters\_scripts'
exec(open(D + r'\tento_v3_A10_geo.py', encoding='utf-8').read())
def torso_ratio(p):
    z = p[2]; zs = [t[0] for t in TORSO]
    cx = np.interp(z, zs, [t[1] for t in TORSO]); cy = np.interp(z, zs, [t[2] for t in TORSO]); rx = np.interp(z, zs, [t[3] for t in TORSO]); ry = np.interp(z, zs, [t[4] for t in TORSO])
    return (abs((p[0]-cx)/rx)**2.3 + abs((p[1]-cy)/ry)**2.3)
for s, (c, yd, zn) in SPD.items():
    c = Vector(c); y = Vector(yd).normalized(); tip = c + y*(PLATE[1] + 0.06)
    pts = [Vector(p) for p in ARM_PTS[s]] + [c - y*0.045, c, tip]
    path = []
    for a, b in zip(pts[:-1], pts[1:]):
        for k in range(100): path.append(a.lerp(b, k/100))
    path.append(tip)
    ex = next(i for i, p in enumerate(path) if torso_ratio(p) > 1.0)
    L = sum((path[i+1]-path[i]).length for i in range(ex, len(path)-1))
    print('MEAS arm', 'L' if s == 1 else 'R', 'visible torso-edge -> claw tip = %.3f m' % L, '| claw tip z %.3f, pala z %.2f-%.2f' % (tip.z, c.z-0.1, c.z+0.1), '| chin z ~0.96 (head bottom at y=-0.30)')
print('MEAS sections: shoulder width (z0.94) = %.3f, belly (z0.62..0.78) = %.3f-%.3f, head nape width = %.3f (%.0f%% of shoulders)' % (2*0.325, 2*0.275, 2*0.305, 2*HEAD_R[0]*HEAD_SX, 100*2*HEAD_R[0]*HEAD_SX/0.65))
print('MEAS foot: len %.3f (ankle to toe tip + claw 0.02), width %.3f, height 0.052' % ((toe_tips(-1)[2][1]-Vector(ANK_R)).length+0.02, 2*0.056))
print('MEAS snout length from y=-0.48 to -0.80 = 0.32; snout slope deg = %.1f' % math.degrees(math.atan2(HEAD_PTS[3][2]-HEAD_PTS[5][2], 0.32)))
