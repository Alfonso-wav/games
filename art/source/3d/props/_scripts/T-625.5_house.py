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


# ----------------------------------------------------------------------------- escena, luz, mundo, camara
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    G['MATC'].clear()


def mk_light(kind, name, loc, energy, col, size=.05, target=None, size_y=None, hide=True, angle=1.5):
    ld = bpy.data.lights.new(name, kind)
    ld.energy = energy
    ld.color = hexc(col)[:3]
    if kind == 'POINT':
        ld.shadow_soft_size = size
    elif kind == 'AREA':
        ld.shape = 'RECTANGLE' if size_y else 'SQUARE'
        ld.size = size
        if size_y:
            ld.size_y = size_y
    elif kind == 'SUN':
        ld.angle = radians(angle)
    ob = bpy.data.objects.new(name, ld)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = loc
    if target is not None:
        ob.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    if hide:
        ob.visible_camera = False
    return ob


def world(strength, fog, hor='5E7899', mid='233450', top='080C15'):
    w = bpy.data.worlds.new('W')
    bpy.context.scene.world = w
    w.use_nodes = True
    N, L = w.node_tree.nodes, w.node_tree.links
    N.clear()
    out = N.new('ShaderNodeOutputWorld')
    bg = N.new('ShaderNodeBackground')
    bg.inputs['Strength'].default_value = strength
    tc = N.new('ShaderNodeTexCoord')
    sp = N.new('ShaderNodeSeparateXYZ')
    L.new(tc.outputs['Generated'], sp.inputs[0])
    mr = N.new('ShaderNodeMapRange')
    mr.inputs['From Min'].default_value = -.02
    mr.inputs['From Max'].default_value = .95
    mr.clamp = True
    L.new(sp.outputs['Z'], mr.inputs['Value'])
    cr = N.new('ShaderNodeValToRGB')
    cr.color_ramp.elements[0].position = 0.0
    cr.color_ramp.elements[0].color = hexc(hor)
    cr.color_ramp.elements[1].position = 1.0
    cr.color_ramp.elements[1].color = hexc(top)
    e = cr.color_ramp.elements.new(.32)
    e.color = hexc(mid)
    L.new(mr.outputs['Result'], cr.inputs['Fac'])
    L.new(cr.outputs['Color'], bg.inputs['Color'])
    L.new(bg.outputs[0], out.inputs['Surface'])
    if fog > 0:
        v = N.new('ShaderNodeVolumePrincipled')
        v.inputs['Density'].default_value = fog
        v.inputs['Color'].default_value = hexc('9AA3B0')
        v.inputs['Anisotropy'].default_value = .45
        L.new(v.outputs[0], out.inputs['Volume'])
    return w


def mat_fogvol(key):
    m, N, L = G['_basic'](key)
    o = N.new('ShaderNodeOutputMaterial')
    v = N.new('ShaderNodeVolumeScatter')
    v.inputs['Color'].default_value = hexc('6E7684')
    v.inputs['Anisotropy'].default_value = .3
    tc = N.new('ShaderNodeTexCoord')
    mp = N.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (.22, .22, .6)
    L.new(tc.outputs['Object'], mp.inputs['Vector'])
    nz = N.new('ShaderNodeTexNoise')
    nz.inputs['Scale'].default_value = 1.0
    nz.inputs['Detail'].default_value = 3
    L.new(mp.outputs[0], nz.inputs['Vector'])
    ra = N.new('ShaderNodeMapRange')
    ra.inputs['From Min'].default_value = .38
    ra.inputs['From Max'].default_value = .75
    ra.inputs['To Min'].default_value = 0.0
    ra.inputs['To Max'].default_value = .3
    L.new(nz.outputs['Fac'], ra.inputs['Value'])
    sc = N.new('ShaderNodeSeparateXYZ')
    L.new(tc.outputs['Object'], sc.inputs[0])
    hz = N.new('ShaderNodeMapRange')
    hz.inputs['From Min'].default_value = 0.0
    hz.inputs['From Max'].default_value = 1.4
    hz.inputs['To Min'].default_value = 1.0
    hz.inputs['To Max'].default_value = 0.0
    L.new(sc.outputs['Z'], hz.inputs['Value'])
    mu = N.new('ShaderNodeMath')
    mu.operation = 'MULTIPLY'
    L.new(ra.outputs['Result'], mu.inputs[0])
    L.new(hz.outputs['Result'], mu.inputs[1])
    L.new(mu.outputs[0], v.inputs['Density'])
    L.new(v.outputs[0], o.inputs['Volume'])
    return m


SPECIAL['fogvol'] = mat_fogvol
SPECIAL['water'] = lambda k: G['mat_flat'](k, '070A0D', .04, 0.)
SPECIAL['dial'] = lambda k: G['mat_emit'](k, 'FFB070', 1.0)


def mat_terrain(key):
    """suelo lejano: el mismo barro, pero se funde con el color del horizonte a partir de 50 m."""
    m = G['std_mat'](key, **dict(SPEC['dirt'], sc=(.3, .3, .3)))
    N, L = m.node_tree.nodes, m.node_tree.links
    out = next(n for n in N if n.type == 'OUTPUT_MATERIAL')
    src = out.inputs['Surface'].links[0].from_socket
    em = N.new('ShaderNodeEmission')
    em.inputs['Color'].default_value = hexc('5C6F90')
    em.inputs['Strength'].default_value = 1.0
    tc = N.new('ShaderNodeTexCoord')
    ln = N.new('ShaderNodeVectorMath')
    ln.operation = 'LENGTH'
    L.new(tc.outputs['Object'], ln.inputs[0])
    mr = N.new('ShaderNodeMapRange')
    mr.clamp = True
    mr.inputs['From Min'].default_value = 50.0
    mr.inputs['From Max'].default_value = 230.0
    L.new(ln.outputs['Value'], mr.inputs['Value'])
    mx = N.new('ShaderNodeMixShader')
    L.new(mr.outputs['Result'], mx.inputs['Fac'])
    L.new(src, mx.inputs[1])
    L.new(em.outputs[0], mx.inputs[2])
    L.new(mx.outputs[0], out.inputs['Surface'])
    return m


def mat_steam(key):
    m, N, L = G['_basic'](key)
    o = N.new('ShaderNodeOutputMaterial')
    v = N.new('ShaderNodeVolumeScatter')
    v.inputs['Color'].default_value = hexc('C8D4E8')
    v.inputs['Anisotropy'].default_value = .4
    tc = N.new('ShaderNodeTexCoord')
    n1 = N.new('ShaderNodeTexNoise')
    n1.inputs['Scale'].default_value = 1.6
    n1.inputs['Detail'].default_value = 4
    L.new(tc.outputs['Object'], n1.inputs['Vector'])
    n2 = N.new('ShaderNodeTexNoise')
    n2.inputs['Scale'].default_value = 5.0
    n2.inputs['Detail'].default_value = 2
    L.new(tc.outputs['Object'], n2.inputs['Vector'])
    a = N.new('ShaderNodeMath')
    a.operation = 'MULTIPLY'
    a.inputs[1].default_value = .35
    L.new(n2.outputs['Fac'], a.inputs[0])
    b = N.new('ShaderNodeMath')
    b.operation = 'MULTIPLY_ADD'
    b.inputs[1].default_value = .65
    L.new(n1.outputs['Fac'], b.inputs[0])
    L.new(a.outputs[0], b.inputs[2])
    mr = N.new('ShaderNodeMapRange')
    mr.clamp = True
    mr.inputs['From Min'].default_value = .4
    mr.inputs['From Max'].default_value = .65
    mr.inputs['To Min'].default_value = 0.0
    mr.inputs['To Max'].default_value = STEAM_D
    L.new(b.outputs[0], mr.inputs['Value'])
    L.new(mr.outputs['Result'], v.inputs['Density'])
    L.new(v.outputs[0], o.inputs['Volume'])
    return m


STEAM_D = 4.5
SPECIAL['terrain'] = mat_terrain
SPECIAL['steam'] = mat_steam


def set_render(exp, w, h, samples):
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    G['setup_gpu'](sc)
    cy = sc.cycles
    cy.samples = samples
    cy.use_adaptive_sampling = True
    cy.adaptive_threshold = .03
    cy.use_denoising = True
    try:
        cy.denoiser = 'OPENIMAGEDENOISE'
    except Exception:
        pass
    cy.max_bounces = 8
    cy.volume_bounces = 1
    cy.caustics_reflective = cy.caustics_refractive = False
    cy.sample_clamp_indirect = 4.0
    vs = sc.view_settings
    vs.view_transform = 'AgX'
    try:
        looks = [i.identifier for i in vs.bl_rna.properties['look'].enum_items]
        pick = [x for x in looks if 'High Contrast' in x and 'Very' not in x]
        if pick:
            vs.look = pick[0]
    except Exception as ex:
        print('look', ex)
    vs.exposure = exp
    sc.render.resolution_x, sc.render.resolution_y = w, h
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = 'PNG'


def mk_cam(name, loc, tgt, lens=24):
    cd = bpy.data.cameras.new(name)
    cd.lens = lens
    cd.clip_start = .05
    cd.clip_end = 400
    ob = bpy.data.objects.new(name, cd)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = loc
    ob.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    return ob


FLAT = {
    'clap': ('3A2F25', .8, 0), 'clap_rot': ('1B1612', .9, 0), 'oak': ('4A3A2C', .55, 0), 'walnut': ('3B2A1F', .5, 0),
    'mahog': ('3A2018', .5, 0), 'burnt': ('1B1511', .75, 0), 'brass': ('8A7440', .4, 1), 'copper': ('7A5240', .38, 1),
    'patina': ('4F6B5C', .6, .5), 'iron': ('34373C', .5, 1), 'rust': ('5E3A22', .85, .3), 'soot': ('17181B', .9, 0),
    'stone': ('55555A', .9, 0), 'stone2': ('3C3D40', .9, 0), 'plaster': ('2A2723', .95, 0), 'stain': ('1B130D', .25, 0),
    'brick': ('4A2E26', .9, 0), 'slate': ('202329', .5, 0), 'slate_b': ('1B1E23', .55, 0), 'slate_c': ('1E2622', .5, 0),
    'mud': ('1A140F', .5, 0), 'cloth': ('3A332B', .95, 0), 'leather': ('3A2A20', .7, 0), 'leatherb': ('2A1F18', .75, 0),
    'bone': ('8A8576', .8, 0), 'blanket': ('3A2F2A', .95, 0), 'leatherd': ('241912', .7, 0), 'water': ('070A0D', .05, 0),
    'dirt': ('1A1510', .93, 0), 'terrain': ('1A1510', .93, 0), 'dial': ('D9B27A', .6, 0),
}


