# T-625.3 - 10 propuestas de mobiliario steampunk (BLOCKOUTS de concepto, no produccion final).
# Paco, artista 3D, 2026-12-22. Reentrante: cada pieza parte de read_factory_settings(use_empty).
# Uso: blender.exe -b --python t625_3_propuestas.py -- <ids|all> [fast]
import bpy, bmesh, sys, os, math, random, time
from math import pi, sin, cos, tan, radians
from mathutils import Vector, Matrix
from bpy_extras.object_utils import world_to_camera_view

OUT = r".\art\concepts\mobiliario_steampunk"
PROPS = {}
MATC = {}
FAST = False


def hexc(h):
    h = h.lstrip('#')
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    lin = [(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4) for x in c]
    return (lin[0], lin[1], lin[2], 1.0)


def prop(n, name):
    def d(f):
        PROPS[n] = (name, f)
        return f
    return d


# ----------------------------------------------------------------------------- materiales
SPEC = {
    'oak': dict(c1='2A2017', c2='5E4A35', rough=.5, wear='8A7458', ns=16, bump=.35, dirt=.6),
    'walnut': dict(c1='1C130E', c2='47301F', rough=.45, wear='7A6248', ns=18, bump=.3, dirt=.6),
    'mahog': dict(c1='2A100C', c2='56261A', rough=.42, wear='84583F', ns=18, bump=.3, dirt=.6),
    'burnt': dict(c1='0F0C0A', c2='3A2D22', rough=.7, wear='6B5640', ns=14, bump=.5, dirt=.9),
    'brass': dict(c1='5E4F2E', c2='9A8452', rough=.36, metal=1., wear='C9B070', ns=30, bump=.12, dirt=.6),
    'copper': dict(c1='5A3C2B', c2='8C5E48', rough=.33, metal=1., wear='B87A60', ns=26, bump=.12, dirt=.6),
    'patina': dict(c1='33503F', c2='5A7B6C', rough=.6, metal=.5, wear='A8705A', ns=30, bump=.3, dirt=.5),
    'iron': dict(c1='24262A', c2='44474D', rough=.5, metal=1., wear='A0A3A8', ns=24, bump=.2, dirt=.7),
    'rust': dict(c1='452616', c2='7A4524', rough=.85, metal=.3, wear='A0612F', ns=22, bump=.5, dirt=.5),
    'leather': dict(c1='33140F', c2='5C2B21', rough=.42, wear='86554A', ns=70, bump=.55, dirt=.5),
    'leatherb': dict(c1='15110E', c2='33281F', rough=.38, wear='5E4A3A', ns=70, bump=.5, dirt=.5),
    'cloth': dict(c1='2E343C', c2='4F5A66', rough=.95, ns=140, bump=.45, dirt=.5),
    'blanket': dict(c1='2A1210', c2='4A2420', rough=.95, ns=140, bump=.45, dirt=.4),
    'bone': dict(c1='9C9382', c2='CFC5B2', rough=.45, wear='E8DFCC', ns=22, bump=.1, dirt=.4),
    'soot': dict(c1='0E0F11', c2='25262A', rough=.9, ns=20, bump=.2, dirt=0.),
    'stone': dict(c1='3A3A3C', c2='66666A', rough=.9, ns=60, bump=.5, dirt=.3),
}


