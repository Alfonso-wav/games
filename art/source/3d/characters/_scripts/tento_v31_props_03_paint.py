# tento_v31_props_03_paint.py - T-037.A11 / Bruno. PBR atlas of the props from the UV layout + baked normal/AO:
# rusted iron, worn leather, dirty cloth, tin, bone claws... one atlas, material zones via the face attribute 'mid'.
# blender -b SCR/tento_v31_props_scratch_uv.blend --python this        writes art/source/2d/textures/tento_v31_props_{albedo,rough,metal,normal,curv,mask}.png (normal and ao are overwritten/kept)
import sys, time
LIB = './art/source/3d/characters/_scripts/tento_v31_props_lib.py'
exec(open(LIB, encoding='utf-8').read())
t0 = time.time(); O = bpy.data.objects; R = 2048
meta = json.load(open(SCR + '/props_meta.json')); LOW = list(meta['low'])
# ---------- rasterise mid / aux into the atlas ----------
mid = -np.ones((R, R), np.int16); aux = np.zeros((R, R), np.float32)
for n in LOW:
    me = O[n].data; me.calc_loop_triangles(); uv = np.empty(len(me.loops) * 2, np.float32); me.uv_layers['UVMap'].data.foreach_get('uv', uv); uv = uv.reshape(-1, 2) * R
    fm = np.empty(len(me.polygons), np.int32); me.attributes['mid'].data.foreach_get('value', fm)
    av = np.empty(len(me.vertices), np.float32); me.attributes['aux'].data.foreach_get('value', av)
    lv = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', lv)
    for t in me.loop_triangles:
        L = t.loops; p = uv[list(L)]; x0, y0 = np.floor(p.min(0)).astype(int) - 1; x1, y1 = np.ceil(p.max(0)).astype(int) + 1
        x0 = max(x0, 0); y0 = max(y0, 0); x1 = min(x1, R - 1); y1 = min(y1, R - 1)
        if x1 < x0 or y1 < y0: continue
        gx, gy = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
        d = (p[1, 1] - p[2, 1]) * (p[0, 0] - p[2, 0]) + (p[2, 0] - p[1, 0]) * (p[0, 1] - p[2, 1])
        if abs(d) < 1e-9: continue
        w0 = ((p[1, 1] - p[2, 1]) * (gx - p[2, 0]) + (p[2, 0] - p[1, 0]) * (gy - p[2, 1])) / d
        w1 = ((p[2, 1] - p[0, 1]) * (gx - p[2, 0]) + (p[0, 0] - p[2, 0]) * (gy - p[2, 1])) / d; w2 = 1 - w0 - w1
        inn = (w0 >= -0.02) & (w1 >= -0.02) & (w2 >= -0.02)
        av3 = av[lv[list(L)]]; val = w0 * av3[0] + w1 * av3[1] + w2 * av3[2]
        ys, xs = np.nonzero(inn)
        mid[y0 + ys, x0 + xs] = fm[t.polygon_index]; aux[y0 + ys, x0 + xs] = val[ys, xs]
filled = mid >= 0
for _ in range(14):    # dilate so bilinear / mip never bleed the background
    em = ~filled
    for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        sm = np.roll(mid, (dy, dx), (0, 1)); sa = np.roll(aux, (dy, dx), (0, 1)); sf = np.roll(filled, (dy, dx), (0, 1))
        take = em & sf; mid[take] = sm[take]; aux[take] = sa[take]; filled = filled | take; em = ~filled
mid[mid < 0] = 0
print('raster', round(time.time() - t0, 1), 'filled', float(filled.mean()))
# ---------- noise ----------
rng = np.random.default_rng(417)
def up(a, N):
    h, w = a.shape; ys = np.linspace(0, h - 1, N); xs = np.linspace(0, w - 1, N); y0 = np.clip(np.floor(ys).astype(int), 0, h - 2); x0 = np.clip(np.floor(xs).astype(int), 0, w - 2)
    fy = (ys - y0)[:, None]; fx = (xs - x0)[None, :]
    a00 = a[y0][:, x0]; a01 = a[y0][:, x0 + 1]; a10 = a[y0 + 1][:, x0]; a11 = a[y0 + 1][:, x0 + 1]
    return (a00 * (1 - fx) + a01 * fx) * (1 - fy) + (a10 * (1 - fx) + a11 * fx) * fy
