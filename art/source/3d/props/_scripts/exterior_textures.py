"""T-628.3d - Texturas PBR repetibles del EXTERIOR de la casa steampunk (pizarra, ladrillo, piedra, tablas, barro,
terreno y verdin de cobre).

Python de sistema (numpy + PIL), SIN Blender. Periodicas por construccion (ruido filtrado en frecuencia y voronoi envuelto).
Las funciones auxiliares (noise, voronoi, ss, ...) son copia de steampunk_textures.py: ese fichero lo retoca otro agente (3f)
y no se importa para no depender de su estado.

Salidas por set (convencion glTF, V arriba; ORM = R oclusion, G rugosidad, B metalico):
  art/source/2d/textures/steampunk/exterior/<set>_albedo.png | _normal.png | _orm.png
  art/source/2d/textures/steampunk/exterior/_glb/<set>_albedo.jpg | _normal.jpg   (copias ligeras para el .glb)
  art/source/2d/textures/steampunk/exterior/sets_stats.json
slate_b y slate_c solo llevan albedo (variantes de color: comparten normal y ORM con `slate`).

Uso:  python exterior_textures.py [set ...]      (sin argumentos, todos)
"""
import os
import sys
import json
import numpy as np
from PIL import Image

ROOT = '.'
OUT = ROOT + '/art/source/2d/textures/steampunk/exterior'
JPG = OUT + '/_glb'


# ---------------------------------------------------------------- utilidades (copia de steampunk_textures.py)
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


def bc(c, n):
    return np.broadcast_to(c, (n, n, 3))


# ---------------------------------------------------------------- generadores
# Cada uno devuelve (albedo sRGB n,n,3 | altura | rugosidad | metalico | ao, fuerza_normal)

