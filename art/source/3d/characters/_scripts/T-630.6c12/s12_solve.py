# T-630.6c12 solver de una mano: brazo (IK), muneca, dedos contra la barrena. Piel real (numpy) de los vertices de la mano.
# blender -b --python s12_solve.py -- <etapa1.blend> <l|r> <salida.json> [semillas] [gens]
import sys, os, json, time
sys.path.insert(0, "./art/source/3d/characters/_scripts/T-630.6c12")
a = sys.argv[sys.argv.index('--') + 1:]
IN, SIDE, OUTJ = a[0], a[1], a[2]
NSTART = int(a[3]) if len(a) > 3 else 4; GENS = int(a[4]) if len(a) > 4 else 160
import bpy
bpy.ops.wm.open_mainfile(filepath=IN)
bpy.context.scene.frame_set(1); bpy.context.view_layer.update()
from p12lib import *
import numpy as np
from mathutils.bvhtree import BVHTree
random.seed(7 if SIDE == 'l' else 11); np.random.seed(7 if SIDE == 'l' else 11)
sfx = '_' + SIDE; sg = 1.0 if SIDE == 'l' else -1.0
S = Skel()
root = ob('carburo_hand_drill'); Mw = root.matrix_world
Rd_ = Mw.to_3x3(); LOC = Mw.translation * 1000.0 - OFF
print('[S] escala barrena', [round(x, 3) for x in Mw.to_scale()])
DL = lambda p: LOC + Rd_ @ Vector(p)
ASA = (DL((8.6, -19, -2.55)), DL((8.6, -10, -2.55)), 1.25)
GRIP = (DL((0, -3.6, 0)), DL((0, 5.2, 0)), 3.3)
CYL = ASA if SIDE == 'l' else GRIP
CA0, CA1, CR = np.array(CYL[0]), np.array(CYL[1]), CYL[2]

def tree_arm(objs, keep=None):
    V = []; Tr = []
    for o in objs:
        P, T = evm(o); b = len(V); V += [p - OFF for p in P]
        for t in T:
            if keep is None or all(keep[o.name][i] for i in t) if keep else True: Tr.append((t[0] + b, t[1] + b, t[2] + b))
    return BVHTree.FromPolygons(V, Tr), V
drill_objs = [o for o in bpy.data.objects if o.name.startswith('carburo_drill_') or o.name == 'carburo_hand_drill']
DT, _ = tree_arm(drill_objs)
fi = bpy.data.objects['carburo_drill_fiador']; FT, _ = tree_arm([fi])
# torso: caras del cuerpo cuyos 3 vertices dominan en torso/cabeza/piernas + objetos de equipo
body = ob('TinyHuman_body'); vg = {g.index: g.name for g in body.vertex_groups}
TORSO = ('pelvis', 'spine', 'neck', 'head', 'thigh', 'calf', 'foot', 'ball', 'Root')
dom = []
for v in body.data.vertices:
    best = None; bw = 0
    for g in v.groups:
        if g.weight > bw: bw = g.weight; best = vg[g.group]
    dom.append(best is not None and best.startswith(TORSO))
keep = {body.name: dom}
EXC = ('mangas', 'ataduras', 'hombrera', 'banda_nuca', 'casco', 'rodilleras', 'cana_botas', 'remaches', 'c7_lampara', 'c14_', 'hair', 'beard', 'brow', 'eye', 'outfit_boots', 'outfit_soles', 'outfit_trousers', 'stage_', 'carburo', 'chip', 'wall')
eq = [o for o in bpy.data.objects if ismesh(o) and o is not body and not any(k in o.name for k in EXC) and o.name != 'TinyHuman_body']
print('[S] equipo torso:', [o.name for o in eq])
objs_t = [body] + eq
V = []; Tr = []
for o in objs_t:
    P, T = evm(o); b = len(V); V += [p - OFF for p in P]
    for t in T:
        if o is body and not all(dom[i] for i in t): continue
        Tr.append((t[0] + b, t[1] + b, t[2] + b))
TT = BVHTree.FromPolygons(V, Tr)
# manga/guarnicion de la hombrera cuentan como obstaculo del brazo contrario solo si estan en el torso; no se incluyen

# vertices de la mano (reposo, espacio armature, mm) y pesos
names_h = ['hand' + sfx] + ['%s_0%d%s' % (f, i, sfx) for f in FING for i in (1, 2, 3)]
Minv = rig.matrix_world.inverted() @ body.matrix_world
vids = []; WG = []
for v in body.data.vertices:
    ws = {vg[g.group]: g.weight for g in v.groups}
    if sum(ws.get(n, 0) for n in names_h) >= 0.05: vids.append(v.index); WG.append(ws)
