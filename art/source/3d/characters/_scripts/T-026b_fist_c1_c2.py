"""T-026b (revision de Carla, C1 y C2): rompe el acordeon de los dedos del puño derecho de Tento.

Solo mueve vertices (0 triangulos nuevos) de tento_fingers.R (4 dedos x 16 verts + pulgar 16) y de
tento_claws.R (4 piramides x 5 verts). Dedo 0 = meñique (z mas bajo) ... dedo 3 = indice.
Idempotente: la primera vez guarda las coordenadas originales en una propiedad personalizada del
objeto (T026b_orig) y siempre parte de ellas.

Por dedo i (eje de la vara en x=-0.62, y=0):
  1. giro respecto al eje de la vara (ROT, grados)  -> los picos de nudillo no hacen columna
  2. escala de la seccion del tubo alrededor del centro de cada anillo (TUBE)
  3. desplazamiento (SHIFT x,y) y subida en z (DZ) para que los dedos sigan tocandose
Las garras siguen al extremo de su dedo con la misma transformacion.
C2: tento_claws.R en sombreado suave (como tento_claws.L).
"""
import bpy, math
import numpy as np

AX = np.array([-0.62, 0.0])
# meñique, anular, corazon, indice
TUBE = [0.85, 0.93, 1.0, 1.0]
ROT = [-6.0, -2.0, 2.0, 6.0]                      # grados; 4 entre vecinos (pedido: 3-5)
SHIFT = [(0.008, 0.0), (0.0, 0.0), (0.0, 0.0), (0.0, -0.005)]  # +x = hacia la palma, -y = hacia delante
DZ = [0.0048, 0.00115, 0.0, 0.0]                  # mantiene el contacto entre dedos tras escalar


def _orig(o, key):
    if key not in o:
        o[key] = [c for v in o.data.vertices for c in v.co]
    a = np.array(o[key], dtype=float).reshape(-1, 3)
    return a


def _rot2(v, c, s):
    return np.array([c * v[0] - s * v[1], s * v[0] + c * v[1]])


def apply(tube=None, rot=None, shift=None, dz=None):
    fo = bpy.data.objects['tento_fingers.R']; co = bpy.data.objects['tento_claws.R']
    F0 = _orig(fo, 'T026b_orig'); C0 = _orig(co, 'T026b_orig')
    F = F0.copy(); C = C0.copy()
    for i in range(4):
        t = TUBE[i] if tube is None else tube[i]
        r = ROT[i] if rot is None else rot[i]
        sh = SHIFT[i] if shift is None else shift[i]
        d = DZ[i] if dz is None else dz[i]
        th = math.radians(r); c, s = math.cos(th), math.sin(th)
        rings = [list(range(16 * i + 4 * k, 16 * i + 4 * k + 4)) for k in range(4)]
        for ring in rings:
            cen = F0[ring].mean(axis=0)
            nc = cen.copy(); nc[:2] = AX + _rot2(cen[:2] - AX, c, s)
            for k in ring:
                off = (F0[k] - cen) * t; off[:2] = _rot2(off, c, s)
                F[k] = nc + off + np.array([sh[0], sh[1], d])
        # garra i: 4 verts de base + apice
        ids = list(range(5 * i, 5 * i + 5))
        cen = C0[ids[:4]].mean(axis=0)
        nc = cen.copy(); nc[:2] = AX + _rot2(cen[:2] - AX, c, s)
        for k in ids:
            off = (C0[k] - cen) * t; off[:2] = _rot2(off, c, s)
            C[k] = nc + off + np.array([sh[0], sh[1], d])
    for o, A in ((fo, F), (co, C)):
        for v, p in zip(o.data.vertices, A):
            v.co = p.tolist()
        o.data.update()
    # C2: sombreado suave igual que tento_claws.L
    for p in co.data.polygons:
        p.use_smooth = True
    return F, C


def report():
    fo = bpy.data.objects['tento_fingers.R']; co = bpy.data.objects['tento_claws.R']
    F = np.array([tuple(v.co) for v in fo.data.vertices])
    out = {}
    for i in range(4):
        blk = F[16 * i:16 * i + 16]
        out[f'vert_min_r_{i}'] = round(float(np.hypot(blk[:, 0] + 0.62, blk[:, 1]).min()), 4)
        cs = [blk[4 * k:4 * k + 4].mean(axis=0) for k in range(4)]
        m = 1e9
        for a, b in zip(cs[:-1], cs[1:]):
            for u in np.linspace(0, 1, 21):
                p = a * (1 - u) + b * u
                m = min(m, math.hypot(p[0] + 0.62, p[1]))
        out[f'centerline_min_r_{i}'] = round(m, 4)
    sm = [p.use_smooth for p in co.data.polygons] + [p.use_smooth for p in bpy.data.objects['tento_claws.L'].data.polygons]
    out['claws_smooth_faces'] = f'{sum(sm)}/{len(sm)}'
    return out
