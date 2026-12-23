# T-630.5e2: pelo de TARJETAS finas (peinado v3c: hacia atras, largo en la nuca) con nacimiento gradual.
# Cambios frente a v3c: tarjetas estrechas con 3-5 pelos de perfil gaussiano (sin rectangulo visible), puntas con alfa adelgazado,
# densidad suave (hair_density2, el mismo campo que oscurece la piel), nada a menos de 0,9 mm de las orejas, nada sobre la quemadura.
# Entrada: stageS(.blend|_test.blend) con la piel nueva. Salida: tiny_human_v3d_head2.blend (final) o hair_test.blend (E2_TEST=1). Reentrante.
import bpy, bmesh, os, sys, math, numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
sys.path.insert(0, "./art/source/3d/characters/_scripts/T-630.5j2")
from e_common import *
TESTM = bool(os.environ.get("E2_TEST")); TEXD = (LAB + "/test_tex") if TESTM else TEX
SRC = os.environ.get("J_SRC", CH + "/tiny_human_v3d_head2.blend"); OUT = os.environ.get("J_OUT", LAB + "/hair_test.blend")
CAP = float(os.environ.get("K_CAP", "0.45")); PROF = [float(x) for x in os.environ.get("K_PROF", "0.10,1.0,1.0,0.55").split(",")]; NSEG = int(os.environ.get("K_NSEG", "3")); CAPLO = float(os.environ.get("K_CAPLO", "0.75"))
LIFTM = float(os.environ.get("J_LIFTM", "1")); LIFT0 = float(os.environ.get("J_LIFT0", "0.06")); ATLAS = os.environ.get("J_ATLAS", "0") == "1"; WB = float(os.environ.get("J_WB", "0")); WR = float(os.environ.get("J_WR", "3.5")); WL0 = float(os.environ.get("J_WL0", "0"))
os.makedirs(TEXD, exist_ok=True)
def log(*a): print("[H]", *a, flush=True)
bpy.ops.wm.open_mainfile(filepath=SRC)
sc = bpy.context.scene; body = bpy.data.objects["TinyHuman_body"]; arm = bpy.data.objects["TinyHuman_body.rig"]; arm.data.pose_position = 'REST'
brow = bpy.data.objects["brow_strands"]; me = body.data
CTX = make_ctx(body); V = CTX["V"]; crown, hcy, ear_top = CTX["crown"], CTX["hcy"], CTX["ear_top"]; W_EARS = CTX["W_EARS"]
VN = np.array([v.normal[:] for v in me.vertices], np.float64)
SEED = int(os.environ.get("E2_SEED", "630"))
rs = np.random.default_rng(SEED)

# ---------------- atlas 4 x 256 x 1024: tarjetas de 3-5 pelos finos, bordes suaves, puntas adelgazadas ----------------
HA, WC = 1024, 256
def hexc(h): return np.array([int(h[i:i + 2], 16) / 255.0 for i in (1, 3, 5)], np.float32)
yy = ((np.arange(HA) + 0.5) / HA)[:, None]; xx = ((np.arange(WC) + 0.5) / WC)[None, :]
NV = 8
def variant(seed, n, grey_p, lmin, lmax, wig, sig, a_root, tone):
    r = np.random.default_rng(seed); a = np.zeros((HA, WC), np.float32); col = np.zeros((HA, WC, 3), np.float32)
    base, grey, tipc = hexc("#4E4036"), hexc("#8A847C"), hexc("#6E5946")      # cerca del cuero cabelludo pintado (castano oscuro), punta algo mas calida
    for i in range(n):
        xi = 0.10 + 0.80 * ((i + 0.5) / n) + r.uniform(-0.3, 0.3) * 0.80 / n; l = r.uniform(lmin, lmax)
        xc = xi + wig * np.sin(2 * math.pi * (yy * r.uniform(0.4, 1.2) + r.uniform(0, 1))) * np.clip(yy * 2, 0, 1)
        s_ = sig * r.uniform(0.8, 1.25) * (1 - 0.72 * smn(0.10, l, yy))               # el pelo se afina hacia la punta
        prof = np.exp(-((xx - xc) / (s_ + 1e-6)) ** 2)
        tip = 1 - smn(l - 0.42, l, yy) * 0.97; ai = prof * tip * (yy < l) * (a_root + (1 - a_root) * smn(0.0, 0.14, yy))
        c = (grey if r.random() < grey_p else base) * tone * r.uniform(0.86, 1.16)
        k = smn(0.15, 0.95, yy)[..., None]; c = (c[None, None, :] * (1 - k) + (c * tipc / base)[None, None, :] * k) * (float(os.environ.get('K_ROOTK', '0.88')) + (1 - float(os.environ.get('K_ROOTK', '0.88'))) * np.clip(yy * 3, 0, 1)[..., None]) * np.ones((1, WC, 1), np.float32)
        better = ai > a; col[better] = c[better]; a = np.maximum(a, ai)
    fill = base * tone * 0.96 * (float(os.environ.get('K_ROOTK', '0.88')) + (1 - float(os.environ.get('K_ROOTK', '0.88'))) * np.clip(yy * 3, 0, 1)[..., None]) * np.ones((1, WC, 1), np.float32)   # color de relleno donde alfa=0: el filtro lineal no mezcla negro en el borde
    aw = np.clip(a * 4.0, 0, 1)[..., None]; col = col * aw + fill * (1 - aw)
    return col, np.clip(a * 1.12, 0, 1)
