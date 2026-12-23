# tento_v31c_leg_01_body.py (T-037.A11c / Bruno): "pierna mala" = left leg. Atrophy pass on the GAME mesh + texture deltas.
#   blender -b tento_v31_game_rig_b.blend --python this   -> saves tento_v31_game_rig_c.blend (rig_b stays untouched) + art/source/2d/textures/tento_v31c_leg_{normal,mask,density,tip}.png
# 1. geometry: radial thinning about the leg axis (shin ~ tube), prominent kneecap, hollows above/below it. Vertex groups/UV/skin weights unchanged.
# 2. fur: fur_dens/guard_dens/matt_dens down, `bare` up, tip_color lighter (vertex level); same deltas in the UV-space maps (density R, mask R, tip).
# 3. normal map: loose-skin folds (circumferential creases, warped, patchy) added to tento_v31_normal.png inside the leg mask.
import bpy, math, zlib, struct, numpy as np
D = './art/source/3d/characters'; T = './art/source/2d/textures/'
ob = bpy.data.objects['Tento_game']; me = ob.data; n = len(me.vertices)
P = np.empty(n * 3, np.float32); me.vertices.foreach_get('co', P); P = P.reshape(-1, 3).astype(np.float64)
gi = {g.index: g.name for g in ob.vertex_groups}; W = {}
for v in me.vertices:
    for g in v.groups: W.setdefault(gi[g.group], np.zeros(n))[v.index] = g.weight
def sstep(x): x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)
Z = np.zeros(n)
wl = np.clip(W.get('LeftUpperLeg', Z) + W.get('LeftLowerLeg', Z), 0, 1)
side = sstep((P[:, 0] - 0.03) / 0.05)
lm = wl * side * sstep((P[:, 2] - 0.04) / 0.07) * (1 - sstep((P[:, 2] - 0.40) / 0.08))     # leg mask 0..1 (vertex)
lm[P[:, 1] > 0.30] = 0; lm[P[:, 1] < -0.2] = 0
print('LEG mask verts >0.5:', int((lm > 0.5).sum()))
# ---- 1. geometry
hip, knee, ank = np.array([0.17, 0.075, 0.5]), np.array([0.181, 0.028, 0.259]), np.array([0.19, 0.0, 0.048])
def axis(z):
    t = np.where(z > knee[2], (z - knee[2]) / (hip[2] - knee[2]), (z - knee[2]) / (ank[2] - knee[2]))
    return np.where((z > knee[2])[:, None], knee + np.outer(t, hip - knee), knee + np.outer(t, ank - knee))
R0 = (np.array([0.07, 0.09, 0.12, 0.15, 0.18, 0.21, 0.24, 0.27, 0.30, 0.36, 0.42, 0.50]), np.array([0.040, 0.0375, 0.041, 0.0455, 0.050, 0.0545, 0.0625, 0.0675, 0.0705, 0.078, 0.083, 0.092]))
RT = (np.array([0.07, 0.09, 0.12, 0.15, 0.18, 0.21, 0.235, 0.255, 0.275, 0.295, 0.33, 0.38, 0.42, 0.50]), np.array([0.040, 0.029, 0.029, 0.030, 0.0315, 0.0335, 0.036, 0.046, 0.048, 0.044, 0.052, 0.059, 0.068, 0.092]))
z = P[:, 2]; r0 = np.interp(z, *R0); rt = np.interp(z, *RT); s = np.minimum(rt / r0, 1.0); s = 1 - lm * (1 - s)
C = axis(z); rel = P[:, :2] - C[:, :2]; rl = np.hypot(rel[:, 0], rel[:, 1]) + 1e-9
Pn = P.copy(); Pn[:, :2] = C[:, :2] + rel * s[:, None]
front = np.clip(-rel[:, 1] / rl, 0, 1) ** 2                                                # 1 = pointing forward (-y)
cap = 0.016 * np.exp(-((z - 0.262) / 0.022) ** 2) * front * lm                              # kneecap
hol = -0.004 * (np.exp(-((z - 0.215) / 0.02) ** 2) + np.exp(-((z - 0.31) / 0.02) ** 2)) * front * lm   # hollow above/below
Pn[:, 1] -= (cap + hol)
# light Laplacian smoothing around the knee so the kneecap reads as a bone, not a facet
ed = np.empty(len(me.edges) * 2, np.int32); me.edges.foreach_get('vertices', ed); ed = ed.reshape(-1, 2); kw = lm * np.exp(-((z - 0.262) / 0.06) ** 2)
for _ in range(4):
    acc = np.zeros_like(Pn); cnt = np.zeros(n); np.add.at(acc, ed[:, 0], Pn[ed[:, 1]]); np.add.at(acc, ed[:, 1], Pn[ed[:, 0]]); np.add.at(cnt, ed[:, 0], 1); np.add.at(cnt, ed[:, 1], 1)
    Pn = Pn + (acc / np.maximum(cnt, 1)[:, None] - Pn) * (0.5 * kw)[:, None]