BL = sorted({n for ws in WG for n in ws if n in S.R})
bi = {n: i for i, n in enumerate(BL)}
V0 = np.array([list((Minv @ body.data.vertices[i].co) * 1000.0) for i in vids])
Wd = np.zeros((len(vids), len(BL)))
for k, ws in enumerate(WG):
    for n, w in ws.items():
        if n in bi: Wd[k, bi[n]] = w
Wd /= Wd.sum(axis=1, keepdims=True)
def wsum(names): return Wd[:, [bi[n] for n in names if n in bi]].sum(axis=1)
sets = {}
for f in FING:
    sets[f + '3'] = np.where(wsum(['%s_03%s' % (f, sfx)]) >= 0.5)[0]; sets[f + '2'] = np.where(wsum(['%s_02%s' % (f, sfx)]) >= 0.5)[0]
    sets[f + '1'] = np.where(wsum(['%s_01%s' % (f, sfx)]) >= 0.5)[0]
sets['palm'] = np.where(wsum(['hand' + sfx]) >= 0.5)[0]
print('[S] verts mano', len(vids), 'huesos', len(BL), {k: len(v) for k, v in sets.items()})
SHP = S.head('upperarm' + sfx, {})

# parametros
SPEC = [('px', -3, 3), ('py', -3, 3), ('pz', -3, 3), ('swing', -100, 100), ('rho', -45, 45), ('hx', -70, 70), ('hy', -70, 70), ('hz', -70, 70)]
FROLL = {}
for f in FING:
    if f == 'thumb': SPEC += [('thumb_01x', -30, 50), ('thumb_01z', -50, 50), ('thumb_01y', -30, 30), ('thumb_02x', -10, 70), ('thumb_03x', -10, 80)]
    else: SPEC += [(f + '_01x', -15, 85), (f + '_01z', -20, 20), (f + '_02x', 0, 105), (f + '_03x', 0, 80)]
NAME = [s[0] for s in SPEC]; LO = np.array([s[1] for s in SPEC], float); HI = np.array([s[2] for s in SPEC], float); IDX = {n: i for i, n in enumerate(NAME)}
HINT = Vector((0.4 * sg, 0.5, -0.8))

def preset():
    x = np.zeros(len(SPEC))
    for f in FING:
        if f == 'thumb': x[IDX['thumb_01x']] = 20; x[IDX['thumb_02x']] = 25; x[IDX['thumb_03x']] = 20
        else: x[IDX[f + '_01x']] = 35; x[IDX[f + '_02x']] = 55; x[IDX[f + '_03x']] = 40
    return x

def build(x, W0, Rh0):
    d = {n: x[i] for n, i in IDX.items()}
    W = W0 + Vector((d['px'], d['py'], d['pz']))
    E, ok = two_bone(S, 'upperarm' + sfx, 'lowerarm' + sfx, W, HINT, d['swing'])
    c = {}; P2 = S.pose('lowerarm' + sfx, c).to_3x3()
    u2 = P2.col[1].normalized(); S.set_rot('lowerarm' + sfx, Matrix.Rotation(math.radians(d['rho']), 3, u2) @ P2)
    Rd = Rh0 @ Euler((math.radians(d['hx']), math.radians(d['hy']), math.radians(d['hz'])), 'XYZ').to_matrix()
    S.set_rot('hand' + sfx, Rd)
    for f in FING:
        for i in (1, 2, 3):
            n = '%s_0%d%s' % (f, i, sfx); fx = d.get('%s_0%dx' % (f, i), 0.0)
            M = RX(fx)
            if i == 1: M = RZ(d.get('%s_01z' % f, 0.0)) @ M
            if f == 'thumb' and i == 1: M = RY(d['thumb_01y']) @ M
            S.B[n] = M.to_4x4()
    return d, ok

def skin():
    c = {}; K = np.zeros((len(BL), 4, 4))
    for n, i in bi.items(): K[i] = np.array(S.pose(n, c) @ S.R[n].inverted())
    return np.einsum('vb,bij,vj->vi', Wd, K[:, :3, :3], V0) + Wd @ K[:, :3, 3]

def cap_sd(P):
    ab = CA1 - CA0; t = np.clip(((P - CA0) @ ab) / ab.dot(ab), 0, 1); C = CA0 + t[:, None] * ab
    return np.linalg.norm(P - C, axis=1) - CR, t

CONTACT = ['thumb', 'index', 'middle'] if SIDE == 'l' else ['thumb', 'middle', 'ring', 'pinky']
TUCK = ['ring', 'pinky'] if SIDE == 'l' else []

