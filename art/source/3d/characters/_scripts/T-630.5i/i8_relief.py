# T-630.5i: mide el relieve (desviacion del mapa de normales) y el brillo del albedo en manga / torso / antebrazo. Uso: python -I i8_relief.py <prefijo_a> [t7|t6]
import sys, numpy as np
from PIL import Image, ImageDraw
pre = sys.argv[1]; src = sys.argv[2] if len(sys.argv) > 2 else "t7"
D = np.load(("C:/Users/usuario/humano_lab/t5i/t7_tris.npz" if src == "t7" else "C:/Users/usuario/humano_lab/t5g/t6_tris.npz"), allow_pickle=True); names = list(D['names'])
n = np.asarray(Image.open(pre + "_a_normal.png").convert('RGB'), np.float32) / 255 * 2 - 1; al = np.asarray(Image.open(pre + "_a_albedo.png").convert('RGB'), np.float32) / 255
T = n.shape[0]; ij = names.index('outfit_jersey'); sel = D['I'] == ij; P = D['P'][sel]; U = D['U'][sel]; c = P.mean(1)
J = {'l': ((9.655, -1.097, 76.485), (18.814, -1.143, 66.23), (25.74, -10.408, 59.177))}
reg = {}
reg['torso'] = np.abs(c[:, 0]) < 9
for sd in (1, -1):
    a, e, h = [np.array((p[0] * sd, p[1], p[2])) for p in J['l']]
    for nm, p0, p1, lo, hi in (('brazo', a, e, .2, .8), ('antebrazo', e, h, .2, .75), ('puno', e, h, .75, 1.0)):
        ab = p1 - p0; L = np.linalg.norm(ab); u = ab / L; t = (c - p0) @ u / L; d = np.linalg.norm((c - p0) - ((c - p0) @ u)[:, None] * u, axis=1)
        reg["%s_%s" % (nm, 'L' if sd > 0 else 'R')] = (c[:, 0] * sd > 12) & (t > lo) & (t < hi) & (d < 7)
for k, m in reg.items():
    im = Image.new('L', (T, T), 0); dr = ImageDraw.Draw(im)
    for u in U[m]: dr.polygon([(float(q[0]) * T, (1 - float(q[1])) * T) for q in u], fill=255)
    mk = np.asarray(im) > 0; mk = mk & (np.asarray(Image.fromarray(np.uint8(mk * 255)).resize((T, T))) > 0)
    nx = n[..., 0][mk]; ny = n[..., 1][mk]; print("%-12s tris %4d  texels %7d  relieve(std nx,ny) %.3f  albedo medio %.3f  std albedo %.3f" % (k, m.sum(), mk.sum(), float(np.sqrt(nx.var() + ny.var())), float(al[mk].mean()), float(al[mk].mean(1).std())))
