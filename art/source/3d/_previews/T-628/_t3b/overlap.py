import bpy, sys, math, os
from mathutils import Vector
from mathutils.bvhtree import BVHTree
# uso: blender -b --python overlap.py -- <ext.glb> <int.glb> [tol_mm]
args = sys.argv[sys.argv.index('--') + 1:]
EXT, INT = args[0], args[1]
TOL = float(args[2]) / 1000 if len(args) > 2 else .002
bpy.ops.wm.read_factory_settings(use_empty=True)


def load(path):
    before = set(bpy.data.objects.keys())
    bpy.ops.import_scene.gltf(filepath=path)
    obs = [bpy.data.objects[k] for k in bpy.data.objects.keys() if k not in before]
    bpy.context.view_layer.update()
    verts = []; polys = []; own = []; nrm = []; samples = []
    for ob in obs:
        if ob.type != 'MESH':
            continue
        nm = ob.name
        if any(t in nm for t in ('_high', '_lod1', '_lod2')) or ob.hide_get() or ob.hide_viewport:
            continue
        me = ob.data; M = ob.matrix_world.copy(); R = M.to_3x3()
        b = len(verts)
        verts += [M @ v.co for v in me.vertices]
        for p in me.polygons:
            idx = [b + i for i in p.vertices]
            polys.append(idx); own.append(nm); nrm.append((R @ p.normal).normalized())
    return verts, polys, own, nrm


vE, pE, oE, nE = load(EXT)
vI, pI, oI, nI = load(INT)
bE = BVHTree.FromPolygons(vE, pE); bI = BVHTree.FromPolygons(vI, pI)


def pts_of(v, poly):
    vs = [v[i] for i in poly]
    c = sum(vs, Vector()) / len(vs)
    out = [c]
    for a in vs:
        out.append(c + (a - c) * .6)
    return out


def find(vA, pA, oA, nA, bB, oB, nB, tag):
    pairs = {}
    for fi, poly in enumerate(pA):
        n = nA[fi]
        hits = 0; who = {}
        pts = pts_of(vA, poly)
        for p in pts:
            loc, nn, idx, d = bB.find_nearest(p, TOL)
            if loc is None:
                continue
            # normal paralela (misma o contraria)
            if abs(n.dot(nB[idx])) > .995 and abs((p - loc).dot(nB[idx])) <= TOL:
                hits += 1; last = idx; who[oB[idx]] = who.get(oB[idx], 0) + 1
        if hits >= 2:
            k = (oA[fi], max(who, key=who.get))
            c = sum((vA[i] for i in poly), Vector()) / len(poly)
            area = 0
            pairs.setdefault(k, []).append((fi, tuple(round(x, 3) for x in c), tuple(round(x, 2) for x in n), 'op' if n.dot(nB[last]) < 0 else 'same'))
    return pairs


pe = find(vE, pE, oE, nE, bI, oI, nI, 'E')
pi = find(vI, pI, oI, nI, bE, oE, nE, 'I')
print('TOL mm', TOL * 1000)
print('EXT faces vs INT: %d pairs groups, %d faces' % (len(pe), sum(len(v) for v in pe.values())))
for k, v in sorted(pe.items(), key=lambda kv: -len(kv[1])):
    print('  E', k, len(v), v[:3])
print('INT faces vs EXT: %d groups, %d faces' % (len(pi), sum(len(v) for v in pi.values())))
for k, v in sorted(pi.items(), key=lambda kv: -len(kv[1])):
    print('  I', k, len(v), v[:3])

def kinds(P):
    c = {'same': 0, 'op': 0}
    for v in P.values():
        for f in v: c[f[3]] += 1
    return c
print('KINDS ext', kinds(pe), 'int', kinds(pi))
for k, v in pe.items():
    for f in v:
        if f[3] == 'same': print('SAME_E', k, f[1], f[2])
for k, v in pi.items():
    for f in v:
        if f[3] == 'same': print('SAME_I', k, f[1], f[2])
# ---- exposicion: cada cara coincidente, su espacio delante (1 mm) esta libre hasta d m?
vA = vE + vI; pA = pE + [[i + len(vE) for i in p] for p in pI]; oA = oE + oI; nA = nE + nI
bA = BVHTree.FromPolygons(vA, pA)
def expo(vv, poly, n):
    c = sum((vv[i] for i in poly), Vector()) / len(poly)
    best = None
    for p in pts_of(vv, poly):
        o = p + n * .001
        h = bA.ray_cast(o, n, 60)
        d = None if h[0] is None else h[3]
        best = d if best is None or (d is None) or (best is not None and d is not None and d > best) else best
        if d is None: best = None; break
    return best
def report(P, vv, pp, nn, side):
    for k, lst in P.items():
        for (fi, c, n, kind) in lst:
            if kind != 'same' and not ('--all' in args): continue
            d = expo(vv, pp[fi], nn[fi])
            print('EXPO', side, k, kind, c, n, 'libre' if d is None else '%.3f m' % d)
report(pe, vE, pE, nE, 'E')
