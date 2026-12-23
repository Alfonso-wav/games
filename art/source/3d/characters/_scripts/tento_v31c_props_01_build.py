# tento_v31c_props_01_build.py (T-037.A11c / Bruno): v3.1c accessories pass.
#   blender -b tento_v31b_props.blend --python this   -> saves tento_v31c_props.blend (v31b stays untouched). Needs tento_v31_game_rig_c.blend (leg shape to fit the splint).
# 1. Tento_splint rebuilt THIN and FITTED: 2 lateral uprights (7x2.6 mm, standing off the skin 7 mm) + 7 straps (8.5 x 2.2 mm, 1.5 mm off the skin, they climb over the uprights) + knee hinge discs + buckles.
#    Every piece skinned 100 % to ONE bone (shin -> LeftLowerLeg, thigh -> LeftUpperLeg); the strap next to the knee copies the body weights (it bends with the skin).
#    UVs: transferred from the nearest OLD splint face of the same material id (mid 0 uprights/discs, 3 straps, 9 buckles) -> same atlas zones, no repaint.
# 2. Tento_claws_foot: weights = the ones of Tento_toes (Foot bone) so claws and toes move together. 3. Tento_stick: tilted + stretched so the grip is inside the right fist at rest.
# 4. Tento_flags: wires thickened to arrow shafts (they read as floating hair at game distance).
import bpy, bmesh, math, numpy as np
from mathutils import Vector, bvhtree
D = './art/source/3d/characters'
OUT = D + '/tento_v31c_props.blend'
# ---------- body for fitting
with bpy.data.libraries.load(D + '/tento_v31_game_rig_c.blend', link=False) as (src, dst): dst.objects = ['Tento_game', 'Tento_toes']
body = dst.objects[0]; bm_ = body.data
bv = [v.co.copy() for v in bm_.vertices]; bm_.calc_loop_triangles(); bt = [tuple(t.vertices) for t in bm_.loop_triangles]
BVH = bvhtree.BVHTree.FromPolygons(bv, bt)
bgi = {g.index: g.name for g in body.vertex_groups}
def bodyw(co):
    loc, nor, idx, d = BVH.find_nearest(co); tv = bt[idx]; k = min(tv, key=lambda i: (bv[i] - co).length); w = {}
    for g in bm_.vertices[k].groups:
        nm = bgi[g.group]
        if nm.startswith('Left') and nm.endswith(('UpperLeg', 'LowerLeg')) or nm in ('Hips', 'Spine'): w[nm] = g.weight
    s = sum(w.values()); return {k_: v / s for k_, v in w.items()} if s > 0 else {'LeftLowerLeg': 1.0}
hip, knee, ank = np.array([0.17, 0.075, 0.5]), np.array([0.181, 0.028, 0.259]), np.array([0.19, 0.0, 0.048])
def A(z):
    if z > knee[2]: t = (z - knee[2]) / (hip[2] - knee[2]); return knee + t * (hip - knee)
    t = (z - knee[2]) / (ank[2] - knee[2]); return knee + t * (ank - knee)
def dirv(th): return np.array([math.cos(th), math.sin(th), 0.0])
def radius(z, th):
    a = A(z); h = BVH.ray_cast(Vector(a), Vector(dirv(th)), 0.25)
    return h[3] if h[0] is not None else None
# ---------- old splint UV source
old = bpy.data.objects['Tento_splint']; om = old.data; om.calc_loop_triangles(); omid = om.attributes['mid']; ouv = om.uv_layers[0].data
TRI = {}
for t in om.loop_triangles: TRI.setdefault(omid.data[t.polygon_index].value, []).append(t)
SRC = {}
for m_, ts in TRI.items():
    vs = [v.co.copy() for v in om.vertices]; tri = [tuple(t.vertices) for t in ts]; SRC[m_] = (bvhtree.BVHTree.FromPolygons(vs, tri), ts, vs)