def export_glb(path):
    sc = bpy.context.scene
    cache = {}
    sel = []
    for ob in bpy.context.view_layer.objects:
        if ob.type != 'MESH':
            continue
        key = ob.name.split('.')[0]
        if key in ('sky', 'fogvol', 'steam'):
            continue
        for i, sl in enumerate(ob.material_slots):
            if key not in cache:
                hx, ro, me = FLAT.get(key, ('3A3A3A', .8, 0))
                m = bpy.data.materials.new('flat_' + key)
                m.use_nodes = True
                b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
                b.inputs['Base Color'].default_value = hexc(hx)
                b.inputs['Roughness'].default_value = ro
                b.inputs['Metallic'].default_value = me
                if key == 'glass':
                    b.inputs['Alpha'].default_value = .18
                    m.blend_method = 'BLEND' if hasattr(m, 'blend_method') else None
                if key in ('win_lit', 'win_dim', 'gas', 'fire', 'filament'):
                    b.inputs['Emission Color'].default_value = hexc({'fire': 'FF6A1F'}.get(key, 'FF9A45'))
                    b.inputs['Emission Strength'].default_value = 8.0
                cache[key] = m
            sl.link = 'DATA'
            ob.data.materials[i] = cache[key]
        sel.append(ob)
    bpy.ops.object.select_all(action='DESELECT')
    for ob in sel:
        ob.select_set(True)
    for ob in bpy.context.view_layer.objects:
        if ob.type == 'EMPTY' and (ob.name == 'Door_Main' or ob.name.startswith('Source_')):
            ob.select_set(True)
    bpy.context.view_layer.objects.active = sel[0]
    bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', use_selection=True, export_apply=True,
                              export_yup=True, export_lights=False, export_cameras=False, export_extras=True)


# ============================================================================= GEOMETRIA: volumen principal
F0, F1, ZW = .6, 3.9, 7.45          # suelo planta baja, suelo planta 1, remate de muro
PITCH = 1.18                        # tg del tejado (49.8 grados)
EAVE_X, EAVE_Z = 5.7, 7.0
S_ = Face('S', 0, -1, -4.4)
N_ = Face('N', 0, 1, 4.4)
W_F = Face('W', -1, 0, -5.2)
E_ = Face('E', 1, 0, 5.2)
TS = Face('TS', 0, -1, -7.0)
TE = Face('TE', 1, 0, 5.8)
TW = Face('TW', -1, 0, 2.8)
TN = Face('TN', 0, 1, -4.0)


def zr(x):          # cota del plano del tejado principal
    return EAVE_Z + PITCH * (EAVE_X - abs(x))


def hw_gable(z):
    return max(0., min(5.2, EAVE_X - (z + .12 - EAVE_Z) / PITCH))


def clip_g(z):
    h = hw_gable(z)
    return (-h, h)


def W_(u0, u1, z0, z1, lit=0, m=.055, kind='win', **kw):
    return dict(u0=u0, u1=u1, z0=z0, z1=z1, lit=lit, m=m, kind=kind, **kw)


OPS = {
    'S': [W_(-4.4, -3.2, 1.6, 3.0), W_(.95, 2.15, 1.6, 3.0, real=True, plane=-4.3), W_(-4.4, -3.2, 4.9, 6.3),
          W_(-1.7, -.5, 4.9, 6.3, 2), W_(.9, 2.1, 4.9, 6.3),
          dict(u0=-1.85, u1=-.60, z0=F0, z1=2.7, lit=0, m=.1, kind='door'),
          W_(0.0, 1.2, 9.2, 10.8, 0, kind='hatch'),
          # T-628.3b: el interior de la torre es transitable: la pared sur de la casa se abre dentro de ella (hueco x 3.2..4.4 y pared del lado torre)
          dict(u0=2.8, u1=4.8, z0=F0, z1=3.88, lit=0, m=.02, kind='void')],
    'N': [W_(-3.15, -1.65, 1.6, 3.0, 1, real=True, plane=4.3), W_(-1.4, -.2, 9.4, 10.8, 0)],
    'W': [W_(1.9, 3.1, 4.9, 6.3, 1, real=True, plane=-5.1), W_(-2.9, -1.7, 1.6, 3.0), W_(-2.9, -1.7, 4.9, 6.3, 2)],
    'E': [W_(-2.9, -1.7, 1.6, 3.0, blind=True, plane=5.1), W_(-2.9, -1.7, 4.9, 6.3), W_(.5, 1.7, 4.9, 6.3)],
    'TS': [W_(3.85, 4.75, 1.6, 3.0, blind=True, plane=-7.0), W_(3.85, 4.75, 4.9, 6.3), W_(3.85, 4.75, 8.3, 9.9, 1)],
    'TW': [W_(-6.0, -5.1, 4.9, 6.3, 2)],
    'TE': [W_(-6.0, -5.1, 4.9, 6.3), W_(-6.0, -5.1, 8.3, 9.9)],
}
# T-628.3b: zonas donde detras de la pared hay una sala real del interior (plano = cara exterior de su pared)
THIN = {
    'S': [dict(u0=-2.8, u1=5.1, z0=.6, z1=3.88, plane=-4.3)],
    'N': [dict(u0=-5.1, u1=0.0, z0=.6, z1=7.1, plane=4.3), dict(u0=0.0, u1=0.3, z0=.6, z1=3.8, plane=4.3)],
    'W': [dict(u0=-.3, u1=4.3, z0=.6, z1=7.1, plane=-5.1), dict(u0=-.6, u1=-.3, z0=.6, z1=3.8, plane=-5.1)],
    'E': [dict(u0=-4.3, u1=-.4, z0=.6, z1=3.88, plane=5.1)],
    'TS': [dict(u0=2.8, u1=4.8, z0=.6, z1=5.0, plane=-7.0, nocore=True)],
    'TW': [dict(u0=-7.0, u1=-4.1, z0=.6, z1=5.0, plane=2.8, nocore=True)],
}
FACES = {'S': S_, 'N': N_, 'W': W_F, 'E': E_, 'TS': TS, 'TW': TW, 'TE': TE, 'TN': TN}
WINDOWS = []     # (cara, op) para medir y para luces


def hatch(M, F, o):
    a, b, z0, z1 = o['u0'], o['u1'], o['z0'], o['z1']
    F.box(M, 'walnut.z', a - .08, a, -.05, .22, z0 - .06, z1 + .08)
    F.box(M, 'walnut.z', b, b + .08, -.05, .22, z0 - .06, z1 + .08)
    F.box(M, 'walnut.' + F.ax, a - .08, b + .08, -.05, .22, z1, z1 + .08)
    F.box(M, 'walnut.' + F.ax, a - .1, b + .1, -.08, .22, z0 - .06, z0)
    F.box(M, 'soot', a, b, .26, .28, z0, z1, bev=0)


LEAF = Mesh()
DOOR_HINGE = None


def door(M, F, o):
    a, b, z0, z1 = o['u0'], o['u1'], o['z0'], o['z1']
    # T-628.3b: un solo marco (el exterior acaba en el borde de la pared interior, d=.10) y umbral al ras del suelo interior
    F.box(M, 'walnut.z', a - .1, a, -.06, .10, z0, z1 + .12)
    F.box(M, 'walnut.z', b, b + .1, -.06, .10, z0, z1 + .12)
    F.box(M, 'walnut.' + F.ax, a - .1, b + .1, -.06, .10, z1, z1 + .12)
    F.box(M, 'stone2', a - .05, b + .05, -.10, .10, z0 - .04, z0)
    global DOOR_HINGE
    L_ = LEAF
    DOOR_HINGE = F.P(a, .145, z0)
    a, b = a + .004, b - .004
    F.box(L_, 'oak.z', a, b, .12, .17, z0 + .015, z1)
    for zc in (.4, 1.05, 1.7):
        F.box(L_, 'iron', a, b, .095, .12, z0 + zc, z0 + zc + .12, bev=.003)
        rivets(L_, 'iron', F.P(a + .1, .095, z0 + zc + .06), F.P(b - .1, .095, z0 + zc + .06), 6, -F.nout() * -1, .008)
    F.box(L_, 'win_dim', (a + b) / 2 - .17, (a + b) / 2 + .17, .105, .125, z1 - .55, z1 - .2, bev=0)
    c = F.P(b - .2, .08, z0 + 1.0)
    torus(L_, 'brass', c, F.nout(), .045, .009, 20, 6)
    cyl(L_, 'brass', F.P(b - .2, .12, z0 + 1.0), c + F.nout() * .01, .018, seg=10)


def build_walls(M, rng):
    for nm in ('S', 'N', 'W', 'E'):
        F = FACES[nm]
        ops = OPS[nm]
        if nm in ('S', 'N'):
            wall(M, F, -5.2, 5.2, F0, 13.75, ops, rng, clip=clip_g, dcore=(.015, .30), thin=THIN.get(nm, ()))
        else:
            wall(M, F, -4.4, 4.4, F0, ZW, ops, rng, dcore=(.015, .30), thin=THIN.get(nm, ()))
    # torre
    wall(M, TS, 2.8, 5.8, F0, 11.0, OPS['TS'], rng, dcore=(.015, .30), thin=THIN['TS'])
    wall(M, TW, -7.0, -4.0, F0, 11.0, OPS['TW'], rng, dcore=(.015, .30), thin=THIN['TW'])
    wall(M, TE, -7.0, -4.0, F0, 11.0, OPS['TE'], rng, dcore=(.015, .30))
    wall(M, TN, 2.8, 5.8, 6.7, 11.0, [], rng, dcore=(.015, .30))
    for nm in OPS:
        F = FACES[nm]
        for o in OPS[nm]:
            if o['kind'] == 'void':
                continue
            if o['kind'] == 'door':
                door(M, F, o)
            elif o['kind'] == 'hatch':
                hatch(M, F, o)
            else:
                window(M, F, o)
                WINDOWS.append((nm, o))
                if nm in ('S', 'TS', 'N') and o['lit'] == 0 and rng.random() < .7:
                    shutter(M, F, o, rng.choice((-1, 1)), rng.gauss(0, .05), rng)
    # postes de esquina
    for (cx, cy, z1) in ((-5.2, -4.4, ZW), (-5.2, 4.4, ZW), (5.2, 4.4, ZW), (2.8, -7.0, 11.0), (5.8, -7.0, 11.0), (5.8, -4.0, 11.0)):
        bx(M, 'walnut.z', cx - .1, cx + .1, cy - .1, cy + .1, F0, z1, bev=.006)
    # cornisa de torre
    bx(M, 'walnut.x', 2.62, 5.98, -7.18, -3.82, 11.0, 11.16, bev=.01)
    bx(M, 'burnt', 2.74, 5.86, -7.06, -3.94, 10.84, 11.0, bev=.004)