def std_mat(name, c1, c2, rough=.5, metal=0., sc=(1, 1, 1), ns=14., wear=None, wearamt=1., bump=.3, dirt=.5):
    c1, c2 = hexc(c1), hexc(c2)
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    t = m.node_tree
    N, L = t.nodes, t.links
    N.clear()

    def nd(tp, **k):
        n = N.new(tp)
        for a, v in k.items():
            setattr(n, a, v)
        return n

    def lk(a, b):
        L.new(a, b)

    def mixn(a, b, fac, bt='MIX'):
        n = nd('ShaderNodeMix', data_type='RGBA', blend_type=bt)
        if isinstance(fac, (int, float)):
            n.inputs[0].default_value = fac
        else:
            lk(fac, n.inputs[0])
        for i, v in ((6, a), (7, b)):
            if isinstance(v, tuple):
                n.inputs[i].default_value = v
            else:
                lk(v, n.inputs[i])
        return n.outputs[2]

    def mth(op, a, b=None):
        n = nd('ShaderNodeMath', operation=op)
        for i, v in ((0, a), (1, b)):
            if v is None:
                continue
            if isinstance(v, (int, float)):
                n.inputs[i].default_value = v
            else:
                lk(v, n.inputs[i])
        return n.outputs[0]

    out = nd('ShaderNodeOutputMaterial')
    bs = nd('ShaderNodeBsdfPrincipled')
    tc = nd('ShaderNodeTexCoord')
    mp = nd('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = sc
    lk(tc.outputs['Object'], mp.inputs['Vector'])
    n1 = nd('ShaderNodeTexNoise')
    n1.inputs['Scale'].default_value = ns
    n1.inputs['Detail'].default_value = 8
    n1.inputs['Roughness'].default_value = .65
    lk(mp.outputs[0], n1.inputs['Vector'])
    n2 = nd('ShaderNodeTexNoise')
    n2.inputs['Scale'].default_value = 3.0
    n2.inputs['Detail'].default_value = 4
    lk(tc.outputs['Object'], n2.inputs['Vector'])
    r1 = nd('ShaderNodeValToRGB')
    e = r1.color_ramp.elements
    e[0].position = .25
    e[0].color = c1
    e[1].position = .75
    e[1].color = c2
    lk(n1.outputs['Fac'], r1.inputs['Fac'])
    # tono de gran escala
    f = mth('ADD', mth('MULTIPLY', n2.outputs['Fac'], 1.1), .3)
    cc = nd('ShaderNodeCombineColor')
    for ch in ('Red', 'Green', 'Blue'):
        lk(f, cc.inputs[ch])
    col = mixn(r1.outputs[0], cc.outputs[0], 1.0, 'MULTIPLY')
    # desgaste de cantos con el nodo Bevel
    bv = nd('ShaderNodeBevel')
    bv.samples = 2
    bv.inputs['Radius'].default_value = .004
    gm = nd('ShaderNodeNewGeometry')
    dt = nd('ShaderNodeVectorMath', operation='DOT_PRODUCT')
    lk(bv.outputs['Normal'], dt.inputs[0])
    lk(gm.outputs['Normal'], dt.inputs[1])
    mr = nd('ShaderNodeMapRange')
    mr.inputs['From Min'].default_value = .975
    mr.inputs['From Max'].default_value = .998
    mr.inputs['To Min'].default_value = 1.0
    mr.inputs['To Max'].default_value = 0.0
    lk(dt.outputs['Value'], mr.inputs['Value'])
    edge = mth('MULTIPLY', mr.outputs['Result'], mth('MULTIPLY', n1.outputs['Fac'], 2.0))
    wc = hexc(wear) if wear else tuple(min(1, x * 2.2 + .02) for x in c2[:3]) + (1.0,)
    col = mixn(col, wc, mth('MULTIPLY', edge, wearamt))
    # mugre acumulada abajo
    sp = nd('ShaderNodeSeparateXYZ')
    lk(tc.outputs['Object'], sp.inputs[0])
    m2 = nd('ShaderNodeMapRange')
    m2.inputs['From Min'].default_value = 0.0
    m2.inputs['From Max'].default_value = .32
    m2.inputs['To Min'].default_value = 1.0
    m2.inputs['To Max'].default_value = 0.0
    lk(sp.outputs['Z'], m2.inputs['Value'])
    dfac = mth('MULTIPLY', mth('MULTIPLY', m2.outputs['Result'], dirt * .8), mth('ADD', n2.outputs['Fac'], .2))
    col = mixn(col, hexc('141416'), dfac)
    lk(col, bs.inputs['Base Color'])
    bs.inputs['Metallic'].default_value = metal
    rr = mth('SUBTRACT', mth('ADD', mth('MULTIPLY', n1.outputs['Fac'], .3), rough - .12), mth('MULTIPLY', edge, .2))
    lk(rr, bs.inputs['Roughness'])
    bp = nd('ShaderNodeBump')
    bp.inputs['Strength'].default_value = bump
    bp.inputs['Distance'].default_value = .002
    lk(n1.outputs['Fac'], bp.inputs['Height'])
    lk(bv.outputs['Normal'], bp.inputs['Normal'])
    lk(bp.outputs['Normal'], bs.inputs['Normal'])
    lk(bs.outputs[0], out.inputs['Surface'])
    return m


def _basic(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    m.node_tree.nodes.clear()
    return m, m.node_tree.nodes, m.node_tree.links


def mat_glass(key):
    m, N, L = _basic(key)
    o = N.new('ShaderNodeOutputMaterial')
    g = N.new('ShaderNodeBsdfGlass')
    g.inputs['IOR'].default_value = 1.45
    g.inputs['Roughness'].default_value = .05
    g.inputs['Color'].default_value = hexc('C9D4CE')
    tr = N.new('ShaderNodeBsdfTransparent')
    lp = N.new('ShaderNodeLightPath')
    mx = N.new('ShaderNodeMixShader')
    L.new(lp.outputs['Is Shadow Ray'], mx.inputs[0])
    L.new(g.outputs[0], mx.inputs[1])
    L.new(tr.outputs[0], mx.inputs[2])
    L.new(mx.outputs[0], o.inputs['Surface'])
    return m


def mat_emit(key, col, strength):
    m, N, L = _basic(key)
    o = N.new('ShaderNodeOutputMaterial')
    e = N.new('ShaderNodeEmission')
    e.inputs['Color'].default_value = hexc(col)
    e.inputs['Strength'].default_value = strength
    L.new(e.outputs[0], o.inputs['Surface'])
    return m


def mat_flat(key, col, rough, metal=0.):
    m, N, L = _basic(key)
    o = N.new('ShaderNodeOutputMaterial')
    b = N.new('ShaderNodeBsdfPrincipled')
    b.inputs['Base Color'].default_value = hexc(col)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    L.new(b.outputs[0], o.inputs['Surface'])
    return m


def mat_mirror(key):
    m, N, L = _basic(key)
    o = N.new('ShaderNodeOutputMaterial')
    b = N.new('ShaderNodeBsdfPrincipled')
    b.inputs['Metallic'].default_value = 1.0
    b.inputs['Roughness'].default_value = .06
    tc = N.new('ShaderNodeTexCoord')
    nz = N.new('ShaderNodeTexNoise')
    nz.inputs['Scale'].default_value = 38
    nz.inputs['Detail'].default_value = 6
    L.new(tc.outputs['Object'], nz.inputs['Vector'])
    rp = N.new('ShaderNodeValToRGB')
    rp.color_ramp.elements[0].position = .52
    rp.color_ramp.elements[0].color = hexc('1B1D1F')
    rp.color_ramp.elements[1].position = .58
    rp.color_ramp.elements[1].color = hexc('A7ADAF')
    L.new(nz.outputs['Fac'], rp.inputs['Fac'])
    L.new(rp.outputs[0], b.inputs['Base Color'])
    L.new(b.outputs[0], o.inputs['Surface'])
    return m


def mat_floor(key):
    m, N, L = _basic(key)
    o = N.new('ShaderNodeOutputMaterial')
    b = N.new('ShaderNodeBsdfPrincipled')
    b.inputs['Roughness'].default_value = .5
    tc = N.new('ShaderNodeTexCoord')
    br = N.new('ShaderNodeTexBrick')
    br.offset = .5
    br.inputs['Color1'].default_value = hexc('26201A')
    br.inputs['Color2'].default_value = hexc('1A150F')
    br.inputs['Mortar'].default_value = hexc('050403')
    br.inputs['Scale'].default_value = 1.0
    br.inputs['Mortar Size'].default_value = .02
    br.inputs['Brick Width'].default_value = 1.7
    br.inputs['Row Height'].default_value = .16
    L.new(tc.outputs['Object'], br.inputs['Vector'])
    L.new(br.outputs['Color'], b.inputs['Base Color'])
    bp = N.new('ShaderNodeBump')
    bp.inputs['Strength'].default_value = .5
    bp.inputs['Distance'].default_value = .004
    L.new(br.outputs['Fac'], bp.inputs['Height'])
    L.new(bp.outputs[0], b.inputs['Normal'])
    L.new(b.outputs[0], o.inputs['Surface'])
    return m


def mat_wall(key):
    m, N, L = _basic(key)
    o = N.new('ShaderNodeOutputMaterial')
    b = N.new('ShaderNodeBsdfPrincipled')
    b.inputs['Roughness'].default_value = .9
    tc = N.new('ShaderNodeTexCoord')
    wv = N.new('ShaderNodeTexWave')
    wv.bands_direction = 'X'
    wv.inputs['Scale'].default_value = 13
    wv.inputs['Distortion'].default_value = 1.5
    wv.inputs['Detail'].default_value = 2
    L.new(tc.outputs['Object'], wv.inputs['Vector'])
    rp = N.new('ShaderNodeValToRGB')
    rp.color_ramp.elements[0].color = hexc('0D0A08')
    rp.color_ramp.elements[1].color = hexc('1A130F')
    L.new(wv.outputs['Fac'], rp.inputs['Fac'])
    L.new(rp.outputs[0], b.inputs['Base Color'])
    L.new(b.outputs[0], o.inputs['Surface'])
    return m


SPECIAL = {
    'glass': lambda k: mat_glass(k),
    'filament': lambda k: mat_emit(k, 'FF9A45', 14.0),
    'gas': lambda k: mat_emit(k, 'FFC27A', 16.0),
    'mirror': mat_mirror,
    'floor': mat_floor,
    'wall': mat_wall,
    'stain': lambda k: mat_flat(k, '1B130D', .22),
}


def getmat(key):
    if key in MATC:
        return MATC[key]
    base, _, ax = key.partition('.')
    if base in SPECIAL:
        m = SPECIAL[base](key)
    else:
        s = dict(SPEC[base])
        if ax:
            s['sc'] = {'x': (.07, 1, 1), 'y': (1, .07, 1), 'z': (1, 1, .07)}[ax]
        m = std_mat(key, **s)
    MATC[key] = m
    return m


# ----------------------------------------------------------------------------- geometria (bmesh, coordenadas de mundo)
class Mesh(dict):
    def __missing__(self, k):
        v = bmesh.new()
        self[k] = v
        return v


def boxm(M, k, c, s, R=None, bev=.004):
    bm = M[k]
    vs = bmesh.ops.create_cube(bm, size=1.0)['verts']
    mat = Matrix.Translation(Vector(c)) @ (R.to_4x4() if R is not None else Matrix.Identity(4)) @ Matrix.Diagonal((s[0], s[1], s[2], 1))
    bmesh.ops.transform(bm, matrix=mat, verts=vs)
    mn = min(s)
    b = min(bev, mn * .3)
    if b > 5e-4:
        es = list({e for v in vs for e in v.link_edges})
        bmesh.ops.bevel(bm, geom=es, offset=b, segments=2, affect='EDGES', profile=.5)


def bx(M, k, x0, x1, y0, y1, z0, z1, bev=.004, R=None):
    boxm(M, k, ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), (abs(x1 - x0), abs(y1 - y0), abs(z1 - z0)), R, bev)


def lathe(M, k, prof, c, axis=(0, 0, 1), seg=24, closed=False):
    bm = M[k]
    c = Vector(c)
    R = Vector((0, 0, 1)).rotation_difference(Vector(axis).normalized()).to_matrix()
    rows = []
    for (r, h) in prof:
        if r < 1e-6:
            rows.append([bm.verts.new(c + R @ Vector((0, 0, h)))])
        else:
            rows.append([bm.verts.new(c + R @ Vector((r * cos(2 * pi * i / seg), r * sin(2 * pi * i / seg), h))) for i in range(seg)])
    n = len(rows)
    for q in range(n if closed else n - 1):
        A, B = rows[q], rows[(q + 1) % n]
        for i in range(seg):
            j = (i + 1) % seg
            if len(A) == 1 and len(B) == 1:
                continue
            if len(A) == 1:
                bm.faces.new((A[0], B[j], B[i]))
            elif len(B) == 1:
                bm.faces.new((A[i], A[j], B[0]))
            else:
                bm.faces.new((A[i], A[j], B[j], B[i]))


def cyl(M, k, a, b, r, r2=None, seg=20, cap=True):
    a, b = Vector(a), Vector(b)
    L = (b - a).length
    r2 = r if r2 is None else r2
    prof = ([(0, 0)] if cap else []) + [(r, 0), (r2, L)] + ([(0, L)] if cap else [])
    lathe(M, k, prof, a, b - a, seg)


def sph(M, k, c, r, sz=1.0, axis=(0, 0, 1), seg=14, rings=8):
    prof = [(r * sin(pi * i / rings), -r * sz * cos(pi * i / rings)) for i in range(rings + 1)]
    lathe(M, k, prof, c, axis, seg)


def torus(M, k, c, axis, R, rho, seg=28, rseg=8):
    prof = [(R + rho * cos(2 * pi * i / rseg), rho * sin(2 * pi * i / rseg)) for i in range(rseg)]
    lathe(M, k, prof, c, axis, seg, closed=True)


def knob(M, k, c, axis, r):
    lathe(M, k, [(0, 0), (.35 * r, 0), (.3 * r, .4 * r), (r, .9 * r), (.9 * r, 1.3 * r), (0, 1.5 * r)], c, axis, 16)


def frame(axis):
    return Vector((0, 0, 1)).rotation_difference(Vector(axis).normalized()).to_matrix()


def gear(M, k, c, axis, ro, n, th, rh=None, rr=None, spokes=4):
    bm = M[k]
    c = Vector(c)
    R = frame(axis)
    rr = rr or ro * .82
    rh = ro * .3 if rh is None else rh
    pts = []
    for t in range(n):
        for f, rad in ((0, rr), (.2, ro), (.5, ro), (.7, rr)):
            pts.append((2 * pi * (t + f) / n, rad))

    def ring(fn, z):
        return [bm.verts.new(c + R @ Vector((fn(r) * cos(a), fn(r) * sin(a), z))) for a, r in pts]
    O1, O0 = ring(lambda r: r, th / 2), ring(lambda r: r, -th / 2)
    I1, I0 = ring(lambda r: rh, th / 2), ring(lambda r: rh, -th / 2)
    N = len(pts)
    for i in range(N):
        j = (i + 1) % N
        bm.faces.new((O1[i], O1[j], I1[j], I1[i]))
        bm.faces.new((O0[j], O0[i], I0[i], I0[j]))
        bm.faces.new((O0[i], O0[j], O1[j], O1[i]))
        bm.faces.new((I0[j], I0[i], I1[i], I1[j]))
    ax = Vector(axis).normalized()
    cyl(M, k, c - ax * th * .7, c + ax * th * .7, rh * .6, seg=14)
    for s in range(spokes):
        Rg = R @ Matrix.Rotation(2 * pi * s / spokes, 3, 'Z')
        boxm(M, k, c + Rg @ Vector(((rr + rh) / 2, 0, 0)), (rr - rh + .004, ro * .09, th * .55), Rg, bev=0)


def pipe(M, k, pts, r):
    pts = [Vector(p) for p in pts]
    for a, b in zip(pts[:-1], pts[1:]):
        cyl(M, k, a, b, r, seg=14)
    for p in pts[1:-1]:
        sph(M, k, p, r * 1.0, seg=14, rings=6)


def clamp(M, p, axis, r, k='iron'):
    lathe(M, k, [(r * .98, -.007), (r * 1.4, -.007), (r * 1.4, .007), (r * .98, .007)], p, axis, 16, closed=True)


def gauge(M, c, n, r=.0315):
    c = Vector(c)
    n = Vector(n).normalized()
    R = frame(n)
    d = r * .45
    lathe(M, 'brass', [(r * .86, 0), (r, 0), (r, d), (r * .86, d)], c, n, 28, closed=True)
    cyl(M, 'bone', c + n * d * .3, c + n * d * .45, r * .87, seg=28)
    cyl(M, 'glass', c + n * d * .85, c + n * d * .93, r * .87, seg=28)
    for i in range(9):
        a = radians(225 - i * 33.75)
        Rg = R @ Matrix.Rotation(a, 3, 'Z')
        boxm(M, 'soot', c + n * d * .47 + Rg @ Vector((r * .72, 0, 0)), (r * .14, r * .03, .0015), Rg, bev=0)
    an = radians(225 - .62 * 270)
    Rg = R @ Matrix.Rotation(an, 3, 'Z')
    boxm(M, 'soot', c + n * d * .55 + Rg @ Vector((r * .3, 0, 0)), (r * .66, r * .045, .0015), Rg, bev=0)
    cyl(M, 'brass', c + n * d * .5, c + n * d * .62, r * .09, seg=10)


def wheel(M, k, c, axis, r, spokes=5):
    c = Vector(c)
    R = frame(axis)
    ax = Vector(axis).normalized()
    torus(M, k, c, axis, r, r * .09, seg=24, rseg=6)
    cyl(M, k, c - ax * r * .12, c + ax * r * .17, r * .2, seg=12)
    for s in range(spokes):
        Rg = R @ Matrix.Rotation(2 * pi * s / spokes + .3, 3, 'Z')
        boxm(M, k, c + Rg @ Vector((r * .55, 0, 0)), (r * .8, r * .09, r * .09), Rg, bev=0)


def rivets(M, k, p0, p1, n, nrm, r=.004):
    p0, p1, nv = Vector(p0), Vector(p1), Vector(nrm)
    for i in range(n):
        p = p0 + (p1 - p0) * (i / max(1, n - 1))
        lathe(M, k, [(0, 0), (r, 0), (r * .92, r * .45), (r * .5, r * .85), (0, r)], p, nv, 10)


def build(M):
    lo = Vector((1e9, 1e9, 1e9))
    hi = Vector((-1e9, -1e9, -1e9))
    for k in list(M.keys()):
        bm = M[k]
        bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-5)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
        for f in bm.faces:
            f.smooth = True
        for e in bm.edges:
            if len(e.link_faces) == 2:
                try:
                    e.smooth = e.calc_face_angle() < radians(40)
                except ValueError:
                    pass
        for v in bm.verts:
            for i in range(3):
                lo[i] = min(lo[i], v.co[i])
                hi[i] = max(hi[i], v.co[i])
        me = bpy.data.meshes.new(k)
        bm.to_mesh(me)
        bm.free()
        ob = bpy.data.objects.new(k, me)
        bpy.context.scene.collection.objects.link(ob)
        me.materials.append(getmat(k))
    return lo, hi


