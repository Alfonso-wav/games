"""T-209.4 fase 3 (Paco): tiles PBR de Orox v3: tela, punto, neopreno y goma. 1024x1024, tileables, 100 um/px (tile = 0.1024 m).

Ejecutar con el Python de Blender (numpy solo vive alli, L-239):
    "C:/Program Files/Blender Foundation/Blender 5.3/5.3/python/bin/python.exe" -I _gen_orox_v3_tiles.py [--only cloth,knit]
Reentrante: semilla fija por material, siempre desde cero; dos ejecuciones dan los mismos hashes.

Capas de imperfeccion (en todos los materiales, cada una con su mascara y cobertura registrada en el stats.json):
  1 polvo (sube albedo y rough en las cavidades), 2 desgaste (aplana el relieve, baja rough, aclara),
  3 pilling (tela, punto) o rozaduras (neopreno, goma), 4 manchas de grasa (oscuras, rough bajo),
  5 remiendos (tela, punto: parche con otra direccion de hilo y puntada; neopreno, goma: tira pegada con borde alzado).
Contra el moire: hilos con grosor y tono propios, coordenadas deformadas por ruido periodico; nada de sin*sin.
Salida: game/assets/textures/orox_v3_<mat>_{albedo,normal,rough}.png + copia fuente en art/source/2d/textures/ (mismo nombre)
y orox_v3_tiles_stats.json.
"""
import argparse, hashlib, json, os, struct, sys, zlib
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
TEX = os.path.normpath(os.path.join(HERE, "..", "..", "..", "..", "game", "assets", "textures"))
N = 1024
YY, XX = np.mgrid[0:N, 0:N].astype(np.float64)
W709 = np.array([0.2126, 0.7152, 0.0722])


def png_bytes(arr):
    arr = np.ascontiguousarray(arr)
    h, w = arr.shape[:2]
    ct = 0 if arr.ndim == 2 else 2
    raw = b"".join(b"\x00" + arr[i].tobytes() for i in range(h))

    def chunk(t, d):
        c = struct.pack(">I", len(d)) + t + d
        return c + struct.pack(">I", zlib.crc32(t + d) & 0xFFFFFFFF)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, ct, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))


FX = np.fft.fftfreq(N)[None, :]
FY = np.fft.fftfreq(N)[:, None]
FR = np.sqrt(FX ** 2 + FY ** 2); FR[0, 0] = 1.0


def fbm(rng, beta=2.0, lo=0.0, hi=0.5):
    """ruido periodico 1/f^beta, banda [lo,hi] ciclos/px, normalizado (media 0, sd 1)."""
    s = np.fft.fft2(rng.standard_normal((N, N)))
    f = FR ** (-beta / 2.0) * ((FR >= lo) & (FR <= hi))
    f[0, 0] = 0
    a = np.real(np.fft.ifft2(s * f))
    return (a - a.mean()) / (a.std() + 1e-12)


def lowpass(a, cutoff):
    s = np.fft.fft2(a) * np.exp(-(FR / cutoff) ** 2)
    return np.real(np.fft.ifft2(s))


