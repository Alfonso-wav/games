"""T-628.3c - Texturas PBR repetibles para la casa steampunk (interior y exterior).

Python de sistema (numpy + PIL), SIN Blender. Cada set es periodico POR CONSTRUCCION
(ruido filtrado en el dominio de la frecuencia + voronoi con celdas envueltas), asi que
no hay costuras al repetirlo. Desviacion respecto a «hornear los procedurales de Blender»:
el ruido de Blender no es periodico y una mezcla cruzada dejaria fantasmas en las tablas.

Salidas por set (convencion glTF/OpenGL, V arriba, fila 0 del array = v 0):
  art/source/2d/textures/steampunk/<set>_albedo.png | _normal.png | _orm.png
  art/source/2d/textures/steampunk/_glb/<set>_albedo.jpg | _normal.jpg   (copias ligeras para el .glb)
ORM = R oclusion, G rugosidad, B metalico.

Uso:  python steampunk_textures.py [set ...]      (sin argumentos, todos)
"""
import os
import sys
import json
import numpy as np
from PIL import Image

ROOT = '.'
OUT = ROOT + '/art/source/2d/textures/steampunk'
JPG = ROOT + '/art/source/2d/textures/steampunk/_glb'

# ---------------------------------------------------------------- utilidades


def noise(n, fu, fv, seed):
    """Ruido periodico gaussiano; fu/fv = frecuencia de corte (ciclos por tile) a lo largo de U y V."""
    r = np.random.default_rng(seed)
    f = np.fft.fft2(r.standard_normal((n, n)).astype(np.float32))
    k = np.fft.fftfreq(n) * n
    ku, kv = np.meshgrid(k, k)
    a = np.fft.ifft2(f * np.exp(-((ku / fu) ** 2 + (kv / fv) ** 2))).real
    a -= a.mean()
    a /= a.std() + 1e-9
    return a.astype(np.float32)


def voronoi(n, cells, seed):
    """F1, F2 (en celdas) e id aleatorio de la celda mas cercana; periodico."""
    r = np.random.default_rng(seed)
    pts = r.random((cells, cells, 2)).astype(np.float32)
    val = r.random((cells, cells)).astype(np.float32)
    ys, xs = np.mgrid[0:n, 0:n].astype(np.float32) / (n / cells)
    cy = np.floor(ys).astype(int)
    cx = np.floor(xs).astype(int)
    f1 = np.full((n, n), 9e9, np.float32)
    f2 = f1.copy()
    idv = np.zeros((n, n), np.float32)
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            gy, gx = cy + dy, cx + dx
            p = pts[gy % cells, gx % cells]
            d = np.hypot(xs - (gx + p[..., 0]), ys - (gy + p[..., 1]))
            closer = d < f1
            f2 = np.where(closer, f1, np.minimum(f2, d))
            idv = np.where(closer, val[gy % cells, gx % cells], idv)
            f1 = np.where(closer, d, f1)
    return f1, f2, idv


def ss(a, e0, e1):
    t = np.clip((a - e0) / (e1 - e0), 0, 1)
    return t * t * (3 - 2 * t)


def hexc(h):
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], np.float32) / 255.0


def mix(c0, c1, t):
    return c0 + (c1 - c0) * t[..., None]


def to_normal(h, s):
    du = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * 0.5
    dv = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * 0.5
    nx, ny = -du * s, -dv * s
    ln = np.sqrt(nx * nx + ny * ny + 1.0)
    return np.stack([nx / ln, ny / ln, 1.0 / ln], -1) * 0.5 + 0.5


def shifted(field, shift):
    """Desplaza cada fila (tabla) en horizontal; periodico."""
    n = field.shape[0]
    idx = (np.arange(n)[None, :] + shift[:, None]) % n
    return field[np.arange(n)[:, None], idx]

# ---------------------------------------------------------------- generadores
# Cada uno devuelve (albedo sRGB n,n,3 | altura | rugosidad | metalico | ao, fuerza_normal)


