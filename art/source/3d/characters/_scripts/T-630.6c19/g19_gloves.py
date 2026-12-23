# T-630.6c19 g19: dedos de los guantes como cilindros con punta de media esfera (radio constante por dedo, tambien hacia dentro). Parte de v7 (copia de v6) y guarda en v7.
# No toca el puno, los remiendos, la hombrera ni los pesos. Mide el radio de dedo antes y despues. Reentrante: cada pasada reproyecta sobre el cilindro (idempotente).
# blender -b --python g19_gloves.py -- <v7.blend>
import sys, math, bpy
from mathutils import Vector
sys.path.insert(0, "./art/source/3d/characters/_scripts/T-630.6c19")
from g18lib import *
a = sys.argv[sys.argv.index('--') + 1:]; SRC = a[0]; MM = 0.001
bpy.ops.wm.open_mainfile(filepath=SRC)
rig = bpy.data.objects['TinyHuman_body.rig']; rig.data.pose_position = 'POSE'; bpy.context.view_layer.update()
gl = bpy.data.objects['c17_guantes']; sk = Skin(rig); W = vweights(gl); n = len(gl.data.vertices); P0 = sk.posed(gl, W); VC = vchains(rig, gl, sk, W)
before = measure(gl, rig, sk, 'v7 ANTES', VC)
order = ['thumb', 'index', 'middle', 'ring', 'pinky']
class _D(dict):
    def __missing__(self, k): return []
CH = _D(VC)
def chdist(c1, c2):
    m = 9e9
    for a1, b1 in c1:
        for k in range(9):
            p = a1.lerp(b1, k / 8); m = min(m, min(seg_dist(p, a2, b2)[0].length for a2, b2 in c2))
    return m
RMAX = {}
for s in ('l', 'r'):
    for i, f in enumerate(order):
        if not CH[(f, s)]: continue
        nb = [chdist(CH[(f, s)], CH[(g, s)]) for g in (order[i - 1] if i else None, order[i + 1] if i < 4 else None) if g and CH[(g, s)]]
        RMAX[(f, s)] = (nb and (min(nb) / 2 - 0.00005)) or 0.0009
print('[X] radio maximo por vecinos (mm):', {k[0] + k[1]: round(v * 1000, 2) for k, v in RMAX.items()})
disp = {}; RT = {}
for i in range(n):
    fs = {}
    for k, x in W[i].items():
        for f in FING:
            if k.startswith(f + '_'): fs[(f, k[-1])] = fs.get((f, k[-1]), 0) + x
    if not fs: continue
    key = max(fs, key=fs.get); fw = fs[key]
    if fw < .35 or not CH[key]: continue
    f, s = key; ch = CH[key]; p = P0[i]; medi = before.get(f + s, (0.7,))[0] * MM
    R = min(medi * 1.12, RMAX.get(key, 0.0009)); R = max(R, medi * .9); RT[key] = R
    best = None
    for j, (a_, b_) in enumerate(ch):
        d, t = seg_dist(p, a_, b_)
        if best is None or d.length < best[0].length: best = (d, t, j)
    d, t, j = best; c = p - d; lastdir = (ch[-1][1] - ch[-1][0]).normalized(); C = ch[-1][1] - lastdir * R * .6
    if (p - C).dot(lastdir) > 0 or (j == len(ch) - 1 and t >= .999):   # punta: media esfera de radio R centrada en C
        u = p - C
        if u.length < 1e-9: u = lastdir
        newp = C + u.normalized() * R
    else:
        dd = d.normalized() if d.length > 1e-7 else Vector((0, 0, 1)); newp = c + dd * R
    disp[i] = (newp - p) * sm((fw - .35) / .4)
print('[X] radio aplicado (mm):', {k[0] + k[1]: round(v * 1000, 2) for k, v in RT.items()}, 'verts movidos', len(disp))
for i, dv in disp.items(): gl.data.vertices[i].co = sk.to_rest(gl, i, P0[i] + dv, W)
gl.data.update()
after = measure(gl, rig, sk, 'v7 DESPUES (cilindro + punta)', VC)
bpy.ops.wm.save_mainfile(); print('[DONE] guardado', SRC)
