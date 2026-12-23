# T-625.4 - dos habitaciones amuebladas (estudio y dormitorio) en estilo steampunk sombrio.
# Paco, artista 3D, 2026-12-22. REENTRANTE: cada ejecucion parte de una escena vacia.
# Uso: blender.exe -b --python T-625.4_rooms.py -- <study|bedroom|both> [fast] [nolgb] [norender]
# Reutiliza las piezas de T-625.3 (t625_3_propuestas.py, cargado con exec sin su main() final) y el
# escritorio piloto de T-625.2 (append del .blend). La concha de habitacion es codigo nuevo.
import bpy, bmesh, sys, os, math, random, time, json
from math import pi, sin, cos, radians
from mathutils import Vector, Matrix
import numpy as np

ROOT = r"."
SRC3 = ROOT + r"\art\source\3d\props\_scripts\t625_3_propuestas.py"
DESK = ROOT + r"\art\source\3d\furniture_steampunk\study\desk_pedestal_oak.blend"
OUTB = ROOT + r"\art\source\3d\rooms\steampunk"
PREV = ROOT + r"\art\source\3d\_previews\T-625.4"
FAST = False

# ----------------------------------------------------------------------------- carga de T-625.3
src = open(SRC3, encoding='utf-8').read().rstrip()
assert src.endswith("main()")
G = {'__name__': 'T3'}
exec(compile(src[:-6], 't3', 'exec'), G)
hexc, Mesh, bx, boxm, cyl, sph, lathe, torus, pipe, clamp, wheel, gauge = [G[k] for k in
    ('hexc', 'Mesh', 'bx', 'boxm', 'cyl', 'sph', 'lathe', 'torus', 'pipe', 'clamp', 'wheel', 'gauge')]

# ----------------------------------------------------------------------------- materiales nuevos
def mat_paper(key):
    m, N, L = G['_basic'](key)
    o = N.new('ShaderNodeOutputMaterial')
    b = N.new('ShaderNodeBsdfPrincipled')
    b.inputs['Roughness'].default_value = .93
    tc = N.new('ShaderNodeTexCoord')
    sp = N.new('ShaderNodeSeparateXYZ')
    L.new(tc.outputs['Object'], sp.inputs[0])

    def mth(op, a, b2=None):
        n = N.new('ShaderNodeMath')
        n.operation = op
        for i, v in ((0, a), (1, b2)):
            if v is None:
                continue
            if isinstance(v, (int, float)):
                n.inputs[i].default_value = v
            else:
                L.new(v, n.inputs[i])
        return n.outputs[0]

    def mix(a, b2, fac, bt='MIX'):
        n = N.new('ShaderNodeMix')
        n.data_type = 'RGBA'
        n.blend_type = bt
        if isinstance(fac, (int, float)):
            n.inputs[0].default_value = fac
        else:
            L.new(fac, n.inputs[0])
        for i, v in ((6, a), (7, b2)):
            if isinstance(v, tuple):
                n.inputs[i].default_value = v
            else:
                L.new(v, n.inputs[i])
        return n.outputs[2]
    s = mth('FRACT', mth('MULTIPLY', mth('ADD', sp.outputs['X'], sp.outputs['Y']), 1 / .24))
    st = N.new('ShaderNodeValToRGB')
    st.color_ramp.interpolation = 'CONSTANT'
    st.color_ramp.elements[0].color = hexc('2A2C26')
    st.color_ramp.elements[1].position = .55
    st.color_ramp.elements[1].color = hexc('3A382D')
    L.new(s, st.inputs['Fac'])
    n1 = N.new('ShaderNodeTexNoise')
    n1.inputs['Scale'].default_value = 7
    n1.inputs['Detail'].default_value = 9
    L.new(tc.outputs['Object'], n1.inputs['Vector'])
    r1 = N.new('ShaderNodeValToRGB')
    r1.color_ramp.elements[0].position = .3
    r1.color_ramp.elements[0].color = hexc('9A9A94')
    r1.color_ramp.elements[1].position = .75
    r1.color_ramp.elements[1].color = hexc('FFFFFF')
    L.new(n1.outputs['Fac'], r1.inputs['Fac'])
    col = mix(st.outputs[0], r1.outputs[0], 1.0, 'MULTIPLY')
    # humedades grandes y moho arriba
    n2 = N.new('ShaderNodeTexNoise')
    n2.inputs['Scale'].default_value = 1.4
    n2.inputs['Detail'].default_value = 5
    L.new(tc.outputs['Object'], n2.inputs['Vector'])
    r2 = N.new('ShaderNodeValToRGB')
    r2.color_ramp.elements[0].position = .5
    r2.color_ramp.elements[1].position = .68
    L.new(n2.outputs['Fac'], r2.inputs['Fac'])
    mr = N.new('ShaderNodeMapRange')
    mr.inputs['From Min'].default_value = 1.6
    mr.inputs['From Max'].default_value = 3.0
    L.new(sp.outputs['Z'], mr.inputs['Value'])
    top = mth('MULTIPLY', mr.outputs['Result'], mth('ADD', r2.outputs[0], .35))
    low = mth('MULTIPLY', r2.outputs[0], .55)
    col = mix(col, hexc('0D0B09'), mth('MINIMUM', mth('ADD', top, low), .85))
    L.new(col, b.inputs['Base Color'])
    bp = N.new('ShaderNodeBump')
    bp.inputs['Strength'].default_value = .25
    bp.inputs['Distance'].default_value = .002
    L.new(n1.outputs['Fac'], bp.inputs['Height'])
    L.new(bp.outputs[0], b.inputs['Normal'])
    L.new(b.outputs[0], o.inputs['Surface'])
    return m


