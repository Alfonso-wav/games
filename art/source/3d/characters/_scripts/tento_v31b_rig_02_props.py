# Tento v3.1b rig (T-037.A9b, Bruno): applies the neutral-leg deformation of tento_v31b_rig_01_neutral.py to the accessory props (splint, harness, tag...).
# blender -b tento_v31_props.blend --python this   -> saves tento_v31b_props.blend (the original props blend stays untouched)
# Same maths as 01 (per-bone affine + same UpperLeg weight cleanup), no smoothing: rods and straps stay rigid.
import bpy, json, math
import numpy as np
D = './art/source/3d/characters'
J = json.load(open(D + '/_scripts/tento_v31b_rig_xform.json', encoding='utf-8'))
OLD = {k: (np.array(v[0]), np.array(v[1])) for k, v in J['old'].items()}; NEW = {k: (np.array(v[0]), np.array(v[1])) for k, v in J['new'].items()}; RF = J['radial']
def basis_(ydir, znorm):
    y = np.array(ydir, float); y /= np.linalg.norm(y); z = np.array(znorm, float); z = z - y * (z @ y); z /= np.linalg.norm(z); x = np.cross(y, z); x /= np.linalg.norm(x)
    return np.stack([x, y, z], 1)
FO = {int(k): (np.array(v[0]), np.array(v[1])) for k, v in J['foot_old'].items()}; FN = {int(k): (np.array(v[0]), np.array(v[1])) for k, v in J['foot_new'].items()}
fbo = {s: basis_(FO[s][1], (0, 0, 1)) for s in FO}; fbn = {s: basis_(FN[s][1], (0, 0, 1)) for s in FN}
def frame(h_, t_):
    a = (t_ - h_); a = a / np.linalg.norm(a); x = np.array([1.0, 0, 0]); x = x - a * (x @ a); x /= np.linalg.norm(x); z = np.cross(x, a); return np.stack([x, a, z], 1)
def xform(n, Q):
    ho, to = OLD[n]; hn, tn = NEW[n]
    if n.endswith('Foot') or n.endswith('Toes'):
        s = 1 if n.startswith('Left') else -1; R = fbn[s] @ fbo[s].T
        return (Q - OLD[n.replace('Toes', 'Foot')][0]) @ R.T + FN[s][0]
    Fo, Fn = frame(ho, to), frame(hn, tn); r = RF[n]; S = np.diag([r, np.linalg.norm(tn - hn) / np.linalg.norm(to - ho), r])
    return (Q - ho) @ (Fn @ S @ Fo.T).T + hn
LEGB = list(NEW.keys()); BASE = ['Hips', 'Spine']
def sstep(x): x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)
for ob in [o for o in bpy.data.objects if o.type == 'MESH']:
    names = [g.name for g in ob.vertex_groups]
    if not any(n in LEGB for n in names): print('PROPS skip (no leg weights)', ob.name); continue
    nv = len(ob.data.vertices); P = np.empty(nv * 3, np.float32); ob.data.vertices.foreach_get('co', P); P = P.reshape(-1, 3).astype(np.float64)
    gi = {g.index: g.name for g in ob.vertex_groups}; W = {n: np.zeros(nv) for n in names}
    for v in ob.data.vertices:
        for g in v.groups: W[gi[g.group]][v.index] = g.weight
    W0 = {n: w.copy() for n, w in W.items()}
    for s_ in ('Left', 'Right'):
        n = s_ + 'UpperLeg'
        if n not in W: continue
        zh = OLD[n][0][2]; f = 1 - sstep((P[:, 2] - (zh - 0.02)) / 0.24); lost = W[n] * (1 - f); W[n] = W[n] * f
        for b in BASE:
            W.setdefault(b, np.zeros(nv))
        tgt = np.where(P[:, 2] < 0.62, 0, 1)
        for i in np.nonzero(lost > 1e-6)[0]: W[BASE[tgt[i]]][i] += lost[i]
    allp = list(W.keys()); M = np.stack([W[n] for n in allp], 1)
    for i in range(nv):
        r = M[i]
        if (r > 1e-4).sum() > 4: r[np.argsort(r)[:-4]] = 0
        s = r.sum(); M[i] = r / s if s > 0 else r
    for j, n in enumerate(allp): W[n] = M[:, j]
    out = P.copy()
    for n in LEGB:
        if n in W and W[n].max() > 1e-6: out += W[n][:, None] * (xform(n, P) - P)
    for n in allp:
        g = ob.vertex_groups.get(n) or ob.vertex_groups.new(name=n)
        for i in range(nv):
            if abs(W[n][i] - W0.get(n, np.zeros(nv))[i]) > 1e-6:
                if W[n][i] > 1e-4: g.add([i], float(W[n][i]), 'REPLACE')
                elif n in W0 and W0[n][i] > 1e-4: g.remove([i])
    ob.data.vertices.foreach_set('co', out.astype(np.float32).ravel()); ob.data.update()
    print('PROPS', ob.name, 'moved verts', int((np.linalg.norm(out - P, axis=1) > 1e-3).sum()), 'max', round(float(np.linalg.norm(out - P, axis=1).max()), 3))
KEEP = json.load(open(D + '/_scripts/tento_v31_props_objects.json', encoding='utf-8'))['objects']
for ob in [o for o in bpy.data.objects if o.type == 'MESH' and o.name not in KEEP]:   # body copies (Tento_game / Tento_toes) live in the rig blend, not here
    print('PROPS drop body copy', ob.name); bpy.data.objects.remove(ob, do_unlink=True)
bpy.ops.wm.save_as_mainfile(filepath=D + '/tento_v31b_props.blend')
