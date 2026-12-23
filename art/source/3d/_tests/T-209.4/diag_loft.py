"""Diagnostico del loft ojo-mejilla: rugosidad (2a diferencia en z y en angulo) de y en la cara frontal. Uso: -- [fichero_build]"""
import sys, numpy as np
src = open("./art/source/3d/characters/_scripts/orox_v3_build.py", encoding="utf-8").read().split("\n")
cut = [i for i, l in enumerate(src) if l.startswith("flat = np.concatenate")][0]
exec("\n".join(src[:cut]))
def roughness(rings):
    Y = np.array([r[:, 1] for r in rings]); X = np.array([r[:, 0] for r in rings]); Z = np.array([r[0, 2] for r in rings])
    sel = (Z > 1.0) & (Z < 1.30)
    out = {}
    d2z = np.abs(Y[2:] - 2*Y[1:-1] + Y[:-2])[:, :]
    zz = Z[1:-1]
    m = (zz > 1.02) & (zz < 1.28)
    # regiones por |x|
    for lo, hi in [(0.02, 0.10), (0.10, 0.15), (0.15, 0.20), (0.20, 0.30)]:
        xs = np.abs(X[1:-1])
        mk = m[:, None] & (xs > lo) & (xs < hi) & (Y[1:-1] < CY + .02)
        out["x%.2f-%.2f" % (lo, hi)] = (round(float(d2z[mk].max()) * 1000, 3), round(float(d2z[mk].mean()) * 1000, 3), int(mk.sum())) if mk.any() else None
    return out
print("PRE carve  (max, mean mm d2z):", roughness(rings))
flat = np.concatenate(rings)
for ex in (EX, -EX):
    yn, rn = carve(flat, ex)
    mm = (rn < 2.5) & (flat[:, 1] < CY + .02) & (np.sign(flat[:, 0]) == np.sign(ex)) & (np.abs(flat[:, 0]) > 0.02)
    flat[mm, 1] = yn[mm]
r2 = [flat[i * NS:(i + 1) * NS].copy() for i in range(len(zs))]
print("POST carve:", roughness(r2))