TONES = [0.92, 1.00, 1.14, 0.96, 1.06, 0.90, 1.20]
VARS = [variant(30 + i, 3 + (i % 3), 0.05 + 0.04 * (i % 4), 0.55, 1.0, 0.030 + 0.006 * (i % 3), 0.030 + 0.007 * ((i * 5) % 4), 0.30, TONES[i]) for i in range(7)]
VARS.append(variant(24, 3, 0.12, 0.40, 0.90, 0.045, 0.026, 0.12, 0.95))
atlas = np.concatenate([v[0] for v in VARS], 1); aa = np.concatenate([v[1] for v in VARS], 1)
nm_img = "tiny_human_v3d_head2_hair_albedo"
if ATLAS:
    if nm_img in bpy.data.images: bpy.data.images.remove(bpy.data.images[nm_img])
    img = bpy.data.images.new(nm_img, NV * WC, HA, alpha=True); img.colorspace_settings.name = 'sRGB'; img.alpha_mode = 'STRAIGHT'
    img.pixels.foreach_set(np.concatenate([np.clip(atlas, 0, 1), aa[..., None]], -1).astype(np.float32).ravel()); img.update()
    img.filepath_raw = f"{TEXD}/{nm_img}.png"; img.file_format = 'PNG'; img.save(); img.pack()
    mn = "tiny_human_v3d_head2_hair"
    if mn in bpy.data.materials: bpy.data.materials.remove(bpy.data.materials[mn])
    mh = bpy.data.materials.new(mn); mh.use_nodes = True; t = mh.node_tree; t.nodes.clear()
    o_ = t.nodes.new("ShaderNodeOutputMaterial"); b_ = t.nodes.new("ShaderNodeBsdfPrincipled"); t.links.new(b_.outputs[0], o_.inputs[0])
    tx = t.nodes.new("ShaderNodeTexImage"); tx.image = img; tx.interpolation = 'Linear'; t.links.new(tx.outputs[0], b_.inputs["Base Color"]); t.links.new(tx.outputs[1], b_.inputs["Alpha"])
    b_.inputs["Roughness"].default_value = 0.52; b_.inputs["Specular IOR Level"].default_value = 0.4
    mh.surface_render_method = 'DITHERED'; mh.use_backface_culling = False
else:
    mh = bpy.data.materials["tiny_human_v3d_head2_hair"]

# ---------------- muestreo ----------------
me.calc_loop_triangles(); TRI = np.array([t_.vertices[:] for t_ in me.loop_triangles]); TRI = TRI[np.array([(V[t_, 2].min() > 80.5) for t_ in TRI])]
A_, B_, C_ = V[TRI[:, 0]], V[TRI[:, 1]], V[TRI[:, 2]]; area = np.linalg.norm(np.cross(B_ - A_, C_ - A_), axis=1) / 2; pa = area / area.sum()
def sample(n):
    ti_ = rs.choice(len(TRI), n, p=pa); r1 = np.sqrt(rs.random(n)); r2 = rs.random(n); w0, w1, w2 = 1 - r1, r1 * (1 - r2), r1 * r2; idx = TRI[ti_]
    P = w0[:, None] * V[idx[:, 0]] + w1[:, None] * V[idx[:, 1]] + w2[:, None] * V[idx[:, 2]]
    N = w0[:, None] * VN[idx[:, 0]] + w1[:, None] * VN[idx[:, 1]] + w2[:, None] * VN[idx[:, 2]]; N /= np.linalg.norm(N, axis=1, keepdims=True)
    wl = lambda a_: w0 * a_[idx[:, 0]] + w1 * a_[idx[:, 1]] + w2 * a_[idx[:, 2]]
    return P, N, wl(W_EARS)
