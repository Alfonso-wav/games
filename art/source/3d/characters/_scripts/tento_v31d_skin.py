# tento_v31d_skin.py (T-079a / Bruno): skin + fur-zone pass on the game UV (2048). Read only on the .blend (nothing saved into it).
#   blender -b art/source/3d/characters/tento_v31_game_rig_c.blend --python this
# Writes art/source/2d/textures/tento_v31d_{albedo,orm,normal,tip}.png  (see tento_v31d_README.txt for what replaces what).
# - albedo: fur under-colour by zone (dark back, lighter belly/limb ends, mottled), skin = dirty grey-pink (muzzle, bare patches, bad leg),
#           hand leather, palms with calluses, dirt in crevices (AO), dark nails at the hand tips, dark horn on the toes.
# - orm:    R = AO (toefix), G = roughness (skin 0.62-0.78, wet muzzle tip ~0.32, fur 0.82), B = 0.
# - normal: tento_v31 normal (+toefix +bad-leg folds of leg_normal) + pores, muzzle wrinkles, palm creases/calluses, cracks on the hand backs.
# - tip:    tento_v31c_leg_tip x zone factor (lighter belly/limb ends, darker spine, patchy).
import bpy, math, zlib, struct, numpy as np
T = './art/source/2d/textures/'
ob = bpy.data.objects['Tento_game']; me = ob.data; n = len(me.vertices); toes = bpy.data.objects.get('Tento_toes')
H = Wd = 2048
def sstep(x): x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)
def readpng(name):
    im = bpy.data.images.load(T + name, check_existing=False); im.colorspace_settings.name = 'Non-Color'
    a = np.array(im.pixels[:], np.float32).reshape(im.size[1], im.size[0], 4)[::-1]; bpy.data.images.remove(im); return a      # row 0 = top
def writepng(name, a):
    a = np.clip(np.rint(a * 255), 0, 255).astype(np.uint8); hh, ww, c = a.shape; ct = {3: 2, 4: 6}[c]
    raw = b''.join(b'\x00' + a[y].tobytes() for y in range(hh))
    def ck(t, d): b = t + d; return struct.pack('>I', len(d)) + b + struct.pack('>I', zlib.crc32(b) & 0xffffffff)
    open(T + name, 'wb').write(b'\x89PNG\r\n\x1a\n' + ck(b'IHDR', struct.pack('>IIBBBBB', ww, hh, 8, ct, 0, 0, 0)) + ck(b'IDAT', zlib.compress(raw, 6)) + ck(b'IEND', b''))
# ---------- per-vertex fields
P = np.empty(n * 3, np.float32); me.vertices.foreach_get('co', P); P = P.reshape(-1, 3).astype(np.float64)
me.calc_loop_triangles()
N = np.empty(n * 3, np.float32); me.vertices.foreach_get('normal', N); N = N.reshape(-1, 3).astype(np.float64)
def attr(nm):
    a = np.zeros(n, np.float32)
    if nm in me.attributes: me.attributes[nm].data.foreach_get('value', a)
    return a.astype(np.float64)
gi = {g.index: g.name for g in ob.vertex_groups}; W = {}
for v in me.vertices:
    for g in v.groups: W.setdefault(gi[g.group], np.zeros(n))[v.index] = g.weight
Z = np.zeros(n); wg = lambda *k: np.clip(sum(W.get(x, Z) for x in k), 0, 1)
wleg = wg('LeftUpperLeg', 'LeftLowerLeg') * sstep((P[:, 0] - 0.03) / 0.05) * sstep((P[:, 2] - 0.04) / 0.07) * (1 - sstep((P[:, 2] - 0.40) / 0.08))
whead = wg('Head', 'snout'); wtorso = wg('Hips', 'Spine', 'Chest')
# nails: far end of each hand (PCA axis pointing away from the forearm)
nail = np.zeros(n)
for hs, fa in (('LeftHand', 'LeftLowerArm'), ('RightHand', 'RightLowerArm')):
    m = W.get(hs, Z) > 0.6; q = P[m]; c = q.mean(0); u, s, vt = np.linalg.svd(q - c, full_matrices=False); ax = vt[0]
    fm = W.get(fa, Z) > 0.6; far = (P[fm].mean(0) - c) if fm.any() else -ax
    if ax @ far > 0: ax = -ax
    t = (P - c) @ ax; ext = t[m].max(); nail = np.maximum(nail, np.where(W.get(hs, Z) > 0.3, sstep((t - 0.80 * ext) / (0.08 * ext)), 0))
    print(hs, 'verts', int(m.sum()), 'extent mm %.0f' % (ext * 1000), 'nail verts', int((nail > 0.5).sum()))
