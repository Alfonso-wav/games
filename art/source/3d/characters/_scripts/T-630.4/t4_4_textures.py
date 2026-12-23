# T-630.4 fase 4: texturas procedurales v2 (numpy+PIL, Python del sistema). 3 atlas de 2048: clothes_a (jersey), clothes_b (resto), equip.
# Cambios sobre T-630.3: lana con pelusa y menos relieve, cuero con grietas escasas y apagadas, boton de hueso sucio y mellado,
# laton viejo oscuro con pátina (solo la manivela limpia), dedal de aluminio envejecido con hoyuelos en rejilla hexagonal.
import numpy as np, json
from PIL import Image
T = 2048
W = "C:/Users/usuario/humano_lab/t4/"
D = np.load(W + "t4_tris.npz"); names = list(D['names'])
J = json.load(open(W + "t4_joints.json"))
OUT = "./art/source/2d/textures/tiny_human_v2_"
def hexc(h): return np.array([int(h[i:i+2], 16) for i in (0, 2, 4)], np.float32) / 255
def sstep(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
kx = np.fft.fftfreq(T)[:, None]; ky = np.fft.fftfreq(T)[None, :]; K2 = kx**2 + ky**2
def gauss(a, s): return np.real(np.fft.ifft2(np.fft.fft2(a) * np.exp(-2 * (np.pi * s)**2 * K2))).astype(np.float32)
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
    sel = np.where(D['A'] == atl)[0]; P = D['P'][sel]; U = D['U'][sel]; Nn = D['N'][sel]; I = D['I'][sel]; Xa = D['X'][sel]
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
        for arr, src in ((pos, P), (nrm, Nn), (aux, Xa)):
            arr[rr, cc] = b0[:, None] * src[t, 0] + b1[:, None] * src[t, 1] + b2[:, None] * src[t, 2]
    for _ in range(10):
        for sh in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            ni = np.roll(idm, sh, (0, 1)); f = (idm < 0) & (ni >= 0)
            idm[f] = ni[f]; pos[f] = np.roll(pos, sh, (0, 1))[f]; nrm[f] = np.roll(nrm, sh, (0, 1))[f]; aux[f] = np.roll(aux, sh, (0, 1))[f]
    nrm /= np.maximum(np.linalg.norm(nrm, axis=2, keepdims=True), 1e-6)
    return idm, pos, nrm, aux, ppm, float(a3.sum()), {names[i]: float(a3[I == i].sum()) for i in set(I.tolist())}
def idof(key): return [i for i, n in enumerate(names) if key in n]
def dist(pos, p): return np.sqrt(((pos - np.array(p, np.float32))**2).sum(2))
def knit(s, z, seed, per=2.0):
    s = s + 0.45 * fnoise(seed, 14) * per; z = z + 0.45 * fnoise(seed + 1, 14) * per     # hilada irregular, lana hecha a mano
    u = (s / per) % 1 - .5; v = (z / per) % 1; c = 0.30 * (1 - v) + 0.04
    d = np.abs(np.abs(u) - c); return np.exp(-(d / 0.14)**2) * (0.75 + 0.25 * v)
def tri_w(nrm): w1 = np.abs(nrm[..., 1])**3 + 1e-3; w2 = np.abs(nrm[..., 0])**3 + 1e-3; return w1 / (w1 + w2), w2 / (w1 + w2)
def to_normal(H, ppm, k=1.0):
    gy, gx = np.gradient(H); sx = gx * ppm * k; sy = -gy * ppm * k
    n = np.stack([-sx, -sy, np.ones_like(H)], 2); n /= np.linalg.norm(n, axis=2, keepdims=True); return n * .5 + .5
def save(name, arr): Image.fromarray((np.clip(arr, 0, 1) * 255 + .5).astype(np.uint8)).save(OUT + name + ".png")
def build(atl, tag):
    idm, pos, nrm, aux, ppm, area, areas = raster(atl); print(tag, "ppm", round(ppm, 1), "area", round(area), flush=True)
    A = np.zeros((T, T, 3), np.float32); H = np.zeros((T, T), np.float32); R = np.full((T, T), .7, np.float32); M = np.zeros((T, T), np.float32)
    x, y, z = pos[..., 0], pos[..., 1], pos[..., 2]; w1, w2 = tri_w(nrm)
    n1 = fnoise(1, 20); n3 = fnoise(3, 12); n2 = fnoise(2, 2.5)
    def put(key, col, h, rough, met=0.0):
        m = np.isin(idm, idof(key)); A[m] = col[m]; H[m] = h[m]; R[m] = rough[m] if hasattr(rough, 'shape') else rough; M[m] = met if np.isscalar(met) else met[m]
    def col3(base, var, mult): return hexc(base)[None, None, :] * (mult * (1 + var))[..., None]
    lmk = [k for k in J if 'lowerarm' in k and k.endswith('_l')][0]; lmr = [k for k in J if 'lowerarm' in k and k.endswith('_r')][0]
    if atl == 0:
        # jersey: lana, relieve bajo, pelusa y motas
        kn = w1 * knit(x, z, 10) + w2 * knit(y, z, 12)
        pil = (fnoise(20, 2) > 2.2).astype(np.float32); pil = gauss(pil, 1.4) * 2.4
        el = np.maximum(sstep(7, 2, dist(pos, J[lmk])), sstep(7, 2, dist(pos, J[lmr])))
        fz = fnoise(60, 0.75); fib = sstep(1.1, 2.4, fz)                     # fibras sueltas
        fz2 = fnoise(61, 1.6); halo = sstep(0.2, 1.8, fz2) * 0.5
        jm = np.isin(idm, idof('jersey'))
        sn = dist(pos, J[lmk]); snag_c = pos[jm][np.argmin(np.abs(sn[jm] - 7))]
        sg = sstep(0.5, 0.1, np.sqrt((x - snag_c[0])**2 + (y - snag_c[1])**2 + ((z - snag_c[2]) * 0.25)**2) / 3)
        hj = 0.075 * kn * (1 - 0.6 * el) + 0.06 * pil + 0.05 * fib + 0.04 * n2 + 0.14 * sg * (np.abs(fnoise(30, 3)) > .8)
        mult = (0.80 + 0.20 * kn) * (1 + 0.22 * pil * .35 + 0.18 * halo * .5 + 0.16 * fib) * (1 + 0.14 * el)
        cj = col3('4C5560', 0.14 * n1 + 0.05 * n2 + 0.04 * n3, mult)
        put('jersey', cj, hj, (0.97 - 0.04 * kn).astype(np.float32))
    elif atl == 1:
        # pantalon: cuti grueso, tejido mas basto
        s_st = lambda s: ((s / 6.0) % 1 < 0.5).astype(np.float32)
        st = w1 * s_st(x + 0.8 * fnoise(40, 30)) + w2 * s_st(y + 0.8 * fnoise(41, 30)); st = gauss(st, 1.2)
        wv = (np.sin(x * 2 * np.pi / .5) * np.sin(z * 2 * np.pi / .5) * .5 + .5) * w1 + (np.sin(y * 2 * np.pi / .5) * np.sin(z * 2 * np.pi / .5) * .5 + .5) * w2
        kk = [sstep(6, 1.5, dist(pos, J[k])) for k in J if 'calf' in k]
        knw = np.maximum(kk[0], kk[1]) if len(kk) > 1 else kk[0]
        ct = hexc('6B6255')[None, None, :] * (1 - st[..., None]) + hexc('4C5560')[None, None, :] * st[..., None]
        ct = ct * ((0.86 + 0.14 * wv) * (1 + 0.10 * n1 + 0.04 * n3) * (1 + 0.20 * knw))[..., None]
        kr = [J[k] for k in J if 'calf' in k and k.endswith('_r')][0]
        pm = (np.abs(x - kr[0]) < 4.2) & (np.abs(z - kr[2]) < 4.2) & (nrm[..., 1] < -0.25)
        edge = (np.abs(x - kr[0]) > 3.3) | (np.abs(z - kr[2]) > 3.3); dash = (((x + z) / 0.9) % 1 < 0.55)
        ct[pm] = hexc('2A211C') * (1 + 0.1 * n2[pm])[:, None]; th = pm & edge & dash; ct[th] = hexc('8A7F6C')
        put('trousers', ct, 0.12 * wv + 0.04 * n2 + 0.35 * pm + 0.1 * th, np.where(pm, .6, .93).astype(np.float32))
        # cuero: grietas escasas y apagadas, pulido donde roza el hilo
        f1, f2 = voro(5, 28); cr = sstep(1.6, 0.4, f2 - f1) * (n1 > 0.55)
        grain = fnoise(6, 1.6); fine = fnoise(8, 0.9)
        pol = sstep(7, 2.5, dist(pos, (8.5, 5.0, 41.0))) * np.isin(idm, idof('peto_back')) + sstep(5, 1.5, dist(pos, (10, -9, 50.0))) * np.isin(idm, idof('peto_front'))
        pol = np.clip(pol, 0, 1)
        for key, base in (('peto_front', '2A211C'), ('peto_back', '2A211C'), ('strap', '2A211C'), ('ties', '3A302B'), ('boots', '2A211C')):
            cc = col3(base, 0.16 * n1 + 0.06 * grain + 0.04 * fine, 1 + 0.28 * pol)
            cmask = cr * (1 - pol)
            cc = cc * (1 - 0.38 * cmask[..., None]) + hexc('6E5440')[None, None, :] * (0.38 * cmask[..., None])
            hh = 0.05 * grain + 0.02 * fine - 0.12 * cmask
            rr = (0.62 - 0.3 * pol + 0.12 * n1 * .5).astype(np.float32)
            if key == 'boots':
                sole = sstep(4.6, 3.8, z); cc = cc * (1 - sole[..., None]) + col3('4A4640', 0.1 * n2, 1) * sole[..., None]
                hh = hh + 0.15 * sole * np.abs(n2); rr = np.where(sole > .5, .95, rr).astype(np.float32)
            put(key, cc, hh, rr)
        # boton de hueso: sucio, mellado, nada de blanco de plastico
        dirt = np.clip(0.35 + 0.35 * n3 + 0.2 * n2, 0, 1); chip = sstep(1.5, 2.3, np.abs(fnoise(70, 2.2)))
        bone = col3('C9BFAE', 0.06 * n2, 0.74)
        bone = bone * (1 - dirt[..., None] * 0.55) + hexc('4A3C2C')[None, None, :] * (dirt[..., None] * 0.55 * 0.6)
        bone = bone * (1 - chip[..., None]) + hexc('B7AB93')[None, None, :] * 0.85 * chip[..., None]
        put('button', bone, 0.04 * n2 - 0.08 * chip, 0.62)
        put('btnthread', col3('8A7F6C', 0.18 * n2, 0.85), 0.08 * np.sin(z * 2 * np.pi / .22 + 6 * n3) * .5, 0.95)
    else:
        # gancho
        sc_ = np.abs(fnoise(50, 1.0)) > 1.5; sc_ = gauss(sc_.astype(np.float32), .8) * 2
        tipf = sstep(80, 84, z)
        put('hook', hexc('3A3D42')[None, None, :] * ((1 + 0.1 * n3) * (1 + .35 * sc_))[..., None] * (1 - tipf[..., None]) + hexc('8C8F93')[None, None, :] * tipf[..., None], 0.03 * n2, (0.55 - 0.25 * tipf + 0.1 * n3).astype(np.float32), 1.0)
        # torno: laton viejo, oscuro, con patina; limpio solo en la manivela (aux.x = 1)
        crank = sstep(0.4, 0.6, aux[..., 0])
        pat = np.clip(0.5 + 0.5 * n3 + 0.25 * n2, 0, 1) * (1 - crank)               # patina en manchas
        old = hexc('5A4A2C')[None, None, :] * (1 + .10 * n3 + .06 * n2)[..., None]
        green = hexc('3C4638')[None, None, :]
        bw = old * (1 - 0.55 * pat[..., None]) + green * (0.55 * pat[..., None])
        bw = bw * 0.90
        clean = hexc('B39A5E')[None, None, :] * (1 + .05 * n2)[..., None]
        wear = np.clip(0.4 + 0.3 * n2, 0, 1)[..., None]
        clean = clean * (1 - 0.25 * wear) + old * 0.25 * wear
        bw = bw * (1 - crank[..., None]) + clean * crank[..., None]
        put('winch', bw, 0.010 * n2, (0.66 - 0.30 * crank + .05 * n3).astype(np.float32), (1.0 - 0.35 * pat * (1 - crank)).astype(np.float32))
        for key in ('thread', 'lashing'):
            put(key, col3('8A7F6C', 0.15 * n2, 1), 0.08 * np.sin(z * 2 * np.pi / .22 + 6 * n3) * .5, 0.95)
        # dedal: rejilla hexagonal regular de hoyuelos (aux = angulo, altura, radio), aluminio mate y hollin hacia la boca
        ang, hh_ = aux[..., 0], aux[..., 1]
        NCOL = 44; circ = 55.6; pitch = circ / NCOL; dh = pitch * 0.866
        s = (ang + np.pi) / (2 * np.pi) * circ
        k0 = np.floor(hh_ / dh); best = np.full(s.shape, 9.0, np.float32)
        for kk_ in (k0, k0 + 1):
            off = 0.5 * (kk_ % 2)
            cs = (np.round(s / pitch - off) + off) * pitch
            best = np.minimum(best, np.hypot(s - cs, hh_ - kk_ * dh))
        pit = sstep(0.46 * pitch, 0.30 * pitch, best) * sstep(2.6, 3.6, hh_) * sstep(21.5, 18.5, hh_)
        soot = np.clip(sstep(12, 3, hh_) * (0.75 + 0.25 * n3) + 0.30 * sstep(26, 8, hh_) * (0.5 + 0.5 * n2), 0, 1)
        dull = hexc('76797C')[None, None, :] * ((0.78 + 0.22 * (1 - pit)) * (1 + 0.10 * n3 + 0.05 * n2))[..., None]
        grime = np.clip(0.15 + 0.15 * n1 + 0.5 * pit * 0.6, 0, 1)
        dc = dull * (1 - 0.35 * grime[..., None]) * (1 - soot[..., None]) + hexc('242426')[None, None, :] * soot[..., None]
        put('thimble', dc, -0.10 * pit + 0.02 * n3, (0.58 + 0.30 * soot + .08 * n2).astype(np.float32), (0.85 - 0.75 * soot).astype(np.float32))
    cav = np.clip(gauss(H, 3) - H, 0, None); cav = np.clip(cav / (cav.max() + 1e-6) * 3, 0, 1)
    AO = np.clip(1 - 0.55 * cav, 0, 1)
    nonm = M < 0.5; Ac = np.clip(A, 30 / 255, 240 / 255); A = np.where(nonm[..., None], Ac, np.clip(A, 0, 1))
    save(tag + "_albedo", A); save(tag + "_normal", to_normal(H, ppm, 1.0)); save(tag + "_orm", np.stack([AO, R, M], 2))
    valid = idm >= 0; mx = A.max(2); mn = A.min(2); sat = (mx - mn) / np.maximum(mx, 1e-6)
    st = dict(ppm=ppm, area_mm2=area, areas=areas, metal_area_mm2=sum(areas[n] for n in areas if any(k in n for k in ('hook', 'winch', 'thimble'))),
              albedo_min=float((A[valid & nonm].min() * 255)) if (valid & nonm).any() else None, albedo_max=float((A[valid & nonm].max() * 255)) if (valid & nonm).any() else None,
              sat_max_p99=float(np.percentile(sat[valid & nonm], 99)) if (valid & nonm).any() else None)
    print(tag, st, flush=True); return st
S = {"clothes_a": build(0, "clothes_a"), "clothes_b": build(1, "clothes_b"), "equip": build(2, "equip")}
json.dump(S, open(W + "t4_tex_stats.json", "w"), indent=1)
