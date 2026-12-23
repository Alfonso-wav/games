# T-630.6c18 t18: horneado procedural a imagenes (numpy): atlas B (tela y cuero) y C (metal y equipo), 2048, albedo/normal/rough(/metal).
# Rasteriza las UV de u18 en mapas de posicion, AO y borde por vertice y de ahi saca desgaste con motivo.
# Reentrante: guarda los nombres de material originales en o['c18_orig_mats'] y los originales con fake user.
# blender -b --python t18_bake.py -- <v6.blend> <carpeta_texturas>
import sys, os, math, time, numpy as np, bpy, bmesh
sys.path.insert(0, "./art/source/3d/characters/_scripts/T-630.6c18")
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
        if m and not m.name.startswith('c18_tela') and not m.name.startswith('c18_metal'): m.use_fake_user = True
def grpname(oname, mn):
    if oname == 'TinyHuman_body': return 'B' if mn == 'v4_tela_paraguas' else None
    return 'B' if mn in Bset else 'C' if mn in Cset else 'N'
def props(mn):
    m = bpy.data.materials.get(mn); c, r, mt = (.5, .5, .5, 1), .6, 0.0
    if m and m.node_tree:
        for nd in m.node_tree.nodes:
            if nd.type == 'BSDF_PRINCIPLED': c = tuple(nd.inputs['Base Color'].default_value); r = nd.inputs['Roughness'].default_value; mt = nd.inputs['Metallic'].default_value; break
    return np.array(c[:3], np.float32), r, mt
# ---- geometria posada, normales, AO y borde por vertice
rig = bpy.data.objects['TinyHuman_body.rig']; sk = Skin(rig); GV = []; GF = []; D = {}
for oi, o in enumerate(objs):
    me = o.data; n = len(me.vertices)
    if any(m.type == 'ARMATURE' for m in o.modifiers):
        W = vweights(o); P = []
        for i, v in enumerate(me.vertices):
            try: P.append(sk.mat(W[i])[0] @ (o.matrix_world @ v.co))
            except Exception: P.append(o.matrix_world @ v.co)
    else: P = [o.matrix_world @ v.co for v in me.vertices]
    P = np.array([tuple(p) for p in P], np.float64); me.calc_loop_triangles(); T = len(me.loop_triangles)
    tv = np.empty(T * 3, np.int32); me.loop_triangles.foreach_get('vertices', tv); tv = tv.reshape(-1, 3)
    fn = np.cross(P[tv[:, 1]] - P[tv[:, 0]], P[tv[:, 2]] - P[tv[:, 0]]); vn = np.zeros_like(P)
    for k in range(3): np.add.at(vn, tv[:, k], fn)
    vn /= np.maximum(np.linalg.norm(vn, axis=1, keepdims=True), 1e-20)
    # borde: angulo diedro maximo + convexidad (espacio local, adimensional)
    bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table(); ed = np.zeros(n, np.float32)
    for v in bm.verts:
        ang = 0.0; cv = 0.0; ln = 0
        for e in v.link_edges:
            ang = max(ang, e.calc_face_angle(0.0) if len(e.link_faces) == 2 else 1.0)
            w = e.other_vert(v); d = w.co - v.co; L = d.length
            if L > 0: cv += -(d.dot(v.normal)) / L; ln += 1
        ed[v.index] = min(1.0, ang / 1.2 * .75 + max(cv / max(ln, 1), 0) * .4)
    bm.free()
    D[oi] = dict(P=P, vn=vn, ed=ed, tv=tv, base=len(GV)); GV += [tuple(p) for p in P / 1000.0]
    if not o.name.startswith('c7_casco_vidrio') and 'vidrio' not in o.name and 'llama' not in o.name and 'lid' not in o.name: pass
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
    TUV = []; TA = []; TM = []; TO = []; names = []; mi = {}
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
    return np.concatenate(TUV), np.concatenate(TA), np.concatenate(TM), np.concatenate(TO), names
def raster(G):
    UV, A, M, O, names = build(G); cnt = np.zeros((N, N), np.int8); mat = np.full((N, N), -1, np.int16); ob = np.full((N, N), -1, np.int16); at = np.zeros((N, N, 5), np.float32)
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
        val = (l0[..., None] * A[t, 0] + l1[..., None] * A[t, 1] + l2[..., None] * A[t, 2]).astype(np.float32); sub = at[sl]; sub[ins] = val[ins]
    cov = cnt > 0; ov = cnt >= 2
    top = np.bincount(ob[ov].astype(np.int64), minlength=len(objs)) if ov.any() else np.zeros(len(objs), int)
    print('[O] grupo %s: tris %d, pixeles cubiertos %d (%.1f%% del atlas), solapados %d (%.3f%% de lo cubierto) objetos: %s' % (G, len(UV), cov.sum(), 100 * cov.mean(), ov.sum(), 100 * ov.sum() / max(cov.sum(), 1), [(objs[i].name, int(top[i])) for i in np.argsort(-top)[:5] if top[i] > 0]))
    return dict(cov=cov, mat=mat, ob=ob, A=at, names=names, ov=int(ov.sum()))
