import bpy, sys, numpy as np
sys.path.insert(0, "./art/source/3d/characters/_scripts/T-630.5j")
from e_common import *
bpy.ops.wm.open_mainfile(filepath=CH + "/tiny_human_v3d_head2.blend")
body = bpy.data.objects["TinyHuman_body"]; C = make_ctx(body); V = C["V"]
print("crown", C["crown"], "hcy", C["hcy"], "ear_top", C["ear_top"])
m = V[:, 2] > 85; P = V[m]; D = hair_density2(P, C)
for side in (-1, 1):
    print("lado", "der" if side < 0 else "izq")
    sel = (P[:, 0] * side > 2.5)
    for y0 in np.arange(C["hcy"] - 7, C["hcy"] + 4, 1.0):
        s2 = sel & (P[:, 1] >= y0) & (P[:, 1] < y0 + 1.0)
        if s2.sum() == 0: continue
        zz = P[s2, 2]; dd = D[s2]; ok = dd > 0.28
        print(f"y {y0 - C['hcy']:+.1f} n {s2.sum():3d}  z_min_hair {zz[ok].min() if ok.any() else float('nan'):.2f}  zmax {zz.max():.2f}")
