# T-630.6c16 a05: hundimiento de los guantes en la barrena, distancia de las palmas, correa y guantes a la vista (rayos desde fuera), suelas y llama. Solo lectura.
# blender -b --python a05_measure.py -- <blend> [CAM]     CAM: busca ademas la mejor camara para el guante derecho y la correa
import bpy, sys, math, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
a = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.open_mainfile(filepath=a[0]); bpy.context.scene.frame_set(1); dg = bpy.context.evaluated_depsgraph_get()
root = bpy.data.objects['carburo_hand_drill']; RI = root.matrix_world.inverted()
def tris(o):
    oe = o.evaluated_get(dg); me = oe.to_mesh(); V = [oe.matrix_world @ v.co * 1000 for v in me.vertices]; me.calc_loop_triangles(); T = [tuple(t.vertices) for t in me.loop_triangles]; m = [t.material_index for t in me.loop_triangles]; oe.to_mesh_clear(); return V, T, m
VIS = [o for o in bpy.data.objects if o.type == 'MESH' and not o.hide_render and not o.name.startswith('stage_')]; M = {o.name: tris(o) for o in VIS}
def join(names):
    V, T = [], []
    for n in names: k = len(V); V += M[n][0]; T += [tuple(i + k for i in t) for t in M[n][1]]
    return BVHTree.FromPolygons(V, T)
DR = [n for n in M if n.startswith('carburo_')]; print('[M] barrena', DR); DB = join(DR); loc = lambda p: [round(x, 1) for x in RI @ (p * .001) * 1000]
AX = [Vector((.3, .8, .52)).normalized(), Vector((-.6, .2, -.77)).normalized(), Vector((.5, -.7, -.5)).normalized()]
def isl(n):
    V, T, _ = M[n]; p = list(range(len(V)))
    def f(i):
        while p[i] != i: p[i] = p[p[i]]; i = p[i]
        return i
    for t in T: p[f(t[0])] = f(t[1]); p[f(t[1])] = f(t[2])
    G = {}
    for t in T: G.setdefault(f(t[0]), []).append(t)
    return [BVHTree.FromPolygons(V, g) for g in G.values()]
IS = [b for n in DR for b in isl(n)]
def inside(p):     # dentro de alguna pieza suelta de la barrena (paridad por isla en tres direcciones)
    return any(b.find_nearest(p, 1.0)[0] is not None and par(b, p) for b in IS)
def par(DB, p):
    c = 0
    for d in AX:
        n = 0; o = p.copy()
        for _ in range(60):
            q = DB.ray_cast(o, d, 400)
            if q[0] is None: break
            n += 1; o = q[0] + d * 1e-4
        c += n % 2
    return c >= 2
CT = lambda x, y, z: root.matrix_world @ Vector((x * .001, y * .001, z * .001)) * 1000
print('[M] control del test: ejes de asa y empuñadura (debe dar True)', [inside(CT(*c)) for c in ((8.6, -15, -2.55), (0, 1, 0), (0, 3, 0))], 'justo bajo la superficie (True)', [inside(CT(*c)) for c in ((8.6, -15, -1.5), (-3.0, 1, 0), (0, 1, 3.0))], 'fuera (False)', [inside(CT(*c)) for c in ((8.6, -15, -1.0), (-3.6, 1, 0), (0, 1, 3.6))])
def samp(n, mats=None, k=4):
    V, T, m = M[n]; P = []
    for t, mi in zip(T, m):
        if mats is not None and mi not in mats: continue
        A, B, C = (V[i] for i in t)
        for i in range(k + 1):
            for j in range(k + 1 - i): P.append(A * (i / k) + B * (j / k) + C * (1 - (i + j) / k))
    return P
for s in 'lr':
    for mats, nm in (((0,), 'cuero'), ((1, 2), 'vira y puntadas')):
        P = samp('c16_guante_' + s, mats); worst = []; near = 0
        for p in P:
            q = DB.find_nearest(p, 1.0)
            if q[0] is None: continue
            near += q[3] < .3
            if inside(p): worst.append((q[3], p))
        worst.sort(key=lambda x: -x[0]); print('[M] guante', s, nm, 'muestras', len(P), 'dentro', len(worst), 'hundimiento max %.3f' % (worst[0][0] if worst else 0), [(round(d, 2), loc(p)) for d, p in worst[:3]], '>0.2:', sum(d > .2 for d, _ in worst))