# ---- ruido y utilidades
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
SOIL = np.array([.11, .068, .038], np.float32); SOIL2 = np.array([.30, .20, .12], np.float32)
# ================== B: tela y cuero
def shadeB(R):
    mid = np.clip(R['mat'], 0, None).astype(np.int64); oid = np.clip(R['ob'], 0, None).astype(np.int64); cov = R['cov']; At = R['A']; ao = At[..., 3]; edge = At[..., 4]; z = At[..., 2]
    nm = R['names']; kmap = {'c2_lona': 0, 'v4_tela_paraguas': 0, 'v4_lino': 5, 'c17_puntada': 5, 'c2_membrana': 2, 'c2_lana': 1, 'c7_fieltro': 1, 'c2_cuero': 2, 'c18_remiendo': 2, 'c2_goma': 3, 'v4_goma': 3, 'drill_madera': 4}
    kind = np.array([kmap.get(n, 2) for n in nm], np.int8)[mid]; pr = [props(n) for n in nm]
    base = np.stack([p[0] for p in pr])[mid].copy(); rough = np.array([p[1] for p in pr], np.float32)[mid].copy()
    base = np.where((oid == oname.index('outfit_trousers'))[..., None], np.array([.155, .125, .078], np.float32), base) if 'outfit_trousers' in oname else base
    lum = base @ np.array([.3, .59, .11], np.float32); base = np.where((kind == 5)[..., None] & (lum > .42)[..., None], base * (.42 / np.maximum(lum, 1e-3))[..., None], base)
    nL = noise(6, 6, 11); nM = noise(48, 48, 12) * .6 + noise(110, 110, 13) * .4; nH = soft(noise(420, 420, 14)); nF = noise(1400, 1400, 15); nS = noise(1600, 24, 16)
    h = np.zeros((N, N), np.float32); alb = base.copy()
    # tela: tejido simple, exagerado de escala (a 0.10 m el hilo real no llegaria a un pixel)
    p = 6.0; w = .5 * (np.sin(2 * np.pi * xx / p) * np.sin(2 * np.pi * yy / p) + 1) + .35 * np.sin(2 * np.pi * (xx + yy) / (2 * p)); thr = (nS - .5) * .5
    mC = kind == 0; h += mC * (w * 1.5 + (nF - .5) * .6); alb *= np.where(mC, 1 + .16 * (w - .5) + .22 * (nH - .5) + thr * .3, 1)[..., None]
    mW = kind == 1; wl = np.abs(np.sin(2 * np.pi * (xx + 2.2 * np.sin(2 * np.pi * yy / 13)) / 7)); h += mW * (wl * 1.7 + (nF - .5) * 1.2); alb *= np.where(mW, .78 + .3 * wl + .3 * (nH - .5), 1)[..., None]
    mT = kind == 5; ht = .5 + .5 * np.sin(2 * np.pi * (xx + yy * .4) / 4.5); h += mT * ht * 1.4; alb *= np.where(mT, .85 + .2 * ht, 1)[..., None]
    # cuero: grano, grietas en zonas secas, brillo de roce donde el borde y el pulido lo piden
    mL = kind == 2; mG = kind == 3; mD = kind == 4
    c1 = 1 - ss(0, .035, np.abs(nM - .5)); c2 = 1 - ss(0, .03, np.abs(noise(150, 150, 17) - .5)); dry = ss(.42, .68, nL * .6 + noise(14, 14, 18) * .4); crack = np.clip(c1 + c2 * .7, 0, 1) * dry
    h += mL * ((nH - .5) * 1.1 + (nF - .5) * .7 - crack * 2.2); alb *= np.where(mL, 1 - crack * .55 + (nH - .5) * .25, 1)[..., None]; rough += mL * crack * .25
    rub = ss(.45, .8, edge * .9 + (noise(60, 60, 19) - .5) * .6 + .1) * (mL | mG); alb = alb + (rub * mL)[..., None] * np.array([.10, .07, .045], np.float32) * 1.2; rough -= rub * (.28 * mL + .12 * mG)
    h += mG * ((nH - .5) * .5 + (nF - .5) * .4 - (crack * .6)); alb *= np.where(mG, 1 - crack * .3 + (nH - .5) * .15, 1)[..., None]
    h += mD * ((nS - .5) * 1.6 + (nF - .5) * .6); alb *= np.where(mD, .85 + .3 * nS, 1)[..., None]
    # parches y costuras: el remiendo es mas claro y se levanta
    # tierra de jardin: botas (pies), rodillas y guantes; mas en los huecos
    zmin = {};
    for nmo in ('outfit_boots', 'outfit_soles', 'v4_cana_botas', 'outfit_trousers'):
        if nmo in oname:
            zz = D[oname.index(nmo)]['P'][:, 2]; zmin[nmo] = (zz.min(), zz.max())
    amt = np.zeros((N, N), np.float32)
    for nmo, k in (('outfit_boots', 1.0), ('outfit_soles', 1.0), ('v4_cana_botas', .9)):
        if nmo in zmin: lo, hi = zmin[nmo]; amt = np.where(oid == oname.index(nmo), k * (1 - ss(0, .7, (z - lo) / max(hi - lo, 1e-3))) + .25, amt)
    if 'outfit_trousers' in zmin: lo, hi = zmin['outfit_trousers']; amt = np.where(oid == oname.index('outfit_trousers'), .9 * (1 - ss(.0, .42, (z - lo) / max(hi - lo, 1e-3))), amt)
    for nmo, k in (('v4_rodilleras', .75), ('v4_rodilleras_tiras', .5), ('c17_guantes', .6), ('v4_ataduras_mangas', .3)):
        if nmo in oname: amt = np.where(oid == oname.index(nmo), k, amt)
    sn = soft(noise(70, 70, 21), 3) * .55 + nH * .3 + nL * .15; soil = ss(.5 - amt * .25, .62 - amt * .25, sn + (1 - ao) * .22 * amt + (nF - .5) * .12) * (amt > 0) * np.clip(amt + .2, 0, 1)
    soilc = SOIL + (SOIL2 - SOIL) * ss(.35, .75, noise(35, 35, 22))[..., None]; alb = alb * (1 - soil[..., None]) + soilc * soil[..., None]; rough = rough * (1 - soil) + .95 * soil; h += soil * ((nF - .5) * 1.5 + 1.0)
    alb *= (.68 + .32 * ao)[..., None]; rough = np.clip(rough, .12, 1)
    return alb, rough, np.zeros((N, N), np.float32), h, 1.1