def poisson(P, spacing, accept):
    cell = {}; keep = []
    for i in range(len(P)):
        if accept[i] < 1.0 and rs.random() > accept[i]: continue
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
kd = KDTree(int((W_EARS > 0.3).sum())); ear_ids = np.where(W_EARS > 0.3)[0]
for k, i in enumerate(ear_ids): kd.insert(Vector(V[i] * mm), k)
kd.balance()
EAR_R = 0.95 * mm
def near_ear(p): return kd.find(p)[2] < EAR_R

def path(it, L, nseg):
    pos = Vector(it["P"] * mm); N = Vector(it["N"]).normalized(); flow = Vector(it["flow"])
    pts = [(pos.copy(), N.copy(), flow.normalized())]; pts[0] = (pos + N * (it["cap"] * PROF[0]) * mm, N.copy(), flow.normalized())
    for k in range(1, nseg + 1):
        tk = k / nseg; f = flow + Vector((0, 0, -1)) * it["grav"] * tk; d = f - N * f.dot(N)
        if d.length > 1e-9: d.normalize()
        pos = pos + d * (L * mm / nseg); loc, nrm, _, _ = bvh.find_nearest(pos)
        if loc is None: return None
        N = (N * 0.5 + nrm * 0.5).normalized(); pos = loc + N * (it["cap"] * float(np.interp(tk, np.linspace(0, 1, len(PROF)), PROF))) * mm; pts.append((pos.copy(), N.copy(), d.copy()))
    return pts
def path_ok(pts):
    for p, n_, d in pts:
        if near_ear(p): return False
        loc, nrm, _, dist = bvh.find_nearest(p)   # no atravesar la oreja ni la quemadura: la densidad ya la excluye en la raiz, aqui por si la punta cae encima
        if burn_mm2(np.array([[p.x / mm, p.y / mm, p.z / mm]]))[0] > 0.12: return False
    return True

def build_cards(name, items, nseg):
    bm = bmesh.new(); uvl = bm.loops.layers.uv.new("UVMap"); ntris = 0; used = 0; dropped = 0
    for it in items:
        pts = None
        for sc_ in (1.0, 0.62):
            q = path(it, it["L"] * sc_, nseg)
            if q is not None and path_ok(q): pts = q; break
        if pts is None: dropped += 1; continue
        Wd = it["W"] * mm; rows = []
        for k, (p, n_, dd) in enumerate(pts):
            wv = dd.cross(n_)
            if wv.length > 1e-9: wv.normalize()
            wk = Wd * (1 - 0.15 * k / nseg); rows.append([bm.verts.new(p - wv * wk / 2), bm.verts.new(p + wv * wk / 2)])
        c0 = it["var"] / NV + 0.003; c1 = c0 + 1.0 / NV - 0.006
        if it["flip"]: c0, c1 = c1, c0
        for k in range(nseg):
            r0, r1 = rows[k], rows[k + 1]; v0, v1 = k / nseg, (k + 1) / nseg
            f_ = bm.faces.new((r0[0], r0[1], r1[1], r1[0])); ntris += 2
            for l_, uv in zip(f_.loops, [(c0, v0), (c1, v0), (c1, v1), (c0, v1)]): l_[uvl].uv = uv
        used += 1
    me2 = bpy.data.meshes.new(name); bm.to_mesh(me2); bm.free(); me2.materials.append(mh)
    for p in me2.polygons: p.use_smooth = True
    o = bpy.data.objects.new(name, me2); sc.collection.objects.link(o)
    hv = o.vertex_groups.new(name="head"); hv.add(list(range(len(me2.vertices))), 1.0, 'REPLACE')
    o.parent = arm; o.matrix_parent_inverse = brow.matrix_parent_inverse.copy(); o.matrix_basis = brow.matrix_basis.copy()
    am = o.modifiers.new("Armature", 'ARMATURE'); am.object = arm
    log(name, "tarjetas", used, "descartadas", dropped, "tris", ntris); return ntris

# ---------------- pelo ----------------
for n in ("hair_strands", "hair_cards"):
    if n in bpy.data.objects: bpy.data.objects.remove(bpy.data.objects[n])