def plinth(M, rng):
    sides = [(True, -4.5, -5.3, 2.7, 1), (True, 4.5, -5.3, 5.3, -1), (False, -5.3, -4.5, 4.5, 1), (False, 5.3, -3.9, 4.5, -1),
             (True, -7.1, 2.7, 5.9, 1), (False, 2.7, -7.1, -4.5, 1), (False, 5.9, -7.1, -3.9, -1), (True, -3.9, 5.3, 5.9, -1)]
    for horiz, c, a0, a1, inw in sides:
        for r in range(3):
            p = a0 - rng.uniform(0, .5) * (r % 2)
            while p < a1 - .02:
                L = rng.uniform(.45, .95)
                q = min(p + L, a1)
                lo, hi = max(p, a0), q
                if horiz and c == -4.5 and hi > -1.95 and lo < -.5:     # T-628.3b: sin zocalo cruzando el hueco de la puerta
                    p = q
                    continue
                if hi - lo > .1:
                    j = rng.uniform(-.014, .004)
                    o0, o1 = (c + j, c + inw * .32) if inw > 0 else (c + inw * .32, c - j)
                    z0 = r * .2 + rng.uniform(-.004, .004)
                    if horiz:
                        bx(M, 'stone2', lo + .004, hi - .004, o0, o1, z0, z0 + .196, bev=.012)
                    else:
                        bx(M, 'stone2', o0, o1, lo + .004, hi - .004, z0, z0 + .196, bev=.012)
                p = q
        # losa de remate
        o0, o1 = (c - .04, c + inw * .34) if inw > 0 else (c + inw * .34, c + .04)
        if horiz and c == -4.5:
            bx(M, 'stone2', a0, -1.95, min(o0, o1), max(o0, o1), .6, .66, bev=.01)
            bx(M, 'stone2', -.5, a1, min(o0, o1), max(o0, o1), .6, .66, bev=.01)
        elif horiz:
            bx(M, 'stone2', a0, a1, min(o0, o1), max(o0, o1), .6, .66, bev=.01)
        else:
            bx(M, 'stone2', min(o0, o1), max(o0, o1), a0, a1, .6, .66, bev=.01)


def chevron(x0, x1, y, zlow, ztop):
    """seccion XZ del tejado a dos aguas (con espesor vertical ztop-zlow) en el plano y."""
    return [(-x1, y, zr(x1) - 0), (0, y, zr(0)), (x1, y, zr(x1)), (x1, y, zr(x1) - (ztop - zlow)),
            (0, y, zr(0) - (ztop - zlow)), (-x1, y, zr(x1) - (ztop - zlow))]


def build_roof(M, rng):
    # --- tablero (espesor vertical .12) y tapajuntas de hastial
    pts = [(-EAVE_X, -4.9, zr(EAVE_X)), (0, -4.9, zr(0)), (EAVE_X, -4.9, zr(EAVE_X)), (EAVE_X, -4.9, zr(EAVE_X) - .12),
           (0, -4.9, zr(0) - .12), (-EAVE_X, -4.9, zr(EAVE_X) - .12)]
    prism(M, 'burnt', pts, Vector((0, 9.8, 0)))
    for y0, y1 in ((-4.97, -4.87), (4.87, 4.97)):
        pts = [(-EAVE_X, y0, zr(EAVE_X) + .02), (0, y0, zr(0) + .02), (EAVE_X, y0, zr(EAVE_X) + .02), (EAVE_X, y0, zr(EAVE_X) - .32),
               (0, y0, zr(0) - .32), (-EAVE_X, y0, zr(EAVE_X) - .32)]
        prism(M, 'walnut.x', pts, Vector((0, y1 - y0, 0)))
    for sx in (-1, 1):
        bx(M, 'walnut.y', sx * 5.62 - .05 if sx < 0 else 5.62 - .05, sx * 5.62 + .05 if sx < 0 else 5.62 + .05, -4.97, 4.97, 6.74, 7.02, bev=.006)
        bx(M, 'patina', sx * 5.80 - .07 if sx < 0 else 5.73, sx * 5.80 + .07 if sx < 0 else 5.87, -4.9, 4.9, 6.80, 6.93, bev=.01)
    # --- caballete
    pts = [(-.55, -4.9, zr(.55) + .02), (0, -4.9, zr(0) + .1), (.55, -4.9, zr(.55) + .02), (.55, -4.9, zr(.55) - .04),
           (0, -4.9, zr(0) + .03), (-.55, -4.9, zr(.55) - .04)]
    prism(M, 'burnt', pts, Vector((0, 9.8, 0)))
    # --- tejas: dos faldones
    cnt = 0
    dmg = [((-3.4, .8), .85, .92), ((-1.4, -2.9), .6, .9), ((3.3, 2.2), .8, .9), ((1.6, -.5), .5, .85), ((4.3, -3.3), .5, .8)]
    sk = lambda p: (2.62 < p.x < 6.0 and -7.2 < p.y < -3.8)
    Ls = EAVE_X / (1 / sqrt(1 + PITCH ** 2))
    Ls = sqrt(EAVE_X ** 2 + (PITCH * EAVE_X) ** 2)
    for sx in (-1, 1):
        et = Vector((-sx * 1.0, 0, PITCH)).normalized()
        n = Vector((sx * PITCH, 0, 1.0)).normalized()
        ex = et.cross(n)
        org = Vector((sx * EAVE_X, 4.8 if ex.y < 0 else -4.8, EAVE_Z + .0))
        cnt += tiles(M, rng, org, ex, et, n, Ls, lambda s: (0.0, 9.6), skip=sk, damage=dmg)
    return cnt


def pyramid(M, rng, cx, cy, z0, half, z1):
    bm = M['burnt']
    B = [bm.verts.new(Vector(p)) for p in ((cx - half, cy - half, z0), (cx + half, cy - half, z0),
                                              (cx + half, cy + half, z0), (cx - half, cy + half, z0))]
    A = bm.verts.new(Vector((cx, cy, z1)))
    for i in range(4):
        try:
            bm.faces.new((B[i], B[(i + 1) % 4], A))
        except ValueError:
            pass
    try:
        bm.faces.new(B[::-1])
    except ValueError:
        pass
    Ls = sqrt(half * half + (z1 - z0) ** 2)
    cnt = 0
    for d in ((0, -1), (1, 0), (0, 1), (-1, 0)):
        dv = Vector((d[0], d[1], 0))
        et = Vector((-d[0] * half / Ls, -d[1] * half / Ls, (z1 - z0) / Ls))
        n = Vector((d[0] * (z1 - z0) / Ls, d[1] * (z1 - z0) / Ls, half / Ls))
        ex = et.cross(n)
        bc = Vector((cx, cy, z0)) + dv * half
        org = bc - ex * half
        cnt += tiles(M, rng, org, ex, et, n, Ls - .05, lambda s: (half - (half * (1 - s / Ls) - .14), half + (half * (1 - s / Ls) - .14)),
                     damage=[((cx + 1.0, cy - 1.0), .6, .8)], tl=.36, pitch=.26)
    for sx in (-1, 1):
        for sy in (-1, 1):
            cyl(M, 'burnt', Vector((cx + sx * half, cy + sy * half, z0)), Vector((cx, cy, z1)), .045, seg=8)
    cyl(M, 'iron', Vector((cx, cy, z1 - .25)), Vector((cx, cy, z1 + .05)), .17, r2=.03, seg=12)
    cyl(M, 'iron', Vector((cx, cy, z1)), Vector((cx, cy, z1 + 1.15)), .018, seg=8)
    sph(M, 'copper', Vector((cx, cy, z1 + 1.15)), .06, seg=12, rings=6)
    return cnt


def chimney(M, cx, cy, zb, zt, wx, wy, tilt=(0, 0), yaw=0.):
    R = Matrix.Rotation(yaw, 3, 'Z') @ Matrix.Rotation(tilt[0], 3, 'X') @ Matrix.Rotation(tilt[1], 3, 'Y')
    boxm(M, 'brick', Vector((cx, cy, (zb + zt - .3) / 2)), (wx, wy, zt - .3 - zb), R, bev=0)
    boxm(M, 'stone2', Vector((cx, cy, zt - .14)), (wx + .18, wy + .18, .1), R, bev=.01)
    boxm(M, 'brick', Vector((cx, cy, zt - .26)), (wx + .08, wy + .08, .14), R, bev=0)
    for px in (-.2, .2):
        cyl(M, 'burnt', Vector((cx + px * wx / .8, cy, zt - .09)), Vector((cx + px * wx / .8, cy, zt + .32)), .115, seg=12)
        cyl(M, 'soot', Vector((cx + px * wx / .8, cy, zt + .31)), Vector((cx + px * wx / .8, cy, zt + .33)), .09, seg=12)


# ============================================================================= DETALLE: entrada, anexo-caldera, tuberias, polea, cisterna, entorno
LIGHTS = []     # (nombre, tipo, loc, energia, color, size)


def streak(M, k, x, y, z, ax, ln, w=.06):
    """chorreron bajo un herraje, pegado a la pared (ax = 'x': cara N/S (y fija); 'y': cara E/W (x fija))."""
    if ax == 'x':
        bx(M, k, x - w / 2, x + w / 2, y - .002, y + .002, z - ln, z, bev=0)
    else:
        bx(M, k, x - .002, x + .002, y - w / 2, y + w / 2, z - ln, z, bev=0)


def entrance(M, rng):
    cx = -1.225
    bx(M, 'stone2', cx - .9, cx + .9, -5.5, -4.4, -.05, .54, bev=.01)
    for i in range(9):          # tablas del rellano
        if i == 5 and rng.random() < .9:
            continue
        x0 = cx - .9 + i * .2
        bx(M, 'oak.y', x0 + .005, x0 + .195, -5.5, -4.42, .54, .6, bev=.004)
    for k, (y0, y1, top) in enumerate(((-5.8, -5.5, .45), (-6.1, -5.8, .30), (-6.4, -6.1, .15))):
        j = rng.uniform(-.03, .03)
        bx(M, 'stone2', cx - .8 + j, cx + .8 + j, y0, y1, -.05, top, bev=.012)
    # marquesina
    R = Matrix.Rotation(.2, 3, 'X')
    boxm(M, 'slate', Vector((cx, -4.95, 3.28)), (2.1, 1.1, .06), R, bev=.004)
    boxm(M, 'burnt', Vector((cx, -4.95, 3.22)), (2.12, 1.1, .05), R, bev=0)
    for px in (cx - .85, cx + .85):
        bx(M, 'walnut.z', px - .06, px + .06, -5.51, -5.39, .6, 3.04, bev=.006)
        cyl(M, 'iron', Vector((px, -5.4, 2.75)), Vector((px, -4.5, 3.18)), .02, seg=8)
    # farol de gas junto a la puerta
    lx, lz = -.3, 2.25
    bx(M, 'iron', lx - .04, lx + .04, -4.46, -4.41, lz - .08, lz + .28, bev=.004)
    cyl(M, 'iron', Vector((lx, -4.45, lz + .1)), Vector((lx, -4.82, lz + .1)), .014, seg=8)
    cyl(M, 'iron', Vector((lx, -4.82, lz + .1)), Vector((lx, -4.82, lz + .15)), .09, r2=.03, seg=12)
    cyl(M, 'gas', Vector((lx, -4.82, lz - .14)), Vector((lx, -4.82, lz + .1)), .075, seg=14)
    cyl(M, 'iron', Vector((lx, -4.82, lz - .17)), Vector((lx, -4.82, lz - .14)), .085, r2=.05, seg=12)
    for a in (0, 90, 180, 270):
        c, s = cos(radians(a)), sin(radians(a))
        cyl(M, 'iron', Vector((lx + .077 * c, -4.82 + .077 * s, lz - .14)), Vector((lx + .077 * c, -4.82 + .077 * s, lz + .1)), .006, seg=6)
    LIGHTS.append(('gaslamp', 'POINT', (lx, -4.9, lz - .02), 160, 'FFC27A', .3))   # T-628.3e: foco de .3 m (globo de cristal): la sombra del cajon sobre el muro dejaba de ser un rectangulo duro que parecia mancha
    copper_run(M, [(lx + .06, -4.44, .66), (lx + .06, -4.44, lz - .1), (lx, -4.44, lz - .1)], r=.012, clamp_every=.6)
    streak(M, 'stain', lx, -4.436, lz - .08, 'x', .5, .08)



