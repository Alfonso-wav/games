# T-630.6c19 t19: horneado procedural a imagenes (numpy): atlas B (tela y cuero) y C (metal y equipo), 2048, albedo/normal/rough(/metal).
# Cambios frente a t18: las mascaras de desgaste, barro, oxido y patina se calculan en el ESPACIO 3D (ruido de valor 3D en mm, varias octavas,
# interpolacion quintica), no en pixeles de UV; asi no hay bloques ni cortes en las costuras. El metal desnudo es una linea fina a lo largo de las
# aristas convexas (distancia 3D a la arista, por triangulo). Laton y cobre con metalico 1 y color F0 fisico (sin subir el albedo).
# Reentrante: lee los nombres de material originales de o['c18_orig_mats'].
# blender -b --python t19_bake.py -- <v7.blend> <carpeta_texturas>
import sys, os, math, time, numpy as np, bpy, bmesh
sys.path.insert(0, "./art/source/3d/characters/_scripts/T-630.6c19")
from g18lib import Skin, vweights
from mathutils import Vector
from mathutils.bvhtree import BVHTree
a = sys.argv[sys.argv.index('--') + 1:]; BL, TEXD = a[0], a[1]; os.makedirs(TEXD, exist_ok=True)
T0 = time.time(); N = 2048
bpy.ops.wm.open_mainfile(filepath=BL)
Bset = {'c2_cuero', 'c2_lana', 'c2_lona', 'c7_fieltro', 'v4_tela_paraguas', 'c2_goma', 'v4_goma', 'c17_puntada', 'c18_remiendo', 'v4_lino', 'c2_membrana', 'drill_madera'}
Cset = {'c2_acero', 'c2_laton', 'c3_laton_torno', 'v5_laton_roce', 'drill_acero', 'drill_filo', 'drill_laton', 'drill_barro', 'c7_cal', 'c7_carburo', 'c7_reflector'}
SKIP = {'beard_strands', 'brow_strands', 'hair_cards', 'hair_cards_full', 'eye_L', 'eye_R'}
objs = [o for o in bpy.data.objects if o.type == 'MESH' and o.name not in SKIP and not o.hide_render and o.visible_get()]
for o in objs:
    if 'c18_orig_mats' not in o: o['c18_orig_mats'] = [m.name if m else '' for m in o.data.materials]
    for m in o.data.materials:
        if m and not m.name.startswith(('c18_tela', 'c18_metal', 'c19_')): m.use_fake_user = True
def grpname(oname, mn):
    if oname == 'TinyHuman_body': return 'B' if mn == 'v4_tela_paraguas' else None
    return 'B' if mn in Bset else 'C' if mn in Cset else 'N'
def props(mn):
    m = bpy.data.materials.get(mn); c, r, mt = (.5, .5, .5, 1), .6, 0.0
    if m and m.node_tree:
        for nd in m.node_tree.nodes:
            if nd.type == 'BSDF_PRINCIPLED': c = tuple(nd.inputs['Base Color'].default_value); r = nd.inputs['Roughness'].default_value; mt = nd.inputs['Metallic'].default_value; break
    return np.array(c[:3], np.float32), r, mt
def ss1(a_, b_, x): t = min(max((x - a_) / (b_ - a_), 0.0), 1.0); return t * t * (3 - 2 * t)
# ---- geometria posada, normales, AO, borde por vertice y fuerza de arista convexa por triangulo
rig = bpy.data.objects['TinyHuman_body.rig']; sk = Skin(rig); GV = []; GF = []; D = {}
for oi, o in enumerate(objs):
    me = o.data; n = len(me.vertices)
    if any(m.type == 'ARMATURE' for m in o.modifiers):
        W = vweights(o); P = []
        for i, v in enumerate(me.vertices):
            try: P.append(sk.mat(W[i])[0] @ (o.matrix_world @ v.co))
            except Exception: P.append(o.matrix_world @ v.co)
    else: P = [o.matrix_world @ v.co for v in me.vertices]
    P = np.array([tuple(p) for p in P], np.float64) * 1000.0; me.calc_loop_triangles(); T = len(me.loop_triangles)
    tv = np.empty(T * 3, np.int32); me.loop_triangles.foreach_get('vertices', tv); tv = tv.reshape(-1, 3)
    fn = np.cross(P[tv[:, 1]] - P[tv[:, 0]], P[tv[:, 2]] - P[tv[:, 0]]); vn = np.zeros_like(P)
    for k in range(3): np.add.at(vn, tv[:, k], fn)
    vn /= np.maximum(np.linalg.norm(vn, axis=1, keepdims=True), 1e-20)
    bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table(); ed = np.zeros(n, np.float32); sd = {}
    for e in bm.edges:
        nf = len(e.link_faces)
        if nf == 2: s = ss1(.30, .90, e.calc_face_angle(0.0)) if e.is_convex else 0.0
        elif nf == 1: s = .35
        else: s = 0.0
        if s > 0: i0, i1 = e.verts[0].index, e.verts[1].index; sd[(min(i0, i1), max(i0, i1))] = s
    for v in bm.verts:
        ang = 0.0; cv = 0.0; ln = 0
        for e in v.link_edges:
            ang = max(ang, e.calc_face_angle(0.0) if len(e.link_faces) == 2 else 1.0)
            w = e.other_vert(v); d = w.co - v.co; L = d.length
            if L > 0: cv += -(d.dot(v.normal)) / L; ln += 1
        ed[v.index] = min(1.0, ang / 1.2 * .75 + max(cv / max(ln, 1), 0) * .4)
    bm.free()
    es = np.zeros((T, 3), np.float32)
    for k in range(3):
        va = tv[:, (k + 1) % 3]; vb = tv[:, (k + 2) % 3]
        for t in range(T):
            x, y = int(va[t]), int(vb[t]); es[t, k] = sd.get((x, y) if x < y else (y, x), 0.0)
    ar2 = np.linalg.norm(fn, axis=1); eh = np.zeros((T, 3), np.float32)
    for k in range(3):
        el = np.linalg.norm(P[tv[:, (k + 1) % 3]] - P[tv[:, (k + 2) % 3]], axis=1); eh[:, k] = ar2 / np.maximum(el, 1e-6)
    D[oi] = dict(P=P, vn=vn, ed=ed, tv=tv, es=es, eh=eh, base=len(GV)); GV += [tuple(p) for p in P / 1000.0]
    GF += [tuple(D[oi]['base'] + t) for t in tv]
