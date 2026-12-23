# Tento v3.1b rig (T-037.A9b, Bruno): neutral symmetric rest pose. Same bones, same weights, same UVs.
# blender -b tento_v31_game_rig.blend --python this     -> saves tento_v31_game_rig_b.blend
# Legs: both 0.46 m (hip joint -> ankle), hips at (+-0.17, 0.075, 0.50), feet flat and mirrored. Left leg = mirror of right.
# Method: per-bone affine (rotation about the bone + stretch along it + radial scale) blended with the CURRENT weights (LBS), then Taubin smoothing
# on the blend zones. Toes object / Tento_high follow (toes by group, high by displacement field of the 4 nearest game vertices).
import bpy, math, time, json
import numpy as np
from mathutils import Vector, Matrix, kdtree
D = './art/source/3d/characters'
OUT = D + '/tento_v31_game_rig_b.blend'
t0 = time.time()
V = Vector
ns = {'Vector': Vector, 'Matrix': Matrix, 'math': math, 'np': np, '__builtins__': __builtins__}
exec(open(D + '/_scripts/tento_v31c_geo.py', encoding='utf-8').read(), ns)
lo = bpy.data.objects['Tento_game']; toes = bpy.data.objects['Tento_toes']; hi = bpy.data.objects['Tento_high']; rig = bpy.data.objects['Tento_rig']
BONES = [b.name for b in rig.data.bones]
OLD = {b.name: (np.array(b.head_local), np.array(b.tail_local)) for b in rig.data.bones}

# ---------------- target leg geometry (right, then mirrored)
HIP_N = {-1: V((-0.17, 0.075, 0.50))}; ANK_N = {-1: V((-0.19, 0.0, 0.048))}
d = ANK_N[-1] - HIP_N[-1]; c = d.length; u = d / c
THIGH = 0.2455; SHIN = c + 0.0002 - THIGH   # leg = chord + 0.2 mm: knee ~3 deg (calibrate_v3 blocks > 4 deg), still a hint of knee for the IK pole
al = (THIGH ** 2 - SHIN ** 2 + c ** 2) / (2 * c); h = math.sqrt(max(THIGH ** 2 - al ** 2, 0))
fw = V((0, -1, 0)); fw = (fw - u * fw.dot(u)).normalized()
KNEE_N = {-1: HIP_N[-1] + u * al + fw * h}
for dct in (HIP_N, ANK_N, KNEE_N): dct[1] = V((-dct[-1].x, dct[-1].y, dct[-1].z))
FOOT_N = {-1: (ANK_N[-1], ns['FOOT'][-1][1]), 1: (ANK_N[1], V((-ns['FOOT'][-1][1].x, ns['FOOT'][-1][1].y, ns['FOOT'][-1][1].z)))}
FOOT_OLD = dict(ns['FOOT']); fb_old = {s: ns['foot_basis'](s) for s in (1, -1)}
ns['FOOT'] = FOOT_N; fb_new = {s: ns['foot_basis'](s) for s in (1, -1)}
NEW = {}
for s, side in ((1, 'Left'), (-1, 'Right')):
    tp = ns['toe_tips'](s); tb = sum((b for b, t in tp), V()) / 5; tt = sum((t for b, t in tp), V()) / 5
    NEW[side + 'UpperLeg'] = (np.array(HIP_N[s]), np.array(KNEE_N[s])); NEW[side + 'LowerLeg'] = (np.array(KNEE_N[s]), np.array(ANK_N[s]))
    NEW[side + 'Foot'] = (np.array(ANK_N[s]), np.array(tb)); NEW[side + 'Toes'] = (np.array(tb), np.array(tt))
print('NEW knee', [round(x, 4) for x in KNEE_N[-1]], 'leg', round((KNEE_N[-1] - HIP_N[-1]).length + (ANK_N[-1] - KNEE_N[-1]).length, 4))