# ---- v2 (T-625.6): caldera en el anexo oeste, chimenea, red de cobre, reloj, cisterna y vapor
STEAMS = []     # (clave, base, altura, radio, deriva): se construyen tras deformar la casa


def zl(x):
    """cota de la cara superior del tejado del anexo oeste (cobertizo a un agua pegado al muro oeste)."""
    return 4.22 - (-5.2 - x) * .3438


def cr(M, pts, r=.04, ce=.45, joints=True):
    copper_run(M, pts, r=r, clamp_every=ce)
    if joints:
        for p in pts[1:-1]:
            sph(M, 'brass', Vector(p), r * 1.45, seg=12, rings=7)


def boiler(M, rng):
    """Caldera horizontal remachada bajo un cobertizo de ladrillo en la fachada oeste; chimenea alta de hierro."""
    X0, X1, Y0, Y1 = -8.4, -5.2, -1.35, 3.35
    # muro norte de ladrillo (hasta el tejado) y muro oeste bajo (deja ver el tambor)
    pts = [(-5.2, 3.0, 0), (-8.4, 3.0, 0), (-8.4, 3.0, zl(-8.4) - .12), (-5.2, 3.0, zl(-5.2) - .12)]
    prism(M, 'brick', pts, Vector((0, .2, 0)))
    bx(M, 'brick', -8.4, -8.2, -1.2, 3.2, 0, 1.0, bev=0)
    bx(M, 'stone2', -8.46, -8.14, -1.26, 3.26, 1.0, 1.08, bev=.01)
    # tejado de una agua + chapa de plomo en el encuentro con el muro
    pts = [(-5.2, Y0, zl(-5.2)), (-8.4, Y0, zl(-8.4)), (-8.4, Y0, zl(-8.4) - .12), (-5.2, Y0, zl(-5.2) - .12)]
    prism(M, 'burnt', pts, Vector((0, Y1 - Y0, 0)))
    bx(M, 'patina', -5.34, -5.18, Y0, Y1, zl(-5.2) - .02, zl(-5.2) + .14, bev=.004)
    ct = math.atan(.3438)
    et = Vector((cos(ct), 0, sin(ct)))
    n = Vector((-sin(ct), 0, cos(ct)))
    ex = et.cross(n)
    nt = tiles(M, rng, Vector((-8.4, Y1 if ex.y < 0 else Y0, zl(-8.4))), ex, et, n, 3.2 / cos(ct) - .05, lambda s: (0.0, Y1 - Y0),
               damage=[((-7.0, 1.0), .6, .8)])
    # postes y viga frontal de hierro
    for px in (-5.6, -8.2):
        bx(M, 'iron', px - .06, px + .06, -1.32, -1.2, 0, zl(px) - .24, bev=.004)
    pts = [(-5.2, -1.3, zl(-5.2) - .12), (-8.4, -1.3, zl(-8.4) - .12), (-8.4, -1.3, zl(-8.4) - .27), (-5.2, -1.3, zl(-5.2) - .27)]
    prism(M, 'iron', pts, Vector((0, .14, 0)))
    # tambor: cilindro horizontal (eje Y) remachado sobre dos cunas de ladrillo
    cx_, cz, r = -6.3, 1.7, .78
    for yy in (-.2, 1.9):
        bx(M, 'brick', cx_ - .7, cx_ + .7, yy - .25, yy + .25, 0, 1.0, bev=0)
    lathe(M, 'iron', [(0, -.9), (r * .9, -.9), (r, -.84), (r, 2.6), (r * .9, 2.66), (0, 2.66)],
          Vector((cx_, 0, cz)), (0, 1, 0), 36, closed=False)
    for yb in (-.55, .35, 1.25, 2.15):
        lathe(M, 'iron', [(r * 1.0, yb - .05), (r * 1.03, yb - .05), (r * 1.03, yb + .05), (r * 1.0, yb + .05)],
              Vector((cx_, 0, cz)), (0, 1, 0), 36, closed=True)
        for ak in range(18):
            aa = radians(ak * 20 + 7)
            sph(M, 'iron', Vector((cx_ + r * 1.03 * cos(aa), yb, cz + r * 1.03 * sin(aa))), .017, seg=6, rings=4)
    # frente: placa con puerta de hogar y brasas
    bx(M, 'iron', cx_ - .42, cx_ + .42, -1.02, -.9, 1.18, 2.1, bev=.012)
    bx(M, 'fire', cx_ - .22, cx_ + .22, -1.035, -1.02, 1.45, 1.85, bev=0)
    bx(M, 'iron', cx_ - .015, cx_ + .015, -1.045, -1.03, 1.45, 1.85, bev=0)
    bx(M, 'iron', cx_ - .22, cx_ + .22, -1.045, -1.03, 1.63, 1.67, bev=0)
    bx(M, 'iron', cx_ + .34, cx_ + .4, -1.06, -1.0, 1.5, 1.8, bev=.004)
    LIGHTS.append(('firebox', 'POINT', (cx_, -1.7, 1.7), 70, 'FF6A1F', .15))
    # domo de laton con valvula de seguridad
    lathe(M, 'brass', [(0, 2.4), (.34, 2.4), (.37, 2.58), (.31, 2.95), (.17, 3.1), (0, 3.16)], Vector((cx_, -.3, 0)), (0, 0, 1), 28, closed=False)
    cyl(M, 'brass', Vector((cx_, 1.6, 2.4)), Vector((cx_, 1.6, 2.78)), .07, seg=12)
    sph(M, 'iron', Vector((cx_, 1.6, 2.86)), .09, seg=12, rings=7)
    cyl(M, 'iron', Vector((cx_, 1.6, 2.78)), Vector((cx_ + .3, 1.6, 2.78)), .014, seg=6)
    sph(M, 'iron', Vector((cx_ + .32, 1.6, 2.78)), .05, seg=8, rings=5)
    STEAMS.append(('steam.b', (cx_, 1.6, 2.98), 1.7, .26, (1.0, -.4)))
    # ----- chimenea alta (tramos para que se doble con la casa), con bridas, tirante a la pared y dos vientos al tejado
    sx_, sy_ = cx_, .8
    zs = [2.3 + i * .95 for i in range(14)] + [15.4]
    cyl(M, 'iron', Vector((sx_, sy_, 2.3)), Vector((sx_, sy_, 2.95)), .27, r2=.16, seg=18)
    for a, b in zip(zs[:-1], zs[1:]):
        cyl(M, 'iron', Vector((sx_, sy_, a if a > 2.95 else 2.95)), Vector((sx_, sy_, b)), .16, seg=18)
    for z in (4.9, 7.3, 9.7, 12.1, 14.5):
        cyl(M, 'rust', Vector((sx_, sy_, z - .05)), Vector((sx_, sy_, z + .05)), .195, seg=18)
    cyl(M, 'patina', Vector((sx_, sy_, zl(sx_) - .25)), Vector((sx_, sy_, zl(sx_) + .35)), .34, r2=.19, seg=18)
    cyl(M, 'iron', Vector((sx_, sy_, 15.4)), Vector((sx_, sy_, 15.62)), .16, r2=.24, seg=18)
    for a in (0, 120, 240):
        c, s = cos(radians(a)), sin(radians(a))
        cyl(M, 'iron', Vector((sx_ + .2 * c, sy_ + .2 * s, 15.6)), Vector((sx_ + .2 * c, sy_ + .2 * s, 15.8)), .012, seg=6)
    cyl(M, 'iron', Vector((sx_, sy_, 15.76)), Vector((sx_, sy_, 16.06)), .36, r2=.0, seg=18)
    # tirante al muro (z=5.3) con placa
    cyl(M, 'iron', Vector((sx_ + .15, sy_, 5.3)), Vector((-5.22, sy_, 5.3)), .022, seg=8)
    bx(M, 'iron', -5.22, -5.18, sy_ - .1, sy_ + .1, 5.2, 5.4, bev=.004)
    # vientos al tejado
    zr_ = lambda x: 7 + 1.18 * (5.7 - abs(x))
    ang = math.atan(1.18)
    for yy in (-.9, 2.5):
        px = -3.4
        cyl(M, 'iron', Vector((sx_ + .12, sy_, 12.5)), Vector((px, yy, zr_(px) + .1)), .011, seg=6)
        boxm(M, 'iron', Vector((px, yy, zr_(px) + .08)), (.24, .24, .035), Matrix.Rotation(-ang, 3, 'Y'), bev=.004)
        sph(M, 'iron', Vector((px, yy, zr_(px) + .12)), .035, seg=8, rings=5)
    STEAMS.append(('steam.a', (sx_, sy_, 16.1), 5.0, 1.3, (3.8, -1.3)))
    return nt


