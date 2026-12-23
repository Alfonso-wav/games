# T-630.6c11 a02: busca la colocacion de la barrena (roll, psi, XC) con YAX minimo y 0 cruces, MALLA ENTERA (L c10: nada de vertices diezmados al validar).
# blender -b --python a02_search.py -- <blend>     env: ROLLS=0,180 PSIS=120,150.. XCS=-12,-9.. DX=0 (desplazamiento x del deposito, mm)
import sys, os, time
sys.path.insert(0, "./art/source/3d/characters/_scripts/T-630.6c10")
from c10lib import *
a = sys.argv[sys.argv.index('--') + 1:]; bpy.ops.wm.open_mainfile(filepath=a[0])
rig = ob('TinyHuman_body.rig'); rig.data.pose_position = 'POSE'; bpy.context.view_layer.update()
env = lambda k, d: [float(x) for x in os.environ.get(k, d).split(',')]
ROLLS, PSIS, XCS, DXS = env('ROLLS', '0,180'), env('PSIS', '150,180,210'), env('XCS', '-12,-9,-6'), env('DX', '0')
HEIGHT = float(os.environ.get('TIPH', '13.5'))
meshes = [o for o in bpy.data.objects if ismesh(o)]
DR = [o for o in meshes if o.name.startswith('carburo_')]
OTH = [o for o in meshes if not o.name.startswith(('carburo_', 'c10_', 'c11_', 'equip_thread')) and o.name != 'hair_cards_full']
TANK = ('c7_gasogeno',)
SC = float(os.environ.get('SC', '0.9'))
def fl(z): return 1.0 if z <= 82 else (0.0 if z >= 95 else 0.5 * (1 + math.cos(math.pi * (z - 82) / 13)))
# arbol de la barrena en local de la raiz (se coloca con una matriz mundo = M)
root = ob('carburo_hand_drill'); inv = root.matrix_world.inverted()
LV = []; LT = []; LE = []
for o in DR:
    P, T = evm(o); b = len(LV); LV += [inv @ (p * MM) / MM for p in P]; LT += [(x + b, y + b, z + b) for x, y, z in T]
    oe = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = oe.to_mesh(); LE += [(e.vertices[0] + b, e.vertices[1] + b) for e in me.edges]; oe.to_mesh_clear()
print('[S] barrena', len(LV), 'verts', len(LT), 'tris', len(LE), 'aristas')
# otros: arbol, y aristas en la region
def others(dx):
    V = []; T = []; E = []
    for o in OTH:
        P, Tr = evm(o)
        if o.name.startswith(TANK): P = [Vector((6.0 + dx + SC * (p.x - 6.0), 7.83 + SC * (p.y - 7.83), p.z)) for p in P]
        elif o.name == 'c7_gasogeno_tubo': P = [p + Vector((dx + (SC - 1) * (9.0 - 6.0), (SC - 1) * (17.4 - 7.83), 0)) * fl(p.z) for p in P]
        b = len(V); V += P; T += [(x + b, y + b, z + b) for x, y, z in Tr]
        oe = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = oe.to_mesh(); E += [(e.vertices[0] + b, e.vertices[1] + b) for e in me.edges]; oe.to_mesh_clear()
    return V, T, E
hom = max(p.z for p in evm(ob('v4_hombrera'))[0])
def place(roll, psi, xc, yax, zc):
    R0 = Matrix(((1, 0, 0), (0, 0, 1), (0, -1, 0))); ps = math.radians(psi); lean = Vector((-math.cos(ps), math.sin(ps), 0))
    ax_ = Vector((0, 0, 1)).cross(lean).normalized(); R = Matrix.Rotation(math.radians(15), 3, ax_) @ R0 @ Matrix.Rotation(math.radians(roll), 3, 'Y')
    M = R.to_4x4(); M.translation = Vector((xc, yax, zc)) - R @ Vector((0, -24, 0)); return M
def test(M, TO, VO, EO, full=True, deci=1):
    W = [M @ v for v in LV]
    if not full:
        return min(TO.find_nearest(W[i])[3] for i in range(0, len(W), 6))
    dt = BVHTree.FromPolygons(W, LT); n = 0
    for i, j in LE:
        d = W[j] - W[i]; L = d.length
        if L < 1e-6: continue
        if TO.ray_cast(W[i] + d / L * 1e-4, d / L, L - 2e-4)[0] is not None: n += 1
    lo = Vector((min(p.x for p in W) - 1, min(p.y for p in W) - 1, min(p.z for p in W) - 1)); hi = Vector((max(p.x for p in W) + 1, max(p.y for p in W) + 1, max(p.z for p in W) + 1))
    for i, j in EO:
        p, q = VO[i], VO[j]
        if not (lo.x < p.x < hi.x and lo.y < p.y < hi.y and lo.z < p.z < hi.z and lo.x < q.x < hi.x and lo.y < q.y < hi.y and lo.z < q.z < hi.z): continue
        d = q - p; L = d.length
        if L < 1e-6: continue
        if dt.ray_cast(p + d / L * 1e-4, d / L, L - 2e-4)[0] is not None: n += 1
    cl = min(TO.find_nearest(w)[3] for w in W)
    return n, cl, W
res = []; t0 = time.time()
for dx in DXS:
    VO, TOt, EO = others(dx); TO = BVHTree.FromPolygons(VO, TOt)
    for roll in ROLLS:
        for psi in PSIS:
            # ZC para que la punta quede HEIGHT sobre la hombrera
            M0 = place(roll, psi, 0, 0, 0); tip = max((M0 @ v).z for v in LV); zc = hom + HEIGHT - tip
            for xc in XCS:
                found = None
                for yax in [x * 0.5 for x in range(60, 18, -1)]:      # 30 -> 9.5, baja hasta que falle
                    M = place(roll, psi, xc, yax, zc)
                    if test(M, TO, VO, EO, False) < 0.15: break
                    n, cl, W = test(M, TO, VO, EO)
                    if n > 0 or cl < 0.25: break
                    found = (yax, n, cl, W)
                if found:
                    yax, n, cl, W = found
                    res.append((yax, dx, roll, psi, xc, zc, cl, min(w.x for w in W), max(w.x for w in W), max(w.y for w in W)))
    print('[S] dx', dx, 'tiempo', round(time.time() - t0))
res.sort()
res = [r for r in res if r[7] >= -20.3 and r[9] <= float(os.environ.get("YMAX", "30"))]
for r in res[:40]: print('[R] yax %.1f dx %.1f roll %d psi %d xc %.1f zc %.2f clear %.2f xmin %.2f xmax %.2f ymax %.2f' % r)
print('[R] total validos', len(res))
