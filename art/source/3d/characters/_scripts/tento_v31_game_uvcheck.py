# UV check at final res: overlaps (a texel inside 2+ faces) and island gap (< GAP px between different islands). blender -b file --python this -- [res=2048] [gap=4]
import bpy, bmesh, sys, math, numpy as np
a = sys.argv[sys.argv.index('--')+1:]; R = int(a[0]) if a else 2048; GAP = int(a[1]) if len(a) > 1 else 4
me = bpy.data.objects['Tento_game'].data; bm = bmesh.new(); bm.from_mesh(me); uv = bm.loops.layers.uv.active
# islands = faces connected through edges whose UVs coincide on both sides
def key(l): return (round(l[uv].uv.x, 5), round(l[uv].uv.y, 5))
isl = {}; cur = 0
for f0 in bm.faces:
    if f0.index in isl: continue
    st = [f0]; isl[f0.index] = cur
    while st:
        f = st.pop()
        for l in f.loops:
            e = l.edge
            for g in e.link_faces:
                if g.index in isl: continue
                lg = next(x for x in g.loops if x.edge == e)
                if {key(l), key(l.link_loop_next)} == {key(lg), key(lg.link_loop_next)}: isl[g.index] = cur; st.append(g)
    cur += 1
ids = np.zeros((R, R), np.int32); cnt = np.zeros((R, R), np.uint8)
def raster(tri, fid):
    P = [(p[0] * R, p[1] * R) for p in tri]; (x0, y0), (x1, y1), (x2, y2) = P
    xmin, xmax = max(int(math.floor(min(x0, x1, x2))), 0), min(int(math.ceil(max(x0, x1, x2))), R); ymin, ymax = max(int(math.floor(min(y0, y1, y2))), 0), min(int(math.ceil(max(y0, y1, y2))), R)
    if xmax <= xmin or ymax <= ymin: return
    xs, ys = np.meshgrid(np.arange(xmin, xmax) + 0.5, np.arange(ymin, ymax) + 0.5)
    den = (y1 - y2) * (x0 - x2) + (x2 - x1) * (y0 - y2)
    if abs(den) < 1e-12: return
    al = ((y1 - y2) * (xs - x2) + (x2 - x1) * (ys - y2)) / den; be = ((y2 - y0) * (xs - x2) + (x0 - x2) * (ys - y2)) / den; ga = 1 - al - be
    m = (al > 0.05) & (be > 0.05) & (ga > 0.05)      # interior with a small tolerance: edges shared inside an island do not count
    sl = (slice(ymin, ymax), slice(xmin, xmax)); cnt[sl] += m.astype(np.uint8); ids[sl][m] = isl[fid] + 1
for f in bm.faces:
    p = [l[uv].uv for l in f.loops]; raster((p[0], p[1], p[2]), f.index)
    if len(p) == 4: raster((p[0], p[2], p[3]), f.index)
print('UVCHK overlaps: texels in 2+ faces (interior):', int((cnt >= 2).sum()), '| covered', int((cnt >= 1).sum()), '| islands', cur)
bad = np.zeros((R, R), bool)
for dx in range(-GAP + 1, GAP):
    for dy in range(-GAP + 1, GAP):
        if dx == 0 and dy == 0: continue
        sh = np.roll(np.roll(ids, dx, 1), dy, 0); bad |= (ids > 0) & (sh > 0) & (ids != sh)
print('UVCHK texels closer than %d px to another island: %d' % (GAP, int(bad.sum())))
sel = np.argwhere(ids > 0); print('UVCHK uv bbox px', sel.min(0), sel.max(0))
sg = {}
for f in bm.faces:
    s = sum(l[uv].uv.x * l.link_loop_next[uv].uv.y - l.link_loop_next[uv].uv.x * l[uv].uv.y for l in f.loops); sg[f.index] = s
import collections
maj = collections.defaultdict(lambda: [0, 0])
for fi, s in sg.items(): maj[isl[fi]][0 if s > 0 else 1] += 1
flip = [(i, c) for i, c in maj.items() if c[0] and c[1]]; print('UVCHK islands with mixed winding (folds):', len(flip), flip[:6])
fl = [fi for fi, s in sg.items() if (s > 0) != (maj[isl[fi]][0] >= maj[isl[fi]][1])]; print('UVCHK folded faces', len(fl), [tuple(round(c, 2) for c in bm.faces[fi].calc_center_median()) for fi in fl[:6]])
