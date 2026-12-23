import re
p = "./art/source/3d/characters/_scripts/T-630.5e/h3_hair.py"
s = open(p, encoding="utf-8").read()
s = s.replace("N_BROW, N_BEARD, N_SCALP = 82, 1350, 1950", "N_BROW, N_BEARD, N_SCALP = 82, 1300, 4900")
s = s.replace("def strands(R, N, D, L, W, lift, col, nseg, tipjit=0.12):", "def strands(R, N, D, L, W, lift, col, nseg, tipjit=0.12, pull=0.0):")
s = s.replace("tip = adv(p0, a0, L) + B * (L * tipjit * rng.normal(0, 1, n))[:, None]", "tip = adv(p0, a0, L) + B * (L * tipjit * rng.normal(0, 1, n))[:, None] - N * (pull * L)[:, None]")
s = s.replace("L = 2.0 + 0.9 * rng.random(n) + 1.3 * smn(90.5, 87.6, Ph[:, 2]); W = rng.uniform(0.085, 0.12, n); lift = np.radians(rng.uniform(9, 20, n))",
 "L = 0.95 + 0.7 * rng.random(n) + 1.0 * smn(90.5, 87.6, Ph[:, 2]); W = rng.uniform(0.075, 0.105, n); lift = np.radians(rng.uniform(4, 10, n)); pl = rng.uniform(0.10, 0.25, n)")
s = s.replace("col = np.where(rng.random(n) < 0.06,", "col = np.where(rng.random(n) < 0.035,")
s = s.replace("strands(Ph, Nh, D, L, W, lift, col, 3, 0.14)", "strands(Ph, Nh, D, L, W, lift, col, 1, 0.10, pl)")
s = s.replace("sel = thin(Ph, 0.16, N_SCALP)", "sel = thin(Ph, 0.10, N_SCALP)")
# flujo peinado: hacia atras y abajo, menos radial
s = s.replace("dr = np.stack([Ph[:, 0] * 0.7, 0.8 + 0.12 * (Ph[:, 1] - Wp[1]), (Ph[:, 2] - Wp[2]) * 0.9 - 0.15], 1) + rng.normal(0, 0.16, (n, 3))",
 "dr = np.stack([Ph[:, 0] * 0.35, 0.9 + 0.10 * (Ph[:, 1] - Wp[1]), (Ph[:, 2] - Wp[2]) * 0.6 - 0.25], 1) + rng.normal(0, 0.12, (n, 3))")
open(p, "w", encoding="utf-8").write(s)