# ----------------------------------------------------------------------------- escena, luz, camara y render
def setup_gpu(sc):
    sc.cycles.device = 'CPU'
    try:
        bpy.ops.preferences.addon_enable(module='cycles')
    except Exception:
        pass
    try:
        pr = bpy.context.preferences.addons['cycles'].preferences
        for t in ('OPTIX', 'CUDA'):
            try:
                pr.compute_device_type = t
                pr.get_devices()
                ok = False
                for d in pr.devices:
                    d.use = d.type != 'CPU'
                    ok = ok or d.use
                if ok:
                    sc.cycles.device = 'GPU'
                    print('GPU', t)
                    return
            except Exception as ex:
                print('gpu', t, ex)
    except Exception as ex:
        print('GPU no disponible', ex)


def finish(M, ctx, path):
    sc = bpy.context.scene
    lo, hi = build(M)
    ctr = (lo + hi) / 2
    MF = Mesh()
    bx(MF, 'floor', -7, 7, -7, 7, -.2, 0, bev=0)
    w = ctx.get('wall')
    if w is not None:
        bx(MF, 'wall', -7, 7, w, w + .2, -.2, 4.5, bev=0)
    build(MF)
    # mundo oscuro con niebla ligera
    wd = bpy.data.worlds.new('W')
    sc.world = wd
    wd.use_nodes = True
    nt = wd.node_tree
    bg = nt.nodes['Background']
    bg.inputs['Color'].default_value = hexc('10131A')
    bg.inputs['Strength'].default_value = ctx.get('amb', .6)
    pv = nt.nodes.new('ShaderNodeVolumePrincipled')
    pv.inputs['Density'].default_value = ctx.get('fog', .012)
    pv.inputs['Color'].default_value = hexc('9A9690')
    pv.inputs['Anisotropy'].default_value = .45
    nt.links.new(pv.outputs[0], nt.nodes['World Output'].inputs['Volume'])
    # camara
    cam = bpy.data.cameras.new('cam')
    cam.lens = 60
    co = bpy.data.objects.new('cam', cam)
    sc.collection.objects.link(co)
    sc.camera = co
    az, el = radians(ctx.get('az', 32)), radians(ctx.get('el', 13))
    tgt = ctr + Vector((0, 0, ctx.get('dz', 0.)))
    dv = Vector((sin(az) * cos(el), -cos(az) * cos(el), sin(el)))
    dh = Vector((sin(az), -cos(az), 0))
    rv = Vector((cos(az), sin(az), 0))
    corners = [Vector((x, y, z)) for x in (lo.x, hi.x) for y in (lo.y, hi.y) for z in (lo.z, hi.z)]
    sc.render.resolution_x, sc.render.resolution_y = (640, 480) if FAST else (1280, 960)
    sc.render.resolution_percentage = 100

    def place(dist):
        co.location = tgt + dv * dist
        co.rotation_euler = (tgt - co.location).to_track_quat('-Z', 'Y').to_euler()
        bpy.context.view_layer.update()

    def fits(mg):
        for p in corners:
            q = world_to_camera_view(sc, co, p)
            if not (mg < q.x < 1 - mg and mg < q.y < 1 - mg):
                return False
        return True
    dist = .8
    place(dist)
    while not fits(ctx.get('pad', .06)) and dist < 40:
        dist *= 1.03
        place(dist)
    dist *= ctx.get('zoom', 1.0)
    place(dist)
    cam.dof.use_dof = True
    cam.dof.focus_distance = dist
    cam.dof.aperture_fstop = ctx.get('fstop', 7.0)

    def light(kind, name, loc, energy, col, size, target):
        ld = bpy.data.lights.new(name, kind)
        ld.energy = energy
        ld.color = hexc(col)[:3]
        if kind in ('POINT', 'SPOT'):
            ld.shadow_soft_size = size
        if kind == 'SPOT':
            ld.spot_size = radians(75)
            ld.spot_blend = .9
        elif kind == 'AREA':
            ld.shape = 'SQUARE'
            ld.size = size
        o = bpy.data.objects.new(name, ld)
        sc.collection.objects.link(o)
        o.location = loc
        if kind in ('AREA', 'SPOT'):
            o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    kp = ctx.get('key_pos', (-.7, .55, .45))
    kl = tgt + rv * kp[0] * dist + dh * kp[1] * dist + Vector((0, 0, kp[2] * dist))
    dk = (kl - tgt).length
    if ctx.get('key', 1.0) > 0:
        light('SPOT', 'key', kl, ctx.get('key', 1.0) * 90 * dk * dk, ctx.get('keycol', 'FFC48C'), .12, tgt)
    rl = tgt + rv * .8 * dist - dh * .5 * dist + Vector((0, 0, .4 * dist))
    dr = (rl - tgt).length
    light('AREA', 'rim', rl, ctx.get('rim', 1.0) * 2.5 * dr * dr, '7E9CC8', 1.5, tgt)
    fl = tgt + dh * .9 * dist - rv * .9 * dist + Vector((0, 0, .45 * dist))
    dfl = (fl - tgt).length
    light('AREA', 'fill', fl, ctx.get('fill', 1.0) * 2.0 * dfl * dfl, 'A8BCD8', 2.5, tgt)
    for L in ctx.get('lights', []):
        light(L.get('kind', 'POINT'), 'x', L['loc'], L['energy'], L.get('col', 'FFC27A'), L.get('size', .03), L.get('target', tgt))
    # render
    sc.render.engine = 'CYCLES'
    setup_gpu(sc)
    cy = sc.cycles
    cy.samples = 24 if FAST else 150
    cy.use_adaptive_sampling = True
    cy.adaptive_threshold = .03
    cy.use_denoising = True
    try:
        cy.denoiser = 'OPENIMAGEDENOISE'
    except Exception:
        pass
    cy.max_bounces = 6
    cy.volume_bounces = 1
    cy.caustics_reflective = False
    cy.caustics_refractive = False
    cy.sample_clamp_indirect = 3.0
    vs = sc.view_settings
    try:
        vs.view_transform = 'AgX'
    except Exception:
        pass
    for it in vs.bl_rna.properties['look'].enum_items:
        if 'High Contrast' in it.identifier and 'Very' not in it.identifier:
            vs.look = it.identifier
            break
    vs.exposure = ctx.get('exp', 0.0)
    sc.render.filepath = path
    sc.render.image_settings.file_format = 'PNG'
    bpy.ops.render.render(write_still=True)
    print('RENDER OK', path)