snout = attr('snout'); sm = snout > 0.5
ytip = P[sm, 1].min() if sm.any() else 0.0
wet = np.where(snout > 0.2, sstep((-(P[:, 1] - ytip) * -1 - 0.0) * 0 + (0.030 - (P[:, 1] - ytip)) / 0.012), 0)      # within 30 mm of the most forward snout vertex
print('snout verts', int(sm.sum()), 'ytip', round(ytip, 3), 'wet verts', int((wet > 0.5).sum()))
VALS = np.stack([P[:, 0], P[:, 1], P[:, 2], N[:, 0], N[:, 1], N[:, 2], snout, attr('bare'), attr('hand'), attr('palm'), attr('bald'), wleg, whead, nail, Z, attr('rub'), wet, attr('arm_zone'), wtorso, attr('crack')], 1)
K = VALS.shape[1]
# ---------- UV rasterisation (body + toes)
def raster(obj, vals, out, cov):
    m = obj.data; m.calc_loop_triangles(); uvl = m.uv_layers.active; UV = np.empty(len(m.loops) * 2, np.float32); uvl.data.foreach_get('uv', UV); UV = UV.reshape(-1, 2).astype(np.float64)
    for t in m.loop_triangles:
        a, b, c = t.vertices; la, lb, lc = t.loops
        pa, pb, pc = [UV[l] * [Wd, H] for l in (la, lb, lc)]
        pa[1], pb[1], pc[1] = H - pa[1], H - pb[1], H - pc[1]
        x0, x1 = int(max(0, math.floor(min(pa[0], pb[0], pc[0]) - 1))), int(min(Wd - 1, math.ceil(max(pa[0], pb[0], pc[0]) + 1)))
        y0, y1 = int(max(0, math.floor(min(pa[1], pb[1], pc[1]) - 1))), int(min(H - 1, math.ceil(max(pa[1], pb[1], pc[1]) + 1)))
        if x1 < x0 or y1 < y0: continue
        xs, ys = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
        den = (pb[1] - pc[1]) * (pa[0] - pc[0]) + (pc[0] - pb[0]) * (pa[1] - pc[1])
        if abs(den) < 1e-9: continue
        l1 = ((pb[1] - pc[1]) * (xs - pc[0]) + (pc[0] - pb[0]) * (ys - pc[1])) / den; l2 = ((pc[1] - pa[1]) * (xs - pc[0]) + (pa[0] - pc[0]) * (ys - pc[1])) / den; l3 = 1 - l1 - l2
        mk = (l1 >= -0.02) & (l2 >= -0.02) & (l3 >= -0.02)
        if not mk.any(): continue
        v = l1[mk, None] * vals[a] + l2[mk, None] * vals[b] + l3[mk, None] * vals[c]
        yy, xx = ys[mk].astype(int), xs[mk].astype(int); out[yy, xx] = v; cov[yy, xx] = True
R = np.zeros((H, Wd, K)); cov = np.zeros((H, Wd), bool); raster(ob, VALS, R, cov)
tc = np.zeros((H, Wd), bool); TV = np.zeros((toes.data.vertices.__len__(), K)); TV[:, 14] = 1.0
if toes: R2 = np.zeros((H, Wd, K)); raster(toes, TV, R2, tc); R[tc] = R2[tc]; cov |= tc
print('covered texels', int(cov.sum()), 'toe texels', int(tc.sum()))
Q = lambda i: np.clip(R[..., i], 0, 1) if i >= 6 else R[..., i]
POS = R[..., :3]; NRM = R[..., 3:6]; nl = np.linalg.norm(NRM, axis=2, keepdims=True); NRM = NRM / np.maximum(nl, 1e-6)
snoutR, bareV, handV, palmV, baldV, legV, headV, nailV, toeV, rubV, wetV, armz, torsoV, crackV = [Q(i) for i in (6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19)]
# ---------- baked maps (data)
mask = readpng('tento_v31c_leg_mask.png')[..., :3]; mask2 = readpng('tento_v31_mask2.png')[..., :3]
ao0 = readpng('tento_v31_ao_toefix.png')[..., 0]; nrm_tf = readpng('tento_v31_normal_toefix.png'); nrm_leg = readpng('tento_v31c_leg_normal.png'); nrm_o = readpng('tento_v31_normal.png')
legdiff = (np.abs(nrm_leg[..., :3] - nrm_o[..., :3]).max(axis=2) > 1e-3)
nrm0 = np.where(legdiff[..., None], nrm_leg, nrm_tf)
tip0 = readpng('tento_v31c_leg_tip.png'); curv = readpng('tento_v31_curv.png')[..., 0]
# ---------- noise
uu, vv = np.meshgrid((np.arange(Wd) + 0.5) / Wd, (np.arange(H) + 0.5) / H)
def fbm(f, seed, oct=4):
    r = np.random.default_rng(seed); tot = 0; amp = 1; norm = 0
    for o in range(oct):
        g = r.random((66, 66)); ff = f * 2 ** o; x = (uu * ff + r.random() * 9) % 64; y = (vv * ff + r.random() * 9) % 64; xi, yi = x.astype(int), y.astype(int); fx, fy = sstep(x - xi), sstep(y - yi)
        val = g[yi, xi] * (1 - fx) * (1 - fy) + g[yi, xi + 1] * fx * (1 - fy) + g[yi + 1, xi] * (1 - fx) * fy + g[yi + 1, xi + 1] * fx * fy
        tot = tot + amp * val; norm += amp; amp *= 0.5
    return tot / norm