def wood(n, seed, light, dark, nplank, rough_mu, tile=1.0, tint=0.08, ring_mm=(3.0, 7.0), warp_rings=2.2, pore=0.6,
         grime=0.28, gap_mm=1.2, wear=0.0, knots=0.35, contrast=0.14):
    """Madera de veta fina (T-628.3f). `ring_mm`: separacion de anillos en milimetros reales (a 10 px/cm, 1 mm = 1 px).
    La veta corre por U; cada tabla ocupa una banda horizontal (nplank bandas por tile)."""
    r = np.random.default_rng(seed)
    ppm = n / (tile * 1000.0)          # px por milimetro
    ph = n / nplank
    rowid = np.minimum((np.arange(n) / ph).astype(int), nplank - 1)
    rl = (np.arange(n) - rowid * ph).astype(np.float32)[:, None]
    shift = r.integers(0, n, nplank)[rowid]
    tone = (1 + (r.random(nplank) - .5) * 2 * tint)[rowid][:, None]
    sp = (r.uniform(ring_mm[0], ring_mm[1], nplank) * ppm)[rowid][:, None]
    phase = r.random(nplank)[rowid][:, None] * 40
    warp = shifted(noise(n, 3.5, 5, seed + 1), shift)
    wmid = shifted(noise(n, 11, 4, seed + 7), shift)
    fib = shifted(noise(n, n / 70, n / 1.7, seed + 2), shift)
    fib2 = shifted(noise(n, n / 18, n / 1.4, seed + 8), shift)
    mid = shifted(noise(n, 8, n / 14, seed + 3), shift)
    pn = shifted(noise(n, n / 110, n / 1.3, seed + 4), shift)
    pos = rl / sp + phase + warp_rings * warp + 0.5 * warp_rings * wmid
    # nudos: desvian los anillos alrededor y dejan un disco oscuro con anillos concentricos
    ys = np.arange(n, dtype=np.float32)[:, None]
    xs = np.arange(n, dtype=np.float32)[None, :]
    kcore = np.zeros((n, n), np.float32)
    kring = np.zeros((n, n), np.float32)
    for pl in range(nplank):
        if r.random() > knots:
            continue
        cu = r.random() * n
        cv = (pl + r.uniform(.3, .7)) * ph
        R = r.uniform(5, 11) * ppm
        dx = ((xs - cu + n / 2) % n) - n / 2
        dy = ys - cv
        rr = np.sqrt(dx * dx + (dy * 1.15) ** 2)
        pos = pos + 5.0 * np.exp(-(rr / (2.6 * R)) ** 2) * np.sign(dy + 1e-3) * (rr > 0.4 * R)
        core = 1 - ss(rr, R * 0.8, R * 1.15)
        kcore = np.maximum(kcore, core)
        kring = np.maximum(kring, core * (0.5 + 0.5 * np.sin(rr / (sp.mean() * 0.9) * 2 * np.pi)))
    frac = pos % 1.0
    lw = ss(frac, 0.45, 0.85) * (1 - ss(frac, 0.88, 1.0))      # banda de madera tardia, mas oscura
    t = np.clip(0.52 - contrast * (lw - 0.3) + 0.06 * fib + 0.03 * fib2 + 0.06 * mid, 0, 1)
    col = mix(dark, light, t) * tone[..., None]
    macro = noise(n, 2.5, 9, seed + 5) + 0.5 * noise(n, 6, 30, seed + 9)
    dirt = ss(macro, -0.2, 2.2) * grime * 0.8
    col = col * (1 - dirt[..., None])
    p = np.clip((pn - 1.5) * 2.0, 0, 1) * pore
    col = col * (1 - 0.40 * p[..., None])
    col = col * (1 - 0.55 * kcore[..., None] * (0.7 + 0.3 * kring[..., None]))
    edge = np.minimum(rl, ph - 1 - rl).astype(np.float32)
    gap = max(gap_mm * ppm, 1.0)
    seam = np.clip(1 - edge / gap, 0, 1) * np.ones((1, n), np.float32)
    lip = np.clip(1 - np.abs(edge - gap * 2.0) / (gap * 1.6), 0, 1) * np.ones((1, n), np.float32)   # canto redondeado y mas claro
    col = col * (1 - 0.55 * seam[..., None]) * (1 + 0.10 * lip[..., None])
    if wear:  # desgaste/pulido de zonas: aclara y baja rugosidad
        w = ss(noise(n, 3, 10, seed + 6), 0.6, 1.8) * wear
        col = col * (1 + 0.18 * w[..., None])
    else:
        w = 0 * t
    h = 0.25 * fib + 0.12 * fib2 - 0.45 * lw - 0.8 * p + 0.2 * mid - 2.5 * seam - 0.8 * kcore + 0.2 * kring * kcore
    rough = np.clip(rough_mu + 0.04 * fib + 0.07 * mid + 0.14 * p + 0.10 * dirt - 0.15 * w + 0.04 * lw, 0.3, 0.95)
    ao = np.clip(1 - 0.7 * seam - 0.35 * p - 0.10 * dirt - 0.2 * kcore, 0, 1)
    return col, h, rough, np.zeros((n, n), np.float32), ao, 1.0, t