# ----------------------------------------------------------------------------- piezas
@prop(1, 'armchair_wing')
def p1(M):
    # 0.82 x 0.88 x 1.12 ; caoba + cuero oxblood ; tuberia calefactora en el brazo derecho con manometro al frente
    for sx in (-1, 1):
        for (y, back) in ((-.36, False), (.37, True)):
            x = sx * .35
            if back:
                bx(M, 'mahog.z', x - .03, x + .03, y - .03, y + .03, 0, .2, bev=.006)
            else:
                lathe(M, 'mahog.z', [(.026, 0), (.03, .02), (.02, .06), (.034, .1), (.03, .15), (.034, .2)], (x, y, 0), (0, 0, 1), 16)
    bx(M, 'mahog.x', -.40, .40, -.42, -.38, .15, .23, bev=.006)
    bx(M, 'mahog.x', -.40, .40, .36, .40, .15, .23, bev=.006)
    bx(M, 'mahog.y', -.40, -.36, -.42, .40, .15, .23, bev=.006)
    bx(M, 'mahog.y', .36, .40, -.42, .40, .15, .23, bev=.006)
    # base de cuero, cojin
    bx(M, 'leather', -.41, .41, -.44, .42, .23, .37, bev=.025)
    bx(M, 'leather', -.33, .33, -.40, .30, .37, .445, bev=.03)
    # brazos con rollo
    for sx in (-1, 1):
        x0, x1 = sorted((sx * .33, sx * .41))
        bx(M, 'leather', x0, x1, -.42, .36, .37, .60, bev=.02)
        cyl(M, 'leather', (sx * .37, -.43, .645), (sx * .37, .36, .645), .062, seg=18)
        sph(M, 'leather', (sx * .37, -.43, .645), .062, seg=16, rings=8)
        # alas
        x0, x1 = sorted((sx * .335, sx * .41))
        bx(M, 'leather', x0, x1, .08, .42, .60, 1.03, bev=.03)
    # respaldo
    bx(M, 'leather', -.37, .37, .27, .42, .37, 1.08, bev=.04)
    cyl(M, 'leather', (-.37, .345, 1.05), (.37, .345, 1.05), .075, seg=18)
    # botones capitone
    for r, z in enumerate((.60, .74, .88)):
        for x in (-.22, 0, .22):
            xx = x + (.11 if r == 1 else 0)
            if abs(xx) < .34:
                sph(M, 'leatherb', (xx, .272, z), .012, seg=10, rings=6)
    # tachuelas de laton en el frente de la base (faltan dos)
    for i in range(15):
        if i in (4, 11):
            continue
        x = -.37 + .74 * i / 14
        rivets(M, 'brass', (x, -.443, .30), (x, -.443, .30), 1, (0, -1, 0), .0075)
    # tuberia de calefaccion (cobre, 22 mm) por fuera del brazo derecho
    X = .437
    pipe(M, 'copper', [(X, .7, .03), (X, .33, .03), (X, .33, .50), (X, -.40, .50)], .011)
    cyl(M, 'copper', (X, -.40, .50), (X, -.455, .50), .011, seg=14)
    for y in (.12, -.14):
        clamp(M, (X, y, .50), (0, 1, 0), .011)
        bx(M, 'iron', .40, X, y - .01, y + .01, .487, .513, bev=.002)
    clamp(M, (X, .6, .03), (0, 1, 0), .011)
    gauge(M, (X, -.455, .50), (0, -1, 0))
    # valvula de volante en la bajante
    sph(M, 'brass', (X, .33, .16), .02, seg=12, rings=6)
    cyl(M, 'brass', (X, .33, .16), (X + .07, .33, .16), .007, seg=10)
    wheel(M, 'iron', (X + .075, .33, .16), (1, 0, 0), .036)
    # desgaste: costura rota y mancha de agua bajo la valvula
    bx(M, 'stain', X - .05, X + .05, .27, .38, .001, .0035, bev=0)
    return dict(wall=.85, zoom=.88, az=33, el=11, dz=.05, pad=.03, key=.55, key_pos=(.5, .55, .5), rim=3.0, exp=0.3, amb=.9)


def books(M, x0, x1, zt, hmin, hmax, yb=.17, dep=(.17, .23)):
    x = x0
    while x < x1 - .03:
        w = random.uniform(.022, .05)
        h = random.uniform(hmin, hmax)
        d = random.uniform(*dep)
        r = random.random()
        if r < .1:
            x += random.uniform(.05, .12)
            continue
        k = random.choice(['leather', 'leatherb', 'cloth', 'blanket', 'leatherb', 'oak.z'])
        w = min(w, x1 - x)
        if r > .93:
            boxm(M, k, (x + w / 2 + .03, yb - d / 2, zt + h / 2 * .97), (w, d, h), Matrix.Rotation(.2, 3, 'Y'), bev=.003)
            x += w + h * .22
        else:
            bx(M, k, x, x + w, yb - d, yb, zt, zt + h, bev=.003)
            x += w + .002


