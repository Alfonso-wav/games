# T-630.5a fase 2: texturas procedurales v3a (numpy+scipy+PIL, Python del sistema; NO usar "python -" con heredoc).
# 4 atlas: clothes_a (jersey, 2048), clothes_b (pantalon+botas+suelas+cordones, 2048), clothes_c (peto, tirantes, boton, hilos; 4096), equip (2048).
# Cambios sobre T-630.4: punto de media con V reales, canale en puno/cuello/bajo, pantalon de cuti con UNA raya y pliegues, cuero de grano fino
# con borde, cosido y desgaste, botas con suela, cordones y pespunte, laton legible, saturacion limitada a 0,34.
import numpy as np, json, sys
from PIL import Image
import scipy.fft as sfft
W = "C:/Users/usuario/humano_lab/t5d/"
OUT = "./art/source/2d/textures/tiny_human_v3d_clothes_"
D = np.load(W + "t5_tris.npz"); names = list(D['names']); J = json.load(open(W + "t5_joints.json"))
SMAX = 0.34
T = 2048
def hexc(h): return np.array([int(h[i:i+2], 16) for i in (0, 2, 4)], np.float32) / 255
def sstep(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return (t * t * (3 - 2 * t)).astype(np.float32)
def setT(t):
    global T, K2
    T = t; kx = np.fft.fftfreq(T).astype(np.float32)[:, None]; ky = np.fft.fftfreq(T).astype(np.float32)[None, :]; K2 = kx**2 + ky**2
def gauss(a, s): return np.real(sfft.ifft2(sfft.fft2(a.astype(np.float32)) * np.exp(-2 * (np.pi * s)**2 * K2).astype(np.float32))).astype(np.float32)
def fnoise(seed, s):
    r = gauss(np.random.default_rng(seed).standard_normal((T, T)).astype(np.float32), s); return r / r.std()
def voro(seed, cell):
    g = int(T / cell); c = T / g; rng = np.random.default_rng(seed); jit = rng.random((g, g, 2)).astype(np.float32)
    Y, X = np.mgrid[0:T, 0:T].astype(np.float32); ci = (X // c).astype(int); cj = (Y // c).astype(int)
    f1 = np.full((T, T), 1e9, np.float32); f2 = f1.copy()
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            a = (ci + dx) % g; b = (cj + dy) % g; j = jit[b, a]
            px = (ci + dx + j[..., 0]) * c; py = (cj + dy + j[..., 1]) * c
            d = np.sqrt((X - px)**2 + (Y - py)**2); m = d < f1; f2 = np.where(m, f1, np.minimum(f2, d)); f1 = np.where(m, d, f1)
    return f1, f2
def raster(atl):
    sel = np.where(D['A'] == atl)[0]; sel = sel[np.array(['button' not in str(names[i]) for i in D['I'][sel]], bool)]; P = D['P'][sel]; U = D['U'][sel]; Nn = D['N'][sel]; I = D['I'][sel]; Xa = D['X'][sel]
    idm = np.full((T, T), -1, np.int16); pos = np.zeros((T, T, 3), np.float32); nrm = np.zeros((T, T, 3), np.float32); aux = np.zeros((T, T, 3), np.float32)
    a3 = 0.5 * np.linalg.norm(np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]), axis=1)
    a2 = 0.5 * np.abs((U[:, 1, 0] - U[:, 0, 0]) * (U[:, 2, 1] - U[:, 0, 1]) - (U[:, 2, 0] - U[:, 0, 0]) * (U[:, 1, 1] - U[:, 0, 1]))
    ppm = float(np.sqrt(a2.sum() * T * T / a3.sum()))
    for t in range(len(sel)):
        c = U[t, :, 0] * T; r = (1 - U[t, :, 1]) * T
        c0, c1 = int(max(c.min() - 1, 0)), int(min(c.max() + 2, T)); r0, r1 = int(max(r.min() - 1, 0)), int(min(r.max() + 2, T))
        gc, gr = np.meshgrid(np.arange(c0, c1) + .5, np.arange(r0, r1) + .5)
        den = (r[1] - r[2]) * (c[0] - c[2]) + (c[2] - c[1]) * (r[0] - r[2])
        if abs(den) < 1e-9: continue
        w0 = ((r[1] - r[2]) * (gc - c[2]) + (c[2] - c[1]) * (gr - r[2])) / den
        w1 = ((r[2] - r[0]) * (gc - c[2]) + (c[0] - c[2]) * (gr - r[2])) / den; w2 = 1 - w0 - w1
        m = (w0 >= -1e-4) & (w1 >= -1e-4) & (w2 >= -1e-4)
        if not m.any(): continue
        rr, cc = np.nonzero(m); rr += r0; cc += c0; b0, b1, b2 = w0[m], w1[m], w2[m]
        idm[rr, cc] = I[t]
        for arr, src in ((pos, P), (nrm, Nn), (aux, Xa)): arr[rr, cc] = b0[:, None] * src[t, 0] + b1[:, None] * src[t, 1] + b2[:, None] * src[t, 2]
    for _ in range(12):
        for sh in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            ni = np.roll(idm, sh, (0, 1)); f = (idm < 0) & (ni >= 0)
            idm[f] = ni[f]; pos[f] = np.roll(pos, sh, (0, 1))[f]; nrm[f] = np.roll(nrm, sh, (0, 1))[f]; aux[f] = np.roll(aux, sh, (0, 1))[f]
    nrm /= np.maximum(np.linalg.norm(nrm, axis=2, keepdims=True), 1e-6)
    return idm, pos, nrm, aux, ppm, float(a3.sum()), {names[i]: float(a3[I == i].sum()) for i in set(I.tolist())}