def siding(n, seed, tile, paint, bare, mildew, peel=0.35, rot=0.0, rough_mu=0.8, crack_amt=0.5, clump=True):
    """Tabla de revestimiento erosionada (T-628.3d). Una sola superficie sin juntas (cada tabla es una pieza suelta que
    se mapea con desplazamiento aleatorio). Veta fina y recta por U; pintura oscura levantada en parches alargados por U
    que deja ver madera gris descubierta; grietas de secado largas; manchas de moho. Sin ondas gordas."""
    ppm = n / (tile * 1000.0)                                   # px por mm
    nr = max(int(tile * 1000 / 4.5), 8)                         # anillos por tile (~4.5 mm)
    ys = (np.arange(n, dtype=np.float32) / n)[:, None]
    fib = noise(n, 3.0, n / 2.0, seed + 1)                      # pelos de veta: largos por U, de 1 px por V
    fib2 = noise(n, 5.0, n / 6.0, seed + 2)                     # rayas algo mas anchas
    warp = noise(n, 2.0, 7.0, seed + 3)
    pos = ys * nr + 0.9 * warp + 0.4 * noise(n, 4, 14, seed + 4)
    frac = pos % 1.0
    lw = ss(frac, 0.5, 0.9) * (1 - ss(frac, 0.92, 1.0))         # madera tardia
    t = np.clip(0.5 + 0.10 * fib + 0.06 * fib2 - 0.16 * (lw - 0.3), 0, 1)
    wood = mix(bare * 0.42, bare * (1.05 if clump else 1.25), ss(t, 0.3, 0.75))  # madera gris descubierta con la veta marcada (3h: menos contraste)
    # pintura: tono casi liso con la veta asomando
    pcol = paint * (1 + 0.16 * fib2[..., None] + 0.14 * fib[..., None])
    # parches de pintura levantada: alargados por U, bordes irregulares
    pm = noise(n, 9, 22, seed + 5) + 0.7 * noise(n, 30, n / 10, seed + 6) + 0.35 * noise(n, n / 10, n / 25, seed + 19)
    thr = 2.0 - 1.4 * peel
    bare_m = ss(pm, thr, thr + 0.12)
    bare_m = np.clip(bare_m + (0.3 if clump else 0.6) * ss(noise(n, 3, n / 40, seed + 7), 1.9, 2.5), 0, 1)
    if clump:   # 3h: pocas motas, AGRUPADAS en zonas del tile (el resto de la tabla casi sin ellas) y de intensidad distinta cada una
        zone_b = ss(noise(n, 2.2, 2.2, seed + 30), 0.1, 1.3)
        amp = 0.45 + 0.55 * ss(noise(n, 12, 12, seed + 31), -0.6, 1.0)
        bare_m = bare_m * (0.12 + 0.88 * zone_b) * amp
    col = mix(pcol, wood, bare_m)
    # moho/humedad
    mm = ss(noise(n, 3, 3, seed + 8) + 0.5 * noise(n, 9, 9, seed + 9), 0.5, 1.8)
    col = mix(col, np.broadcast_to(mildew, col.shape) * (0.8 + 0.2 * t[..., None]), mm * 0.5)
    # grietas de secado: lineas finas siguiendo la veta, solo en zonas
    ln = noise(n, 8.0, n / 3.0, seed + 10)
    zone = ss(noise(n, 3, 3, seed + 11), 0.2, 1.4)
    crack = np.exp(-(ln / 0.07) ** 2) * zone * crack_amt
    col = col * (1 - 0.7 * crack[..., None])
    # clavos con regata de oxido (pocos)
    r = np.random.default_rng(seed + 12)
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32)
    nail = np.zeros((n, n), np.float32)
    streak = np.zeros((n, n), np.float32)
    for _ in range(3):
        cu, cv = r.random() * n, r.random() * n
        dx = ((xx - cu + n / 2) % n) - n / 2
        dy = ((yy - cv + n / 2) % n) - n / 2
        nail = np.maximum(nail, np.exp(-((dx * dx + dy * dy) / (2.2 * ppm) ** 2)))
        sl = np.clip(dy / (40 * ppm), 0, 1) * (np.abs(dy) < 80 * ppm)
        streak = np.maximum(streak, np.exp(-(dx / (2.2 * ppm)) ** 2) * (1 - sl) * (dy > 0) * (dy < 80 * ppm))
    col = mix(col, np.broadcast_to(hexc('120F0D'), col.shape), nail * 0.9)
    col = mix(col, np.broadcast_to(hexc('3A2A1E'), col.shape), streak * 0.5)
    if rot:                                                     # podrida: mas oscura, esponjosa, grietas anchas
        sp = ss(noise(n, 5, 5, seed + 13) + 0.5 * noise(n, 14, 14, seed + 14), 0.3, 1.5) * rot
        col = col * (1 - 0.35 * sp[..., None])
    # alturas: la veta tardia sobresale; pintura sobre madera descubierta; grietas hundidas
    h = 0.30 * fib + 0.14 * fib2 + 0.5 * lw * bare_m - 0.7 * bare_m - 2.2 * crack - 0.8 * nail \
        + (0.25 * noise(n, 40, 40, seed + 15) * (1 + rot))
    rough = np.clip(rough_mu + 0.05 * fib + 0.07 * bare_m + 0.07 * mm - 0.05 * (1 - bare_m) * (1 - mm)
                    + 0.05 * rot * sp if rot else rough_mu + 0.05 * fib + 0.07 * bare_m + 0.07 * mm, 0.5, 0.97)
    ao = np.clip(1 - 0.75 * crack - 0.4 * nail - 0.18 * bare_m * (1 - t), 0, 1)
    return col, h, rough, np.zeros((n, n), np.float32), ao, 0.9