def pipes(M, rng):
    r = .04
    cx_ = -6.3
    xw, zH = -5.4, 6.72
    # nodo A: del domo sube, atraviesa el tejado del anexo (collarin de plomo) y gira al muro oeste
    cr(M, [(cx_, -.3, 3.1), (cx_, -.3, 4.55), (xw, -.3, 4.55), (xw, -.3, zH)], r, .45)
    cyl(M, 'patina', Vector((cx_, -.3, zl(cx_) - .05)), Vector((cx_, -.3, zl(cx_) + .3)), .15, r2=.05, seg=14)
    sph(M, 'brass', Vector((xw, -.3, zH)), .1, seg=14, rings=8)
    cyl(M, 'copper', Vector((xw, -.3, 5.6)), Vector((xw - .22, -.3, 5.6)), .014, seg=8)
    gauge(M, Vector((xw - .26, -.3, 5.6)), (-1, 0, 0), .12)
    # rama sur: sobre las ventanas de la fachada oeste y de la sur, esquina del torreon, riser por el reloj, silbato
    pS = [(xw, -.3, zH), (xw, -4.56, zH), (2.62, -4.56, zH), (2.62, -6.8, zH), (2.62, -6.8, 10.4), (2.62, -7.2, 10.4), (5.5, -7.2, 10.4)]
    cr(M, pS, r, .45)
    # manguitos de laton y chorreones (solo sobre los pilares entre ventanas)
    for y, st in ((-3.6, .55), (-1.0, .6)):
        cyl(M, 'brass', Vector((xw, y - .05, zH)), Vector((xw, y + .05, zH)), r * 1.5, seg=14)
        streak(M, 'rust', -5.238, y, zH - .06, 'y', st, .05)
    for x, st in ((-4.8, .5), (-2.0, .6), (.2, .5)):
        cyl(M, 'brass', Vector((x - .05, -4.56, zH)), Vector((x + .05, -4.56, zH)), r * 1.5, seg=14)
        streak(M, 'rust', x, -4.438, zH - .06, 'x', st, .05)
    # ménsulas a la pared
    for y in (-3.9, -2.6, -1.3, 1.2, 2.4, 3.4):
        cyl(M, 'iron', Vector((xw, y, zH)), Vector((-5.2, y, zH)), .012, seg=6)
    for x in (-4.6, -2.0, 0.3, 2.0):
        cyl(M, 'iron', Vector((x, -4.56, zH)), Vector((x, -4.42, zH)), .012, seg=6)
    for z in (8.0, 9.4):
        cyl(M, 'iron', Vector((2.62, -6.8, z)), Vector((2.78, -6.8, z)), .012, seg=6)
    # valvula de volante sobre la sur (x=-2.4) con su purga
    vx = -2.4
    cyl(M, 'brass', Vector((vx - .11, -4.56, zH)), Vector((vx + .11, -4.56, zH)), .068, seg=16)
    cyl(M, 'copper', Vector((vx, -4.56, zH)), Vector((vx, -4.56, zH + .34)), .014, seg=8)
    wheel(M, 'iron', Vector((vx, -4.56, zH + .36)), (0, 0, 1), .14)
    cyl(M, 'brass', Vector((vx + .07, -4.56, zH)), Vector((vx + .07, -4.56, zH + .1)), .02, seg=8)
    STEAMS.append(('steam.c', (vx + .07, -4.56, zH + .14), 1.2, .22, (1.2, -.4)))
    # manometro sobre la sur
    cyl(M, 'copper', Vector((-4.2, -4.56, zH)), Vector((-4.2, -4.8, zH)), .014, seg=8)
    gauge(M, Vector((-4.2, -4.84, zH)), (0, -1, 0), .105)
    # manometro en el riser del torreon (mira al oeste)
    cyl(M, 'copper', Vector((2.62, -6.8, 9.0)), Vector((2.37, -6.8, 9.0)), .014, seg=8)
    gauge(M, Vector((2.33, -6.8, 9.0)), (-1, 0, 0), .11)
    # silbato: tres tubos colgando del colector bajo la cornisa
    for k, (xx, hh) in enumerate(((5.05, .52), (5.25, .82), (5.45, .62))):
        cyl(M, 'brass', Vector((xx, -7.2, 10.4)), Vector((xx, -7.2, 10.4 - hh)), .036, seg=12)
        cyl(M, 'brass', Vector((xx, -7.2, 10.4 - hh)), Vector((xx, -7.2, 10.4 - hh - .04)), .045, seg=12)
    sph(M, 'brass', Vector((5.5, -7.2, 10.4)), .06, seg=10, rings=6)
    STEAMS.append(('steam.d', (5.25, -7.2, 9.55), 1.6, .26, (1.3, -.9)))
    # rama norte (al estudio): baja por la esquina NO y recorre la fachada norte con T y volante
    pN = [(xw, -.3, zH), (xw, 4.56, zH), (xw, 4.56, 3.3), (1.9, 4.56, 3.3), (1.9, 4.40, 3.3)]
    cr(M, pN, r, .45)
    cyl(M, 'iron', Vector((1.9, 4.46, 3.3)), Vector((1.9, 4.43, 3.3)), .085, seg=14)
    for y, st in ((.9, .55), (3.5, .55)):
        cyl(M, 'brass', Vector((xw, y - .05, zH)), Vector((xw, y + .05, zH)), r * 1.5, seg=14)
        streak(M, 'rust', -5.238, y, zH - .06, 'y', st, .05)
    tx = -.9
    cyl(M, 'brass', Vector((tx, 4.56, 3.3 - .06)), Vector((tx, 4.56, 3.3 + .06)), .06, seg=14)
    copper_run(M, [(tx, 4.56, 3.3), (tx, 4.40, 3.3)], r=r * .8, clamp_every=.5)
    cyl(M, 'iron', Vector((tx, 4.46, 3.3)), Vector((tx, 4.43, 3.3)), .085, seg=14)
    cyl(M, 'copper', Vector((tx, 4.56, 3.3)), Vector((tx, 4.56, 3.62)), .014, seg=8)
    wheel(M, 'iron', Vector((tx, 4.56, 3.64)), (0, 0, 1), .11)
    for x in (-.3, -3.9, .6):
        cyl(M, 'brass', Vector((x - .04, 4.56, 3.3)), Vector((x + .04, 4.56, 3.3)), r * 1.5, seg=14)
        streak(M, 'rust', x, 4.438, 3.3 - .06, 'x', .55, .05)
    for x in (-4.6, -3.2, -1.9, -.2, 1.0):
        cyl(M, 'iron', Vector((x, 4.56, 3.3)), Vector((x, 4.46, 3.3)), .012, seg=6)


def clock(M, rng):
    """Reloj mecanico en la cara oeste del torreon (x=2.8, mira a -x): esfera, maquinaria vista y cilindro de vapor."""
    xf = 2.8
    yc, zc, R = -5.5, 9.5, .68
    cyl(M, 'dial', Vector((xf + .01, yc, zc)), Vector((xf - .09, yc, zc)), R, seg=40)
    torus(M, 'brass', Vector((xf - .085, yc, zc)), (1, 0, 0), R + .045, .045, seg=40, rseg=8)
    torus(M, 'iron', Vector((xf - .085, yc, zc)), (1, 0, 0), R - .1, .012, seg=36, rseg=6)
    for h in range(12):
        a = h * pi / 6
        big = h % 3 == 0
        rr_ = R - .08 - (.09 if big else .05)
        L = .16 if big else .09
        W = .045 if big else .025
        boxm(M, 'soot', Vector((xf - .092, yc - rr_ * sin(a), zc + rr_ * cos(a))), (.012, W, L), Matrix.Rotation(a, 3, 'X'), bev=0)
    # agujas a las 10:08 + eje
    for ang, ln, wd, zx in ((radians(304), .34, .05, .098), (radians(48), .52, .035, .114)):
        mid = Vector((xf - zx, yc - sin(ang) * ln / 2, zc + cos(ang) * ln / 2))
        boxm(M, 'iron', mid, (.016, wd, ln), Matrix.Rotation(ang, 3, 'X'), bev=0)
        tip = Vector((xf - zx, yc - sin(ang) * ln, zc + cos(ang) * ln))
        boxm(M, 'iron', tip, (.016, wd * 1.6, wd * 1.6), Matrix.Rotation(ang, 3, 'X') @ Matrix.Rotation(.785, 3, 'X'), bev=0)
    cyl(M, 'brass', Vector((xf - .1, yc, zc)), Vector((xf - .16, yc, zc)), .055, r2=.03, seg=14)
    # maquinaria vista bajo la esfera: placa, tren de engranajes con ejes que atraviesan la placa, cilindro de vapor
    # T-628.3b: sin placa de hierro de 2 x 1,5 m tras los engranajes (era el trozo negro bajo la esfera); los ejes se clavan en el entablado
    gc1 = Vector((xf - .1, yc, 7.95))
    gc2 = Vector((xf - .1, yc, 7.95 + .42 + .2 - .035))
    gc3 = Vector((xf - .1, yc - (.42 + .16 - .035), 7.95))
    gear(M, 'brass', gc1, (1, 0, 0), .42, 16, .05, spokes=5)
    gear(M, 'brass', gc2, (1, 0, 0), .2, 9, .05, spokes=3)
    gear(M, 'brass', gc3, (1, 0, 0), .16, 7, .05, spokes=3)
    for g in (gc1, gc2, gc3):
        cyl(M, 'iron', g + Vector((.075, 0, 0)), g + Vector((-.05, 0, 0)), .03, seg=10)
    cy_x, cy_y = xf - .12, -6.52
    cyl(M, 'brass', Vector((cy_x, cy_y, 7.15)), Vector((cy_x, cy_y, 7.95)), .09, seg=16)
    cyl(M, 'iron', Vector((cy_x, cy_y, 7.95)), Vector((cy_x, cy_y, 8.12)), .02, seg=8)
    crank = gc3 + Vector((-.03, -.1, .06))
    cyl(M, 'iron', Vector((cy_x, cy_y, 8.1)), crank, .015, seg=8)
    sph(M, 'iron', crank, .03, seg=8, rings=5)
    cyl(M, 'brass', Vector((cy_x, cy_y, 7.15)), Vector((cy_x, cy_y, 7.07)), .12, seg=16)
    cyl(M, 'copper', Vector((2.62, -6.8, 7.5)), Vector((cy_x + .02, cy_y, 7.5)), .02, seg=8)
    STEAMS.append(('steam.e', (cy_x - .1, cy_y, 7.98), 1.1, .2, (1.0, -.5)))
    LIGHTS.append(('w_clock', 'POINT', (2.0, yc, zc + .1), 45, 'FFB070', .15))


def cistern(M, rng):
    """Cisterna de cobre en la esquina NO, alimentada por la canal oeste; sale al anexo de la caldera."""
    cx_, cy2 = -7.0, 5.6
    zb, zt = 2.25, 3.85
    cyl(M, 'copper', Vector((cx_, cy2, zb - .02)), Vector((cx_, cy2, zt)), .75, seg=30)
    for z in (zb + .03, (zb + zt) / 2, zt - .03):
        cyl(M, 'patina', Vector((cx_, cy2, z - .03)), Vector((cx_, cy2, z + .03)), .78, seg=30)
    for z in (zb + .03, (zb + zt) / 2, zt - .03):
        for ak in range(24):
            aa = radians(ak * 15 + 4)
            sph(M, 'iron', Vector((cx_ + .78 * cos(aa), cy2 + .78 * sin(aa), z)), .016, seg=6, rings=4)
    cyl(M, 'patina', Vector((cx_, cy2, zt)), Vector((cx_, cy2, zt + .1)), .55, r2=.38, seg=26)
    cyl(M, 'iron', Vector((cx_, cy2, zt + .1)), Vector((cx_, cy2, zt + .16)), .1, seg=12)
    # armazon: 4 postes, travesaños, carriles superiores y vigas que sostienen el fondo
    for sx in (-1, 1):
        for sy in (-1, 1):
            bx(M, 'walnut.z', cx_ + sx * .62 - .08, cx_ + sx * .62 + .08, cy2 + sy * .62 - .08, cy2 + sy * .62 + .08, 0, zb, bev=.006)
    for z in (.9, 1.7):
        for sgn in (-1, 1):
            bx(M, 'walnut.x', cx_ - .62, cx_ + .62, cy2 + sgn * .62 - .04, cy2 + sgn * .62 + .04, z - .05, z + .05, bev=.004)
            bx(M, 'walnut.y', cx_ + sgn * .62 - .04, cx_ + sgn * .62 + .04, cy2 - .62, cy2 + .62, z - .05, z + .05, bev=.004)
    for sgn in (-1, 1):
        bx(M, 'walnut.x', cx_ - .75, cx_ + .75, cy2 + sgn * .62 - .06, cy2 + sgn * .62 + .06, zb - .1, zb, bev=.006)
    for sx in (-.3, .3):
        bx(M, 'walnut.y', cx_ + sx - .06, cx_ + sx + .06, cy2 - .68, cy2 + .68, zb - .2, zb - .1, bev=.006)
    # prolongacion de la canal oeste hasta la cisterna, con su poste
    bx(M, 'patina', -5.87, -5.73, 4.9, 5.85, 6.80, 6.93, bev=.004)
    bx(M, 'walnut.z', -5.87, -5.73, 5.71, 5.85, -.05, 6.80, bev=.006)
    gp = [(-5.8, 5.6, 6.8), (-5.8, 5.6, 4.5), (cx_, 5.6, 4.5), (cx_, 5.6, zt + .12)]
    copper_run(M, gp, r=.045, clamp_every=.5)
    for p in gp[1:-1]:
        sph(M, 'patina', Vector(p), .066, seg=12, rings=6)
    cyl(M, 'patina', Vector((-5.8, 5.6, 6.83)), Vector((-5.8, 5.6, 6.98)), .11, r2=.06, seg=12)
    for z in (6.0, 5.2):
        bx(M, 'iron', -5.85, -5.75, 5.58, 5.72, z - .03, z + .03, bev=.003)
    cyl(M, 'iron', Vector((-6.7, 5.6, 4.5)), Vector((-6.7, 5.6, 3.95)), .012, seg=6)
    # salida al anexo de la caldera: entra por el extremo trasero del tambor (y=2.66), con valvula de volante
    op = [(cx_, cy2, zb + .05), (cx_, cy2, .5), (-6.15, cy2, .5), (-6.15, 3.4, .5), (-6.15, 3.4, 1.7), (-6.15, 2.6, 1.7)]
    copper_run(M, op, r=.04, clamp_every=.6)
    for p in op[1:-1]:
        sph(M, 'brass', Vector(p), .058, seg=12, rings=6)
    bx(M, 'iron', -6.27, -6.03, 3.2, 3.28, 1.58, 1.82, bev=.006)
    cyl(M, 'iron', Vector((-6.15, 3.4, 1.1)), Vector((-6.15, 3.2, 1.1)), .012, seg=6)
    for (px, py) in ((-6.575, 5.6), (-6.15, 4.6)):
        bx(M, 'iron', px - .04, px + .04, py - .04, py + .04, -.02, .46, bev=.004)
    cyl(M, 'brass', Vector((-6.15, 4.32, .5)), Vector((-6.15, 4.48, .5)), .06, seg=14)
    cyl(M, 'copper', Vector((-6.15, 4.4, .5)), Vector((-6.15, 4.4, .86)), .014, seg=8)
    wheel(M, 'iron', Vector((-6.15, 4.4, .88)), (0, 0, 1), .12)
    cyl(M, 'copper', Vector((cx_ - .72, cy2, 3.0)), Vector((cx_ - .85, cy2, 3.0)), .014, seg=8)
    gauge(M, Vector((cx_ - .89, cy2, 3.0)), (-1, 0, 0), .09)
    streak(M, 'rust', cx_ + .5, cy2 - .76, 2.4, 'x', 1.0, .1)
    bx(M, 'water', cx_ - .9, cx_ + .9, cy2 - .9, cy2 + .9, .0, .004, bev=0)


