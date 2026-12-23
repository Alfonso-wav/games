"""T-627: aplica la mascara de ropa (cloth_hit.npy de tento_T627_audit.py) a los mapas de densidad del pelo.
Python del sistema (numpy, scipy, Pillow). Reentrante: lee SIEMPRE los originales de art/source/2d/textures/_pre_T627/
y escribe en game/assets/textures/tento_v31/ (tento_t626_hairdens.png y R de tento_v31c_leg_density.png).
Uso: python tento_T627_bake.py [--hits <dir con cloth_hit.npy>] [--sigma 1.5] [--dil 1]"""
import sys, os, numpy as np
from PIL import Image
from scipy import ndimage as ndi
A = sys.argv[1:]
def opt(k, d): return type(d)(A[A.index(k) + 1]) if k in A else d
HITS = opt("--hits", "./art/source/3d/_previews/t627/_wip"); SIG = opt("--sigma", 1.5); DIL = opt("--dil", 1)
PRE = "./art/source/2d/textures/_pre_T627/"; DST = "./game/assets/textures/tento_v31/"
h = np.load(os.path.join(HITS, "cloth_hit.npy")); valid = np.load(os.path.join(HITS, "valid.npy"))
R = h.shape[0]; S = 2048
hit = (h > 0).astype(np.float32)
if DIL: hit = ndi.maximum_filter(hit, size=2 * DIL + 1)
hit = ndi.gaussian_filter(hit, SIG)
big = ndi.zoom(hit, S / R, order=1)
mask = 1.0 - np.clip(big * 1.6, 0.0, 1.0)            # 1 = pelo libre, 0 = bajo la prenda; borde suave de ~3 texeles
mask = mask * mask * (3 - 2 * mask)                   # smoothstep
Image.fromarray((mask * 255 + 0.5).astype(np.uint8), "L").save("./art/source/2d/textures/tento_t627_cloth_mask.png")
hd = np.asarray(Image.open(PRE + "tento_t626_hairdens.png").convert("L"), np.float32) / 255.0
hd2 = hd * mask
Image.fromarray((hd2 * 255 + 0.5).astype(np.uint8), "L").save(DST + "tento_t626_hairdens.png")
ld = np.asarray(Image.open(PRE + "tento_v31c_leg_density.png").convert("RGBA"), np.uint8).copy()
ld[..., 0] = (ld[..., 0].astype(np.float32) * mask + 0.5).astype(np.uint8)
Image.fromarray(ld, "RGBA").save(DST + "tento_v31c_leg_density.png")
print("mask media %.3f | densidad media %.4f -> %.4f | texeles con mask<0.5: %.2f %%" % (mask.mean(), hd[hd > 0].mean(), hd2[hd > 0].mean(), 100 * (mask < 0.5).mean()))
print("densidad perdida en texeles con pelo: %.2f %%" % (100 * (1 - hd2.sum() / hd.sum())))