G['SPECIAL']['paper'] = mat_paper
G['SPECIAL']['sky'] = lambda k: G['mat_emit'](k, '2F4A72', .7)
G['SPEC']['plaster'] = dict(c1='1E1C19', c2='36332D', rough=.95, wear='5A554A', ns=8, bump=.2, dirt=.9)


# ----------------------------------------------------------------------------- geometria de la concha
class Room:
    def __init__(self, hx, hy, H=3.0):
        self.hx, self.hy, self.H = hx, hy, H

    def frame(self, w):
        t, n, O = {'N': ((1, 0, 0), (0, -1, 0), (0, self.hy, 0)), 'S': ((1, 0, 0), (0, 1, 0), (0, -self.hy, 0)),
                   'E': ((0, 1, 0), (-1, 0, 0), (self.hx, 0, 0)), 'W': ((0, 1, 0), (1, 0, 0), (-self.hx, 0, 0))}[w]
        return Vector(t), Vector(n), Vector(O)

    def P(self, w, u, d, z):
        t, n, O = self.frame(w)
        return O + t * u + (-n) * d + Vector((0, 0, z))

    def wb(self, M, k, w, u0, u1, d0, d1, z0, z1, bev=0.):
        a, b = self.P(w, u0, d0, z0), self.P(w, u1, d1, z1)
        bx(M, k, a.x, b.x, a.y, b.y, a.z, b.z, bev=bev)

    def length(self, w):
        return self.hx if w in 'NS' else self.hy


def cuts(lo, hi, opens):
    """tramos libres de [lo,hi] sin los huecos (u0,u1)"""
    seg, cur = [], lo
    for (a, b) in sorted(opens):
        if a > cur:
            seg.append((cur, a))
        cur = max(cur, b)
    if cur < hi:
        seg.append((cur, hi))
    return seg


