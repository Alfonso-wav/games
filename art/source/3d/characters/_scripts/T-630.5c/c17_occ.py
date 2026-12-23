# T-630.5c: ocupacion del atlas C (rejilla 32x32, # = >5 % ocupado) y formato del npz. Solo lectura.
import numpy as np
D = np.load("C:/Users/usuario/humano_lab/t5/t5_tris.npz")
for k in D.files: print(k, D[k].shape, D[k].dtype)
sel = np.where(D['A'] == 3)[0]; U = D['U'][sel]; T = 512; occ = np.zeros((T, T), bool)
for t in range(len(sel)):
    c = U[t, :, 0] * T; r = (1 - U[t, :, 1]) * T
    gc, gr = np.meshgrid(np.arange(int(c.min()), int(c.max()) + 1) + .5, np.arange(int(r.min()), int(r.max()) + 1) + .5)
    den = (r[1] - r[2]) * (c[0] - c[2]) + (c[2] - c[1]) * (r[0] - r[2])
    if abs(den) < 1e-9: continue
    w0 = ((r[1] - r[2]) * (gc - c[2]) + (c[2] - c[1]) * (gr - r[2])) / den; w1 = ((r[2] - r[0]) * (gc - c[2]) + (c[0] - c[2]) * (gr - r[2])) / den; w2 = 1 - w0 - w1
    ok = (w0 >= 0) & (w1 >= 0) & (w2 >= 0); rr, cc = np.nonzero(ok); rr = rr + int(r.min()); cc = cc + int(c.min()); k = (rr < T) & (cc < T) & (rr >= 0) & (cc >= 0); occ[rr[k], cc[k]] = True
g = 32; cell = T // g
for j in range(g): print("".join("#" if occ[j*cell:(j+1)*cell, i*cell:(i+1)*cell].mean() > 0.05 else "." for i in range(g)), " v=%.2f" % (1 - (j + .5) / g))
print("ocupado total", round(float(occ.mean()), 3))
# mayor cuadrado libre (sin ningun pixel ocupado, con margen 6 px)
from scipy.ndimage import binary_dilation
fr = ~binary_dilation(occ, iterations=6); best = (0, 0, 0)
ii = np.cumsum(np.cumsum(fr, 0), 1)
for s in range(260, 40, -4):
    f = False
    for y in range(0, T - s, 4):
        for x in range(0, T - s, 4):
            tot = ii[y+s-1, x+s-1] - (ii[y-1, x+s-1] if y else 0) - (ii[y+s-1, x-1] if x else 0) + (ii[y-1, x-1] if x and y else 0)
            if tot == s * s: best = (s, x, y); f = True; break
        if f: break
    if f: break
print("mayor cuadrado libre (px en 512): lado %d x %d y %d => UV u[%.3f,%.3f] v(top)[%.3f,%.3f]" % (best[0], best[1], best[2], best[1]/T, (best[1]+best[0])/T, best[2]/T, (best[2]+best[0])/T))
