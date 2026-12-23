# T-630.5i2: aplica los cambios a la copia de i11_textures.py (comprueba que cada reemplazo ocurre exactamente una vez)
s = open("i11_textures.py", encoding="utf8").read()
def rep(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:60]); s = s.replace(a, b)
rep("# T-630.5g paso 4:", "# T-630.5i2 (copia de i11 de 5i): raster propio con mascara 'cov' y relleno al vecino mas cercano de normal/albedo/ORM (sin saltos de gradiente en los bordes de isla),\n#  raya sin ruido de alta frecuencia y suavizada por isla, pantalon sin ruido fino en la altura, punto de la manga con ranura en el albedo.\n# T-630.5g paso 4:")
rep("from scipy.ndimage import gaussian_filter as gf, map_coordinates", "from scipy.ndimage import gaussian_filter as gf, map_coordinates, distance_transform_edt, label")
rep("W = \"C:/Users/usuario/humano_lab/t5g/\"", """W = "C:/Users/usuario/humano_lab/t5g/"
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
    idx = distance_transform_edt(~cov, return_distances=False, return_indices=True); return arr[idx[0], idx[1]]""")
rep("idm, pos, nrm, aux, ppm, area, areas = d5.raster(atl)", "idm, pos, nrm, aux, ppm, area, areas, cov = raster2(atl)")
# --- pantalon: raya
rep("        wob = 0.25 * fnoise(89, 2.0 * T / 2048)\n", "")
rep("""dS = (phiS - 0.9) * rs_; dS = gf(dS * tm_, 30) / np.maximum(gf(tm_, 30), 1e-3) + wob""",
"""dS0 = ((phiS - 0.9) * rs_).astype(np.float32); dS = np.zeros_like(dS0)
        lab, nl = label(cov & (tm_ > 0.5)); print('  islas de pantalon (cov)', nl, flush=True)
        for li in range(1, nl + 1):
            mi = (lab == li).astype(np.float32)
            if mi.sum() < 200: continue
            bb = np.nonzero(mi.any(1))[0], np.nonzero(mi.any(0))[0]; r0_, r1_, c0_, c1_ = max(bb[0][0] - 100, 0), bb[0][-1] + 100, max(bb[1][0] - 100, 0), bb[1][-1] + 100
            mm = mi[r0_:r1_, c0_:c1_]; sm = gf(dS0[r0_:r1_, c0_:c1_] * mm, 30) / np.maximum(gf(mm, 30), 1e-3); dS[r0_:r1_, c0_:c1_] = np.where(mm > 0, sm, dS[r0_:r1_, c0_:c1_])
        dS = np.where(cov, dS, 0)
        dS = fillnear(dS, cov & (tm_ > 0.5))""")
rep("sv = (Sm * np.where(worn, 0.78, 1.0) * (0.93 + 0.07 * hweave)).astype(np.float32)", "sv = Sm.astype(np.float32); wcol = (np.where(worn, 0.22, 0.0) + 0.0 * hweave).astype(np.float32)")
rep("cot = hexc('6B6255')[None, None, :]; stp = hexc('4C5560')[None, None, :]\n        ct = cot * (1 - sv[..., None]) + stp * sv[..., None]\n        ct = ct * (1 - 0.18 * sv[..., None])",
    "cot = hexc('6B6255')[None, None, :]; stp = hexc('4C5560')[None, None, :]\n        stc = stp * (1 - wcol[..., None]) + cot * wcol[..., None]; stc = stc * (0.93 + 0.07 * hweave)[..., None]\n        ct = cot * (1 - sv[..., None]) + stc * sv[..., None]\n        ct = ct * (1 - 0.18 * sv[..., None])")
rep("hh = 0.007 * hweave + 0.012 * n2 + F * (~pm)", "hh = 0.007 * hweave + 0.002 * n2 + F * (~pm)")
# --- manga: ranura en el albedo
rep("        mult = shade * (", """        ws = np.clip(gauss(slv, 0.5 * ppm), 0, 1)
        cavk = np.clip(gauss(hk, 4 * T / 2048) - hk, 0, None); cavk = np.clip(cavk / (np.percentile(cavk[jm], 98) + 1e-6), 0, 1)
        kao = kao + (1 - kao) * 0.5 * ws
        mult = (1 - 0.34 * cavk * ws) * shade * (""")
# --- salida con relleno de bordes
rep("""    d5.save(tag + "_albedo", A); d5.save(tag + "_normal", d5.to_normal(H, ppm, 0.8 if atl == 0 else 1.0)); d5.save(tag + "_orm", np.stack([AO, R, Mt], 2))""",
"""    Nn_ = d5.to_normal(H, ppm, 0.8 if atl == 0 else 1.0); ORM = np.stack([AO, R, Mt], 2)
    A = fillnear(A, cov); Nn_ = fillnear(Nn_, cov); ORM = fillnear(ORM, cov)
    d5.save(tag + "_albedo", A); d5.save(tag + "_normal", Nn_); d5.save(tag + "_orm", ORM)""")
rep("i11_stats_", "i11b_stats_"); rep("humano_lab/t5i/i11b", "humano_lab/t5i2/i11b")
open("i11_textures.py", "w", encoding="utf8").write(s); print("ok")