# ================== C: metal y equipo
COPPER = np.array([.46, .20, .11], np.float32); RUST = {'c14_frame': .8, 'c7_gasogeno': .55, 'v4_grapas': .65, 'v4_hebilla': .5, 'c14_clamp': .45, 'c7_gasogeno_costura': .55, 'c7_cartuchos_casquillos': 0.0}
def shadeC(R):
    mid = np.clip(R['mat'], 0, None).astype(np.int64); oid = np.clip(R['ob'], 0, None).astype(np.int64); At = R['A']; ao = At[..., 3]; edge = At[..., 4]; P = At[..., :3]
    nm = R['names']; kmap = {'c2_laton': 0, 'c3_laton_torno': 0, 'v5_laton_roce': 0, 'drill_laton': 0, 'c2_acero': 1, 'drill_acero': 1, 'drill_filo': 2, 'c7_reflector': 3, 'c7_cal': 4, 'c7_carburo': 5, 'drill_barro': 6}
    kind = np.array([kmap.get(n, 1) for n in nm], np.int8)[mid]; pr = [props(n) for n in nm]; base = np.stack([p[0] for p in pr])[mid].copy(); rough = np.array([p[1] for p in pr], np.float32)[mid].copy(); metal = np.array([p[2] for p in pr], np.float32)[mid].copy()
    cop = oparam({'c7_lampara_horquilla': 1, 'c7_gasogeno_valvula': 1, 'c7_cartuchos_casquillos': 1})[oid] > 0; base = np.where(cop[..., None], COPPER, base); kind = np.where(cop, 0, kind)
    nL = noise(6, 6, 31); nM = noise(48, 48, 32) * .6 + noise(110, 110, 33) * .4; nH = soft(noise(420, 420, 34)); nF = noise(1400, 1400, 35); nSc = noise(1800, 14, 36)
    h = np.zeros((N, N), np.float32); alb = base.copy(); isb = kind == 0; iss = (kind == 1) | (kind == 2)
    dent = oparam({'c7_gasogeno': 1.0, 'c7_gasogeno_tapa': .7, 'c7_casco_cupula': .55, 'c14_frame': .25, 'c7_gasogeno_valvula': .3, 'c7_lampara_reflector': .35})[oid]
    h += dent * ((nL - .5) * 5.0 + (noise(22, 22, 37) - .5) * 3.0) + (nF - .5) * .25 + (nSc - .5) * .5 * (isb | iss)
    # roce hasta el metal desnudo en aristas y esquinas (con ruido, no uniforme)
    wear = ss(.5, .8, edge * .85 + (nH - .5) * .75 + .12) * (kind != 4) * (kind != 5) * (kind != 6)
    # oxido en hierro, mas en los huecos y la humedad (AO bajo) y segun el objeto
    rst = oparam(RUST, .18)[oid]; rm = ss(.55, .85, nM * .55 + nL * .2 + (1 - ao) * .5 + rst * .55 - .35) * (kind == 1) * (1 - wear * .85)
    rc = np.array([.20, .075, .03], np.float32) + (np.array([.42, .19, .07], np.float32) - np.array([.20, .075, .03], np.float32)) * ss(.3, .8, nH)[..., None]
    # pátina verde en laton y cobre, en los huecos
    pt = ss(.58, .78, nM * .5 + (1 - ao) * .75 + .2 * noise(30, 30, 38) - .1) * isb * (1 - wear * .9); pc = np.array([.10, .23, .17], np.float32)
    # hollin junto a la llama del carburo
    d = np.linalg.norm(P - FL, axis=-1); sooty = np.exp(-(d / 6.0) ** 2) * (.45 + .55 * nM) * ((kind <= 3) | (kind == 1)); sc = np.array([.018, .016, .014], np.float32)
    alb = np.where(iss[..., None], alb, alb)
    bare = np.where((kind == 0)[..., None], np.clip(base * 1.55 + .05, 0, 1), np.array([.55, .53, .50], np.float32)); alb = alb * (1 - wear[..., None]) + bare * wear[..., None]
    alb = alb * (1 - rm[..., None]) + rc * rm[..., None]; alb = alb * (1 - pt[..., None]) + pc * pt[..., None]
    mudm = (kind == 6) * ss(.3, .6, nM); alb = alb * (1 - mudm[..., None]) + SOIL * mudm[..., None]
    pits = ((nH > .72) & (kind == 1) & (rm > .25)); h -= pits * 1.0; h -= rm * (nM - .3) * 1.4; h += wear * -.5; h += pt * (nF - .5) * 1.0
    rough = np.where(wear > .4, .26, rough) * (1 - rm) + .88 * rm; rough = rough * (1 - pt) + .62 * pt; rough = rough * (1 - sooty) + .92 * sooty; metal = metal * (1 - rm) + .12 * rm; metal = metal * (1 - pt) + .4 * pt
    metal = np.where(wear > .4, 1.0, metal); metal *= (1 - sooty * .85); metal = np.where(kind == 4, 0, metal); metal = np.where(kind == 5, .05, metal); metal = np.where(kind == 6, 0, metal); rough = np.where(kind == 4, .9, rough)
    alb = alb * (1 - sooty[..., None]) + sc * sooty[..., None]; alb *= (.7 + .3 * ao)[..., None]; rough = np.clip(rough, .15, 1)
    return alb, rough, metal, h, 1.0
