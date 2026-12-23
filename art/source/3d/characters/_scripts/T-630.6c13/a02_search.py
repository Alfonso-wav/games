# T-630.6c13 a02: con el deposito YA colocado (sin soportes c11), busca cuanto se puede acercar la barrena a la espalda. MALLA ENTERA, aristas en los dos sentidos.
# blender -b --python a02_search.py -- <blend>     env: ROLLS PSIS XCS (listas), TIPH, CL (holgura minima), STEP
import sys, os, time
sys.path.insert(0, "./art/source/3d/characters/_scripts/T-630.6c10")
from c10lib import *
a = sys.argv[sys.argv.index('--') + 1:]; bpy.ops.wm.open_mainfile(filepath=a[0])
rig = ob('TinyHuman_body.rig'); rig.data.pose_position = 'POSE'; bpy.context.view_layer.update()
env = lambda k, d: [float(x) for x in os.environ.get(k, d).split(',')]
ROLLS, PSIS, XCS = env('ROLLS', '180'), env('PSIS', '20'), env('XCS', '-8')
HEIGHT = float(os.environ.get('TIPH', '13.5')); CL = float(os.environ.get('CL', '0.3')); STEP = float(os.environ.get('STEP', '0.25'))
meshes = [o for o in bpy.data.objects if ismesh(o)]
DR = [o for o in meshes if o.name.startswith('carburo_')]
OTH = [o for o in meshes if not o.name.startswith(('carburo_', 'c10_', 'c11_', 'c13_clamp', 'c13_rest', 'equip_thread')) and o.name != 'hair_cards_full']
root = ob('carburo_hand_drill'); inv = root.matrix_world.inverted()
LV = []; LT = []; LE = []
for o in DR:
    P, T = evm(o); b = len(LV); LV += [inv @ (p * MM) / MM for p in P]; LT += [(x + b, y + b, z + b) for x, y, z in T]
    oe = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = oe.to_mesh(); LE += [(e.vertices[0] + b, e.vertices[1] + b) for e in me.edges]; oe.to_mesh_clear()
VO = []; TOt = []; EO = []
for o in OTH:
    P, Tr = evm(o); b = len(VO); VO += P; TOt += [(x + b, y + b, z + b) for x, y, z in Tr]
    oe = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = oe.to_mesh(); EO += [(e.vertices[0] + b, e.vertices[1] + b) for e in me.edges]; oe.to_mesh_clear()
TO = BVHTree.FromPolygons(VO, TOt)
hom = max(p.z for p in evm(ob('v4_hombrera'))[0])
def place(roll, psi, xc, yax, zc):
    R0 = Matrix(((1, 0, 0), (0, 0, 1), (0, -1, 0))); ps = math.radians(psi); lean = Vector((-math.cos(ps), math.sin(ps), 0))
    ax_ = Vector((0, 0, 1)).cross(lean).normalized(); R = Matrix.Rotation(math.radians(15), 3, ax_) @ R0 @ Matrix.Rotation(math.radians(roll), 3, 'Y')
    M = R.to_4x4(); M.translation = Vector((xc, yax, zc)) - R @ Vector((0, -24, 0)); return M
def test(M):
    W = [M @ v for v in LV]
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
for roll in ROLLS:
    for psi in PSIS:
        M0 = place(roll, psi, 0, 0, 0); tip = max((M0 @ v).z for v in LV); zc = hom + HEIGHT - tip
        for xc in XCS:
            found = None
            for k in range(0, 60):
                yax = 22.5 - k * STEP
                M = place(roll, psi, xc, yax, zc)
                if min(TO.find_nearest(M @ LV[i])[3] for i in range(0, len(LV), 6)) < 0.1: break
                n, cl, W = test(M)
                if os.environ.get('DBG') and k < 2: print('[D]', roll, psi, xc, yax, 'n', n, 'cl', round(cl, 2), 'zc', round(zc, 2))
                if n > 0 or cl < CL: break
                found = (yax, n, cl, W)
            if found:
                yax, n, cl, W = found
                res.append((yax, roll, psi, xc, zc, cl, min(w.x for w in W), max(w.x for w in W), max(w.y for w in W)))
    print('[S] roll', roll, 'tiempo', round(time.time() - t0))
res.sort(); res = [r for r in res if r[6] >= -20.3]
for r in res[:30]: print('[R] yax %.2f roll %d psi %d xc %.1f zc %.2f clear %.2f xmin %.2f xmax %.2f ymax %.2f' % r)
print('[R] total validos', len(res))