bvh = BVHTree.FromPolygons(GV, GF)
dirs = []
for i in range(12):
    z = (i + .5) / 12; r = math.sqrt(1 - z); ph = i * 2.399963; dirs.append((r * math.cos(ph), r * math.sin(ph), math.sqrt(z)))
for oi, o in enumerate(objs):
    P = D[oi]['P'] / 1000.0; vn = D[oi]['vn']; ao = np.ones(len(P), np.float32)
    for i in range(len(P)):
        n_ = Vector(tuple(vn[i])); t = n_.cross(Vector((1, 0, 0)) if abs(n_.x) < .9 else Vector((0, 1, 0))).normalized(); b = n_.cross(t); p = Vector(tuple(P[i])) + n_ * 2e-5; h = 0
        for dx, dy, dz in dirs:
            if bvh.ray_cast(p, t * dx + b * dy + n_ * dz, .003)[0] is not None: h += 1
        ao[i] = 1 - h / 12.0
    D[oi]['ao'] = ao
print('[T] AO listo %.1fs' % (time.time() - T0))
flame = [o for o in objs if o.name == 'c7_lampara_llama'][0]; FL = D[objs.index(flame)]['P'].mean(0)
# ---- triangulos por grupo
def build(G):
    TUV = []; TA = []; TM = []; TO = []; TE = []; TH = []; names = []; mi = {}
    for oi, o in enumerate(objs):
        me = o.data; tl = me.loop_triangles; T = len(tl)
        if T == 0: continue
        tl_ = np.empty(T * 3, np.int32); tl.foreach_get('loops', tl_); tl_ = tl_.reshape(-1, 3); tp = np.empty(T, np.int32); tl.foreach_get('polygon_index', tp)
        pm = np.empty(len(me.polygons), np.int32); me.polygons.foreach_get('material_index', pm); tm = pm[tp]
        uvl = me.uv_layers['UV_cloth' if o.name == 'TinyHuman_body' else 'UVMap']; uv = np.empty(len(me.loops) * 2, np.float32); uvl.data.foreach_get('uv', uv); uv = uv.reshape(-1, 2)
        on = o['c18_orig_mats']; sg = np.array([grpname(o.name, on[s] if s < len(on) else '') == G for s in range(max(len(on), int(pm.max()) + 1))]); keep = sg[tm]
        if not keep.any(): continue
        d = D[oi]; A = np.concatenate([d['P'], d['ao'][:, None], d['ed'][:, None]], axis=1).astype(np.float32)
        for s in set(tm[keep].tolist()):
            nm = on[s] if s < len(on) else ''
            if nm not in mi: mi[nm] = len(mi); names.append(nm)
        TUV.append(uv[tl_[keep]]); TA.append(A[d['tv'][keep]]); TM.append(np.array([mi[on[s] if s < len(on) else ''] for s in tm[keep]], np.int16)); TO.append(np.full(int(keep.sum()), oi, np.int16))
        TE.append(d['es'][keep]); TH.append(d['eh'][keep])
    return np.concatenate(TUV), np.concatenate(TA), np.concatenate(TM), np.concatenate(TO), names, np.concatenate(TE), np.concatenate(TH)