# ---------------- weights
nv = len(lo.data.vertices); gi = {g.index: g.name for g in lo.vertex_groups}
W = {n: np.zeros(nv) for n in BONES}
for v in lo.data.vertices:
    for g in v.groups:
        n = gi[g.group]
        if n in W: W[n][v.index] = g.weight
P = np.empty(nv * 3, np.float32); lo.data.vertices.foreach_get('co', P); P = P.reshape(-1, 3).astype(np.float64); P0 = P.copy()

# ---------------- weight cleanup: the auto weights let the thigh bones drag the belly / flank (UpperLeg weight up to z 0.9). Fade the UpperLeg weight above the hip joint
# and give it to the non-leg bone the vertex already has (Hips below z 0.62, Spine above); at most 4 influences.
def sstep(x): x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)
W0 = {n: w.copy() for n, w in W.items()}
for s_, zh_ in (('Left', OLD['LeftUpperLeg'][0][2]), ('Right', OLD['RightUpperLeg'][0][2])):
    n = s_ + 'UpperLeg'; f = 1 - sstep((P[:, 2] - (zh_ - 0.02)) / 0.24); lost = W[n] * (1 - f); W[n] = W[n] * f
    tgt = np.where(P[:, 2] < 0.62, BONES.index('Hips'), BONES.index('Spine'))
    for i in np.nonzero(lost > 1e-6)[0]: W[BONES[tgt[i]]][i] += lost[i]
Wm_ = np.stack([W[n] for n in BONES], 1)
for i in range(nv):
    r = Wm_[i]
    if (r > 1e-4).sum() > 4: r[np.argsort(r)[:-4]] = 0
    Wm_[i] = r / r.sum()
for j, n in enumerate(BONES): W[n] = Wm_[:, j]
chg = np.zeros(nv, bool)
for n in BONES: chg |= np.abs(W[n] - W0[n]) > 1e-6
print('WEIGHT CLEAN verts changed', int(chg.sum()), 'max UpperLeg weight above z 0.62 now', round(float(max(W['LeftUpperLeg'][P[:, 2] > .62].max(), W['RightUpperLeg'][P[:, 2] > .62].max())), 3))
for j, n in enumerate(BONES):
    g = lo.vertex_groups[n]
    for i in np.nonzero(chg)[0]:
        if W[n][i] > 1e-4: g.add([int(i)], float(W[n][i]), 'REPLACE')
        elif W0[n][i] > 1e-4: g.remove([int(i)])

def seg_d(P, h_, t_):
    ab = t_ - h_; uu = np.clip(((P - h_) @ ab) / (ab @ ab), 0, 1); return np.linalg.norm(P - (h_ + uu[:, None] * ab), axis=1)
def frame(h_, t_):
    a = (t_ - h_); a = a / np.linalg.norm(a); x = np.array([1.0, 0, 0]); x = x - a * (x @ a); x /= np.linalg.norm(x); z = np.cross(x, a)
    return np.stack([x, a, z], 1)    # columns x, a, z

# radial measure (current): mean distance to axis of the vertices dominated by the bone
RAD = {}
for n in ('LeftUpperLeg', 'LeftLowerLeg', 'RightUpperLeg', 'RightLowerLeg'):
    m = W[n] > 0.9
    RAD[n] = float(seg_d(P[m], *OLD[n]).mean()) if m.any() else 0.0
print('RADII', {k: round(v, 4) for k, v in RAD.items()})
# atrophy in volume: left leg radial factor so that left/right radius ratio = 0.84 (thigh) / 0.80 (shin) -> only if it is not already thinner
RAT = {'UpperLeg': 0.84, 'LowerLeg': 0.80}
RF = {}
for part in ('UpperLeg', 'LowerLeg'):
    cur = RAD['Left' + part] / RAD['Right' + part]
    RF['Left' + part] = min(1.0, RAT[part] / cur); RF['Right' + part] = 1.0
