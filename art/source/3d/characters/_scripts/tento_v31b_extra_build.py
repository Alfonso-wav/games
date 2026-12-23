# tento_v31b_extra_build.py - T-037.A11b / Bruno. Builds the v3.1b extras: Tento_whiskers (16 pieces, bone snout) + Tento_soil_clods (hands) + mini-atlas.
#   blender -b tento_v31_game_rig_b.blend --python this      (rig_b is only READ; the result is saved with copy=True to tento_v31b_props_extra.blend)
# Atlas 1024 (art/source/2d/textures/tento_v31b_extra_{albedo,rough,normal}.png): V 0.75..1.0 = whisker strips (U = root->tip), V 0..0.75 = soil.
import bpy, bmesh, math, json, numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
D = './art/source/3d/characters'; T = './art/source/2d/textures/'
rng = np.random.default_rng(3114)
body = bpy.data.objects['Tento_game']; rig = bpy.data.objects['Tento_rig']
MW = body.matrix_world.copy(); MWi = MW.inverted()
bvh = BVHTree.FromObject(body, bpy.context.evaluated_depsgraph_get())
def hit_side(y, z, s):
    o = Vector((s * 0.3, y, z)); d = Vector((-s, 0, 0)); h = bvh.ray_cast(o, d, 1.0)
    return (h[0], h[1]) if h[0] is not None else (None, None)
# ------------------------------------------------------------------ atlas
N = 1024
def fbm(seed, beta=1.6, size=N):
    r = np.random.default_rng(seed); f = np.fft.fftfreq(size); fx, fy = np.meshgrid(f, np.fft.rfftfreq(size) if False else f, indexing='ij'); fr = np.sqrt(fx ** 2 + fy ** 2); fr[0, 0] = 1
    ph = np.exp(2j * np.pi * r.random((size, size))); a = ph / fr ** beta; a[0, 0] = 0; z = np.real(np.fft.ifft2(a)); z -= z.mean(); return z / (np.abs(z).max() + 1e-9) * 0.5 + 0.5
def band(a, lo, hi): return np.clip((a - lo) / (hi - lo), 0, 1)
yy, xx = np.mgrid[0:N, 0:N]; V = 1 - (yy + 0.5) / N; U = (xx + 0.5) / N
alb = np.zeros((N, N, 3)); rough = np.full((N, N), 0.9); hgt = np.zeros((N, N))
# soil (V < 0.75)
f1, f2, f3, f4 = fbm(11, 1.3), fbm(12, 2.0), fbm(13, 0.9), fbm(14, 1.0)
crust = band(f1 * 0.6 + f2 * 0.4, 0.5, 0.72); wet = band(f2, 0.45, 0.2)
dark = np.array([0.105, 0.068, 0.043]); mid = np.array([0.20, 0.135, 0.085]); dry = np.array([0.36, 0.27, 0.19]); gray = np.array([0.20, 0.19, 0.18])
soil = dark + (mid - dark) * band(f3, 0.3, 0.7)[..., None]; soil = soil + (dry - soil) * (crust * 0.8)[..., None]; soil = soil * (1 - 0.45 * wet[..., None])
grit = band(fbm(15, 0.4), 0.80, 0.86); soil = soil + (gray - soil) * (grit * 0.7)[..., None]           # pebbles / mineral grit
fib = band(np.abs(fbm(16, 0.7) - 0.5), 0.0, 0.015); soil = soil * (0.65 + 0.35 * fib[..., None])         # dark organic fibres
soil *= (0.78 + 0.44 * f4)[..., None]
hs = f1 * 0.5 + f2 * 0.3 + fbm(17, 0.6) * 0.25 + grit * 0.4; mS = V < 0.75
alb[mS] = soil[mS]; rough[mS] = np.clip(0.97 - 0.12 * wet[mS] - 0.1 * crust[mS], 0.7, 1.0); hgt[mS] = hs[mS]
# whiskers (V >= 0.75): fine strip rows V 0.90..1.0, stiff strip rows V 0.77..0.88. U = root -> tip
def strip(u, tipc, midc, rootc, tip0):
    c = np.array(rootc) + (np.array(midc) - np.array(rootc)) * band(u, 0, 0.55)[..., None]
    t = band(u, tip0, tip0 + 0.22)[..., None]; return c + (np.array(tipc) - c) * t
