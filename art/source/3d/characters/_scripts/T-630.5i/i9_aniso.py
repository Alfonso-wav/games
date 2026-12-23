# T-630.5i: anisotropia del UV (px/mm en cada direccion) por region de la manga. Uso: python -I i9_aniso.py
import numpy as np
D = np.load("C:/Users/usuario/humano_lab/t5i/t7_tris.npz", allow_pickle=True); names = list(D['names']); sel = D['I'] == names.index('outfit_jersey')
P = D['P'][sel]; U = D['U'][sel] * 2048; c = P.mean(1)
J = ((9.655, -1.097, 76.485), (18.814, -1.143, 66.23), (25.74, -10.408, 59.177))
def aniso(m):
    out = []
    for p, u in zip(P[m], U[m]):
        E = np.stack([p[1] - p[0], p[2] - p[0]], 1); F = np.stack([u[1] - u[0], u[2] - u[0]], 1)
        if abs(np.linalg.det(F)) < 1e-3: continue
        Jm = F @ np.linalg.pinv(E)   # 3D->UV(px) sobre el plano del triangulo (2x3)
        s = np.linalg.svd(Jm, compute_uv=False)
        if s.min() > 1e-3: out.append((s.max(), s.min()))
    a = np.array(out); return len(a), np.median(a[:, 0]), np.median(a[:, 1]), np.median(a[:, 0] / a[:, 1]), np.percentile(a[:, 0] / a[:, 1], 90)
for nm, p0, p1, lo, hi in (('brazo', J[0], J[1], .2, .8), ('antebrazo', J[1], J[2], .2, .75), ('puno', J[1], J[2], .75, 1.0)):
    p0 = np.array(p0); p1 = np.array(p1); ab = p1 - p0; L = np.linalg.norm(ab); u = ab / L; t = (c - p0) @ u / L; d = np.linalg.norm((c - p0) - ((c - p0) @ u)[:, None] * u, axis=1)
    m = (c[:, 0] > 12) & (t > lo) & (t < hi) & (d < 7); print(nm, "n,smax,smin(px/mm),mediana ratio,p90 ratio: %d %.1f %.1f %.2f %.2f" % aniso(m))
m = (np.abs(c[:, 0]) < 9) & (c[:, 2] > 56) & (c[:, 2] < 80); print("torso", "%d %.1f %.1f %.2f %.2f" % aniso(m))