def idof(key): return [i for i, n in enumerate(names) if key in n]
def dist(pos, p): return np.sqrt(((pos - np.array(p, np.float32))**2).sum(2))
def tri_w(nrm): w1 = np.abs(nrm[..., 1])**3 + 1e-3; w2 = np.abs(nrm[..., 0])**3 + 1e-3; return w1 / (w1 + w2), w2 / (w1 + w2)
def to_normal(H, ppm, k=1.0):
    gy, gx = np.gradient(H); sx = gx * ppm * k; sy = -gy * ppm * k
    n = np.stack([-sx, -sy, np.ones_like(H)], 2); n /= np.linalg.norm(n, axis=2, keepdims=True); return n * .5 + .5
def save(name, arr): Image.fromarray((np.clip(arr, 0, 1) * 255 + .5).astype(np.uint8)).save(OUT + name + ".png", optimize=False, compress_level=3)
def ridge(z, centers, w, amps=None):
    r = np.zeros_like(z)
    for i, c in enumerate(centers): r = r + (1.0 if amps is None else amps[i]) * np.exp(-((z - c) / w)**2)
    return r
def stitch_v(s, z, seed):
    """punto de media: V de dos patas con torsion de hilo; devuelve altura 0..1"""
    s = s + 0.05 * 2.0 * fnoise(seed, 12); z = z + 0.04 * 1.6 * fnoise(seed + 1, 12)
    u = (s / 2.0) % 1; v = (z / 1.6) % 1
    uL = 0.17 + 0.28 * (1 - v); uR = 1 - uL
    legL = np.exp(-((u - uL) / 0.115)**2); legR = np.exp(-((u - uR) / 0.115)**2)
    env = 0.55 + 0.45 * np.sin(np.pi * v)**0.7
    tw = 0.5 + 0.5 * np.sin(2 * np.pi * (v * 3.0 - (u - uL) * 2.2)); tw2 = 0.5 + 0.5 * np.sin(2 * np.pi * (v * 3.0 + (u - uR) * 2.2))
    h = np.maximum(legL * (0.78 + 0.22 * tw), legR * (0.78 + 0.22 * tw2)) * env
    return h.astype(np.float32)