def blur(a, k):     # separable box blur x k iterations (cheap gaussian)
    for _ in range(k):
        for ax in (0, 1): a = (np.roll(a, 1, ax) + a + np.roll(a, -1, ax)) / 3.0
    return a
fl = fbm(6, 1, 4); fm = fbm(22, 2, 4); ff = fbm(90, 3, 3); fx = fbm(300, 4, 2)
rg = np.random.default_rng(7)
# ---------- zones
belly = sstep((-0.60 * NRM[..., 1] - 0.55 * NRM[..., 2] - 0.02) / 0.55) * np.maximum(torsoV, 0.6 * (armz > 0.5)) * (1 - headV)
back = sstep((0.45 * NRM[..., 1] + 0.75 * NRM[..., 2] - 0.15) / 0.5) * (1 - 0.5 * headV)
zlow = sstep((0.62 - POS[..., 2]) / 0.3) * (1 - torsoV * 0.5)      # lower limbs / extremities a bit lighter and more worn
# bare skin weight: baked bare + vertex bare/snout/bald + hands
bw = np.clip(np.maximum.reduce([mask[..., 0], bareV, snoutR * 0.9, baldV]), 0, 1)
# T-079i: tento_v31_mask2 (baked) has a saw-tooth hand edge (light patch) -> use only the smoothed vertex attributes (tento_v31_hand_attr_smooth.py)
hand = np.clip(handV * 1.5, 0, 1)
palm = np.clip(palmV * 1.5, 0, 1)
# T-079f: soften hard edges of hand/palm masks (light patch with hard cut) with a wide gradient
hand = np.clip(blur(hand, 28) * 1.15, 0, 1) * (hand > 0.01) * 0 + np.clip(0.5 * hand + 0.5 * blur(hand, 28), 0, 1)
palm = np.clip(0.4 * palm + 0.6 * blur(palm, 28), 0, 1)
skin = np.clip(np.maximum.reduce([bw, hand, palm]), 0, 1)
handz = np.clip(np.maximum(hand, palm), 0, 1)
# ---------- albedo (sRGB 0..1)
def col(r, g, b): return np.array([r, g, b], np.float64)
FUR_BACK, FUR_FLANK, FUR_BELLY = col(0.075, 0.077, 0.088), col(0.115, 0.115, 0.125), col(0.235, 0.225, 0.215)
a = FUR_FLANK[None, None] * (1 - back[..., None]) + FUR_BACK[None, None] * back[..., None]
a = a * (1 - belly[..., None]) + FUR_BELLY[None, None] * belly[..., None]
a = a * (1 + 0.12 * zlow[..., None])
lum = (0.70 + 0.55 * fl) * (0.82 + 0.36 * fm) * (0.90 + 0.20 * ff) * (0.94 + 0.12 * fx)         # broad patches, mid clumps, fine hair grain
warm = (fbm(10, 5, 3) - 0.5)                                                                         # warm/cool drift, +-6 %
a = a * lum[..., None] * (1 + np.stack([0.10 * warm, 0.02 * warm, -0.10 * warm], 2))
# bad leg: sparse fur -> skin shows (mask R has the baked patches; add a pale mange tone)
legpal = legV * (0.25 + 0.45 * sstep((fm - 0.40) / 0.3))
a = a * (1 - legpal[..., None]) + col(0.26, 0.22, 0.20)[None, None] * legpal[..., None] * (0.8 + 0.4 * fl[..., None])
# skin colours: dirty grey-pink, desaturated; leather hands; palm
SK = col(0.45, 0.355, 0.345); SK_MUZ = col(0.37, 0.275, 0.275); LEATH = col(0.30, 0.255, 0.235); PALM = col(0.36, 0.295, 0.27); CALL = col(0.50, 0.42, 0.34); GRIME = col(0.085, 0.07, 0.062); NAIL = col(0.075, 0.06, 0.055)
mott = (fbm(14, 11, 4) - 0.5) * 2; spots = sstep((fbm(48, 12, 3) - 0.62) / 0.15)
sk = SK[None, None] * (1 + 0.16 * mott[..., None] * np.array([1.0, 0.6, 0.5])[None, None])
sk = sk * (1 - 0.35 * spots[..., None] * (1 - 0.6 * handz[..., None])) + 0 * sk
sk = sk * (1 - snoutR[..., None]) + (SK_MUZ[None, None] * (1 + 0.14 * mott[..., None])) * snoutR[..., None]
sk = sk * (1 - hand[..., None]) + LEATH[None, None] * (0.92 + 0.14 * fm[..., None]) * hand[..., None]
calls = sstep((fbm(26, 21, 3) - 0.52) / 0.14)                                                          # calluses
pw = palm
sk = sk * (1 - pw[..., None]) + (PALM[None, None] * (1 - calls[..., None]) + CALL[None, None] * calls[..., None]) * pw[..., None]
# dirt in crevices: AO + curvature + noise, stronger on hands/palms
dirt = np.clip((0.92 - ao0) * 2.2 + (0.5 - curv) * 0.9, 0, 1) * (0.45 + 0.9 * sstep((fm - 0.3) / 0.5)) * (0.55 + 0.45 * np.maximum(hand, palm) + 0.4 * snoutR)
dirt = np.clip(dirt + 0.22 * sstep((fx - 0.70) / 0.15) * np.maximum(hand, palm) + 0.5 * mask[..., 2] + 0.5 * mask2[..., 2] * 0, 0, 1)
dirt = np.where(handz > 0.2, blur(dirt, 4) * 0.7, dirt)      # T-079f: hand dirt = soft worn tone, not speckle
sk = sk * (1 - 0.65 * dirt[..., None]) + GRIME[None, None] * 0.65 * dirt[..., None] * 0.6 + 0 * sk
sk = sk * (1 - 0.0)
nl_ = nailV * np.maximum(hand, palm * 0 + hand)
alb = a * (1 - skin[..., None]) + sk * skin[..., None]
alb = alb * (1 - 0.55 * dirt[..., None] * (1 - skin[..., None]) * 0.5)
alb = alb * (1 - nl_[..., None]) + NAIL[None, None] * (0.8 + 0.4 * fm[..., None]) * nl_[..., None]
alb = alb * (1 - toeV[..., None]) + col(0.10, 0.085, 0.075)[None, None] * (0.8 + 0.4 * fm[..., None]) * toeV[..., None]
# nostril / nose-pad darker, wet tip a bit darker
alb = alb * (1 - 0.18 * wetV[..., None])
alb = np.clip(alb, 0, 1)
# ---------- roughness
rough = 0.82 + 0.05 * (fm - 0.5)
rs = 0.64 + 0.16 * (fm - 0.5) + 0.07 * (ff - 0.5) + 0.10 * np.maximum(hand, palm) + 0.12 * dirt
rs = rs + 0.08 * calls * pw
rs = np.where(snoutR > 0.3, rs - 0.05 * snoutR, rs)
rs = rs * (1 - wetV * 0.55) + 0.32 * wetV * 0.55 + 0.0 * rs
rs = np.clip(rs, 0.28, 0.90)
rough = rough * (1 - skin) + rs * skin
rough = np.where(nl_ > 0.4, 0.55, rough); rough = np.where(toeV > 0.5, 0.60, rough)
# ---------- micro normal heights (m): pores, wrinkles, creases, cracks, callus
snw = np.clip(np.maximum(snoutR, bw * 0.8), 0, 1)
pore = sstep((fbm(340, 31, 2) - 0.58) / 0.18)                                                         # small dots
wr1 = np.exp(-(((fbm(46, 32, 3) - 0.5) / 0.035) ** 2)); wr2 = np.exp(-(((fbm(120, 33, 3) - 0.5) / 0.03) ** 2))
crack = np.exp(-(((fbm(18, 34, 4) - 0.5) / 0.012) ** 2)) * sstep((fbm(7, 35, 3) - 0.40) / 0.2)         # thin cracks, patchy
cr_p = np.exp(-(((fbm(30, 36, 3) - 0.5) / 0.02) ** 2))                                                   # palm creases
h = np.zeros((H, Wd))
h += -0.00040 * pore * snw - 0.00028 * wr1 * snoutR - 0.00016 * wr2 * snw
h += (-0.0006 * crack * hand - 0.0007 * cr_p * palm + 0.0011 * calls * palm - 0.0004 * pore * palm)
h += 0.00045 * (fbm(150, 37, 3) - 0.5) * skin
h += 0.00018 * (fx - 0.5) * (1 - skin)
h = blur(h, 1)
du = np.gradient(h, axis=1) * 916.0; dv = -np.gradient(h, axis=0) * 916.0
hz = np.clip(handz * 1.4, 0, 1)[..., None]
nb = nrm0[..., :3].copy()
for ch in range(3): nb[..., ch] = blur(nb[..., ch], 6)
nrm0 = nrm0.copy(); nrm0[..., :3] = nrm0[..., :3] * (1 - 0.8 * hz) + nb * 0.8 * hz      # T-079f: soften facets at hand border
nv = nrm0[..., :3] * 2 - 1; sw_ = np.clip(skin * 1.3, 0, 1)
nv[..., 0] += -du * sw_ * 1.7; nv[..., 1] += -dv * sw_ * 1.7                                         # x1.7 as A11d asks for pores
nv = nv / np.maximum(np.linalg.norm(nv, axis=2, keepdims=True), 1e-6)
nrm_out = nrm0.copy(); nrm_out[..., :3] = nv * 0.5 + 0.5
# ---------- tip colour (fur tips): zone factor
zf = (1 + 0.55 * belly + 0.18 * zlow - 0.28 * back)[..., None] * (0.86 + 0.28 * fm[..., None]) * (0.92 + 0.16 * fl[..., None])
zf = zf * (1 + np.stack([0.06, 0.02, -0.07])[None, None] * (belly[..., None]))                        # belly tips lean warm grey
tip = tip0.copy(); tip[..., :3] = np.clip(tip0[..., :3] * zf, 0, 1)
# ---------- dilate into the island padding (no seams / dark halos)
def dilate(img, covm, it=10):
    img = img.copy(); c = covm.copy()
    for _ in range(it):
        acc = np.zeros_like(img); cnt = np.zeros(c.shape)
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            cs = np.roll(c, (dy, dx), (0, 1)); acc += np.roll(img, (dy, dx), (0, 1)) * cs[..., None]; cnt += cs
        new = (~c) & (cnt > 0); img[new] = (acc[new] / cnt[new, None]); c = c | new
    return img