def build_shell(M, MC, R, openings, beam_axis, nbeams, rng):
    """M: concha; MC: techo y vigas (se ocultan en la vista de planta)."""
    hx, hy, H = R.hx, R.hy, R.H
    # --- suelo: base oscura + tablones con juntas a tope irregulares
    bx(M, 'burnt', -hx - .25, hx + .25, -hy - .25, hy + .25, -.4, -.03, bev=0)
    keys = ['oak.x', 'walnut.x', 'burnt.x', 'oak.x', 'walnut.x']
    y = -hy - .02
    while y < hy:
        wd = rng.uniform(.14, .2)
        x = -hx - .2 - rng.uniform(0, 1.0)
        while x < hx + .2:
            ln = rng.uniform(1.0, 2.5)
            x0, x1 = x, min(x + ln, hx + .2)
            zt = rng.uniform(-.0015, .0012)
            bx(M, rng.choice(keys), max(x0, -hx - .2) + .003, x1 - .003, y + .003, min(y + wd, hy + .02) - .003, -.035, zt, bev=.0015)
            x += ln
        y += wd
    # --- paredes con huecos (papel pintado)
    for w in 'NSEW':
        L = R.length(w)
        ext = .2 if w in 'NS' else 0.0
        ops = [(o['u'] - o['w'] / 2, o['u'] + o['w'] / 2, o['z0'], o['z1']) for o in openings if o['wall'] == w]
        segs = cuts(-L - ext, L + ext, [(a, b) for (a, b, _, _) in ops])
        for (a, b) in segs:
            R.wb(M, 'paper', w, a, b, 0, .2, -.3, H + .2)
        for (a, b, z0, z1) in ops:
            if z0 > 0:
                R.wb(M, 'paper', w, a, b, 0, .2, -.3, z0)
            R.wb(M, 'paper', w, a, b, 0, .2, z1, H + .2)
    # --- friso de madera, rodapie y moldura de techo (no cruzan puertas)
    for w in 'NSEW':
        L = R.length(w)
        ky = 'walnut.x' if w in 'NS' else 'walnut.y'
        kb = 'burnt.x' if w in 'NS' else 'burnt.y'
        ko = 'oak.x' if w in 'NS' else 'oak.y'
        low = [(o['u'] - o['w'] / 2 - .085, o['u'] + o['w'] / 2 + .085) for o in openings if o['wall'] == w and o['z0'] < .5]
        for (a, b) in cuts(-L, L, low):
            if b - a < .05:
                continue
            R.wb(M, ky, w, a, b, -.018, 0, .13, .93)
            R.wb(M, ky, w, a, b, -.045, 0, .93, .985, bev=.004)
            R.wb(M, kb, w, a, b, -.03, 0, 0, .13, bev=.003)
            R.wb(M, kb, w, a, b, -.038, 0, .13, .152, bev=.003)
            n = max(1, int((b - a) / .85))
            for i in range(n + 1):
                u = a + (b - a) * i / n
                R.wb(M, ky, w, max(a, u - .04), min(b, u + .04), -.034, -.018, .152, .93, bev=.003)
        R.wb(M, ko, w, -L - (.2 if w in 'NS' else 0), L + (.2 if w in 'NS' else 0), -.06, 0, H - .13, H, bev=.005)
    # --- huecos: puertas y ventanas
    for o in openings:
        w, u, wd, z0, z1 = o['wall'], o['u'], o['w'], o['z0'], o['z1']
        a, b = u - wd / 2, u + wd / 2
        if o['kind'] == 'door':
            R.wb(M, 'walnut.z', w, a - .085, a, -.04, .2, 0, z1 + .085, bev=.004)
            R.wb(M, 'walnut.z', w, b, b + .085, -.04, .2, 0, z1 + .085, bev=.004)
            R.wb(M, 'walnut.x', w, a - .085, b + .085, -.04, .2, z1, z1 + .085, bev=.004)
            R.wb(M, 'oak.x', w, a - .02, b + .02, 0, .2, -.04, .0, bev=0)  # umbral
            door(M, R, o)
        else:
            R.wb(M, 'walnut.z', w, a - .06, a, -.035, .2, z0 - .05, z1 + .06, bev=.004)
            R.wb(M, 'walnut.z', w, b, b + .06, -.035, .2, z0 - .05, z1 + .06, bev=.004)
            R.wb(M, 'walnut.x', w, a - .06, b + .06, -.035, .2, z1, z1 + .06, bev=.004)
            R.wb(M, 'walnut.x', w, a - .09, b + .09, -.075, .1, z0 - .05, z0 + .01, bev=.005)   # alfeizar
            R.wb(M, 'glass', w, a, b, .09, .1, z0, z1)
            R.wb(M, 'burnt.z', w, u - .014, u + .014, .07, .12, z0, z1, bev=.002)
            zm = (z0 + z1) / 2 + .1
            R.wb(M, 'burnt.x', w, a, b, .07, .12, zm - .014, zm + .014, bev=.002)
            # exterior: noche azulada con siluetas de tejados
            R.wb(M, 'sky', w, u - 3.5, u + 3.5, 2.6, 2.62, -.5, 5.0)
            for (du, ww, hh) in ((-1.4, 1.1, 1.2), (-.2, 1.5, .8), (1.1, .9, 1.5), (2.0, 1.0, .9)):
                R.wb(M, 'soot', w, u + du - ww / 2, u + du + ww / 2, 2.2, 2.4, -.5, z0 - .2 + hh)
    # --- techo con vigas
    bx(MC, 'plaster', -hx - .25, hx + .25, -hy - .25, hy + .25, H, H + .2, bev=0)
    if beam_axis == 'y':
        for i in range(nbeams):
            xx = -hx + (i + .5) * 2 * hx / nbeams
            bx(MC, 'walnut.y', xx - .1, xx + .1, -hy, hy, H - .23, H, bev=.008)
            for yy in (-hy + .25, hy - .25):
                bx(MC, 'iron', xx - .108, xx + .108, yy - .03, yy + .03, H - .19, H - .02, bev=.002)
    else:
        for i in range(nbeams):
            yy = -hy + (i + .5) * 2 * hy / nbeams
            bx(MC, 'walnut.x', -hx, hx, yy - .1, yy + .1, H - .23, H, bev=.008)
            for xx in (-hx + .25, hx - .25):
                bx(MC, 'iron', xx - .03, xx + .03, yy - .108, yy + .108, H - .19, H - .02, bev=.002)


