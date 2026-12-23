# T-630.5g paso 1: pieza repetible de PUNTO LISO (jersey de media) modelada con HEBRAS, no con formula en 3D.
# Cada punto = dos patas en V; cada pata es un tubo (capsula de seccion elipsoidal) sobre una curva, con torsion de hilo.
# Tile de 2x2 puntos periodico. Salida: tile_knit.npz (H altura en unidades de ancho de columna; AO) + vista previa tile_knit_prev.png
# Uso (Python del sistema): python g1_knit_tile.py <dir_lab>
import numpy as np, sys
from PIL import Image
from scipy.interpolate import CubicSpline
W = sys.argv[1] if len(sys.argv) > 1 else "C:/Users/usuario/humano_lab/t5g/"
PPU = 192                      # px por ancho de columna
HR = 0.78125                   # alto de fila / ancho de columna (punto de media)
NC, NR = 2, 2
TW, TH = int(NC * PPU), int(round(NR * HR * PPU))
rng = np.random.default_rng(7)
X, Y = np.meshgrid((np.arange(TW) + .5) / PPU, (np.arange(TH) + .5) / PPU)   # unidades de columna
PER = np.array([NC, NR * HR])
def leg_curve(side, jit):
    # puntos de la pata en coordenadas locales (x en columnas, y en filas) desde el apice
    p = np.array([[0.00, 0.00], [-0.10, 0.30], [-0.20, 0.64], [-0.27, 0.96], [-0.30, 1.20], [-0.28, 1.40]])
    p = p * np.array([side, -1.0]) + jit
    t = np.linspace(0, 1, len(p)); cs = CubicSpline(t, p, axis=0); tt = np.linspace(0, 1, 24)
    return cs(tt)
def strand(P0, pts, r0, phase, H, sd=1):
    """suma (max) la altura de una hebra: pts en unidades (col, fila*HR), P0 origen."""
    pts = pts * np.array([1.0, HR]) + P0
    seg_a = pts[:-1]; seg_b = pts[1:]; L = np.linalg.norm(seg_b - seg_a, axis=1); cum = np.concatenate(([0], np.cumsum(L)))
    best = np.full(X.shape, 9.0, np.float32); bt = np.zeros(X.shape, np.float32); bs = np.zeros(X.shape, np.float32)
    for k in range(len(seg_a)):
        for ox in (-1, 0, 1):
            for oy in (-1, 0, 1):
                a = seg_a[k] + np.array([ox * NC, oy * NR * HR]); b = seg_b[k] + np.array([ox * NC, oy * NR * HR]); ab = b - a
                px = X - a[0]; py = Y - a[1]; tq = np.clip((px * ab[0] + py * ab[1]) / (ab @ ab), 0, 1)
                dx = px - tq * ab[0]; dy = py - tq * ab[1]; d = np.hypot(dx, dy); sg = np.sign(dx * (-ab[1]) + dy * ab[0])
                m = d < best; best = np.where(m, d, best); bt = np.where(m, (cum[k] + tq * L[k]) / cum[-1], bt); bs = np.where(m, sg * d, bs)
    sm = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
    r = r0 * (1 - 0.18 * sm(0.70, 1.0, bt) - 0.10 * sm(0.0, 0.12, 1 - bt) * 0)
    zc = 0.30 - 0.12 * sm(0.55, 1.0, bt) + 0.04 * sm(0.0, 0.15, bt)
    q = np.clip(1 - (best / r) ** 2, 0, 1); body = np.sqrt(q)
    # torsion de hilo (2 cabos): estrias oblicuas a lo largo de la hebra
    tw = np.sin(2 * np.pi * (bt * cum[-1] / 0.13 + 0.55 * sd * bs / r0) + phase)
    h = (zc + 0.78 * r * body) * (best < r) + 0.009 * tw * body * (best < r) * (1 - 0.6 * sm(0.55, 1.0, bt))
    return np.where(best < r, h, 0.0).astype(np.float32)
H = np.full(X.shape, 0.07, np.float32)
for c in range(NC):
    for r_ in range(NR):
        jit = rng.normal(0, 0.012, 2); rr = 0.265 * (1 + rng.normal(0, 0.03))
        P0 = np.array([c + 0.5 + rng.normal(0, 0.01), r_ * HR])
        for side, ph in ((-1, rng.random() * 6.28), (1, rng.random() * 6.28)):
            h = strand(P0, leg_curve(side, jit), rr, ph, H, side)
            H = np.maximum(H, h)
# suavizado minimo para evitar dientes de sierra
from scipy.ndimage import gaussian_filter
H = gaussian_filter(H, 1.0, mode='wrap')
cav = np.clip(gaussian_filter(H, 12, mode='wrap') - H, 0, None); AO = np.clip(1 - 1.5 * cav, 0.45, 1).astype(np.float32)
np.savez(W + "tile_knit.npz", H=H, AO=AO, PPU=PPU, HR=HR, NC=NC, NR=NR)
# vista previa: tile repetido 3x3, luz rasante
def prev(H, k):
    Hr = np.tile(H, (3, 3)); gy, gx = np.gradient(Hr * PPU * 0.35); n = np.stack([-gx * k, -gy * k, np.ones_like(Hr)], 2); n /= np.linalg.norm(n, axis=2, keepdims=True)
    l = np.array([0.6, -0.35, 0.72]); l /= np.linalg.norm(l); d = np.clip(n @ l, 0, 1) * np.tile(AO, (3, 3)) ** 1.0
    return d
d = prev(H, 1.0); col = np.array([0.30, 0.333, 0.376]); img = (d[..., None] * col * 2.6).clip(0, 1)
Image.fromarray((img * 255).astype(np.uint8)).save(W + "tile_knit_prev.png")
print("tile", TW, TH, "H max", float(H.max()), "min", float(H.min()))