def oak_ext(n, seed, tile, door=False):
    """Roble del EXTERIOR (T-628.3h): gris, oscuro y curtido (el del interior es naranja y limpio). Veta recta por U, plateado por
    la intemperie, manchas de humedad, grietas de secado y suciedad. door=True: textura NO repetida de la puerta (tile = 2.1 m, U = altura
    local de la hoja, V = ancho desde la bisagra) con 5 tablones, barro salpicado en el pie, chorreras y grasa de mano en el pomo."""
    ppm = n / (tile * 1000.0)
    nr = max(int(tile * 1000 / 6.0), 8)
    ys = (np.arange(n, dtype=np.float32) / n)[:, None]
    xl = ys * tile                                              # V en metros (door: ancho desde la bisagra)
    zl = (np.arange(n, dtype=np.float32) / n)[None, :] * tile   # U en metros (door: altura local)
    fib = noise(n, 3.0, n / 2.0, seed + 1)
    fib2 = noise(n, 5.0, n / 6.0, seed + 2)
    warp = noise(n, 2.0, 7.0, seed + 3)
    pos = ys * nr + 0.9 * warp + 0.4 * noise(n, 4, 14, seed + 4)
    pw = np.full((n, 1), 0.5, np.float32)
    jn = np.zeros((n, n), np.float32)
    if door:
        pw_w = 0.2548
        pid = np.floor((xl + 0.028) / pw_w).astype(np.float32)
        r = np.random.default_rng(seed + 40)
        rnd = r.random(12).astype(np.float32)
        pos = pos + (rnd[np.clip(pid, 0, 11).astype(int)] * 9.0)          # cada tablon con anillos distintos
        pw = (0.82 + 0.28 * rnd[np.clip(pid + 5, 0, 11).astype(int)])      # y su propio tono
        dj = np.abs(((xl + 0.028) % pw_w + pw_w / 2) % pw_w - pw_w / 2)
        jn = np.exp(-(dj / 0.0032) ** 2) * ((xl > -0.01) & (xl < 1.25))
        jn = np.broadcast_to(jn, (n, n)).astype(np.float32)
    frac = pos % 1.0
    lw = ss(frac, 0.5, 0.9) * (1 - ss(frac, 0.92, 1.0))
    t = np.clip(0.5 + 0.12 * fib + 0.07 * fib2 - 0.20 * (lw - 0.3), 0, 1)
    dark, light = hexc('2A2520'), hexc('5C554B')
    col = mix(bc(dark, n), bc(light, n), ss(t, 0.25, 0.8))
    col = mix(col, bc(hexc('4B3C2D'), n), ss(noise(n, 4, 4, seed + 5), 0.0, 1.6) * 0.30)   # resto de color de roble bajo el gris
    sil = ss(noise(n, 4, n / 12.0, seed + 6) + 0.5 * noise(n, 10, n / 20.0, seed + 7), 0.4, 1.7)
    col = mix(col, bc(hexc('66645D'), n) * (0.78 + 0.22 * t[..., None]), sil * 0.33)       # plateado
    damp = ss(noise(n, 3, 3, seed + 8) + 0.4 * noise(n, 9, 9, seed + 9), 0.8, 2.3)
    col = col * (1 - 0.26 * damp[..., None])
    ln = noise(n, 8.0, n / 3.0, seed + 10)
    zone = ss(noise(n, 3, 3, seed + 11), 0.2, 1.4)
    crack = np.exp(-(ln / 0.07) ** 2) * zone
    col = col * (1 - 0.65 * crack[..., None])
    col = col * (1 - 0.10 * ss(noise(n, n / 6.0, n / 6.0, seed + 12), 0.4, 2.0)[..., None])    # mugre fina
    col = col * pw[..., None] if door else col
    col = col * (1 - 0.8 * jn[..., None])
    dirt = np.zeros((n, n), np.float32)
    grease = np.zeros((n, n), np.float32)
    if door:
        edge = 0.30 + 0.10 * noise(n, 8, 8, seed + 13) + 0.05 * noise(n, 30, 30, seed + 14)
        dirt = 1 - ss(zl, edge - 0.14, edge + 0.10)              # barro y salpicaduras en el pie
        spl = ss(noise(n, n / 10.0, n / 10.0, seed + 15), 1.0, 2.0) * (1 - ss(zl, 0.25, 0.75))
        rain = ss(noise(n, 4.0, n / 9.0, seed + 16), 0.9, 2.1) * (1 - ss(zl, 0.4, 1.5))      # chorreras que suben desde el pie
        dirt = np.clip(dirt * 0.85 + spl * 0.6 + rain * 0.35, 0, 1)
        col = mix(col, bc(hexc('1B150F'), n) * (0.85 + 0.3 * noise(n, 40, 40, seed + 17)[..., None] * 0.3), dirt * 0.75)
        hz, hx = 1.0, 1.035                                        # pomo de latón: z local 1.0, x local 1.035 (brass.001 en -0.815,1.6)
        d2 = ((zl - hz) / 0.9) ** 2 + (xl - hx) ** 2
        grease = np.exp(-d2 / (2 * 0.09 ** 2)) * (0.75 + 0.25 * noise(n, 30, 30, seed + 18))
        grease = np.clip(grease + 0.45 * np.exp(-(((zl - 1.0) / 0.26) ** 2 + ((xl - hx) / 0.055) ** 2)), 0, 1)
        col = mix(col, bc(hexc('120E0A'), n), grease * 0.85)
        top = ss(zl, 1.6, 2.1) * (1 - ss(zl, 2.12, 2.3))
        col = col * (1 + 0.10 * top[..., None])                    # arriba la lluvia lava y aclara un poco
    h = 0.30 * fib + 0.14 * fib2 + 0.5 * lw - 2.0 * crack - 2.4 * jn + 0.2 * noise(n, 40, 40, seed + 19) - 0.3 * dirt
    rough = np.clip(0.80 + 0.05 * fib - 0.08 * damp + 0.08 * dirt - 0.20 * grease, 0.45, 0.97)
    ao = np.clip(1 - 0.7 * crack - 0.8 * jn - 0.15 * dirt, 0, 1)
    return col, h, rough, np.zeros((n, n), np.float32), ao, 0.9