alb = dilate(alb, cov); rough = dilate(rough[..., None], cov)[..., 0]
orm = np.stack([ao0, rough, np.zeros_like(rough)], 2)
alpha = np.ones((H, Wd, 1))
writepng('tento_v31d_albedo.png', np.concatenate([alb, alpha], 2) if False else alb)
writepng('tento_v31d_orm.png', orm)
writepng('tento_v31d_normal.png', nrm_out[..., :3])
writepng('tento_v31d_tip.png', tip[..., :3])
def stat(nm, m, s): print('%-8s mean sRGB' % nm, np.round(s[m].mean(0), 3) if s.ndim == 3 else round(float(s[m].mean()), 3), 'texels', int(m.sum()))
stat('fur', cov & (skin < 0.05) & (legV < 0.1), alb); stat('skin', cov & (skin > 0.6) & (snoutR < 0.3) & (hand < 0.3) & (palm < 0.3), alb); stat('muzzle', cov & (snoutR > 0.7), alb)
stat('palm', cov & (palm > 0.6), alb); stat('hand', cov & (hand > 0.6) & (palm < 0.3), alb); stat('belly', cov & (belly > 0.7) & (skin < 0.05), alb); stat('back', cov & (back > 0.8) & (skin < 0.05) & (belly < 0.1), alb)
stat('rough_sk', cov & (skin > 0.6), rough); stat('rough_wet', cov & (wetV > 0.8), rough); stat('rough_fur', cov & (skin < 0.05), rough)
print('V31D SKIN done')
