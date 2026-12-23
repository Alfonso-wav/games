# T-630.6c10 a06: para cada rodadura/direccion/xc busca el yax MINIMO con holgura y reporta la profundidad maxima (solo memoria).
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
ob('carburo_drill_crank_arm2').animation_data.action = bpy.data.actions[a[1] if len(a) > 1 else 'drill_stored']; bpy.context.view_layer.update()
inv = root.matrix_world.inverted(); LV = []
for o in [o for o in parts if o.type == 'MESH']:
    P, T = evm(o); LV += [inv @ (p * MM) for p in P]
LV = LV[::3]
TIPZ = 99.0; MINC = 0.3
def mat_for(roll, psi, xc, yax, zc, tilt=15):
    R0 = Matrix(((1, 0, 0), (0, 0, 1), (0, -1, 0)))
    ps = math.radians(psi); lean = Vector((-math.cos(ps), math.sin(ps), 0))
    ax = Vector((0, 0, 1)).cross(lean).normalized(); Rt = Matrix.Rotation(math.radians(tilt), 3, ax)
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
rows = []
for roll in (0, 90, 180, 270):
    for psi in range(0, 360, 45):
        for xc in range(-19, -7, 2):
            W = W_of(mat_for(roll, psi, xc, 0, 68)); zt = max(p.z for p in W); zc = 68 + (TIPZ - zt)
            found = None
            for k in range(0, 100):
                y = k * 0.5
                W = W_of(mat_for(roll, psi, xc, y, zc))
                if min(p.x for p in W) < -21.5: break
                d = dists(W)
                if min(d.values()) >= MINC: found = (y, d, W); break
            if not found: continue
            y, d, W = found; ex = [(min(p[i] for p in W), max(p[i] for p in W)) for i in range(3)]
            rows.append((ex[1][1], roll, psi, xc, y, zc, d, ex))
rows.sort(key=lambda r: r[0])
for r in rows[:25]:
    ymax, roll, psi, xc, y, zc, d, ex = r
    print('ymax %.1f | roll %3d psi %3d xc %3d yax %.1f zc %.1f | d c%.2f t%.2f k%.2f h%.2f | x %.1f..%.1f y %.1f..%.1f z %.1f..%.1f' % (ymax, roll, psi, xc, y, zc, d['cuerpo'], d['deposito'], d['cartuchos'], d['casco'], ex[0][0], ex[0][1], ex[1][0], ex[1][1], ex[2][0], ex[2][1]), flush=True)
print('total candidatos', len(rows))