d = np.linalg.norm(Pn - P, axis=1); print('GEO moved', int((d > 1e-4).sum()), 'max mm %.1f' % (d.max() * 1000))
me.vertices.foreach_set('co', Pn.astype(np.float32).ravel()); me.update()
# ---- 2. vertex-level fur/skin
def vg(name, f):
    g = ob.vertex_groups[name]
    for i in np.nonzero(lm > 1e-3)[0]:
        cur = W.get(name, Z)[i]; g.add([int(i)], float(np.clip(cur * f[i], 0, 1)), 'REPLACE')
vg('fur_dens', 1 - 0.68 * lm); vg('guard_dens', 1 - 0.8 * lm); vg('matt_dens', 1 - 0.5 * lm)
bare = me.attributes['bare']; bv = np.empty(n, np.float32); bare.data.foreach_get('value', bv); bv = np.maximum(bv, 0.30 * lm).astype(np.float32); bare.data.foreach_set('value', bv)
tc = me.attributes['tip_color']; tv = np.empty(n * 4, np.float32); tc.data.foreach_get('color', tv); tv = tv.reshape(-1, 4)
print('TIP mean linear on leg', tv[lm > 0.8, :3].mean(0))
TIPMEAN0 = float(tv[lm > 0.8, :3].mean()); PALE = np.array([0.20, 0.175, 0.15]); tv[:, :3] = tv[:, :3] * (1 - 0.65 * lm[:, None]) + PALE * (0.65 * lm[:, None]); tc.data.foreach_set('color', tv.ravel())
me.update()
# ---- 3. UV rasterisation
H = Wd = 2048
uvl = me.uv_layers['UVMap']; UV = np.empty(len(me.loops) * 2, np.float32); uvl.data.foreach_get('uv', UV); UV = UV.reshape(-1, 2).astype(np.float64)
me.calc_loop_triangles(); tris = me.loop_triangles
def raster(vals):     # vals (n,k) per vertex -> (H,W,k), coverage
    k = vals.shape[1]; out = np.zeros((H, Wd, k)); cov = np.zeros((H, Wd), bool)
    for t in tris:
        a, b, c = t.vertices; la, lb, lc = t.loops
        pa, pb, pc = [(UV[l] * [Wd, H]) * [1, 1] for l in (la, lb, lc)]
        pa[1], pb[1], pc[1] = H - pa[1], H - pb[1], H - pc[1]
        x0, x1 = int(max(0, math.floor(min(pa[0], pb[0], pc[0]) - 1))), int(min(Wd - 1, math.ceil(max(pa[0], pb[0], pc[0]) + 1)))
        y0, y1 = int(max(0, math.floor(min(pa[1], pb[1], pc[1]) - 1))), int(min(H - 1, math.ceil(max(pa[1], pb[1], pc[1]) + 1)))
        if x1 < x0 or y1 < y0: continue
        xs, ys = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
        den = (pb[1] - pc[1]) * (pa[0] - pc[0]) + (pc[0] - pb[0]) * (pa[1] - pc[1])
        if abs(den) < 1e-9: continue
        l1 = ((pb[1] - pc[1]) * (xs - pc[0]) + (pc[0] - pb[0]) * (ys - pc[1])) / den; l2 = ((pc[1] - pa[1]) * (xs - pc[0]) + (pa[0] - pc[0]) * (ys - pc[1])) / den; l3 = 1 - l1 - l2
        m = (l1 >= -0.02) & (l2 >= -0.02) & (l3 >= -0.02)
        if not m.any(): continue
        v = l1[m, None] * vals[a] + l2[m, None] * vals[b] + l3[m, None] * vals[c]
        yy, xx = ys[m].astype(int), xs[m].astype(int); out[yy, xx] = v; cov[yy, xx] = True
    return out, cov
Pw = Pn.copy()
ras, cov = raster(np.concatenate([Pw, lm[:, None]], 1)); POS = ras[..., :3]; LM = np.clip(ras[..., 3], 0, 1) * cov
print('UV leg texels', int((LM > 0.5).sum()))
# ---- noise
rng = np.random.default_rng(11)
def fbm(u, v, seed, oct=4, base=1.0):
    r = np.random.default_rng(seed); tot = 0; amp = 1; norm = 0
    for o in range(oct):
        g = r.random((66, 66)); f = base * 2 ** o; x = (u * f) % 64; y = (v * f) % 64; xi, yi = x.astype(int), y.astype(int); fx, fy = sstep(x - xi), sstep(y - yi)
        val = g[yi, xi] * (1 - fx) * (1 - fy) + g[yi, xi + 1] * fx * (1 - fy) + g[yi + 1, xi] * (1 - fx) * fy + g[yi + 1, xi + 1] * fx * fy
        tot = tot + amp * val; norm += amp; amp *= 0.5
    return tot / norm
