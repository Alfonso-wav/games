# T-630.5i2 (copia de i11 de 5i): raster propio con mascara 'cov' y relleno al vecino mas cercano de normal/albedo/ORM (sin saltos de gradiente en los bordes de isla),
#  raya sin ruido de alta frecuencia y suavizada por isla, pantalon sin ruido fino en la altura, punto de la manga con ranura en el albedo.
# T-630.5g paso 4: texturas del jersey (atlas A) y del pantalon + botas (atlas B). Python del sistema, siempre con -I y como fichero.
# JERSEY: la pieza de punto liso de g1 (hebras modeladas) se coloca con coordenadas de TUBO por partes:
#   mangas = tubo (U alrededor con 16 columnas enteras, V a lo largo del brazo, costura por debajo),
#   torso  = otro tubo (U por longitud de arco de la elipse del pecho, V = -z).  Nada de formulas de relieve en 3D.
# PANTALON: cuti de colchon: tafetan de hilo de 0,4 mm con los hilos a lo largo de la pierna, UNA raya de 3 mm 4C5560 por pernera,
#   desgastada hilo a hilo, parche en la rodilla derecha, pocos pliegues anchos hechos a mano en el mapa de normales
#   (abanico tras la rodilla, dos pliegues delante, tension en la ingle, tres acumulados sobre la bota).
# Botas, suelas y cordones: igual que d5.  Uso: python -I g4_textures.py a b
import sys, json, importlib.util, numpy as np
from scipy.ndimage import gaussian_filter as gf, map_coordinates, distance_transform_edt, label
HERE = "./art/source/3d/characters/_scripts/T-630.5d/"
spec = importlib.util.spec_from_file_location("d5", HERE + "d5_textures.py"); d5 = importlib.util.module_from_spec(spec); spec.loader.exec_module(d5)
W = "C:/Users/usuario/humano_lab/t5g/"
def raster2(atl, NDIL=16):
    T, D, names = d5.T, d5.D, d5.names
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
    cov = idm >= 0
    for _ in range(NDIL):
        for sh in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            ni = np.roll(idm, sh, (0, 1)); f = (idm < 0) & (ni >= 0)
            idm[f] = ni[f]; pos[f] = np.roll(pos, sh, (0, 1))[f]; nrm[f] = np.roll(nrm, sh, (0, 1))[f]; aux[f] = np.roll(aux, sh, (0, 1))[f]
    nrm /= np.maximum(np.linalg.norm(nrm, axis=2, keepdims=True), 1e-6)
    return idm, pos, nrm, aux, ppm, float(a3.sum()), {names[i]: float(a3[I == i].sum()) for i in set(I.tolist())}, cov
def fillnear(arr, cov):
    idx = distance_transform_edt(~cov, return_distances=False, return_indices=True); return arr[idx[0], idx[1]]
d5.OUT = "./art/source/2d/textures/tiny_human_v3d_clothes3_"
d5.D = np.load("C:/Users/usuario/humano_lab/t5i/t7_tris.npz"); d5.names = list(d5.D['names']); D = d5.D; J = d5.J
sstep, hexc, ridge, idof, dist, gauss, voro = d5.sstep, d5.hexc, d5.ridge, d5.idof, d5.dist, d5.gauss, d5.voro
hsh = lambda a, b: ((np.sin(a * 12.9898 + b * 78.233) * 43758.5453) % 1.0).astype(np.float32)
SMAX = 0.34

