# T-630.6c14 m14: mide la mochila cargada desde el .blend guardado. Solo lectura. MALLA ENTERA, aristas en los dos sentidos.
import sys, random
sys.path.insert(0, "./art/source/3d/characters/_scripts/T-630.6c10")
from c10lib import *
a = sys.argv[sys.argv.index('--') + 1:]; bpy.ops.wm.open_mainfile(filepath=a[0])
rig = ob('TinyHuman_body.rig'); rig.data.pose_position = 'POSE'; bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get(); M = [o for o in bpy.data.objects if ismesh(o) and not o.name.startswith('stage')]
HAIR = ('hair_cards', 'beard_strands', 'brow_strands', 'hair_cards_full'); C = {o.name: evm(o) for o in bpy.data.objects if o.type == 'MESH'}
ok = lambda c: 'CUMPLE' if c else 'NO CUMPLE'
tot = sum(len(C[o.name][1]) for o in bpy.data.objects if o.type == 'MESH' and o.name not in HAIR); print('[M] triangulos sin pelo %d %s' % (tot, ok(tot <= 40000)))
P_ = lambda S: [p for o in S for p in C[o.name][0]]
vis = [o for o in M if o.name != 'hair_cards_full']; A = P_(vis); h = max(p.z for p in A) - min(p.z for p in A); print('[M] altura %.2f %s' % (h, ok(h <= 106)))
DR = [o for o in M if o.name.startswith('carburo_')]; NEW = [o for o in M if o.name.startswith('c14_')]; TB = [ob('c7_gasogeno_tubo')]; COR = [ob('c7_gasogeno_correas')]
TANK = [o for o in M if o.name.startswith('c7_gasogeno') and o not in TB + COR]
GEAR = [o for o in M if o.name.startswith(('c7_', 'carburo_', 'c14_', 'v4_coraza', 'v4_hombrera', 'v4_cinturon')) and o not in TB]; PG = [p for p in P_(GEAR) if 38 < p.z < 86]
ym = max(p.y for p in PG); yn = min(p.y for p in PG); yc = min(p.y for p in C['v4_coraza'][0]); xw = max(p.x for p in PG) - min(p.x for p in PG)
for o in GEAR: q = min([p.y for p in C[o.name][0] if 38 < p.z < 86] or [0]); (q < -10) and print('[M] delante:', o.name, round(q, 2))
print('[M] fondo desde cinturon (y %.2f) %.2f %s ; desde pecho (y %.2f) %.2f ; ancho %.2f %s' % (yn, ym - yn, ok(ym - yn <= 43), yc, ym - yc, xw, ok(xw <= 40)))
def edges_of(o):
    oe = o.evaluated_get(dg); me = oe.to_mesh(); P = [oe.matrix_world @ v.co / MM for v in me.vertices]; E = [(e.vertices[0], e.vertices[1]) for e in me.edges]; oe.to_mesh_clear(); return P, E
def tr(S):
    V = []; F = []
    for o in S: P, T = C[o.name]; b = len(V); V += P; F += [(x + b, y + b, z + b) for x, y, z in T]
    return BVHTree.FromPolygons(V, F)
def cross(o, tree):
    P, E = edges_of(o); n = 0; w = None
    for i, j in E:
        d = P[j] - P[i]; L = d.length
        if L < 1e-6: continue
        q = tree.ray_cast(P[i] + d / L * 1e-4, d / L, L - 2e-4)[0]
        if q is not None: n += 1; w = q
    return n, w
def dmin(SA, SB):   # vertices + muestras de cara en los dos sentidos
    m = 9e9
    for X, Y in ((SA, SB), (SB, SA)):
        t = tr(Y)
        for o in X:
            P, T = C[o.name]; Q = list(P)
            for i, j, k in T:
                for u, v in ((.5, 0), (0, .5), (.5, .5), (.33, .33), (.25, .5), (.5, .25), (.25, .25)): Q.append(P[i] * (1 - u - v) + P[j] * u + P[k] * v)
            for q in Q:
                r = t.find_nearest(q, m)
                if r[0] is not None: m = min(m, r[3])
    return m