def door(M, R, o):
    """hoja de madera entreabierta (dentro o fuera) + pasillo oscuro detras"""
    w, u, wd, z1 = o['wall'], o['u'], o['w'], o['z1']
    t, n, O = R.frame(w)
    a, b = u - wd / 2, u + wd / 2
    s = o.get('hinge', 1)
    uh = a if s > 0 else b
    ph = radians(o['open'])
    H0 = R.P(w, uh, .1, 0)
    e1 = t * s * cos(ph) + n * sin(ph)
    e2 = n * cos(ph) - t * s * sin(ph)
    Rm = Matrix(((e1.x, e2.x, 0), (e1.y, e2.y, 0), (e1.z, e2.z, 1)))
    Rm = Matrix(((e1.x, e2.x, 0), (e1.y, e2.y, 0), (0, 0, 1)))

    def lp(aa, bb, cc):
        return H0 + e1 * aa + e2 * bb + Vector((0, 0, cc))
    lw = wd - .01
    boxm(M, 'oak.z', lp(lw / 2, 0, z1 / 2), (lw, .045, z1), Rm, bev=.004)
    for sg in (1, -1):
        for (c0, c1_) in ((.12, 1.0), (1.12, z1 - .1)):
            boxm(M, 'walnut.z', lp(lw / 2, sg * (.0225 + .006), (c0 + c1_) / 2), (lw - .26, .014, c1_ - c0), Rm, bev=.003)
    for zz in (.25, z1 / 2, z1 - .25):
        boxm(M, 'iron', lp(.04, 0, zz), (.09, .052, .09), Rm, bev=.002)
    for sg in (1, -1):
        c = lp(lw - .08, sg * .03, 1.0)
        sph(M, 'brass', c, .028, seg=12, rings=6)
        cyl(M, 'brass', lp(lw - .08, sg * .02, 1.0), lp(lw - .08, sg * .045, 1.0), .01, seg=10)
        boxm(M, 'brass', lp(lw - .08, sg * .0235, 1.0), (.05, .004, .14), Rm, bev=0)
    # pasillo oscuro tras el hueco
    d1 = 2.0
    R.wb(M, 'burnt.x', w, a - .12, b + .12, .2, d1, -.04, 0, bev=0)
    R.wb(M, 'plaster', w, a - .6, b + .6, d1, d1 + .1, -.04, z1 + .3, bev=0)
    R.wb(M, 'plaster', w, a - .12, a, .2, d1, 0, z1 + .3, bev=0)
    R.wb(M, 'plaster', w, b, b + .12, .2, d1, 0, z1 + .3, bev=0)
    R.wb(M, 'plaster', w, a - .12, b + .12, .2, d1, z1 + .085, z1 + .3, bev=0)


def copper_run(M, pts, r=.022, clamp_every=.7):
    pipe(M, 'copper', pts, r)
    for p0, p1 in zip(pts[:-1], pts[1:]):
        p0, p1 = Vector(p0), Vector(p1)
        ln = (p1 - p0).length
        for i in range(1, int(ln / clamp_every)):
            clamp(M, p0 + (p1 - p0) * (i * clamp_every / ln), p1 - p0, r)


# ----------------------------------------------------------------------------- piezas
def place_piece(name, n, pos, rot):
    before = set(bpy.data.objects.keys())
    random.seed(625 + n)
    M = Mesh()
    ctx = G['PROPS'][n][1](M)
    G['build'](M)
    new = [bpy.data.objects[k] for k in bpy.data.objects.keys() if k not in before]
    em = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(em)
    em.location = pos
    em.rotation_euler = (0, 0, radians(rot))
    for o in new:
        o.parent = em
        o.matrix_parent_inverse = Matrix.Identity(4)
    bpy.context.view_layer.update()
    return em, ctx


def place_desk(name, pos, rot):
    sc = bpy.context.scene
    with bpy.data.libraries.load(DESK, link=False) as (s, d):
        d.scenes = list(s.scenes)
    objs = []
    for scn in d.scenes:
        for o in list(scn.collection.objects):
            if 'convcolonly' in o.name:
                continue
            objs.append(o)
    for scn in list(d.scenes):
        for o in objs:
            if o.name in scn.collection.objects:
                scn.collection.objects.unlink(o)
        bpy.data.scenes.remove(scn)
    em = bpy.data.objects.new(name, None)
    sc.collection.objects.link(em)
    em.location = pos
    em.rotation_euler = (0, 0, radians(rot))
    for o in objs:
        sc.collection.objects.link(o)
        if o.parent is None:
            o.parent = em
            o.matrix_parent_inverse = Matrix.Identity(4)
    bpy.context.view_layer.update()
    return em


