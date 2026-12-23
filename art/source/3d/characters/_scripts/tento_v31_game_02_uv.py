# Tento v3.1 game mesh (T-037.A9) - 02 UV: auto seams (limb rings + MST of cuts on the back side), angle-based unwrap, uniform texel density, pack with margin.
# blender -b tento_v31_game.blend --python this   (env RES=2048, PX=6 margin px)
import bpy, bmesh, heapq, math, os, time
import numpy as np
from mathutils import Vector
t0 = time.time(); RES = int(os.environ.get('RES', '2048')); PX = float(os.environ.get('PX', '6'))
BLEND = r'.\art\source\3d\characters\tento_v31_game.blend'
lo = bpy.data.objects['Tento_game']; me = lo.data
bpy.context.view_layer.objects.active = lo
bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table(); bm.edges.ensure_lookup_table(); bm.faces.ensure_lookup_table()
bm.normal_update()
FRONT = Vector((0, -1, 0.25)).normalized()
def ecost(e):
    a, b = e.verts; n = (a.normal + b.normal).normalized(); m = 1 + 3 * max(0.0, n.dot(FRONT))   # seams prefer back / underside
    return (a.co - b.co).length * m
def dijkstra(srcs, allowed=None):
    d = {v.index: 0.0 for v in srcs}; prev = {}; pq = [(0.0, v.index) for v in srcs]; heapq.heapify(pq)
    while pq:
        dv, i = heapq.heappop(pq)
        if dv > d.get(i, 1e18): continue
        for e in bm.verts[i].link_edges:
            j = e.other_vert(bm.verts[i]).index; nd = dv + ecost(e)
            if nd < d.get(j, 1e18): d[j] = nd; prev[j] = (i, e); heapq.heappush(pq, (nd, j))
    return d, prev
def path_edges(prev, j):
    out = []
    while j in prev: i, e = prev[j]; out.append(e); j = i
    return out
# --- regions from position (character: facing -Y, +X left, hip z .46-.5, belly hem .365, shoulder shelf 1.075)
def isarm(v): return abs(v.co.x) > 0.315 and 0.55 < v.co.z < 1.0
def isleg(v): return v.co.z < 0.40 and abs(v.co.x) > 0.06 and v.co.y < 0.30
arm = {s: {v.index for v in bm.verts if isarm(v) and (v.co.x > 0) == (s > 0)} for s in (1, -1)}
leg = {s: {v.index for v in bm.verts if isleg(v) and (v.co.x > 0) == (s > 0)} for s in (1, -1)}
def keep_largest(S):
    S = set(S); best = set()
    while S:
        st = [next(iter(S))]; comp = set(st); S -= comp
        while st:
            i = st.pop()
            for e in bm.verts[i].link_edges:
                j = e.other_vert(bm.verts[i]).index
                if j in S: S.discard(j); comp.add(j); st.append(j)
        if len(comp) > len(best): best = comp
    return best
regions = {}
for s in (1, -1): regions['arm%+d' % s] = keep_largest(arm[s]); regions['leg%+d' % s] = keep_largest(leg[s])
seam = set()
rings = {}
for k, S in regions.items():
    ring = set()
    for i in S:
        for e in bm.verts[i].link_edges:
            if e.other_vert(bm.verts[i]).index not in S: seam.add(e.index)
    rv = {bm.edges[ei].verts[0].index for ei in seam} | {bm.edges[ei].verts[1].index for ei in seam}
    rings[k] = {i for i in rv if i in S} or set(); print('UV region', k, 'verts', len(S))
# limb ring = verts of the region touching outside (re-derive per region)
ringv = {}
for k, S in regions.items():
    ringv[k] = {i for i in S if any(e.other_vert(bm.verts[i]).index not in S for e in bm.verts[i].link_edges)}
    # slit: farthest vertex from ring inside region -> back to ring
    d, prev = dijkstra([bm.verts[i] for i in ringv[k]])
    tip = max(S, key=lambda i: d.get(i, 0)); 
    for e in path_edges(prev, tip): seam.add(e.index)
    print('UV', k, 'ring', len(ringv[k]), 'slit tip', tuple(round(c, 2) for c in bm.verts[tip].co), 'len', round(d[tip], 2))
# terminals: 4 rings + nose tip + tail tip; MST of shortest paths between them (outside the limbs preferred automatically)
nose = min(bm.verts, key=lambda v: v.co.y).index
tail = max((v for v in bm.verts if v.co.z < 0.5 and abs(v.co.x) < 0.12), key=lambda v: v.co.y).index
terms = {k: ringv[k] for k in ringv}; terms['nose'] = {nose}; terms['tail'] = {tail}
names = list(terms); pair = {}
for a in names:
    d, prev = dijkstra([bm.verts[i] for i in terms[a]])
    for b in names:
        if a < b:
            j = min(terms[b], key=lambda i: d.get(i, 1e18)); pair[(a, b)] = (d[j], path_edges(prev, j))
