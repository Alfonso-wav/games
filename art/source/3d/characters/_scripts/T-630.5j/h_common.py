# T-630.5e: campos comunes de cabeza (pelo, barba, cejas) en mm. Los usan la piel (h2_skin) y el pelo (h3_hair) para que coincidan.
import sys, math
import numpy as np
sys.path.insert(0, "./art/source/3d/characters/_scripts/T-630.2b")
from th_common import S, LM, fbm3, burn_fields
mm = 1e-3
LAB = "C:/Users/usuario/humano_lab/t5e"
CH = "./art/source/3d/characters"
TEX = "./art/source/2d/textures"

def smn(a, b, x):
    t = np.clip((np.asarray(x, np.float64) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)

def noise_mm(P, f, off):
    """fbm 0..1 con frecuencia f (ciclos por unidad vieja) sobre puntos en mm."""
    return fbm3(P[..., 0] * mm / S, P[..., 1] * mm / S, P[..., 2] * mm / S, f, 2, off=off)

def burn_mm(P):
    return burn_fields(P[..., 0] * mm / S, P[..., 1] * mm / S, P[..., 2] * mm / S)[0]

def make_ctx(body):
    me = body.data; V = np.array([v.co[:] for v in me.vertices], np.float64) * 1e3
    def vg_w(name):
        w = np.zeros(len(me.vertices)); gi = body.vertex_groups[name].index
        for v in me.vertices:
            for g in v.groups:
                if g.group == gi: w[v.index] = g.weight
        return w
    W_EARS, W_LIPS = vg_w("ears"), vg_w("lips")
    C = dict(V=V, W_EARS=W_EARS, W_LIPS=W_LIPS)
    C["crown"] = V[(np.abs(V[:, 0]) < 2.5) & (V[:, 2] > 90), 2].max()
    yb = V[(V[:, 2] > 91) & (V[:, 2] < 93), 1]; C["hcy"] = (yb.min() + yb.max()) / 2
    C["ear_top"] = V[W_EARS > 0.3, 2].max(); C["mouth_z"] = V[W_LIPS > 0.5, 2].mean()
    C["eye_z"] = LM["eye_z"] * S * 1e3; C["chin_z"] = LM["chin"] * S * 1e3; C["tip_z"] = LM["tipz"] * S * 1e3
    return C

def hair_density(P, C):
    """0..1: densidad de pelo del cuero cabelludo. Nacimiento gradual, entradas hondas, ralo arriba, mas pelo en lados y nuca."""
    x, y, z = P[:, 0], P[:, 1], P[:, 2]; ax = np.abs(x); crown, hcy, ear_top = C["crown"], C["hcy"], C["ear_top"]
    cen = np.exp(-(ax / 3.0) ** 2)
    hl = crown - (3.4 * cen + 2.1 * (1 - cen)) + 0.30 * (noise_mm(P, 40, 1.0) - 0.5) * 2 + 0.55 * np.exp(-((ax - 3.1) / 0.9) ** 2)   # entradas en las sienes
    front = smn(hcy - 0.1, hcy - 3.2, y)
    Df = smn(hl - 0.3, hl + 2.2, z) * smn(93.4, 95.2, z)
    nape = 86.6 + 1.2 * (noise_mm(P, 38, 5.0) - 0.5) * 2 + 1.5 * np.clip(ax / 4.5, 0, 1)
    side = smn(3.0, 3.7, ax) * smn(ear_top + 0.0, ear_top + 0.9, z) * (1 - front)
    back = smn(nape - 0.3, nape + 0.9, z) * (1 - front)
    D = np.maximum(front * Df, np.maximum(side, back))
    ralo = 1 - 0.38 * smn(crown - 5.0, crown - 0.8, z) * (1 - 0.5 * np.clip(ax / 4.0, 0, 1))     # coronilla y centro ralos
    clump = 0.78 + 0.22 * smn(0.30, 0.62, noise_mm(P, 16, 3.0))
    D = D * ralo * clump * (1 - smn(0.03, 0.30, burn_mm(P)))
    return np.clip(D, 0, 1)

def beard_fields(P, C):
    """(zona 0..1, parche 0..1) de barba de semanas. No sobre la quemadura."""
    x, y, z = P[:, 0], P[:, 1], P[:, 2]; ax = np.abs(x); hcy, chin_z, tip_z = C["hcy"], C["chin_z"], C["tip_z"]
    ub = 91.4 - 1.6 * smn(2.6, 3.4, ax)
    zone = smn(hcy + 1.3, hcy + 0.2, y) * smn(chin_z - 1.7, chin_z - 0.8, z) * (1 - smn(tip_z - 1.0, tip_z - 0.4, z)) * (1 - smn(4.2, 4.8, ax)) * (1 - smn(ub - 0.5, ub + 0.2, z))
    patch = 0.30 + 0.70 * smn(0.34, 0.58, fbm3(x * mm / S, y * mm / S, z * mm / S, 45, 3, off=2.0))
    patch *= (1 - 0.35 * smn(2.4, 4.0, ax))
    zone = zone * (1 - smn(0.03, 0.20, burn_mm(P))) * (1 - (1 - smn(0.35, 0.60, np.abs(z - C["mouth_z"]))) * (1 - smn(0.9, 1.3, ax)))
    return zone, patch

# ---- cejas: la linea central y el grosor dependen de t (0 = extremo interno, 1 = cola)
BROW_XC = 1.93; BROW_HL = 1.08
def brow_zc(t, C):
    t = np.clip(t, 0, 1); return C["eye_z"] + 1.30 + 0.30 * np.sin(np.pi * t ** 0.85) - 0.20 * t * t
def brow_h(t): return 0.30 * (1 - 0.55 * np.clip(t, 0, 1)) + 0.05
def brow_field(P, C):
    x, y, z = P[:, 0], P[:, 1], P[:, 2]; m = 0
    for s in (1.0, -1.0):
        t = (s * x - (BROW_XC - BROW_HL)) / (2 * BROW_HL)
        edge = smn(-0.05, 0.08, t) * (1 - smn(0.9, 1.04, t)); dz = (z - brow_zc(t, C)) / brow_h(t)
        m = m + np.exp(-1.3 * dz ** 2) * edge
    front = smn(C["hcy"] - 0.6, C["hcy"] - 1.8, y)
    return np.clip(m, 0, 1) * front * (1 - smn(0.03, 0.20, burn_mm(P)))