for (v0, v1, args) in ((0.89, 1.0, ((0.50, 0.45, 0.37), (0.085, 0.07, 0.058), (0.024, 0.020, 0.018), 0.62)), (0.76, 0.89, ((0.62, 0.58, 0.48), (0.07, 0.058, 0.048), (0.02, 0.017, 0.015), 0.70))):
    m = (V >= v0) & (V < v1); s_ = strip(U, *args); streak = 0.9 + 0.2 * fbm(20 + int(v0 * 10), 0.5)[..., None]; alb[m] = (s_ * streak)[m]; rough[m] = 0.42 + 0.2 * band(U[m], 0.5, 1)
alb = np.clip(alb, 0, 1)
# normal (flat on whiskers)
k = 2.6; dx = (np.roll(hgt, -1, 1) - np.roll(hgt, 1, 1)) * 0.5 * N / 64; dy = (np.roll(hgt, -1, 0) - np.roll(hgt, 1, 0)) * 0.5 * N / 64
nx, ny, nz = -dx * k, dy * k, np.ones_like(hgt); l = np.sqrt(nx ** 2 + ny ** 2 + nz ** 2); nrm = np.stack([nx / l, ny / l, nz / l], -1) * 0.5 + 0.5
def save_img(name, arr, cs):
    im = bpy.data.images.new(name, N, N, alpha=False, float_buffer=False); im.colorspace_settings.name = cs
    rgba = np.ones((N, N, 4), np.float32); rgba[..., :3] = arr if arr.ndim == 3 else arr[..., None]
    im.pixels.foreach_set(rgba[::-1].ravel()); im.filepath_raw = T + name + '.png'; im.file_format = 'PNG'; im.save(); return im
ia = save_img('tento_v31b_extra_albedo', alb.astype(np.float32), 'sRGB'); ir = save_img('tento_v31b_extra_rough', rough.astype(np.float32), 'Non-Color'); inn = save_img('tento_v31b_extra_normal', nrm.astype(np.float32), 'Non-Color')
mat = bpy.data.materials.new('tento_props_extra'); mat.use_nodes = True; nt = mat.node_tree; nt.nodes.clear()
out = nt.nodes.new('ShaderNodeOutputMaterial'); bs = nt.nodes.new('ShaderNodeBsdfPrincipled'); nt.links.new(bs.outputs['BSDF'], out.inputs['Surface'])
for im, sock in ((ia, 'Base Color'), (ir, 'Roughness')):
    t = nt.nodes.new('ShaderNodeTexImage'); t.image = im; nt.links.new(t.outputs['Color'], bs.inputs[sock])
tn = nt.nodes.new('ShaderNodeTexImage'); tn.image = inn; nm = nt.nodes.new('ShaderNodeNormalMap'); nt.links.new(tn.outputs['Color'], nm.inputs['Color']); nt.links.new(nm.outputs['Normal'], bs.inputs['Normal'])
bs.inputs['Specular IOR Level'].default_value = 0.35
for im in (ia, ir, inn): im.filepath = bpy.path.relpath(T + im.name + '.png', start=D) if False else '//../../2d/textures/' + im.name + '.png'
# ------------------------------------------------------------------ whiskers
def tube(bm, pts, radii, sides, uvv, rot0=0.0):
    """pts list of Vector, radii list; last ring = apex. UV: u = root->tip, v = across (uvv = (v0, v1))."""
    nR = len(pts); rings = []; prev = None
    t0 = (pts[1] - pts[0]).normalized(); ref = Vector((0, 0, 1)) if abs(t0.z) < 0.9 else Vector((1, 0, 0)); nrm = t0.cross(ref).normalized()
    for i in range(nR):
        tg = ((pts[min(i + 1, nR - 1)] - pts[max(i - 1, 0)])).normalized()
        nrm = (nrm - tg * nrm.dot(tg)).normalized(); b = tg.cross(nrm)
        if i == nR - 1: rings.append([bm.verts.new(pts[i])]); continue
        rings.append([bm.verts.new(pts[i] + (nrm * math.cos(rot0 + 2 * math.pi * j / sides) + b * math.sin(rot0 + 2 * math.pi * j / sides)) * radii[i]) for j in range(sides)])
    uvl = bm.loops.layers.uv.verify(); faces = []
    for i in range(nR - 2):
        for j in range(sides):
            a, b_, c, d = rings[i][j], rings[i][(j + 1) % sides], rings[i + 1][(j + 1) % sides], rings[i + 1][j]
            for tri in ((a, b_, c), (a, c, d)):
                f = bm.faces.new(tri); faces.append((f, i, j))
    for j in range(sides):
        f = bm.faces.new((rings[nR - 2][j], rings[nR - 2][(j + 1) % sides], rings[nR - 1][0])); faces.append((f, nR - 2, j))
    for f, i, j in faces:
        for l in f.loops:
            vi = None
            for r_i, ring in enumerate(rings):
                if l.vert in ring: vi = r_i; vj = ring.index(l.vert); break
            l[uvl].uv = (0.01 + 0.98 * vi / (nR - 1), uvv[0] + (uvv[1] - uvv[0]) * (0.5 if len(rings[vi]) == 1 else (vj / sides)))
    return faces