@prop(2, 'table_dining_rack')
def p2(M):
    # 1.80 x 0.90 x 0.77 ; nogal ; extensible por cremallera y manivela
    bx(M, 'walnut.x', -.90, -.025, -.45, .45, .73, .77, bev=.006)
    bx(M, 'walnut.x', .025, .90, -.44, .46, .728, .768, bev=.006)
    bx(M, 'walnut.x', -.82, .82, -.40, -.37, .64, .73, bev=.004)
    bx(M, 'walnut.x', -.82, .82, .37, .40, .64, .73, bev=.004)
    bx(M, 'walnut.y', -.82, -.79, -.40, .40, .64, .73, bev=.004)
    bx(M, 'walnut.y', .79, .82, -.40, .40, .64, .73, bev=.004)
    for sx in (-1, 1):
        for sy in (-1, 1):
            lathe(M, 'walnut.z', [(.036, 0), (.04, .03), (.03, .08), (.05, .17), (.034, .26), (.034, .32), (.042, .36), (.032, .44),
                                  (.036, .56), (.046, .66), (.046, .73)], (sx * .82, sy * .37, 0), (0, 0, 1), 18)
    # cremallera de hierro bajo el hueco central y piñon de laton
    bx(M, 'iron', .02, .96, -.012, .012, .70, .728, bev=.002)
    for i in range(18):
        bx(M, 'iron', .06 + i * .05, .06 + i * .05 + .018, -.012, .012, .688, .70, bev=0)
    bx(M, 'iron', -.88, -.02, -.012, .012, .70, .728, bev=.002)
    gear(M, 'brass', (.80, 0, .672), (0, 1, 0), .042, 12, .02, spokes=4)
    cyl(M, 'iron', (.80, .08, .672), (.80, -.52, .672), .008, seg=10)
    bx(M, 'iron', .79, .81, -.535, -.505, .59, .675, bev=.002)
    cyl(M, 'walnut.y', (.80, -.535, .592), (.80, -.60, .592), .014, seg=12)
    sph(M, 'walnut.y', (.80, -.60, .592), .016, seg=10, rings=6)
    # fleje de hierro remachado en una pata rota
    for dz in (0,):
        lathe(M, 'iron', [(.036, .20), (.045, .20), (.045, .33), (.036, .33)], (.82, -.37, 0), (0, 0, 1), 18, closed=True)
    rivets(M, 'iron', (.82 + .045, -.37, .245), (.82 + .045, -.37, .295), 2, (1, 0, 0), .005)
    rivets(M, 'iron', (.82, -.37 - .045, .245), (.82, -.37 - .045, .295), 2, (0, -1, 0), .005)
    # cerco de vaso y quemadura sobre el tablero
    cyl(M, 'stain', (-.38, -.12, .7694), (-.38, -.12, .7716), .045, seg=20)
    cyl(M, 'walnut.x', (-.38, -.12, .7714), (-.38, -.12, .7718), .036, seg=20)
    cyl(M, 'soot', (-.55, .17, .7694), (-.55, .17, .7712), .06, seg=14)
    return dict(wall=1.1, az=38, el=18, pad=.04, key=.75, key_pos=(-.55, .5, .5), rim=3.0, exp=.3, amb=.9)


@prop(3, 'bookcase_pipes')
def p3(M):
    # 1.10 x 0.40 x 2.05 ; caoba ; tuberia de cobre con valvula y manometro de 100 mm en el frente de un estante
    bx(M, 'mahog.x', -.55, .55, -.19, .2, 0, .1, bev=.006)
    for sx in (-1, 1):
        x0, x1 = sorted((sx * .52, sx * .55))
        bx(M, 'mahog.z', x0, x1, -.2, .2, .1, 1.95, bev=.004)
    bx(M, 'walnut.z', -.55, .55, .18, .2, .1, 1.95, bev=0)
    bx(M, 'mahog.x', -.58, .58, -.22, .2, 1.95, 2.05, bev=.008)
    bx(M, 'mahog.x', -.565, .565, -.205, .2, 1.92, 1.95, bev=.004)
    bx(M, 'soot', -.52, .52, -.195, -.185, .1, .62, bev=0)
    for sx in (-1, 1):
        x0, x1 = sorted((sx * .50, sx * .02))
        bx(M, 'mahog.z', x0, x1, -.215, -.195, .12, .60, bev=.006)
        x0, x1 = sorted((sx * .45, sx * .07))
        bx(M, 'walnut.z', x0, x1, -.225, -.21, .17, .55, bev=.008)
        knob(M, 'brass', (sx * .04, -.225, .36), (0, -1, 0), .016)
    shelves = (.62, 1.0, 1.335, 1.7)
    for i, z in enumerate(shelves):
        R = Matrix.Rotation(.018, 3, 'Y') if i == 2 else None
        boxm(M, 'mahog.x', (0, -.005, z + .0125), (1.04, .37, .025), R, bev=.004)
    books(M, -.50, .50, .6325, .2, .33)
    books(M, -.50, .50, 1.0125, .2, .31)
    books(M, -.50, .50, 1.3475, .2, .31)
    books(M, -.50, .50, 1.7125, .15, .21)
    # tuberia: baja de la pared por fuera del lado derecho y recorre el frente del estante a z 1.335
    Z = 1.322
    pipe(M, 'copper', [(.62, .2, Z), (.62, -.205, Z), (-.30, -.205, Z)], .011)
    sph(M, 'copper', (-.30, -.205, Z), .013, seg=12, rings=6)
    for x in (.45, .0, -.22):
        clamp(M, (x, -.205, Z), (1, 0, 0), .011)
        bx(M, 'iron', x - .01, x + .01, -.2, -.185, Z - .012, Z + .012, bev=.002)
    # te con manometro de 100 mm
    pipe(M, 'copper', [(-.12, -.205, Z), (-.12, -.205, Z + .13)], .011)
    cyl(M, 'copper', (-.12, -.205, Z + .13), (-.12, -.225, Z + .13), .011, seg=12)
    gauge(M, (-.12, -.225, Z + .13), (0, -1, 0), r=.05)
    # valvula de volante
    sph(M, 'brass', (.25, -.205, Z), .022, seg=12, rings=6)
    cyl(M, 'brass', (.25, -.205, Z), (.25, -.205, Z + .07), .007, seg=10)
    wheel(M, 'iron', (.25, -.205, Z + .075), (0, 0, 1), .04)
    # baldas: gotera bajo la valvula
    bx(M, 'stain', .22, .30, -.19, -.15, 1.3605, 1.3625, bev=0)
    return dict(wall=.2, az=24, el=8, pad=.03, dz=.02, key=.8, key_pos=(-.55, .5, .45), rim=3.0, exp=.3, amb=.9)


@prop(4, 'bed_brass_heater')
def p4(M):
    # 1.55 x 2.10 x 1.40 ; caoba + laton ; calentador de cama de tubo de cobre con grifo y manometro al pie
    for sx in (-1, 1):
        for (y, h) in ((1.0, 1.4), (-1.0, .88)):
            lathe(M, 'mahog.z', [(.032, 0), (.04, .05), (.03, .12), (.04, .28), (.036, .4), (.042, h - .12), (.036, h - .02)], (sx * .75, y, 0), (0, 0, 1), 18)
            sph(M, 'brass', (sx * .75, y, h + .005), .03, seg=14, rings=8)
        bx(M, 'mahog.y', sx * .75 - .02, sx * .75 + .02, -1.0, 1.0, .28, .44, bev=.005)
    bx(M, 'mahog.x', -.75, .75, .98, 1.02, .28, .44, bev=.005)
    bx(M, 'mahog.x', -.72, .72, -1.04, -.98, .30, .58, bev=.006)
    # cabecero de barrotes de laton con aro
    for i in range(20):
        x = -.72 + i * (1.44 / 19)
        cyl(M, 'brass', (x, 1.0, .44), (x, 1.0, 1.30), .007, seg=8)
    for z in (.9, 1.3):
        cyl(M, 'brass', (-.75, 1.0, z), (.75, 1.0, z), .014 if z > 1 else .011, seg=12)
    torus(M, 'brass', (0, .995, 1.10), (0, 1, 0), .12, .008, seg=28, rseg=6)
    # pie: barras de laton
    for i in range(14):
        x = -.70 + i * (1.40 / 13)
        cyl(M, 'brass', (x, -1.0, .58), (x, -1.0, .85), .006, seg=8)
    cyl(M, 'brass', (-.75, -1.0, .85), (.75, -1.0, .85), .013, seg=12)
    # colchon, almohadas, manta
    bx(M, 'cloth', -.72, .72, -.98, .98, .42, .58, bev=.05)
    bx(M, 'bone', -.60, -.05, .62, .94, .58, .67, bev=.04)
    bx(M, 'bone', .05, .60, .62, .94, .58, .67, bev=.04)
    bx(M, 'blanket', -.76, .76, -1.0, .30, .58, .635, bev=.02)
    bx(M, 'blanket', .72, .77, -1.0, .30, .40, .62, bev=.02)
    bx(M, 'blanket', -.77, -.72, -1.0, .30, .46, .62, bev=.02)
    bx(M, 'blanket', -.76, .76, -1.03, -.98, .45, .62, bev=.02)
    # serpentin de cobre bajo el somier
    zz = .22
    pts = []
    xs = [-.52 + .13 * i for i in range(9)]
    for i, x in enumerate(xs):
        a, b = (-.55, .65) if i % 2 == 0 else (.65, -.55)
        pts += [(x, a, zz), (x, b, zz)]
    pipe(M, 'copper', pts, .011)
    for p in pts[::4]:
        clamp(M, (p[0], p[1] * .9, zz), (1, 0, 0), .011)
    # circuito al pie: sale del serpentin, atraviesa el piecero, sube con manometro
    cx = .52
    pipe(M, 'copper', [(cx, -.55, zz), (cx, -1.12, zz), (cx, -1.12, .66)], .011)
    bx(M, 'iron', cx - .012, cx + .012, -1.12, -1.0, .50, .52, bev=.002)
    gauge(M, (cx, -1.135, .70), (0, -1, 0))
    cyl(M, 'copper', (cx, -1.12, .66), (cx, -1.12, .70), .011, seg=12)
    sph(M, 'brass', (cx, -1.12, .36), .02, seg=12, rings=6)
    cyl(M, 'brass', (cx, -1.12, .36), (cx + .08, -1.12, .36), .007, seg=10)
    wheel(M, 'iron', (cx + .085, -1.12, .36), (1, 0, 0), .036)
    bx(M, 'stain', cx - .04, cx + .12, -1.22, -1.1, .001, .0035, bev=0)
    return dict(zoom=.92, wall=1.12, az=36, el=20, pad=.04, key=.8, key_pos=(.0, .6, .55), rim=3.0, exp=.3, amb=.9)