def burnt(n, seed, tile=1.0, nplank=6):
    """Tabla vieja y quemada (T-628.3f): madera sucia con la veta visible y carbon en parches con grietas largas
    siguiendo la veta (alligatoring) y cortas cruzadas, no celdas."""
    r = np.random.default_rng(seed)
    col, h, rough, metal, ao, ns, t = wood(n, seed, hexc('6A5037'), hexc('2F2118'), nplank, 0.74, tile, tint=.10,
                                           ring_mm=(3.0, 6.0), warp_rings=1.8, pore=.5, grime=.55, gap_mm=1.4,
                                           wear=.3, knots=.3, contrast=.16)
    ph = n / nplank
    rowid = np.minimum((np.arange(n) / ph).astype(int), nplank - 1)
    shift = r.integers(0, n, nplank)[rowid]
    patch = noise(n, 2.5, 5, seed + 20) + 0.6 * noise(n, 9, 18, seed + 21)
    cm = ss(patch, -0.1, 0.9)                       # cobertura de carbon (~45 %), borde suave
    ln = shifted(noise(n, n / 45, n / 3.0, seed + 22), shift)     # grietas largas: cruces por cero alargados en U
    cl = np.exp(-(ln / 0.07) ** 2)
    cx = np.exp(-(noise(n, n / 9, n / 50, seed + 23) / 0.08) ** 2)  # grietas cortas cruzadas, mas escasas
    cx = cx * ss(noise(n, 8, 8, seed + 24), 0.0, 1.0)
    cr = np.clip(np.maximum(cl, 0.8 * cx), 0, 1) * cm
    chr_ = hexc('2E2723') * (0.75 + 1.1 * (t[..., None] - 0.5))          # carbon: la veta asoma tenue
    col = mix(col * 0.82, np.clip(chr_, 0, 1), cm * 0.88)
    ash = ss(noise(n, n / 8, n / 8, seed + 25), 1.2, 2.2) * cm          # ceniza grisacea en motas
    col = mix(col, np.broadcast_to(hexc('4A443E'), col.shape), ash * 0.18)
    col = col * (1 - 0.65 * cr[..., None])
    rough = np.clip(rough + 0.14 * cm - 0.10 * ss(noise(n, 6, 6, seed + 26), 1.0, 2.0) * cm, 0.5, 0.97)
    h = h - 0.9 * cm - 2.2 * cr
    ao = np.clip(ao - 0.55 * cr, 0, 1)
    return col, h, rough, metal, ao, 1.1


def metal_brushed(n, seed, base, dark, green=None, rough_rng=(.2, .45), rough_mu=.28, patina=.5, metal_green=.4):
    streak = noise(n, 10, n / 2.4, seed)
    fine = noise(n, n / 2.5, n / 2.5, seed + 1)
    macro = noise(n, 5, 5, seed + 2)
    mid = noise(n, 14, 14, seed + 3)
    pm = ss(macro + .55 * mid, -0.4, 2.6) * patina * 0.7
    col = base * (1 + 0.07 * streak[..., None] + 0.03 * fine[..., None])
    col = mix(col, np.broadcast_to(dark, col.shape) * (1 + .1 * mid[..., None]), pm)
    gm = np.zeros((n, n), np.float32)
    if green is not None:
        gm = ss(noise(n, 7, 7, seed + 4) + .4 * mid, 1.4, 2.6)
        col = mix(col, np.broadcast_to(green, col.shape) * (1 + .12 * mid[..., None]), gm * 0.65)
    scr = ss(noise(n, n / 14, n / 2.2, seed + 5), 2.0, 3.2)
    col = col * (1 + 0.35 * scr[..., None])
    rough = rough_mu + 0.05 * streak + 0.035 * fine + 0.10 * ss(macro, -.3, 1.6) + 0.14 * pm + 0.10 * gm + 0.08 * scr
    rough = np.clip(rough, rough_rng[0], rough_rng[1])
    metal = np.clip(1 - metal_green * gm, 0, 1)
    h = 0.35 * streak + 0.15 * fine - 0.7 * scr + 0.35 * mid + 0.3 * gm
    ao = np.clip(1 - 0.25 * pm - 0.1 * gm, 0, 1)
    return col, h, rough, metal, ao, 0.35


