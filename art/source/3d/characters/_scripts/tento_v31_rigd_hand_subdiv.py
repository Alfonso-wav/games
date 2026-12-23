# tento_v31_rigd_hand_subdiv.py (T-079p / Bruno): rig_c -> rig_d, subdivide 1 level only hand faces (both hands),
# PN-triangle (cubic Bezier) midpoints so the silhouette rounds, weights by Data Transfer from the untouched mesh,
# max 4 deform influences, sum 1. UV/attributes interpolate in bmesh (no new seams). rig_c is NOT saved.
#   blender -b tento_v31_game_rig_c.blend --python this   -> saves tento_v31_game_rig_d.blend
import bpy, bmesh, numpy as np, sys
from mathutils.bvhtree import BVHTree
from mathutils import interpolate
P_=lambda *a: print(*a, flush=True)
from mathutils import Vector
D = './art/source/3d/characters/'
TH = 0.50   # hand weight threshold for face selection (any vertex of the face)
ob = bpy.data.objects['Tento_game']; me = ob.data
gn = {g.index: g.name for g in ob.vertex_groups}
hand = np.zeros(len(me.vertices))
for v in me.vertices:
    for g in v.groups:
        if gn[g.group] in ('LeftHand', 'RightHand'): hand[v.index] = max(hand[v.index], g.weight)
snout0 = np.zeros(len(me.vertices), np.float32); me.attributes['snout'].data.foreach_get('value', snout0)
tri0 = sum(len(p.vertices) - 2 for p in me.polygons); uvarea0 = 0
# reference copy for Data Transfer (original topology + weights)
# particle systems off during edit (restored at end; hair data kept)
psm = [m for m in ob.modifiers if m.type == 'PARTICLE_SYSTEM']; psvis = [(m.show_viewport, m.show_render) for m in psm]
for m in psm: m.show_viewport = False; m.show_render = False
P_('particle mods disabled', len(psm), 'shape keys', me.shape_keys)
bones = {b.name for b in bpy.data.objects['Tento_rig'].data.bones}
bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table(); bm.faces.ensure_lookup_table()
dl = bm.verts.layers.deform.verify()
# triangulated reference of the untouched mesh for BVH weight transfer
rbm = bm.copy(); rbm.verts.ensure_lookup_table()
tris = bmesh.ops.triangulate(rbm, faces=rbm.faces[:])['faces']; rbm.verts.ensure_lookup_table()
rbm.faces.ensure_lookup_table(); rdl = rbm.verts.layers.deform.active
bvh = BVHTree.FromBMesh(rbm)
P_('phase: ref built', len(rbm.verts), len(rbm.faces))
sel = [f for f in bm.faces if max(hand[v.index] for v in f.verts) >= TH]
print('hand faces', len(sel), 'of', len(bm.faces))
selset = set(f.index for f in sel)
edges = list({e for f in sel for e in f.edges})
# PN midpoints from ORIGINAL positions/normals
P = {v.index: v.co.copy() for v in bm.verts}; N = {v.index: v.normal.copy() for v in bm.verts}
def pn_mid(e):
    a, b = e.verts; pa, pb, na, nb = P[a.index], P[b.index], N[a.index], N[b.index]
    wab = (pb - pa).dot(na); wba = (pa - pb).dot(nb)
    bab = (2 * pa + pb - wab * na) / 3; bba = (2 * pb + pa - wba * nb) / 3
    return (pa + 3 * bab + 3 * bba + pb) / 8, (pa + pb) / 2
# boundary fade: edges touching a non-selected face (or open) get offset 0; interior edges fade in over 2 vertex rings
bnd_e = {e for e in edges if any(f.index not in selset for f in e.link_faces) or len(e.link_faces) < 2}
depth = {v.index: 0 for e in bnd_e for v in e.verts}; front = [v for v in bm.verts if v.index in depth]; k = 0
while front:
    k += 1; nxt = []
    for v in front:
        for e in v.link_edges:
            if e in bnd_e or e not in edges: continue
            w = e.other_vert(v)
            if w.index not in depth: depth[w.index] = k; nxt.append(w)
    front = nxt