print('RADIAL FACTORS', {k: round(v, 3) for k, v in RF.items()}, 'ratio now', {p: round(RAD['Left' + p] / RAD['Right' + p], 3) for p in ('UpperLeg', 'LowerLeg')})

def xform(n, Q):
    """new positions of points Q (N,3) under bone n"""
    ho, to = OLD[n]; hn, tn = NEW[n]
    if n.endswith('Foot') or n.endswith('Toes'):
        s = 1 if n.startswith('Left') else -1
        R = np.array(fb_new[s]) @ np.array(fb_old[s]).T
        return (Q - OLD[n.replace('Toes', 'Foot')][0]) @ R.T + np.array(FOOT_N[s][0])
    Fo, Fn = frame(ho, to), frame(hn, tn)
    lo_, ln_ = np.linalg.norm(to - ho), np.linalg.norm(tn - hn); r = RF[n]
    S = np.diag([r, ln_ / lo_, r])
    return (Q - ho) @ (Fn @ S @ Fo.T).T + hn

LEGB = [s + p for s in ('Left', 'Right') for p in ('UpperLeg', 'LowerLeg', 'Foot', 'Toes')]
def deform(Q, Wd):
    out = Q.copy(); tot = np.zeros(len(Q))
    for n in LEGB:
        w = Wd[n]
        if w.max() <= 1e-6: continue
        out += w[:, None] * (xform(n, Q) - Q); tot += w
    return out, tot
P1, tot = deform(P, W)
# ---------------- smoothing in the blend zones (Taubin)
nbr = [[] for _ in range(nv)]
for e in lo.data.edges: a_, b_ = e.vertices; nbr[a_].append(b_); nbr[b_].append(a_)
mask = np.zeros(nv)
for s in ('Left', 'Right'):
    sl = sum(W[s + p] for p in ('UpperLeg', 'LowerLeg', 'Foot', 'Toes'))
    mask = np.maximum(mask, 4 * sl * (1 - sl)); mask = np.maximum(mask, 2 * np.minimum(W[s + 'UpperLeg'], W[s + 'LowerLeg']) * 2)
    mask = np.maximum(mask, 4 * np.minimum(W[s + 'LowerLeg'], W[s + 'Foot']))
mask = np.clip(mask, 0, 1)
for _ in range(3): mask = np.maximum(mask, np.array([mask[nbr[i]].max() if nbr[i] else mask[i] for i in range(nv)]) * 0.9)   # dilate the blend zone
def lap(Q):
    N = np.array([Q[nbr[i]].mean(0) if nbr[i] else Q[i] for i in range(nv)]); return N - Q
Dd = P1 - P0                                       # diffuse the DISPLACEMENT in the blend zone (keeps the surface detail, removes creases)
for it in range(14): Dd = Dd + 0.6 * mask[:, None] * lap(Dd)
P1 = P0 + Dd
mask = mask * np.clip(np.linalg.norm(P1 - P0, axis=1) / 0.01, 0, 1)   # Taubin only where the deformation actually moved the skin
def lap(Q):
    N = np.array([Q[nbr[i]].mean(0) if nbr[i] else Q[i] for i in range(nv)]); return N - Q
Pq = P1.copy()
for it in range(4):
    Pq = Pq + 0.5 * mask[:, None] * lap(Pq); Pq = Pq - 0.53 * mask[:, None] * lap(Pq)
P2 = Pq
disp = P2 - P0
print('DISP max', round(float(np.linalg.norm(disp, axis=1).max()), 4), 'verts moved >1mm', int((np.linalg.norm(disp, axis=1) > 0.001).sum()), 'smoothed verts', int((mask > 0.05).sum()))
# edge stretch report (left/right leg)
E = np.array([e.vertices[:] for e in lo.data.edges]); l0 = np.linalg.norm(P0[E[:, 0]] - P0[E[:, 1]], axis=1); l1 = np.linalg.norm(P2[E[:, 0]] - P2[E[:, 1]], axis=1)
ra = l1 / np.maximum(l0, 1e-9); mm = (mask[E[:, 0]] > 0.05) | (W['LeftLowerLeg'][E[:, 0]] > 0.5) | (W['LeftUpperLeg'][E[:, 0]] > 0.5)
print('EDGE ratio new/old in leg zone: p1 %.2f p50 %.2f p99 %.2f' % tuple(np.percentile(ra[mm], [1, 50, 99])))
lo.data.vertices.foreach_set('co', P2.astype(np.float32).ravel()); lo.data.update()