def iron(n, seed):
    f1, f2, idv = voronoi(n, 12, seed)
    cell = np.clip(f1 * 1.2, 0, 1)
    fine = noise(n, n / 2.5, n / 2.5, seed + 1)
    macro = noise(n, 5, 5, seed + 2)
    scr = ss(noise(n, n / 12, n / 2.2, seed + 3), 2.0, 3.2)
    col = mix(hexc('62646C'), hexc('8E9097'), np.clip(0.5 + .35 * (idv - .5) + .1 * macro, 0, 1))
    col = col * (1 - 0.18 * cell[..., None] + 0.04 * fine[..., None]) * (1 + .3 * scr[..., None])
    rs = ss(noise(n, 9, 9, seed + 4) + .3 * macro, 1.2, 2.2)
    col = mix(col, np.broadcast_to(hexc('8A4A26'), col.shape), rs)
    rough = np.clip(0.52 + 0.08 * macro + 0.05 * fine + 0.30 * rs + 0.08 * scr, 0.35, 0.92)
    # T-628.3f: hierro con pelicula de grasa y polvo (metalico parcial) para que no salga negro donde no hay que reflejar
    metal = np.clip(0.62 + 0.10 * macro + 0.08 * fine - 0.62 * rs, 0.05, 0.85)
    h = -0.9 * cell + 0.2 * fine - 0.6 * scr + 0.5 * rs * fine
    return col, h, rough, metal, np.clip(1 - .25 * cell, 0, 1), 0.55


def rust(n, seed):
    f1, f2, idv = voronoi(n, 16, seed)
    macro = noise(n, 5, 5, seed + 1)
    fine = noise(n, n / 3, n / 3, seed + 2)
    mid = noise(n, 18, 18, seed + 3)
    flake = ss(f2 - f1, 0.0, 0.2)
    t = np.clip(0.5 + 0.3 * macro + 0.15 * mid + 0.25 * (idv - .5), 0, 1)
    col = mix(hexc('5A3626'), hexc('A15A2C'), t) * (1 + 0.1 * fine[..., None])
    col = mix(col, np.broadcast_to(hexc('403A38'), col.shape), ss(-macro - .2 * mid, 0.8, 1.8) * .6)
    col = col * (0.55 + 0.45 * flake[..., None])
    rough = np.clip(0.80 + 0.08 * fine - 0.12 * ss(macro, 0.8, 2.0), 0.55, 0.97)
    metal = np.clip(0.12 + 0.35 * ss(-macro, 0.4, 1.8), 0, 0.6)
    h = 0.9 * flake + 0.4 * mid + 0.25 * fine
    return col, h, rough, metal, np.clip(0.4 + 0.6 * flake, 0, 1), 0.85


def soot(n, seed):
    fine = noise(n, n / 3, n / 3, seed)
    macro = noise(n, 4, 4, seed + 1)
    wipe = noise(n, 6, n / 3, seed + 2)
    t = np.clip(0.45 + 0.18 * macro + 0.12 * wipe + 0.05 * fine, 0, 1)
    col = mix(hexc('34312F'), hexc('67625C'), t)
    rough = np.clip(0.9 + 0.05 * fine - 0.08 * ss(wipe, .8, 2), 0.7, 0.98)
    return col, 0.4 * fine + 0.3 * wipe, rough, np.zeros((n, n), np.float32), np.clip(1 - .2 * ss(-macro, .5, 2), 0, 1), 0.35