# ---- cruces: cada pieza nueva o movida contra TODAS las demas
MV = NEW + DR + TANK + TB; bad = 0; DRG = {o.name for o in DR}
for o in MV:
    to = tr([o])
    for q in M:
        if q is o or q.name in HAIR and o.name.startswith('c14_') is False and False: continue
        if q.name in DRG and o.name in DRG: continue
        if q in MV and MV.index(q) < MV.index(o): continue
        n1, w1 = cross(o, tr([q])); n2, w2 = cross(q, to)
        if n1 + n2: bad += n1 + n2; w = w1 or w2; print('[X] %-22s <-> %-22s %d + %d hacia %s' % (o.name, q.name, n1, n2, tuple(round(v, 1) for v in w)))
print('[X] total aristas cruzadas', bad)
# ---- cadena de sujecion; las dos abrazaderas por separado (islas por z)
def part(o, f):
    P, T = C[o.name]; return [t for t in T if f(sum((P[i] for i in t), Vector()) / 3)]
cp = ob('c14_clamp'); P, T = C['c14_clamp']; C['_hi'] = (P, part(cp, lambda c: c.z > 57)); C['_lo'] = (P, part(cp, lambda c: c.z <= 57))
class N_:
    def __init__(s, n): s.name = n
for k in ('_hi', '_lo'):   # solo vertices usados
    P, T = C[k]; u = sorted({i for t in T for i in t}); mp = {i: j for j, i in enumerate(u)}; C[k] = ([P[i] for i in u], [tuple(mp[i] for i in t) for t in T])
CLO = [o for o in M if o.name.startswith(('v4_', 'outfit', 'TinyHuman_body', 'equip_'))]; F = [ob('c14_frame')]; PAD = [ob('c14_pad')]
for nm, X, Y in (('barrena -> abrazadera alta', DR, [N_('_hi')]), ('barrena -> abrazadera baja', DR, [N_('_lo')]), ('abrazadera alta -> bastidor', [N_('_hi')], F), ('abrazadera baja -> bastidor', [N_('_lo')], F), ('bastidor -> respaldo', F, PAD), ('respaldo -> espalda', PAD, CLO),
                 ('correas -> bastidor', [ob('c14_straps')], F), ('correas -> ropa', [ob('c14_straps')], CLO), ('deposito -> bastidor', TANK, F), ('manta -> bastidor', [ob('c14_roll')], F), ('portabrocas -> bastidor', [ob('c14_quiver')], F)):
    d = dmin(X, Y); print('[D] %-30s %.3f %s' % (nm, d, ok(d <= .2)))