def cost(x, W0, Rh0, full=False):
    d, ok = build(x, W0, Rh0); Vp = skin(); sd, tt = cap_sd(Vp); c = 0.0; rep = {}
    pen = np.clip(-(sd) - 0.02, 0, None); c += 400.0 * float((pen ** 2).sum()); rep['pen_cil'] = float(pen.max())
    for f in CONTACT:
        ids = sets[f + '3']
        if len(ids) == 0: continue
        m = float(sd[ids].min()); c += 80.0 * max(m - 0.05, 0) ** 2; rep['sd_' + f] = m
        if f != 'thumb' and SIDE == 'r' and len(sets[f + '2']): m2 = float(sd[sets[f + '2']].min()); c += 8.0 * max(m2 - 0.15, 0) ** 2; rep['sd2_' + f] = m2
    if SIDE == 'r':
        ids = sets['palm']; m = float(sd[ids].min()); c += 20.0 * max(m - 0.25, 0) ** 2; rep['sd_palm'] = m
        ids = sets['index3']
        if len(ids):
            dm = min(FT.find_nearest(Vector(Vp[i]))[3] for i in ids); c += 80.0 * max(dm - 0.08, 0) ** 2; rep['fiador'] = dm
            ci = ids[int(np.argmin(sd[ids]))]; c += 40.0 * max(0.6 - float(sd[ids].min()), 0) ** 2   # el indice no se apoya en el cilindro
    else:
        pa = {}
        for f in ('thumb', 'index', 'middle'):
            ids = sets[f + '3']; k = ids[int(np.argmin(sd[ids]))]; pa[f] = Vp[k]
        ax = (CA1 - CA0); ax = ax / np.linalg.norm(ax); e1 = np.cross(ax, [0, 0, 1.0]); e1 /= np.linalg.norm(e1); e2 = np.cross(ax, e1)
        def ang(p): q = p - CA0; q = q - ax * q.dot(ax); return math.atan2(q.dot(e2), q.dot(e1))
        da = abs(math.degrees(math.atan2(math.sin(ang(pa['thumb']) - ang(pa['index'])), math.cos(ang(pa['thumb']) - ang(pa['index'])))))
        c += 0.02 * max(70 - da, 0) ** 2 * 0.01; rep['ang_th_ix'] = da
        for p, q in (('index', 'middle'), ('thumb', 'index')):
            dd = float(np.linalg.norm(pa[p] - pa[q])); c += 30.0 * max(1.1 - dd, 0) ** 2; rep['sep_%s_%s' % (p, q)] = dd
        for f in TUCK:
            fl = d[f + '_01x'] + d[f + '_02x'] + d[f + '_03x']; c += 0.3 * (max(130 - fl, 0) / 60) ** 2
    # penetracion contra el resto de la barrena (BVH, signo por normal) y objetos
    if full:
        near = np.where(np.linalg.norm(Vp - np.array(LOC + Rd_ @ Vector((0, -10, 0))), axis=1) < 26)[0]; pb = 0.0
        for i in near:
            hit = DT.find_nearest(Vector(Vp[i]))
            if hit[0] is None: continue
            s = (Vector(Vp[i]) - hit[0]).dot(hit[1]); dist = hit[3]
            if s < 0 and dist > 0.03 and sd[i] > 0.02: pb += dist ** 2
        c += 300.0 * pb; rep['pen_bvh'] = pb
    # limites de la muneca
    c0 = {}; Pp = S.pose('lowerarm' + sfx, c0); Ah = (Pp @ S.Rel['hand' + sfx]).to_3x3(); Bh = (Ah.inverted() @ S.pose('hand' + sfx, c0).to_3x3()).to_euler('XZY')
    rx, rz, ry = [math.degrees(v) for v in (Bh[0], Bh[2], Bh[1])]
    for v, lo, hi in ((rx, -50, 60), (rz, -28, 28), (ry, -45, 45)): c += (max(lo - v, 0, v - hi) / 8) ** 2
    rep['muneca'] = (round(rx), round(rz), round(ry))
    # alcance y codo
    tw = S.head('hand' + sfx, c0); E = S.head('lowerarm' + sfx, c0); Sh = S.head('upperarm' + sfx, c0)
    err = (tw - (W0 + Vector((d['px'], d['py'], d['pz'])))).length; c += 50.0 * err ** 2; rep['err_alc'] = err
    u1 = (E - Sh).normalized(); u2 = (tw - E).normalized(); bend = math.degrees(math.acos(max(-1, min(1, u1.dot(u2))))); c += (max(25 - bend, 0) / 10) ** 2; rep['codo'] = round(bend)
    c += 0.3 * (d['swing'] / 90) ** 2 + 0.15 * (d['rho'] / 40) ** 2
    # holguras del brazo contra el torso y la barrena
    for (h, t, r, tt_) in (('upperarm', 'lowerarm', 1.9, True), ('lowerarm', 'hand', 1.6, True)):
        A = S.head(h + sfx, c0); B_ = S.head(t + sfx, c0)
        for tpar in ((0.5, 0.8, 1.0) if h == 'upperarm' else (0.25, 0.5, 0.8)):
            p = A.lerp(B_, tpar); hit = TT.find_nearest(p)
            if hit[0] is not None: c += 40.0 * max(r + 0.15 - hit[3], 0) ** 2; rep['hol_t'] = min(rep.get('hol_t', 9), hit[3] - r)
            if h == 'lowerarm' and tpar > 0.6: continue
            hit = DT.find_nearest(p)
            if hit[0] is not None: c += 40.0 * max(r + 0.15 - hit[3], 0) ** 2; rep['hol_d'] = min(rep.get('hol_d', 9), hit[3] - r)
    for hn in ('hand', 'index_01', 'pinky_01', 'thumb_01'):
        p = S.head(hn + sfx, c0); hit = TT.find_nearest(p)
        if hit[0] is not None: c += 60.0 * max(0.9 - hit[3], 0) ** 2
    if not ok: c += 20.0
    return c, rep