@prop(5, 'sideboard_plate_warmer')
def p5(M):
    # 1.60 x 0.50 x 0.92 ; roble ; calientaplatos de serpentin de cobre con valvula de volante y manometro
    bx(M, 'oak.x', -.76, .76, -.23, .23, 0, .09, bev=.005)
    bx(M, 'oak.x', -.80, .80, -.25, .25, .09, .83, bev=.006)
    bx(M, 'oak.x', -.83, .83, -.275, .26, .83, .86, bev=.008)
    bx(M, 'soot', -.78, .78, -.256, -.25, .11, .81, bev=0)
    for sx in (-1, 1):
        x0, x1 = sorted((sx * .77, sx * .275))
        bx(M, 'oak.z', x0, x1, -.272, -.256, .12, .80, bev=.008)
        x0, x1 = sorted((sx * .70, sx * .35))
        bx(M, 'walnut.z', x0, x1, -.28, -.27, .20, .72, bev=.006)
        knob(M, 'brass', (sx * .30, -.285, .46), (0, -1, 0), .017)
    for (z0, z1) in ((.12, .34), (.575, .80)):
        bx(M, 'oak.x', -.255, .255, -.272, -.256, z0, z1, bev=.008)
    # cajon central entreabierto
    bx(M, 'oak.x', -.255, .255, -.46, -.44, .345, .57, bev=.008)
    bx(M, 'oak.y', -.25, -.245, -.44, -.25, .36, .55, bev=.003)
    bx(M, 'oak.y', .245, .25, -.44, -.25, .36, .55, bev=.003)
    bx(M, 'oak.x', -.25, .25, -.44, -.25, .35, .36, bev=.003)
    bx(M, 'soot', -.24, .24, -.30, -.28, .36, .55, bev=0)
    cyl(M, 'brass', (-.05, -.468, .47), (.05, -.468, .47), .008, seg=10)
    for sx in (-.05, .05):
        cyl(M, 'brass', (sx, -.46, .47), (sx, -.468, .47), .006, seg=8)
    cyl(M, 'brass', (-.05, -.292, .70), (.05, -.292, .70), .008, seg=10)
    for sx in (-.05, .05):
        cyl(M, 'brass', (sx, -.272, .70), (sx, -.292, .70), .006, seg=8)
    sph(M, 'bone', (0, -.28, .23), .02, seg=12, rings=8)
    # bandeja de hierro y serpentin de cobre
    z0 = .86
    bx(M, 'iron', -.72, .72, -.19, .23, z0, z0 + .02, bev=.003)
    bx(M, 'iron', -.72, .72, .22, .235, z0, z0 + .06, bev=.003)
    bx(M, 'iron', -.72, .72, -.19, -.175, z0, z0 + .04, bev=.003)
    bx(M, 'iron', -.735, -.72, -.19, .235, z0, z0 + .05, bev=.003)
    bx(M, 'iron', .72, .735, -.19, .235, z0, z0 + .05, bev=.003)
    zz = z0 + .033
    pts = []
    xs = [-.60 + .2 * i for i in range(7)]
    for i, x in enumerate(xs):
        a, b = (-.12, .15) if i % 2 == 0 else (.15, -.12)
        pts += [(x, a, zz), (x, b, zz)]
    pipe(M, 'copper', pts, .011)
    for i in range(0, len(pts), 2):
        clamp(M, (pts[i][0], .015, zz), (1, 0, 0), .011) if False else None
    for p in (-.40, 0, .40):
        bx(M, 'iron', p - .01, p + .01, -.17, .205, z0 + .02, z0 + .024, bev=0)
    # montante con volante y manometro de 63 mm
    pipe(M, 'copper', [(.60, .15, zz), (.72, .15, zz), (.72, .15, 1.12), (.72, .25, 1.12)], .011)
    sph(M, 'brass', (.72, .15, .98), .022, seg=12, rings=6)
    cyl(M, 'brass', (.72, .15, .98), (.72, .08, .98), .007, seg=10)
    wheel(M, 'iron', (.72, .075, .98), (0, -1, 0), .04)
    cyl(M, 'copper', (.72, .15, 1.07), (.72, .09, 1.07), .009, seg=10)
    gauge(M, (.72, .09, 1.07), (0, -1, 0))
    clamp(M, (.72, .15, 1.05), (0, 0, 1), .011)
    # pilas de platos
    for (px, n) in ((-.50, 7), (-.14, 4)):
        for i in range(n):
            lathe(M, 'bone', [(0, 0), (.085, 0), (.115, .016), (.107, .019), (0, .011)], (px, .04, zz + .012 + i * .013), (0, 0, 1), 28)
    return dict(wall=.25, az=28, el=17, pad=.04, dz=.04, key=.8, key_pos=(-.6, .5, .5), rim=3.0, exp=.3, amb=.9)


def hand(M, k, cx, cz, y, ang_deg, ln, wd):
    a = radians(ang_deg)
    dx, dz = sin(a), cos(a)
    R = Matrix.Rotation(-math.atan2(dz, dx), 3, 'Y')
    boxm(M, k, (cx + dx * ln / 2, y, cz + dz * ln / 2), (ln, .0016, wd), R, bev=0)


@prop(6, 'wall_clock_gears')
def p6(M):
    # regulador de pared 0.52 x 0.19 x 1.25 (montado de 0.95 a 2.20) ; un tren de 3 engranajes tras el cristal
    bx(M, 'mahog.x', -.20, .20, -.19, 0, .95, 1.02, bev=.006)
    for sx in (-1, 1):
        x0, x1 = sorted((sx * .17, sx * .12))
        bx(M, 'mahog.z', x0, x1, -.17, 0, 1.02, 1.62, bev=.004)
    bx(M, 'mahog.x', -.17, .17, -.17, 0, 1.02, 1.08, bev=.004)
    bx(M, 'mahog.x', -.17, .17, -.17, 0, 1.56, 1.62, bev=.004)
    bx(M, 'soot', -.12, .12, -.03, 0, 1.08, 1.56, bev=0)
    bx(M, 'glass', -.12, .12, -.1735, -.172, 1.08, 1.56, bev=0)
    # tren de engranajes (peso -> rueda grande -> piñon -> rueda de escape)
    zg = 1.49
    gear(M, 'brass', (-.075, -.115, zg), (0, 1, 0), .05, 16, .01, spokes=5)
    gear(M, 'brass', (.005, -.115, zg), (0, 1, 0), .035, 11, .01, spokes=4)
    gear(M, 'brass', (.088, -.115, zg), (0, 1, 0), .045, 14, .01, spokes=5)
    for gx in (-.075, .005, .088):
        cyl(M, 'iron', (gx, -.115, zg), (gx, -.025, zg), .004, seg=8)
    # cuerdas y pesas
    for gx in (-.075, .088):
        cyl(M, 'soot', (gx, -.115, 1.38), (gx, -.115, zg - .045), .0015, seg=6)
        cyl(M, 'iron', (gx, -.115, 1.22), (gx, -.115, 1.38), .02, seg=14)
        sph(M, 'iron', (gx, -.115, 1.22), .02, sz=.6, seg=14, rings=5)
    # pendulo
    cyl(M, 'iron', (0, -.07, 1.40), (0, -.07, 1.17), .004, seg=8)
    cyl(M, 'brass', (0, -.082, 1.15), (0, -.058, 1.15), .045, seg=24)
    torus(M, 'brass', (0, -.082, 1.15), (0, 1, 0), .043, .005, seg=24, rseg=6)
    # sombrero con la esfera
    bx(M, 'mahog.x', -.21, .21, -.19, 0, 1.62, 1.70, bev=.006)
    bx(M, 'mahog.z', -.19, .19, -.18, 0, 1.70, 2.02, bev=.006)
    cyl(M, 'bone', (0, -.181, 1.86), (0, -.187, 1.86), .125, seg=40)
    torus(M, 'brass', (0, -.188, 1.86), (0, 1, 0), .13, .009, seg=36, rseg=6)
    cyl(M, 'glass', (0, -.193, 1.86), (0, -.1935, 1.86), .125, seg=36)
    for i in range(12):
        a = radians(30 * i)
        r0, r1 = (.088, .115) if i % 3 == 0 else (.100, .115)
        hand(M, 'soot', 0 + sin(a) * r0, 1.86 + cos(a) * r0, -.1885, 30 * i, r1 - r0, .005 if i % 3 == 0 else .003)
    hand(M, 'soot', 0, 1.86, -.1895, 300, .066, .009)
    hand(M, 'soot', 0, 1.86, -.1905, 60, .102, .006)
    cyl(M, 'brass', (0, -.188, 1.86), (0, -.192, 1.86), .008, seg=12)
    for sx in (-.035, .035):
        cyl(M, 'soot', (sx, -.1875, 1.80), (sx, -.188, 1.80), .007, seg=10)
    bx(M, 'mahog.x', -.26, .26, -.21, 0, 2.02, 2.08, bev=.008)
    bx(M, 'mahog.x', -.20, .20, -.17, 0, 2.08, 2.12, bev=.006)
    lathe(M, 'brass', [(0, 0), (.022, 0), (.012, .03), (.026, .06), (.012, .09), (0, .1)], (0, -.085, 2.12), (0, 0, 1), 14)
    return dict(wall=0, az=22, el=4, pad=.04, key=.8, key_pos=(-.5, .5, .3), rim=3.0, exp=.3, amb=.9)


