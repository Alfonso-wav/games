import numpy as np
D = np.load("C:/Users/usuario/humano_lab/t5i/t7_tris.npz", allow_pickle=True); names = list(D['names']); P = D['P']; U = D['U']; I = D['I']
def area3(P): return 0.5 * np.linalg.norm(np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]), axis=1)
def area2(U): return 0.5 * np.abs((U[:, 1, 0] - U[:, 0, 0]) * (U[:, 2, 1] - U[:, 0, 1]) - (U[:, 2, 0] - U[:, 0, 0]) * (U[:, 1, 1] - U[:, 0, 1]))
a3 = area3(P); a2 = area2(U) * 2048 * 2048; ppm = np.sqrt(a2 / np.maximum(a3, 1e-9))
for nm in ('outfit_jersey', 'outfit_trousers'):
    m = I == names.index(nm); c = P[m].mean(1); r = ppm[m]
    print(nm, "px/mm medio", r.mean().round(2), "percentiles 5/50/95", np.percentile(r, [5, 50, 95]).round(1))
    if nm == 'outfit_jersey':
        for side in (1, -1):
            s = (c[:, 0] * side > 14); print("  manga", side, "tris", s.sum(), "px/mm mediana", np.median(r[s]).round(2), "5/95", np.percentile(r[s], [5, 95]).round(1))
        s = (np.abs(c[:, 0]) < 9); print("  torso tris", s.sum(), "px/mm", np.median(r[s]).round(2))
        # radio de la manga a lo largo del brazo (mm): distancia al eje del segmento
        J = {'l': ((9.655, -1.097, 76.485), (18.814, -1.143, 66.23), (25.74, -10.408, 59.177))}
        for sd in (1, -1):
            a, e, h = [np.array((p[0] * sd, p[1], p[2])) for p in J['l']]
            for nm2, p0, p1 in (('brazo', a, e), ('antebrazo', e, h)):
                ab = p1 - p0; L = np.linalg.norm(ab); u = ab / L; V = c[(c[:, 0] * sd > 12)]; t = (V - p0) @ u; d = np.linalg.norm((V - p0) - t[:, None] * u, axis=1)
                for lo in np.linspace(0.1, 0.9, 5):
                    mm = np.abs(t / L - lo) < 0.08; 
                    if mm.any(): print("   ", sd, nm2, "t=%.1f" % lo, "radio mm", np.median(d[mm]).round(2), "n", mm.sum())