def fbm(f, octs=4, pers=0.5):
    out = np.zeros((R, R), np.float32); amp = 1.0; tot = 0
    for o in range(octs):
        n = f * 2 ** o + 2
        if n > R: break
        out += amp * up(rng.random((n, n)).astype(np.float32), R); tot += amp; amp *= pers
    return out / tot
def ss(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def hexc(h): return np.array([int(h[i:i + 2], 16) / 255.0 for i in (1, 3, 5)], np.float32)
def mixc(c1, c2, t):
    c1 = c1 if c1.ndim == 3 else c1[None, None, :]; c2 = c2 if c2.ndim == 3 else c2[None, None, :]
    return c1 * (1 - t[..., None]) + c2 * t[..., None]
n1 = fbm(5, 3); n2 = fbm(20, 4); n3 = fbm(90, 3); n4 = fbm(330, 2, 0.6)
def stretch(n): return (n - n.min()) / (n.max() - n.min() + 1e-9)
n1, n2, n3, n4 = stretch(n1), stretch(n2), stretch(n3), stretch(n4)
print('noise', round(time.time() - t0, 1))
# ---------- baked maps ----------
def load(name):
    im = bpy.data.images.load(TEX + '/' + name + '.png'); arr = np.empty(R * R * 4, np.float32); im.pixels.foreach_get(arr); return arr.reshape(R, R, 4)
nrm = load('tento_v31_props_normal_raw'); ao = load('tento_v31_props_ao')[..., 0]
nx = nrm[..., 0] * 2 - 1; ny = nrm[..., 1] * 2 - 1; nz = nrm[..., 2] * 2 - 1
bad = (nz < 0.25) & filled
print('INVALID normal texels per mat', {k: round(float(bad[mid == v].mean()), 4) for k, v in MAT.items() if (mid == v).any()})
nx = np.where(bad, 0.0, nx); ny = np.where(bad, 0.0, ny); nz = np.where(bad, 1.0, nz)
def blur(a, k=2):
    for _ in range(k): a = (a + np.roll(a, 1, 0) + np.roll(a, -1, 0) + np.roll(a, 1, 1) + np.roll(a, -1, 1)) / 5
    return a
div = np.gradient(blur(nx, 1), axis=1) + np.gradient(blur(ny, 1), axis=0)
curv = np.clip(blur(div, 2) * 9, -1, 1)               # +convex edge, -cavity
edge = ss(0.12, 0.55, curv); cav = ss(0.12, 0.6, -curv)
# ---------- per material ----------
alb = np.zeros((R, R, 3), np.float32); rough = np.full((R, R), 0.6, np.float32); metal = np.zeros((R, R), np.float32); hgt = np.zeros((R, R), np.float32); hs = np.zeros((R, R), np.float32)
rustamt = np.zeros((R, R), np.float32)
yy, xx = np.mgrid[0:R, 0:R]
def weave(period):
    return 0.5 + 0.5 * np.sin(xx * 2 * np.pi / period) * np.sin(yy * 2 * np.pi / period)
def put(m, a=None, r=None, me=None, h=None, s=None):
    k = mid == m
    f_ = lambda x: None if x is None else (np.broadcast_to(np.float32(x), (R, R)) if np.isscalar(x) else x)
    r = f_(r); me = f_(me); h = f_(h)
    if a is not None: alb[k] = a[k]
    if r is not None: rough[k] = r[k]
    if me is not None: metal[k] = me[k]
    if h is not None: hgt[k] = h[k]
    if s is not None: hs[k] = s if np.isscalar(s) else s[k]
dirt = np.clip(0.5 * (1 - ao) + 0.8 * cav, 0, 1)
# iron (rusted dark steel)
rust = ss(0.50, 0.68, 0.55 * n2 + 0.25 * n3 + 0.35 * dirt + 0.1); rr = hexc('#58463A')
a = mixc(mixc(hexc('#4A4845'), hexc('#5E5249'), n1), rr * 1.0, rust); a = a * (0.8 + 0.4 * n3[..., None])
ew = edge * (1 - rust * 0.6)
a = a * (1 - 0.65 * ew[..., None]) + hexc('#8A857C')[None, None, :] * 0.65 * ew[..., None]
put(MAT['iron'], a, 0.5 + 0.3 * rust + 0.12 * n3 - 0.2 * ew, 1 - 0.5 * rust, 0.5 * n3 + 0.5 * n4, 3.0); rustamt = np.where(mid == MAT['iron'], rust, rustamt)
# rust (rebar)
rust2 = ss(0.38, 0.6, 0.6 * n2 + 0.3 * n3 + 0.25 * dirt); a = mixc(mixc(hexc('#5A4E46'), hexc('#4A3F38'), n1), hexc('#6A4A34'), rust2 * 0.85); a = a * (0.85 + 0.3 * n3[..., None])
ew = edge * 0.8; a = a * (1 - 0.5 * ew[..., None]) + hexc('#7C766C')[None, None, :] * 0.5 * ew[..., None]
put(MAT['rust'], a, 0.7 + 0.15 * rust2 - 0.25 * ew, 0.6 - 0.35 * rust2 + 0.3 * ew, 0.6 * n3 + 0.4 * n4, 3.5); rustamt = np.where(mid == MAT['rust'], rust2, rustamt)
# leather
crack = ss(0.04, 0.0, np.abs(n3 - 0.5)) * ss(0.35, 0.65, n2); a = mixc(hexc('#3A322C'), hexc('#5A4E44'), 0.5 * n2 + 0.2 * n3)
a = a * (1 - 0.35 * crack[..., None]) * (1 - 0.4 * dirt[..., None]); a = a * (1 - 0.6 * edge[..., None]) + hexc('#6A5C50')[None, None, :] * 0.6 * edge[..., None]
put(MAT['leather'], a, 0.55 + 0.2 * n3 - 0.15 * edge + 0.1 * crack, None, 0.5 * n3 + 0.3 * n4 - 0.6 * crack, 3.0)
# rag
st = ss(0.55, 0.8, n1 * 0.6 + n2 * 0.4); wv = weave(7.0); a = mixc(hexc('#7D735F'), hexc('#4B4538'), 0.55 * n2 + 0.2 * n3); a = a * (0.88 + 0.2 * wv[..., None])
a = a * (1 - 0.55 * st[..., None]) + hexc('#2C241C')[None, None, :] * 0.55 * st[..., None]; a = a * (1 - 0.35 * dirt[..., None])
put(MAT['rag'], a, 0.93 + 0.05 * n3, None, wv * 0.8 + 0.3 * n3, 2.5)
# flag cloth (faded dirty red)
a = mixc(hexc('#7A4640'), hexc('#4E3834'), 0.6 * n2 + 0.2 * n1); a = a * (0.88 + 0.2 * wv[..., None]); a = a * (1 - 0.5 * st[..., None]) + hexc('#2A201C')[None, None, :] * 0.5 * st[..., None]; a = a * (1 - 0.3 * dirt[..., None])
put(MAT['flag'], a, 0.9 + 0.06 * n3, None, wv * 0.8 + 0.3 * n3, 2.5)
# tin
spk = ss(0.74, 0.84, n3 * 0.6 + n4 * 0.4 + 0.1 * n2) ; dirtt = np.clip(0.9 * dirt + 0.5 * ss(0.5, 0.8, n2), 0, 1)
a = mixc(hexc('#A3A29B'), hexc('#5E5249'), dirtt); a = a * (1 - spk[..., None]) + hexc('#5A4636')[None, None, :] * spk[..., None]; a = a * (1 - 0.5 * edge[..., None]) + hexc('#C2BEB4')[None, None, :] * 0.5 * edge[..., None]
put(MAT['tin'], a, 0.42 + 0.35 * dirtt + 0.2 * spk, 1 - 0.4 * spk - 0.2 * dirtt, 0.5 * n3 + 0.3 * n4, 2.0); rustamt = np.where(mid == MAT['tin'], spk, rustamt)
# claws (dark base in the earth, cream tip)
f = ss(0.08, 0.75, aux); fib = 0.5 + 0.5 * np.sin(yy * 0.9 + 6 * n2) ; a = mixc(hexc('#2B241E'), hexc('#B8AA90'), f); a = a * (0.88 + 0.2 * n3[..., None] + 0.04 * fib[..., None]); a = a * (1 - 0.3 * dirt[..., None])
put(MAT['claw'], a, 0.42 + 0.2 * (1 - f) + 0.1 * n3, None, 0.5 * n3 + 0.4 * n4, 2.0)
f2 = ss(0.3, 1.0, aux); a = mixc(hexc('#2B241E'), hexc('#5A5043'), f2) * (0.85 + 0.3 * n3[..., None])
put(MAT['claw_foot'], a, 0.45 + 0.1 * n3, None, 0.5 * n3, 2.0)
# cable, twine, copper, card, lead, tape, lamp, eye, lid
a = mixc(hexc('#59655F'), hexc('#3C4440'), 0.5 * n2 + 0.3 * n3) * (1 - 0.3 * dirt[..., None]); put(MAT['cable'], a, 0.5 + 0.2 * n3, None, 0.4 * n3 + 0.3 * n4, 1.5)
fb = 0.5 + 0.5 * np.sin(xx * 0.7 + yy * 0.55 + 5 * n2); a = mixc(hexc('#7A6E58'), hexc('#4A4234'), 0.5 * n2 + 0.3 * fb) * (0.85 + 0.2 * n4[..., None]); put(MAT['twine'], a, 0.9, None, 0.5 * fb + 0.4 * n4, 3.0)
gr = ss(0.5, 0.65, n2 + 0.2 * dirt); a = mixc(hexc('#786A5C'), hexc('#4F6355'), gr); put(MAT['copper'], a, 0.4 + 0.4 * gr, 1 - 0.7 * gr, 0.4 * n3, 1.5)
fold = ss(0.03, 0.0, np.abs(n1 - 0.5)); a = mixc(hexc('#A39580'), hexc('#6B604E'), 0.55 * n2 + 0.2 * st) ; a = a * (1 - 0.3 * fold[..., None]) * (1 - 0.4 * dirt[..., None]); put(MAT['card'], a, 0.9, None, 0.5 * n3 + 0.4 * n4, 1.5)
a = mixc(hexc('#8E9094'), hexc('#6A6C70'), 0.5 * n2 + 0.3 * n3) * (1 - 0.3 * dirt[..., None]); put(MAT['lead'], a, 0.55 + 0.2 * n3, np.ones((R, R), np.float32), 0.6 * n3 + 0.4 * n4, 2.5)
fb2 = 0.5 + 0.5 * np.sin(yy * 1.1 + 4 * n3); a = mixc(hexc('#36322E'), hexc('#6B655A'), 0.5 * n2 + 0.2 * fb2) * (1 - 0.35 * dirt[..., None]); put(MAT['tape'], a, 0.85, None, 0.5 * fb2 + 0.5 * n4, 3.0)
a = np.broadcast_to(hexc('#2A2C2C'), (R, R, 3)).copy() * (0.85 + 0.3 * n3[..., None]); put(MAT['lamp'], a, 0.08 + 0.3 * ss(0.7, 0.9, n3), None, None, 0)
a = np.broadcast_to(hexc('#0A0909'), (R, R, 3)).copy(); put(MAT['eye'], a, np.full((R, R), 0.04, np.float32), None, None, 0)
a = mixc(hexc('#3A2F30'), hexc('#241E1F'), 0.6 * n2) * (0.9 + 0.2 * n3[..., None]); put(MAT['lid'], a, 0.5 + 0.1 * n3, None, 0.4 * n3 + 0.4 * n4, 1.5)
print('paint', round(time.time() - t0, 1))
# ---------- normal = baked + micro height ----------
gh = np.gradient(blur(hgt, 1), axis=1) * hs; gv = np.gradient(blur(hgt, 1), axis=0) * hs
mx = nx - gh; my = ny - gv; l = np.sqrt(mx * mx + my * my + nz * nz) + 1e-9
nfin = np.stack([mx / l * 0.5 + 0.5, my / l * 0.5 + 0.5, nz / l * 0.5 + 0.5, np.ones((R, R), np.float32)], -1)
def save(name, rgba, srgb):
    im = bpy.data.images.new(name, R, R, alpha=False, float_buffer=False); im.colorspace_settings.name = 'sRGB' if srgb else 'Non-Color'
    im.pixels.foreach_set(rgba.astype(np.float32).reshape(-1)); im.filepath_raw = TEX + '/' + name + '.png'; im.file_format = 'PNG'; im.save(); print('SAVE', name)
def rgba(c): return np.concatenate([c, np.ones((R, R, 1), np.float32)], -1)
def gray(g): return rgba(np.repeat(g[..., None], 3, -1))
save('tento_v31_props_normal', nfin, False)
save('tento_v31_props_albedo', rgba(np.clip(alb, 0, 1)), True)
save('tento_v31_props_rough', gray(np.clip(rough, 0.03, 1)), False)
save('tento_v31_props_metal', gray(np.clip(metal, 0, 1)), False)
save('tento_v31_props_curv', gray(np.clip(0.5 + 0.5 * curv, 0, 1)), False)
save('tento_v31_props_mask', rgba(np.stack([mid.astype(np.float32) / 16.0, np.clip(rustamt, 0, 1), edge], -1)), False)   # R material id /16, G rust amount, B edge wear
print('DONE', round(time.time() - t0, 1))