def plaster(n, seed):
    """Yeso viejo (T-628.3f): relieve bajo, manchas de humedad con borde marcado y grietas finas."""
    trowel = noise(n, 5, 4, seed)
    fine = noise(n, n / 3, n / 3, seed + 1)
    mid = noise(n, 40, 40, seed + 2)
    macro = noise(n, 3, 3, seed + 3)
    # grietas finas: cruces por cero de ruido de baja frecuencia, solo en zonas; hilos de 1-2 px
    z1 = np.exp(-(noise(n, 10, 10, seed + 4) / 0.028) ** 2) * ss(noise(n, 3, 3, seed + 5), 0.6, 1.6)
    z2 = np.exp(-(noise(n, 18, 18, seed + 6) / 0.022) ** 2) * ss(noise(n, 4, 4, seed + 7), 1.1, 1.9)
    cr = np.clip(np.maximum(z1, z2), 0, 1)
    col = np.broadcast_to(hexc('83786A'), (n, n, 3)).copy()
    col = col * (1 + 0.03 * fine[..., None] + 0.04 * mid[..., None] + 0.03 * trowel[..., None])
    # humedad: mancha ocre-parda de contorno irregular con halo mas oscuro en el borde (marca de marea)
    dm = noise(n, 4, 4, seed + 8) + 0.35 * noise(n, 14, 14, seed + 9)
    blot = ss(dm, 0.8, 1.9)
    tide = np.exp(-((dm - 0.8) / 0.12) ** 2) * 0.9 + np.exp(-((dm - 1.35) / 0.1) ** 2) * 0.5
    col = mix(col, np.broadcast_to(hexc('6E5A42'), col.shape), blot * 0.55)
    col = col * (1 - 0.22 * tide[..., None])
    st = ss(macro + .4 * mid, 0.5, 2.0)
    col = mix(col, np.broadcast_to(hexc('5E4C3A'), col.shape), st * 0.25)
    col = col * (1 - 0.45 * cr[..., None])
    rough = np.clip(0.88 + 0.04 * fine - 0.05 * blot, 0.7, 0.97)
    h = 0.12 * trowel + 0.12 * mid + 0.12 * fine - 0.7 * cr - 0.1 * blot
    return col, h, rough, np.zeros((n, n), np.float32), np.clip(1 - 0.5 * cr - 0.1 * blot, 0, 1), 0.7


def paper(n, seed):
    per = 8  # 4 bandas por metro en un tile de 2 m (0.25 m cada una); 8 rombos por tile en V
    u = (np.arange(n)[None, :] / n * per)
    v = (np.arange(n)[:, None] / n * per)
    fu = u % 1.0
    row = np.floor(v)
    fu2 = ((u + 0.5 * (row % 2)) % 1.0) - 0.5
    fv2 = (v % 1.0) - 0.5
    a = np.abs(fu2) * 1.5 + np.abs(fv2) * 1.0
    motif = ss(0.34 - a, 0.0, 0.05) * (1 - ss(0.20 - a, 0.0, 0.04) * 0.6)
    pin = ss(0.035 - np.abs(fu - 0.5), 0.0, 0.015) + ss(0.012 - np.minimum(fu, 1 - fu), 0.0, 0.008)
    fibre = noise(n, n / 2.5, n / 2.5, seed)
    macro = noise(n, 4, 3, seed + 1)
    drip = noise(n, 14, 3, seed + 2)
    fox = np.clip((noise(n, n / 12, n / 12, seed + 3) - 2.0) * 2.5, 0, 1)
    base = hexc('5E664B') * (1 + 0.03 * fibre[..., None])
    col = mix(base, np.broadcast_to(hexc('7C8461'), base.shape), np.clip(motif, 0, 1) * 0.9)
    col = mix(col, np.broadcast_to(hexc('414A33'), base.shape), np.clip(pin, 0, 1) * 0.7)
    stain = ss(macro + 0.6 * drip, 0.7, 2.2)
    col = mix(col, col * hexc('8A6A44') * 1.9, stain * 0.65)
    col = mix(col, np.broadcast_to(hexc('7A5A34'), col.shape), fox * 0.6)
    rough = np.clip(0.84 - 0.28 * np.clip(motif, 0, 1) + 0.05 * fibre + 0.06 * stain, 0.4, 0.95)
    h = 0.6 * np.clip(motif, 0, 1) - 0.25 * np.clip(pin, 0, 1) + 0.15 * fibre
    return col, h, rough, np.zeros((n, n), np.float32), np.clip(1 - 0.25 * np.clip(pin, 0, 1) - 0.1 * stain, 0, 1), 0.5


