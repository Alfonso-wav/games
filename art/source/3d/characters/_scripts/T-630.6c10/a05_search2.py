# T-630.6c10 a05: busqueda de colocacion guardada con rodadura y direccion de inclinacion libres (solo memoria).
import sys
sys.path.insert(0, "./art/source/3d/characters/_scripts/T-630.6c10")
from c10lib import *
a = sys.argv[sys.argv.index('--') + 1:]; bpy.ops.wm.open_mainfile(filepath=a[0])
rig = ob('TinyHuman_body.rig'); rig.data.pose_position = 'POSE'; bpy.context.view_layer.update()
CL = lambda n: n.startswith(('v4_', 'outfit')) or n in ('TinyHuman_body', 'hair_cards', 'beard_strands', 'brow_strands')
meshes = [o for o in bpy.data.objects if ismesh(o)]
GR = {'cuerpo': [o for o in meshes if CL(o.name)], 'deposito': [o for o in meshes if o.name.startswith('c7_gasogeno')],
      'cartuchos': [o for o in meshes if o.name.startswith('c7_cartuchos')], 'casco': [o for o in meshes if o.name.startswith(('c7_casco', 'c7_lampara', 'c7_banda', 'c7_barbuquejo'))]}
TR = {k: tree_of(v)[0] for k, v in GR.items()}
root, parts = load_drill()
ob('carburo_drill_crank_arm2').animation_data.action = bpy.data.actions['drill_stored']; bpy.context.view_layer.update()
inv = root.matrix_world.inverted(); LV = []
for o in [o for o in parts if o.type == 'MESH']:
    P, T = evm(o); LV += [inv @ (p * MM) for p in P]
LV = LV[::2]
TIP = float(sys.argv[-1]) if False else 99.0
def mat_for(roll, psi, xc, yax, zc):
    # base: roll alrededor del eje local y, luego el eje espiral (-y local) -> +Z; despues inclinacion 15 grados hacia la direccion psi (0 = -x fuera, 90 = +y atras)
    R0 = Matrix(((1, 0, 0), (0, 0, 1), (0, -1, 0)))      # ly -> -Z ... columnas: lx->(1,0,0), ly->(0,0,-1), lz->(0,1,0)
    R0 = Matrix(((1, 0, 0), (0, 0, 1), (0, -1, 0))).transposed() if False else Matrix(((1, 0, 0), (0, 0, 1), (0, -1, 0)))
    # columnas deseadas: lx=(1,0,0) ly=(0,0,-1) lz=(0,1,0) -> filas:
    R0 = Matrix(((1, 0, 0), (0, 0, 1), (0, -1, 0)))
    ps = math.radians(psi); lean = Vector((-math.cos(ps), math.sin(ps), 0))            # direccion horizontal hacia donde cae la punta
    ax = Vector((0, 0, 1)).cross(lean).normalized(); Rt = Matrix.Rotation(math.radians(15), 3, ax)
    R = Rt @ R0 @ Matrix.Rotation(math.radians(roll), 3, 'Y')
    M = R.to_4x4(); M.translation = Vector((xc, yax, zc)) * MM - R @ Vector((0, -24 * MM, 0)); return M
def W_of(M): return [M @ v / MM for v in LV]
def dists(W):
    d = {}
    for k, T in TR.items():
        m = 1e9
        for p in W:
            r = T.find_nearest(p)
            if r[0] is not None and r[3] < m: m = r[3]
        d[k] = m
    return d
rows = []; CNT = {"x": 0, "lo": 0}
for roll in (0, 90, 180, 270):
    for psi in range(0, 360, 30):
        for xc in range(-19, -4):
            W = W_of(mat_for(roll, psi, xc, 0, 68)); zt = max(p.z for p in W); zc = 68 + (99.0 - zt); W = W_of(mat_for(roll, psi, xc, 0, zc))
            xmin = min(p.x for p in W); ymax0 = max(p.y for p in W); ymin0 = min(p.y for p in W)
            CNT["x"] += xmin < -20.3
            if xmin < -20.3: continue
            hi = 25.3 - ymax0
            # menor yax que despeja el cuerpo
            lo = None
            for k in range(0, 80):
                y = hi - k * 0.25
                if y < 0: break
                d = dists(W_of(mat_for(roll, psi, xc, y, zc)))
                if min(d.values()) >= 0.35: lo = y
                else: break
            CNT["lo"] += lo is None
            if lo is None: continue
            d = dists(W_of(mat_for(roll, psi, xc, lo, zc)))
            W2 = W_of(mat_for(roll, psi, xc, lo, zc)); ex = [(min(p[i] for p in W2), max(p[i] for p in W2)) for i in range(3)]
            print('roll %3d psi %3d xc %4d | yax %5.2f..%5.2f zc %5.1f | d cuerpo %.2f dep %.2f cart %.2f casco %.2f | x %.1f..%.1f y %.1f..%.1f z %.1f..%.1f' % (roll, psi, xc, lo, hi, zc, d['cuerpo'], d['deposito'], d['cartuchos'], d['casco'], ex[0][0], ex[0][1], ex[1][0], ex[1][1], ex[2][0], ex[2][1]), flush=True)
print("contadores", CNT)