def raster(G):
    UV, A, M, O, names, E, H = build(G); cnt = np.zeros((N, N), np.int8); mat = np.full((N, N), -1, np.int16); ob = np.full((N, N), -1, np.int16); at = np.zeros((N, N, 7), np.float32); at[..., 5] = 99.0
    for t in range(len(UV)):
        u = UV[t].astype(np.float64) * N; x0 = max(int(math.floor(u[:, 0].min() - .5)), 0); x1 = min(int(math.ceil(u[:, 0].max() - .5)), N - 1); y0 = max(int(math.floor(u[:, 1].min() - .5)), 0); y1 = min(int(math.ceil(u[:, 1].max() - .5)), N - 1)
        if x1 < x0 or y1 < y0: continue
        d = (u[1, 1] - u[2, 1]) * (u[0, 0] - u[2, 0]) + (u[2, 0] - u[1, 0]) * (u[0, 1] - u[2, 1])
        if abs(d) < 1e-12: continue
        px = np.arange(x0, x1 + 1)[None, :] + .5; py = np.arange(y0, y1 + 1)[:, None] + .5
        l0 = ((u[1, 1] - u[2, 1]) * (px - u[2, 0]) + (u[2, 0] - u[1, 0]) * (py - u[2, 1])) / d; l1 = ((u[2, 1] - u[0, 1]) * (px - u[2, 0]) + (u[0, 0] - u[2, 0]) * (py - u[2, 1])) / d; l2 = 1 - l0 - l1
        ins = (l0 >= -1e-9) & (l1 >= -1e-9) & (l2 >= -1e-9)
        if not ins.any(): continue
        sl = (slice(y0, y1 + 1), slice(x0, x1 + 1)); cnt[sl] += ins; mat[sl][ins] = M[t]; ob[sl][ins] = O[t]
        val = (l0[..., None] * A[t, 0] + l1[..., None] * A[t, 1] + l2[..., None] * A[t, 2]).astype(np.float32); sub = at[sl]; sub[ins, :5] = val[ins]
        if E[t].any():       # distancia 3D (mm) a la arista convexa mas cercana: el baricentro k por la altura del vertice k sobre la arista opuesta
            lk = (l0, l1, l2); pd = np.full(l0.shape, 99.0, np.float32); ps = np.zeros(l0.shape, np.float32)
            for k in range(3):
                if E[t, k] <= 0: continue
                dk = np.clip(lk[k], 0, 1) * H[t, k]; better = dk < pd; pd = np.where(better, dk, pd); ps = np.where(better, E[t, k], ps)
            sub[ins, 5] = pd[ins]; sub[ins, 6] = ps[ins]
    cov = cnt > 0; ov = cnt >= 2
    top = np.bincount(ob[ov].astype(np.int64), minlength=len(objs)) if ov.any() else np.zeros(len(objs), int)
    print('[O] grupo %s: tris %d, pixeles cubiertos %d (%.1f%% del atlas), solapados %d (%.3f%% de lo cubierto) objetos: %s' % (G, len(UV), cov.sum(), 100 * cov.mean(), ov.sum(), 100 * ov.sum() / max(cov.sum(), 1), [(objs[i].name, int(top[i])) for i in np.argsort(-top)[:5] if top[i] > 0]))
    return dict(cov=cov, mat=mat, ob=ob, A=at, names=names, ov=int(ov.sum()))
# ---- ruido de UV (solo la tela y el cuero de B, que no se tocan) y utilidades
def noise(ry, rx, seed):
    g = np.random.default_rng(seed).random((ry + 1, rx + 1)).astype(np.float32)
    def ax(n, r):
        c = np.arange(n, dtype=np.float32) * r / n; i0 = np.floor(c).astype(np.int32); f = c - i0; f = f * f * (3 - 2 * f); return i0, np.minimum(i0 + 1, r), f
    y0, y1, fy = ax(N, ry); x0, x1, fx = ax(N, rx)
    rows = g[y0] * (1 - fy)[:, None] + g[y1] * fy[:, None]
    return rows[:, x0] * (1 - fx)[None, :] + rows[:, x1] * fx[None, :]
ss = lambda a_, b_, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a_) / (b_ - a_), 0, 1))
def blur(a_, k):
    for _ in range(2):
        for ax_ in (0, 1):
            c = np.cumsum(np.concatenate([np.take(a_, range(-k, 0), ax_), a_, np.take(a_, range(0, k + 1), ax_)], ax_), ax_, dtype=np.float64)
            a_ = ((np.take(c, range(2 * k + 1, c.shape[ax_]), ax_) - np.take(c, range(0, c.shape[ax_] - 2 * k - 1), ax_)) / (2 * k + 1)).astype(np.float32)
    return a_
def soft(a_, k=2): b = blur(a_, k); return np.clip((b - b.mean()) / max(b.std(), 1e-4) * .17 + .5, 0, 1)
# ---- ruido de valor 3D (mm), continuo en las costuras: solo se evalua en los pixeles cubiertos
MASK = np.uint64(0xFFFFFFFF)
def hash3(ix, iy, iz, seed):
    h = (ix * 1597334677 + iy * 3812015801 + iz * 2798796415 + seed * 1013904223) & 0xFFFFFFFF; h = h.astype(np.uint64)
    h = ((h ^ (h >> np.uint64(15))) * np.uint64(2246822519)) & MASK; h = ((h ^ (h >> np.uint64(13))) * np.uint64(3266489917)) & MASK; h = h ^ (h >> np.uint64(16))
    return (h & np.uint64(0xFFFF)).astype(np.float32) / 65535.0