Cx = axis(POS[..., 2].ravel()).reshape(H, Wd, 3); rx, ry = POS[..., 0] - Cx[..., 0], POS[..., 1] - Cx[..., 1]
th = np.arctan2(ry, rx); sarc = th * 0.045; zz = POS[..., 2]
def fold(lam, seed, amp, slant):
    ph = zz / lam + 0.55 * (fbm(sarc * 30, zz * 30, seed, 3) - 0.5) * 2 + slant * sarc / lam
    crease = 1 - np.exp(-(np.sin(np.pi * ph) ** 2) / 0.17)      # A11d: wider crease (x1.7)
    patch = sstep((fbm(sarc * 12, zz * 16, seed + 5, 3) - 0.40) / 0.25)      # A11d: longer patches around the leg
    return amp * crease * (0.25 + 0.75 * patch)
back = sstep((ry + 0.01) / 0.04)    # more slack at the back
h = (fold(0.024, 21, 0.0024, 0.6) + fold(0.052, 33, 0.0041, -0.4))     # A11d (Carla A11r2): ~1.85x depth, 1.7x width, spacing 0.0135/0.032 -> 0.024/0.052 (fewer, longer)
h = h * (0.6 + 0.6 * back) * LM
h += 0.0006 * (fbm(sarc * 60, zz * 60, 77, 4) - 0.5) * LM                      # skin grain
du = np.gradient(h, axis=1) * 916.0; dv = -np.gradient(h, axis=0) * 916.0
def readpng(name, ch=4):
    im = bpy.data.images.load(T + name, check_existing=False); im.colorspace_settings.name = 'Non-Color'
    a = np.array(im.pixels[:], np.float32).reshape(im.size[1], im.size[0], 4)[::-1]; bpy.data.images.remove(im); return a      # row 0 = top
def writepng(name, a):
    a = np.clip(np.rint(a * 255), 0, 255).astype(np.uint8); hh, ww, c = a.shape; ct = {3: 2, 4: 6}[c]
    raw = b''.join(b'\x00' + a[y].tobytes() for y in range(hh))
    def ck(t, d): b = t + d; return struct.pack('>I', len(d)) + b + struct.pack('>I', zlib.crc32(b) & 0xffffffff)
    open(T + name, 'wb').write(b'\x89PNG\r\n\x1a\n' + ck(b'IHDR', struct.pack('>IIBBBBB', ww, hh, 8, ct, 0, 0, 0)) + ck(b'IDAT', zlib.compress(raw, 6)) + ck(b'IEND', b''))
def grow(a, k):   # spread the leg values 6 px into the dilated padding of the islands (no seams)
    return a
nrm = readpng('tento_v31_normal.png'); nv_ = nrm[..., :3] * 2 - 1
nv_[..., 0] += -du; nv_[..., 1] += -dv; nl = np.linalg.norm(nv_, axis=2, keepdims=True); nv_ = nv_ / np.maximum(nl, 1e-6); nrm[..., :3] = nv_ * 0.5 + 0.5
nrm_out = np.where((LM > 0)[..., None], nrm, readpng('tento_v31_normal.png')); writepng('tento_v31c_leg_normal.png', nrm_out)
print('NORMAL written; mean |slope| on leg', float(np.hypot(du, dv)[LM > 0.5].mean()))
mk = readpng('tento_v31_mask.png'); patch = sstep((fbm(sarc * 16, zz * 16, 5, 4) - 0.38) / 0.3)
mk[..., 0] = np.where(LM > 0, np.maximum(mk[..., 0], np.clip(LM * (0.15 + 0.85 * patch) * 0.85, 0, 1)), mk[..., 0]); writepng('tento_v31c_leg_mask.png', mk)
dn = readpng('tento_v31_density.png'); dn[..., 0] = np.where(LM > 0, dn[..., 0] * (1 - 0.68 * LM) * (0.65 + 0.7 * fbm(sarc * 20, zz * 20, 9, 3)), dn[..., 0]); writepng('tento_v31c_leg_density.png', dn)
tp = readpng('tento_v31_tip.png'); pale = PALE if abs(float(tp[LM > 0.8, :3].mean()) - TIPMEAN0) < 0.1 else (PALE ** (1 / 2.2))   # PNG linear or sRGB-ish?
print('TIP png mean on leg', tp[LM > 0.8, :3].mean(0), 'pale used', pale)
tp[..., :3] = np.where((LM > 0)[..., None], tp[..., :3] * (1 - 0.65 * LM[..., None]) + pale * 0.65 * LM[..., None], tp[..., :3]); writepng('tento_v31c_leg_tip.png', tp)
bpy.ops.wm.save_as_mainfile(filepath=D + '/tento_v31_game_rig_c.blend')
print('LEG BODY done')