def plume(M, key, base, h, rmax, drift):
    """penacho de vapor: solido de revolucion que se curva con el viento (+x/-y) segun sube."""
    bm = M[key]
    n0 = len(bm.verts)
    prof = [(0, 0), (.30, 0), (.50, .10), (.78, .30), (1.0, .55), (.92, .80), (.55, .95), (0, 1.0)]
    lathe(M, key, [(r * rmax, t * h) for r, t in prof], Vector(base), (0, 0, 1), 16, closed=False)
    bm.verts.ensure_lookup_table()
    for v in list(bm.verts)[n0:]:
        t = max(0.0, (v.co.z - base[2]) / h)
        v.co.x += drift[0] * t ** 1.7
        v.co.y += drift[1] * t ** 1.7


def hoist(M, rng):
    hx = .6
    zb = 11.85
    bx(M, 'walnut.y', hx - .07, hx + .07, -6.25, -4.42, zb - .08, zb + .08, bev=.006)
    cyl(M, 'walnut.y', Vector((hx, -4.45, 10.9)), Vector((hx, -5.7, zb - .05)), .05, seg=8)
    bx(M, 'iron', hx - .09, hx + .09, -4.44, -4.4, zb - .15, zb + .15, bev=.004)
    # polea en la punta de la viga
    torus(M, 'iron', Vector((hx, -6.1, zb - .22)), (1, 0, 0), .11, .02, seg=18, rseg=6)
    cyl(M, 'iron', Vector((hx - .06, -6.1, zb - .22)), Vector((hx + .06, -6.1, zb - .22)), .02, seg=8)
    bx(M, 'iron', hx - .07, hx - .06, -6.18, -6.02, zb - .34, zb - .05, bev=0)
    bx(M, 'iron', hx + .06, hx + .07, -6.18, -6.02, zb - .34, zb - .05, bev=0)
    # cuerda -> cajon colgado frente a la trampilla -> cuerda de vuelta, guiada por dos brazos de hierro, al cabrestante
    rope(M, Vector((hx, -6.1, zb - .33)), Vector((hx, -6.1, 2.95)))
    bx(M, 'oak.z', hx - .32, hx + .32, -6.42, -5.78, 2.2, 2.8, bev=.01)
    for z in (2.35, 2.65):
        bx(M, 'iron', hx - .33, hx + .33, -6.43, -5.77, z - .02, z + .02, bev=.004)
    cyl(M, 'iron', Vector((hx, -6.1, 2.8)), Vector((hx, -6.1, 2.93)), .018, seg=8)
    rope(M, Vector((hx, -6.1, zb - .12)), Vector((hx, -4.7, zb - .12)))
    rope(M, Vector((hx, -4.7, zb - .12)), Vector((hx, -4.7, 1.27)))
    rope(M, Vector((hx, -4.7, 1.27)), Vector((hx, -4.575, 1.2)))
    for z in (8.0, 4.5):
        cyl(M, 'iron', Vector((hx, -4.43, z)), Vector((hx, -4.7, z)), .012, seg=6)
        sph(M, 'iron', Vector((hx, -4.7, z)), .026, seg=8, rings=5)
    # cabrestante de mano en la pared
    wy = -4.5
    bx(M, 'iron', hx - .27, hx - .23, wy - .07, wy + .07, .95, 1.4, bev=.003)
    bx(M, 'iron', hx + .23, hx + .27, wy - .07, wy + .07, .95, 1.4, bev=.003)
    cyl(M, 'walnut.x', Vector((hx - .25, wy, 1.2)), Vector((hx + .25, wy, 1.2)), .075, seg=12)
    cyl(M, 'iron', Vector((hx + .25, wy, 1.2)), Vector((hx + .42, wy, 1.2)), .014, seg=8)
    cyl(M, 'iron', Vector((hx + .42, wy, 1.2)), Vector((hx + .42, wy - .16, 1.05)), .012, seg=6)
    cyl(M, 'walnut.x', Vector((hx + .38, wy - .16, 1.05)), Vector((hx + .5, wy - .16, 1.05)), .02, seg=8)
    streak(M, 'rust', hx, -4.436, .95, 'x', .35, .12)


def tree(M, rng, p, d, ln, r, depth):
    q = p + d * ln
    seg = 12 if depth >= 4 else (10 if depth >= 2 else 8)
    cyl(M, 'burnt.z', p, q, r, r2=r * .62, seg=seg)
    if depth <= 0 or r < .018:
        return
    n = 2 if depth > 1 else rng.choice((1, 2))
    for i in range(n + (1 if depth == 4 else 0)):
        ang = rng.uniform(.3, .75)
        ax = Vector((rng.gauss(0, 1), rng.gauss(0, 1), 0)).normalized()
        nd = (d * cos(ang) + ax * sin(ang) + Vector((0, 0, .12))).normalized()
        tree(M, rng, q, nd, ln * rng.uniform(.68, .86), r * .62, depth - 1)