def build(atl, tag, TT=2048):
    d5.setT(TT); T = d5.T; fnoise = d5.fnoise
    idm, pos, nrm, aux, ppm, area, areas, cov = raster2(atl); print(tag, "T", T, "ppm", round(ppm, 2), "area", round(area), flush=True)
    A = np.zeros((T, T, 3), np.float32); H = np.zeros((T, T), np.float32); R = np.full((T, T), .7, np.float32); Mt = np.zeros((T, T), np.float32)
    x, y, z = pos[..., 0], pos[..., 1], pos[..., 2]; w1, w2 = d5.tri_w(nrm)
    n1 = fnoise(1, 20 * T / 2048); n3 = fnoise(3, 12 * T / 2048); n2 = fnoise(2, 2.5 * T / 2048)
    def put(key, col, h, rough, met=0.0):
        m = np.isin(idm, idof(key)); print('  media albedo', key, (col[m].mean(0) * 255).round(0).tolist() if m.any() else 'VACIO', int(m.sum()), 'px', flush=True)
        A[m] = col[m]; H[m] = h[m]; R[m] = rough[m] if hasattr(rough, 'shape') else rough; Mt[m] = met
    def col3(base, var, mult): return hexc(base)[None, None, :] * (mult * (1 + var))[..., None]
    if atl == 0:
        # ---------- jersey ----------
        KT = np.load(W + "tile_knit.npz"); Ht = KT['H']; AOt = KT['AO']; PPU_t = float(KT['PPU']); HRt = float(KT['HR']); NCt = int(KT['NC']); NRt = int(KT['NR'])
        PITCH = 2.15; ROWH = PITCH * HRt
        sg_ = max(0.5 * PPU_t / PITCH / ppm, 0.6)       # filtro previo del tile: px de tile por texel / 2
        lo, hi = Ht.min(), Ht.max(); Hn = (gf(Ht, sg_, mode='wrap') - lo) / (hi - lo); AOn = gf(AOt, sg_, mode='wrap')
        TWt, THt = Ht.shape[1], Ht.shape[0]
        def samp(A_, s, v):
            cx = ((s / (PITCH * NCt)) % 1.0) * TWt - 0.5; cy = ((v / (ROWH * NRt)) % 1.0) * THt - 0.5
            return map_coordinates(A_, [cy, cx], order=1, mode='grid-wrap').astype(np.float32)
        # --- tubo del torso: elipse del pecho (medida en la malla del jersey)
        jt = np.isin(D['I'], idof('jersey')); Pj = D['P'][jt].reshape(-1, 3); sel = (np.abs(Pj[:, 2] - 70) < 4) & (np.abs(Pj[:, 0]) < 13)
        a_e = float(np.abs(Pj[sel, 0]).max()); y0 = float((Pj[sel, 1].max() + Pj[sel, 1].min()) / 2); b_e = float((Pj[sel, 1].max() - Pj[sel, 1].min()) / 2)
        th = np.linspace(-np.pi, np.pi, 8001); dsd = np.sqrt((a_e * np.cos(th))**2 + (b_e * np.sin(th))**2); L = np.concatenate(([0], np.cumsum((dsd[1:] + dsd[:-1]) / 2 * np.diff(th))))
        circ = float(L[-1]); NT = int(round(circ / PITCH)); st_tab = (L - np.interp(0, th, L)) / circ * NT * PITCH
        print("  torso elipse a=%.2f b=%.2f y0=%.2f perimetro=%.1f mm -> %d columnas; en el pecho (de lado a lado) %.1f columnas" % (a_e, b_e, y0, circ, NT, (np.interp(np.pi / 2, th, st_tab) - np.interp(-np.pi / 2, th, st_tab)) / PITCH), flush=True)
        thp = np.arctan2(x / a_e, -(y - y0) / b_e); s_t = np.interp(thp, th, st_tab).astype(np.float32); v_t = (-z).astype(np.float32)
        # --- tubo de las mangas
        NA = 14; RA = NA * PITCH / (2 * np.pi)
        best_d = np.full(x.shape, 99.0, np.float32); a_al = np.zeros_like(x); a_raw = np.zeros_like(x); a_ang = np.zeros_like(x)
        for sd in ('l', 'r'):
            hd = np.array(J['hand_' + sd], np.float32); el_ = np.array(J['lowerarm_' + sd], np.float32)
            sg = 1.0 if hd[0] > 0 else -1.0; sh_ = np.array([sg * 9.7, -1.1, 76.5], np.float32); cum = 0.0
            for a_, b_ in ((sh_, el_), (el_, hd)):
                ab = b_ - a_; Ls = float(np.linalg.norm(ab)); u_ = ab / Ls
                r_ = np.stack([x - a_[0], y - a_[1], z - a_[2]], 2); raw = r_ @ u_; t_ = np.clip(raw / Ls, 0, 1)
                perp = r_ - raw[..., None] * u_[None, None, :]
                cl = a_[None, None, :] + t_[..., None] * ab[None, None, :]; d_ = np.linalg.norm(np.stack([x, y, z], 2) - cl, axis=2)
                v1 = np.array([0, 0, 1.0], np.float32); v1 = v1 - (v1 @ u_) * u_; v1 /= np.linalg.norm(v1); v2 = np.cross(u_, v1)
                ang = np.arctan2(perp @ v2, perp @ v1)          # 0 = arriba; la discontinuidad (+-pi) queda por DEBAJO del brazo
                m_ = d_ < best_d; best_d = np.where(m_, d_, best_d); a_al = np.where(m_, cum + t_ * Ls, a_al); a_raw = np.where(m_, cum + raw, a_raw); a_ang = np.where(m_, ang, a_ang)
                cum += Ls
        sleeve = (best_d < 6.0) & (a_raw > 0.3)
        s_a = (a_ang * RA).astype(np.float32); v_a = a_al.astype(np.float32)
        s = np.where(sleeve, s_a, s_t); v = np.where(sleeve, v_a, v_t)
        s = s + 0.05 * fnoise(71, 1.5 * ppm); v = v + 0.04 * fnoise(72, 1.5 * ppm)
        kn = samp(Hn, s, v); kao = samp(AOn, s, v)
        stv = hsh(np.floor(s / PITCH), np.floor(v / ROWH)) - 0.5
        seam_arm = np.exp(-((a_raw - 0.3) / 0.9)**2) * (best_d < 6.6); seam_ug = np.exp(-((np.abs(a_ang) - np.pi) * RA / 0.8)**2) * sleeve   # 5i2: costura ancha y suave, sin trazo de lapiz
        hl, hr = J['hand_l'], J['hand_r']
        cuf = np.maximum(sstep(4.9, 3.5, dist(pos, hl)), sstep(4.9, 3.5, dist(pos, hr)))
        hem = sstep(52.4, 51.2, z) * (np.abs(x) < 18); col = sstep(83.1, 83.7, z) * (np.abs(x) < 10)
        rb = np.clip(np.maximum(np.maximum(cuf, hem), col), 0, 1)
        ang_z = np.arctan2(y + 1.0, x) / (2 * np.pi)
        rib_hem = 0.5 + 0.5 * np.cos(2 * np.pi * ang_z * 52); rib_col = 0.5 + 0.5 * np.cos(2 * np.pi * ang_z * 22)
        rib_c = np.zeros_like(x)
        for key, hnd, elb in (('l', hl, J['lowerarm_l']), ('r', hr, J['lowerarm_r'])):
            a = np.array(hnd) - np.array(elb); a /= np.linalg.norm(a); e1 = np.cross(a, [0, 0, 1.0]); e1 /= np.linalg.norm(e1); e2 = np.cross(a, e1)
            w_ = pos - np.array(hnd, np.float32); wp = w_ - (w_ @ a)[..., None] * a; ang = np.arctan2(wp @ e2, wp @ e1) / (2 * np.pi)
            rc = 0.5 + 0.5 * np.cos(2 * np.pi * ang * 16); m_ = sstep(4.9, 3.5, dist(pos, hnd)) > 0.01; rib_c = np.where(m_, rc, rib_c)
        rib = np.where(col > 0.01, rib_col, np.where(hem > 0.01, rib_hem, rib_c)); rib = rib ** 0.8
        el = np.maximum(sstep(7, 2, dist(pos, J['lowerarm_l'])), sstep(7, 2, dist(pos, J['lowerarm_r'])))
        # bolas de pilling: esferitas de ~0,8 mm, mas en codos y costados
        pil = gauss((fnoise(20, 0.30 * ppm) > 2.9).astype(np.float32), 0.20 * ppm); pil = np.clip(pil / max(pil.max(), 1e-6) * 1.4, 0, 1) * (0.5 + 0.8 * el)
        fib = sstep(1.1, 2.4, fnoise(60, 0.75)); halo = sstep(0.2, 1.8, fnoise(61, 1.6)) * 0.5
        jm = np.isin(idm, idof('jersey')); sn = dist(pos, J['lowerarm_l']); snag_c = pos[jm][np.argmin(np.abs(sn[jm] - 7))]
        sg = sstep(0.5, 0.1, np.sqrt((x - snag_c[0])**2 + (y - snag_c[1])**2 + ((z - snag_c[2]) * 0.25)**2) / 3)
        hk = kn * (1 - rb) + rib * rb; slv = sleeve.astype(np.float32)
        hj = hk * (0.75 + 0.35 * slv) * (1 - 0.2 * el) + 0.08 * pil + 0.015 * fib + 0.01 * n2 + 0.16 * sg * (np.abs(fnoise(30, 3)) > .8) - 0.035 * seam_arm - 0.025 * seam_ug
        ws2 = np.clip(gauss(slv, 0.8 * ppm), 0, 1); wb = np.clip(4 * ws2 * (1 - ws2), 0, 1)   # banda del cambio manga/torso: sin escalon de altura
        hj = hj * (1 - wb) + gauss(hj, 0.35 * ppm) * wb
        rowv = 0.14 * stv * (1 - rb)
        shade = (0.36 - 0.07 * slv) + (0.64 + 0.07 * slv) * hk
        ws = np.clip(gauss(slv, 0.5 * ppm), 0, 1)
        cavk = np.clip(gauss(hk, 4 * T / 2048) - hk, 0, None); cavk = np.clip(cavk / (np.percentile(cavk[jm], 98) + 1e-6), 0, 1)
        kao = kao + (1 - kao) * 0.5 * ws
        mult = (1 - 0.34 * cavk * ws) * shade * (1 + 0.20 * pil * .5 + 0.18 * halo * .5 + 0.15 * fib + rowv) * (1 + 0.12 * el) * (kao ** 0.6 * (1 - rb) + rb) * (1 - 0.07 * seam_arm - 0.06 * seam_ug)
        mult = mult * (1 - wb) + gauss(mult, 0.35 * ppm) * wb
        dirt = sstep(53, 48, z) * 0.18 + cuf * 0.22
        cj = col3('4C5560', 0.05 * n1 + 0.03 * n2 + 0.03 * n3 - dirt, mult)
        put('jersey', cj, hj, (0.97 - 0.04 * hk).astype(np.float32))
    elif atl == 1:
        # ---------- pantalon de cuti ----------
        idt = idof('trousers'); Pt = D['P'][np.isin(D['I'], idt)].reshape(-1, 3); zb = np.arange(0, 57.0, 1.0); fr = {}
        for side in (1, -1):
            cxs, cys, rs, zz_ = [], [], [], []
            for zc in zb:
                m = (Pt[:, 0] * side > 0) & (np.abs(Pt[:, 2] - zc) < 0.75)
                if m.sum() > 6:
                    px_, py_ = Pt[m, 0], Pt[m, 1]; cxm = (px_.max() + px_.min()) / 2; cym = (py_.max() + py_.min()) / 2
                    cxs.append(cxm); cys.append(cym); rs.append(np.hypot(px_ - cxm, py_ - cym).mean()); zz_.append(zc)
            fr[side] = (np.array(zz_), gf(np.array(cxs), 1.0), gf(np.array(cys), 1.0), gf(np.array(rs), 1.0))
        sgn = np.where(x >= 0, 1.0, -1.0)
        cxz = np.where(sgn > 0, np.interp(z, fr[1][0], fr[1][1]), np.interp(z, fr[-1][0], fr[-1][1]))
        cyz = np.where(sgn > 0, np.interp(z, fr[1][0], fr[1][2]), np.interp(z, fr[-1][0], fr[-1][2]))
        rlo = np.where(sgn > 0, np.interp(z, fr[1][0], fr[1][3]), np.interp(z, fr[-1][0], fr[-1][3]))
        phi = np.arctan2((x - cxz) * sgn, -(y - cyz)).astype(np.float32)       # 0 = delante, +pi/2 = lado exterior, +-pi = detras
        RREF = 4.5; a = (phi * RREF).astype(np.float32)
        PT = 0.4
        sa = a + 0.05 * fnoise(81, 1.2 * ppm); zw = z + 0.05 * fnoise(82, 1.2 * ppm)
        cid = np.floor(sa / PT); rid = np.floor(zw / PT); uw = (sa / PT) % 1; vw = (zw / PT) % 1
        over = ((cid + rid) % 2) == 0
        hwp = np.sin(np.pi * uw)**0.7; hfp = np.sin(np.pi * vw)**0.7
        hweave = np.where(over, 0.55 + 0.45 * hwp, 0.45 * hfp).astype(np.float32)
        tb = 1 + 0.07 * (hsh(cid, 3.0) - 0.5) + 0.05 * (hsh(rid, 5.0) - 0.5) + 0.03 * n2
        # raya unica de 3 mm: linea continua sobre un eje de pierna muy suavizado; ancho real = arco x radio local; el desgaste solo atenua el color
        frs = {sd_: (fr[sd_][0], gf(fr[sd_][1], 4.0, mode='nearest'), gf(fr[sd_][2], 4.0, mode='nearest'), gf(fr[sd_][3], 4.0, mode='nearest')) for sd_ in (1, -1)}
        ip = lambda k: np.where(sgn > 0, np.interp(z, frs[1][0], frs[1][k]), np.interp(z, frs[-1][0], frs[-1][k]))
        cxs_, cys_, rs_ = ip(1), ip(2), ip(3)
        phiS = np.arctan2((x - cxs_) * sgn, -(y - cys_)).astype(np.float32)
        tm_ = np.isin(idm, idof("trousers")).astype(np.float32); dS0 = ((phiS - 0.9) * rs_).astype(np.float32); dS = np.zeros_like(dS0)
        lab, nl = label(cov & (tm_ > 0.5)); print('  islas de pantalon (cov)', nl, flush=True)
        for li in range(1, nl + 1):
            mi = (lab == li).astype(np.float32)
            if mi.sum() < 200: continue
            bb = np.nonzero(mi.any(1))[0], np.nonzero(mi.any(0))[0]; r0_, r1_, c0_, c1_ = max(bb[0][0] - 100, 0), bb[0][-1] + 100, max(bb[1][0] - 100, 0), bb[1][-1] + 100
            mm = mi[r0_:r1_, c0_:c1_]; sm = gf(dS0[r0_:r1_, c0_:c1_] * mm, 30) / np.maximum(gf(mm, 30), 1e-3); dS[r0_:r1_, c0_:c1_] = np.where(mm > 0, sm, dS[r0_:r1_, c0_:c1_])
        dS = np.where(cov, dS, 0)
        dS = fillnear(dS, cov & (tm_ > 0.5))
        Sm = sstep(1.62, 1.38, np.abs(dS)).astype(np.float32)
        knee_f = np.exp(-((z - 28.5) / 4.0)**2) * sstep(1.4, 0.6, np.abs(phi)); hem_f = sstep(18, 10, z)
        wl = np.clip(0.08 + 0.35 * knee_f + 0.25 * hem_f + 0.05 * n3, 0, 0.9)
        run = np.floor((z + 7 * hsh(cid, 9.0)) / (1.5 + 4.5 * hsh(cid, 7.0))); worn = hsh(cid * 1.0, run + 2.0) < wl
        sv = Sm.astype(np.float32); wcol = (np.where(worn, 0.22, 0.0) + 0.0 * hweave).astype(np.float32)
        cot = hexc('6B6255')[None, None, :]; stp = hexc('4C5560')[None, None, :]
        stc = stp * (1 - wcol[..., None]) + cot * wcol[..., None]; stc = stc * (0.93 + 0.07 * hweave)[..., None]
        ct = cot * (1 - sv[..., None]) + stc * sv[..., None]
        ct = ct * (1 - 0.18 * sv[..., None]) * (tb * (0.97 + 0.03 * hweave) * (1 + 0.05 * n1 + 0.04 * n3))[..., None]
        # pliegues anchos y pocos (a mano, en altura -> normal)
        F = np.zeros_like(x); warp = lambda sd, k, f=2.2: k * fnoise(sd, f * ppm)
        wr = lambda ph: (np.mod(ph + np.pi, 2 * np.pi) - np.pi)
        ab = wr(phi - np.pi) * RREF; dz_ = z - 28.5; r_k = np.hypot(ab, dz_)
        for sg_, slopes, amps in ((1, (-0.7, -0.15, 0.4, 0.95), (1.0, 0.8, 0.9, 0.6)), (-1, (0.8, 0.25, -0.3, -0.85), (0.9, 0.7, 1.0, 0.55))):
            for k, am_ in zip(slopes, amps):
                dd = (dz_ - k * ab) / np.sqrt(1 + k * k) + warp(83, 0.4)
                F += 0.7 * am_ * np.exp(-(dd / 1.1)**2) * (ab * sg_ > 0.2) * sstep(8.5, 4.0, r_k) * sstep(0.2, 1.4, r_k) * (0.65 + 0.35 * np.clip(fnoise(84, 2.0 * ppm), -1, 1))
        for z0, tl, am_ in ((30.6, 0.6, 0.7), (26.3, -0.4, 0.55)):
            dd = z - z0 - tl * phi * 2.0 + warp(85, 0.5); F += am_ * np.exp(-(dd / 1.0)**2) * sstep(1.4, 0.7, np.abs(phi))
        for k, a_ref, z0, am_ in ((0.7, -6.0, 44.0, 0.6), (0.7, -6.0, 46.4, 0.5), (0.7, -6.0, 49.0, 0.4)):
            dd = ((z - z0) - k * (a - a_ref)) / np.sqrt(1 + k * k) + warp(86, 0.5)
            F += am_ * np.exp(-(dd / 1.1)**2) * sstep(38, 41, z) * sstep(2.2, 1.2, np.abs(phi + 0.8))
        msk = 0.4 + 0.6 * sstep(-0.3, 0.6, fnoise(87, 4 * ppm))
        for z0, am_ in ((9.6, 0.8), (12.1, 0.7), (14.9, 0.55)):
            dd = z - z0 - 0.18 * a + warp(88, 0.8, 3.0); F += am_ * np.exp(-(dd / 0.9)**2) * msk * sstep(17.5, 15.5, z) * sstep(7.5, 8.6, z)
        mud = sstep(17, 9, z) * (0.45 + 0.45 * (n1 * .5 + .5)); knw = np.exp(-((z - 28.5) / 2.8)**2) * (nrm[..., 1] < -0.2) * 0.12
        cavF = np.clip(gauss(F, 7 * T / 2048) - F, 0, None); cavF = np.clip(cavF / 0.25, 0, 1)
        ct = ct * (1 - 0.30 * cavF[..., None] + knw[..., None])
        ct = ct * (1 - 0.45 * mud[..., None]) + hexc('3A332B')[None, None, :] * (0.45 * mud[..., None])
        kr = J['calf_r']
        pm = (np.abs(x - kr[0]) < 4.0) & (np.abs(z - kr[2]) < 4.0) & (nrm[..., 1] < -0.25)
        edge = (np.abs(x - kr[0]) > 3.15) | (np.abs(z - kr[2]) > 3.15); dash = (((x + z) / 0.9) % 1 < 0.55)
        ct[pm] = hexc('2A211C') * (1 + 0.1 * n2[pm])[:, None]; th_ = pm & edge & dash; ct[th_] = hexc('8A7F6C')
        hh = 0.007 * hweave + 0.002 * n2 + F * (~pm) + 0.20 * pm + 0.07 * th_
        put('trousers', ct, hh, np.where(pm, .6, .93).astype(np.float32))
        f1, f2 = voro(5, 28); cr = sstep(1.6, 0.4, f2 - f1) * (n1 > 0.55)
        grain = fnoise(6, 1.6); fine = fnoise(8, 0.9)
        flex = ridge(y, [-6.6, -7.5, -8.4], 0.16, [1.0, 0.8, 0.6]) * sstep(0.3, 0.6, nrm[..., 2]) * (0.6 + 0.4 * np.clip(fnoise(44, 3 * T / 2048), -1, 1))
        wel = np.exp(-((z - 2.95) / 0.18)**2) * (z < 4.2); wdash = (((x + y) / 0.9) % 1 < 0.62)
        scuff = sstep(1.1, 2.0, np.abs(fnoise(45, 1.2 * T / 2048))) * sstep(-9.5, -12.5, y) * sstep(7.5, 4.0, z)
        cc = col3('2A211C', 0.16 * n1 + 0.06 * grain + 0.04 * fine - 0.25 * flex, 1 + 0.35 * scuff + 0.10 * sstep(8.4, 10.0, z))
        cc = cc * (1 - 0.38 * (cr * (1 - scuff))[..., None]) + hexc('6E5440')[None, None, :] * (0.38 * (cr * (1 - scuff))[..., None])
        cc = cc * (1 - (wel * wdash)[..., None]) + hexc('8A7F6C')[None, None, :] * (wel * wdash)[..., None]
        put('boots', cc, 0.05 * grain + 0.02 * fine - 0.10 * cr - 0.13 * flex + 0.06 * wel * wdash, (0.62 - 0.22 * scuff + 0.1 * n1 * .5).astype(np.float32))
        under = sstep(-0.3, -0.6, nrm[..., 2]); layers = np.exp(-(((z * 1.8) % 1 - 0.5) / 0.09)**2) * sstep(2.3, 2.6, z)
        sdash = np.exp(-((z - 1.7) / 0.14)**2) * ((((x + y) / 0.9) % 1) < 0.6) * (1 - under)
        tread = 0.5 + 0.5 * np.sin(2 * np.pi * y / 1.8 + 1.2 * np.sin(x * 0.9))
        side = col3('2A211C', 0.15 * n1 + 0.06 * n2, 1 - 0.30 * layers)
        felt = col3('4A4640', 0.12 * n3 + 0.06 * n2, 0.85 + 0.2 * tread - 0.15 * sstep(0, 1, n1))
        sc = side * (1 - under[..., None]) + felt * under[..., None]; sc = sc * (1 - sdash[..., None]) + hexc('8A7F6C')[None, None, :] * sdash[..., None]
        put('soles', sc, 0.08 * tread * under - 0.07 * layers + 0.06 * sdash + 0.03 * n2, np.where(under > .5, .96, .7).astype(np.float32))
        tw_l = 0.5 + 0.5 * np.sin(2 * np.pi * (x + y + z) / 0.5)
        put('lacing', col3('8A7F6C', 0.16 * n2 + 0.05 * n3, 0.82 + 0.18 * tw_l), 0.06 * tw_l, 0.95)
    cav = np.clip(gauss(H, 3 * T / 2048) - H, 0, None); cav = np.clip(cav / (cav.max() + 1e-6) * 3, 0, 1)
    AO = np.clip(1 - 0.55 * cav, 0, 1)
    nonm = Mt < 0.5; A = np.where(nonm[..., None], np.clip(A, 30 / 255, 240 / 255), np.clip(A, 0, 1))
    for _ in range(3):
        mx = A.max(2); mn = A.min(2); sat = (mx - mn) / np.maximum(mx, 1e-6); f = np.where(nonm & (sat > SMAX), SMAX / np.maximum(sat, 1e-6), 1.0)[..., None]
        lum = (A * np.array([.299, .587, .114], np.float32)).sum(2, keepdims=True); A = lum + (A - lum) * f
    A = np.where(nonm[..., None], np.clip(A, 30 / 255, 240 / 255), A)
    Nn_ = d5.to_normal(H, ppm, 0.8 if atl == 0 else 1.0); ORM = np.stack([AO, R, Mt], 2)
    A = fillnear(A, cov); Nn_ = fillnear(Nn_, cov); ORM = fillnear(ORM, cov)
    d5.save(tag + "_albedo", A); d5.save(tag + "_normal", Nn_); d5.save(tag + "_orm", ORM)
    valid = idm >= 0; mx = A.max(2); mn = A.min(2); sat = (mx - mn) / np.maximum(mx, 1e-6)
    st = dict(T=T, ppm=float(ppm), albedo_min=float(A[valid & nonm].min() * 255), albedo_max=float(A[valid & nonm].max() * 255), sat_max=float(sat[valid & nonm].max()))
    print(tag, st, flush=True); return st
if __name__ == "__main__":
    which = sys.argv[1:] or ['a', 'b']; S = {}
    for w in which: S[w] = build({'a': 0, 'b': 1}[w], w)
    json.dump(S, open("C:/Users/usuario/humano_lab/t5i2/i11b_stats_" + "_".join(which) + ".json", "w"), indent=1)
