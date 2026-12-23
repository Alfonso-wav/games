# Tento v3.1 game mesh (T-037.A9) - 03 attributes: transfer hair/surface masks from Tento_high, add tip_color (FLOAT_COLOR, linear) and clump_id (INT) for fur_bake.py.
# blender -b tento_v31_game.blend --python this
import bpy, bmesh, math, random, time
import numpy as np
from mathutils import Vector, kdtree
t0 = time.time()
BLEND = r'.\art\source\3d\characters\tento_v31_game.blend'
hi = bpy.data.objects['Tento_high']; lo = bpy.data.objects['Tento_game']; mh, ml = hi.data, lo.data
nv = len(ml.vertices); P = np.empty(nv * 3, np.float32); ml.vertices.foreach_get('co', P); P = P.reshape(-1, 3)
Ph = np.empty(len(mh.vertices) * 3, np.float32); mh.vertices.foreach_get('co', Ph); Ph = Ph.reshape(-1, 3)
kd = kdtree.KDTree(len(Ph))
for i, p in enumerate(Ph): kd.insert(p, i)
kd.balance(); K = 6
nn = [[(i, d) for (_, i, d) in kd.find_n(Vector(p), K)] for p in P]   # smooth transfer: inverse-distance mean of 6 nearest high verts (~3 mm)
W = [np.array([1 / (d + 1e-4) for _, d in n]) for n in nn]; I = [np.array([i for i, _ in n]) for n in nn]
def xfer(vals):
    return np.array([(w * vals[i]).sum() / w.sum() for w, i in zip(W, I)], np.float32)
# 1) vertex groups (hair density/length drivers)
for g in hi.vertex_groups:
    vals = np.zeros(len(mh.vertices), np.float32)
    for v in mh.vertices:
        for ge in v.groups:
            if ge.group == g.index: vals[v.index] = ge.weight
    out = xfer(vals); vg = lo.vertex_groups.get(g.name) or lo.vertex_groups.new(name=g.name)
    for i in range(nv):
        if out[i] > 1e-3: vg.add([i], float(out[i]), 'REPLACE')
    print('ATTR vgroup', g.name, 'mean hi %.3f lo %.3f' % (vals.mean(), out.mean()))
# 2) surface masks (bald, bare, hand, crack, scar, wr, palm, snout, rub, lump ...)
for a in mh.attributes:
    if a.name.startswith('.') or a.name == 'position' or a.domain != 'POINT' or a.data_type not in ('FLOAT', 'INT', 'BOOLEAN'): 
        if not a.name.startswith('.') and a.name != 'position': print('ATTR skip', a.name, a.domain, a.data_type)
        continue
    vals = np.empty(len(mh.vertices), np.float32); a.data.foreach_get('value', vals)
    out = xfer(vals); na = ml.attributes.get(a.name) or ml.attributes.new(a.name, 'FLOAT', 'POINT'); na.data.foreach_set('value', out)
    print('ATTR mask', a.name, 'hi mean %.3f lo mean %.3f max %.2f' % (vals.mean(), out.mean(), out.max()))
# 3) tip_color: same colour logic as the tento_fur material (A8c/A8i), ramp top (tip), belly / dry earth / coal mixes, brown where matted. Linear RGB.
def lin(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]; return np.array([x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c])
def mr(v, a, b, c=0.0, d=1.0): t = np.clip((v - a) / (b - a), 0, 1); return c + t * (d - c)
x, y, z = P[:, 0], P[:, 1], P[:, 2]
tip = np.tile(lin('#454950'), (nv, 1))
bm_ = mr(y, -0.02, -0.20) * mr(z, 0.78, 0.55)
mix = lambda A, B, f: A * (1 - f[:, None]) + B * f[:, None]
tip = mix(tip, np.tile(lin('#34302E'), (nv, 1)), bm_)
tip = mix(tip, np.tile(lin('#3A332C'), (nv, 1)), mr(z, 0.45, 0.05, 0.0, 0.12))
md = np.zeros(nv, np.float32)
for v in ml.vertices:
    for ge in v.groups:
        if lo.vertex_groups[ge.group].name == 'matt_dens': md[v.index] = ge.weight
tip = mix(tip, np.tile(lin('#3E352C'), (nv, 1)), np.clip(md * 1.5, 0, 1) * 0.8)     # dirt-brown clumps where the matted system grows
ca = ml.color_attributes.get('tip_color') or ml.color_attributes.new('tip_color', 'FLOAT_COLOR', 'POINT')
rgba = np.concatenate([tip, np.ones((nv, 1))], 1).astype(np.float32); ca.data.foreach_set('color', rgba.ravel())
print('ATTR tip_color L-mean %.3f min %.3f max %.3f' % (tip.mean(), tip.min(), tip.max()))
# 4) clump_id: Poisson-ish seeds (min 0.03 m apart) among the surface verts, id = nearest seed (Voronoi cells = tuft size 3-4 cm); clump_rand = hash 0..1 of the id
random.seed(7); order = list(range(nv)); random.shuffle(order); R = 0.03; grid = {}; seeds = []
cell = lambda p: (int(p[0] // R), int(p[1] // R), int(p[2] // R))
for i in order:
    c = cell(P[i]); ok = True
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            for dz in (-1, 0, 1):
                for j in grid.get((c[0] + dx, c[1] + dy, c[2] + dz), ()):
                    if np.linalg.norm(P[i] - P[j]) < R: ok = False
    if ok: grid.setdefault(c, []).append(i); seeds.append(i)
ks = kdtree.KDTree(len(seeds))
for k, i in enumerate(seeds): ks.insert(Vector(P[i]), k)
ks.balance()
cid = np.array([ks.find(Vector(p))[1] for p in P], np.int32)
ci = ml.attributes.get('clump_id') or ml.attributes.new('clump_id', 'INT', 'POINT'); ci.data.foreach_set('value', cid)
rnd = np.array([((k * 2654435761) % 4294967296) / 4294967296.0 for k in range(len(seeds))], np.float32)
cr = ml.attributes.get('clump_rand') or ml.attributes.new('clump_rand', 'FLOAT', 'POINT'); cr.data.foreach_set('value', rnd[cid])
cnt = np.bincount(cid); print('ATTR clump_id: %d clumps, verts per clump mean %.1f min %d max %d' % (len(seeds), cnt.mean(), cnt.min(), cnt.max()))
bpy.ops.wm.save_as_mainfile(filepath=BLEND)
print('done', round(time.time() - t0, 1))
