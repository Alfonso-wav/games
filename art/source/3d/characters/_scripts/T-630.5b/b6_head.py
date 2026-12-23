# T-630.5b fase A: parte de tiny_human_v3b.blend (no lo toca). Remodela nariz (4 grados hacia -X, largo del brief) y oreja izquierda (55-65 % de la derecha),
# reconstruye pelo, barba y cejas como tarjetas finas con alfa (atlas nuevo tiny_human_v3c_hair_albedo.png) y escribe humano_lab/t5b/stageA.blend. Reentrante.
import bpy, bmesh, math, sys, os
import numpy as np
sys.path.insert(0, "./art/source/3d/characters/_scripts/T-630.2b")
from th_common import *
from mathutils import Vector
from mathutils.bvhtree import BVHTree
def log(*a): print("[A]", *a, flush=True)
mm = 1e-3
bpy.ops.wm.open_mainfile(filepath=CH + "/tiny_human_v3b.blend")
sc = bpy.context.scene; body = bpy.data.objects["TinyHuman_body"]; arm = bpy.data.objects["TinyHuman_body.rig"]
arm.data.pose_position = 'REST'; bpy.context.view_layer.update()
me = body.data
log("shape keys", me.shape_keys, "modificadores", [m.type for m in body.modifiers], "world", [round(x, 3) for x in body.matrix_world.translation])
def smn(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def arr(): return np.array([v.co[:] for v in me.vertices], np.float64) * 1e3
def vg_w(name):
    w = np.zeros(len(me.vertices)); gi = body.vertex_groups[name].index
    for v in me.vertices:
        for g in v.groups:
            if g.group == gi: w[v.index] = g.weight
    return w
W_EARS, W_LIPS = vg_w("ears"), vg_w("lips")
V = arr()
def raycast_front(x, z):
    dg = bpy.context.evaluated_depsgraph_get(); b = BVHTree.FromObject(body, dg); h = b.ray_cast(Vector((x * mm, -0.05, z * mm)), Vector((0, 1, 0)))
    return None if h[0] is None else h[0] * 1e3
def nose_measure(tag):
    dg = bpy.context.evaluated_depsgraph_get(); b = BVHTree.FromObject(body, dg); best = None
    for x in np.arange(-1.3, 1.31, 0.1):
        for z in np.arange(90.4, 92.4, 0.1):
            h = b.ray_cast(Vector((x * mm, -0.05, z * mm)), Vector((0, 1, 0)))
            if h[0] is not None and (best is None or h[0].y < best.y): best = h[0].copy()
    tip = best * 1e3; root = raycast_front(0.0, 94.9)
    L = (tip - root).length; ang = math.degrees(math.atan2(tip.x - root.x, root.z - tip.z))
    log("NARIZ", tag, "punta", tuple(round(c, 2) for c in tip), "raiz", tuple(round(c, 2) for c in root), "largo mm", round(L, 2), "(brief 4.29) desvio grados (+ = hacia +X, - = hacia su derecha -X)", round(ang, 2))
def ear_measure(tag):
    V_ = arr(); out = {}
    for nm, sgn in (("izq(+X)", 1), ("der(-X)", -1)):
        ids = np.where((W_EARS > 0.3) & (V_[:, 0] * sgn > 0))[0]; P = V_[ids]
        out[nm] = (P[:, 2].max() - P[:, 2].min(), P[:, 1].max() - P[:, 1].min(), abs(P[:, 0]).max() - abs(P[:, 0]).min())
    r = [out["izq(+X)"][i] / out["der(-X)"][i] for i in range(3)]
    log("OREJAS", tag, {k: tuple(round(c, 2) for c in v) for k, v in out.items()}, "razon izq/der alto, ancho, saliente", [round(c, 2) for c in r], "(brief 0.55-0.65)")
nose_measure("antes"); ear_measure("antes")

# ---------------- nariz ----------------
R = np.array([0.0, -8.83, 94.9]); T = np.array([0.0, -10.34, 91.0]); ax = T - R; Lax = np.linalg.norm(ax); ax /= Lax
rel = V - R; s = rel @ ax / Lax; perp = np.linalg.norm(rel - np.outer(rel @ ax, ax), axis=1)
m = smn(2.0, 1.15, perp) * smn(-0.05, 0.12, s) * (1 - smn(1.12, 1.45, s)) * (V[:, 1] < -7.9) * (V[:, 2] > 89.6) * (V[:, 2] < 95.6)
m *= (1 - smn(0.2, 0.5, W_EARS))
dx = -math.tan(math.radians(4.0)) * Lax * np.clip(s, 0, 1.0) ** 1.15 * m           # la punta se tuerce 4 grados hacia -X (SU derecha)
dz = -0.14 * smn(0.3, 1.0, s) * m                                                    # +0,14 mm de largo
dy = 0.10 * smn(0.75, 1.0, s) * m                                                    # punta un pelo menos de pico
for i in np.where(m > 1e-4)[0]: me.vertices[i].co += Vector((dx[i], dy[i], dz[i])) * mm
me.update(); log("nariz: verts movidos", int((m > 1e-4).sum()))
nose_measure("despues")

# ---------------- oreja izquierda (+X): 0.60 de la derecha ----------------
V = arr()
ids = np.where((W_EARS > 0.3) & (V[:, 0] > 0))[0]; pv = np.array([V[ids, 0].min(), V[ids, 1].mean(), V[ids, 2].mean()])
sx_, sy_, sz_ = 0.85, 0.85, 0.78
for i in np.where((W_EARS > 0.02) & (V[:, 0] > 0))[0]:
    w = float(smn(0.0, 0.7, W_EARS[i])); p = V[i]; q = pv + (p - pv) * np.array([sx_, sy_, sz_])
    me.vertices[i].co += Vector(((q - p) * w)) * mm
me.update(); ear_measure("despues")
V = arr(); VN = np.array([v.normal[:] for v in me.vertices], np.float64)
W_EARS, W_LIPS = vg_w("ears"), vg_w("lips")

# ---------------- constantes de la cabeza ----------------
head_m = (V[:, 2] > 88) & (np.abs(V[:, 0]) < 5.5)
crown = V[(np.abs(V[:, 0]) < 2.5) & (V[:, 2] > 90), 2].max()
yb = V[(V[:, 2] > 91) & (V[:, 2] < 93), 1]; hcy = (yb.min() + yb.max()) / 2
ear_top = V[W_EARS > 0.3, 2].max(); mouth_z = V[W_LIPS > 0.5, 2].mean()
chin_z = LM["chin"] * S * 1e3
log("crown", round(crown, 2), "hcy", round(hcy, 2), "ear_top", round(ear_top, 2), "boca", round(mouth_z, 2), "mentón", round(chin_z, 2))

# ---------------- atlas de pelo 1024x1024: 4 columnas de 256 ----------------
def hexc(h): return np.array([int(h[i:i + 2], 16) / 255.0 for i in (1, 3, 5)], np.float32)
HA, WC = 1024, 256
yy = ((np.arange(HA) + 0.5) / HA)[:, None]; xx = ((np.arange(WC) + 0.5) / WC)[None, :]
def variant(seed, n, grey_p, lmin, lmax, wig, wfill):
    r = np.random.default_rng(seed); a = np.zeros((HA, WC), np.float32); col = np.zeros((HA, WC, 3), np.float32)
    dark, grey = hexc("#3F3A36"), hexc("#8A847C")
    for i in range(n):
        xi = 0.07 + 0.86 * ((i + 0.5) / n) + r.uniform(-0.25, 0.25) * 0.86 / n; w0 = wfill * 0.86 / n * r.uniform(0.8, 1.35); l = r.uniform(lmin, lmax)
        xc = xi + wig * np.sin(2 * math.pi * (yy * r.uniform(0.5, 1.3) + r.uniform(0, 1))) * np.clip(yy * 2, 0, 1)
        w = w0 * (1 - smn(l - 0.34, l, yy) * 0.96) * (yy < l)
        ai = np.clip((1 - np.abs(xx - xc) / (w / 2 + 1e-6)) * 2.4, 0, 1) * (yy < l) * (0.35 + 0.65 * smn(0.0, 0.12, yy))
        c = (grey if r.random() < grey_p else dark) * r.uniform(0.78, 1.25)
        c = c[None, None, :] * (0.62 + 0.46 * yy[..., None]) * np.ones((1, WC, 1), np.float32)
        better = ai > a; col[better] = c[better]; a = np.maximum(a, ai)
    return col, a
VARS = [variant(11, 11, 0.05, 0.42, 1.0, 0.040, 0.55), variant(12, 9, 0.10, 0.38, 1.0, 0.050, 0.62), variant(13, 12, 0.38, 0.42, 1.0, 0.040, 0.55), variant(14, 5, 0.12, 0.30, 0.95, 0.060, 0.50)]
atlas = np.concatenate([v[0] for v in VARS], 1); aa = np.concatenate([v[1] for v in VARS], 1)
nm_img = "tiny_human_v3c_hair_albedo"
if nm_img in bpy.data.images: bpy.data.images.remove(bpy.data.images[nm_img])
img = bpy.data.images.new(nm_img, 4 * WC, HA, alpha=True); img.colorspace_settings.name = 'sRGB'; img.alpha_mode = 'STRAIGHT'
img.pixels.foreach_set(np.concatenate([np.clip(atlas, 0, 1), aa[..., None]], -1).astype(np.float32).ravel()); img.update()
img.filepath_raw = "./art/source/2d/textures/" + nm_img + ".png"; img.file_format = 'PNG'; img.save(); img.pack()
mh = bpy.data.materials.new("tiny_human_v3c_hair"); mh.use_nodes = True; t = mh.node_tree; t.nodes.clear()
o_ = t.nodes.new("ShaderNodeOutputMaterial"); b_ = t.nodes.new("ShaderNodeBsdfPrincipled"); t.links.new(b_.outputs[0], o_.inputs[0])
tx = t.nodes.new("ShaderNodeTexImage"); tx.image = img; tx.interpolation = 'Linear'; t.links.new(tx.outputs[0], b_.inputs["Base Color"]); t.links.new(tx.outputs[1], b_.inputs["Alpha"])
b_.inputs["Roughness"].default_value = 0.52; b_.inputs["Specular IOR Level"].default_value = 0.4
mh.surface_render_method = 'DITHERED'; mh.use_backface_culling = False
for n in [o.name for o in bpy.data.objects if o.name in ("hair_cards", "beard_cards", "brow_cards")]: bpy.data.objects.remove(bpy.data.objects[n])

# ---------------- ruido, mascaras, muestreo ----------------
def noise2(P, f, off): return fbm3(P[:, 0] * mm / S, P[:, 1] * mm / S, P[:, 2] * mm / S, f, 2, off=off)
def burn_at(P): return burn_fields(P[:, 0] * mm / S, P[:, 1] * mm / S, P[:, 2] * mm / S)[0]
def hair_mask(P):
    x, y, z = P[:, 0], P[:, 1], P[:, 2]; ax_ = np.abs(x); cen = np.exp(-(ax_ / 3.0) ** 2)
    hl = crown - (3.4 * cen + 2.1 * (1 - cen)) + 0.30 * (noise2(P, 40, 1.0) - 0.5) * 2 + 0.55 * np.exp(-((ax_ - 3.1) / 0.9) ** 2)   # entradas en las sienes
    front = y < hcy - 1.2; side = (~front) & (ax_ > 3.4) & (y < hcy + 2.2)
    nape = 86.6 + 1.2 * (noise2(P, 38, 5.0) - 0.5) * 2 + 1.5 * np.clip(ax_ / 4.5, 0, 1)
    mk = np.zeros(len(P), bool)
    mk |= front & (z > hl) & (z > 94.3); mk |= side & (z > ear_top + 0.35); mk |= (~front) & (~side) & (z > nape)
    mk |= (~front) & (ax_ > 3.4) & (y >= hcy + 2.2) & (z > nape + 1.2)
    mk &= burn_at(P) < 0.2
    return mk
def beard_mask(P):
    x, y, z = P[:, 0], P[:, 1], P[:, 2]; ax_ = np.abs(x)
    zone = (y < hcy + 1.0) & (z > chin_z - 1.3) & (z < tipz * S * 1e3 - 0.9) & (ax_ < 4.6) & (z < 91.4); zone &= ~((ax_ > 3.2) & (z > 89.8))
    patch = smn(0.36, 0.55, fbm3(x * mm / S, y * mm / S, z * mm / S, 45, 3, off=2.0)); zone &= (burn_at(P) < 0.15)
    return zone, patch
me.calc_loop_triangles(); TRI = np.array([t_.vertices[:] for t_ in me.loop_triangles]); TRI = TRI[np.array([(V[t_, 2].min() > 80.5) for t_ in TRI])]
A_, B_, C_ = V[TRI[:, 0]], V[TRI[:, 1]], V[TRI[:, 2]]; area = np.linalg.norm(np.cross(B_ - A_, C_ - A_), axis=1) / 2; pa = area / area.sum()
rs = np.random.default_rng(31)
def sample(n):
    ti_ = rs.choice(len(TRI), n, p=pa); r1 = np.sqrt(rs.random(n)); r2 = rs.random(n); w0, w1, w2 = 1 - r1, r1 * (1 - r2), r1 * r2; idx = TRI[ti_]
    P = w0[:, None] * V[idx[:, 0]] + w1[:, None] * V[idx[:, 1]] + w2[:, None] * V[idx[:, 2]]
    N = w0[:, None] * VN[idx[:, 0]] + w1[:, None] * VN[idx[:, 1]] + w2[:, None] * VN[idx[:, 2]]; N /= np.linalg.norm(N, axis=1, keepdims=True)
    wl = lambda a_: w0 * a_[idx[:, 0]] + w1 * a_[idx[:, 1]] + w2 * a_[idx[:, 2]]
    return P, N, wl(W_EARS), wl(W_LIPS)
def poisson(P, spacing, accept=None):
    cell = {}; keep = []
    for i in range(len(P)):
        if accept is not None and accept[i] < 1.0 and rs.random() > accept[i]: continue
        c = tuple((P[i] // spacing).astype(int)); ok = True
        for dx_ in (-1, 0, 1):
            for dy_ in (-1, 0, 1):
                for dz_ in (-1, 0, 1):
                    for j in cell.get((c[0] + dx_, c[1] + dy_, c[2] + dz_), ()):
                        if np.linalg.norm(P[j] - P[i]) < spacing: ok = False; break
                    if not ok: break
                if not ok: break
            if not ok: break
        if ok: cell.setdefault(c, []).append(i); keep.append(i)
    return np.array(keep, int)
bvh = BVHTree.FromPolygons([tuple(v.co) for v in me.vertices], [tuple(p.vertices) for p in me.polygons])
def build_cards(name, items, nseg):
    bm = bmesh.new(); uvl = bm.loops.layers.uv.new("UVMap"); ntris = 0
    for it in items:
        pos = Vector(it["P"] * mm); N = Vector(it["N"]).normalized(); L = it["L"] * mm; Wd = it["W"] * mm; flow = Vector(it["flow"])
        pts = [(pos.copy(), N.copy(), flow.normalized())]
        for k in range(1, nseg + 1):
            tk = k / nseg; f = flow + Vector((0, 0, -1)) * it.get("grav", 0.5) * tk
            d = f - N * f.dot(N)
            if d.length > 1e-9: d.normalize()
            pos = pos + d * (L / nseg); loc, nrm, _, _ = bvh.find_nearest(pos)
            if loc is None: break
            N = (N * 0.5 + nrm * 0.5).normalized(); pos = loc + N * (it.get("lift0", 0.06) + it.get("lift", 0.25) * tk ** 1.3) * mm; pts.append((pos.copy(), N.copy(), d.copy()))
        if len(pts) < nseg + 1: continue
        rows = []
        for k, (p, n_, dd) in enumerate(pts):
            wv = dd.cross(n_)
            if wv.length > 1e-9: wv.normalize()
            wk = Wd * (1 - 0.12 * k / nseg); rows.append([bm.verts.new(p - wv * wk / 2), bm.verts.new(p + wv * wk / 2)])
        c0 = it["var"] * 0.25 + 0.006; c1 = c0 + 0.25 - 0.012
        if it.get("flip"): c0, c1 = c1, c0
        for k in range(nseg):
            r0, r1 = rows[k], rows[k + 1]; v0, v1 = k / nseg, (k + 1) / nseg
            f_ = bm.faces.new((r0[0], r0[1], r1[1], r1[0])); ntris += 2
            for l_, uv in zip(f_.loops, [(c0, v0), (c1, v0), (c1, v1), (c0, v1)]): l_[uvl].uv = uv
    me2 = bpy.data.meshes.new(name); bm.to_mesh(me2); bm.free(); me2.materials.append(mh)
    for p in me2.polygons: p.use_smooth = True
    o = bpy.data.objects.new(name, me2); sc.collection.objects.link(o)
    hv = o.vertex_groups.new(name="head"); hv.add(list(range(len(me2.vertices))), 1.0, 'REPLACE')
    o.parent = arm; am = o.modifiers.new("Armature", 'ARMATURE'); am.object = arm
    log(name, "tarjetas", len(items), "tris", ntris); return ntris

# ---------------- pelo ----------------
Pc, Nc, we, wl_ = sample(400000)
hm = hair_mask(Pc) & (we < 0.1); idx = np.where(hm)[0]
clump = smn(0.30, 0.62, noise2(Pc[idx], 16, 3.0)); crownw = smn(crown - 2.2, crown - 0.6, Pc[idx, 2]); sidew = smn(crown - 3.5, crown - 6.5, Pc[idx, 2])
dens = (0.42 + 0.58 * clump) * (1 - 0.55 * crownw) * (0.9 + 0.1 * sidew)
keep = idx[poisson(Pc[idx], 0.50, accept=dens)]; log("raices de pelo", len(keep))
hair_items = []; whorl = np.array([0.7, hcy + 2.4, crown])
for i in keep:
    P = Pc[i]; N = Nc[i]; x, y, z = P; ax_ = abs(x); sgn = 1.0 if x >= 0 else -1.0
    topness = float(smn(crown - 5.5, crown - 1.5, z))                              # 1 arriba, 0 en los lados y la nuca
    back = np.array([sgn * min(ax_ / 3.5, 1.0) * 0.55, 1.0, 0.0])                   # peinado hacia atras y a los lados: la frente queda libre
    wout = np.array([P[0] - whorl[0], P[1] - whorl[1], 0.0]); wn = np.linalg.norm(wout); wout = wout / wn if wn > 1e-6 else np.array([0, 1.0, 0])
    flow = topness * (back if y < hcy else 0.55 * back + 0.9 * wout) + (1 - topness) * (np.array([sgn * 0.25, 0.25, -1.0]) if y > hcy - 3.5 else np.array([sgn * 0.3, 0.55, -0.9]))
    flow = flow + rs.normal(0, 0.22, 3)
    if y < hcy - 4.0 and z > crown - 5.0: L = rs.uniform(1.5, 2.2)                  # flequillo corto, hacia atras
    elif z < 90.5: L = rs.uniform(2.6, 3.4)                                         # nuca larga
    else: L = rs.uniform(2.0, 2.9)
    r = rs.random(); var = 0 if r < 0.52 else (1 if r < 0.82 else (2 if r < 0.92 else 3))
    W = rs.uniform(0.70, 1.0) if var != 3 else rs.uniform(0.28, 0.45)
    if y < hcy - 3.5 and z > crown - 6.0: W = rs.uniform(0.30, 0.46); L = min(L, rs.uniform(1.2, 1.8)); var = 3 if rs.random() < 0.7 else var
    hair_items.append(dict(P=P, N=N, flow=flow, L=L, W=W, var=var, flip=rs.random() < 0.5, grav=0.45 + 0.9 * (1 - topness), lift=rs.uniform(0.18, 0.40) if var != 3 else rs.uniform(0.5, 1.1)))
tr_h = build_cards("hair_cards", hair_items, 3)

# ---------------- barba ----------------
Pb, Nb, we, wl_ = sample(400000); zone, patch = beard_mask(Pb); mouth_dist = np.abs(Pb[:, 2] - mouth_z)
lips_ex = (wl_ > 0.25) | ((mouth_dist < 0.30) & (np.abs(Pb[:, 0]) < 2.6) & (Pb[:, 1] < hcy - 3))
ok = zone & (we < 0.1) & ~lips_ex & (Nb[:, 1] < 0.85) & (Nb[:, 2] > -0.98); idx = np.where(ok)[0]
keep = idx[poisson(Pb[idx], 0.34, accept=np.clip(0.30 + 0.9 * patch[idx], 0, 1))]; log("raices de barba", len(keep))
beard_items = []
for i in keep:
    P = Pb[i]; N = Nb[i]; x, y, z = P; chin_d = math.hypot(x, z - (chin_z + 0.7))
    grey = rs.random() < (0.65 if chin_d < 2.3 else 0.07)
    flow = np.array([x * 0.12, -0.15, -1.0]) + rs.normal(0, 0.50, 3)
    beard_items.append(dict(P=P, N=N, flow=flow, L=rs.uniform(0.7, 1.6), W=rs.uniform(0.30, 0.42), var=2 if grey else int(rs.random() < 0.4), flip=rs.random() < 0.5, grav=0.5, lift=0.16, lift0=0.04))
tr_b = build_cards("beard_cards", beard_items, 2)

# ---------------- cejas ----------------
brow_items = []
for sgn in (1.0, -1.0):
    for k in range(62):
        tt = rs.uniform(0, 1); x = sgn * (0.85 + 3.0 * tt)
        if sgn > 0 and tt > 0.64: continue                      # la ceja izquierda queda cortada en su tercio externo por la quemadura
        arch = 95.85 + 0.45 * math.sin(min(tt * 1.25, 1) * math.pi * 0.9) - 0.55 * tt ** 2 + 0.10 * rs.normal()
        h = bvh.ray_cast(Vector((x * mm, -20 * mm, arch * mm)), Vector((0, 1, 0)))
        if h[0] is None: continue
        P = np.array(h[0][:]) * 1e3; N = np.array(h[1][:]); flow = np.array([sgn * (0.9 + 0.8 * tt), -0.05, 0.35 - 0.8 * tt]) + rs.normal(0, 0.12, 3)
        brow_items.append(dict(P=P, N=N, flow=flow, L=rs.uniform(0.7, 1.05), W=rs.uniform(0.26, 0.36), var=3 if rs.random() < 0.85 else 1, flip=rs.random() < 0.5, grav=0.0, lift=0.10, lift0=0.05))
tr_br = build_cards("brow_cards", brow_items, 2)
log("TRIS pelo+barba+cejas", tr_h + tr_b + tr_br)

# ---------------- tinte del cuero cabelludo y la barba ----------------
hmv = hair_mask(V).astype(np.float64); bz, bp = beard_mask(V); bmv = (bz * bp).astype(np.float64); adj = [[] for _ in me.vertices]
for e in me.edges: a, b = e.vertices; adj[a].append(b); adj[b].append(a)
for _ in range(3):
    hmv = np.array([(hmv[i] + sum(hmv[j] for j in adj[i])) / (1 + len(adj[i])) for i in range(len(hmv))]); bmv = np.array([(bmv[i] + sum(bmv[j] for j in adj[i])) / (1 + len(adj[i])) for i in range(len(bmv))])
hmv = np.clip(hmv * 1.3, 0, 1) * (V[:, 2] > 83); bmv = np.clip(bmv * 1.2, 0, 1); mult = np.clip(1 - 0.50 * hmv - 0.22 * bmv, 0.3, 1)
if "scalp_tint" in me.color_attributes: me.color_attributes.remove(me.color_attributes["scalp_tint"])
ca = me.color_attributes.new("scalp_tint", 'BYTE_COLOR', 'POINT'); ca.data.foreach_set("color", np.stack([mult * 0.98, mult * 0.97, mult, np.ones_like(mult)], 1).astype(np.float32).ravel())
os.makedirs("C:/Users/usuario/humano_lab/t5b", exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath="C:/Users/usuario/humano_lab/t5b/stageA.blend"); log("OK")