def leather(n, seed, base, hi, cells, rough_mu, wornamt=0.5, crack=0.0):
    f1, f2, idv = voronoi(n, cells, seed)
    ridge = ss(f2 - f1, 0.0, 0.28)
    fine = noise(n, n / 3, n / 3, seed + 1)
    wr = noise(n, 18, 18, seed + 2)
    macro = noise(n, 4, 4, seed + 3)
    worn = ss(macro, 0.3, 1.7) * wornamt
    t = np.clip(0.35 + 0.35 * (idv - .5) + 0.10 * wr + 0.5 * worn, 0, 1)
    col = mix(base, hi, t) * (0.62 + 0.38 * ridge[..., None]) * (1 + 0.04 * fine[..., None])
    ck = np.exp(-(noise(n, 10, 10, seed + 4) / 0.06) ** 2) * ss(macro, 0.0, 1.4) * crack
    col = col * (1 - 0.6 * ck[..., None])
    rough = np.clip(rough_mu + 0.06 * fine + 0.1 * (1 - ridge) - 0.16 * worn + 0.1 * ck, 0.25, 0.9)
    h = 1.0 * ridge + 0.25 * wr + 0.15 * fine - 1.5 * ck
    return col, h, rough, np.zeros((n, n), np.float32), np.clip(0.45 + 0.55 * ridge - 0.3 * ck, 0, 1), 0.6


def weave(n, seed, col_a, col_b, threads, rough_mu, fuzz=0.15, bands=0.0):
    u = np.arange(n)[None, :] / n * threads
    v = np.arange(n)[:, None] / n * threads
    tu, tv = np.floor(u), np.floor(v)
    over = ((tu + tv) % 2).astype(np.float32)
    fu, fv = u % 1.0, v % 1.0
    th_u = np.sin(np.pi * fu) ** 0.8
    th_v = np.sin(np.pi * fv) ** 0.8
    prof = over * th_u + (1 - over) * th_v
    fz = noise(n, n / 2.5, n / 2.5, seed)
    lo = noise(n, 4, 4, seed + 1)
    wn = noise(n, threads * 0.6, threads * 0.6, seed + 2)
    t = np.clip(0.5 + 0.22 * lo + 0.15 * wn + 0.25 * (over - .5), 0, 1)
    col = mix(col_a, col_b, t) * (0.5 + 0.5 * prof[..., None]) * (1 + fuzz * 0.5 * fz[..., None])
    if bands:
        b = ss(np.sin(2 * np.pi * (np.arange(n)[None, :] / n * 4 + 0.1 * lo)), 0.55, 0.9) * bands
        col = col * (1 - 0.25 * b[..., None])
    stn = ss(noise(n, 3, 3, seed + 3), 0.8, 2.2)
    col = col * (1 - 0.3 * stn[..., None])
    rough = np.clip(rough_mu + 0.04 * fz - 0.04 * prof, 0.6, 0.98)
    return col, 1.0 * prof + 0.2 * fz, rough, np.zeros((n, n), np.float32), np.clip(0.55 + 0.45 * prof, 0, 1), 0.6


def bone(n, seed):
    vein = noise(n, 14, n / 3, seed)
    fine = noise(n, n / 3, n / 3, seed + 1)
    macro = noise(n, 4, 4, seed + 2)
    pore = np.clip((noise(n, n / 10, n / 10, seed + 3) - 1.8) * 2.5, 0, 1)
    t = np.clip(0.55 + 0.18 * macro + 0.10 * vein, 0, 1)
    col = mix(hexc('A28C66'), hexc('CFC1A0'), t) * (1 + 0.03 * fine[..., None])
    col = col * (1 - 0.5 * pore[..., None])
    rough = np.clip(0.48 + 0.08 * vein + 0.05 * fine + 0.2 * pore - 0.1 * ss(macro, .5, 2), 0.25, 0.85)
    return col, 0.25 * vein + 0.15 * fine - 1.0 * pore, rough, np.zeros((n, n), np.float32), np.clip(1 - .4 * pore, 0, 1), 0.35


