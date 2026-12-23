# T-630.6c14 a02: compara colocaciones de la barrena (solo lectura). Para cada giro, inclinacion y x busca el menor y del eje sin cruces
# con ropa, cuerpo, casco y deposito (malla entera, BVH overlap) y da fondo, hueco a rellenar, ancho y punta.
import sys, math, itertools
sys.path.insert(0, "./art/source/3d/characters/_scripts/T-630.6c10")
from c10lib import *
bpy.ops.wm.open_mainfile(filepath=CHD + '/tiny_human_v4_carburo.blend')
ob('TinyHuman_body.rig').data.pose_position = 'POSE'; bpy.context.view_layer.update()
M = [o for o in bpy.data.objects if ismesh(o)]; S0 = ob('barrena_socket').matrix_world.inverted()
DR = [o for o in M if o.name.startswith('carburo_')]; LP = []; LT = []
for o in DR:
    P, T = evm(o); b = len(LP); LP += [S0 @ (p * MM) / MM for p in P]; LT += [tuple(i + b for i in t) for t in T]
print('[A] tris barrena', len(LT), 'escala socket', [round(v, 3) for v in ob('barrena_socket').matrix_world.to_scale()])
NO = ('carburo_', 'c13_', 'c7_gasogeno', 'hair', 'beard', 'brow', 'stage')
OBS = [o for o in M if not o.name.startswith(NO)] + [ob('c7_gasogeno_correas')]
OT = tree_of(OBS)[0]
BK = tree_of([o for o in M if o.name.startswith(('v4_coraza', 'v4_cinturon', 'v4_diagonal', 'v4_rodete', 'v4_yugo', 'TinyHuman_body'))])[0]
TK = [o for o in M if o.name.startswith('c7_gasogeno') and not o.name.endswith(('tubo', 'correas'))]
TP = []; TT = []
for o in TK:
    P, T = evm(o); b = len(TP); TP += P; TT += [tuple(i + b for i in t) for t in T]
TANK = {dx: BVHTree.FromPolygons([p + Vector((dx, 0, 0)) for p in TP], TT) for dx in (0, 1, 1.9)}
R0 = Matrix(((1, 0, 0), (0, 0, 1), (0, -1, 0)))
def rot(roll, psi, tilt):
    ps = math.radians(psi); lean = Vector((-math.cos(ps), math.sin(ps), 0)); ax = Vector((0, 0, 1)).cross(lean).normalized()
    return Matrix.Rotation(math.radians(tilt), 3, ax) @ R0 @ Matrix.Rotation(math.radians(roll), 3, 'Y')
def backy(x, z):
    h = BK.ray_cast(Vector((x, 40, z)), Vector((0, -1, 0)), 80); return h[0].y if h[0] else 0
res = {}
for roll in (180, 0, 15, -15, -30, 30, 90, -90, 60, -60):
    for psi, tilt in ((-20, 15), (-20, 10), (-40, 12), (0, 8)):
        RR = rot(roll, psi, tilt); Q = [RR @ (p + Vector((0, 24, 0))) for p in LP]
        zc = 98.6 - max(q.z for q in Q); xmn = min(q.x for q in Q); xmx = max(q.x for q in Q)
        for xc in (-12, -11, -10, -9, -8, -7):
            if xmn + xc < -20.3: continue
            hits = {}
            y = 26.0; best = {}
            alive = set(TANK)
            while y > 9 and alive:
                T = BVHTree.FromPolygons([q + Vector((xc, y, zc)) for q in Q], LT)
                if T.overlap(OT): break
                for dx in list(alive):
                    if T.overlap(TANK[dx]): alive.discard(dx)
                    else: best[dx] = y
                y -= 0.5
            for dx, yb in best.items():
                W = [q + Vector((xc, yb, zc)) for q in Q]
                ym = max(p.y for p in W); g = []
                for z in range(50, 81, 2):
                    s = [p for p in W if abs(p.z - z) < 1.2]
                    if s: m = min(s, key=lambda p: p.y); g.append(m.y - backy(0 if abs(m.x) < 5 else m.x, z))
                res.setdefault(roll, []).append((ym + 10.5, sum(g) / len(g), xc, yb, zc, psi, tilt, dx, min(p.x for p in W), max(p.x for p in W)))
for roll, L in res.items():
    L.sort(key=lambda r: r[0] + 0.5 * r[1])
    for r in L[:4]: print('[A] roll %4d fondo %.1f hueco medio %.1f xc %.0f yax %.1f zc %.1f psi %d tilt %d tanque dx %.1f barrena x %.1f..%.1f' % ((roll,) + r))
