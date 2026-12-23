# T-630.6c6 i06: pesos de los vertices del pezon del munon y angulo entre caras en REST y en POSE.
# blender -b --python i06_nubweights.py -- <blend>
import sys
sys.argv = sys.argv[:sys.argv.index('--') + 2]
exec(open("./art/source/3d/characters/_scripts/T-630.6c6/i01_diag.py", encoding='utf-8').read().split("cz = ob('v4_coraza'); print")[0])
bd = ob('TinyHuman_body'); pose('REST'); R = world(bd); pose('POSE'); W = world(bd); c = Vector((18.6, -12.9, 49.9))
arm = next(m.object for m in bd.modifiers if m.type == 'ARMATURE'); print('[P] huesos mano izq', [b.name for b in arm.data.bones if b.name.endswith('_l') and any(k in b.name for k in ('hand', 'thumb', 'index', 'middle', 'ring', 'pinky', 'meta'))])
A = Counter() if 'Counter' in globals() else {}
near = sorted((i for i in range(len(W)) if (W[i] - c).length < 5), key=lambda i: (W[i] - c).length)
for i in near:
    for g in bd.data.vertices[i].groups:
        n = bd.vertex_groups[g.group].name; A[n] = A.get(n, 0) + g.weight
print('[P] total', len(near), {k: round(v, 1) for k, v in sorted(A.items(), key=lambda t: -t[1])})
def ang_(P, S):
    m = 0
    F = {}
    for p in bd.data.polygons:
        if any(v in S for v in p.vertices):
            n = Vector()
            q = [P[v] for v in p.vertices]
            for k in range(1, len(q) - 1): n += (q[k] - q[0]).cross(q[k + 1] - q[0])
            for e in p.edge_keys: F.setdefault(e, []).append(n.normalized())
    return max(math.degrees(a[0].angle(a[1], 0)) for a in F.values() if len(a) == 2)
S = set(i for i in near if (W[i] - c).length < 1.2); print('[P] angulo max del pezon REST %.0f POSE %.0f' % (ang_(R, S), ang_(W, S)))
for i in near[:24]: print('[P]', i, 'REST', f1(R[i]), 'POSE', f1(W[i]), {bd.vertex_groups[g.group].name: round(g.weight, 2) for g in bd.data.vertices[i].groups if g.weight > .02})