def uv_at(co, mid):
    tr, ts, vs = SRC[mid]; loc, nor, idx, d = tr.find_nearest(Vector(co)); t = ts[idx]; a, b, c = [vs[i] for i in t.vertices]
    v0, v1, v2 = b - a, c - a, loc - a; d00, d01, d11, d20, d21 = v0 @ v0, v0 @ v1, v1 @ v1, v2 @ v0, v2 @ v1; den = d00 * d11 - d01 * d01 + 1e-18
    bb = (d11 * d20 - d01 * d21) / den; cc = (d00 * d21 - d01 * d20) / den; aa = 1 - bb - cc
    u = [Vector(ouv[l].uv) for l in t.loops]; r = aa * u[0] + bb * u[1] + cc * u[2]; return (float(np.clip(r.x, 0.003, 0.997)), float(np.clip(r.y, 0.003, 0.997)))
# ---------- mesh accumulation
V, F, FM, FS, G = [], [], [], [], {}
def addpart(verts, faces, mid, smooth, bone=None, wfun=None):
    o = len(V); V.extend([tuple(map(float, v)) for v in verts])
    for f in faces: F.append(tuple(o + i for i in f)); FM.append(mid); FS.append(smooth)
    for i, v in enumerate(verts):
        w = wfun(v) if wfun else {bone: 1.0}
        for b, x in w.items(): G.setdefault(b, []).append((o + i, x))
def sections(centres, tans, wid, thk, radial, nseg_close=True, cap=True):
    """sweep rectangle (wid along 'side', thk along 'radial') along centres; returns verts, faces (closed tube + caps)."""
    verts = []; 
    for c, sd, r_, w_, t_ in zip(centres, tans, radial, wid, thk):
        for (a, b) in ((-1, -1), (1, -1), (1, 1), (-1, 1)): verts.append(c + sd * a * w_ / 2 + r_ * b * t_ / 2)
    n = len(centres); faces = []
    for i in range(n - 1):
        for k in range(4): faces.append((i * 4 + k, i * 4 + (k + 1) % 4, (i + 1) * 4 + (k + 1) % 4, (i + 1) * 4 + k))
    if cap: faces.append((0, 3, 2, 1)); faces.append(((n - 1) * 4, (n - 1) * 4 + 1, (n - 1) * 4 + 2, (n - 1) * 4 + 3))
    return verts, faces
# ---------- uprights
BAR_W, BAR_T, BAR_OFF, STR_W, STR_T, STR_OFF = 0.0070, 0.0026, 0.0055, 0.0085, 0.0022, 0.0015
for th in (0.0, math.pi):
    for (z0, z1, bone) in ((0.078, 0.262, 'LeftLowerLeg'), (0.256, 0.338, 'LeftUpperLeg')):
        zs = np.linspace(z0, z1, 12 if z1 - z0 > 0.16 else 9); cen, tan, rad, wid, thk = [], [], [], [], []
        for i, z in enumerate(zs):
            r = radius(z, th) or 0.05; rv = dirv(th); sd = np.array([-math.sin(th), math.cos(th), 0.0]); cen.append(A(z) + rv * (r + BAR_OFF + BAR_T / 2)); tan.append(sd); rad.append(rv)
            e = 0.55 + 0.45 * min(1, i / 1.0, (len(zs) - 1 - i) / 1.0) if i in (0, len(zs) - 1) else 1.0; wid.append(BAR_W * e); thk.append(BAR_T)
        v, f = sections(cen, tan, wid, thk, rad); addpart(v, f, 0, False, bone)
# ---------- knee hinge discs (one per side, rigid with the thigh)
for th in (0.0, math.pi):
    zk = knee[2]; r = radius(zk, th) or 0.05; rv = dirv(th); c = A(zk) + rv * (r + BAR_OFF + BAR_T + 0.0016); sd = np.array([-math.sin(th), math.cos(th), 0.0]); up = np.array([0, 0, 1.0])
    ring = [(c + (sd * math.cos(a) + up * math.sin(a)) * 0.0125 + rv * s_ * 0.0018) for s_ in (-1, 1) for a in np.linspace(0, 2 * math.pi, 13)[:-1]]
    faces = [(i, (i + 1) % 12, 12 + (i + 1) % 12, 12 + i) for i in range(12)] + [tuple(range(11, -1, -1)), tuple(12 + i for i in range(12))]
    addpart(ring, faces, 0, True, 'LeftUpperLeg')
    pin = [(c + (sd * math.cos(a) + up * math.sin(a)) * 0.0045 + rv * s_ * 0.0034) for s_ in (-1, 1) for a in np.linspace(0, 2 * math.pi, 7)[:-1]]
    addpart(pin, [(i, (i + 1) % 6, 6 + (i + 1) % 6, 6 + i) for i in range(6)] + [tuple(range(5, -1, -1)), tuple(6 + i for i in range(6))], 9, True, 'LeftUpperLeg')