@prop(7, 'trunk_campaign')
def p7(M):
    # 0.90 x 0.50 x 0.50 ; cuero negro, flejes de hierro, cantoneras de laton (una repuesta en hierro oxidado), candado de combinacion
    for sx in (-1, 1):
        for sy in (-1, 1):
            bx(M, 'oak.z', sx * .42 - .03, sx * .42 + .03, sy * .22 - .03, sy * .22 + .03, 0, .05, bev=.004)
    bx(M, 'leatherb', -.45, .45, -.25, .25, .04, .30, bev=.02)
    bx(M, 'leatherb', -.45, .45, -.25, .25, .30, .44, bev=.05)
    bx(M, 'leatherb', -.43, .43, -.21, .21, .44, .50, bev=.04)
    for x in (-.40, -.15, .15, .40):
        bx(M, 'oak.y', x - .022, x + .022, -.262, .262, .494, .506, bev=.003)
    for x in (-.30, 0, .30):
        bx(M, 'oak.z', x - .02, x + .02, -.263, -.25, .06, .30, bev=.003)
    for x in (-.28, .28):
        bx(M, 'iron', x - .03, x + .03, -.215, .215, .5, .512, bev=.003)
        for sy in (-1, 1):
            y0, y1 = sorted((sy * .252, sy * .266))
            bx(M, 'iron', x - .03, x + .03, y0, y1, .06, .50, bev=.003)
            rivets(M, 'iron', (x, sy * .266, .12), (x, sy * .266, .44), 5, (0, sy, 0), .0055)
        rivets(M, 'iron', (x, -.17, .512), (x, .17, .512), 5, (0, 0, 1), .0055)
    # cantoneras de laton; la delantera derecha de abajo es de hierro oxidado
    for sx in (-1, 1):
        for (z0, z1) in ((.04, .14), (.24, .34)):
            k = 'rust' if (sx == 1 and z0 == .04) else 'brass'
            x0, x1 = sorted((sx * .38, sx * .462))
            bx(M, k, x0, x1, -.268, -.25, z0, z1, bev=.003)
            x0, x1 = sorted((sx * .45, sx * .462))
            bx(M, k, x0, x1, -.25, -.17, z0, z1, bev=.003)
            rivets(M, k, (sx * .40, -.268, z0 + .02), (sx * .44, -.268, z1 - .02), 3, (0, -1, 0), .0055)
    # candado de combinacion y hebilla
    bx(M, 'brass', -.075, .075, -.285, -.262, .27, .39, bev=.004)
    bx(M, 'iron', -.03, .03, -.272, -.262, .34, .47, bev=.003)
    for x in (-.04, 0, .04):
        cyl(M, 'brass', (x, -.285, .31), (x, -.30, .31), .018, seg=18)
        for i in range(10):
            a = 2 * pi * i / 10
            boxm(M, 'soot', (x + .015 * sin(a), -.3005, .31 + .015 * cos(a)), (.0025, .001, .004), None, bev=0)
    # asas de anilla en los costados
    for sx in (-1, 1):
        bx(M, 'iron', sx * .45, sx * .47, -.04, .04, .26, .30, bev=.002)
        torus(M, 'iron', (sx * .472, 0, .20), (1, 0, 0), .035, .005, seg=20, rseg=6)
        bx(M, 'iron', sx * .45, sx * .47, -.04, .04, .22, .24, bev=.002)
    return dict(wall=.45, az=32, el=22, pad=.05, key=.8, key_pos=(-.55, .5, .5), rim=3.0, exp=.4, amb=.9)


@prop(8, 'floor_lamp_gas')
def p8(M):
    # 0.40 x 0.40 x 1.65 ; hierro + laton ; llave de paso y tubo de gas que baja al suelo ; la propia lampara es la luz clave
    lathe(M, 'oak.z', [(0, 0), (.17, 0), (.18, .02), (.17, .05), (.12, .07), (.07, .11), (.05, .16), (.0, .18)], (0, 0, 0), (0, 0, 1), 28)
    cyl(M, 'iron', (0, 0, .17), (0, 0, 1.20), .018, seg=14)
    for z in (.42, .85, 1.17):
        lathe(M, 'brass', [(.018, -.012), (.03, -.012), (.03, .012), (.018, .012)], (0, 0, z), (0, 0, 1), 16, closed=True)
    pipe(M, 'copper', [(.055, 0, 1.12), (.055, 0, .2)], .009)
    cyl(M, 'copper', (.02, 0, 1.17), (.055, 0, 1.17), .009, seg=10)
    pipe(M, 'copper', [(.055, 0, .2), (.055, .12, .16), (0, .17, .03), (0, .55, .03)], .011)
    for z in (.9, .55):
        clamp(M, (.055, 0, z), (0, 0, 1), .009)
        bx(M, 'iron', .02, .055, -.008, .008, z - .01, z + .01, bev=.002)
    # llave de paso con volante horizontal
    sph(M, 'brass', (0, .36, .03), .028, seg=14, rings=8)
    cyl(M, 'brass', (0, .36, .03), (0, .36, .09), .008, seg=10)
    wheel(M, 'iron', (0, .36, .095), (0, 0, 1), .04)
    clamp(M, (0, .5, .03), (0, 1, 0), .011)
    # quemador, camisa incandescente y chimenea de vidrio
    lathe(M, 'brass', [(0, 0), (.035, 0), (.042, .02), (.03, .045), (.014, .065)], (0, 0, 1.20), (0, 0, 1), 18)
    sph(M, 'gas', (0, 0, 1.30), .026, sz=1.3, seg=14, rings=8)
    lathe(M, 'glass', [(.047, 1.25), (.052, 1.30), (.048, 1.38), (.042, 1.45)], (0, 0, 0), (0, 0, 1), 28)
    # pantalla conica con hollin
    lathe(M, 'soot', [(.05, 1.64), (.075, 1.61), (.20, 1.47), (.205, 1.455), (.19, 1.455), (.068, 1.585), (.05, 1.60)], (0, 0, 0), (0, 0, 1), 36)
    torus(M, 'brass', (0, 0, 1.46), (0, 0, 1), .198, .006, seg=36, rseg=6)
    cyl(M, 'brass', (0, 0, 1.45), (0, 0, 1.647), .006, seg=8)
    sph(M, 'brass', (0, 0, 1.65), .014, seg=10, rings=6)
    for a in (0, 2.1, 4.2):
        cyl(M, 'iron', (.05 * cos(a), .05 * sin(a), 1.455), (.17 * cos(a), .17 * sin(a), 1.462), .0025, seg=6)
    bx(M, 'stain', -.05, .05, .33, .40, .001, .0035, bev=0)
    return dict(wall=.55, az=28, el=10, pad=.04, key=.12, key_pos=(-.5, .5, .4), rim=2.5, fill=1.0, zoom=1.0, exp=.3, amb=.7,
                lights=[dict(kind='POINT', loc=(0, 0, 1.30), energy=110, col='FFC27A', size=.03)])