def slate(n, seed, tile=1.0):
    """Pizarra de cubierta (T-628.3d): una sola superficie de clivaje, gris frio casi neutro, grano fino de mica,
    laminas desprendidas (delaminacion) con borde irregular, costras de liquen apagadas y vetas de oxido. Se mapea por
    pieza suelta con desplazamiento aleatorio."""
    base = hexc('3A3C40')
    layers = noise(n, 4.0, n / 14.0, seed + 1)                  # clivaje muy tenue, no veta de madera
    mott = noise(n, 6, 6, seed + 3) + 0.5 * noise(n, 18, 18, seed + 4)
    grain = noise(n, n / 2.5, n / 2.5, seed + 5)
    grain2 = noise(n, n / 7.0, n / 7.0, seed + 15)
    tone = 1 + 0.035 * layers + 0.12 * mott + 0.07 * grain + 0.06 * grain2
    col = base * tone[..., None]
    # laminas desprendidas: manchas con borde ragged mas claras y rugosas, con filo
    fl = noise(n, 10, 10, seed + 6) + 0.7 * noise(n, 36, 36, seed + 16) + 0.25 * noise(n, 110, 110, seed + 17)
    flake = ss(fl, 1.1, 1.25)
    rim = ss(fl, 0.95, 1.1) * (1 - flake)
    col = col * (1 + 0.20 * flake[..., None] + 0.28 * rim[..., None])
    # mica: puntos claros dispersos
    mica = ss(noise(n, n / 2.0, n / 2.0, seed + 18), 2.5, 3.4)
    col = col * (1 + 0.5 * mica[..., None])
    wet = ss(noise(n, 3, 5, seed + 7), 0.4, 1.5)
    col = col * (1 - 0.22 * wet[..., None])
    rs = ss(noise(n, n / 20, 4, seed + 8) + 0.5 * noise(n, 6, 6, seed + 9), 1.2, 2.5)
    col = mix(col, bc(hexc('4A3A2E'), n), rs * 0.30)
    # liquen: costras irregulares y apagadas (nada de motas redondas)
    patch = ss(noise(n, 4, 4, seed + 11), 1.0, 1.9)
    crust = noise(n, 22, 22, seed + 12) + 0.7 * noise(n, 70, 70, seed + 13)
    lich = ss(crust, 0.5, 0.9) * patch
    lcol = mix(bc(hexc('4B5547'), n), bc(hexc('6A695C'), n), ss(noise(n, 12, 12, seed + 14), -0.4, 0.9))
    col = mix(col, lcol * (0.85 + 0.2 * grain[..., None]), np.clip(lich * 0.85, 0, 1))
    h = 0.3 * layers + 0.3 * grain + 0.15 * grain2 + 1.1 * flake + 0.6 * rim + 0.9 * lich + 0.4 * mott - 0.4 * mica
    rough = np.clip(0.58 + 0.05 * layers - 0.14 * wet + 0.30 * lich + 0.10 * flake + 0.05 * grain - 0.08 * mica, 0.35, 0.95)
    ao = np.clip(1 - 0.3 * rim - 0.15 * lich, 0, 1)
    return col, h, rough, np.zeros((n, n), np.float32), ao, 1.0


def slate_variant(col, n, seed, kind):
    """Variantes de color de la pizarra (comparten normal y ORM): b mas fria y oscura, c verdosa con mas musgo."""
    if kind == 'b':
        c = col * np.array([0.86, 0.90, 1.0], np.float32)
        return np.clip(c, 0, 1)
    c = col * np.array([0.93, 1.0, 0.93], np.float32)
    mo = ss(noise(n, 4, 4, seed + 31) + 0.5 * noise(n, 14, 14, seed + 32), 0.8, 1.8)
    c = mix(c, bc(hexc('2D372A'), n) * (0.9 + 0.1 * noise(n, 40, 40, seed + 33)[..., None]), mo * 0.5)
    return np.clip(c, 0, 1)