def vnoise3(Q, seed):
    i = np.floor(Q).astype(np.int64); f = (Q - i).astype(np.float32); u = f * f * f * (f * (f * 6 - 15) + 10); ix, iy, iz = i[:, 0], i[:, 1], i[:, 2]; ux, uy, uz = u[:, 0], u[:, 1], u[:, 2]
    def c(dx, dy, dz): return hash3(ix + dx, iy + dy, iz + dz, seed)
    x00 = c(0, 0, 0) * (1 - ux) + c(1, 0, 0) * ux; x10 = c(0, 1, 0) * (1 - ux) + c(1, 1, 0) * ux; x01 = c(0, 0, 1) * (1 - ux) + c(1, 0, 1) * ux; x11 = c(0, 1, 1) * (1 - ux) + c(1, 1, 1) * ux
    return (x00 * (1 - uy) + x10 * uy) * (1 - uz) + (x01 * (1 - uy) + x11 * uy) * uz
CV = None; PC = None
def setcov(R):
    global CV, PC
    CV = R['cov']; PC = R['A'][..., :3][CV].astype(np.float64)
def fbm3(size, seed, octs=3, w=(.55, .30, .15)):
    sz = np.array(size if hasattr(size, '__len__') else (size,) * 3, np.float64); out = np.zeros(len(PC), np.float32); tot = 0.0
    for o in range(octs):
        out += w[o] * vnoise3(PC / sz * (2 ** o) + seed * 7.31, seed * 13 + o); tot += w[o]
    full = np.zeros((N, N), np.float32); full[CV] = out / tot; return full
def stretch(a_, seed=0): return a_
def dilate(arr, mask, it=6):
    arr = arr.copy(); m = mask.copy()
    for _ in range(it):
        nm = m.copy()
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            sm_ = np.roll(m, (dy, dx), (0, 1)); sa = np.roll(arr, (dy, dx), (0, 1)); put = (~nm) & sm_; arr[put] = sa[put]; nm |= put
        m = nm
    return arr
def srgb(l): l = np.clip(l, 0, 1); return np.where(l <= .0031308, 12.92 * l, 1.055 * np.power(l, 1 / 2.4) - .055)
def normal_from(h, S):
    gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * .5 * S; gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * .5 * S
    nz = 1 / np.sqrt(gx * gx + gy * gy + 1); return np.stack([-gx * nz * .5 + .5, -gy * nz * .5 + .5, nz * .5 + .5], -1)