@prop(9, 'wardrobe_wheel_lock')
def p9(M):
    # 1.20 x 0.60 x 2.10 ; roble ; cerradura de rueda dentada, espejo picado, higrometro y tuberia de calefaccion al costado
    bx(M, 'oak.x', -.57, .57, -.28, .3, 0, .1, bev=.006)
    bx(M, 'oak.x', -.60, .60, -.28, .3, .1, 1.95, bev=.006)
    bx(M, 'soot', -.60, .60, -.2805, -.275, .12, 1.93, bev=0)
    for sx in (-1, 1):
        x0, x1 = sorted((sx * .595, sx * .006))
        bx(M, 'oak.z', x0, x1, -.30, -.28, .13, 1.92, bev=.006)
        for (z0, z1) in ((.20, .90),):
            x0, x1 = sorted((sx * .51, sx * .09))
            bx(M, 'walnut.z', x0, x1, -.31, -.30, z0, z1, bev=.006)
        knob(M, 'brass', (sx * .06, -.31, .72), (0, -1, 0), .016)
    bx(M, 'walnut.z', .09, .51, -.31, -.30, 1.10, 1.80, bev=.006)
    bx(M, 'walnut.z', -.54, -.06, -.31, -.30, 1.07, 1.83, bev=.006)
    bx(M, 'mirror', -.51, -.09, -.314, -.31, 1.10, 1.80, bev=0)
    bx(M, 'mahog.x', -.64, .64, -.33, .3, 1.95, 2.06, bev=.008)
    bx(M, 'mahog.x', -.62, .62, -.31, .3, 2.06, 2.10, bev=.006)
    # cerradura de rueda dentada
    bx(M, 'brass', -.045, .045, -.318, -.30, .94, 1.14, bev=.004)
    gear(M, 'brass', (0, -.328, 1.05), (0, -1, 0), .034, 12, .008, spokes=4)
    cyl(M, 'soot', (0, -.32, .98), (0, -.325, .98), .007, seg=10)
    rivets(M, 'brass', (-.032, -.318, .96), (.032, -.318, 1.12), 2, (0, -1, 0), .0045)
    rivets(M, 'brass', (-.032, -.318, 1.12), (.032, -.318, .96), 2, (0, -1, 0), .0045)
    # higrometro de 63 mm en el friso
    gauge(M, (.36, -.33, 2.008), (0, -1, 0))
    # fleje de hierro remachado sobre una grieta
    bx(M, 'soot', .20, .204, -.3005, -.298, .30, .62, bev=0)
    bx(M, 'iron', .22, .27, -.3075, -.30, .32, .60, bev=.002)
    rivets(M, 'iron', (.245, -.3075, .34), (.245, -.3075, .58), 3, (0, -1, 0), .005)
    # tuberia de cobre por el costado derecho, entra y sale de la pared
    pipe(M, 'copper', [(.64, .3, 1.55), (.64, .0, 1.55), (.64, .0, .12), (.64, .3, .12)], .011)
    for z in (1.2, .5):
        clamp(M, (.64, 0, z), (0, 0, 1), .011)
        bx(M, 'iron', .60, .64, -.01, .01, z - .01, z + .01, bev=.002)
    sph(M, 'brass', (.64, 0, .80), .022, seg=12, rings=6)
    cyl(M, 'brass', (.64, 0, .80), (.71, 0, .80), .007, seg=10)
    wheel(M, 'iron', (.715, 0, .80), (1, 0, 0), .036)
    bx(M, 'stain', .60, .70, -.06, .06, .001, .0035, bev=0)
    return dict(wall=.3, az=30, el=6, pad=.03, key=.8, key_pos=(-.6, .5, .4), rim=3.0, exp=.4, amb=.9)


@prop(10, 'workbench_grinder')
def p10(M):
    # 1.50 x 0.65 x 0.90 ; roble quemado ; tornillo de banco de hierro, afiladora de manivela con tren de engranajes y panel de herramientas
    bx(M, 'burnt.x', -.75, .75, -.325, .325, .84, .90, bev=.006)
    for sx in (-1, 1):
        for sy in (-1, 1):
            bx(M, 'burnt.z', sx * .68 - .035, sx * .68 + .035, sy * .27 - .035, sy * .27 + .035, 0, .84, bev=.004)
        bx(M, 'burnt.y', sx * .68 - .015, sx * .68 + .015, -.26, .26, .66, .80, bev=.004)
    bx(M, 'burnt.x', -.68, .68, -.285, -.255, .66, .80, bev=.004)
    bx(M, 'burnt.x', -.68, .68, .255, .285, .66, .80, bev=.004)
    bx(M, 'burnt.x', -.68, .68, -.27, .27, .22, .25, bev=.004)
    for y in (-.1, .1):
        bx(M, 'soot', -.74, .74, y - .002, y + .002, .899, .9006, bev=0)
    # tornillo de banco
    bx(M, 'iron', -.72, -.60, -.31, -.20, .70, .84, bev=.004)
    bx(M, 'iron', -.72, -.60, -.36, -.31, .84, .96, bev=.004)
    bx(M, 'iron', -.72, -.60, -.44, -.41, .84, .96, bev=.004)
    cyl(M, 'iron', (-.66, -.20, .90), (-.66, -.58, .90), .011, seg=12)
    cyl(M, 'iron', (-.76, -.58, .90), (-.56, -.58, .90), .007, seg=8)
    for sx in (-.76, -.56):
        sph(M, 'iron', (sx, -.58, .90), .014, seg=10, rings=6)
    # afiladora de manivela: piedra, piñon y rueda grande
    bx(M, 'iron', .36, .72, -.22, .20, .90, .925, bev=.003)
    for (y0, y1) in ((-.12, -.10), (.0, .02)):
        bx(M, 'iron', .42, .70, y0, y1, .925, 1.17, bev=.004)
    cyl(M, 'stone', (.50, -.095, 1.06), (.50, -.005, 1.06), .105, seg=30)
    cyl(M, 'iron', (.50, -.15, 1.06), (.50, .09, 1.06), .012, seg=10)
    gear(M, 'iron', (.50, .06, 1.06), (0, 1, 0), .032, 8, .014, spokes=3)
    gear(M, 'iron', (.63, .06, 1.06), (0, 1, 0), .10, 24, .012, spokes=5)
    cyl(M, 'iron', (.63, -.02, 1.06), (.63, .12, 1.06), .012, seg=10)
    bx(M, 'iron', .62, .64, .10, .115, .96, 1.07, bev=.003)
    cyl(M, 'burnt.y', (.63, .11, .965), (.63, .19, .965), .012, seg=12)
    sph(M, 'burnt.y', (.63, .19, .965), .014, seg=10, rings=6)
    # lata de aceite
    cyl(M, 'iron', (-.30, .12, .90), (-.30, .12, .99), .04, seg=20)
    cyl(M, 'iron', (-.30, .12, .99), (-.38, .12, 1.08), .006, seg=8)
    # panel de herramientas en la pared
    bx(M, 'oak.x', -.70, .70, .33, .35, 1.0, 1.70, bev=.006)
    cyl(M, 'oak.z', (-.50, .318, 1.18), (-.50, .318, 1.50), .012, seg=10)
    bx(M, 'iron', -.56, -.44, .31, .33, 1.50, 1.56, bev=.003)
    bx(M, 'iron', -.34, -.08, .322, .326, 1.12, 1.44, bev=.001)
    bx(M, 'burnt.z', -.14, -.08, .316, .33, 1.44, 1.56, bev=.003)
    for (a, x) in ((.12, .15), (-.12, .15)):
        boxm(M, 'iron', (x, .322, 1.35), (.022, .006, .30), Matrix.Rotation(a, 3, 'Y'), bev=.002)
    bx(M, 'iron', .30, .325, .316, .328, 1.10, 1.50, bev=.003)
    torus(M, 'iron', (.3125, .322, 1.55), (0, 1, 0), .028, .008, seg=18, rseg=6)
    bx(M, 'rust', .46, .62, .318, .328, 1.46, 1.50, bev=.002)
    return dict(zoom=.85, wall=.35, az=30, el=16, pad=.04, dz=.04, key=.8, key_pos=(-.55, .5, .5), rim=3.0, exp=.3, amb=.9)


# ----------------------------------------------------------------------------- runner
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    MATC.clear()


def main():
    global FAST
    a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else ['all']
    FAST = 'fast' in a
    ids = [x for x in a if x != 'fast']
    if not ids or ids[0] == 'all':
        sel = sorted(PROPS)
    else:
        sel = [int(i) for i in ids[0].split(',')]
    os.makedirs(OUT, exist_ok=True)
    for n in sel:
        t0 = time.time()
        reset()
        name, f = PROPS[n]
        random.seed(625 + n)
        M = Mesh()
        try:
            ctx = f(M)
            path = os.path.join(OUT, ('t_prop_%02d_%s.png' if FAST else 'prop_%02d_%s.png') % (n, name))
            finish(M, ctx, path)
        except Exception as ex:
            import traceback
            traceback.print_exc()
            print('FALLO pieza', n, ex)
        print('PIEZA', n, name, round(time.time() - t0, 1), 's')


main()
