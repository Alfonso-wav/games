# T-630.5i: genera i11_textures.py a partir de g4_textures.py (T-630.5g) con los cambios de clothes3. Uso: python -I i10_patch.py
G = "./art/source/3d/characters/_scripts/"
s = open(G + "T-630.5g/g4_textures.py", encoding="utf-8").read()
def rep(a, b):
    global s
    assert s.count(a) == 1, a
    s = s.replace(a, b)
rep('tiny_human_v3d_clothes2_"', 'tiny_human_v3d_clothes3_"')
rep('d5.D = np.load(W + "t6_tris.npz")', 'd5.D = np.load("C:/Users/usuario/humano_lab/t5i/t7_tris.npz")')
rep('open(W + "g4_stats_"', 'open("C:/Users/usuario/humano_lab/t5i/i11_stats_"')
# manga: mismo relieve y mas contraste que el pecho
rep("        hk = kn * (1 - rb) + rib * rb\n", "        hk = kn * (1 - rb) + rib * rb; slv = sleeve.astype(np.float32)\n")
rep("hj = 0.75 * hk * (1 - 0.4 * el) +", "hj = hk * (0.75 + 0.35 * slv) * (1 - 0.2 * el) +")
rep("shade = 0.36 + 0.64 * hk", "shade = (0.36 - 0.07 * slv) + (0.64 + 0.07 * slv) * hk")
# pantalon: tejido fino casi liso
rep("tb = 1 + 0.24 * (hsh(cid, 3.0) - 0.5) + 0.08 * (hsh(rid, 5.0) - 0.5) + 0.05 * n2", "tb = 1 + 0.07 * (hsh(cid, 3.0) - 0.5) + 0.05 * (hsh(rid, 5.0) - 0.5) + 0.03 * n2")
rep("hh = 0.018 * hweave + 0.015 * n2", "hh = 0.007 * hweave + 0.012 * n2")
rep("ct = ct * (1 - 0.18 * sv[..., None]) * (tb * (0.94 + 0.06 * hweave)", "ct = ct * (1 - 0.18 * sv[..., None]) * (tb * (0.97 + 0.03 * hweave)")
# pliegues anchos
rep("F += 0.55 * am_ * np.exp(-(dd / 0.75)**2)", "F += 0.7 * am_ * np.exp(-(dd / 1.1)**2)")
# raya: linea continua, ancho real 3 mm
a = s.index("        # raya unica de 3 mm"); b = s.index("        # pliegues anchos")
new = '''        # raya unica de 3 mm: linea continua sobre un eje de pierna muy suavizado; ancho real = arco x radio local; el desgaste solo atenua el color
        frs = {sd_: (fr[sd_][0], gf(fr[sd_][1], 4.0, mode='nearest'), gf(fr[sd_][2], 4.0, mode='nearest'), gf(fr[sd_][3], 4.0, mode='nearest')) for sd_ in (1, -1)}
        ip = lambda k: np.where(sgn > 0, np.interp(z, frs[1][0], frs[1][k]), np.interp(z, frs[-1][0], frs[-1][k]))
        cxs_, cys_, rs_ = ip(1), ip(2), ip(3)
        phiS = np.arctan2((x - cxs_) * sgn, -(y - cys_)).astype(np.float32)
        wob = 0.25 * fnoise(89, 2.0 * T / 2048)
        tm_ = np.isin(idm, idof("trousers")).astype(np.float32); dS = (phiS - 0.9) * rs_; dS = gf(dS * tm_, 30) / np.maximum(gf(tm_, 30), 1e-3) + wob
        Sm = sstep(1.62, 1.38, np.abs(dS)).astype(np.float32)
        knee_f = np.exp(-((z - 28.5) / 4.0)**2) * sstep(1.4, 0.6, np.abs(phi)); hem_f = sstep(18, 10, z)
        wl = np.clip(0.08 + 0.35 * knee_f + 0.25 * hem_f + 0.05 * n3, 0, 0.9)
        run = np.floor((z + 7 * hsh(cid, 9.0)) / (1.5 + 4.5 * hsh(cid, 7.0))); worn = hsh(cid * 1.0, run + 2.0) < wl
        sv = (Sm * np.where(worn, 0.78, 1.0) * (0.93 + 0.07 * hweave)).astype(np.float32)
        cot = hexc('6B6255')[None, None, :]; stp = hexc('4C5560')[None, None, :]
        ct = cot * (1 - sv[..., None]) + stp * sv[..., None]
        ct = ct * (1 - 0.18 * sv[..., None]) * (tb * (0.97 + 0.03 * hweave) * (1 + 0.05 * n1 + 0.04 * n3))[..., None]
'''
s = s[:a] + new + s[b:]
open(G + "T-630.5i/i11_textures.py", "w", encoding="utf-8").write(s); print("ok", len(s))