inT = {names[0]}; 
while len(inT) < len(names):
    best = min(((p, v) for p, v in pair.items() if (p[0] in inT) != (p[1] in inT)), key=lambda t: t[1][0])
    for e in best[1][1]: seam.add(e.index)
    inT |= set(best[0]); print('UV cut', best[0], round(best[1][0], 2), 'edges', len(best[1][1]))
for ei in seam: bm.edges[ei].seam = True
print('UV seam edges', len(seam), 'verts', len(bm.verts))
bm.to_mesh(me); bm.free()
# --- unwrap + uniform density + pack
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
for l in list(me.uv_layers): pass
if not me.uv_layers: me.uv_layers.new(name='UVMap')
ANG = float(os.environ.get('ANG', '55'))
if os.environ.get('MODE', 'smart') == 'smart':
    # smart project makes near-planar islands; their borders become seams, then a real unwrap relaxes each island
    bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.mark_seam(clear=True)
    bpy.ops.uv.smart_project(angle_limit=math.radians(ANG), margin_method='ADD', rotate_method='AXIS_ALIGNED', island_margin=0.0, area_weight=0.0, correct_aspect=True, scale_to_bounds=False)
    bpy.ops.uv.seams_from_islands(mark_seams=True, mark_sharp=False)
bpy.ops.uv.unwrap(method='CONFORMAL' if os.environ.get('CONF') else 'ANGLE_BASED', margin=0.0, fill_holes=True, correct_aspect=True)
bpy.ops.uv.average_islands_scale()
margin = PX / RES
bpy.ops.uv.pack_islands(udim_source='CLOSEST_UDIM', rotate=True, margin_method='ADD', margin=margin, shape_method='CONCAVE')
bpy.ops.object.mode_set(mode='OBJECT')
print('unwrap+pack time', round(time.time() - t0, 1))
# --- report
bm = bmesh.new(); bm.from_mesh(me); uv = bm.loops.layers.uv.active
ar3 = np.array([f.calc_area() for f in bm.faces])
aruv = np.array([abs(sum((l[uv].uv.x * l.link_loop_next[uv].uv.y - l.link_loop_next[uv].uv.x * l[uv].uv.y) for l in f.loops)) / 2 for f in bm.faces])
td = np.sqrt(aruv / ar3) * RES   # texels per metre
print('UV texel density px/m: median %.0f  p5 %.0f  p95 %.0f  cv %.3f' % (np.median(td), np.percentile(td, 5), np.percentile(td, 95), td.std() / td.mean()))
seen = set(); isl = []
for f0 in bm.faces:
    if f0.index in seen: continue
    st = [f0]; seen.add(f0.index); n = 0
    while st:
        f = st.pop(); n += 1
        for e in f.edges:
            if e.seam: continue
            for g in e.link_faces:
                if g.index not in seen: seen.add(g.index); st.append(g)
    isl.append(n)
print('UV islands', len(isl), 'faces in the 3 biggest', sorted(isl)[-3:], 'islands < 10 faces', sum(1 for n in isl if n < 10))
print('UV coverage (sum uv area) %.3f' % aruv.sum())
uvs = np.array([l[uv].uv[:] for f in bm.faces for l in f.loops]); print('UV range', uvs.min(0), uvs.max(0))
# overlap test: rasterise each face id at 1024 and count texels hit by 2+ faces
R = 1024; cnt = np.zeros((R, R), np.uint8)
def raster(tri):
    (x0, y0), (x1, y1), (x2, y2) = [(p[0] * R, p[1] * R) for p in tri]
    xmin, xmax = int(math.floor(min(x0, x1, x2))), int(math.ceil(max(x0, x1, x2))); ymin, ymax = int(math.floor(min(y0, y1, y2))), int(math.ceil(max(y0, y1, y2)))
    xs, ys = np.meshgrid(np.arange(max(xmin, 0), min(xmax, R)) + 0.5, np.arange(max(ymin, 0), min(ymax, R)) + 0.5)
    den = (y1 - y2) * (x0 - x2) + (x2 - x1) * (y0 - y2)
    if abs(den) < 1e-12: return
    a = ((y1 - y2) * (xs - x2) + (x2 - x1) * (ys - y2)) / den; b = ((y2 - y0) * (xs - x2) + (x0 - x2) * (ys - y2)) / den; c = 1 - a - b
    m = (a > 0.02) & (b > 0.02) & (c > 0.02)    # strict interior: shared edges do not count
    cnt[max(ymin, 0):max(ymin, 0) + m.shape[0], max(xmin, 0):max(xmin, 0) + m.shape[1]] += m.astype(np.uint8)
for f in bm.faces:
    p = [l[uv].uv for l in f.loops]; raster([p[0], p[1], p[2]]); raster([p[0], p[2], p[3]]) if len(p) == 4 else None
print('UV overlap texels (>=2 faces) at 1024:', int((cnt >= 2).sum()), 'of covered', int((cnt >= 1).sum()))
bm.free()
bpy.ops.wm.save_as_mainfile(filepath=BLEND)
print('done', round(time.time() - t0, 1))