# ---------------- toes object (rigid by group)
tn_ = len(toes.data.vertices); T = np.empty(tn_ * 3, np.float32); toes.data.vertices.foreach_get('co', T); T = T.reshape(-1, 3).astype(np.float64)
gname = {g.index: g.name for g in toes.vertex_groups}
for i, v in enumerate(toes.data.vertices):
    nme = max(((gname[g.group], g.weight) for g in v.groups), key=lambda x: x[1])[0]
    T[i] = xform(nme, T[i:i + 1])[0]
toes.data.vertices.foreach_set('co', T.astype(np.float32).ravel()); toes.data.update()

# ---------------- high (displacement field from the 4 nearest game vertices, inverse distance)
kd = kdtree.KDTree(nv)
for i in range(nv): kd.insert(P0[i], i)
kd.balance()
nh = len(hi.data.vertices); H = np.empty(nh * 3, np.float32); hi.data.vertices.foreach_get('co', H); H = H.reshape(-1, 3).astype(np.float64)
Hd = np.zeros_like(H); moved = np.linalg.norm(disp, axis=1) > 1e-6
for i in range(nh):
    r = kd.find_n(H[i], 4); ww = np.array([1.0 / (dd + 2e-3) for _, _, dd in r]); ww /= ww.sum()
    Hd[i] = sum(w_ * disp[idx] for w_, (_, idx, _) in zip(ww, r))
hi.data.vertices.foreach_set('co', (H + Hd).astype(np.float32).ravel()); hi.data.update()

# ---------------- bones
bpy.context.view_layer.objects.active = rig; rig.select_set(True); bpy.ops.object.mode_set(mode='EDIT'); eb = rig.data.edit_bones
for n in ('Left', 'Right'):
    pass
for n in LEGB:
    e = eb[n]; e.head = V(NEW[n][0]); e.tail = V(NEW[n][1]); e.roll = 0.0
for n in LEGB:
    e = eb[n]; e.head = V(NEW[n][0]); e.tail = V(NEW[n][1]); e.roll = 0.0
bpy.ops.object.mode_set(mode='OBJECT')
# report
for s in ('Left', 'Right'):
    b = rig.data.bones; hh, kk, aa = b[s + 'UpperLeg'].head_local, b[s + 'LowerLeg'].head_local, b[s + 'Foot'].head_local
    print('LEG', s, 'thigh %.4f shin %.4f total %.4f' % ((kk - hh).length, (aa - kk).length, (kk - hh).length + (aa - kk).length), 'hip', tuple(round(x, 3) for x in hh), 'ankle', tuple(round(x, 3) for x in aa))
bpy.ops.wm.save_as_mainfile(filepath=OUT)
json.dump({'hip': {str(k): list(v) for k, v in HIP_N.items()}, 'knee': {str(k): list(v) for k, v in KNEE_N.items()}, 'ankle': {str(k): list(v) for k, v in ANK_N.items()},
           'foot_old': {str(k): [list(v[0]), list(v[1])] for k, v in FOOT_OLD.items()}, 'foot_new': {str(k): [list(v[0]), list(v[1])] for k, v in FOOT_N.items()},
           'radial': RF, 'old': {k: [list(a), list(b)] for k, (a, b) in OLD.items()}, 'new': {k: [list(a), list(b)] for k, (a, b) in NEW.items()}}, open(D + '/_scripts/tento_v31b_rig_xform.json', 'w'), indent=1, default=float)
print('DONE', round(time.time() - t0, 1), 's')
