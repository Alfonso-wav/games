# T-630.6c12 aplica las soluciones de mano (json) a la etapa 1 y guarda. Extiende la Action use_pose con brazos y dedos.
# blender -b --python b12_apply.py -- <entrada.blend> <salida.blend> <sol_l.json> [sol_r.json]
import sys, os, json
sys.path.insert(0, "./art/source/3d/characters/_scripts/T-630.6c12")
a = sys.argv[sys.argv.index('--') + 1:]
IN, OUT, JS = a[0], a[1], a[2:]
import bpy
bpy.ops.wm.open_mainfile(filepath=IN)
bpy.context.scene.frame_set(1); bpy.context.view_layer.update()
from p12lib import *
S = Skel()
def build(S, side, sol):
    sfx = '_' + side; sg = 1.0 if side == 'l' else -1.0
    d = dict(zip(sol['names'], sol['x'])); W0 = Vector(sol['W0']); Rh0 = Matrix(sol['Rh0']).transposed() if False else Matrix(sol['Rh0'])
    W = W0 + Vector((d['px'], d['py'], d['pz']))
    E, ok = two_bone(S, 'upperarm' + sfx, 'lowerarm' + sfx, W, Vector((0.4 * sg, 0.5, -0.8)), d['swing'])
    c = {}; P2 = S.pose('lowerarm' + sfx, c).to_3x3(); u2 = P2.col[1].normalized()
    S.set_rot('lowerarm' + sfx, Matrix.Rotation(math.radians(d['rho']), 3, u2) @ P2)
    Rd = Rh0 @ Euler((math.radians(d['hx']), math.radians(d['hy']), math.radians(d['hz'])), 'XYZ').to_matrix()
    S.set_rot('hand' + sfx, Rd)
    for f in FING:
        for i in (1, 2, 3):
            n = '%s_0%d%s' % (f, i, sfx); M = RX(d.get('%s_0%dx' % (f, i), 0.0))
            if i == 1: M = RZ(d.get('%s_01z' % f, 0.0)) @ M
            if f == 'thumb' and i == 1: M = RY(d['thumb_01y']) @ M
            S.B[n] = M.to_4x4()
    return E, ok
for j in JS:
    sol = json.load(open(j)); E, ok = build(S, sol['side'], sol); print('[P]', sol['side'], 'codo', [round(v, 2) for v in E], 'alcanza', ok, sol['rep'])
# la accion use_pose ya existe: se reemplaza
act = rig.animation_data.action
if act: bpy.data.actions.remove(act)
apply_pose(S, 'use_pose')
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print('[D] guardado', OUT)
