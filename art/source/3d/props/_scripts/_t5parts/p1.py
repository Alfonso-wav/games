# T-625.5 - exterior de la casa steampunk (contiene el estudio y el dormitorio de T-625.4).
# Paco, artista 3D, 2026-12-22. REENTRANTE: cada ejecucion parte de una escena vacia.
# Uso: blender.exe -b --python T-625.5_house.py -- [fast] [norender] [nosave]
# Reutiliza las piezas de T-625.3 (t625_3_propuestas.py cargado con exec sin su main() final):
# materiales PBR procedurales, Mesh/bx/boxm/cyl/sph/lathe/torus/pipe/clamp/wheel/gauge/rivets y el
# tipo de ventana de T-625.4 (jambas, dintel, alfeizar, cristal y cruz de parteluces).
import bpy, bmesh, sys, os, math, random, time, json
from math import pi, sin, cos, radians, atan2, sqrt
from mathutils import Vector, Matrix
import numpy as np

ROOT = r"."
SRC3 = ROOT + r"\art\source\3d\props\_scripts\t625_3_propuestas.py"
OUTB = ROOT + r"\art\source\3d\buildings\steampunk"
PREV = ROOT + r"\art\source\3d\_previews\T-625.5"
FAST = False

src = open(SRC3, encoding='utf-8').read().rstrip()
assert src.endswith("main()")
G = {'__name__': 'T3'}
exec(compile(src[:-6], 't3', 'exec'), G)
hexc, Mesh, bx, boxm, cyl, sph, lathe, torus, pipe, clamp, wheel, gauge, rivets = [G[k] for k in
    ('hexc', 'Mesh', 'bx', 'boxm', 'cyl', 'sph', 'lathe', 'torus', 'pipe', 'clamp', 'wheel', 'gauge', 'rivets')]
gear = G['gear']
SPEC, SPECIAL = G['SPEC'], G['SPECIAL']

# ----------------------------------------------------------------------------- materiales nuevos
SPEC['clap'] = dict(c1='1A1511', c2='463A2D', rough=.8, ns=9, bump=.6, dirt=1.0, wear='6B6254', wearamt=1.3)
SPEC['clap_rot'] = dict(c1='0E0B09', c2='2A2219', rough=.9, ns=11, bump=.7, dirt=1.0, wear='4A4236')
SPEC['slate'] = dict(c1='12141A', c2='2A2E36', rough=.5, ns=24, bump=.3, dirt=.3, wear='5A5E66')
SPEC['slate_b'] = dict(c1='101318', c2='23272C', rough=.55, ns=30, bump=.3, dirt=.3, wear='505459')
SPEC['slate_c'] = dict(c1='121A17', c2='262F2B', rough=.5, ns=18, bump=.3, dirt=.3, wear='4F5A54')
SPEC['dirt'] = dict(c1='0C0A08', c2='2C241C', rough=.93, ns=3.5, bump=1.0, dirt=0.0, wear='3A3026')
SPEC['mud'] = dict(c1='0A0807', c2='2A2119', rough=.42, ns=5, bump=1.0, dirt=0.0, wear='3A3026')
SPEC['stone2'] = dict(c1='1E1F22', c2='4A4B4E', rough=.85, ns=7, bump=.8, dirt=.8, wear='7A7A78')


