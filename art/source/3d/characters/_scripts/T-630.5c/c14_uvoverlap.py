# T-630.5c: solape de UV entre piezas del atlas C (boton, hilo, tirantes, peto) a partir de t5_tris.npz. Solo lectura.
import numpy as np
D = np.load("C:/Users/usuario/humano_lab/t5/t5_tris.npz"); names = list(D['names']); T = 1024
sel = np.where(D['A'] == 3)[0]; U = D['U'][sel]; I = D['I'][sel]
masks = {}
for i in sorted(set(I.tolist())):
    m = np.zeros((T, T), bool)
    for t in np.where(I == i)[0]:
        c = U[t, :, 0] * T; r = (1 - U[t, :, 1]) * T
        gc, gr = np.meshgrid(np.arange(int(c.min()), int(c.max()) + 1) + .5, np.arange(int(r.min()), int(r.max()) + 1) + .5)
        den = (r[1] - r[2]) * (c[0] - c[2]) + (c[2] - c[1]) * (r[0] - r[2])
        if abs(den) < 1e-9: continue
        w0 = ((r[1] - r[2]) * (gc - c[2]) + (c[2] - c[1]) * (gr - r[2])) / den; w1 = ((r[2] - r[0]) * (gc - c[2]) + (c[0] - c[2]) * (gr - r[2])) / den; w2 = 1 - w0 - w1
        ok = (w0 >= 0) & (w1 >= 0) & (w2 >= 0); rr, cc = np.nonzero(ok); rr = rr + int(r.min()); cc = cc + int(c.min()); k = (rr < T) & (cc < T) & (rr >= 0) & (cc >= 0); m[rr[k], cc[k]] = True
    if not m.any(): print(names[i], "vacio"); continue
    masks[names[i]] = m; print(names[i], "px", int(m.sum()), "uv bbox rows", np.where(m.any(1))[0][[0, -1]].tolist(), "cols", np.where(m.any(0))[0][[0, -1]].tolist())
ks = list(masks)
for a in range(len(ks)):
    for b in range(a + 1, len(ks)):
        o = int((masks[ks[a]] & masks[ks[b]]).sum())
        if o: print("SOLAPE", ks[a], ks[b], o, "px")
