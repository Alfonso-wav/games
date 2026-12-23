# T-630.6c18 g18lib: piel (MB), medicion del grosor de dedo del guante en POSE. Radio = distancia del vertice al segmento de hueso posado.
import bpy
from mathutils import Vector, Matrix
FING = ('thumb', 'index', 'middle', 'ring', 'pinky')
sm = lambda t: (lambda u: u * u * (3 - 2 * u))(min(1.0, max(0.0, t)))
def seg_dist(p, a, b):
    ab = b - a; t = max(0.0, min(1.0, (p - a).dot(ab) / max(ab.length_squared, 1e-18))); return p - (a + ab * t), t
def chain(rig, f, side):
    bs = sorted([b for b in rig.data.bones if b.name.startswith(f + '_') and b.name.endswith('_' + side)], key=lambda b: b.name)
    return [(rig.matrix_world @ rig.pose.bones[b.name].head, rig.matrix_world @ rig.pose.bones[b.name].tail) for b in bs]
def vweights(o):
    names = {g.index: g.name for g in o.vertex_groups}; return [{names[g.group]: g.weight for g in v.groups} for v in o.data.vertices]
class Skin:
    """MB por hueso (mundo reposo -> mundo posado) y matriz por vertice."""
    def __init__(self, rig):
        self.rig = rig; self.MB = {b.name: rig.matrix_world @ rig.pose.bones[b.name].matrix @ b.matrix_local.inverted() @ rig.matrix_world.inverted() for b in rig.data.bones if b.use_deform}
        self.cache = {}
    def mat(self, w):
        w = {k: x for k, x in w.items() if k in self.MB}; s = sum(w.values()); key = tuple(sorted((k, round(x / s, 5)) for k, x in w.items()))
        if key not in self.cache:
            M = Matrix(((0, 0, 0, 0),) * 4)
            for k, x in key: M = M + self.MB[k] * x
            self.cache[key] = (M, M.inverted())
        return self.cache[key]
    def posed(self, o, W=None):
        W = W or vweights(o); return [self.mat(W[i])[0] @ (o.matrix_world @ v.co) for i, v in enumerate(o.data.vertices)]
    def to_rest(self, o, i, P, W):
        return o.matrix_world.inverted() @ (self.mat(W[i])[1] @ P)
def vchain(P, W, f, side, ref, nb=4):
    """Esqueleto del dedo sacado de la propia malla (los huesos no coinciden con el guante): PCA + centroides por tramo."""
    import numpy as np
    idx = [i for i in range(len(P)) if sum(x for k, x in W[i].items() if k.startswith(f + '_') and k.endswith('_' + side)) > .5]
    if len(idx) < 12: return []
    X = np.array([tuple(P[i]) for i in idx]); c = X.mean(0); u, s, vt = np.linalg.svd(X - c, full_matrices=False); e = vt[0]
    if np.dot(c - np.array(tuple(ref)), e) < 0: e = -e
    t = (X - c) @ e; lo, hi = np.percentile(t, 3), np.percentile(t, 97); cs = []
    for k in range(nb):
        a0, a1 = lo + (hi - lo) * k / nb, lo + (hi - lo) * (k + 1) / nb; m = (t >= a0) & (t <= a1)
        cs.append(Vector(tuple(X[m].mean(0))) if m.any() else Vector(tuple(c + e * (a0 + a1) / 2)))
    cs[-1] = cs[-1] + Vector(tuple(e)) * (hi - lo) / (2 * nb)
    return [(cs[k], cs[k + 1]) for k in range(nb - 1)]
def vchains(rig, gl, sk, W=None):
    W = W or vweights(gl); P = sk.posed(gl, W); out = {}
    for side in ('l', 'r'):
        ref = rig.matrix_world @ rig.pose.bones['hand_' + side].head
        for f in FING:
            ch = vchain(P, W, f, side, ref)
            if ch: out[(f, side)] = ch
    return out
def measure(gl, rig, sk, label, CHS=None):
    W = vweights(gl); P = sk.posed(gl, W); out = {}
    for side in ('l', 'r'):
        for f in FING:
            ch = CHS[(f, side)] if CHS and (f, side) in CHS else chain(rig, f, side)
            if not ch: continue
            R = []
            for i in range(len(P)):
                w = sum(x for k, x in W[i].items() if k.startswith(f + '_') and k.endswith('_' + side))
                if w < .5: continue
                R.append(min(seg_dist(P[i], a, b)[0].length for a, b in ch) * 1000)
            if R: R.sort(); out[f + side] = (R[len(R) // 2], R[int(len(R) * .9)], len(R))
    print('[R] %s radio de dedo en POSE (mm) mediana/p90/n:' % label, {k: (round(a, 2), round(b, 2), n) for k, (a, b, n) in out.items()})
    return out