def mat_brick(key):
    m, N, L = G['_basic'](key)
    o = N.new('ShaderNodeOutputMaterial')
    b = N.new('ShaderNodeBsdfPrincipled')
    tc = N.new('ShaderNodeTexCoord')
    sp = N.new('ShaderNodeSeparateXYZ')
    L.new(tc.outputs['Object'], sp.inputs[0])
    ad = N.new('ShaderNodeMath')
    ad.operation = 'ADD'
    L.new(sp.outputs['X'], ad.inputs[0])
    L.new(sp.outputs['Y'], ad.inputs[1])
    cb = N.new('ShaderNodeCombineXYZ')
    L.new(ad.outputs[0], cb.inputs['X'])
    L.new(sp.outputs['Z'], cb.inputs['Y'])
    br = N.new('ShaderNodeTexBrick')
    br.offset = .5
    br.inputs['Color1'].default_value = hexc('4C3027')
    br.inputs['Color2'].default_value = hexc('2D1C17')
    br.inputs['Mortar'].default_value = hexc('2A2825')
    br.inputs['Scale'].default_value = 1.0
    br.inputs['Mortar Size'].default_value = .014
    br.inputs['Mortar Smooth'].default_value = .1
    br.inputs['Bias'].default_value = 0.0
    br.inputs['Brick Width'].default_value = .23
    br.inputs['Row Height'].default_value = .075
    L.new(cb.outputs[0], br.inputs['Vector'])
    nz = N.new('ShaderNodeTexNoise')
    nz.inputs['Scale'].default_value = 3.2
    nz.inputs['Detail'].default_value = 5
    L.new(tc.outputs['Object'], nz.inputs['Vector'])
    mt = N.new('ShaderNodeMix')
    mt.data_type = 'RGBA'
    mt.blend_type = 'MULTIPLY'
    mt.inputs[0].default_value = 1.0
    L.new(br.outputs['Color'], mt.inputs[6])
    mt.inputs[7].default_value = (.6, .6, .6, 1)
    L.new(nz.outputs['Fac'], mt.inputs[7])
    # humedad y mugre: oscurece desde el suelo hacia arriba (0 a .9 m)
    mr = N.new('ShaderNodeMapRange')
    mr.inputs['From Min'].default_value = 0.0
    mr.inputs['From Max'].default_value = .9
    mr.inputs['To Min'].default_value = .8
    mr.inputs['To Max'].default_value = 0.0
    L.new(sp.outputs['Z'], mr.inputs['Value'])
    dm = N.new('ShaderNodeMix')
    dm.data_type = 'RGBA'
    dm.inputs[7].default_value = hexc('0E0F10')
    L.new(mr.outputs['Result'], dm.inputs[0])
    L.new(mt.outputs[2], dm.inputs[6])
    L.new(dm.outputs[2], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = .9
    bp = N.new('ShaderNodeBump')
    bp.inputs['Strength'].default_value = .9
    bp.inputs['Distance'].default_value = .004
    L.new(br.outputs['Fac'], bp.inputs['Height'])
    L.new(bp.outputs['Normal'], b.inputs['Normal'])
    L.new(b.outputs[0], o.inputs['Surface'])
    return m


SPECIAL['brick'] = mat_brick
SPECIAL['win_lit'] = lambda k: G['mat_emit'](k, 'FF9A45', 1.8)
SPECIAL['win_dim'] = lambda k: G['mat_emit'](k, 'FF9A45', .9)
SPECIAL['fire'] = lambda k: G['mat_emit'](k, 'FF6A1F', 7.0)
SPECIAL['fogvol'] = None   # se sustituye mas abajo (volumen)


# ----------------------------------------------------------------------------- caras de pared
class Face:
    """Pared vertical. (nx,ny)=normal exterior; pos=coordenada del plano exterior; u corre a lo largo."""
    def __init__(s, name, nx, ny, pos):
        s.name, s.nx, s.ny, s.pos = name, nx, ny, pos
        s.ux = ny != 0
        s.ax = 'x' if s.ux else 'y'

    def P(s, u, d, z):
        if s.ux:
            return Vector((u, s.pos - s.ny * d, z))
        return Vector((s.pos - s.nx * d, u, z))

    def udir(s):
        return Vector((1, 0, 0)) if s.ux else Vector((0, 1, 0))

    def nout(s):
        return Vector((s.nx, s.ny, 0))

    def box(s, M, k, u0, u1, d0, d1, z0, z1, bev=.004):
        a = s.P(min(u0, u1), d0, z0)
        b = s.P(max(u0, u1), d1, z1)
        bx(M, k, min(a.x, b.x), max(a.x, b.x), min(a.y, b.y), max(a.y, b.y), z0, z1, bev)

    def bm(s, M, k, u, d, z, su, sd, sz, rz=0.0, bev=.004):
        """caja centrada en (u,d,z) con tamanos (su,sd,sz) y giro rz alrededor de la vertical."""
        c = s.P(u, d, z)
        R = Matrix.Rotation(rz, 3, 'Z')
        if s.ux:
            sx, sy = su, sd
        else:
            sx, sy = sd, su
        boxm(M, k, c, (sx, sy, sz), R, bev)


def prism(M, k, pts, e):
    bm = M[k]
    A = [bm.verts.new(Vector(p)) for p in pts]
    B = [bm.verts.new(Vector(p) + e) for p in pts]
    n = len(pts)
    try:
        bm.faces.new(A)
        bm.faces.new(B[::-1])
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((A[i], A[j], B[j], B[i]))
    except ValueError:
        pass


def subtract(lo, hi, blocked):
    segs = [(lo, hi)]
    for a, b in blocked:
        out = []
        for s0, s1 in segs:
            if b <= s0 or a >= s1:
                out.append((s0, s1))
                continue
            if a > s0:
                out.append((s0, a))
            if b < s1:
                out.append((b, s1))
        segs = out
    return [s for s in segs if s[1] - s[0] > .12]


def board(M, k, F, ua, ub, zb, h, tilt, dd):
    pr = [(-.025 + dd, 0.), (.02, 0.), (.02, h), (-.004 + dd * .3, h)]
    c, s = cos(tilt), sin(tilt)
    pts = []
    for d, z in pr:
        dx = d - .02
        pts.append(F.P(ua, .02 + dx * c - z * s, zb + dx * s + z * c))
    prism(M, k, pts, F.udir() * (ub - ua))


def inner_d(F, plane, u, za, zb):
    """T-628.3b: profundidad (d, sin deformar) a la que la cara interior del nucleo queda en `plane` tras la cizalla."""
    best = -9.0
    for z in (za, zb):
        p = F.P(u, 0.0, z)
        if F.nx:
            sh = defo_xyz(p.x, p.y, p.z)[0] - p.x
            d = (-F.nx) * ((plane - sh) - F.pos)
        else:
            d = (-F.ny) * (plane - F.pos)
        best = max(best, d)
    return best


def wall(M, F, u0, u1, z0, z1, ops, rng, clip=None, pitch=.17, miss=.03, core='burnt', dcore=(.04, .30), thin=()):
    """nucleo (cajas con huecos) + tablas solapadas. ops: dicts u0,u1,z0,z1 (+ m = margen lateral)."""
    ck, rk = 'clap.' + F.ax, 'clap_rot.' + F.ax
    cl = clip or (lambda z: (u0, u1))
    zs = sorted({z0, z1} | {o['z0'] for o in ops if z0 < o['z0'] < z1} | {o['z1'] for o in ops if z0 < o['z1'] < z1} | {t[k] for t in thin for k in ('z0', 'z1') if z0 < t[k] < z1})
    zz = [zs[0]]
    for za, zb in zip(zs[:-1], zs[1:]):
        n = max(1, int(math.ceil((zb - za) / (.5 if (clip or thin) else 99.))))
        for i in range(1, n + 1):
            zz.append(za + (zb - za) * i / n)
    for za, zb in zip(zz[:-1], zz[1:]):
        lo, hi = cl(zb)
        if hi - lo < .2:
            continue
        bl = [(o['u0'], o['u1']) for o in ops if o['z0'] <= za + 1e-6 and o['z1'] >= zb - 1e-6]
        for s0, s1 in subtract(lo, hi, bl):
            cuts = sorted({s0, s1} | {t[k] for t in thin for k in ('u0', 'u1') if s0 < t[k] < s1})
            for a_, b_ in zip(cuts[:-1], cuts[1:]):
                dd1 = dcore[1]
                for t in thin:      # T-628.3b: donde hay sala real detras, el nucleo llega solo hasta su pared
                    if t['z0'] <= za + 1e-6 and t['z1'] >= zb - 1e-6 and t['u0'] <= (a_ + b_) / 2 <= t['u1']:
                        dd1 = -1 if t.get('nocore') else inner_d(F, t['plane'], (a_ + b_) / 2, za, zb) + .02
                if dd1 - dcore[0] < .03:
                    continue
                F.box(M, core, a_, b_, dcore[0], dd1, za, zb, bev=0)
    i = 0
    while True:
        zb = z0 + i * pitch
        i += 1
        h = min(.2, z1 - zb)
        if h < .06:
            break
        lo, hi = cl(zb + .06)
        if hi - lo < .3:
            continue
        edges = [lo]
        p = lo + rng.uniform(.5, 2.4)
        while p < hi - .4:
            edges.append(p)
            p += rng.uniform(1.4, 2.9)
        edges.append(hi)
        zt = zb + h
        bl = [(o['u0'] - o.get('m', .05), o['u1'] + o.get('m', .05)) for o in ops if o['z0'] - .07 < zt and o['z1'] + .08 > zb]
        for ea, eb in zip(edges[:-1], edges[1:]):
            for s0, s1 in subtract(ea + .002, eb - .002, bl):
                r = rng.random()
                if r < miss:
                    continue
                tilt, dd = rng.gauss(0, .008), rng.uniform(-.004, .010)
                if r < miss + .018:
                    tilt, dd = -rng.uniform(.06, .13), dd + .01
                board(M, rk if rng.random() < .1 else ck, F, s0, s1, zb, h, tilt, dd)


# ----------------------------------------------------------------------------- ventana (tipo T-625.4)
def window(M, F, o):
    a, b, z0, z1 = o['u0'], o['u1'], o['z0'], o['z1']
    gx = 'walnut.' + F.ax
    real, blind = o.get('real'), o.get('blind')
    dm = .20      # T-628.3b: con sala real detras, el marco acaba dentro de su pared (sin falso fondo ni cortinas)
    if real or blind:
        dm = inner_d(F, o['plane'], (a + b) / 2, z0, z1) + .02
    F.box(M, 'walnut.z', a - .06, a, -.045, dm, z0 - .05, z1 + .06)
    F.box(M, 'walnut.z', b, b + .06, -.045, dm, z0 - .05, z1 + .06)
    F.box(M, gx, a - .06, b + .06, -.045, dm, z1, z1 + .06)
    F.box(M, gx, a - .09, b + .09, -.07, dm, z0 - .05, z0 + .01)
    if blind:
        return
    gd = .05 if real else .09
    F.box(M, 'glass', a, b, gd, gd + .01, z0, z1, bev=0)
    um = (a + b) / 2
    F.box(M, 'burnt.z', um - .014, um + .014, gd - .01, gd + .02, z0, z1, bev=.002)
    zm = (z0 + z1) / 2 + .1
    F.box(M, 'burnt.' + F.ax, a, b, gd - .01, gd + .02, zm - .014, zm + .014, bev=.002)
    if real:
        return
    lit = o.get('lit', 0)
    F.box(M, {0: 'soot', 1: 'win_lit', 2: 'win_dim'}[lit], a, b, .26, .28, z0, z1, bev=0)
    if lit:   # cortina corrida a un lado: la ventana no es un rectangulo limpio
        w = b - a
        F.box(M, 'cloth', a, a + w * (.34 if lit == 1 else .55), .17, .19, z0 + .02, z1 - .02, bev=0)
        F.box(M, 'cloth', b - w * .14, b, .17, .19, z0 + .02, z1 - .02, bev=0)


def shutter(M, F, o, side, rz, rng):
    """postigo cerrado contra la pared junto a la ventana; rz = giro (torcido, mal colgado)."""
    a, b, z0, z1 = o['u0'], o['u1'], o['z0'], o['z1']
    w, zc, hh = (b - a) * .5 + .02, (z0 + z1) / 2, (z1 - z0) + .12
    uc = (a - .09 - w / 2) if side < 0 else (b + .09 + w / 2)
    F.bm(M, 'walnut.z', uc, .05, zc, w, .035, hh, rz=rz, bev=.003)
    for zl in (zc - hh * .33, zc + hh * .33):
        F.bm(M, 'burnt.' + F.ax, uc, .075, zl, w * .96, .02, .07, rz=rz, bev=.002)
    F.bm(M, 'iron', uc - side * w * .42, .095, zc + hh * .33, .05, .01, .035, bev=.002)


def copper_run(M, pts, r=.022, clamp_every=.7):
    pipe(M, 'copper', pts, r)
    for p0, p1 in zip(pts[:-1], pts[1:]):
        p0, p1 = Vector(p0), Vector(p1)
        ln = (p1 - p0).length
        for i in range(1, int(ln / clamp_every)):
            clamp(M, p0 + (p1 - p0) * (i * clamp_every / ln), p1 - p0, r)


def rope(M, a, b, r=.014, k='leatherb'):
    cyl(M, k, a, b, r, seg=8)


# ----------------------------------------------------------------------------- tejas
def tiles(M, rng, org, ex, et, n, Ls, wr, skip=None, damage=(), tw=.30, tl=.42, pitch=.30):
    cnt = 0
    Rb = Matrix(((ex.x, et.x, n.x), (ex.y, et.y, n.y), (ex.z, et.z, n.z)))
    r = 0
    while True:
        s = r * pitch + tl / 2
        if s + tl / 2 > Ls - .02:
            break
        u0, u1 = wr(s)
        row = []
        if r % 2 == 0:
            uc = u0 + tw / 2
            while uc + tw / 2 <= u1 + 1e-6:
                row.append((uc, tw))
                uc += tw + .006
        else:
            row.append((u0 + tw / 4, tw / 2))
            uc = u0 + tw / 2 + tw / 2
            while uc + tw / 2 <= u1 + 1e-6:
                row.append((uc, tw))
                uc += tw + .006
            row.append((u1 - tw / 4, tw / 2))
        r += 1
        for uc, w in row:
            ds, du = rng.uniform(-.012, .02), rng.uniform(-.01, .01)
            pc = org + ex * (uc + du) + et * (s + ds)
            if skip and skip(pc):
                continue
            q = rng.random()
            gone = False
            for (cx, cy), rad, pr in damage:
                if (pc.x - cx) ** 2 + (pc.y - cy) ** 2 < rad * rad and rng.random() < pr:
                    gone = True
            if gone or q < .02:
                continue
            a = radians(rng.uniform(3, 6))
            az = rng.gauss(0, .025)
            if q > .965:   # tejas resbaladas
                a, az = radians(rng.uniform(9, 16)), rng.uniform(-.2, .2)
                pc = pc - et * rng.uniform(.05, .11)
            R = Rb @ Matrix.Rotation(-a, 3, 'X') @ Matrix.Rotation(az, 3, 'Z')
            c = pc + n * (.011 + (tl / 2) * sin(a))
            k = rng.choices(('slate', 'slate_b', 'slate_c'), (.55, .22, .23))[0]
            boxm(M, k, c, (w - .012, tl, .022), R, bev=0)
            cnt += 1
    return cnt