bm = bmesh.new(); meta = []
FINE = (0.905, 0.995); STIFF = (0.775, 0.875)
cols = [-0.69, -0.655, -0.62, -0.585]; zrow = {'up': 1.046, 'lo': 1.003}
for s in (1, -1):
    spec = [('stiff', 'up', 1), ('stiff', 'up', 2), ('stiff', 'up', 3), ('fine', 'up', 0), ('fine', 'lo', 0), ('fine', 'lo', 1), ('fine', 'lo', 2), ('fine', 'lo', 3)]
    for kind, row, ci in spec:
        y = cols[ci] + rng.normal(0, 0.004); z = zrow[row] + rng.normal(0, 0.004)
        p, nrm_ = hit_side(y, z, s)
        if p is None: print('EXTRA whisker no hit', s, y, z); continue
        root = Vector(p) + Vector((-s, 0, 0)) * 0.004
        yaw = math.radians(42 - ci * 24 + rng.normal(0, 6)); pitch = math.radians((14 if row == 'up' else -4) + rng.normal(0, 4))
        if kind == 'stiff': L = 0.125 + 0.03 * rng.random(); droop = 0.10 + 0.08 * rng.random(); R = 8; sides = 4; r0 = 0.0017; r1 = 0.0004; uvv = STIFF
        else: L = 0.15 + 0.06 * rng.random(); droop = 0.65 + 0.45 * rng.random(); R = 12; sides = 3; r0 = 0.0011; r1 = 0.0002; uvv = FINE
        drift = rng.normal(0, 0.35)
        pts = [root]; rad = []; seg = L / (R - 2)
        for i in range(1, R):
            t = i / (R - 1); ya = yaw + drift * t * t; pa = pitch - droop * t ** 1.6
            d = Vector((s * math.cos(ya) * math.cos(pa), -math.sin(ya) * math.cos(pa), math.sin(pa))); pts.append(pts[-1] + d * seg)
        for i in range(R): t = i / (R - 1); rad.append(r0 + (r1 - r0) * t ** 0.8)
        tube(bm, pts, rad, sides, uvv, rng.random() * 6.28); meta.append((kind, s))
bmw = bm.copy(); bm.normal_update()
me = bpy.data.meshes.new('Tento_whiskers'); bm.to_mesh(me); bm.free(); me.materials.append(mat)
for p in me.polygons: p.use_smooth = True
ow = bpy.data.objects.new('Tento_whiskers', me)
# ------------------------------------------------------------------ soil clods
gi = {g.name: g.index for g in body.vertex_groups}; cl = bpy.data.objects['Tento_claws_hand'] if 'Tento_claws_hand' in bpy.data.objects else None
J = json.load(open(D + '/_scripts/tento_v31_props_objects.json'))
with bpy.data.libraries.load(D + '/tento_v31b_props.blend', link=False) as (src, dst): dst.objects = ['Tento_claws_hand']
cl = dst.objects[0]
def islands(o):
    b2 = bmesh.new(); b2.from_mesh(o.data); b2.verts.ensure_lookup_table(); seen = set(); out_ = []
    for v in b2.verts:
        if v.index in seen: continue
        st = [v]; seen.add(v.index); cur = []
        while st:
            x = st.pop(); cur.append(x.co[:])
            for e in x.link_edges:
                q = e.other_vert(x)
                if q.index not in seen: seen.add(q.index); st.append(q)
        out_.append(np.array(cur))
    b2.free(); return out_