def clamp_sat(A, nonm):
    for _ in range(3):
        mx = A.max(2); mn = A.min(2); sat = (mx - mn) / np.maximum(mx, 1e-6)
        f = np.where(nonm & (sat > SMAX), SMAX / np.maximum(sat, 1e-6), 1.0)[..., None]
        lum = (A * np.array([.299, .587, .114], np.float32)).sum(2, keepdims=True); A = lum + (A - lum) * f
    return A
def build(atl, tag, TT=2048):
    setT(TT)
    idm, pos, nrm, aux, ppm, area, areas = raster(atl); print(tag, "T", T, "ppm", round(ppm, 1), "area", round(area), flush=True)
    A = np.zeros((T, T, 3), np.float32); H = np.zeros((T, T), np.float32); R = np.full((T, T), .7, np.float32); M = np.zeros((T, T), np.float32)
    x, y, z = pos[..., 0], pos[..., 1], pos[..., 2]; w1, w2 = tri_w(nrm)
    n1 = fnoise(1, 20 * T / 2048); n3 = fnoise(3, 12 * T / 2048); n2 = fnoise(2, 2.5 * T / 2048)
    def put(key, col, h, rough, met=0.0):
        mm_ = np.isin(idm, idof(key)); print('  media albedo', key, (col[mm_].mean(0) * 255).round(0).tolist() if mm_.any() else 'VACIO', int(mm_.sum()), 'px', flush=True)
        m = np.isin(idm, idof(key)); A[m] = col[m]; H[m] = h[m]; R[m] = rough[m] if hasattr(rough, 'shape') else rough; M[m] = met if np.isscalar(met) else met[m]
    def col3(base, var, mult): return hexc(base)[None, None, :] * (mult * (1 + var))[..., None]
    if atl == 0:
        # ---------- jersey: punto de media, canale en puno, cuello y bajo ----------
        FK = 2.0 / 1.8   # punto de 1.8 mm: ~12 columnas en el pecho; misma escala en mangas
        kn_t = stitch_v(np.arctan2(x, -(y + 1.0)) * 10.0 * FK, z * FK, 10)
        best_d = np.full(x.shape, 99.0, np.float32); a_al = np.zeros_like(x); a_ar = np.zeros_like(x)
        for sd in ('l', 'r'):
            hd = np.array(J['hand_' + sd], np.float32); el_ = np.array(J['lowerarm_' + sd], np.float32)
            sg = 1.0 if hd[0] > 0 else -1.0; sh_ = np.array([sg * 9.7, -1.1, 76.5], np.float32); cum = 0.0
            for a_, b_ in ((sh_, el_), (el_, hd)):
                ab = b_ - a_; Ls = float(np.linalg.norm(ab)); u_ = ab / Ls
                r_ = np.stack([x - a_[0], y - a_[1], z - a_[2]], 2); t_ = np.clip((r_ @ u_) / Ls, 0, 1)
                perp = r_ - (r_ @ u_)[..., None] * u_[None, None, :] ; d_ = np.linalg.norm(perp - 0 * perp, axis=2)
                # distancia al segmento (no a la recta)
                cl = a_[None, None, :] + t_[..., None] * ab[None, None, :]; d_ = np.linalg.norm(np.stack([x, y, z], 2) - cl, axis=2)
                v1 = np.array([0, -1, 0], np.float32); v1 = v1 - (v1 @ u_) * u_; v1 /= np.linalg.norm(v1); v2 = np.cross(u_, v1)
                ar_ = np.arctan2(perp @ v2, perp @ v1) * 4.8
                m_ = d_ < best_d; best_d = np.where(m_, d_, best_d); a_al = np.where(m_, cum + t_ * Ls, a_al); a_ar = np.where(m_, ar_, a_ar)
                cum += Ls
        kn_a = stitch_v(a_ar * FK, -a_al * FK, 20); am = sstep(6.4, 5.6, best_d); kn = am * kn_a + (1 - am) * kn_t
        hl, hr = J['hand_l'], J['hand_r']
        cuf = np.maximum(sstep(4.9, 3.5, dist(pos, hl)), sstep(4.9, 3.5, dist(pos, hr)))
        hem = sstep(52.4, 51.2, z) * (np.abs(x) < 18); col = sstep(83.1, 83.7, z) * (np.abs(x) < 10)
        rb = np.clip(np.maximum(np.maximum(cuf, hem), col), 0, 1)
        # coordenada de circunferencia para el canale
        ang_z = np.arctan2(y + 1.0, x) / (2 * np.pi)
        rib_hem = 0.5 + 0.5 * np.cos(2 * np.pi * ang_z * 52); rib_col = 0.5 + 0.5 * np.cos(2 * np.pi * ang_z * 22)
        rib_c = np.zeros_like(x)
        for key, hnd, elb in (('l', hl, J['lowerarm_l']), ('r', hr, J['lowerarm_r'])):
            a = np.array(hnd) - np.array(elb); a /= np.linalg.norm(a); e1 = np.cross(a, [0, 0, 1.0]); e1 /= np.linalg.norm(e1); e2 = np.cross(a, e1)
            w_ = pos - np.array(hnd, np.float32); wp = w_ - (w_ @ a)[..., None] * a; ang = np.arctan2(wp @ e2, wp @ e1) / (2 * np.pi)
            rc = 0.5 + 0.5 * np.cos(2 * np.pi * ang * 16); m_ = sstep(4.9, 3.5, dist(pos, hnd)) > 0.01; rib_c = np.where(m_, rc, rib_c)
        rib = np.where(col > 0.01, rib_col, np.where(hem > 0.01, rib_hem, rib_c)); rib = rib ** 0.8
        el = np.maximum(sstep(7, 2, dist(pos, J['lowerarm_l'])), sstep(7, 2, dist(pos, J['lowerarm_r'])))
        pil = (fnoise(20, 2 * T / 2048) > 2.2).astype(np.float32); pil = gauss(pil, 1.4) * 2.4
        fib = sstep(1.1, 2.4, fnoise(60, 0.75)); halo = sstep(0.2, 1.8, fnoise(61, 1.6)) * 0.5
        jm = np.isin(idm, idof('jersey')); sn = dist(pos, J['lowerarm_l']); snag_c = pos[jm][np.argmin(np.abs(sn[jm] - 7))]
        sg = sstep(0.5, 0.1, np.sqrt((x - snag_c[0])**2 + (y - snag_c[1])**2 + ((z - snag_c[2]) * 0.25)**2) / 3)
        hk = kn * (1 - rb) + rib * rb
        hj = 0.45 * hk * (1 - 0.5 * el) + 0.05 * pil + 0.05 * fib + 0.03 * n2 + 0.16 * sg * (np.abs(fnoise(30, 3)) > .8)
        row = np.floor(z / 1.6) * 0.37; rowv = 0.05 * np.sin(row * 12.9898) * (1 - rb)
        shade = 0.52 + 0.48 * hk
        mult = shade * (1 + 0.20 * pil * .35 + 0.18 * halo * .5 + 0.15 * fib + rowv) * (1 + 0.12 * el)
        dirt = sstep(53, 48, z) * 0.18 + cuf * 0.22
        cj = col3('4C5560', 0.12 * n1 + 0.05 * n2 + 0.04 * n3 - dirt, mult)
        put('jersey', cj, hj, (0.97 - 0.04 * hk).astype(np.float32))
    elif atl == 1:
        # ---------- pantalon: cuti desgastado, UNA raya, pliegues; botas con suela y cordones ----------
        s_ = w1 * x + w2 * y
        tw = 0.5 + 0.5 * np.sin(2 * np.pi * (s_ + z) / 0.5); tw2 = 0.5 + 0.5 * np.sin(2 * np.pi * (s_ - z) / 0.5)
        weave = 0.84 + 0.06 * tw + 0.04 * tw2
        sgn = np.where(x >= 0, 1.0, -1.0); phi = np.arctan2(nrm[..., 1], nrm[..., 0] * sgn)
        stripe = np.zeros_like(x)  # T-630.5c: tela unica, sin raya gris-azulada
        fz = ridge(z, [25.6, 27.5, 29.4, 28.3, 27.2, 30.8], 0.45, [1.0, 1.0, 0.9, 0.5, 0.5, 0.5]) * (1 - sstep(5.5, 7.5, np.abs(z - 28.0)))
        fa = ridge(z, [10.2, 13.4, 16.4], 0.40, [1.0, 0.9, 0.8]) * (1 - sstep(14, 15.5, z))
        fold = np.clip(fz + fa, 0, 1) * (0.7 + 0.3 * np.clip(fnoise(43, 4 * T / 2048), -1, 1))
        mud = sstep(17, 9, z) * (0.45 + 0.45 * (n1 * .5 + .5)); knw = np.exp(-((z - 28.5) / 2.8)**2) * (nrm[..., 1] < -0.2) * 0.12
        ct = hexc('6B6255')[None, None, :] * (1 - stripe[..., None]) + hexc('4C5560')[None, None, :] * stripe[..., None]
        ct = ct * (weave * (1 + 0.08 * n1 + 0.04 * n3 - 0.22 * fold + knw))[..., None]
        ct = ct * (1 - 0.45 * mud[..., None]) + hexc('3A332B')[None, None, :] * (0.45 * mud[..., None])
        kr = J['calf_r']
        pm = (np.abs(x - kr[0]) < 4.0) & (np.abs(z - kr[2]) < 4.0) & (nrm[..., 1] < -0.25)
        edge = (np.abs(x - kr[0]) > 3.15) | (np.abs(z - kr[2]) > 3.15); dash = (((x + z) / 0.9) % 1 < 0.55)
        ct[pm] = hexc('2A211C') * (1 + 0.1 * n2[pm])[:, None]; th = pm & edge & dash; ct[th] = hexc('8A7F6C')
        hh = 0.035 * tw + 0.02 * n2 - 0.0 * fold + 0.20 * pm + 0.07 * th
        put('trousers', ct, hh, np.where(pm, .6, .93).astype(np.float32))
        f1, f2 = voro(5, 28); cr = sstep(1.6, 0.4, f2 - f1) * (n1 > 0.55)
        grain = fnoise(6, 1.6); fine = fnoise(8, 0.9)
        # botas: cuero, grietas de flexion en el empeine, pespunte del vivo y rozaduras en la punta
        flex = ridge(y, [-6.6, -7.5, -8.4], 0.16, [1.0, 0.8, 0.6]) * sstep(0.3, 0.6, nrm[..., 2]) * (0.6 + 0.4 * np.clip(fnoise(44, 3 * T / 2048), -1, 1))
        wel = np.exp(-((z - 2.95) / 0.18)**2) * (z < 4.2); wdash = (((x + y) / 0.9) % 1 < 0.62)
        scuff = sstep(1.1, 2.0, np.abs(fnoise(45, 1.2 * T / 2048))) * sstep(-9.5, -12.5, y) * sstep(7.5, 4.0, z)
        cc = col3('2A211C', 0.16 * n1 + 0.06 * grain + 0.04 * fine - 0.25 * flex, 1 + 0.35 * scuff + 0.10 * sstep(8.4, 10.0, z))
        cc = cc * (1 - 0.38 * (cr * (1 - scuff))[..., None]) + hexc('6E5440')[None, None, :] * (0.38 * (cr * (1 - scuff))[..., None])
        cc = cc * (1 - (wel * wdash)[..., None]) + hexc('8A7F6C')[None, None, :] * (wel * wdash)[..., None]
        put('boots', cc, 0.05 * grain + 0.02 * fine - 0.10 * cr - 0.13 * flex + 0.06 * wel * wdash, (0.62 - 0.22 * scuff + 0.1 * n1 * .5).astype(np.float32))
        # suela: costado de cuero con capas apiladas en el tacon; planta de fieltro mugriento con dibujo gastado
        under = sstep(-0.3, -0.6, nrm[..., 2]); layers = np.exp(-(((z * 1.8) % 1 - 0.5) / 0.09)**2) * sstep(2.3, 2.6, z)
        sdash = np.exp(-((z - 1.7) / 0.14)**2) * ((((x + y) / 0.9) % 1) < 0.6) * (1 - under)
        tread = 0.5 + 0.5 * np.sin(2 * np.pi * y / 1.8 + 1.2 * np.sin(x * 0.9))
        side = col3('2A211C', 0.15 * n1 + 0.06 * n2, 1 - 0.30 * layers)
        felt = col3('4A4640', 0.12 * n3 + 0.06 * n2, 0.85 + 0.2 * tread - 0.15 * sstep(0, 1, n1))
        sc = side * (1 - under[..., None]) + felt * under[..., None]; sc = sc * (1 - sdash[..., None]) + hexc('8A7F6C')[None, None, :] * sdash[..., None]
        put('soles', sc, 0.08 * tread * under - 0.07 * layers + 0.06 * sdash + 0.03 * n2, np.where(under > .5, .96, .7).astype(np.float32))
        tw_l = 0.5 + 0.5 * np.sin(2 * np.pi * (x + y + z) / 0.5)
        put('lacing', col3('8A7F6C', 0.16 * n2 + 0.05 * n3, 0.82 + 0.18 * tw_l), 0.06 * tw_l, 0.95)
    elif atl == 3:
        # ---------- peto, tirantes, boton, hilos: cuero de grano fino, borde, cosido, desgaste ----------
        e = aux[..., 0]
        v1, v2 = voro(5, 0.55 * ppm); peb = sstep(0.0, 0.30 * 0.55 * ppm, v2 - v1)            # 0 en las grietas entre granos
        v3, v4 = voro(9, 1.9 * ppm); cr = sstep(1.6, 0.4, (v4 - v3) / (ppm / 40)) * (n1 > 0.50)
        grain = fnoise(6, 0.7 * ppm / 25); fine = fnoise(8, 0.4 * ppm / 25)
        zz = ridge(z + 0.20 * x + 0.5 * fnoise(46, 14 * T / 2048), [60.5, 55.0, 49.5], 0.55, [0.8, 1.0, 0.7]); plt = zz * (np.abs(x) < 13) * np.isin(idm, idof('peto'))
        pol = sstep(7, 2.5, dist(pos, (8.5, 5.0, 41.0))) * np.isin(idm, idof('peto_back')) + sstep(5, 1.5, dist(pos, (10, -9, 50.0))) * np.isin(idm, idof('peto_front'))
        pol = np.clip(pol, 0, 1)
        sline = lambda d0: np.exp(-((e - d0) / 0.13)**2); ph = ((x + z) / 0.95) % 1; dsh = (ph < 0.62).astype(np.float32)
        for key, base, d0 in (('peto_front', '2A211C', 1.25), ('peto_back', '2A211C', 1.25), ('strap', '2A211C', 0.85), ('ties', '3A302B', -9)):
            rim = sstep(0.55, 0.0, e) if d0 > 0 else np.zeros_like(e); st = sline(d0) * dsh if d0 > 0 else np.zeros_like(e)
            cmask = np.clip(cr * (1 - pol) + 0.5 * plt, 0, 1)
            cc = col3(base, 0.16 * n1 + 0.07 * grain + 0.05 * fine - 0.16 * (1 - peb) * 0.6, 1 + 0.30 * pol + 0.10 * plt)
            cc = cc * (1 - 0.38 * cmask[..., None]) + hexc('6E5440')[None, None, :] * (0.38 * cmask[..., None])
            cc = cc * (1 - 0.5 * rim[..., None]) + hexc('4A3A2E')[None, None, :] * (0.5 * rim[..., None] * (0.7 + 0.3 * n2)[..., None])
            cc = cc * (1 - st[..., None]) + hexc('8A7F6C')[None, None, :] * st[..., None] * (0.9 + 0.1 * n2)[..., None]
            if key == 'strap':
                ey = aux[..., 1]; rv = aux[..., 2]
                tst = np.exp(-((ey - 3.6) / 0.13)**2) * (ey < 10) * (((x + y) / 0.8) % 1 < 0.6); cc = cc * (1 - tst[..., None]) + hexc('8A7F6C')[None, None, :] * tst[..., None]
                cc = cc * (1 - 0.9 * sstep(0.2, 0.7, rv)[..., None]) + hexc('7A7B78')[None, None, :] * (0.9 * sstep(0.2, 0.7, rv))[..., None]
            hh = 0.06 * peb + 0.02 * grain + 0.015 * fine - 0.10 * cmask + 0.14 * sstep(0.7, 0.0, e) * (d0 > 0) + 0.07 * st + 0.10 * plt
            rr = (0.62 - 0.3 * pol + 0.10 * n1 * .5 + 0.15 * (1 - peb) * .3).astype(np.float32)
            put(key, cc, hh, rr)
        cb = np.array(J['_button'], np.float32); rb_ = dist(pos, cb); dirt = np.clip(0.35 + 0.35 * n3 + 0.2 * n2, 0, 1); chip = sstep(1.5, 2.3, np.abs(fnoise(70, 2.2 * T / 2048)))
        bone = col3('C9BFAE', 0.06 * n2, 0.95)
        bone = bone * (1 - dirt[..., None] * 0.35) + hexc('4A3C2C')[None, None, :] * (dirt[..., None] * 0.35 * 0.6)
        bone = bone * (1 - chip[..., None]) + hexc('B7AB93')[None, None, :] * 0.85 * chip[..., None]
        ring = np.exp(-((rb_ - 4.3) / 0.35)**2); bone = bone * (1 - 0.15 * ring[..., None])
        put('button', bone, 0.05 * n2 - 0.10 * chip - 0.06 * sstep(3.8, 1.6, rb_) + 0.04 * ring, 0.62)
        put('btnthread', col3('8A7F6C', 0.18 * n2, 0.85), 0.05 * np.sin(z * 2 * np.pi / .22 + 6 * n3) * .5, 0.95)
    else:
        # ---------- equipo ----------
        sc_ = np.abs(fnoise(50, 1.0)) > 1.5; sc_ = gauss(sc_.astype(np.float32), .8) * 2
        tipf = sstep(80, 84, z)
        put('hook', hexc('3A3D42')[None, None, :] * ((1 + 0.1 * n3) * (1 + .35 * sc_))[..., None] * (1 - tipf[..., None]) + hexc('8C8F93')[None, None, :] * tipf[..., None], 0.03 * n2, (0.55 - 0.25 * tipf + 0.1 * n3).astype(np.float32), 1.0)
        crank = sstep(0.4, 0.6, aux[..., 0])
        pat = np.clip(0.4 + 0.5 * n3 + 0.25 * n2, 0, 1) * (1 - crank)
        old = hexc('8A7448')[None, None, :] * (0.82 + .10 * n3 + .06 * n2)[..., None]; green = hexc('4C5642')[None, None, :]
        bw = old * (1 - 0.35 * pat[..., None]) + green * (0.35 * pat[..., None])
        clean = hexc('B39A5E')[None, None, :] * (1 + .05 * n2)[..., None]; wear = np.clip(0.4 + 0.3 * n2, 0, 1)[..., None]
        clean = clean * (1 - 0.25 * wear) + old * 0.25 * wear
        bw = bw * (1 - crank[..., None]) + clean * crank[..., None]
        put('winch', bw, 0.012 * n2, (0.60 - 0.30 * crank + .05 * n3).astype(np.float32), (1.0 - 0.30 * pat * (1 - crank)).astype(np.float32))
        for key in ('thread', 'lashing'):
            put(key, col3('8A7F6C', 0.15 * n2, 1), 0.08 * np.sin(z * 2 * np.pi / .22 + 6 * n3) * .5, 0.95)
        ang, hh_ = aux[..., 0], aux[..., 1]
        NCOL = 44; circ = 55.6; pitch = circ / NCOL; dh = pitch * 0.866
        s = (ang + np.pi) / (2 * np.pi) * circ
        k0 = np.floor(hh_ / dh); best = np.full(s.shape, 9.0, np.float32)
        for kk_ in (k0, k0 + 1):
            off = 0.5 * (kk_ % 2); cs = (np.round(s / pitch - off) + off) * pitch
            best = np.minimum(best, np.hypot(s - cs, hh_ - kk_ * dh))
        pit = sstep(0.46 * pitch, 0.30 * pitch, best) * sstep(2.6, 3.6, hh_) * sstep(21.5, 18.5, hh_)
        soot = np.clip(sstep(12, 3, hh_) * (0.75 + 0.25 * n3) + 0.30 * sstep(26, 8, hh_) * (0.5 + 0.5 * n2), 0, 1)
        dull = hexc('76797C')[None, None, :] * ((0.78 + 0.22 * (1 - pit)) * (1 + 0.10 * n3 + 0.05 * n2))[..., None]
        grime = np.clip(0.15 + 0.15 * n1 + 0.5 * pit * 0.6, 0, 1)
        dc = dull * (1 - 0.35 * grime[..., None]) * (1 - soot[..., None]) + hexc('242426')[None, None, :] * soot[..., None]
        put('thimble', dc, -0.10 * pit + 0.02 * n3, (0.58 + 0.30 * soot + .08 * n2).astype(np.float32), (0.85 - 0.75 * soot).astype(np.float32))
    cav = np.clip(gauss(H, 3 * T / 2048) - H, 0, None); cav = np.clip(cav / (cav.max() + 1e-6) * 3, 0, 1)
    AO = np.clip(1 - 0.55 * cav, 0, 1)
    nonm = M < 0.5; A = np.where(nonm[..., None], np.clip(A, 30 / 255, 240 / 255), np.clip(A, 0, 1)); A = clamp_sat(A, nonm); A = np.where(nonm[..., None], np.clip(A, 30 / 255, 240 / 255), A)
    save(tag + "_albedo", A); save(tag + "_normal", to_normal(H, ppm, 0.7 if atl == 0 else 1.0)); save(tag + "_orm", np.stack([AO, R, M], 2))
    valid = idm >= 0; mx = A.max(2); mn = A.min(2); sat = (mx - mn) / np.maximum(mx, 1e-6)
    st = dict(T=T, ppm=ppm, area_mm2=area, metal_area_mm2=sum(areas[n] for n in areas if any(k in n for k in ('hook', 'winch', 'thimble'))),
              albedo_min=float(A[valid & nonm].min() * 255) if (valid & nonm).any() else None, albedo_max=float(A[valid & nonm].max() * 255) if (valid & nonm).any() else None,
              sat_p99=float(np.percentile(sat[valid & nonm], 99)) if (valid & nonm).any() else None, sat_max=float(sat[valid & nonm].max()) if (valid & nonm).any() else None)
    print(tag, st, flush=True); return st
if __name__ == "__main__":
    which = sys.argv[1:] or ['a', 'b', 'c', 'equip']; S = {}
    for w in which:
        S[w] = {'a': lambda: build(0, "clothes_a"), 'b': lambda: build(1, "clothes_b"), 'c': lambda: build(3, "clothes_c", 3072), 'equip': lambda: build(2, "equip")}[w]()
    json.dump(S, open(W + "t5_tex_stats_" + "_".join(which) + ".json", "w"), indent=1)