def brick(n, seed, tile=0.9):
    """Muro de ladrillo ennegrecido (T-628.3d): aparejo a soga, ladrillo 215x65 con junta de 10 mm. tile = 4 ladrillos
    de ancho y 12 hiladas (0.9 m x 0.9 m). Tono por ladrillo, hollin, mortero hundido y erosionado, desconchones."""
    r = np.random.default_rng(seed)
    cols, rows = 4, 12
    ys, xs = np.mgrid[0:n, 0:n].astype(np.float32) / n
    row = np.floor(ys * rows).astype(int)
    xo = xs * cols + 0.5 * (row % 2)                            # media pieza de desfase por hilada
    # bordes algo irregulares
    jw = noise(n, 18, 18, seed + 1)
    jh = noise(n, 14, 14, seed + 2)
    xo = xo + 0.005 * jw
    yo = ys * rows + 0.025 * jh
    cid = np.floor(xo).astype(int) % cols
    rid = np.floor(yo).astype(int) % rows
    fx = xo - np.floor(xo)
    fy = yo - np.floor(yo)
    mw = 10.0 / 225.0                                           # junta horizontal (fraccion de ladrillo)
    mh = 10.0 / 75.0
    dx = np.minimum(fx, 1 - fx) / mw
    dy = np.minimum(fy, 1 - fy) / mh
    d = np.minimum(dx, dy)
    brickm = ss(d, 0.45, 0.85)                                  # 1 dentro del ladrillo, 0 en la junta
    arris = ss(d, 0.85, 1.9)                                    # arista redondeada
    btone = r.random((rows, cols)).astype(np.float32)[rid, cid]
    bkind = r.random((rows, cols)).astype(np.float32)[rid, cid]
    c_lo, c_hi, c_dk = hexc('36201B'), hexc('55302A'), hexc('1F1715')
    bcol = mix(bc(c_lo, n), bc(c_hi, n), btone * 0.9)
    bcol = mix(bcol, bc(c_dk, n), np.where(bkind > 0.82, 0.7, 0.0).astype(np.float32))   # clinker quemado
    grain = noise(n, n / 3.0, n / 3.0, seed + 3)
    mott = noise(n, 18, 18, seed + 4) + 0.5 * noise(n, 60, 60, seed + 5)
    bcol = bcol * (1 + 0.05 * grain[..., None] + 0.08 * mott[..., None])
    mortar = hexc('3E3B36') * (1 + 0.06 * grain[..., None] + 0.10 * noise(n, 40, 40, seed + 6)[..., None])
    col = mix(mortar, bcol, brickm)
    # hollin: oscurece, mas hacia arriba de cada hilada y en vetas verticales
    sootm = ss(noise(n, 5, 5, seed + 7) + 0.7 * noise(n, 40, 4, seed + 8), 0.2, 1.8)
    col = col * (1 - 0.45 * sootm[..., None])
    # musgo/verdin en las juntas bajas
    green = ss(noise(n, 6, 6, seed + 9), 1.2, 2.2) * (1 - brickm * 0.6)
    col = mix(col, bc(hexc('2F3A2B'), n), green * 0.5)
    # desconchones
    sp = ss(noise(n, 25, 25, seed + 10), 1.6, 2.4) * brickm
    col = col * (1 - 0.35 * sp[..., None])
    h = 0.6 * brickm + 0.25 * arris + 0.25 * grain + 0.20 * mott - 0.8 * sp \
        + 0.15 * noise(n, 120, 120, seed + 11)
    rough = np.clip(0.88 + 0.05 * grain + 0.06 * (1 - brickm) - 0.10 * sp, 0.55, 0.98)
    ao = np.clip(1 - 0.8 * (1 - ss(d, 0.0, 0.9)) - 0.15 * sp, 0, 1)
    return col, h, rough, np.zeros((n, n), np.float32), ao, 1.4