def linen(n, seed):
    """Funda de almohada (T-628.3f): tela fina y arrugada, blanco roto sucio con alguna mancha."""
    col, h, rough, metal, ao, ns = weave(n, seed, hexc('817967'), hexc('A69D8A'), 110, 0.93, .12)
    big = noise(n, 5, 5, seed + 10)
    cre = np.exp(-(np.abs(noise(n, 7, 7, seed + 11)) / 0.22) ** 2)          # valles de las arrugas
    cre2 = np.exp(-(np.abs(noise(n, 14, 10, seed + 12)) / 0.2) ** 2) * ss(big, -.2, 1.2)
    wr = np.clip(np.maximum(cre, 0.7 * cre2), 0, 1)
    col = col * (1 - 0.18 * wr[..., None]) * (1 + 0.05 * noise(n, 6, 6, seed + 13)[..., None])
    sp = ss(noise(n, 4, 4, seed + 14) + 0.4 * noise(n, 16, 16, seed + 15), 1.0, 2.3)
    col = mix(col, np.broadcast_to(hexc('8A7852'), col.shape), sp * 0.5)         # sudor/humedad amarillenta
    h = h * 0.35 + 1.4 * (np.minimum(cre, 1) * -1) + 0.5 * big
    ao = np.clip(ao * (1 - 0.35 * wr), 0, 1)
    return col, h, rough, metal, ao, 0.9


def stain(n, seed):
    macro = noise(n, 6, 6, seed)
    mid = noise(n, 20, 20, seed + 1)
    fine = noise(n, n / 3, n / 3, seed + 2)
    t = np.clip(0.4 + 0.3 * macro + 0.2 * mid, 0, 1)
    col = mix(hexc('2E2018'), hexc('5C4430'), t) * (1 + .04 * fine[..., None])
    wet = ss(macro + .5 * mid, 0.0, 1.6)
    rough = np.clip(0.55 - 0.32 * wet + 0.06 * fine, 0.2, 0.8)
    return col, 0.4 * mid + 0.15 * fine, rough, np.zeros((n, n), np.float32), np.clip(1 - .2 * (1 - wet), 0, 1), 0.3


def enamel(n, seed):
    f1, f2, idv = voronoi(n, 11, seed)
    cr = 1 - ss(f2 - f1, 0.0, 0.035)
    macro = noise(n, 4, 4, seed + 1)
    fine = noise(n, n / 3, n / 3, seed + 2)
    chip = np.clip((noise(n, n / 14, n / 14, seed + 3) - 2.1) * 3, 0, 1)
    col = np.broadcast_to(hexc('B2A88F'), (n, n, 3)) * (1 + 0.05 * macro[..., None] + .02 * fine[..., None])
    col = mix(col, col * hexc('8A7A60') * 1.5, ss(macro, 0.8, 2.2) * .5)
    col = col * (1 - 0.5 * cr[..., None] * ss(macro, -1.0, 1.0)[..., None])
    col = mix(col, np.broadcast_to(hexc('3A3430'), col.shape), chip * 0.8)
    rough = np.clip(0.34 + 0.07 * fine + 0.1 * macro * .5 + 0.25 * cr + 0.3 * chip, 0.2, 0.85)
    return col, 0.2 * fine - 0.8 * cr - 1.0 * chip, rough, np.zeros((n, n), np.float32), np.clip(1 - .3 * cr, 0, 1), 0.3


NPLANK = {'oak': 10, 'walnut': 4, 'mahog': 4, 'burnt': 6}   # bandas (tablas) por tile en V; las usa el mapeo de UV por pieza