# contacto repartido: que parte del respaldo toca
t = tr(CLO); g = sorted(t.find_nearest(p)[3] for p in C['c14_pad'][0]); print('[D] respaldo-ropa: mediana %.2f, %d%% de vertices a menos de 0.5' % (g[len(g) // 2], 100 * sum(x < .5 for x in g) / len(g)))
# ---- perfil: rayos en x que no tocan nada, z 50..80
AL = tr([o for o in M if o.name not in HAIR]); BK = tr([o for o in M if o.name.startswith(('v4_coraza', 'v4_cinturon', 'v4_diagonal', 'v4_rodete', 'v4_yugo', 'TinyHuman_body'))]); PE = P_(NEW + DR + TANK); S = .05; R = []
for i in range(301):
    z = 50 + i * .1; hs = [BK.ray_cast(Vector((x * .5, 40, z)), Vector((0, -1, 0)), 80)[0] for x in range(-28, 29)]; y0 = max([q.y for q in hs if q] or [0]) - 6; free = []; y = y0; seen = False
    ye = max(p.y for p in PE)
    while y < ye: free.append(AL.ray_cast(Vector((-60, y, z)), Vector((1, 0, 0)), 120)[0] is None); y += S
    last = max(k for k, f in enumerate(free) if not f); runs = []; k = 0
    while k < last:
        if free[k]:
            j = k
            while j < last and free[j]: j += 1
            runs.append((y0 + k * S, y0 + j * S)); k = j
        else: k += 1
    if runs: R.append((z, runs))
print('[P] filas con fondo visible en z 50..80: %d de 301 ; suma por fila maxima %.2f mm' % (len(R), max([sum(b - a_ for a_, b in r) for _, r in R] or [0])))
AXD = 21.5   # detras de aqui solo esta el tambor y la manivela: son los huecos propios de la herramienta
in_ = [(z, [(p, q) for p, q in r if p < AXD]) for z, r in R]; in_ = [(z, r) for z, r in in_ if r]; print('[P] de ellas, con hueco entre la espalda y y=%.1f: %d ; mayor %.2f mm' % (AXD, len(in_), max([q - p for _, r in in_ for p, q in r] or [0])))
for z, r in R: print('[P]  z %.1f' % z, ' '.join('y %.2f..%.2f (%.2f)' % (a_, b, b - a_) for a_, b in r))
# ---- circulo minimo de la seccion horizontal mayor
def mec(pts):
    pts = pts[:]; random.seed(1); random.shuffle(pts); ins = lambda c, p: c and math.hypot(p[0] - c[0], p[1] - c[1]) <= c[2] + 1e-7
    def c2(p, q): return ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2, math.hypot(p[0] - q[0], p[1] - q[1]) / 2)
    def c3(p, q, r):
        d = 2 * (p[0] * (q[1] - r[1]) + q[0] * (r[1] - p[1]) + r[0] * (p[1] - q[1]))
        if abs(d) < 1e-12: return max((c2(p, q), c2(q, r), c2(p, r)), key=lambda c: c[2])
        s = [v[0] ** 2 + v[1] ** 2 for v in (p, q, r)]; x = (s[0] * (q[1] - r[1]) + s[1] * (r[1] - p[1]) + s[2] * (p[1] - q[1])) / d; y = (s[0] * (r[0] - q[0]) + s[1] * (p[0] - r[0]) + s[2] * (q[0] - p[0])) / d; return (x, y, math.hypot(p[0] - x, p[1] - y))
    c = None
    for i, p in enumerate(pts):
        if ins(c, p): continue
        c = (p[0], p[1], 0)
        for j, q in enumerate(pts[:i]):
            if ins(c, q): continue
            c = c2(p, q)
            for r in pts[:j]:
                if not ins(c, r): c = c3(p, q, r)
    return c
allE = [(P, E) for P, E in (edges_of(o) for o in vis)]; allp = []; best = (0,)
for lab, lo, hi in (('torso+equipo z 38..86', 38, 86), ('toda la figura', 1, 105)):
    best = (0,)
    for z in range(lo, hi + 1, 2):
        s = []
        for P, E in allE:
            for i, j in E:
                u, v = P[i], P[j]
                if (u.z - z) * (v.z - z) < 0: k = (z - u.z) / (v.z - u.z); s.append((u.x + (v.x - u.x) * k, u.y + (v.y - u.y) * k))
        if len(s) > 2:
            c = mec(s)
            if 2 * c[2] > best[0]: best = (2 * c[2], z, c[0], c[1])
    print('[C] %s: seccion mayor diametro %.2f en z %d centro (%.1f, %.1f)' % ((lab,) + best))
c = mec([(p.x, p.y) for p in A]); print('[C] proyeccion entera (brazos y pies): diametro %.2f' % (2 * c[2]))
c = mec([(p.x, p.y) for p in PG]); print('[C] proyeccion torso+equipo sin brazos: diametro %.2f' % (2 * c[2]))