def stone(n, seed, tile=1.0):
    """Sillar de granito ennegrecido (T-628.3d): grano de cristales, picado, fisuras finas, liquen, humedad."""
    base = hexc('3E3F43')
    sp1 = noise(n, n / 2.2, n / 2.2, seed + 1)
    sp2 = noise(n, n / 6.0, n / 6.0, seed + 2)
    mid = noise(n, 24, 24, seed + 3)
    mott = noise(n, 6, 6, seed + 4) + 0.5 * noise(n, 14, 14, seed + 5)
    col = base * (1 + 0.06 * sp1[..., None] + 0.06 * sp2[..., None] + 0.07 * mid[..., None] + 0.12 * mott[..., None])
    # cristales oscuros y claros dispersos (feldespato / mica)
    f1, f2, idv = voronoi(n, 220, seed + 6)
    xt = (1 - ss(f1, 0.2, 0.55)) * (idv > 0.7)
    col = mix(col, bc(hexc('2E2F33'), n), xt * 0.5 * (idv < 0.85))
    col = mix(col, bc(hexc('6A6A66'), n), xt * 0.35 * (idv >= 0.85))
    # picado: agujeros pequenos
    pit = ss(noise(n, n / 5, n / 5, seed + 7), 1.9, 2.7)
    col = col * (1 - 0.45 * pit[..., None])
    # fisuras: lineas finas sinuosas
    cz = noise(n, 5, 14, seed + 8)
    crack = np.exp(-(cz / 0.035) ** 2) * ss(noise(n, 3, 3, seed + 9), 0.9, 1.6)
    col = col * (1 - 0.6 * crack[..., None])
    # humedad y hollin en vetas verticales
    wet = ss(noise(n, 3, 3, seed + 10), 0.4, 1.5)
    col = col * (1 - 0.25 * wet[..., None])
    sv = ss(noise(n, n / 18, 4, seed + 11), 0.9, 2.2)
    col = col * (1 - 0.3 * sv[..., None])
    # liquen en costras
    lm = ss(noise(n, 4, 4, seed + 12), 0.8, 1.8)
    lc = noise(n, 24, 24, seed + 13) + 0.7 * noise(n, 80, 80, seed + 15)
    lich = ss(lc, 0.6, 1.0) * ss(lm, 0.9, 1.6)
    lcol = mix(bc(hexc('4E5A48'), n), bc(hexc('6E6D5C'), n), ss(noise(n, 14, 14, seed + 14), -0.5, 0.8))
    col = mix(col, lcol, np.clip(lich * 0.85, 0, 1))
    h = 0.35 * sp1 + 0.25 * sp2 + 0.6 * mid + 0.8 * mott - 1.6 * pit - 2.0 * crack + 0.9 * lich
    rough = np.clip(0.86 + 0.04 * sp1 - 0.14 * wet + 0.08 * lich - 0.10 * (xt * (idv >= 0.85)), 0.45, 0.97)
    ao = np.clip(1 - 0.6 * pit - 0.7 * crack, 0, 1)
    return col, h, rough, np.zeros((n, n), np.float32), ao, 1.2


def mud(n, seed, tile=6.0):
    """Barro oscuro y mojado del solar (T-628.3d): terrones, guijarros, parches secos agrietados, charcos escasos."""
    macro = noise(n, 7, 7, seed + 1) + 0.5 * noise(n, 20, 20, seed + 2)
    mid = noise(n, 60, 60, seed + 3)
    fine = noise(n, n / 5.0, n / 5.0, seed + 4)
    f1, f2, idv = voronoi(n, 60, seed + 5)
    clod = 1 - ss(f1, 0.0, 0.75)                                # terrones redondeados
    # guijarros (celdas pequenas con id alto)
    g1, g2, gid = voronoi(n, 120, seed + 6)
    peb = (1 - ss(g1, 0.18, 0.4)) * (gid > 0.9)
    # parches secos con grietas de retraccion
    dry = ss(noise(n, 4, 4, seed + 7), 0.7, 1.7)                # 3h: menos parches secos (es barro mojado)
    cf1, cf2, _ = voronoi(n, 26, seed + 8)
    # 3h: las grietas poligonales se rompen: distancia deformada con ruido, anchura variable y cortes aleatorios a lo largo de cada una
    cdist = (cf2 - cf1) + 0.10 * noise(n, 14, 14, seed + 20) + 0.05 * noise(n, 40, 40, seed + 21)
    crack = (1 - ss(cdist, 0.0, 0.09 + 0.05 * ss(noise(n, 9, 9, seed + 22), -0.5, 1.0)))
    crack = crack * ss(noise(n, 22, 22, seed + 23), -0.1, 0.9) * dry * 0.8
    wet = ss(macro, 0.5, 1.5) * (1 - dry)
    puddle = ss(macro + 0.4 * noise(n, 12, 12, seed + 9), 1.9, 2.5) * (1 - dry * 0.7)
    dark, light = hexc('231A13'), hexc('4A3C2D')
    t = np.clip(0.4 + 0.12 * mid + 0.10 * fine + 0.18 * clod * (0.5 + idv * 0.5) + 0.2 * dry - 0.2 * wet, 0, 1)
    col = mix(bc(dark, n), bc(light, n), t)
    col = mix(col, bc(hexc('2E2A25'), n) * (0.6 + 0.8 * idv[..., None]), peb * 0.8)
    col = col * (1 - 0.32 * crack[..., None])
    col = col * (1 - 0.45 * puddle[..., None])
    # paja y hojas muertas: motas alargadas en dos sentidos, solo en zonas
    straw_h = noise(n, n / 5.0, n / 70.0, seed + 10)
    straw_v = noise(n, n / 70.0, n / 5.0, seed + 11)
    st = np.maximum(ss(straw_h, 2.0, 2.8), ss(straw_v, 2.0, 2.8)) * ss(noise(n, 5, 5, seed + 12), 0.2, 1.3)
    col = mix(col, bc(hexc('4A4228'), n) * (0.8 + 0.3 * fine[..., None]), st * 0.6)
    h = 1.0 * clod + 0.35 * mid + 0.25 * fine + 1.6 * peb - 1.8 * crack - 0.8 * wet - 1.5 * puddle + 0.5 * st
    rough = np.clip(0.90 - 0.45 * wet - 0.55 * puddle + 0.05 * dry + 0.04 * fine - 0.1 * peb, 0.06, 0.97)
    ao = np.clip(1 - 0.5 * (1 - clod) * 0.4 - 0.7 * crack - 0.2 * peb, 0, 1)
    return col, h, rough, np.zeros((n, n), np.float32), ao, 1.1