def es(f, x0, sig, gens, lam=26, mu=7, verbose=False):
    mean = x0.copy(); sg_ = sig.copy(); best = (1e18, x0.copy()); wts = np.log(mu + .5) - np.log(np.arange(1, mu + 1)); wts /= wts.sum()
    for g in range(gens):
        pop = [np.clip(mean + sg_ * np.random.randn(len(mean)), LO, HI) for _ in range(lam)]; cs = [f(p) for p in pop]; o = np.argsort(cs)
        if cs[o[0]] < best[0]: best = (cs[o[0]], pop[o[0]].copy())
        top = np.array([pop[i] for i in o[:mu]]); mean = (wts[:, None] * top).sum(axis=0); sd_ = top.std(axis=0)
        sg_ = np.maximum(0.65 * sg_ + 0.45 * sd_, sig * 0.04)
        if verbose and g % 40 == 0: print('[S] gen', g, 'mejor', round(best[0], 3), 'cost medio top', round(float(np.mean([cs[i] for i in o[:mu]])), 3))
    return best

# --- arranques aleatorios ---
CTR = (CA0 + CA1) / 2; C0 = Vector(CTR)
SIG0 = np.array([0.5, 0.5, 0.5, 25, 15, 12, 12, 12] + [12] * (len(SPEC) - 8), float)
cands = []; t0 = time.time(); rng = np.random.RandomState(3 if SIDE == 'l' else 5)
for k in range(2600):
    f = Vector(rng.randn(3)); f.normalize()
    if f.y > 0.3 or f.z > 0.55: continue
    q = Vector(rng.randn(3)); q = q - f * q.dot(f); q.normalize(); p = q
    Rh0 = Matrix((f.cross(p), f, p)).transposed()
    W0 = C0 - (f * 3.4 + p * 1.5)
    if (W0 - SHP).length > 25.5 or (W0 - SHP).length < 8: continue
    x = preset(); c, rep = cost(x, W0, Rh0); cands.append((c, k, W0, Rh0))
cands.sort(key=lambda t: t[0]); print('[S] muestreo', len(cands), 'validas', round(time.time() - t0), 's; mejores', [round(c[0], 1) for c in cands[:8]])
used = []; picks = []
for c in cands:
    if len(picks) >= NSTART: break
    fdir = c[3].col[1]
    if any((fdir - u).length < 0.5 for u in used): continue
    used.append(fdir); picks.append(c)
results = []
for c_, k, W0, Rh0 in picks:
    t1 = time.time(); f1 = lambda x: cost(x, W0, Rh0, False)[0]
    b1 = es(f1, preset(), SIG0, GENS)
    f2 = lambda x: cost(x, W0, Rh0, True)[0]
    b2 = es(f2, b1[1], SIG0 * 0.3, max(GENS // 3, 30))
    c, rep = cost(b2[1], W0, Rh0, True); results.append((c, b2[1], W0, Rh0, rep))
    print('[S] arranque', k, 'coste', round(c, 3), 'tiempo', round(time.time() - t1), 's', {kk: (round(vv, 2) if isinstance(vv, float) else vv) for kk, vv in rep.items()})
results.sort(key=lambda t: t[0]); c, x, W0, Rh0, rep = results[0]
json.dump({'side': SIDE, 'x': list(map(float, x)), 'W0': list(W0), 'Rh0': [list(r) for r in Rh0], 'coste': c, 'rep': {k: (list(v) if isinstance(v, tuple) else v) for k, v in rep.items()}, 'names': NAME}, open(OUTJ, 'w'))
print('[D] mejor', round(c, 3), 'guardado', OUTJ)