# ----------------------------------------------------------------------------- comprobaciones
def hull(pts):
    pts = sorted(set(map(tuple, np.round(pts, 4))))
    if len(pts) < 3:
        return pts

    def cr(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo, up = [], []
    for p in pts:
        while len(lo) >= 2 and cr(lo[-2], lo[-1], p) <= 0:
            lo.pop()
        lo.append(p)
    for p in reversed(pts):
        while len(up) >= 2 and cr(up[-2], up[-1], p) <= 0:
            up.pop()
        up.append(p)
    return lo[:-1] + up[:-1]


def seg_d(p, a, b):
    p, a, b = np.array(p), np.array(a), np.array(b)
    ab = b - a
    t = max(0, min(1, np.dot(p - a, ab) / max(1e-12, np.dot(ab, ab))))
    return float(np.linalg.norm(p - (a + ab * t)))


def sat_overlap(A, B):
    for P in (A, B):
        for i in range(len(P)):
            a, b = P[i], P[(i + 1) % len(P)]
            nx, ny = -(b[1] - a[1]), b[0] - a[0]
            pa = [nx * q[0] + ny * q[1] for q in A]
            pb = [nx * q[0] + ny * q[1] for q in B]
            if max(pa) <= min(pb) or max(pb) <= min(pa):
                return False
    return True


def hdist(A, B):
    if sat_overlap(A, B):
        return 0.0
    d = 1e9
    for P, Q in ((A, B), (B, A)):
        for p in P:
            for i in range(len(Q)):
                d = min(d, seg_d(p, Q[i], Q[(i + 1) % len(Q)]))
    return d


def piece_data(em):
    pts, zmin, zmax, tris = [], 1e9, -1e9, 0
    stack = [em]
    while stack:
        o = stack.pop()
        stack.extend(o.children)
        if o.type != 'MESH' or 'convcol' in o.name:
            continue
        me = o.data
        nv = len(me.vertices)
        a = np.empty(nv * 3, dtype=np.float32)
        me.vertices.foreach_get('co', a)
        a = a.reshape(-1, 3)
        mw = np.array(o.matrix_world)
        w = a @ mw[:3, :3].T + mw[:3, 3]
        pts.append(w)
        tris += sum(len(p.vertices) - 2 for p in me.polygons)
    P = np.vstack(pts)
    return dict(xy=P[:, :2], zmin=float(P[:, 2].min()), zmax=float(P[:, 2].max()), tris=tris,
                bbox=[P.min(0).round(3).tolist(), P.max(0).round(3).tolist()])


def checks(R, pieces, name):
    rep = {}
    hs = {}
    for k, em in pieces.items():
        d = piece_data(em)
        hs[k] = hull(d['xy'])
        bb = d['bbox']
        inside = bb[0][0] >= -R.hx and bb[1][0] <= R.hx and bb[0][1] >= -R.hy and bb[1][1] <= R.hy
        rep[k] = dict(bbox=bb, zmin=round(d['zmin'], 3), zmax=round(d['zmax'], 3), tris=d['tris'], dentro=inside,
                      pared=[round(bb[0][0] + R.hx, 2), round(R.hx - bb[1][0], 2), round(bb[0][1] + R.hy, 2), round(R.hy - bb[1][1], 2)])
    ks = list(pieces)
    pares = {}
    for i in range(len(ks)):
        for j in range(i + 1, len(ks)):
            pares['%s|%s' % (ks[i], ks[j])] = round(hdist(hs[ks[i]], hs[ks[j]]), 2)
    rep['_distancias_m'] = pares
    rep['_interpenetraciones'] = [p for p, v in pares.items() if v <= 0.0]
    os.makedirs(PREV, exist_ok=True)
    json.dump(rep, open(os.path.join(PREV, 'checks_%s.json' % name), 'w'), indent=1)
    print('CHECKS', name, json.dumps(rep))
    return rep


# ----------------------------------------------------------------------------- luces, camaras, render
def mk_light(kind, name, loc, energy, col, size=.05, target=None, size_y=None, hide=True):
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
    o = bpy.data.objects.new(name, ld)
    bpy.context.scene.collection.objects.link(o)
    o.location = loc
    if target is not None:
        o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    if hide:
        o.visible_camera = False
    return o


def world(amb=.22, fog=.01):
    sc = bpy.context.scene
    wd = bpy.data.worlds.new('W')
    sc.world = wd
    wd.use_nodes = True
    nt = wd.node_tree
    bg = nt.nodes['Background']
    bg.inputs['Color'].default_value = hexc('10131A')
    bg.inputs['Strength'].default_value = amb
    pv = nt.nodes.new('ShaderNodeVolumePrincipled')
    pv.inputs['Density'].default_value = fog
    pv.inputs['Color'].default_value = hexc('9A9690')
    pv.inputs['Anisotropy'].default_value = .45
    nt.links.new(pv.outputs[0], nt.nodes['World Output'].inputs['Volume'])


def set_render(exp):
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    G['setup_gpu'](sc)
    cy = sc.cycles
    cy.samples = 28 if FAST else 170
    cy.use_adaptive_sampling = True
    cy.adaptive_threshold = .03
    cy.use_denoising = True
    try:
        cy.denoiser = 'OPENIMAGEDENOISE'
    except Exception:
        pass
    cy.max_bounces = 8
    cy.volume_bounces = 1
    cy.caustics_reflective = False
    cy.caustics_refractive = False
    cy.sample_clamp_indirect = 4.0
    vs = sc.view_settings
    try:
        vs.view_transform = 'AgX'
    except Exception:
        pass
    for it in vs.bl_rna.properties['look'].enum_items:
        if 'High Contrast' in it.identifier and 'Very' not in it.identifier:
            vs.look = it.identifier
            break
    vs.exposure = exp
    sc.render.resolution_x, sc.render.resolution_y = (640, 480) if FAST else (1280, 960)
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = 'PNG'


def mk_cam(name, loc, tgt, lens=20, ortho=None):
    cam = bpy.data.cameras.new(name)
    cam.clip_start = .05
    cam.clip_end = 60
    if ortho:
        cam.type = 'ORTHO'
        cam.ortho_scale = ortho
    else:
        cam.lens = lens
    co = bpy.data.objects.new(name, cam)
    bpy.context.scene.collection.objects.link(co)
    co.location = loc
    co.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    return co


# ----------------------------------------------------------------------------- habitaciones
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    G['MATC'].clear()


def grab_new(fn):
    before = set(bpy.data.objects.keys())
    fn()
    return [bpy.data.objects[k] for k in bpy.data.objects.keys() if k not in before]


def common_lights(R, bulb_xy, bulb_energy, win, fill_e, moon_e, rng_name):
    H = R.H
    bx0, by0 = bulb_xy
    mk_light('POINT', 'bulb_light', (bx0, by0, 2.15), bulb_energy, 'FF9A45', size=.05, hide=False)
    mk_light('AREA', 'fill_ceiling', (0, 0, H - .3), fill_e, 'A8BCD8', size=R.hx * 1.3, size_y=R.hy * 1.3, target=(0, 0, 0))
    w = win['wall']
    p = R.P(w, win['u'], .55, (win['z0'] + win['z1']) / 2)
    tg = Vector((0, 0, .6))
    mk_light('AREA', 'moon_window', p, moon_e, '8FAAD6', size=win['w'] * .95, size_y=(win['z1'] - win['z0']) * .95, target=tg)


def build_room(name):
    global FAST
    reset()
    sc = bpy.context.scene
    rng = random.Random(6254 if name == 'study_room' else 6255)
    pieces = {}
    if name == 'study_room':
        R = Room(2.5, 2.25)
        openings = [dict(kind='window', wall='N', u=0.0, w=1.5, z0=1.0, z1=2.4),
                    dict(kind='door', wall='S', u=1.6, w=.9, z0=0, z1=2.05, open=38, hinge=-1)]
        beam_axis, nb = 'y', 5
    else:
        R = Room(2.35, 2.1)
        openings = [dict(kind='window', wall='W', u=.5, w=1.2, z0=1.0, z1=2.4),
                    dict(kind='door', wall='E', u=-1.15, w=.9, z0=0, z1=2.05, open=-42, hinge=1)]
        beam_axis, nb = 'x', 5
    M, MC = Mesh(), Mesh()
    build_shell(M, MC, R, openings, beam_axis, nb, rng)
    # tuberias de cobre vistas (codigo de T-625.3: pipe, clamp, wheel, gauge)
    MP = Mesh()
    if name == 'study_room':
        e = R.hx - .06
        copper_run(MP, [(e, -1.3, 2.62), (e, 2.1, 2.62), (1.0, R.hy - .06, 2.62)] if False else [(e, -1.3, 2.62), (e, R.hy - .06, 2.62), (1.1, R.hy - .06, 2.62)])
        copper_run(MP, [(e, 1.45, 2.62), (e, 1.45, .12), (e - .2, 1.45, .12)], r=.02)
        wheel(MP, 'iron', (e - .05, 1.45, 1.25), (-1, 0, 0), .06)
        gauge(MP, (e - .035, 1.45, 1.75), (-1, 0, 0))
        for zz in (1.3, 2.0):
            clamp(MP, (e, 1.45, zz), (0, 0, 1), .02)
        # bombilla colgada de la viga central
        cyl(MP, 'soot', (0, -.25, 2.78), (0, -.25, 2.36), .006, seg=6)
        lathe(MP, 'brass', [(.018, 2.36), (.026, 2.34), (.026, 2.27), (.02, 2.25)], (0, -.25, 0), (0, 0, 1), 14)
        sph(MP, 'filament', (0, -.25, 2.2), .042, sz=1.25, seg=12, rings=8)
        bulb = (0, -.25)
    else:
        e = R.hy - .06
        copper_run(MP, [(-R.hx + .06, e, 2.45), (R.hx - .06, e, 2.45)])
        copper_run(MP, [(-1.5, e, 2.45), (-1.5, e, .12), (-1.5, e - .2, .12)], r=.02)
        wheel(MP, 'iron', (-1.5, e - .05, 1.2), (0, -1, 0), .06)
        gauge(MP, (-1.5, e - .035, 1.7), (0, -1, 0))
        for zz in (1.35, 2.0):
            clamp(MP, (-1.5, e, zz), (0, 0, 1), .02)
        cyl(MP, 'soot', (.1, -.25, 2.78), (.1, -.25, 2.38), .006, seg=6)
        lathe(MP, 'brass', [(.018, 2.38), (.026, 2.36), (.026, 2.29), (.02, 2.27)], (.1, -.25, 0), (0, 0, 1), 14)
        sph(MP, 'filament', (.1, -.25, 2.22), .042, sz=1.25, seg=12, rings=8)
        bulb = (.1, -.25)
    for nm, MM, pre in (('shell', M, 'shell_'), ('pipes', MP, 'pipes_')):
        for o in grab_new(lambda MM=MM: G['build'](MM)):
            o.name = pre + o.name
    ceil = grab_new(lambda: G['build'](MC))
    for o in ceil:
        o.name = 'ceil_' + o.name
    # --- muebles
    lights_extra = []
    if name == 'study_room':
        pieces['desk_pedestal_oak'] = place_desk('desk_pedestal_oak', (0, R.hy - .383 - .045, 0), 0)
        pieces['bookcase_pipes'], _ = place_piece('bookcase_pipes', 3, (-R.hx + .2 + .05, .95, 0), 90)
        pieces['armchair_wing'], _ = place_piece('armchair_wing', 1, (-1.55, -.55, 0), 100)
        pieces['floor_lamp_gas'], c8 = place_piece('floor_lamp_gas', 8, (-2.0, -1.55, 0), 180)
        pieces['wall_clock_gears'], _ = place_piece('wall_clock_gears', 6, (R.hx - .047, .3, 0), -90)
        cam1 = ((2.3, -1.05, 1.6), (-1.3, 1.5, 1.1))
        cam2 = ((-1.6, .5, 1.6), (1.9, -.9, 1.3))
        exp = .55
        ev = dict(bulb=300, fill=110, moon=1000)
    else:
        pieces['bed_brass_heater'], _ = place_piece('bed_brass_heater', 4, (0, R.hy - 1.041 - .055, 0), 0)
        pieces['trunk_campaign'], _ = place_piece('trunk_campaign', 7, (-R.hx + .271 + .055, .5, 0), 90)
        pieces['wardrobe_wheel_lock'], _ = place_piece('wardrobe_wheel_lock', 9, (R.hx - .3 - .055, .9, 0), -90)
        pieces['sideboard_plate_warmer'], _ = place_piece('sideboard_plate_warmer', 5, (-.4, -R.hy + .26 + .055, 0), 180)
        cam1 = ((1.95, -1.1, 1.6), (-1.1, 1.0, 1.05))
        cam2 = ((-2.0, -.7, 1.6), (2.0, -.3, 1.1))
        exp = .55
        ev = dict(bulb=260, fill=100, moon=900)
    bpy.context.view_layer.update()
    # luz de la lampara de gas (estudio)
    if name == 'study_room':
        mat = pieces['floor_lamp_gas'].matrix_world
        mk_light('POINT', 'gas_lamp_light', mat @ Vector((0, 0, 1.30)), 120, 'FFC27A', size=.03, hide=False)
    # luz del pasillo tras la puerta
    dr = [o for o in openings if o['kind'] == 'door'][0]
    mk_light('POINT', 'corridor_glow', R.P(dr['wall'], dr['u'], 1.3, 2.0), 22, 'FFB070', size=.1, hide=False)
    win = [o for o in openings if o['kind'] == 'window'][0]
    common_lights(R, bulb, ev['bulb'], win, ev['fill'], ev['moon'], name)
    world(amb=.22, fog=.007)
    set_render(exp)
    rep = checks(R, pieces, name)
    return R, pieces, rep, cam1, cam2, ceil, openings


def export_glb(name, pieces):
    # materiales planos de sustitucion (los procedurales de Cycles no viajan en glTF)
    FLAT = dict(oak=('4A3A2C', .55, 0), walnut=('3B2A1F', .5, 0), mahog=('36201A', .45, 0), burnt=('1B1511', .75, 0),
                brass=('8A7440', .4, 1), copper=('7A5240', .38, 1), patina=('4F6B5C', .6, .5), iron=('34373C', .5, 1),
                rust=('5E3A22', .85, .3), leather=('45211A', .45, 0), leatherb=('231C16', .4, 0), cloth=('3E4650', .95, 0),
                blanket=('3A1C19', .95, 0), bone=('B5AC9A', .45, 0), soot=('17181B', .9, 0), stone=('55555A', .9, .0),
                paper=('2F2E27', .93, 0), plaster=('2A2723', .95, 0), stain=('1B130D', .25, 0), mirror=('A7ADAF', .1, 1),
                sp_oak=('4A3A2C', .55, 0), sp_mahogany=('36201A', .45, 0), sp_brass=('8A7440', .4, 1),
                sp_copper=('7A5240', .38, 1), sp_leather=('45211A', .45, 0), sp_enamel=('6E6A5C', .4, 0))
    cache = {}
    for ob in list(bpy.data.objects):
        if ob.type != 'MESH' or ob.name not in bpy.context.view_layer.objects:
            continue
        if ob.name.startswith('shell_sky') or ob.name.startswith('shell_soot') and False:
            pass
        for i, sl in enumerate(ob.material_slots):
            m = sl.material
            if m is None:
                continue
            base = m.name.split('.')[0]
            if base in ('glass', 'filament', 'gas', 'sky'):
                key = base
            else:
                key = base
            if key not in cache:
                nm = bpy.data.materials.new('flat_' + key)
                nm.use_nodes = True
                b = [n for n in nm.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'][0]
                if key in FLAT:
                    c, r, mt = FLAT[key]
                    b.inputs['Base Color'].default_value = hexc(c)
                    b.inputs['Roughness'].default_value = r
                    b.inputs['Metallic'].default_value = mt
                elif key == 'glass':
                    b.inputs['Base Color'].default_value = hexc('C9D4CE')
                    b.inputs['Alpha'].default_value = .18
                    b.inputs['Roughness'].default_value = .05
                    nm.blend_method = 'BLEND' if hasattr(nm, 'blend_method') else None
                elif key in ('filament', 'gas'):
                    b.inputs['Base Color'].default_value = hexc('FFC27A')
                    b.inputs['Emission Color'].default_value = hexc('FFB060')
                    b.inputs['Emission Strength'].default_value = 8.0
                else:
                    b.inputs['Base Color'].default_value = hexc('3A3A3A')
                    b.inputs['Roughness'].default_value = .7
                cache[key] = nm
            ob.material_slots[i].link = 'DATA'
            ob.data.materials[i] = cache[key]
    bpy.ops.object.select_all(action='DESELECT')
    for ob in bpy.data.objects:
        if ob.name not in bpy.context.view_layer.objects:
            continue
        skip = ob.name.startswith('shell_sky') or ob.type in ('LIGHT', 'CAMERA')
        if not skip:
            ob.select_set(True)
    sky = [o for o in bpy.data.objects if o.name.startswith('shell_sky')]
    for o in sky:
        o.select_set(False)
    path = os.path.join(OUTB, name + '.glb')
    bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', use_selection=True, export_apply=True, export_yup=True,
                              export_lights=False, export_cameras=False)
    print('GLB', path, os.path.getsize(path))


def render_all(name, R, ceil, cam1, cam2):
    sc = bpy.context.scene
    os.makedirs(PREV, exist_ok=True)
    c1 = mk_cam('cam_eye', cam1[0], cam1[1], lens=20)
    c2 = mk_cam('cam_eye2', cam2[0], cam2[1], lens=20)
    c3 = mk_cam('cam_plan', (0, 0, 9), (0, 0, 0), ortho=6.6)
    outs = []
    for cam, fn in ((c1, name + '_v1_eye.png'), (c2, name + '_v2.png'), (c3, name + '_v3_plan.png')):
        if cam is c3:
            for o in ceil:
                o.hide_render = True
        sc.camera = cam
        sc.render.filepath = os.path.join(PREV, ('t_' if FAST else '') + fn)
        t0 = time.time()
        bpy.ops.render.render(write_still=True)
        print('RENDER', sc.render.filepath, round(time.time() - t0, 1), 's')
        outs.append(sc.render.filepath)
    for o in ceil:
        o.hide_render = False
    return outs


def main():
    global FAST
    a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else ['both']
    FAST = 'fast' in a
    which = [x for x in a if x in ('study', 'bedroom', 'both')] or ['both']
    names = ['study_room', 'bedroom_room'] if which[0] == 'both' else [which[0] + '_room']
    os.makedirs(OUTB, exist_ok=True)
    for name in names:
        t0 = time.time()
        R, pieces, rep, cam1, cam2, ceil, openings = build_room(name)
        if not FAST:
            bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUTB, name + '.blend'))
        if 'norender' not in a:
            render_all(name, R, ceil, cam1, cam2)
        if not FAST and 'nolgb' not in a:
            export_glb(name, pieces)
        print('HAB', name, round(time.time() - t0, 1), 's')


main()