def ground(n, seed, tile=8.0):
    """Tierra de monte oscura, hojarasca y hierba muerta; el solar cercano usa `mud`. Repeticion rota ademas con
    deformacion de UV y variacion de baja frecuencia en el color de vertice (ver house_exterior_pbr.py)."""
    macro = noise(n, 8, 8, seed + 1) + 0.5 * noise(n, 24, 24, seed + 2)
    mid = noise(n, 70, 70, seed + 3)
    fine = noise(n, n / 5.0, n / 5.0, seed + 4)
    f1, f2, idv = voronoi(n, 70, seed + 5)
    clod = 1 - ss(f1, 0.0, 0.8)
    g1, g2, gid = voronoi(n, 100, seed + 6)
    peb = (1 - ss(g1, 0.18, 0.4)) * (gid > 0.93)
    sh = noise(n, n / 6.0, n / 80.0, seed + 7)
    sv = noise(n, n / 80.0, n / 6.0, seed + 8)
    sd1 = noise(n, n / 40.0, n / 40.0, seed + 9)
    gr = np.maximum(np.maximum(ss(sh, 1.7, 2.6), ss(sv, 1.7, 2.6)), ss(sd1, 2.0, 2.8)) * ss(noise(n, 5, 5, seed + 10), -0.3, 1.0)
    leaf = ss(noise(n, n / 12.0, n / 12.0, seed + 11), 1.8, 2.7) * ss(noise(n, 6, 6, seed + 12), 0.0, 1.2)
    wet = ss(macro, 0.4, 1.4)
    t = np.clip(0.38 + 0.12 * mid + 0.10 * fine + 0.12 * clod - 0.18 * wet, 0, 1)
    col = mix(bc(hexc('1B140F'), n), bc(hexc('3D3023'), n), t)
    col = mix(col, bc(hexc('2D2D1C'), n) * (0.8 + 0.4 * fine[..., None]), gr * 0.65)       # hierba seca y verdosa
    col = mix(col, bc(hexc('4A2F1C'), n) * (0.8 + 0.4 * fine[..., None]), leaf * 0.7)      # hojas pardas
    col = mix(col, bc(hexc('2A2823'), n) * (0.6 + 0.8 * idv[..., None]), peb * 0.8)
    h = 0.7 * clod + 0.3 * mid + 0.25 * fine + 1.2 * peb + 0.6 * gr + 0.3 * leaf - 0.5 * wet
    rough = np.clip(0.92 - 0.30 * wet + 0.04 * gr - 0.08 * peb, 0.25, 0.97)
    ao = np.clip(1 - 0.35 * (1 - clod) * 0.6 - 0.1 * gr, 0, 1)
    return col, h, rough, np.zeros((n, n), np.float32), ao, 1.0


def patina(n, seed, tile=0.5):
    """Cobre con verdin (T-628.3d): costra verde azulada apagada sobre cobre pardo oscuro que asoma en vetas de lluvia
    por V. Metalico parcial: el cobre expuesto es metal, la costra no."""
    streak = noise(n, n / 2.5, 7, seed + 1)                     # rayas de escorrentia: largas por V
    streak2 = noise(n, n / 8.0, 3, seed + 2)
    macro = noise(n, 4, 4, seed + 3)
    mid = noise(n, 16, 16, seed + 4)
    fine = noise(n, n / 3.0, n / 3.0, seed + 5)
    crust = ss(0.35 * macro + 0.35 * mid + 0.9 * streak + 0.5 * streak2, 0.3, 1.5) * 0.85   # 1 = costra de verdin (vetas por V)
    cu = mix(bc(hexc('241812'), n), bc(hexc('46302A'), n), ss(0.5 * mid + 0.3 * streak2 + 0.5 * macro, -1, 1.5))
    gcol = mix(bc(hexc('2A4038'), n), bc(hexc('3C5A4F'), n), ss(0.6 * mid + 0.4 * fine, -1.0, 2.0))
    col = mix(cu, gcol, crust)
    col = col * (1 + 0.06 * fine[..., None])
    # nubes de costra mas clara/azulada y goteos oscuros
    blue = ss(noise(n, 9, 9, seed + 6), 1.0, 2.0) * crust
    col = mix(col, bc(hexc('4A6A60'), n), blue * 0.2)
    drip = ss(noise(n, n / 12.0, 4, seed + 7), 1.4, 2.4)
    col = col * (1 - 0.3 * drip[..., None])
    h = 0.5 * fine + 0.8 * mid * crust + 0.6 * crust + 0.2 * streak
    rough = np.clip(0.42 + 0.38 * crust + 0.05 * fine - 0.1 * drip, 0.25, 0.95)
    metal = np.clip(0.75 * (1 - crust) + 0.05, 0, 1).astype(np.float32)
    ao = np.clip(1 - 0.35 * crust * ss(fine, 0.5, 2.0), 0, 1)
    return col, h, rough, metal, ao, 0.8