# ---------- straps
N = 20
def strap(z, bone=None, wfun=None, buckle_th=-0.9):
    ths = np.linspace(0, 2 * math.pi, N, endpoint=False); rr = np.array([radius(z, t) or 0.05 for t in ths]); rr = (np.roll(rr, 1) + 2 * rr + np.roll(rr, -1)) / 4
    cen, tan, rad = [], [], []
    for t, r in zip(ths, rr):
        lift = sum(0.0058 * math.exp(-(((t - tb + math.pi) % (2 * math.pi) - math.pi) / 0.22) ** 2) for tb in (0.0, math.pi))
        rv = dirv(t); cen.append(A(z) + rv * (r + STR_OFF + lift + STR_T / 2)); tan.append(np.array([0, 0, 1.0])); rad.append(rv)
    verts = []
    for c, sd, r_ in zip(cen, tan, rad):
        for (a, b) in ((-1, -1), (1, -1), (1, 1), (-1, 1)): verts.append(c + sd * a * STR_W / 2 + r_ * b * STR_T / 2)
    faces = [(i * 4 + k, i * 4 + (k + 1) % 4, ((i + 1) % N) * 4 + (k + 1) % 4, ((i + 1) % N) * 4 + k) for i in range(N) for k in range(4)]
    addpart(verts, faces, 3, True, bone, wfun)
    # buckle block at the outer-front
    t = buckle_th; rr_ = radius(z, t) or 0.05; rv = dirv(t); sd = np.array([-math.sin(t), math.cos(t), 0.0]); c = A(z) + rv * (rr_ + STR_OFF + STR_T + 0.0022); hw, hz, hr = 0.0065, 0.0055, 0.0025
    bv_ = [c + sd * a * hw + np.array([0, 0, 1.0]) * b * hz + rv * cc * hr for a in (-1, 1) for b in (-1, 1) for cc in (-1, 1)]
    bf = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]; addpart(bv_, bf, 9, False, bone, wfun)
for z in (0.098, 0.142, 0.186): strap(z, 'LeftLowerLeg')
strap(0.226, wfun=lambda v: bodyw(Vector(v)))
for z in (0.298, 0.326): strap(z, 'LeftUpperLeg')
print('SPLINT tris', sum(len(f) - 2 for f in F), 'verts', len(V))
# ---------- replace mesh
me2 = bpy.data.meshes.new('Tento_splint_c'); me2.from_pydata(V, [], F); me2.update()
me2.attributes.new('mid', 'INT', 'FACE'); me2.attributes['mid'].data.foreach_set('value', FM); me2.attributes.new('tipw', 'FLOAT', 'POINT')
me2.polygons.foreach_set('use_smooth', FS)
uvl = me2.uv_layers.new(name='UVMap')
for p in me2.polygons:
    for l in p.loop_indices: uvl.data[l].uv = uv_at(me2.vertices[me2.loops[l].vertex_index].co, FM[p.index])
for m in om.materials: me2.materials.append(m)
oldname = old.data; old.data = me2; bpy.data.meshes.remove(oldname)
for g in list(old.vertex_groups): old.vertex_groups.remove(g)
for b, lst in G.items():
    vg = old.vertex_groups.new(name=b)
    for i, w in lst: vg.add([i], w, 'REPLACE')