def save(name, arr, color):
    rgb = arr if arr.ndim == 3 else np.repeat(arr[..., None], 3, -1); rgba = np.concatenate([rgb, np.ones((N, N, 1), np.float32)], -1).astype(np.float32)
    im = bpy.data.images.get(name) or bpy.data.images.new(name, N, N, alpha=False)
    if im.size[0] != N: im.scale(N, N)
    im.colorspace_settings.name = 'sRGB' if color else 'Non-Color'; im.pixels.foreach_set(rgba.ravel()); path = os.path.join(TEXD, name + '.png')
    im.filepath_raw = path; im.file_format = 'PNG'; im.save(); im.filepath = bpy.path.relpath(path, start=os.path.dirname(BL)); im.source = 'FILE'; im.reload(); im.colorspace_settings.name = 'sRGB' if color else 'Non-Color'
    print('[I]', name, os.path.getsize(path) // 1024, 'KB')
yy, xx = np.mgrid[0:N, 0:N].astype(np.float32)
oname = [o.name for o in objs]
def oparam(table, default=0.0):
    t = np.full(len(objs) + 1, default, np.float32)
    for k, v in table.items():
        if k in oname: t[oname.index(k)] = v
    return t
SOILd = np.array([.15, .098, .055], np.float32); SOILl = np.array([.31, .215, .125], np.float32); SOILdB = np.array([.085, .060, .036], np.float32); SOILlB = np.array([.19, .135, .082], np.float32)   # tierra humeda oscura a seca clara (lineal)
# ================== B: tela y cuero
def shadeB(R):
    mid = np.clip(R['mat'], 0, None).astype(np.int64); oid = np.clip(R['ob'], 0, None).astype(np.int64); cov = R['cov']; At = R['A']; ao = At[..., 3]; edge = At[..., 4]; z = At[..., 2]; yv = At[..., 1]; xv = At[..., 0]
    nm = R['names']; kmap = {'c2_lona': 0, 'v4_tela_paraguas': 0, 'v4_lino': 5, 'c17_puntada': 5, 'c2_membrana': 2, 'c2_lana': 1, 'c7_fieltro': 1, 'c2_cuero': 2, 'c18_remiendo': 2, 'c2_goma': 3, 'v4_goma': 3, 'drill_madera': 4}
    kind = np.array([kmap.get(n, 2) for n in nm], np.int8)[mid]; pr = [props(n) for n in nm]
    base = np.stack([p[0] for p in pr])[mid].copy(); rough = np.array([p[1] for p in pr], np.float32)[mid].copy()
    base = np.where((oid == oname.index('outfit_trousers'))[..., None], np.array([.155, .125, .078], np.float32), base) if 'outfit_trousers' in oname else base
    # c20: la cana es cuero gastado oscuro, no goma gris
    if 'v4_cana_botas' in oname:
        shaft = oid == oname.index('v4_cana_botas'); kind = np.where(shaft, 2, kind); cb = props('c2_cuero'); base = np.where(shaft[..., None], np.array(cb[0], np.float32) * np.array([.50, .46, .42], np.float32), base); rough = np.where(shaft, cb[1], rough)
    lum = base @ np.array([.3, .59, .11], np.float32); base = np.where((kind == 5)[..., None] & (lum > .42)[..., None], base * (.42 / np.maximum(lum, 1e-3))[..., None], base)
    nL = noise(6, 6, 11); nM = noise(48, 48, 12) * .6 + noise(110, 110, 13) * .4; nH = soft(noise(420, 420, 14)); nF = noise(1400, 1400, 15); nS = noise(1600, 24, 16)
    h = np.zeros((N, N), np.float32); alb = base.copy()
    p = 6.0; w = .5 * (np.sin(2 * np.pi * xx / p) * np.sin(2 * np.pi * yy / p) + 1) + .35 * np.sin(2 * np.pi * (xx + yy) / (2 * p)); thr = (nS - .5) * .5
    mC = kind == 0; h += mC * (w * 1.5 + (nF - .5) * .6); alb *= np.where(mC, 1 + .16 * (w - .5) + .22 * (nH - .5) + thr * .3, 1)[..., None]
    mW = kind == 1; wl = np.abs(np.sin(2 * np.pi * (xx + 2.2 * np.sin(2 * np.pi * yy / 13)) / 7)); h += mW * (wl * 1.7 + (nF - .5) * 1.2); alb *= np.where(mW, .78 + .3 * wl + .3 * (nH - .5), 1)[..., None]
    mT = kind == 5; ht = .5 + .5 * np.sin(2 * np.pi * (xx + yy * .4) / 4.5); h += mT * ht * 1.4; alb *= np.where(mT, .85 + .2 * ht, 1)[..., None]
    mL = kind == 2; mG = kind == 3; mD = kind == 4
    c1 = 1 - ss(0, .035, np.abs(nM - .5)); c2 = 1 - ss(0, .03, np.abs(noise(150, 150, 17) - .5)); dry = ss(.42, .68, nL * .6 + noise(14, 14, 18) * .4); crack = np.clip(c1 + c2 * .7, 0, 1) * dry
    h += mL * ((nH - .5) * 1.1 + (nF - .5) * .7 - crack * 2.2); alb *= np.where(mL, 1 - crack * .55 + (nH - .5) * .25, 1)[..., None]; rough += mL * crack * .25
    rub = ss(.45, .8, edge * .9 + (noise(60, 60, 19) - .5) * .6 + .1) * (mL | mG); alb = alb + (rub * mL)[..., None] * np.array([.10, .07, .045], np.float32) * 1.2; rough -= rub * (.28 * mL + .12 * mG)
    h += mG * ((nH - .5) * .5 + (nF - .5) * .4 - (crack * .6)); alb *= np.where(mG, 1 - crack * .3 + (nH - .5) * .15, 1)[..., None]
    h += mD * ((nS - .5) * 1.6 + (nF - .5) * .6); alb *= np.where(mD, .85 + .3 * nS, 1)[..., None]
    # ---- c19: barro como funcion continua de la POSICION 3D (no de una constante por objeto): sin cortes entre piezas ni costuras
    bz = D[oname.index('outfit_boots')]['P']; zlo = bz[:, 2].min(); zhi = D[oname.index('v4_cana_botas')]['P'][:, 2].max() if 'v4_cana_botas' in oname else bz[:, 2].max(); ylo, yhi = bz[:, 1].min(), bz[:, 1].max()
    print('[M] botas z %.1f..%.1f  y %.1f..%.1f' % (zlo, zhi, ylo, yhi))
    Hn = np.clip((z - zlo) / max(zhi - zlo, 1e-3), 0, None); amt = 1 - ss(0, 1.25, Hn)
    toe = 1 - ss(0, .38, (yv - ylo) / max(yhi - ylo, 1e-3)); amt = np.clip(amt + .30 * toe * (Hn < .7) + .35 * (oid == oname.index('outfit_soles')) * (Hn < .3), 0, 1)
    onb = np.zeros((N, N), bool)
    for nmo in ('outfit_boots', 'outfit_soles', 'v4_cana_botas', 'outfit_trousers'):
        if nmo in oname: onb |= oid == oname.index(nmo)
    amt = np.where(onb, amt, 0)
    rp = D[oname.index('v4_rodilleras')]['P']; kn = []
    for sgn in (1, -1):
        q = rp[(rp[:, 0] * sgn) > 0]
        if len(q): c = q.mean(0); r = float(np.percentile(np.linalg.norm(q - c, axis=1), 70)); kn.append((c, r))
    print('[M] rodillas', [(tuple(np.round(c, 1)), round(r, 1)) for c, r in kn])
    rubk = np.zeros((N, N), np.float32); Pp = At[..., :3]
    for c, r in kn: dd = np.linalg.norm(Pp - c, axis=-1); rubk = np.maximum(rubk, np.exp(-(dd / (r * 1.15)) ** 2))
    onk = np.zeros((N, N), bool)
    for nmo in ('v4_rodilleras', 'v4_rodilleras_tiras', 'outfit_trousers'):
        if nmo in oname: onk |= oid == oname.index(nmo)
    amt = np.maximum(amt, np.where(onk, rubk * .75, 0))
    for nmo, k in (('c17_guantes', .55), ('v4_ataduras_mangas', .3)):
        if nmo in oname: amt = np.where(oid == oname.index(nmo), k, amt)
    setcov(R); vS = fbm3(7.0, 41) * .55 + fbm3(2.2, 42) * .3 + fbm3(.8, 43, 2, (.6, .4)) * .15
    t_ = amt * 1.1 + (vS - .5) * 1.5 + (1 - ao) * .15 * amt - .45; mud = ss(0, .45, t_) * (amt > 0)
    mud = mud * (.80 + .20 * ss(.2, .8, fbm3(1.8, 44, 2)))   # c20: fuera los puntitos
    dry_ = ss(.3, .7, fbm3(3.5, 45)) * .7 + (1 - ss(.0, .5, t_)) * .35; soilc = SOILdB + (SOILlB - SOILdB) * np.clip(dry_, 0, 1)[..., None]
    ckm = (1 - ss(0, .05, np.abs(fbm3(1.7, 49, 2) - .5))) * ss(.35, .75, dry_) * mud; clm = (1 - ss(0, .04, np.abs(fbm3(.8, 50, 2) - .5))) * mud * .6
    soilc = soilc * (1 - .55 * np.clip(ckm + clm, 0, 1))[..., None] * (.82 + .36 * fbm3(.6, 48, 2))[..., None]
    alb = alb * (1 - mud[..., None]) + soilc * mud[..., None]; rough = rough * (1 - mud) + .95 * mud; h += mud * ((fbm3(1.0, 46, 2) - .5) * 4.5 + (fbm3(.5, 47, 2) - .5) * 3.0 + 1.6 - 3.5 * np.clip(ckm + clm, 0, 1))
    alb *= (.68 + .32 * ao)[..., None]; rough = np.clip(rough, .12, 1)
    ob = kind >= 0; bt = (oid == oname.index('outfit_boots')) & cov; print('[M] barro: cobertura botas %.0f%%, rodilleras/pantalon rodilla %.0f%%' % (100 * mud[bt].mean(), 100 * mud[onk & cov & (rubk > .3)].mean()))
    return alb, rough, np.zeros((N, N), np.float32), h, 1.1
# ================== C: metal y equipo
BR_HI = np.array([.70, .45, .14], np.float32); BR_LO = np.array([.40, .24, .07], np.float32)   # latón envejecido: F0 fisico, sin subir el albedo
CU_HI = np.array([.80, .33, .18], np.float32); CU_LO = np.array([.45, .17, .09], np.float32)
PATINA = np.array([.075, .150, .115], np.float32)
RUST = {'c14_frame': .8, 'c7_gasogeno': .55, 'v4_grapas': .65, 'c14_clamp': .45, 'c7_gasogeno_costura': .55, 'carburo_drill_spiral': .6, 'c7_cartuchos_casquillos': 0.0}
COPPER_OBJ = {'c7_lampara_horquilla', 'c7_gasogeno_valvula', 'c7_cartuchos_casquillos'}; BRASS_OBJ = {'v4_hebilla', 'c7_lampara_rueda'}
STATS = {}
def shadeC(R):
    mid = np.clip(R['mat'], 0, None).astype(np.int64); oid = np.clip(R['ob'], 0, None).astype(np.int64); At = R['A']; ao = At[..., 3]; edge = At[..., 4]; P = At[..., :3]; cov = R['cov']
    nm = R['names']; kmap = {'c2_laton': 0, 'c3_laton_torno': 0, 'v5_laton_roce': 0, 'drill_laton': 0, 'c2_acero': 1, 'drill_acero': 1, 'drill_filo': 2, 'c7_reflector': 3, 'c7_cal': 4, 'c7_carburo': 5, 'drill_barro': 6}
    kind = np.array([kmap.get(n, 1) for n in nm], np.int8)[mid]; pr = [props(n) for n in nm]; base = np.stack([p[0] for p in pr])[mid].copy(); rough = np.array([p[1] for p in pr], np.float32)[mid].copy(); metal = np.array([p[2] for p in pr], np.float32)[mid].copy()
    cop = oparam({k: 1 for k in COPPER_OBJ})[oid] > 0; brs = oparam({k: 1 for k in BRASS_OBJ})[oid] > 0
    refl = (oid == oname.index('c7_lampara_reflector')) & (kind == 3); kind = np.where(cop | brs, 0, kind); kind = np.where(refl, 7, kind)
    setcov(R); f1 = fbm3(9.0, 51); f2 = fbm3(3.0, 52); f3 = fbm3(1.1, 53, 2, (.6, .4)); f4 = fbm3(.45, 54, 2, (.6, .4)); fs = fbm3((2.2, 2.2, 14.0), 55)   # fs: vetas largas en z (goteos)
    isb = (kind == 0) | (kind == 7); iron = (kind == 1) | (kind == 2); h = np.zeros((N, N), np.float32); alb = base.copy()
    # relieve: abolladuras de gran tamano en 3D (antes ruido de UV de 6 celdas: de ahi los cuadros del reflector)
    dent = oparam({'c7_gasogeno': 1.0, 'c7_gasogeno_tapa': .7, 'c7_casco_cupula': .55, 'c14_frame': .25, 'c7_gasogeno_valvula': .3, 'c7_lampara_reflector': .0})[oid]
    h += dent * ((f1 - .5) * 30.0 + (f2 - .5) * 8.0) + (f4 - .5) * .6 + (f3 - .5) * .5 * (isb | iron)
    # laton y cobre: color fisico variable por posicion, lo gastado mas claro, lo sucio mas oscuro
    tarn = np.clip((f2 - .5) * 1.6 + (1 - ao) * .9 + .5, 0, 1); ib = ss(.25, .85, tarn)[..., None]
    brass_c = BR_HI + (BR_LO - BR_HI) * ib; cu_c = CU_HI + (CU_LO - CU_HI) * ib
    alb = np.where(isb[..., None], np.where(cop[..., None], cu_c, brass_c), alb)
    alb = np.where((kind == 7)[..., None], BR_HI + (BR_LO - BR_HI) * (ss(.35, .9, f1) * .35)[..., None], alb)
    metal = np.where(isb, 1.0, metal); rough = np.where(isb, .30 + .20 * f3 + .08 * tarn, rough); rough = np.where(kind == 7, .17 + .10 * f2, rough)
    # linea fina de metal desnudo en las aristas convexas (distancia 3D al borde, ancho y huecos con ruido 3D)
    pd = At[..., 5]; ps = At[..., 6]; wd = .07 + .14 * f3
    line = (1 - ss(wd * .45, wd, pd)); gate = ss(.50, .72, f2 + (ps - .5) * .35 + (f4 - .5) * .3); wear = line * gate * (ps > 0) * (kind != 4) * (kind != 5) * (kind != 6)
    # oxido: solo en hierro, en rincones y juntas (AO bajo) y goteos verticales bajo ellos; la base queda gris oscuro continuo
    rst = oparam(RUST, .18)[oid]; rec = ss(.32, .78, 1 - ao)
    rm = ss(.58, .92, rec * 1.0 + (f2 - .5) * .6 + rst * .25 - .32) * (kind == 1)
    if 'c7_gasogeno' in oname:
        gid = oname.index('c7_gasogeno'); gp = D[gid]['P'][:, 2]; gz0, gz1 = float(gp.min()), float(gp.max()); zt = np.clip((P[..., 2] - gz0) / max(gz1 - gz0, 1e-3), 0, 1)
        rmt = ss(.40, .74, rec * .7 + (f2 - .5) * .7 + (1 - ss(0, .30, zt)) * .55 + edge * .5 + (f1 - .5) * .3) * (kind == 1) * (oid == gid); rm = np.maximum(rm, rmt)
    drip = ss(.58, .76, fs) * ss(.10, .35, 1 - ao + (edge) * .3) * rst * (kind == 1); bloom = ss(.74, .90, f1) * rst * .8 * (kind == 1)
    rm = np.clip(np.maximum(np.maximum(rm, drip * .85), bloom) * (1 - wear * .9), 0, 1)
    rc = np.array([.20, .075, .03], np.float32) + (np.array([.43, .20, .075], np.float32) - np.array([.20, .075, .03], np.float32)) * ss(.30, .80, f3 * .5 + f2 * .5)[..., None]
    # patina verde en laton y cobre, solo en los huecos
    pt = ss(.80, .97, rec * 1.0 + (f3 - .5) * .45) * ss(.55, .85, 1 - ao) * isb * (kind != 7) * (1 - wear * .9) * .6
    d = np.linalg.norm(P - FL, axis=-1); sooty = np.exp(-(d / 4.0) ** 2) * (.30 + .30 * f2) * ((kind <= 3) | (kind == 7) | (kind == 1)); sc = np.array([.018, .016, .014], np.float32)
    bare = np.where(isb[..., None], np.clip(alb * 1.22 + .02, 0, 1), np.array([.56, .54, .51], np.float32)); alb = alb * (1 - wear[..., None]) + bare * wear[..., None]
    alb = alb * (1 - rm[..., None]) + rc * rm[..., None]; alb = alb * (1 - pt[..., None]) + PATINA * pt[..., None]
    mudm = (kind == 6) * ss(.38, .62, f2 * .6 + f3 * .4); soilc = SOILd + (SOILl - SOILd) * ss(.3, .7, f2)[..., None]; alb = alb * (1 - mudm[..., None]) + soilc * mudm[..., None]
    h -= rm * (f3 - .3) * 1.4 + ((f4 > .78) & (kind == 1) & (rm > .25)) * 1.0; h += wear * -.5; h += pt * (f4 - .5) * 1.0
    rough = np.where(kind == 1, rough + .12, rough); rough = np.where(wear > .4, .24, rough) * (1 - rm) + .88 * rm; rough = rough * (1 - pt) + .62 * pt; rough = rough * (1 - sooty) + .92 * sooty
    metal = metal * (1 - rm) + .12 * rm; metal = metal * (1 - pt) + .45 * pt; metal = np.where(wear > .4, 1.0, metal); metal *= (1 - sooty * .85)
    metal = np.where(kind == 1, np.where(wear > .4, 1.0, np.maximum(metal, .46) * (1 - rm) + .12 * rm), metal)   # hierro base: oscuro continuo, algo metalico
    metal = np.where(kind == 4, 0, metal); metal = np.where(kind == 5, .05, metal); metal = np.where(kind == 6, 0, metal); rough = np.where(kind == 4, .9, rough); rough = np.where(kind == 6, .95, rough)
    alb = alb * (1 - sooty[..., None]) + sc * sooty[..., None]; alb *= np.where(isb | (kind == 1), .85 + .15 * ao, .7 + .3 * ao)[..., None]; rough = np.clip(rough, .15, 1)
    ir = iron & cov; STATS.update(iron_px=int(ir.sum()), bare=int(((wear > .5) & ir).sum()), rust=int(((rm > .4) & ir).sum()))
    for nmk, msk in (('laton', isb & ~cop & cov), ('cobre', cop & cov & isb)):
        if msk.any():
            s_ = srgb(alb[msk]); mx = s_.max(-1); mn = s_.min(-1); STATS[nmk] = (np.round(s_.mean(0) * 255).astype(int).tolist(), float(np.mean((mx - mn) / np.maximum(mx, 1e-4))), int(msk.sum()))
    for nmo in ('c7_gasogeno_tapa', 'c14_clamp', 'c7_lampara_rueda', 'c7_lampara_reflector', 'equip_winch', 'v4_hebilla', 'c7_lampara_horquilla'):
        if nmo in oname:
            msk = (oid == oname.index(nmo)) & cov & (isb | (kind == 7))
            if msk.any(): s_ = srgb(alb[msk]); STATS['o_' + nmo] = (np.round(s_.mean(0) * 255).astype(int).tolist(), int(msk.sum()), round(float(metal[msk].mean()), 2), round(float(rough[msk].mean()), 2))
    return alb, rough, metal, h, 1.0
# ---- hornear los dos grupos
res = {}
for G, fn, name in (('B', shadeB, 'c19_tela_cuero'), ('C', shadeC, 'c19_metal_equipo')):
    R = raster(G); res[G] = R['ov']; alb, rough, metal, h, S = fn(R); cov = R['cov']; print('[T] sombreado %s %.1fs' % (G, time.time() - T0))
    alb = dilate(alb, cov); rough = dilate(rough, cov); metal = dilate(metal, cov); h = dilate(h, cov)
    save(name + '_albedo', srgb(alb).astype(np.float32), True); save(name + '_normal', normal_from(h, S).astype(np.float32), False); save(name + '_rough', rough.astype(np.float32), False)
    if G == 'C': save(name + '_metal', metal.astype(np.float32), False)
for k, v in STATS.items(): print('[S]', k, v)
print('[S] hierro: %d px; metal desnudo (linea de arista) %.2f %%; oxido >0.4 %.2f %%' % (STATS['iron_px'], 100 * STATS['bare'] / max(STATS['iron_px'], 1), 100 * STATS['rust'] / max(STATS['iron_px'], 1)))
# ---- materiales
def make_mat(name, uvname, base, metal):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial'); pb = nt.nodes.new('ShaderNodeBsdfPrincipled'); nt.links.new(pb.outputs['BSDF'], out.inputs['Surface'])
    uv = nt.nodes.new('ShaderNodeUVMap'); uv.uv_map = uvname
    def tex(suffix, col, inp):
        t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images[base + suffix]; t.image.colorspace_settings.name = 'sRGB' if col else 'Non-Color'; t.interpolation = 'Linear'; nt.links.new(uv.outputs['UV'], t.inputs['Vector']); return t
    ta = tex('_albedo', True, None); nt.links.new(ta.outputs['Color'], pb.inputs['Base Color'])
    tr = tex('_rough', False, None); nt.links.new(tr.outputs['Color'], pb.inputs['Roughness'])
    if metal: tm = tex('_metal', False, None); nt.links.new(tm.outputs['Color'], pb.inputs['Metallic'])
    else: pb.inputs['Metallic'].default_value = 0.0
    tn = tex('_normal', False, None); nn = nt.nodes.new('ShaderNodeNormalMap'); nn.space = 'TANGENT'; nn.uv_map = uvname; nn.inputs['Strength'].default_value = 1.0; nt.links.new(tn.outputs['Color'], nn.inputs['Color']); nt.links.new(nn.outputs['Normal'], pb.inputs['Normal'])
    return m
mB = make_mat('c19_tela_cuero', 'UVMap', 'c19_tela_cuero', False); mBb = make_mat('c19_tela_cuero_body', 'UV_cloth', 'c19_tela_cuero', False); mC = make_mat('c19_metal_equipo', 'UVMap', 'c19_metal_equipo', True)
for o in objs:
    on = o['c18_orig_mats']
    for s, slot in enumerate(o.material_slots):
        g = grpname(o.name, on[s] if s < len(on) else '')
        if g == 'B': slot.material = mBb if o.name == 'TinyHuman_body' else mB
        elif g == 'C': slot.material = mC
bpy.ops.wm.save_mainfile(); print('[DONE] %.1fs solapes B %d C %d' % (time.time() - T0, res['B'], res['C']))
