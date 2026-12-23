# T-630.2b fase 2: texturas v0b (ojo, pelo), materiales, pelo/barba/cejas como tarjetas, tinte de cuero cabelludo (color de vertice).
# Lee work2/th2_1.blend (rest pose, escala 0.100 m) y escribe work2/th2_2.blend. Reentrante.
import bpy, bmesh, math, sys, os
import numpy as np
sys.path.insert(0, "./art/source/3d/characters/_scripts/T-630.2b")
from th_common import *
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
def log(*a): print("[F2]", *a, flush=True)
mm = 1e-3
bpy.ops.wm.open_mainfile(filepath=WORK + "/th2_1.blend")
sc = bpy.context.scene
body = bpy.data.objects["TinyHuman_body"]; arm = bpy.data.objects["TinyHuman_body.rig"]
for n in [o.name for o in bpy.data.objects if o.name.startswith(("hair_cards", "beard_cards", "brow_cards"))]: bpy.data.objects.remove(bpy.data.objects[n])
me = body.data
V = np.array([v.co[:] for v in me.vertices], np.float64) * 1e3            # mm
VN = np.array([v.normal[:] for v in me.vertices], np.float64)
def vg_w(name):
    w = np.zeros(len(me.vertices))
    if name in body.vertex_groups:
        gi = body.vertex_groups[name].index
        for v in me.vertices:
            for g in v.groups:
                if g.group == gi: w[v.index] = g.weight
    return w
W_EARS, W_LIPS, W_NOSE = vg_w("ears"), vg_w("lips"), vg_w("nose")
head_m = (V[:, 2] > 88) & (np.abs(V[:, 0]) < 5.5)
crown = V[(np.abs(V[:, 0]) < 2.5) & (V[:, 2] > 90), 2].max()
yb = V[(V[:, 2] > 91) & (V[:, 2] < 93), 1]; hcy = (yb.min() + yb.max()) / 2
ear_top = V[W_EARS > 0.3, 2].max(); mouth_z = (V[W_LIPS > 0.5, 2].mean() if (W_LIPS > 0.5).any() else 88.5)
lips_top = V[W_LIPS > 0.5, 2].max() if (W_LIPS > 0.5).any() else mouth_z + 0.4
chin_z = LM["chin"] * S * 1e3
log("crown", round(crown, 2), "hcy", round(hcy, 2), "ear_top", round(ear_top, 2), "boca z", round(mouth_z, 2), "chin", round(chin_z, 2))

# ------------------------------------------------------------ texturas ------------------------------------------------------------
def hexc(h): return np.array([int(h[i:i + 2], 16) / 255.0 for i in (1, 3, 5)], np.float32)
def mix(a, b, t):
    t = np.asarray(t, np.float32)
    if t.ndim == a.ndim - 1: t = t[..., None]
    return a * (1 - t) + b * t