# palmas: distancia de la palma al cilindro del asa / empuñadura
for s, cx, cz, r, y0, y1 in (('l', 8.6, -2.55, 1.25, -19, -12.5), ('r', 0, 0, 3.3, -3.4, 5)):
    L = [RI @ (p * .001) * 1000 for p in samp('c16_guante_' + s, (0,))]; rows = []
    for th in range(-180, 180, 30):
        q = [math.hypot(p.x - cx, p.z - cz) - r for p in L if y0 < p.y < y1 and abs((math.degrees(math.atan2(p.z - cz, p.x - cx)) - th + 180) % 360 - 180) < 15 and math.hypot(p.x - cx, p.z - cz) < r + 2.6]
        rows.append((th, round(min(q), 2) if q else None))
    print('[M] holgura guante', s, 'por angulo', rows)
    surfd = min(DB.find_nearest(root.matrix_world @ (p * .001) * 1000)[3] for p in L if y0 < p.y < y1); print('    minima a la malla %.3f' % surfd)
soles = [n for n in M if 'bot' in n.lower() or 'suela' in n.lower() or 'boot' in n.lower()]; print('[M] suelas', [(n, round(min(v.z for v in M[n][0]), 3)) for n in soles], 'z min total', round(min(v.z for n in M for v in M[n][0]), 3)); print('[M] llama', [(n, not bpy.data.objects[n].hide_render) for n in M if 'llama' in n or 'flame' in n or 'fuego' in n])
ALL = join(list(M)); C16 = {n: M[n] for n in M if n.startswith('c16_')}
def vis(n, d, dist=None, tgt=None, sub=None):
    V, T, _ = M[n]; d = d.normalized(); a_ = v_ = f_ = 0
    for t in (T if sub is None else [T[i] for i in sub]):
        A, B, C = (V[i] for i in t); c = (A + B + C) / 3; nn = (B - A).cross(C - A); ar = nn.length / 2
        if ar < 1e-6: continue
        e = d if dist is None else (tgt + d * dist - c).normalized(); a_ += ar
        if nn.dot(e) <= 0: continue
        f_ += ar; q = ALL.ray_cast(c + e * 300, -e, 299.97)
        if q[0] is None: v_ += ar
    return v_ / a_, v_ / max(f_, 1e-9)
W = Vector((.62, -1, .22)); print('[M] a la vista desde la principal', {n: '%.0f %% (de lo que mira a camara %.0f %%)' % tuple(x * 100 for x in vis(n, W)) for n in C16})
# tira de la correa: visibilidad por tramos
V, T, m = M['c16_correa_asa']; L = [RI @ (v * .001) * 1000 for v in V]; tc = [(L[t[0]] + L[t[1]] + L[t[2]]) / 3 for t in T]; free = [i for i, c in enumerate(tc) if c.x < 15.2 and c.z > -1.2 and m[i] == 0 and i > 26 * 8]
def seg(d):
    r = []
    for lo in np.arange(8, 15, 1.0):
        S = [i for i in free if lo <= tc[i].x < lo + 1]; r.append(None if not S else round(vis('c16_correa_asa', d, sub=S)[1], 1))
    return r
print('[M] tira por tramos (x 8..15) principal', seg(W))
if 'CAM' in a:
    G = 'c16_guante_r'; R = []; K = []; mw = root.matrix_world.to_3x3()
    fing = [i for i, t in enumerate(M[G][1]) if M[G][2][i] == 0 and (RI @ (M[G][0][t[0]] * .001) * 1000).z < 1.5]
    for el in range(-40, 81, 15):
        for az in range(0, 360, 20):
            d = Vector((math.cos(math.radians(az)) * math.cos(math.radians(el)), math.sin(math.radians(az)) * math.cos(math.radians(el)), math.sin(math.radians(el))))
            R.append((vis(G, d)[0], vis(G, d, sub=fing)[0], az, el, [round(x, 2) for x in d])); k = seg(d); g = vis('c16_guante_l', d)[0]; K.append((min(x or 0 for x in k), g, az, el, [round(x, 2) for x in d], k))
    print('[M] guante derecho, mejores camaras (total, dedos, az, el, dir)'); [print('   ', [round(x, 2) if isinstance(x, float) else x for x in r]) for r in sorted(R, key=lambda r: -(r[0] + r[1]))[:10]]
    print('[M] correa entera'); [print('   ', [round(x, 2) if isinstance(x, float) else x for x in r]) for r in sorted(K, key=lambda r: -(r[0] * 2 + r[1]))[:10]]
