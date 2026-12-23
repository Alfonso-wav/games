# T-630.5b: quita del peto el tajo diagonal (grieta recta pintada en clothes_c: surco profundo en el normal + linea clara en el albedo).
# Ajusta una recta (RANSAC) a la grieta en la zona UV del tajo y la rellena con cuero copiado de un desplazamiento perpendicular.
import numpy as np, sys
from PIL import Image, ImageFilter
T = "./art/source/2d/textures/"; N = 3072
PAD = 70; X0, X1, Y0, Y1 = 1930, 2130, 2740, 2900          # caja en px (x, y desde arriba) alrededor del tajo
alb = np.asarray(Image.open(T + "tiny_human_v3b_clothes_c_albedo.png").convert("RGB")).astype(np.float32)
nor = np.asarray(Image.open(T + "tiny_human_v3b_clothes_c_normal.png").convert("RGB")).astype(np.float32)
orm = np.asarray(Image.open(T + "tiny_human_v3b_clothes_c_orm.png").convert("RGB")).astype(np.float32)
# firma de la grieta en el normal: desviacion fuerte del vector plano (128,128) filtrada a paso alto
dev = np.hypot(nor[..., 0] - 128, nor[..., 1] - 128)
sub = dev[Y0:Y1, X0:X1]; print("dev caja p50 %.1f p95 %.1f p99 %.1f max %.1f" % tuple(np.percentile(sub, [50, 95, 99, 100])))
ys, xs = np.nonzero(sub > np.percentile(sub, 99.0)); P = np.c_[xs + X0, ys + Y0].astype(np.float64)
rng = np.random.default_rng(3); best = (0, None)
for _ in range(4000):
    i, j = rng.choice(len(P), 2, replace=False); d = P[j] - P[i]; L = np.hypot(*d)
    if L < 40: continue
    n = np.array([-d[1], d[0]]) / L; dist = np.abs((P - P[i]) @ n); k = int((dist < 2.0).sum())
    if k > best[0]: best = (k, (P[i], d / L, n))
k, (p0, t, n) = best; dist = np.abs((P - p0) @ n); inl = P[dist < 2.0]; s = (inl - p0) @ t
print("inliers", k, "de", len(P), "extension px", s.min().round(1), s.max().round(1), "dir", t.round(3))
a = p0 + t * (s.min() - 4); b = p0 + t * (s.max() + 52)
yy, xx = np.mgrid[0:N, 0:N] if False else (None, None)
# mascara de banda alrededor del segmento ab (solo en la caja), semiancho 6 px con borde suave
sy, sx = np.mgrid[Y0 - PAD:Y1 + PAD, X0 - PAD:X1 + PAD].astype(np.float32)
v = np.stack([sx - a[0], sy - a[1]], -1); ab = b - a; u = np.clip((v @ ab) / (ab @ ab), 0, 1)
dd = np.hypot(v[..., 0] - u * ab[0], v[..., 1] - u * ab[1]); m = np.clip((8.0 - dd) / 2.5, 0, 1)
off = (n * 26).round().astype(int)  # desplazamiento perpendicular (px) del que se copia el cuero limpio
def fix(arr):
    out = arr.copy(); ya, yb, xa, xb = Y0 - PAD, Y1 + PAD, X0 - PAD, X1 + PAD
    src = arr[ya + off[1]:yb + off[1], xa + off[0]:xb + off[0]]; dst = arr[ya:yb, xa:xb]
    out[ya:yb, xa:xb] = dst * (1 - m[..., None]) + src * m[..., None]; return out
for nm, arr in (("albedo", alb), ("normal", nor), ("orm", orm)):
    Image.fromarray(fix(arr).clip(0, 255).astype(np.uint8)).save(T + "tiny_human_v3c_clothes_c_%s.png" % nm); print("escrito", nm)
# hoja antes/despues de la caja (x3)
def crop(arr): return Image.fromarray(arr[Y0 - PAD:Y1 + PAD, X0 - PAD:X1 + PAD].clip(0, 255).astype(np.uint8)).resize(((X1 - X0 + 2 * PAD) * 3, (Y1 - Y0 + 2 * PAD) * 3), Image.LANCZOS)
fa, fn = fix(alb), fix(nor); w, h = crop(nor).size; sh = Image.new("RGB", (w * 4, h))
for i, im in enumerate((crop(nor), crop(fn), crop(alb), crop(fa))): sh.paste(im, (i * w, 0))
sh.save("C:/Users/usuario/humano_lab/t5b/slash_before_after.png"); print(sh.size)