def sstep(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def stamps(h, pts, r, amp):
    """suma bumps gaussianos periodicos en h. pts (n,2) en px, r (n,), amp (n,)."""
    for (x, y), rr, aa in zip(pts, r, amp):
        k = int(np.ceil(rr * 3))
        xs = (np.arange(int(x) - k, int(x) + k + 1)) % N
        ys = (np.arange(int(y) - k, int(y) + k + 1)) % N
        dx = (np.arange(int(x) - k, int(x) + k + 1) - x)[None, :]
        dy = (np.arange(int(y) - k, int(y) + k + 1) - y)[:, None]
        h[np.ix_(ys, xs)] += aa * np.exp(-(dx ** 2 + dy ** 2) / (2 * rr * rr))


def lines(h, rng, n, length, width, amp):
    """rayas cortas (rozaduras) periodicas; amp<0 = surco."""
    for _ in range(n):
        x, y = rng.uniform(0, N, 2); a = rng.uniform(0, np.pi); L = rng.uniform(*length)
        for t in np.linspace(0, L, int(L)):
            stamps(h, [(x + t * np.cos(a), y + t * np.sin(a))], [width], [amp * rng.uniform(0.5, 1.0)])


# ---------------------------------------------------------------- patrones base (devuelven altura 0..1 y variacion de tono)
def warp(rng, amp, band=(0.004, 0.03)):
    return XX + amp * fbm(rng, 1.5, *band), YY + amp * fbm(rng, 1.5, *band)


def cloth_pattern(rng, X, Y, P=16.0):
    """sarga 2/2 (periodo 4 hilos; 1024/16 = 64 hilos = 16 periodos, cierra el tile). Cada hilo con ancho y tono propios."""
    i = np.floor(X / P); j = np.floor(Y / P)
    fx = X / P - i; fy = Y / P - j
    ni, nj = int(N / P), int(N / P)
    wi = rng.uniform(0.85, 1.15, ni)[(i.astype(int)) % ni]; wj = rng.uniform(0.85, 1.15, nj)[(j.astype(int)) % nj]
    ti = rng.uniform(-1, 1, ni)[(i.astype(int)) % ni]; tj = rng.uniform(-1, 1, nj)[(j.astype(int)) % nj]
    warp_up = (((i - j) % 4) < 2)
    pw = np.sin(np.pi * np.clip(fx, 0, 1)) ** (0.7 / wi)          # perfil del hilo vertical
    pf = np.sin(np.pi * np.clip(fy, 0, 1)) ** (0.7 / wj)
    # ondulacion a lo largo del hilo (sube y baja al cruzar)
    cw = 0.75 + 0.25 * np.cos(2 * np.pi * (Y / (2 * P)))
    cf = 0.75 + 0.25 * np.cos(2 * np.pi * (X / (2 * P)))
    h = np.where(warp_up, pw * cw, pf * cf)
    tone = np.where(warp_up, ti, tj)
    return h, tone


def knit_pattern(rng, X, Y, P=16.0):
    """punto jersey: columnas de puntadas en V (64x64). Cada puntada con tono propio."""
    i = np.floor(X / P); j = np.floor(Y / P)
    u = X / P - i; v = Y / P - j
    n = int(N / P)
    tone = rng.uniform(-1, 1, (n, n))[(j.astype(int)) % n, (i.astype(int)) % n]
    la = np.exp(-(((u - (0.28 + 0.44 * v)) / 0.17) ** 2)); lb = np.exp(-(((u - (0.72 - 0.44 * v)) / 0.17) ** 2))
    h = np.maximum(la, lb) * (0.65 + 0.35 * np.sin(np.pi * v))
    return h, tone


# ---------------------------------------------------------------- materiales
CFG = {
    "cloth":    dict(seed=2091, alb=33.7, tint=(0.97, 1.00, 1.04), rough=0.935, nstr=3.2, pill=True),
    "knit":     dict(seed=2092, alb=34.9, tint=(1.04, 1.00, 0.96), rough=0.895, nstr=3.6, pill=True),
    "neoprene": dict(seed=2093, alb=37.2, tint=(0.97, 1.00, 1.03), rough=0.77, nstr=2.0, pill=False),
    "rubber":   dict(seed=2094, alb=30.0, tint=(1.02, 1.00, 0.98), rough=0.75, nstr=1.4, pill=False),
}


def base(mat, rng):
    """altura base 0..1, tono base (-1..1) y rough base (delta)."""
    if mat in ("cloth", "knit"):
        X, Y = warp(rng, 2.5 if mat == "cloth" else 2.0)
        f = cloth_pattern if mat == "cloth" else knit_pattern
        h, tone = f(rng, X, Y)
        h = h + 0.04 * fbm(rng, 0.5, 0.1, 0.5)                   # fibra fina
        rd = -0.06 * h
        return h, 0.6 * tone + 0.4 * fbm(rng, 2.5, 0.001, 0.02), rd, f
    if mat == "neoprene":
        h = np.zeros((N, N))
        n = 4200
        pts = rng.uniform(0, N, (n, 2)); r = rng.uniform(2.2, 5.0, n)
        stamps(h, pts, r, -rng.uniform(0.5, 1.0, n))               # poros de celda cerrada (hundidos)
        h = h + 0.35 * fbm(rng, 2.0, 0.004, 0.02) + 0.12 * fbm(rng, 0.8, 0.1, 0.5)
        h = (h - h.min()) / (h.max() - h.min())
        return h, 0.4 * fbm(rng, 2.0, 0.002, 0.05), -0.05 * h, None
    h = 0.5 * fbm(rng, 1.0, 0.05, 0.5) + 0.7 * fbm(rng, 2.2, 0.003, 0.03)
    for _ in range(6):                                               # lineas de molde (marcas rectas muy suaves)
        y0 = rng.uniform(0, N); h += 0.5 * np.exp(-((YY - y0) / 1.8) ** 2) * (0.6 + 0.4 * fbm(rng, 1, 0.002, 0.01))
    h = (h - h.min()) / (h.max() - h.min())
    return h, 0.3 * fbm(rng, 2.0, 0.002, 0.04), -0.03 * h, None


def make(mat):
    c = CFG[mat]
    rng = np.random.default_rng(c["seed"])
    h, tone, rd, pat = base(mat, rng)
    cav = 1.0 - sstep(0.05, 0.7, h)                                  # cavidad: 1 en el fondo
    L = {}
    # 1 polvo
    m = sstep(0.2, 1.2, fbm(rng, 2.2, 0.002, 0.03)) * (0.35 + 0.65 * cav)
    L["polvo"] = m
    # 2 desgaste
    m = sstep(0.9, 1.7, fbm(rng, 2.0, 0.002, 0.04) + 0.5 * fbm(rng, 1.0, 0.02, 0.2))
    L["desgaste"] = m
    # 3 pilling / rozaduras
    pm = np.zeros((N, N))
    if c["pill"]:
        n = 1600; pts = rng.uniform(0, N, (n, 2))
        stamps(pm, pts, rng.uniform(1.4, 2.8, n), rng.uniform(0.5, 1.0, n))
        pm *= 0.4 + sstep(-0.5, 1.0, fbm(rng, 2.0, 0.002, 0.02))     # mas pilling donde roza
        pm = np.clip(pm, 0, 1.2)
    else:
        lines(pm, rng, 55, (20, 90), 1.2, 0.9)
        pm = np.clip(pm, 0, 1.0)
    L["pilling_rozadura"] = np.clip(pm, 0, 1)
    # 4 grasa
    g = sstep(1.4, 2.0, fbm(rng, 2.6, 0.001, 0.012)) * (0.7 + 0.3 * sstep(-1, 1, fbm(rng, 1, 0.01, 0.1)))
    L["grasa"] = g
    # 5 remiendos
    rp = np.zeros((N, N)); edge = np.zeros((N, N)); ph = h.copy(); ptone = tone.copy()
    rects = [(120, 700, 230, 170), (640, 140, 180, 250), (610, 640, 260, 150)]
    for (x0, y0, w, hh_) in rects:
        sel = (XX >= x0) & (XX < x0 + w) & (YY >= y0) & (YY < y0 + hh_)
        rp[sel] = 1.0
        if pat is not None:                                         # remiendo: otro sentido de hilo / puntada y otra deformacion
            r2 = np.random.default_rng(c["seed"] + x0)
            Xp, Yp = warp(r2, 2.0)
            hp, tp = pat(r2, Yp, Xp)
            ph[sel] = hp[sel] * 0.9; ptone[sel] = tp[sel] * 0.5 - 0.4
        else:                                                       # tira pegada: plateau con borde alzado
            ph[sel] = ph[sel] * 0.35 + 0.45; ptone[sel] -= 0.5
        e = sel & ~((XX >= x0 + 5) & (XX < x0 + w - 5) & (YY >= y0 + 5) & (YY < y0 + hh_ - 5))
        edge[e] = 1.0
        if pat is not None:                                         # puntadas: dashes de 6 px cada 12 px, a 9 px del borde
            for t in np.arange(x0 + 8, x0 + w - 8, 12):
                stamps(edge, [(t + 3, y0 + 9), (t + 3, y0 + hh_ - 9)], [2.0, 2.0], [1.0, 1.0])
            for t in np.arange(y0 + 8, y0 + hh_ - 8, 12):
                stamps(edge, [(x0 + 9, t + 3), (x0 + w - 9, t + 3)], [2.0, 2.0], [1.0, 1.0])
    L["remiendos"] = rp
    edge = np.clip(edge, 0, 1)
    h = np.where(rp > 0, ph, h) + 0.25 * edge
    tone = np.where(rp > 0, ptone, tone)

    # --- composicion
    h = h - 0.5 * L["desgaste"] * (h - lowpass(h, 0.02))            # desgaste aplana
    h = h + 0.45 * L["pilling_rozadura"] * (1 if c["pill"] else -1)
    albm = 1.0 + 0.10 * tone                                         # variacion de hilo/puntada/poro
    albm = albm * (1 + 0.22 * L["polvo"]) * (1 + 0.18 * L["desgaste"]) * (1 + 0.25 * L["pilling_rozadura"] * (1 if c["pill"] else 0.8))
    albm = albm * (1 - 0.32 * L["grasa"]) * (1 - 0.10 * edge)
    albm = albm * (0.93 + 0.07 * (h - h.mean()) / (h.std() + 1e-9) * 0.5 + 0.0)
    rough = c["rough"] + rd + 0.05 * L["polvo"] - 0.07 * L["desgaste"] - 0.10 * L["grasa"] - 0.04 * L["pilling_rozadura"] * (0 if c["pill"] else 1)
    rough = rough + 0.012 * fbm(rng, 1.0, 0.01, 0.4)
    # --- albedo: mediana de luma sRGB = objetivo, p99.9 <= 39 (limitador suave en el espacio multiplicativo)
    tint = np.array(c["tint"])
    lum = albm
    for _ in range(60):
        pass
    lo, hi = 0.5, 2.0
    def render(k):
        v = np.log(np.maximum(lum, 1e-3))
        v = (v - np.median(v)) * k
        l = c["alb"] * np.exp(v)
        cap = 40.0                                                   # limitador: por encima de 0.8*cap se comprime hacia cap
        t0 = 0.78 * cap
        l = np.where(l > t0, t0 + (cap - t0) * np.tanh((l - t0) / (cap - t0)), l)
        return l
    l = render(1.0)
    rgb = l[..., None] * tint[None, None, :]
    rgb = rgb / (rgb @ W709)[..., None] * l[..., None]               # conserva la luma
    alb = np.clip(np.round(rgb), 0, 40).astype(np.uint8)          # ningun canal > sRGB 40 (brief M1-M3)
    # --- normal (tangente, OpenGL: +Y arriba)
    hs = h * c["nstr"] * 0.9
    gx = (np.roll(hs, -1, 1) - np.roll(hs, 1, 1)) * 0.5; gy = (np.roll(hs, -1, 0) - np.roll(hs, 1, 0)) * 0.5
    nx, ny, nz = -gx, gy, np.ones_like(hs)
    nl = np.sqrt(nx ** 2 + ny ** 2 + nz ** 2)
    nrm = np.stack([nx / nl, ny / nl, nz / nl], -1) * 0.5 + 0.5
    nrm = np.clip(np.round(nrm * 255), 0, 255).astype(np.uint8)
    rg = np.clip(np.round(np.clip(rough, 0.05, 0.99) * 255), 0, 255).astype(np.uint8)
    return alb, nrm, rg, L, h


def stats(mat, alb, nrm, rg, L):
    l = alb.astype(np.float64) @ W709
    mx = alb.max(-1).astype(np.float64); mn = alb.min(-1).astype(np.float64)
    sat = (mx - mn) / np.maximum(mx, 1.0)
    ln = (nrm.astype(np.float64) / 255 * 2 - 1)
    # periodicidad dominante (moire): pico espectral relativo de la luma, excluyendo DC
    sp = np.abs(np.fft.fft2(l - l.mean())); sp[0, 0] = 0
    d = {"albedo_luma_p5_p50_p95": [round(float(x), 2) for x in np.percentile(l, [5, 50, 95])],
         "albedo_max_sRGB": int(alb.max()), "albedo_p999_luma": round(float(np.percentile(l, 99.9)), 2),
         "sat_p50": round(float(np.median(sat)), 4), "sat_p95": round(float(np.percentile(sat, 95)), 4),
         "rough_p5_p50_p95": [round(float(x) / 255, 3) for x in np.percentile(rg, [5, 50, 95])],
         "normal_z_min": round(float(ln[..., 2].min()), 3),
         "espectro_pico_sobre_mediana": round(float(sp.max() / np.median(sp)), 1),
         "capas": {k: round(float((v > 0.15).mean()), 4) for k, v in L.items()}}
    return d


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--only", default="cloth,knit,neoprene,rubber")
    a = ap.parse_args()
    out = {}
    for mat in a.only.split(","):
        alb, nrm, rg, L, h = make(mat)
        sha = {}
        for kind, arr in (("albedo", alb), ("normal", nrm), ("rough", rg)):
            b = png_bytes(arr); sha[kind] = hashlib.sha256(b).hexdigest()[:12]
            for d in (TEX, HERE):
                open(os.path.join(d, "orox_v3_%s_%s.png" % (mat, kind)), "wb").write(b)
        hn = np.clip((h - np.percentile(h, 0.5)) / (np.percentile(h, 99.5) - np.percentile(h, 0.5)), 0, 1)
        open(os.path.join(HERE, "orox_v3_%s_height.png" % mat), "wb").write(png_bytes(np.round(hn * 255).astype(np.uint8)))   # solo fuente (bump en Blender)
        out[mat] = stats(mat, alb, nrm, rg, L); out[mat]["sha256_12"] = sha
        print(mat, json.dumps(out[mat]), flush=True)
    p = os.path.join(HERE, "orox_v3_tiles_stats.json")
    old = json.load(open(p)) if os.path.exists(p) else {}
    old.update(out); json.dump(old, open(p, "w"), indent=1)


if __name__ == "__main__":
    main()