ISL = islands(cl)
def make_clod(bm2, center, nrm_, radius, flat, kind, seed):
    r = np.random.default_rng(seed); tb = bmesh.new()
    if kind == 'lump': bmesh.ops.create_icosphere(tb, subdivisions=2, radius=1.0)
    elif kind == 'mid': bmesh.ops.create_uvsphere(tb, u_segments=8, v_segments=4, radius=1.0)
    else: bmesh.ops.create_icosphere(tb, subdivisions=1, radius=1.0)
    vs = list(tb.verts)
    nz = Vector(nrm_).normalized(); tx = (Vector((0, 0, 1)) if abs(nz.z) < 0.9 else Vector((1, 0, 0))).cross(nz).normalized(); ty = nz.cross(tx)
    ang = r.random() * 6.28; tx, ty = tx * math.cos(ang) + ty * math.sin(ang), -tx * math.sin(ang) + ty * math.cos(ang)
    ax, ay = radius * (0.85 + 0.4 * r.random()), radius * (0.85 + 0.4 * r.random())
    for v in vs:
        p = Vector(v.co); disp = 1 + r.normal(0, (0.14 if kind == 'lump' else 0.2) if kind != 'crumb' else 0.12); p = p * disp
        # orient: sphere axis z -> surface normal (UV sphere z axis is poles, fine)
        lz = p.z * radius * flat; lz = lz if lz > 0 else lz * 0.55
        v.co = center + tx * (p.x * ax) + ty * (p.y * ay) + nz * (lz - 0.30 * radius * flat)
    sz = np.array([v.co[:] for v in vs]); print('EXTRA clod', kind, len(vs), 'size', (sz.max(0) - sz.min(0)).round(3), 'ctr', np.array(center[:]).round(3), 'r', round(radius, 4))
    tm = bpy.data.meshes.new('tmp'); tb.to_mesh(tm); tb.free(); bm2.from_mesh(tm); bpy.data.meshes.remove(tm)
    return None
bm2 = bmesh.new(); ow2 = None; hand_n = {}
for side, hn in ((1, 'LeftHand'), (-1, 'RightHand')):
    me_b = body.data; idx = [v.index for v in me_b.vertices if any(g.group == gi[hn] and g.weight > 0.5 for g in v.groups)]
    P = np.array([me_b.vertices[i].co[:] for i in idx]); Nn = np.array([me_b.vertices[i].normal[:] for i in idx])
    claws = [c for c in ISL if (c[:, 0].mean() * side) > 0]; claws.sort(key=lambda c: -c[:, 2].mean() * 0 + c[:, 1].mean() * -side)  # any stable order
    # palm direction: claws curl toward the palm; bow of the claw points to the back of the hand
    c0 = claws[2]; top = c0[c0[:, 2] > c0[:, 2].max() - 0.01].mean(0); bot = c0[c0[:, 2] < c0[:, 2].min() + 0.01].mean(0); midp = c0[(c0[:, 2] > bot[2] + 0.012) & (c0[:, 2] < top[2] - 0.012)].mean(0)
    ax_ = (bot - top) / np.linalg.norm(bot - top); bow = (midp - (top + bot) / 2); bow -= ax_ * (bow @ ax_); bow /= np.linalg.norm(bow); pdir = -bow
    print('EXTRA', hn, 'palm dir', pdir.round(2))
    hand_n[hn] = pdir
    seed0 = 100 if side == 1 else 200
    # claw-base clods (5)
    for ci, c in enumerate(sorted(claws, key=lambda c: c[:, 1].mean())):
        topc = c[c[:, 2] > c[:, 2].max() - 0.012].mean(0); loc = bvh.find_nearest(Vector(topc))
        pos = Vector(loc[0]) if loc[0] is not None else Vector(topc); nn_ = Vector(loc[1]) if loc[1] is not None else Vector(pdir)
        nn_ = (nn_ * 0.5 + Vector(pdir) * 0.5).normalized()
        make_clod(bm2, pos + Vector(pdir) * 0.004, nn_, 0.0125 + 0.006 * rng.random(), 0.8, 'mid', seed0 + ci)
        # crumb stuck on the claw, a third of the way down, palm side
        if ci in (1, 3) or (ci == 4 and side == -1):
            q = c[c[:, 2] < c[:, 2].min() + 0.04 + 0.02 * rng.random()].mean(0); make_clod(bm2, Vector(q) + Vector(pdir) * 0.003, Vector(pdir), 0.0065 + 0.002 * rng.random(), 0.9, 'crumb', seed0 + 30 + ci)
    # palm clods (5): surface verts facing the palm, spread out, lowest first
    cand = [i for i in range(len(P)) if Nn[i] @ pdir > 0.5]; cand.sort(key=lambda i: P[i, 2]); chosen = []
    for i in cand:
        if all(np.linalg.norm(P[i] - P[j]) > 0.034 for j in chosen): chosen.append(i)
        if len(chosen) == 5: break
    for k_, i in enumerate(chosen):
        make_clod(bm2, Vector(P[i]) + Vector(pdir) * 0.006, Vector(Nn[i]) * 0.6 + Vector(pdir) * 0.4, 0.015 + 0.009 * rng.random(), 0.7, 'lump', seed0 + 50 + k_)
    print('EXTRA', hn, 'palm picks', len(chosen))
