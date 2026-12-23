import re
p = "./art/source/3d/characters/_scripts/T-630.5d/d5_textures.py"
s = open(p, encoding="utf-8").read()
s = s.replace('W = "C:/Users/usuario/humano_lab/t5/"', 'W = "C:/Users/usuario/humano_lab/t5d/"')
s = s.replace('tiny_human_v3b_"', 'tiny_human_v3d_clothes_"')
old = "hs = (np.abs(nrm[..., 1]) >= np.abs(nrm[..., 0])).astype(np.float32); hs = gauss(hs, 1.2); kn = hs * stitch_v(x, z, 10) + (1 - hs) * stitch_v(y, z, 12)"
new = '''FK = 2.0 / 1.8   # punto de 1.8 mm: ~12 columnas en el pecho; misma escala en mangas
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
        kn_a = stitch_v(a_ar * FK, -a_al * FK, 20); am = sstep(6.4, 5.6, best_d); kn = am * kn_a + (1 - am) * kn_t'''
assert old in s; s = s.replace(old, new)
s = s.replace("[28.5 + 1.15 * k for k in range(-2, 3)], 0.40, [1 - 0.28 * abs(k) for k in range(-2, 3)]) * (1 - sstep(5.5, 7.5, np.abs(z - 28.5)))",
              "[25.6, 27.5, 29.4, 28.3, 27.2, 30.8], 0.45, [1.0, 1.0, 0.9, 0.5, 0.5, 0.5]) * (1 - sstep(5.5, 7.5, np.abs(z - 28.0)))")
s = s.replace("[9.8 + 1.15 * k for k in range(4)], 0.36, [1 - 0.18 * k for k in range(4)])", "[10.2, 13.4, 16.4], 0.40, [1.0, 0.9, 0.8])")
# tirantes: puntada transversal y remache en los extremos
old2 = "cc = cc * (1 - st[..., None]) + hexc('8A7F6C')[None, None, :] * st[..., None] * (0.9 + 0.1 * n2)[..., None]"
new2 = old2 + '''
            if key == 'strap':
                ey = aux[..., 1]; rv = aux[..., 2]
                tst = np.exp(-(((ey - 4.0) % 0.0001 + 0) * 0)) * 0
                cc = cc * (1 - 0.9 * sstep(0.2, 0.7, rv)[..., None]) + hexc('7A7B78')[None, None, :] * (0.9 * sstep(0.2, 0.7, rv))[..., None]'''
assert old2 in s; s = s.replace(old2, new2)
open(p, "w", encoding="utf-8").write(s); print("ok")