# nombre -> (px, lado del tile en m, funcion)
SETS = {
    'slate': (1024, 1.0, lambda n: slate(n, 201, 1.0)),
    'brick': (1024, 0.9, lambda n: brick(n, 211, 0.9)),
    'stone': (1024, 1.0, lambda n: stone(n, 221, 1.0)),
    'clap': (1024, 1.0, lambda n: siding(n, 231, 1.0, hexc('3A2E24'), hexc('5E584F'), hexc('2A3128'))),
    'clap_rot': (512, 0.5, lambda n: siding(n, 241, 0.5, hexc('1E1814'), hexc('3E3A34'), hexc('1F2A22'), peel=0.45, rot=0.8,
                                            rough_mu=0.88, crack_amt=0.9)),
    'oak_ext': (512, 1.0, lambda n: oak_ext(n, 281, 1.0)),
    'oak_door': (1024, 2.1, lambda n: oak_ext(n, 291, 2.1, door=True)),
    'mud': (2048, 6.0, lambda n: mud(n, 251, 6.0)),
    'ground': (1024, 8.0, lambda n: ground(n, 261, 8.0)),
    'patina': (512, 0.5, lambda n: patina(n, 271, 0.5)),
}
ALBEDO_ONLY = {'slate_b': ('slate', 'b'), 'slate_c': ('slate', 'c')}


def _w(arr, path, **kw):
    im = Image.fromarray((np.flipud(arr) * 255 + .5).astype(np.uint8), 'RGB')
    os.makedirs(os.path.dirname(path), exist_ok=True)
    im.save(path, **kw)


def save(name):
    n, tile, fn = SETS[name]
    col, h, rough, metal, ao, ns = fn(n)
    col = np.clip(col, 0, 1)
    nrm = to_normal(h.astype(np.float32), ns)
    orm = np.stack([np.clip(ao, 0, 1), np.clip(rough, 0, 1), np.clip(metal, 0, 1)], -1)
    _w(col, f'{OUT}/{name}_albedo.png')
    _w(nrm, f'{OUT}/{name}_normal.png')
    _w(orm, f'{OUT}/{name}_orm.png')
    _w(col, f'{JPG}/{name}_albedo.jpg', quality=90, subsampling=0)
    _w(nrm, f'{JPG}/{name}_normal.jpg', quality=92, subsampling=0)
    st = dict(size=n, tile_m=tile, px_per_m=n / tile,
              albedo_mean=[round(float(x), 3) for x in col.reshape(-1, 3).mean(0)],
              rough_min=round(float(rough.min()), 3), rough_max=round(float(rough.max()), 3),
              rough_mean=round(float(rough.mean()), 3), metal_mean=round(float(metal.mean()), 3))
    print(name, json.dumps(st))
    if name == 'slate':
        for vn, (src, kind) in ALBEDO_ONLY.items():
            vcol = np.clip(slate_variant(col, n, 201, kind), 0, 1)
            _w(vcol, f'{OUT}/{vn}_albedo.png')
            _w(vcol, f'{JPG}/{vn}_albedo.jpg', quality=90, subsampling=0)
            vs = dict(st, albedo_mean=[round(float(x), 3) for x in vcol.reshape(-1, 3).mean(0)], shares=src)
            print(vn, json.dumps(vs))
            st = st  # noqa
            save.extra[vn] = vs
    return st


save.extra = {}

if __name__ == '__main__':
    names = sys.argv[1:] or list(SETS)
    allst = {}
    for nm in names:
        allst[nm] = save(nm)
    allst.update(save.extra)
    p = OUT + '/sets_stats.json'
    old = json.load(open(p)) if os.path.exists(p) else {}
    old.update(allst)
    json.dump(old, open(p, 'w'), indent=1)