# ----------------------------------------------------------------------------- deformacion (casa torcida)
def sm(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def defo_xyz(x, y, z):
    dx = -.5 * max(0.0, (z - .6) / 13.0) ** 1.5                                  # cuerpo inclinado hacia el oeste
    mk = max(0.0, min(1.0, (-4.0 - y) / 3.0)) * sm((x - 1.9) / .4)               # el torreon se inclina al este
    dx += .8 * mk * min(max(z - .6, 0.0) / 10.4, 1.0) ** 1.5
    w = 1 - sm((abs(x) - 5.6) / .7)
    c = max(0.0, min(1.0, (z - 7.2) / 6.55))
    dz = -.55 * max(0.0, 1 - (y / 5.2) ** 2) * c * w                              # cumbrera combada
    return x + dx, y, z + dz


def DEFO(p):
    return Vector(defo_xyz(p[0], p[1], p[2]))


# ----------------------------------------------------------------------------- terreno
XA, XB, YA, YB = -27.0, 22.0, -38.0, 24.0


def hfbig(x, y):
    r = math.hypot(x, y)
    a = 4.5 * sm((r - 55) / 75) * (.5 + .5 * sin(x * .045 + 1.3) * cos(y * .05 - .4))
    b = 6.0 * sm((r - 90) / 110) * (.5 + .5 * sin(x * .02 - .8) * sin(y * .025 + 2.0))
    mi = .25 * sin(x * .31 + y * .17) * sm((r - 18) / 30)
    return a + b + mi - .05


def rect_d(x, y, x0, x1, y0, y1):
    return math.hypot(max(x0 - x, 0.0, x - x1), max(y0 - y, 0.0, y - y1))


def ffade(x, y):
    d = min(rect_d(x, y, -9.2, 6.4, -7.3, 6.8), rect_d(x, y, -2.6, .2, -60.0, -6.0))
    return sm((d - .8) / 4.2)


def gdet(x, y):
    return (.05 * sin(x * .9 + 1.1) * sin(y * .7 + .3) + .035 * sin(x * 1.7 + y * 1.3 + 2.0)
            + .03 * sin(y * 2.3 - x * .5 + .7) + .03 * sin(x * .35 + y * .2))


def Bf(x, y):
    return sm(min(x - XA, XB - x, y - YA, YB - y) / 5.9)


def xcf(y):
    return -1.2 + .1 * sin(y * .4)


def rutterm(x, y):
    if y > -10.8:
        return 0.0
    f = sm((-y - 10.8) / 1.7)
    xc = xcf(y)
    t = 0.0
    for s in (-1, 1):
        d = .09 + sum(.06 * math.exp(-((y - y0) / .9) ** 2) for y0 in (-12.8, -15.4, -18.2))
        t -= d * math.exp(-.5 * ((x - xc - s * .65) / .38) ** 2)
    t += .04 * math.exp(-.5 * ((x - xc) / .3) ** 2)
    return f * t


def depr(x, y):
    return (-.07 * math.exp(-.5 * ((x - 2.8) ** 2 + (y + 9.2) ** 2) / 1.3 ** 2)
            - .06 * math.exp(-.5 * ((x + 4.2) ** 2 + (y + 8.6) ** 2) / 1.1 ** 2))


def Zn(x, y):
    B = Bf(x, y)
    return ffade(x, y) * (hfbig(x, y) + gdet(x, y) * B) + rutterm(x, y) * B + depr(x, y)


def Zfar(x, y):
    inn = sm(min(x - XA, XB - x, y - YA, YB - y) / 4.0)
    return hfbig(x, y) - .03 - .5 * inn


def ground_z(x, y):
    return Zn(x, y) if (XA < x < XB and YA < y < YB) else Zfar(x, y)


def grid_solid(M, key, xa, xb, ya, yb, nx, ny, hf, zs):
    """malla cerrada (cara superior + faldon + fondo) para que las normales salgan bien."""
    bm = M[key]
    V = []
    for i in range(nx + 1):
        col = []
        for j in range(ny + 1):
            x = xa + (xb - xa) * i / nx
            y = ya + (yb - ya) * j / ny
            col.append(bm.verts.new((x, y, hf(x, y))))
        V.append(col)
    for i in range(nx):
        for j in range(ny):
            bm.faces.new((V[i][j], V[i + 1][j], V[i + 1][j + 1], V[i][j + 1]))
    ring = [V[i][0] for i in range(nx)] + [V[nx][j] for j in range(ny)] + [V[i][ny] for i in range(nx, 0, -1)] + [V[0][j] for j in range(ny, 0, -1)]
    bot = [bm.verts.new((v.co.x, v.co.y, zs)) for v in ring]
    n = len(ring)
    for k in range(n):
        k2 = (k + 1) % n
        bm.faces.new((ring[k], bot[k], bot[k2], ring[k2]))
    bm.faces.new(bot[::-1])


def puddle(M, cx, cy, L, rmax=3.2, na=28):
    """charco cerrado: el borde se busca donde el terreno sube hasta el nivel del agua."""
    pts = []
    for k in range(na):
        a = 2 * pi * k / na
        r = 0.0
        while r < rmax and ground_z(cx + r * cos(a), cy + r * sin(a)) < L:
            r += .04
        rr = r * 1.03 + .01
        pts.append((cx + rr * cos(a), cy + rr * sin(a)))
    bm = M['water']
    c1 = bm.verts.new((cx, cy, L))
    c0 = bm.verts.new((cx, cy, L - .02))
    t = [bm.verts.new((px, py, L)) for px, py in pts]
    b = [bm.verts.new((px, py, L - .02)) for px, py in pts]
    for k in range(na):
        k2 = (k + 1) % na
        bm.faces.new((c1, t[k], t[k2]))
        bm.faces.new((c0, b[k2], b[k]))
        bm.faces.new((t[k], b[k], b[k2], t[k2]))


def environment(M, rng):
    grid_solid(M, 'dirt', XA, XB, YA, YB, 148, 188, Zn, -1.2)
    grid_solid(M, 'terrain', -220.0, 220.0, -220.0, 220.0, 100, 100, Zfar, -4.0)
    # sendero de losas hasta los escalones, a ras del suelo (resalte <= 1 cm)
    y = -6.7
    while y > -10.6:
        x = -1.225 + rng.gauss(0, .1)
        bx(M, 'stone2', x - rng.uniform(.3, .4), x + rng.uniform(.3, .4), y - .3, y + .3, -.05, .008, bev=.004)
        y -= rng.uniform(.62, .78)
    # charcos: dos hundimientos junto al sendero y tres en las roderas
    for (cx, cy, dd) in ((2.8, -9.2, .035), (-4.2, -8.6, .03)):
        puddle(M, cx, cy, ground_z(cx, cy) + dd)
    for y0 in (-12.8, -15.4, -18.2):
        for s in (-1, 1):
            cx = xcf(y0) + s * .65
            puddle(M, cx, y0, ground_z(cx, y0) + .055)
    # valla frontal con cancela: pasillo libre entre postes -1.69 .. -.71 (0.98 m)
    fy = -10.5
    gl, gr = -2.25, -.15      # T-628.3b: paso libre 1,96 m entre caras de poste (>= 1,8 m con las estacas torcidas), centrado en x = -1,2
    for x in [-9 + i * 1.8 for i in range(11) if i != 4 and abs(-9 + i * 1.8 + 1.2) > 1.4] + [gl, gr]:
        if x > 9.1:
            continue
        h = 1.55 if x in (gl, gr) else 1.3
        tl = rng.gauss(0, .03)
        if x == gl:
            tl = -abs(tl)       # los postes de la cancela se inclinan hacia fuera, nunca sobre el paso
        elif x == gr:
            tl = abs(tl)
        bx(M, 'walnut.z', x - .07, x + .07, fy - .07, fy + .07, -.35, h, bev=.006,
           R=Matrix.Rotation(tl, 3, 'Y'))
    for z in (.45, .95):
        for a, b in ((-9, gl), (gr, 9)):
            bx(M, 'walnut.x', a, b, fy + .06, fy + .1, z - .04, z + .04, bev=.004,
               R=Matrix.Rotation(rng.gauss(0, .01), 3, 'Y'))
    x = -9.0
    while x < 9.0:
        if not (gl - .1 < x < gr + .1) and rng.random() > .17:
            hh = rng.uniform(1.05, 1.25)
            boxm(M, 'burnt.z', Vector((x, fy + .12, hh / 2 - .15)), (.1, .03, hh + .3),
                 Matrix.Rotation(rng.gauss(0, .045), 3, 'Y') @ Matrix.Rotation(rng.gauss(0, .03), 3, 'X'), bev=.003)
        x += .24
    # hoja de la cancela abierta hacia fuera, colgada del poste este
    gx = gr + .03
    for z in (.42, .92):
        bx(M, 'walnut.y', gx - .04, gx + .04, fy - 1.0, fy - .07, z - .04, z + .04, bev=.004)
    for yy in (-.1, -.55, -.97):
        bx(M, 'walnut.z', gx - .045, gx + .045, fy + yy - .04, fy + yy + .04, .1, 1.1, bev=.004)
    boxm(M, 'walnut.z', Vector((gx, fy - .52, .62)), (.06, 1.18, .05), Matrix.Rotation(.62, 3, 'X'), bev=.003)
    for z in (.42, .92):
        bx(M, 'iron', gx - .05, gx + .05, fy - .2, fy - .05, z - .035, z + .035, bev=.003)
    # arboles secos: uno cerca, otros al fondo
    gp = lambda x, y: ground_z(x, y) - .1
    tree(M, rng, Vector((-15.5, 11.0, gp(-15.5, 11.0))), Vector((.06, .02, 1)).normalized(), 2.6, .3, 5)
    for (tx, ty) in ((34, 26), (48, 40), (22, 44), (62, 22), (-10, 50), (-38, 30), (-30, -34), (40, -30)):
        tree(M, rng, Vector((tx, ty, gp(tx, ty))), Vector((.05, .02, 1)).normalized(), 2.2, .22, 3)
    bx(M, 'fogvol', -120, 120, -120, 120, 0, 1.4, bev=0)


def build_all(rng):
    M = Mesh()
    build_walls(M, rng)
    plinth(M, rng)
    ntiles = build_roof(M, rng)
    cnt = {k: len(M[k].verts) for k in list(M.keys())}
    ntiles += pyramid(M, rng, 4.3, -5.5, 11.1, 1.7, 15.6)
    for k in list(M.keys()):
        for v in list(M[k].verts)[cnt.get(k, 0):]:
            v.co.x += .6 * max(0.0, min(1.0, (v.co.z - 11.1) / 4.5)) ** 1.5
    chimney(M, -1.9, 1.75, 10.4, 15.2, .8, .7, tilt=(.07, -.05), yaw=.15)
    chimney(M, 1.3, -1.0, 11.4, 14.3, .7, .7, tilt=(-.05, .07), yaw=-.2)
    entrance(M, rng)
    ntiles += boiler(M, rng)
    pipes(M, rng)
    clock(M, rng)
    cistern(M, rng)
    hoist(M, rng)
    # subdividir las aristas largas en Y (cumbrera, canales, vigas) para que el combado sea suave
    for k in list(M.keys()):
        bm = M[k]
        es = []
        for e in bm.edges:
            a, b = e.verts[0].co, e.verts[1].co
            L = (a - b).length
            if L > 8.5 and abs(a.y - b.y) > .9 * L and min(a.z, b.z) >= 6.7:
                es.append(e)
        if es:
            try:
                bmesh.ops.subdivide_edges(bm, edges=es, cuts=7, use_grid_fill=True)
            except Exception as ex:
                print('subdiv', k, ex)
    for bm in list(M.values()) + list(LEAF.values()):
        for v in bm.verts:
            v.co = DEFO(v.co)
    for (key, base, h, rmax, drift) in STEAMS:
        if key in ('steam.d', 'steam.e'):    # T-628.3b: sin volutas pequenas en el modelo (parecian plumas); el vapor va en el juego
            continue
        plume(M, key, DEFO(base), h, rmax, drift)
    environment(M, rng)
    return M, ntiles


# ============================================================================= luz, camaras, comprobaciones, salida
CAMS = {
    'hero': ((-24.0, -19.0, 1.6), (-0.5, 0.0, 8.8), 28),
    'v1_fachada': ((-0.5, -25.0, 1.7), (0.0, -4.0, 7.5), 28),
    'v2_trasera': ((-8.0, 26.0, 2.0), (-4.5, 3.0, 4.6), 28),
    'v3_entrada': ((-4.5, -9.0, 1.6), (-1.2, -4.6, 1.8), 30),
    'v4_aerea': ((-21.0, 15.0, 15.0), (-2.5, 0.5, 6.0), 26),
}


def add_lights():
    d = Vector((-.85, -.30, .43)).normalized()
    sun = mk_light('SUN', 'moon', tuple(d * 60), SUN_W, '8FAAD6', angle=1.0, hide=False)
    sun.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
    sun.visible_glossy = False      # el disco de la luna se reflejaba en los cristales como una mancha redonda
    sun.visible_camera = False
    d2 = Vector((.55, .75, .35)).normalized()
    s2 = mk_light('SUN', 'moon_fill', tuple(d2 * 60), FILL_W, '7B93C0', angle=8.0, hide=False)
    s2.rotation_euler = (-d2).to_track_quat('-Z', 'Y').to_euler()
    wl = [
        ('w_estudio', (-2.4, 4.95, 2.3), 320, 'FF9A45'),
        ('w_dorm', (-5.75, 2.5, 5.6), 320, 'FF9A45'),
        ('w_torre', (4.3, -7.5, 9.1), 150, 'FF9A45'),
        ('w_sur1', (-1.1, -4.9, 5.6), 90, 'FF9A45'),
        ('w_torreW', (2.3, -5.55, 5.6), 70, 'FF9A45'),
        ('w_oeste1', (-5.7, -2.3, 5.6), 70, 'FF9A45'),
    ]
    for n, loc, e, c in wl:
        o_ = mk_light('POINT', n, tuple(DEFO(Vector(loc))), e, c, size=.25)
        o_.visible_glossy = False
        o_.visible_camera = False       # sin discos redondos de las luces tras el cristal
        o_.visible_transmission = False
        o_.visible_volume_scatter = False
    for (n, kind, loc, e, c, s) in LIGHTS:
        l_ = mk_light(kind, n, tuple(DEFO(Vector(loc))), e, c, size=s)
        l_.visible_camera = False
        l_.visible_glossy = False
        l_.visible_transmission = False


def checks(M, ntiles):
    tot = 0
    rows = []
    for ob in bpy.context.scene.objects:
        if ob.type != 'MESH':
            continue
        me = ob.data
        me.calc_loop_triangles()
        nt = len(me.loop_triangles)
        key = ob.name.split('.')[0]
        if key not in ('fogvol', 'steam'):
            tot += nt
        zs = [v.co.z for v in me.vertices]
        rows.append((key, nt, min(zs) if zs else 0, max(zs) if zs else 0))
    print('TRIS_TOTAL', tot, 'TILES', ntiles)
    for r in sorted(rows, key=lambda r: -r[1])[:40]:
        print('OBJ %-10s tris=%7d zmin=%.3f zmax=%.3f' % r)
    print('WINDOWS (cara, u0,u1,z0,z1):')
    for w in WINDOWS:
        print('  ', w)
    # ventanas y puerta tras deformar: esquinas y medidas
    def prt(tag, pts):
        q = [DEFO(Vector(p)) for p in pts]
        print(tag, ['(%.3f,%.3f,%.3f)' % tuple(v) for v in q])
        return q
    q = prt('ESTUDIO N y=4.4', [(-3.15, 4.4, 1.6), (-1.65, 4.4, 1.6), (-3.15, 4.4, 3.0), (-1.65, 4.4, 3.0)])
    print('  estudio ancho %.3f alto %.3f' % ((q[1] - q[0]).length, (q[2] - q[0]).length))
    q = prt('DORM W x=-5.2', [(-5.2, 1.9, 4.9), (-5.2, 3.1, 4.9), (-5.2, 1.9, 6.3), (-5.2, 3.1, 6.3)])
    print('  dorm ancho %.3f alto %.3f' % ((q[1] - q[0]).length, (q[2] - q[0]).length))
    q = prt('PUERTA S y=-4.4', [(-1.85, -4.4, .6), (-.60, -4.4, .6), (-1.85, -4.4, 2.7), (-.60, -4.4, 2.7)])
    print('  puerta ancho %.3f alto %.3f' % ((q[1] - q[0]).length, (q[2] - q[0]).length))


def render(name, cam, w, h, samples, exp):
    sc = bpy.context.scene
    set_render(exp, w, h, samples)
    sc.camera = bpy.data.objects[cam]
    sc.render.filepath = os.path.join(PREV, name + '.png')
    t = time.time()
    bpy.ops.render.render(write_still=True)
    print('RENDER', name, '%.1fs' % (time.time() - t))


SEP_MM = .006        # T-628.3e: separacion minima (6 mm) de las caras exteriores coincidentes con las del interior


def separate_from_interior(int_glb):
    """T-628.3e: caras exteriores coplanares (<2 mm) con caras del interior, sin tocar el interior.
    - misma normal (z-fighting visible): la exterior se mueve 6 mm hacia FUERA del edificio si es revestimiento
      exterior (clap*, clavos), o 6 mm hacia ATRAS (-n, detras de la cara del interior) si mira a una sala o hueco.
    - normales opuestas (dos solidos a tope): quedan enterradas, no se tocan salvo que den a aire."""
    from mathutils.bvhtree import BVHTree
    before = set(bpy.data.objects.keys())
    bpy.ops.import_scene.gltf(filepath=int_glb)
    imp = [bpy.data.objects[k] for k in bpy.data.objects.keys() if k not in before]
    bpy.context.view_layer.update()
    vI, pI, nI = [], [], []
    for ob in imp:
        if ob.type != 'MESH' or any(t in ob.name for t in ('_high', '_lod1', '_lod2')) or ob.hide_get() or ob.hide_viewport:
            continue
        M = ob.matrix_world.copy(); R = M.to_3x3(); b = len(vI)
        vI += [M @ v.co for v in ob.data.vertices]
        for p in ob.data.polygons:
            pI.append([b + i for i in p.vertices]); nI.append((R @ p.normal).normalized())
    for ob in imp:
        me = ob.data if ob.type == 'MESH' else None
        bpy.data.objects.remove(ob, do_unlink=True)
        if me is not None and me.users == 0:
            bpy.data.meshes.remove(me)
    bI = BVHTree.FromPolygons(vI, pI)
    tot = {'same': 0, 'op_aire': 0, 'tocadas': 0}
    for paso in range(5):
        stat = {'same': 0, 'op': 0, 'op_aire': 0, 'tocadas': 0}
        for ob in list(bpy.data.objects):
            if ob.type != 'MESH' or ob.name not in bpy.context.view_layer.objects or ob.name.split('.')[0] in ('sky', 'fogvol', 'steam'):
                continue
            M = ob.matrix_world; R = M.to_3x3(); Mi = R.inverted()
            me = ob.data
            if len(me.polygons) == 0:
                continue
            disp = {}
            key = ob.name.split('.')[0]
            for p in me.polygons:
                n = (R @ p.normal).normalized()
                vs = [M @ me.vertices[i].co for i in p.vertices]
                c = sum(vs, Vector()) / len(vs)
                kinds = []
                for q in [c] + [c + (a - c) * .6 for a in vs]:
                    loc, nn, idx, d = bI.find_nearest(q, .0045)
                    if loc is not None and abs(n.dot(nI[idx])) > .995 and abs((q - loc).dot(nI[idx])) <= .0045:
                        kinds.append('same' if n.dot(nI[idx]) > 0 else 'op')
                if len(kinds) < 2:
                    continue
                kind = max(set(kinds), key=kinds.count)
                if kind == 'op' and key.startswith('walnut') and n.z < -.5:
                    kind = 'same'   # viga a ras del techo: el interior tiene caras de los dos sentidos; se deja saliente
                if kind == 'op':
                    # enterrada: el punto 1 mm por delante de la cara esta dentro del solido del interior
                    h = bI.ray_cast(c + n * .001, n, 60)
                    if h[0] is not None and nI[h[2]].dot(n) > 0:
                        stat['op'] += 1
                        continue
                    stat['op_aire'] += 1
                    d_w = -n * SEP_MM
                else:
                    stat['same'] += 1
                    # clap* exterior: hacia fuera; viga/marco de nogal que mira abajo (techo de torre): SALIENTE 6 mm (una viga sobresale del techo);
                    # el resto hacia atras
                    sale = (key.startswith('clap') and abs(n.z) < .5 and n.y < -.5) or (key.startswith('walnut') and n.z < -.5)
                    d_w = (n if sale else -n) * SEP_MM
                # clave por direccion dominante: en una esquina (pared + techo) se SUMAN las dos, no se promedian
                ax = max(range(3), key=lambda k_: abs(d_w[k_])); gk = (ax, d_w[ax] > 0)
                for i in p.vertices:
                    disp.setdefault(i, {}).setdefault(gk, []).append(Mi @ d_w)
            if disp:
                for i, grp in disp.items():
                    tot_v = Vector()
                    for lst in grp.values():
                        tot_v += sum(lst, Vector()) / len(lst)
                    me.vertices[i].co += tot_v
                me.update()
                stat['tocadas'] += len(disp)
        print('SEPARAR paso', paso, stat)
        for k_ in tot:
            tot[k_] += stat[k_]
        if stat['same'] == 0 and stat['op_aire'] == 0:
            break
    stat['pasos'] = paso + 1
    print('SEPARAR', stat)
    return stat


def main():
    global FAST
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    FAST = 'fast' in argv
    reset()
    rng = random.Random(625)
    M, ntiles = build_all(rng)
    lo, hi = G['build'](M)
    print('BBOX', lo, hi)
    before = set(bpy.data.objects.keys())
    G['build'](LEAF)
    leaf_obs = [bpy.data.objects[k] for k in bpy.data.objects.keys() if k not in before]
    hp = DEFO(Vector(DOOR_HINGE))
    em = bpy.data.objects.new('Door_Main', None)
    em.empty_display_type = 'ARROWS'
    em.empty_display_size = .3
    bpy.context.scene.collection.objects.link(em)
    em.location = hp
    em['open_angle_deg'] = 95.0
    em['nota'] = 'bisagra oeste; abre hacia dentro girando +95 grados en Z'
    bpy.context.view_layer.update()
    inv = em.matrix_world.inverted()
    for ob in leaf_obs:
        ob.parent = em
        ob.matrix_parent_inverse = inv
    # T-628.3b: puntos de emision de vapor (empties Source_<id>); el vapor lo hace el tech-artist en el juego
    src = {'steam.a': 'chimenea', 'steam.b': 'caldera', 'steam.c': 'purga', 'steam.d': 'silbato', 'steam.e': 'reloj'}
    pts = [('Source_' + src[k], DEFO(Vector(b)), k) for (k, b, h, r, dr) in STEAMS]
    for (nm_, kind_, loc_, e_, c_, s_) in LIGHTS:
        if nm_ == 'gaslamp':
            pts.append(('Source_farol', DEFO(Vector(loc_)), 'gaslamp'))
    for nm_, p_, k_ in pts:
        e = bpy.data.objects.new(nm_, None)
        e.empty_display_type = 'SPHERE'
        e.empty_display_size = .15
        bpy.context.scene.collection.objects.link(e)
        e.location = p_
        e['origen'] = k_
        print('SOURCE', nm_, tuple(round(c, 3) for c in p_))
    print('DOOR_LEAF hinge', tuple(round(c, 3) for c in hp), 'objs', len(leaf_obs))
    lv = [v for ob in leaf_obs for v in (ob.matrix_world @ Vector(c) for c in ob.bound_box)]
    print('DOOR_LEAF bbox x %.3f..%.3f y %.3f..%.3f z %.3f..%.3f' % (min(v.x for v in lv), max(v.x for v in lv), min(v.y for v in lv), max(v.y for v in lv), min(v.z for v in lv), max(v.z for v in lv)))
    R = Matrix.Rotation(radians(95), 4, 'Z')
    lv2 = [hp + (R @ (v - hp)) for v in lv]
    print('DOOR_LEAF abierta 95 bbox x %.3f..%.3f y %.3f..%.3f' % (min(v.x for v in lv2), max(v.x for v in lv2), min(v.y for v in lv2), max(v.y for v in lv2)))
    world(WORLD_S, FOG, hor='5C6F90', mid='222F4A', top='090E1A')
    add_lights()
    for n, (loc, tgt, lens) in CAMS.items():
        mk_cam(n, loc, tgt, lens)
    set_render(EXPO, 640, 360, 16)
    checks(M, ntiles)
    if 'int=' in ' '.join(argv):
        separate_from_interior([a[4:] for a in argv if a.startswith('int=')][0])
    os.makedirs(OUTB, exist_ok=True)
    os.makedirs(PREV, exist_ok=True)
    if 'nosave' not in argv:
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUTB, 'house_exterior.blend'))
        print('SAVED blend')
    if 'norender' not in argv:
        what = [a for a in argv if a in CAMS] or ['hero']
        if 'all' in argv:
            what = list(CAMS)
        for n in what:
            if FAST:
                render(n + '_fast', n, 768, 432, 24, EXPO)
            else:
                big = n == 'hero'
                render(n + '_v2', n, 1920 if big else 960, 1080 if big else 540, 192 if big else 128, EXPO)
    if 'glb' in argv:
        export_glb(os.path.join(OUTB, 'house_exterior.glb'))
        print('GLB ok')


SUN_W, WORLD_S, FOG, EXPO, FILL_W = 3.2, 1.0, 0.0, .5, 1.1
main()