def fade(e): return 0.0 if e in bnd_e else min(1.0, (depth.get(e.verts[0].index, 3) + depth.get(e.verts[1].index, 3)) / 4.0)
off = {e.index: (pn_mid(e)[0] - pn_mid(e)[1]) * fade(e) for e in edges}
P_('boundary edges', len(bnd_e), 'depth max', max(depth.values()) if depth else 0)
nv0 = len(bm.verts)
key = lambda c: (round(c.x, 5), round(c.y, 5), round(c.z, 5))
midmap = {key((P[e.verts[0].index] + P[e.verts[1].index]) / 2): off[e.index] for e in edges}
bmesh.ops.subdivide_edges(bm, edges=edges, cuts=1, use_grid_fill=True, use_single_edge=False, use_only_quads=False)
bm.verts.index_update(); bm.verts.ensure_lookup_table()
newv = [v for v in bm.verts if v.index >= nv0]
offv = {}
for v in newv:
    k = key(v.co)
    if k in midmap: offv[v.index] = midmap[k]
nface = 0
for v in newv:
    if v.index in offv: continue
    nb = [e.other_vert(v) for e in v.link_edges]; os_ = [offv[n.index] for n in nb if n.index in offv]
    if os_: offv[v.index] = sum(os_, Vector()) / len(os_); nface += 1
pos0 = {v.index: v.co.copy() for v in newv}   # pre-offset positions (on original surface)
for v in newv:
    if v.index in offv: v.co += offv[v.index]
print('new verts', len(newv), 'face centres', nface, 'unmoved', len([v for v in newv if v.index not in offv]))
P_('phase: subdivided')
# weights by BVH + barycentric on the triangulated reference
def tri_w(co):
    loc, nrm, fi, dist = bvh.find_nearest(co)
    f = rbm.faces[fi]; vs = list(f.verts)
    bw = interpolate.poly_3d_calc([v.co for v in vs], loc)
    acc = {}; sv = sum(float(snout0[v.index]) * w for v, w in zip(vs, bw))
    for v, w in zip(vs, bw):
        for gi, gw in v[rdl].items(): acc[gi] = acc.get(gi, 0.0) + gw * w
    return acc, sv
deform = {g.index for g in ob.vertex_groups if g.name in bones}
cut = 0; snew = {}
for v in newv:
    acc, sv = tri_w(pos0[v.index]); snew[v.index] = sv; d = v[dl]; d.clear()
    for gi, w in acc.items(): d[gi] = w
for v in bm.verts:
    d = v[dl]
    gs = sorted([(w, gi) for gi, w in d.items() if gi in deform], reverse=True)
    keep = gs[:4]; tot = sum(w for w, _ in keep) or 1.0
    for w, gi in gs[4:]: del d[gi]; cut += 1
    for w, gi in keep: d[gi] = w / tot
P_('weights cut', cut)
bm.to_mesh(me); bm.free(); rbm.free(); me.update()
sn = np.zeros(len(me.vertices), np.float32); sn[:len(snout0)] = snout0
for i, x in snew.items(): sn[i] = x
# attribute 'snout' shares its name with the vertex group 'snout' (bmesh drops it): swap the group name while creating it
vg = ob.vertex_groups['snout']; vg.name = 'snout_tmp'
me.attributes.new('snout', 'FLOAT', 'POINT').data.foreach_set('value', sn)
vg.name = 'snout'
P_('snout names', [a.name for a in me.attributes if 'snout' in a.name], [g.name for g in ob.vertex_groups if 'snout' in g.name])
for m, (a, b) in zip(psm, psvis): m.show_viewport = a; m.show_render = b
tri1 = sum(len(p.vertices) - 2 for p in me.polygons)
P_('TRIS', tri0, '->', tri1, '+', tri1 - tri0, 'faces', len(me.polygons), 'verts', len(me.vertices), 'psys', len(ob.particle_systems))
bpy.ops.wm.save_as_mainfile(filepath=D + 'tento_v31_game_rig_d.blend')
P_('SAVED')
