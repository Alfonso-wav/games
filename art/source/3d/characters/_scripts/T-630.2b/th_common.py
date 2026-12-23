# T-630.2b: constantes y funciones comunes (puntos de referencia, ruido 3D, mascara de quemadura, fisura del ojo).
# Coordenadas "viejas" = las de la fase B1 de T-630.2 (cuerpo de 1,76 u de alto); nuevas = metros reales (x S).
import math, numpy as np
CH = "./art/source/3d/characters"
TEX = "./art/source/2d/textures"
WORK = "C:/Users/usuario/humano_lab/work2"
T_OLD = 1.7611523866653442
S = 0.1 / T_OLD
LM = dict(htop=1.787428617477417, chin=1.535855770111084, hh=0.251572847366333, eye_z=1.6616421937942505,
          ytip=-0.17357704043388367, tipz=1.6241779327392578, yc=-0.10291995418359477, lsign=1.0)
htop, chin, hh, eye_z, ytip, tipz, yc, lsign = [LM[k] for k in ("htop", "chin", "hh", "eye_z", "ytip", "tipz", "yc", "lsign")]
EYE_X = 1.85e-3; EYE_Z = eye_z * S            # 94,35 mm
NECK_Z = 81.8e-3

def _h(ix, iy, iz):
    n = (ix.astype(np.int64) * 374761393 + iy.astype(np.int64) * 668265263 + iz.astype(np.int64) * 1274126177) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    n = (n ^ (n >> 16)) & 0xFFFFFFFF
    return (n / 4294967295.0).astype(np.float32)
def vnoise(x, y, z):
    x, y, z = np.asarray(x, np.float64), np.asarray(y, np.float64), np.asarray(z, np.float64)
    ix, iy, iz = np.floor(x), np.floor(y), np.floor(z)
    fx, fy, fz = x - ix, y - iy, z - iz
    fx, fy, fz = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy), fz * fz * (3 - 2 * fz)
    r = 0
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                w = (fx if dx else 1 - fx) * (fy if dy else 1 - fy) * (fz if dz else 1 - fz)
                r = r + w * _h(ix + dx, iy + dy, iz + dz)
    return r
def fbm3(X, Y, Z, freq, oct=3, sx=1.0, sy=1.0, sz=1.0, off=0.0):
    a, tot, r = 1.0, 0.0, 0
    for k in range(oct):
        f = freq * (2 ** k)
        r = r + a * vnoise(X * f * sx + off + 17.3 * k, Y * f * sy + off, Z * f * sz + off - 5.1 * k); tot += a; a *= 0.5
    return r / tot
def sm(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)

def segd(px, pz, a, b):
    ax, az = a; bx, bz = b; dx, dz = bx - ax, bz - az
    t = np.clip(((px - ax) * dx + (pz - az) * dz) / (dx * dx + dz * dz), 0, 1)
    return np.hypot(px - (ax + t * dx), pz - (az + t * dz)), t
BURN_PTS = [(0.066, eye_z + 0.030), (0.074, eye_z - 0.010), (0.070, eye_z - 0.045), (0.060, chin - 0.010), (0.062, 1.51), (0.090, 1.44)]
def burn_fields(X, Y, Z):
    """Coordenadas VIEJAS. Devuelve (mascara 0..1, distancia al eje de la quemadura, parametro a lo largo)."""
    dmin = np.full(np.shape(X), 9.0, np.float32); tpar = np.zeros(np.shape(X), np.float32); seg = 0
    for i, (a, b) in enumerate(zip(BURN_PTS[:-1], BURN_PTS[1:])):
        d, t = segd(X, Z, a, b)
        m = d < dmin; dmin = np.where(m, d, dmin); tpar = np.where(m, i + t, tpar)
    wburn = 0.020 + 0.012 * sm(chin, eye_z, Z)
    dd = dmin + 0.007 * (fbm3(X, Y, Z, 90, 3, off=9.0) - 0.5) * 2
    burn = (1 - sm(wburn * 0.75, wburn, dd)) * sm(0.02, 0.05, X * lsign) * (1 - sm(yc + 0.03, yc + 0.07, Y)) * (1 - sm(0.115, 0.14, np.abs(X))) * sm(1.40, 1.43, Z)
    burn *= (1 - sm(1.5, 2.0, Z))
    return burn, dd, tpar

# ---- fisura palpebral (mm, plano del ojo: u hacia fuera, v hacia arriba) ----
FIS_A = 0.92
def fis_bounds(u, side):
    a = FIS_A
    if abs(u) >= a: return None
    k = 1 - (u / a) ** 2
    h_up = 0.16 if side == "L" else 0.06       # parpado superior caido; el derecho cae 0,1 mm mas
    h_lo = 0.23
    tilt = -0.07 * u / a                        # comisura externa algo caida
    return (-h_lo * k ** 0.8 + tilt, h_up * k ** 0.7 + tilt)
def fis_inside(u, v, side):
    b = fis_bounds(u, side)
    return b is not None and b[0] < v < b[1]
def fis_outline(side, n=48):
    pts = []
    for i in range(n + 1):
        u = -FIS_A + 2 * FIS_A * i / n; u = max(-FIS_A + 1e-4, min(FIS_A - 1e-4, u)); b = fis_bounds(u, side); pts.append((u, b[1]))
    for i in range(n + 1):
        u = FIS_A - 2 * FIS_A * i / n; u = max(-FIS_A + 1e-4, min(FIS_A - 1e-4, u)); b = fis_bounds(u, side); pts.append((u, b[0]))
    return np.array(pts, np.float64)