def smn(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def save_img(name, arr, nc, alpha=None, rgba=False):
    h, w = arr.shape[:2]
    if name in bpy.data.images: bpy.data.images.remove(bpy.data.images[name])
    img = bpy.data.images.new(name, w, h, alpha=True)
    img.colorspace_settings.name = 'Non-Color' if nc else 'sRGB'
    a = alpha if alpha is not None else np.ones((h, w), np.float32)
    img.alpha_mode = 'STRAIGHT'
    img.pixels.foreach_set(np.concatenate([arr, a[..., None]], -1).astype(np.float32).ravel()); img.update()
    img.filepath_raw = f"{TEX}/{name}.png"; img.file_format = 'PNG'; img.save(); img.pack()
    return img
# ojo 1024x512, mapeo polar (polo que mira a -Y). Iris 0.73 mm de diametro en un globo de 0.80 mm de radio
R_G = 0.80
t_iris = math.asin(0.365 / R_G); t_pup = math.asin(0.14 / R_G)
W2, H2 = 1024, 512
u = (np.arange(W2) + 0.5) / W2; v = (np.arange(H2) + 0.5) / H2
U, Vv = np.meshgrid(u, v); tt = (1 - Vv) * math.pi; phi = U * 2 * math.pi
rn = np.random.default_rng(7)
streak = (np.sin(phi * 40 + 3 * np.sin(phi * 7) + 9 * tt) * 0.5 + 0.5) * 0.6 + rn.random((H2, W2)) * 0.4
eye = np.empty((H2, W2, 3), np.float32); eye[:] = hexc("#B8B0A4")
veins = rn.random((H2, W2)).astype(np.float32)
eye = mix(eye, hexc("#A07A70"), smn(0.82, 1.0, veins) * 0.22 * smn(0.9, 1.5, tt))
iris = hexc("#5E5A4E")[None, None, :] * (0.78 + 0.45 * streak[..., None])
iris = mix(iris, hexc("#7A7260")[None, None, :] * np.ones_like(iris), smn(t_pup * 1.6, t_iris * 0.8, tt) * 0.3)   # anillo claro junto a la pupila
eye = mix(eye, iris, 1 - smn(t_iris - 0.02, t_iris, tt))
eye = mix(eye, hexc("#27221C"), smn(t_iris - 0.07, t_iris, tt) * (1 - smn(t_iris, t_iris + 0.03, tt)) * 0.85 * (tt > t_iris - 0.09))   # anillo limbal oscuro
eye = mix(eye, hexc("#0B0908"), 1 - smn(t_pup - 0.015, t_pup, tt))
im_eye = save_img("tiny_human_v0b_eye_albedo", np.clip(eye, 0, 1), False)
# tarjetas de pelo: media atlas oscura (#3F3A36) y media gris (#8A847C). v = largo (0 raiz, 1 punta), u = ancho de la media
HS = 512; hu = np.arange(HS) / HS; vv = (np.arange(HS) + 0.5) / HS
def hair_half(base, other, p_other, seed):
    r = np.random.default_rng(seed); X, Yv = np.meshgrid((np.arange(HS // 2) + 0.5) / (HS // 2), vv)
    a = np.zeros(X.shape, np.float32); col = np.zeros(X.shape + (3,), np.float32)
    n = 9; env = 1 - 0.50 * Yv ** 2.4
    for i in range(n):
        xi = (i + 0.5) / n + r.uniform(-0.02, 0.02); wi = r.uniform(0.075, 0.115); li = r.uniform(0.74, 1.0)
        ai = (1 - smn(li - 0.07, li, Yv)) * (1 - smn(wi * 0.45, wi, np.abs(X - xi))) * (1 - smn(env[:, :1] * 0 + 0.0, 1.5, np.abs(X - 0.5) / np.maximum(env, 0.05) - 1.0))
        c = (other if r.random() < p_other else base) * r.uniform(0.72, 1.18)
        better = ai > a; col[better] = c * (0.62 + 0.40 * Yv[better][..., None]); a = np.maximum(a, ai)
    return col, a
cd_, ad_ = hair_half(hexc("#3F3A36"), hexc("#8A847C"), 0.10, 3)
cg_, ag_ = hair_half(hexc("#8A847C"), hexc("#3F3A36"), 0.28, 5)
atlas = np.concatenate([cd_, cg_], 1); aa = np.concatenate([ad_, ag_], 1)
im_hair = save_img("tiny_human_v0b_hair_albedo", np.clip(atlas, 0, 1), False, alpha=aa)
log("texturas ojo y pelo guardadas")

# ------------------------------------------------------------ materiales ------------------------------------------------------------
skin = bpy.data.materials["tiny_human_skin"]
for old, new in (("tiny_human_albedo", "tiny_human_v0b_albedo"), ("tiny_human_normal", "tiny_human_v0b_normal"), ("tiny_human_orm", "tiny_human_v0b_orm")):
    im = bpy.data.images.get(old)
    if im:
        im.name = new; im.filepath_raw = f"{TEX}/{new}.png"; im.file_format = 'PNG'
        if im.packed_file: im.unpack(method='USE_ORIGINAL') if False else None
        im.save(); im.pack()
nt = skin.node_tree
ti = next(n for n in nt.nodes if n.type == 'TEX_IMAGE' and n.image and "albedo" in n.image.name); bsdf = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
if not any(n.type == 'VERTEX_COLOR' for n in nt.nodes):
    vc = nt.nodes.new("ShaderNodeVertexColor"); vc.layer_name = "scalp_tint"
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1.0
    nt.links.new(ti.outputs[0], mx.inputs[6]); nt.links.new(vc.outputs[0], mx.inputs[7]); nt.links.new(mx.outputs[2], bsdf.inputs["Base Color"])
def mat_simple(name, img, rough, alpha=False, coat=0.0):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name); m.use_nodes = True
    t = m.node_tree; t.nodes.clear()
    o = t.nodes.new("ShaderNodeOutputMaterial"); b = t.nodes.new("ShaderNodeBsdfPrincipled"); t.links.new(b.outputs[0], o.inputs[0])
    tx = t.nodes.new("ShaderNodeTexImage"); tx.image = img; t.links.new(tx.outputs[0], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = rough
    if alpha:
        t.links.new(tx.outputs[1], b.inputs["Alpha"]); m.surface_render_method = 'DITHERED'; m.use_backface_culling = False
        b.inputs["Specular IOR Level"].default_value = 0.35
    if coat: b.inputs["Coat Weight"].default_value = coat; b.inputs["Coat Roughness"].default_value = 0.03
    return m
m_eye = mat_simple("tiny_human_v0b_eye", im_eye, 0.18, coat=0.9)
m_hair = mat_simple("tiny_human_v0b_hair", im_hair, 0.58, alpha=True)
for o in bpy.data.objects:
    if o.name in ("eye_L", "eye_R"): o.data.materials.clear(); o.data.materials.append(m_eye)

# ------------------------------------------------------------ regiones ------------------------------------------------------------
def noise2(P, f, off):
    return fbm3(P[:, 0] / S * 1e-3, P[:, 1] / S * 1e-3, P[:, 2] / S * 1e-3, f, 2, off=off)
def burn_at(P_mm):
    return burn_fields(P_mm[:, 0] * 1e-3 / S, P_mm[:, 1] * 1e-3 / S, P_mm[:, 2] * 1e-3 / S)[0]
def hair_mask(P):
    x, y, z = P[:, 0], P[:, 1], P[:, 2]; ax = np.abs(x)
    cen = np.exp(-(ax / 3.0) ** 2)
    hl = crown - (3.4 * cen + 2.1 * (1 - cen)) + 0.5 * (noise2(P, 40, 1.0) - 0.5)
    front = y < hcy - 1.2
    side = (~front) & (ax > 3.4) & (y < hcy + 2.2)
    nape = 86.6 + 1.2 * (noise2(P, 38, 5.0) - 0.5) * 2 + 1.5 * np.clip(ax / 4.5, 0, 1)
    m = np.zeros(len(P), bool)
    m |= front & (z > hl) & (z > 94.3)
    m |= side & (z > ear_top + 0.35)
    m |= (~front) & (~side) & (z > nape)
    m |= (~front) & (ax > 3.4) & (y >= hcy + 2.2) & (z > nape + 1.2)
    m &= burn_at(P) < 0.2
    return m
def beard_mask(P):
    x, y, z = P[:, 0], P[:, 1], P[:, 2]; ax = np.abs(x)
    zone = (y < hcy + 1.0) & (z > chin_z - 1.3) & (z < tipz * S * 1e3 - 0.9) & (ax < 4.6) & (z < 91.4)
    zone &= ~((ax > 3.2) & (z > 89.8))
    patch = smn(0.40, 0.58, fbm3(x * 1e-3 / S, y * 1e-3 / S, z * 1e-3 / S, 45, 3, off=2.0))
    zone &= (burn_at(P) < 0.15)
    return zone, patch
# interpolacion barycentrica sobre triangulos de la cabeza y el cuello
me.calc_loop_triangles()
TRI = np.array([t.vertices[:] for t in me.loop_triangles])
sel = np.array([(V[t, 2].min() > 80.5) for t in TRI]); TRI = TRI[sel]
A, B, C_ = V[TRI[:, 0]], V[TRI[:, 1]], V[TRI[:, 2]]
area = np.linalg.norm(np.cross(B - A, C_ - A), axis=1) / 2; pa = area / area.sum()
rs = np.random.default_rng(21)
def sample(n):
    ti_ = rs.choice(len(TRI), n, p=pa); r1 = np.sqrt(rs.random(n)); r2 = rs.random(n)
    w0, w1, w2 = 1 - r1, r1 * (1 - r2), r1 * r2
    idx = TRI[ti_]
    P = w0[:, None] * V[idx[:, 0]] + w1[:, None] * V[idx[:, 1]] + w2[:, None] * V[idx[:, 2]]
    N = w0[:, None] * VN[idx[:, 0]] + w1[:, None] * VN[idx[:, 1]] + w2[:, None] * VN[idx[:, 2]]
    N /= np.linalg.norm(N, axis=1, keepdims=True)
    wl = lambda a_: w0 * a_[idx[:, 0]] + w1 * a_[idx[:, 1]] + w2 * a_[idx[:, 2]]
    return P, N, wl(W_EARS), wl(W_LIPS), wl(W_NOSE)
def poisson(P, spacing, prio=None, accept=None):
    cell = {}; keep = []
    order = np.arange(len(P)) if prio is None else np.argsort(-prio)
    for i in order:
        if accept is not None and accept[i] < 1.0 and rs.random() > accept[i]: continue
        c = tuple((P[i] // spacing).astype(int)); ok = True
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for dz in (-1, 0, 1):
                    for j in cell.get((c[0] + dx, c[1] + dy, c[2] + dz), ()):
                        if np.linalg.norm(P[j] - P[i]) < spacing: ok = False; break
                    if not ok: break
                if not ok: break
            if not ok: break
        if ok: cell.setdefault(c, []).append(i); keep.append(i)
    return np.array(keep, int)

bvh = BVHTree.FromPolygons([tuple(v.co) for v in me.vertices], [tuple(p.vertices) for p in me.polygons])
def build_cards(name, items, mat, nseg, uv_half):
    """items: dict(P,N,flow,L,W,u0) en mm; cada tarjeta es una cinta con nseg tramos que sigue la superficie y acaba en punta."""
    bm = bmesh.new(); uvl = bm.loops.layers.uv.new("UVMap"); dgl = bm.verts.layers.deform.verify()
    hg = body.vertex_groups  # no se usa; grupo 'head' se crea en el objeto nuevo
    ts = [i / nseg for i in range(nseg + 1)]
    ntris = 0
    for it in items:
        pos = Vector(it["P"] * mm); N = Vector(it["N"]); N.normalize(); L = it["L"] * mm; Wd = it["W"] * mm
        flow = Vector(it["flow"]); pts = [(pos.copy(), N.copy(), Vector((1, 0, 0)))]
        d = flow
        for k in range(1, nseg + 1):
            t = k / nseg
            f = flow + Vector((0, 0, -1)) * it.get("grav", 0.5) * t
            d = f - N * f.dot(N); d.normalize() if d.length > 1e-9 else None
            pos = pos + d * (L / nseg)
            loc, nrm, _, _ = bvh.find_nearest(pos)
            if loc is None: break
            N = (N * 0.5 + nrm * 0.5).normalized()
            pos = loc + N * (it.get("lift0", 0.07) + it.get("lift", 0.22) * t ** 1.3) * mm
            pts.append((pos.copy(), N.copy(), d.copy()))
        if len(pts) < nseg + 1: continue
        rows = []
        for k, (p, n, dd) in enumerate(pts):
            wv = dd.cross(n); wv.normalize() if wv.length > 1e-9 else None
            t = ts[k]
            if k == nseg: rows.append([bm.verts.new(p)]); continue
            wk = Wd * (1 - 0.45 * t ** 1.6)
            rows.append([bm.verts.new(p - wv * wk / 2), bm.verts.new(p + wv * wk / 2)])
        u0 = it["u0"]; u1 = u0 + 0.5
        for k in range(nseg):
            r0, r1 = rows[k], rows[k + 1]
            v0 = ts[k]; v1 = ts[k + 1]
            if len(r1) == 2:
                f = bm.faces.new((r0[0], r0[1], r1[1], r1[0])); uvs = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]; ntris += 2
            else:
                f = bm.faces.new((r0[0], r0[1], r1[0])); uvs = [(u0, v0), (u1, v0), ((u0 + u1) / 2, v1)]; ntris += 1
            for l, uv in zip(f.loops, uvs): l[uvl].uv = uv
    me2 = bpy.data.meshes.new(name); bm.to_mesh(me2); bm.free()
    me2.materials.append(mat)
    for p in me2.polygons: p.use_smooth = True
    o = bpy.data.objects.new(name, me2); sc.collection.objects.link(o)
    hv = o.vertex_groups.new(name="head"); hv.add(list(range(len(me2.vertices))), 1.0, 'REPLACE')
    o.parent = arm; am = o.modifiers.new("Armature", 'ARMATURE'); am.object = arm
    log(name, "tarjetas", len(items), "tris", ntris)
    return ntris

# ------------------------------------------------------------ pelo ------------------------------------------------------------
Pc, Nc, we, wl_, wn = sample(300000)
hm = hair_mask(Pc) & (we < 0.1)
crownw = np.clip((Pc[:, 2] - (crown - 1.6)) / 1.2, 0, 1)
acc = 1.0 - 0.20 * crownw                        # poco pelo arriba
idx = np.where(hm)[0]
keep = idx[poisson(Pc[idx], 0.40, accept=acc[idx])]
log("raices de pelo", len(keep))
hair_items = []
for i in keep:
    P = Pc[i]; N = Nc[i]; x, y, z = P
    out = np.array([x, y - (hcy - 0.5), 0.0]); nr = np.linalg.norm(out); out = out / nr if nr > 1e-6 else np.array([0, -1, 0])
    wd = float(np.clip((crown - z) / 8.0, 0.12, 1.0)); fwd = np.array([0, -1.0, 0]) * (0.28 if y < hcy else 0.0)
    swirl = np.array([-out[1], out[0], 0.0]) * 0.55 * (1 - wd)
    flow = out * (1 - wd) * 1.0 + np.array([0, 0, -1.0]) * wd + fwd + swirl + np.array([0, 0.35, 0]) * (z > 98.5)
    rr = rs.normal(0, 0.18, 3); flow = flow + rr
    L = 2.3 + 0.35 * rs.normal() if z > 91 else 2.1 + (91 - z) / 6.4 * 0.9 + 0.3 * rs.normal()
    if abs(x) > 4.0 and z > 91: L = 1.55 + 0.3 * rs.normal()
    L *= rs.uniform(0.75, 1.15); L = max(L, 1.0)
    hair_items.append(dict(P=P, N=N, flow=flow, L=L, W=rs.uniform(0.48, 0.62), u0=0.5 if rs.random() < 0.08 else 0.0, grav=0.55, lift=0.28))
tr_h = build_cards("hair_cards", hair_items, m_hair, 2, True)

# ------------------------------------------------------------ barba ------------------------------------------------------------
Pb, Nb, we, wl_, wn = sample(400000)
zone, patch = beard_mask(Pb)
mouth_dist = np.abs(Pb[:, 2] - mouth_z)
lips_ex = (wl_ > 0.25) | ((mouth_dist < 0.30) & (np.abs(Pb[:, 0]) < 2.6) & (Pb[:, 1] < hcy - 3))
ok = zone & (we < 0.1) & (wn < 0.1) & ~lips_ex & (Nb[:, 1] < 0.85) & (Nb[:, 2] > -0.98)
idx = np.where(ok)[0]
keep = idx[poisson(Pb[idx], 0.30, accept=np.clip(0.25 + 0.9 * patch[idx], 0, 1))]
log("raices de barba", len(keep))
beard_items = []
for i in keep:
    P = Pb[i]; N = Nb[i]; x, y, z = P
    grey = (np.hypot(x, z - (chin_z + 0.7)) < 2.3 and rs.random() < 0.75) or rs.random() < 0.10
    flow = np.array([x * 0.08, -0.15, -1.0]) + rs.normal(0, 0.25, 3)
    beard_items.append(dict(P=P, N=N, flow=flow, L=rs.uniform(0.45, 0.80), W=rs.uniform(0.17, 0.24), u0=0.5 if grey else 0.0, grav=0.3, lift=0.14, lift0=0.04))
tr_b = build_cards("beard_cards", beard_items, m_hair, 2, True)

# ------------------------------------------------------------ cejas ------------------------------------------------------------
brow_items = []
for s in (1.0, -1.0):
    for k in range(70):
        t = rs.uniform(0, 1); x = s * (0.85 + 3.0 * t)
        if s > 0 and t > 0.64: continue                     # la ceja izquierda (suya) queda cortada en su tercio externo por la quemadura
        arch = 95.85 + 0.45 * math.sin(min(t * 1.25, 1) * math.pi * 0.9) - 0.55 * t ** 2 + 0.12 * rs.normal()
        o = Vector((x * mm, -20 * mm, arch * mm)); hit = bvh.ray_cast(o, Vector((0, 1, 0)))
        if hit[0] is None: continue
        P = np.array(hit[0][:]) * 1e3; N = np.array(hit[1][:])
        flow = np.array([s * (0.5 + 1.1 * t), -0.1, 0.9 - 1.0 * t]) + rs.normal(0, 0.18, 3)
        brow_items.append(dict(P=P, N=N, flow=flow, L=rs.uniform(0.55, 0.95), W=rs.uniform(0.20, 0.28), u0=0.5 if rs.random() < 0.15 else 0.0, grav=0.0, lift=0.12, lift0=0.05))
tr_br = build_cards("brow_cards", brow_items, m_hair, 2, True)
log("tris pelo+barba+cejas", tr_h + tr_b + tr_br)

# ------------------------------------------------------------ tinte del cuero cabelludo y de la barba (color de vertice) ------------------------------------------------------------
hmv = hair_mask(V).astype(np.float64); bz, bp = beard_mask(V); bmv = (bz * bp).astype(np.float64)
adj = [[] for _ in me.vertices]
for e in me.edges: a, b = e.vertices; adj[a].append(b); adj[b].append(a)
for _ in range(3):
    hmv = np.array([(hmv[i] + sum(hmv[j] for j in adj[i])) / (1 + len(adj[i])) for i in range(len(hmv))])
    bmv = np.array([(bmv[i] + sum(bmv[j] for j in adj[i])) / (1 + len(adj[i])) for i in range(len(bmv))])
hmv = np.clip(hmv * 1.3, 0, 1) * (V[:, 2] > 83); bmv = np.clip(bmv * 1.2, 0, 1)
mult = np.clip(1 - 0.50 * hmv - 0.22 * bmv, 0.3, 1)
if "scalp_tint" in me.color_attributes: me.color_attributes.remove(me.color_attributes["scalp_tint"])
ca = me.color_attributes.new("scalp_tint", 'BYTE_COLOR', 'POINT')
col = np.stack([mult * 0.98, mult * 0.97, mult * 1.0, np.ones_like(mult)], 1).astype(np.float32)
ca.data.foreach_set("color", col.ravel())

# UVs polares de los globos: polo = mirada al frente, 5 grados por encima del horizonte
for o in bpy.data.objects:
    if o.name in ("eye_L", "eye_R"):
        m_ = o.data
        while m_.uv_layers: m_.uv_layers.remove(m_.uv_layers[0])
        uvl_ = m_.uv_layers.new(name="UVMap")
        c_ = sum((v.co for v in m_.vertices), Vector()) / len(m_.vertices)
        f_ = Vector((0, -math.cos(math.radians(5)), math.sin(math.radians(5)))); rgt = Vector((1, 0, 0)); up = f_.cross(rgt).normalized() * -1
        rgt = up.cross(f_).normalized()
        for poly in m_.polygons:
            us = []
            for li in poly.loop_indices:
                d_ = (m_.vertices[m_.loops[li].vertex_index].co - c_).normalized()
                tt_ = math.acos(max(-1, min(1, d_.dot(f_)))); ph_ = math.atan2(d_.dot(up), d_.dot(rgt))
                us.append((ph_ / (2 * math.pi) + 0.5, 1 - tt_ / math.pi, tt_))
            ref = [u_[0] for u_ in us if u_[2] > 0.02]; r0 = ref[0] if ref else 0.5
            for li, (u_, v_, t_) in zip(poly.loop_indices, us):
                if t_ <= 0.02: u_ = sum(ref) / len(ref) if ref else 0.5
                while u_ - r0 > 0.5: u_ -= 1
                while u_ - r0 < -0.5: u_ += 1
                uvl_.data[li].uv = (u_, v_)
        o.data.update()
log("UVs de ojos")
# parpados: casquetes de piel (R 0.865 mm) sobre cada globo; el borde sigue la fisura (superior cubre 1/4 del iris, el derecho cae 0,1 mm mas)
for n_ in [o.name for o in bpy.data.objects if o.name.endswith("_lid")]: bpy.data.objects.remove(bpy.data.objects[n_])
m_lid = bpy.data.materials.get("tiny_human_v0b_lid") or bpy.data.materials.new("tiny_human_v0b_lid"); m_lid.use_nodes = True
bl_ = next(n for n in m_lid.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
bl_.inputs["Base Color"].default_value = (0.47, 0.325, 0.25, 1); bl_.inputs["Roughness"].default_value = 0.55
for k_ in ("Subsurface Weight",):
    if k_ in bl_.inputs: bl_.inputs[k_].default_value = 0.25
def lid_bounds(u, side):
    a = 0.97
    if abs(u) >= a: return (0.0, 0.0)
    k = 1 - (u / a) ** 2; tilt = -0.07 * u / a
    return (-0.30 * k ** 0.8 + tilt, (0.25 if side == "L" else 0.15) * k ** 0.7 + tilt)
for side_ in ("L", "R"):
    e_ = bpy.data.objects["eye_" + side_]; c_ = sum((v.co for v in e_.data.vertices), Vector()) / len(e_.data.vertices); sx_ = 1 if side_ == "L" else -1
    bm_ = bmesh.new(); bmesh.ops.create_uvsphere(bm_, u_segments=56, v_segments=28, radius=0.865 * mm)
    bmesh.ops.rotate(bm_, cent=(0, 0, 0), matrix=Matrix.Rotation(math.radians(90), 3, 'X'), verts=bm_.verts)
    kill_ = []
    for f_ in bm_.faces:
        d_ = f_.calc_center_median().normalized()
        if d_.y > -0.26: kill_.append(f_); continue
        co_ = f_.calc_center_median() / mm; u_ = co_.x * sx_; lo_, up_ = lid_bounds(u_, side_)
        if lo_ < co_.z < up_ and abs(u_) < 0.97: kill_.append(f_)
    bmesh.ops.delete(bm_, geom=kill_, context='FACES')
    Rl_ = 0.865 * mm
    for v_ in bm_.verts:
        if not v_.is_boundary or v_.co.normalized().y > -0.30: continue
        u0_, w0_ = v_.co.x / mm * sx_, v_.co.z / mm
        lo, hi = 0.0, 3.0
        for _ in range(30):
            mid = (lo + hi) / 2; b_ = lid_bounds(u0_ * mid, side_)
            if b_[0] < w0_ * mid < b_[1] and abs(u0_ * mid) < 0.97: lo = mid
            else: hi = mid
        x_, z_ = u0_ * lo * sx_ * mm, w0_ * lo * mm
        v_.co = Vector((x_, -math.sqrt(max(Rl_ ** 2 - x_ ** 2 - z_ ** 2, 1e-12)), z_))
    for v_ in bm_.verts: v_.co += c_
    bmesh.ops.triangulate(bm_, faces=bm_.faces[:])
    me_l = bpy.data.meshes.new("eye_" + side_ + "_lid"); bm_.to_mesh(me_l); bm_.free(); me_l.materials.append(m_lid)
    for p_ in me_l.polygons: p_.use_smooth = True
    lo_o = bpy.data.objects.new("eye_" + side_ + "_lid", me_l); sc.collection.objects.link(lo_o)
    hv_ = lo_o.vertex_groups.new(name="head"); hv_.add(list(range(len(me_l.vertices))), 1.0, 'REPLACE')
    lo_o.parent = arm; am_ = lo_o.modifiers.new("Armature", 'ARMATURE'); am_.object = arm
    log("parpado", side_, len(me_l.polygons), "tris")

bpy.ops.wm.save_as_mainfile(filepath=WORK + "/th2_2.blend")
log("OK")