Pc, Nc, we = sample(500000)
D = hair_density2(Pc, CTX); idx = np.where((D > 0.28) & (we < 0.1) & (Pc[:, 2] > 85.0))[0]      # nada por debajo de cierta densidad: sin cartas sueltas en la frente
MAXC = int(os.environ.get("E2_MAXC", "1450"))
spacing = float(os.environ.get("E2_SP", "0.40"))
while True:
    rs = np.random.default_rng(SEED); keep = idx[poisson(Pc[idx], spacing, np.clip(D[idx], 0, 1))]
    if len(keep) <= MAXC: break
    spacing *= 1.04
K0 = Pc[keep]; dm = np.linalg.norm(K0[:, None, :] - K0[None, :, :], axis=2); nb = (dm < 1.5).sum(1) - 1
keep = keep[nb >= 5]       # raices aisladas fuera
log("raices", len(keep), "espaciado", round(spacing, 3), "aisladas quitadas", int((nb < 5).sum()))
rs = np.random.default_rng(SEED + 1); whorl = np.array([0.7, hcy + 2.4, crown]); items = []
for i in keep:
    P = Pc[i]; N = Nc[i]; x, y, z = P; ax_ = abs(x); sgn = 1.0 if x >= 0 else -1.0; d_ = float(D[i])
    topness = float(smn(crown - 5.5, crown - 1.5, z))
    back = np.array([sgn * min(ax_ / 3.5, 1.0) * 0.55, 1.0, 0.0])
    wout = np.array([x - whorl[0], y - whorl[1], 0.0]); wn = np.linalg.norm(wout); wout = wout / wn if wn > 1e-6 else np.array([0, 1.0, 0])
    side_zone = (z < ear_top + 2.2) and ax_ > 2.9 and y < hcy + 1.2        # sien/oreja: hacia atras, nunca cae sobre la oreja
    front_zone = y < hcy - 2.0 and z > ear_top + 2.5
    if side_zone: flow = np.array([sgn * 0.10, 1.0, 0.10])
    elif front_zone: flow = np.array([sgn * min(ax_ / 3.5, 1.0) * 0.45, 1.0, 0.20])          # peinado hacia atras: nada cae sobre la frente
    else: flow = topness * (back if y < hcy else 0.55 * back + 0.9 * wout) + (1 - topness) * (np.array([sgn * 0.25, 0.25, -1.0]) if y > hcy - 3.5 else np.array([sgn * 0.3, 0.55, -0.9]))
    flow = flow + rs.normal(0, 0.20, 3)
    if side_zone: L = rs.uniform(1.0, 1.6)
    elif y < hcy - 4.0 and z > crown - 5.5: L = rs.uniform(1.3, 2.0)         # flequillo corto, hacia atras
    elif z < 90.5: L = rs.uniform(2.6, 3.4)                                  # nuca larga
    else: L = rs.uniform(1.9, 2.7)
    var = int(rs.integers(0, 7))
    W = rs.uniform(0.40, 0.72)
    if d_ < 0.55 or (y < hcy - 3.5 and z > crown - 6.0): var = 7 if rs.random() < 0.75 else var; W = rs.uniform(0.26, 0.38); L = min(L, rs.uniform(1.2, 1.8))   # nacimiento: tarjetas finas y cortas
    items.append(dict(P=P, N=N, flow=flow, L=L, W=W, var=var, flip=rs.random() < 0.5, grav=(0.10 if front_zone else 0.45 + 0.9 * (1 - topness)), lift=LIFTM * (rs.uniform(0.15, 0.35) if var != 7 else rs.uniform(0.20, 0.45)) * (1 + WB * math.exp(-((math.hypot(x - whorl[0], y - whorl[1])) / WR) ** 2)), lift0=LIFT0 + WL0 * math.exp(-((math.hypot(x - whorl[0], y - whorl[1])) / WR) ** 2)))
rc = np.random.default_rng(SEED + 7)
for it in items: it["cap"] = CAP * rc.uniform(CAPLO, 1.0)
tr_h = build_cards("hair_cards", items, NSEG)

def tris(o):
    o.data.calc_loop_triangles(); return len(o.data.loop_triangles)
tot = tris(bpy.data.objects["hair_cards"]) + tris(bpy.data.objects["brow_strands"]) + tris(bpy.data.objects["beard_strands"])
log("TRIS pelo+barba+cejas", tot, "pelo", tr_h)
bpy.data.objects["hair_cards"].visible_shadow = (os.environ.get("K_NOSHADOW", "1") != "1")
bpy.ops.wm.save_as_mainfile(filepath=OUT); log("OK")