bm2.normal_update()
# UV: per-face planar projection (dominant axis), all in the soil region of the atlas; one offset per connected piece
uvl = bm2.loops.layers.uv.verify(); bm2.faces.ensure_lookup_table(); seen = set(); SC = 0.30
for f0 in bm2.faces:
    if f0.index in seen: continue
    st = [f0]; seen.add(f0.index); grp = []
    while st:
        f = st.pop(); grp.append(f)
        for e in f.edges:
            for g in e.link_faces:
                if g.index not in seen: seen.add(g.index); st.append(g)
    co = np.array([v.co[:] for f in grp for v in f.verts]); mn = co.min(0); span = (co.max(0) - mn).max() / SC
    ou = 0.03 + (0.96 - span - 0.03) * rng.random(); ov = 0.03 + (0.72 - span - 0.03) * rng.random()
    for f in grp:
        n = f.normal; ax_i = int(np.argmax(np.abs(n[:]))); a, b = [(1, 2), (0, 2), (0, 1)][ax_i]
        for l in f.loops: l[uvl].uv = (ou + (l.vert.co[a] - mn[a]) / SC, ov + (l.vert.co[b] - mn[b]) / SC)
for f in bm2.faces: f.smooth = True
me2 = bpy.data.meshes.new('Tento_soil_clods'); bmesh.ops.triangulate(bm2, faces=bm2.faces[:]); bm2.to_mesh(me2); bm2.free(); me2.materials.append(mat)
for p in me2.polygons: p.use_smooth = True
oc = bpy.data.objects.new('Tento_soil_clods', me2)
# ------------------------------------------------------------------ groups, clean, save
sc = bpy.context.scene
for o in (ow, oc): sc.collection.objects.link(o)
ow.vertex_groups.new(name='snout').add(list(range(len(ow.data.vertices))), 1.0, 'REPLACE')
lh = oc.vertex_groups.new(name='LeftHand'); rh = oc.vertex_groups.new(name='RightHand')
for v in oc.data.vertices: (lh if v.co.x > 0 else rh).add([v.index], 1.0, 'REPLACE')
tw = sum(len(p.vertices) - 2 for p in ow.data.polygons); tc = sum(len(p.vertices) - 2 for p in oc.data.polygons)
print('EXTRA tris whiskers', tw, 'pieces', len(meta), 'clods', tc, 'total', tw + tc)
for o in list(bpy.data.objects):
    if o not in (ow, oc): bpy.data.objects.remove(o, do_unlink=True)
for c_ in list(bpy.data.collections):
    if not c_.objects and c_ != sc.collection and not c_.children: bpy.data.collections.remove(c_)
bpy.ops.outliner.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)
bpy.ops.wm.save_as_mainfile(filepath=D + '/tento_v31b_props_extra.blend', copy=True)
print('EXTRA saved')