# ---------- claws_foot weights = toes weights
toes = bpy.data.objects['Tento_toes']; tgi = {g.index: g.name for g in toes.vertex_groups}
print('TOES groups', [tgi[g.group] for v in toes.data.vertices[:3] for g in v.groups], 'n', len(toes.vertex_groups))
cf = bpy.data.objects['Tento_claws_foot']; tco = np.array([v.co[:] for v in toes.data.vertices]); tbvh = bvhtree.BVHTree.FromPolygons([v.co.copy() for v in toes.data.vertices], [tuple(p.vertices) for p in toes.data.polygons])
for g in list(cf.vertex_groups): cf.vertex_groups.remove(g)
cnt = {}
for v in cf.data.vertices:
    d = ((tco - np.array(v.co[:])) ** 2).sum(1); k = int(d.argmin()); tv = toes.data.vertices[k]
    ws = {tgi[g.group]: g.weight for g in tv.groups}
    # claws sit on the toe tips: all claw verts of one claw take the toe's dominant bone -> 100 % that bone
    b = max(ws, key=ws.get); cnt[b] = cnt.get(b, 0) + 1
    (cf.vertex_groups.get(b) or cf.vertex_groups.new(name=b)).add([v.index], 1.0, 'REPLACE')
print('CLAWS_FOOT weights ->', cnt)
# ---------- stick: stretch z, tilt so the grip passes through the fist at rest
st = bpy.data.objects['Tento_stick']; sv = np.array([v.co[:] for v in st.data.vertices]); tip = np.array([-0.457, -0.22, -0.009])
hand = np.array([-0.436, -0.166, 0.69])       # point inside the fist (palm centroid pushed 3 cm along the palm normal)
S = 1.09; rel = sv - tip; rel[:, 2] *= S; G_ = hand - tip; ang = math.atan2(G_[1], G_[2]); c_, s_ = math.cos(-ang), math.sin(-ang)
# rotation about X: (y,z) -> (y c - z s, y s + z c); we want the point (0, G_z) to go to (G_y, G_z): rotate by +ang in the sense y' = y c - z s with s = -sin(ang)
y_, z_ = rel[:, 1].copy(), rel[:, 2].copy(); rel[:, 1] = y_ * c_ - z_ * s_; rel[:, 2] = y_ * s_ + z_ * c_
rel[:, 0] += G_[0] * rel[:, 2] / max(G_[2], 1e-6)          # sideways drift to hit hand x at the grip height
new = tip + rel
for v, p in zip(st.data.vertices, new): v.co = p.tolist()
st.data.update(); print('STICK top', new[new[:, 2].argmax()].round(3), 'at z=0.705 xy ~', hand[:2])
# ---------- flags: thicken thin wires (radius x2.4), beads x1.5
fl = bpy.data.objects['Tento_flags']; fm = fl.data; nv = len(fm.vertices); par = list(range(nv))
def fnd(a):
    while par[a] != a: par[a] = par[par[a]]; a = par[a]
    return a
for e in fm.edges: par[fnd(e.vertices[0])] = fnd(e.vertices[1])
isl = {}
for i in range(nv): isl.setdefault(fnd(i), []).append(i)
for r, vs in isl.items():
    if len(vs) < 10: continue
    P = np.array([fm.vertices[i].co[:] for i in vs]); c = P.mean(0); u, s, vt = np.linalg.svd(P - c); ax = vt[0]; ext = s[0] / np.sqrt(len(vs))
    long = (P - c) @ ax; spread = np.abs(long).max() * 2
    if spread > 0.05:      # long wire
        k = 2.4
    elif spread > 0.012: k = 1.5
    else: continue
    for i, p in zip(vs, P): q = p - c; a_ = ax * (q @ ax); fm.vertices[i].co = (c + a_ + (q - a_) * k).tolist()
fm.update()
# ---------- clean for the standard merge: NO modifiers / parent / stale armature in the props blend.
# (libraries.load drags the old armature in as 'Tento_rig.001' and the old modifiers point to it: in pose the props did NOT follow the real rig.
#  tento_v31_props_merge.py adds a fresh Armature modifier -> real rig when the object has none.)
for o in [o for o in bpy.data.objects if o.type == 'MESH']:
    if o.name in ('Tento_game', 'Tento_toes'): bpy.data.objects.remove(o, do_unlink=True); continue
    for m in list(o.modifiers): o.modifiers.remove(m)
    mw = o.matrix_world.copy(); o.parent = None; o.matrix_world = mw
for o in [o for o in bpy.data.objects if o.type == 'ARMATURE']: bpy.data.objects.remove(o, do_unlink=True)
bpy.ops.wm.save_as_mainfile(filepath=OUT); print('PROPS C saved')