# ---- hornear los dos grupos
res = {}
for G, fn, name in (('B', shadeB, 'c18_tela_cuero'), ('C', shadeC, 'c18_metal_equipo')):
    R = raster(G); res[G] = R['ov']; alb, rough, metal, h, S = fn(R); cov = R['cov']; print('[T] sombreado %s %.1fs' % (G, time.time() - T0))
    alb = dilate(alb, cov); rough = dilate(rough, cov); metal = dilate(metal, cov); h = dilate(h, cov)
    save(name + '_albedo', srgb(alb).astype(np.float32), True); save(name + '_normal', normal_from(h, S).astype(np.float32), False); save(name + '_rough', rough.astype(np.float32), False)
    if G == 'C': save(name + '_metal', metal.astype(np.float32), False)
    # saturacion media de albedo (control de quemado de partida)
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
mB = make_mat('c18_tela_cuero', 'UVMap', 'c18_tela_cuero', False); mBb = make_mat('c18_tela_cuero_body', 'UV_cloth', 'c18_tela_cuero', False); mC = make_mat('c18_metal_equipo', 'UVMap', 'c18_metal_equipo', True)
for o in objs:
    on = o['c18_orig_mats']
    for s, slot in enumerate(o.material_slots):
        g = grpname(o.name, on[s] if s < len(on) else '')
        if g == 'B': slot.material = mBb if o.name == 'TinyHuman_body' else mB
        elif g == 'C': slot.material = mC
bpy.ops.wm.save_mainfile(); print('[DONE] %.1fs solapes B %d C %d' % (time.time() - T0, res['B'], res['C']))