# nombre -> (tamano px, lado del tile en metros, funcion)
SETS = {
    'oak': (2048, 2.0, lambda n: wood(n, 11, hexc('8E6E4B'), hexc('4E3626'), 10, 0.64, tile=2.0, tint=.10, ring_mm=(3.0, 7.0), pore=.9, wear=.6, knots=.5)[:6]),
    'walnut': (1024, 1.0, lambda n: wood(n, 21, hexc('64463A'), hexc('2F2018'), 4, 0.52, tile=1.0, tint=.08, ring_mm=(3.0, 6.0), pore=.5, wear=.8, knots=.35, contrast=.18)[:6]),
    'mahog': (1024, 1.0, lambda n: wood(n, 31, hexc('7E4434'), hexc('3A1C16'), 4, 0.46, tile=1.0, tint=.08, ring_mm=(3.0, 6.0), pore=.45, wear=.9, knots=.2, contrast=.16)[:6]),
    'burnt': (1024, 1.0, lambda n: burnt(n, 41, 1.0, 6)),
    'brass': (512, 0.5, lambda n: metal_brushed(n, 51, hexc('A07C3A'), hexc('6A5230'), None, (.2, .45), .27, .5)),
    'copper': (512, 0.5, lambda n: metal_brushed(n, 61, hexc('A8643F'), hexc('4A2A1C'), hexc('3F7F68'), (.25, .6), .33, .5, .5)),
    'iron': (512, 0.5, lambda n: iron(n, 71)),
    'rust': (512, 0.5, lambda n: rust(n, 81)),
    'soot': (512, 1.0, lambda n: soot(n, 91)),
    'plaster': (1024, 2.0, lambda n: plaster(n, 101)),
    'paper': (1024, 2.0, lambda n: paper(n, 111)),
    'leather': (512, 0.5, lambda n: leather(n, 121, hexc('4A2418'), hexc('87513A'), 36, 0.55, .55, .4)),
    'leatherb': (512, 0.5, lambda n: leather(n, 131, hexc('2E2018'), hexc('59432F'), 52, 0.45, .5, .3)),
    'cloth': (512, 0.5, lambda n: weave(n, 141, hexc('4C5E70'), hexc('7A8C9C'), 64, 0.92)),
    'blanket': (512, 0.5, lambda n: weave(n, 151, hexc('6A2A26'), hexc('9A524A'), 28, 0.95, .3, .8)),
    'bone': (512, 0.5, lambda n: bone(n, 161)),
    'linen': (512, 0.5, lambda n: linen(n, 191)),
    'stain': (512, 1.0, lambda n: stain(n, 171)),
    'enamel': (512, 0.5, lambda n: enamel(n, 181)),
}


def save(name):
    n, tile, fn = SETS[name]
    col, h, rough, metal, ao, ns = fn(n)
    col = np.clip(col, 0, 1)
    nrm = to_normal(h.astype(np.float32), ns)
    orm = np.stack([np.clip(ao, 0, 1), np.clip(rough, 0, 1), np.clip(metal, 0, 1)], -1)

    def w(arr, path, **kw):
        im = Image.fromarray((np.flipud(arr) * 255 + .5).astype(np.uint8), 'RGB')
        os.makedirs(os.path.dirname(path), exist_ok=True)
        im.save(path, **kw)
    w(col, f'{OUT}/{name}_albedo.png')
    w(nrm, f'{OUT}/{name}_normal.png')
    w(orm, f'{OUT}/{name}_orm.png')
    w(col, f'{JPG}/{name}_albedo.jpg', quality=90, subsampling=0)
    w(nrm, f'{JPG}/{name}_normal.jpg', quality=92, subsampling=0)
    st = dict(size=n, tile_m=tile, px_per_m=n / tile,
              albedo_mean=[round(float(x), 3) for x in col.reshape(-1, 3).mean(0)],
              rough_min=round(float(rough.min()), 3), rough_max=round(float(rough.max()), 3), rough_std=round(float(rough.std()), 3),
              metal_mean=round(float(metal.mean()), 3), nplank=NPLANK.get(name, 0))
    print(name, json.dumps(st))
    return st


if __name__ == '__main__':
    names = sys.argv[1:] or list(SETS)
    allst = {}
    for nm in names:
        allst[nm] = save(nm)
    p = JPG + '/../sets_stats.json'
    old = json.load(open(p)) if os.path.exists(p) else {}
    old.update(allst)
    json.dump(old, open(p, 'w'), indent=1)
