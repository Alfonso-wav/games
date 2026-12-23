# Tento v2 (direccion A, Capataz) - T-021.1 - paso 1: cuerpo unico con Skin + subdivision.
# Se ejecuta en Blender con exec(open(ruta).read()). Deja el objeto `tento_body` (malla aplicada).
# Eje: +Z arriba, mira a -Y. .L = +X, .R = -X. 1 unidad = 1 m.
import bpy, bmesh, math
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

# --- esqueleto de formas: nombre -> (x, y, z, h_objetivo, modo) -------------------------------
# h_objetivo = semi-extension EFECTIVA de la superficie final (el Skin encoge, se calibra abajo).
# modo: 'ani' (torso: rx = 1.32 * ry), 'iso' (radio igual), 'fix' (sin calibrar, radio = h)
SK = {}
EDGES = []
def v(n, x, y, z, h, mode='iso', rays=None):
    SK[n] = dict(p=(x, y, z), h=h, mode=mode, rays=rays)
def chain(*ns):
    for a, b in zip(ns[:-1], ns[1:]):
        EDGES.append((a, b))

Y2 = [(0, -1, 0), (0, 1, 0)]
X2 = [(1, 0, 0), (-1, 0, 0)]
# eje central: pera (pelvis, barriga, cintura, pecho), cuello, cabeza-cono y hocico
# Nota: en el Skin los vertices de union (3+ aristas) ignoran su radio: la masa la dan los anillos
# vecinos. Por eso pelvis, chest y cranium son 'fix' y van flanqueados por anillos grandes.
# El torso se calibra a su ANCHO (rayos en Y, circular) y luego se aplasta en Y (finish_body).
v('pelvis', 0, .010, .31, .22, 'fix')
v('belly', 0, -.005, .46, .31, 'iso', Y2)
v('waist', 0, 0, .59, .25, 'iso', Y2)
v('chest', 0, 0, .71, .22, 'fix')
v('neck0', 0, -.005, .80, .15, 'iso', Y2)
v('neck1', 0, -.015, .875, .14, 'iso', Y2)
# La cabeza NO va en el Skin (el Skin pellizca las curvas cerradas): se hace aparte como jaula de
# cubo + extrusiones (build_head_cage), se subdivide igual y se puentea al anillo del cuello.
chain('pelvis', 'belly', 'waist', 'chest', 'neck0', 'neck1')

for s, S in ((1, 'L'), (-1, 'R')):
    k = lambda n: f'{n}.{S}'
    YY = Y2
    # brazo: 3 bucles en hombro, 3 en codo (cuna interior), 3 en muneca
    v(k('a_root'), s*.15, 0, .715, .11, 'fix')
    v(k('a_sh1'), s*.225, 0, .72, .115, 'fix')
    v(k('a_sh2'), s*.285, 0, .72, .113, 'iso', YY)
    v(k('a_el1'), s*.345, 0, .72, .104, 'iso', YY)
    v(k('a_el2'), s*.405, 0, .72, .100, 'iso', YY)
    v(k('a_wr1'), s*.47, 0, .72, .088, 'iso', YY)
    v(k('a_wr2'), s*.515, 0, .72, .080, 'iso', YY)
    v(k('a_hand'), s*.575, 0, .72, .09, 'iso', YY)
    v(k('a_tip'), s*.655, 0, .72, .055, 'iso', YY)
    EDGES.append(('chest', k('a_root')))
    chain(*[k(n) for n in ('a_root', 'a_sh1', 'a_sh2', 'a_el1', 'a_el2', 'a_wr1', 'a_wr2', 'a_hand', 'a_tip')])
    # pierna: 3 bucles en cadera (pliegue bajo el gluteo), 3 en rodilla, 2+ en tobillo
    OUT = [(s, 0, 0)]
    v(k('l_hip1'), s*.125, .01, .305, .105, 'iso', OUT)
    v(k('l_hip2'), s*.128, .01, .255, .105, 'iso', OUT)
    v(k('l_kn1'), s*.133, .005, .205, .098, 'iso', OUT)
    v(k('l_kn2'), s*.138, 0, .155, .092, 'iso', OUT)
    v(k('l_shin'), s*.143, 0, .115, .084, 'iso', OUT)
    v(k('l_an1'), s*.148, 0, .085, .068, 'iso', OUT)
    v(k('l_an2'), s*.150, 0, .065, .063, 'iso', OUT)
    v(k('l_ft'), s*.152, -.065, .055, .052, 'iso', OUT)
    v(k('l_toe'), s*.152, -.13, .050, .046, 'iso', OUT)
    EDGES.append(('pelvis', k('l_hip1')))
    chain(*[k(n) for n in ('l_hip1', 'l_hip2', 'l_kn1', 'l_kn2', 'l_shin', 'l_an1', 'l_an2', 'l_ft', 'l_toe')])

TORSO_SQUASH = 0.22
NAMES = list(SK)
IDX = {n: i for i, n in enumerate(NAMES)}
RAD = {n: SK[n]['h'] * 1.3 for n in NAMES}   # radio inicial; se calibra


def _skin_object(name='tento_body_skin'):
    for o in list(bpy.data.objects):
        if o.name == name:
            bpy.data.objects.remove(o, do_unlink=True)
    me = bpy.data.meshes.new(name)
    me.from_pydata([SK[n]['p'] for n in NAMES], [(IDX[a], IDX[b]) for a, b in EDGES], [])
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    sk = ob.modifiers.new('Skin', 'SKIN')
    sk.use_x_symmetry = True
    sk.branch_smoothing = 0.5
    sk.use_smooth_shade = True
    ss = ob.modifiers.new('Sub', 'SUBSURF')
    ss.levels = 1
    ss.render_levels = 1
    me.skin_vertices[0].data[IDX['pelvis']].use_root = True
    return ob


def _set_radii(ob):
    d = ob.data.skin_vertices[0].data
    for n in NAMES:
        r = RAD[n]
        d[IDX[n]].radius = (r * 1.32, r) if SK[n]['mode'] == 'ani' else (r, r)


def _measure(ob):
    dg = bpy.context.evaluated_depsgraph_get()
    dg.update()
    bvh = BVHTree.FromObject(ob, dg)
    res = {}
    for n in NAMES:
        s = SK[n]
        if s['mode'] == 'fix' or not s['rays']:
            continue
        o = Vector(s['p'])
        hs = []
        for d in s['rays']:
            hit = bvh.ray_cast(o, Vector(d))
            if hit[0] is not None:
                hs.append(hit[3])
        if hs:
            res[n] = sum(hs) / len(hs)
    return res


def calibrate(iters=6):
    ob = _skin_object()
    for n in NAMES:
        if SK[n]['mode'] == 'fix':
            RAD[n] = SK[n]['h']
    best = (9.0, dict(RAD))
    for i in range(iters):
        _set_radii(ob)
        meas = _measure(ob)
        err = 0
        worst = None
        for n, m in meas.items():
            t = SK[n]['h']
            e = abs(m - t) / t
            if e > err:
                err, worst = e, n
        if err < best[0]:
            best = (err, dict(RAD))
        for n, m in meas.items():
            t = SK[n]['h']
            RAD[n] = min(max(RAD[n] * (t / m) ** 0.55, SK[n]['h'] * 0.8), SK[n]['h'] * 2.0)
        print('iter', i, 'err max', round(err, 3), worst)
    RAD.update(best[1])
    print('mejor', round(best[0], 3))
    _set_radii(ob)
    return ob


def smoothstep(a, b, x):
    t = max(0.0, min(1.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)



# ------------------------------------------------------------------ cabeza (jaula de cubo + extrusiones)
HEAD = dict(
    neck_n2=(0.895, 0.088), neck_n1=(0.945, 0.117),                # (z, semilado)
    skull=dict(x=0.225, y0=-0.17, y1=0.20, z0=1.0, z1=1.30, chamfer=0.80),
    snout=[(-0.235, .135, .105, 1.135), (-0.30, .10, .080, 1.150), (-0.365, .072, .058, 1.163),
           (-0.425, .054, .044, 1.173), (-0.465, .042, .034, 1.180)],    # y, hx, hz, zc
    round_k=0.65,
)


def build_head_cage(neck_center):
    H = HEAD
    bm = bmesh.new()
    sk = H['skull']
    cx, cy, cz = 0.0, (sk['y0'] + sk['y1']) / 2, (sk['z0'] + sk['z1']) / 2
    hx, hy, hz = sk['x'], (sk['y1'] - sk['y0']) / 2, (sk['z1'] - sk['z0']) / 2
    corner = {}
    for sx in (-1, 1):
        for sy in (-1, 1):
            for sz in (-1, 1):
                d = Vector((sx * hx, sy * hy, sz * hz)) * sk['chamfer']
                corner[(sx, sy, sz)] = bm.verts.new((cx + d.x, cy + d.y, cz + d.z))
    # el chaflan encoge tambien las caras de abajo y delante: se rehacen con tamano completo en x
    def quad(*vs):
        return bm.faces.new(vs)
    c = corner
    # caras del cubo (sin la de abajo ni la de delante, que son las uniones)
    quad(c[(-1, -1, 1)], c[(1, -1, 1)], c[(1, 1, 1)], c[(-1, 1, 1)])           # arriba
    quad(c[(-1, 1, -1)], c[(-1, 1, 1)], c[(1, 1, 1)], c[(1, 1, -1)])           # atras
    quad(c[(-1, -1, -1)], c[(-1, -1, 1)], c[(-1, 1, 1)], c[(-1, 1, -1)])       # lado -x
    quad(c[(1, -1, -1)], c[(1, 1, -1)], c[(1, 1, 1)], c[(1, -1, 1)])           # lado +x
    # hocico: anillos de 4 vertices que parten de la cara delantera
    front = [c[(-1, -1, -1)], c[(1, -1, -1)], c[(1, -1, 1)], c[(-1, -1, 1)]]
    prev = front
    for (y, rx, rz, zc) in H['snout']:
        ring = [bm.verts.new((-rx, y, zc - rz)), bm.verts.new((rx, y, zc - rz)),
                bm.verts.new((rx, y, zc + rz)), bm.verts.new((-rx, y, zc + rz))]
        for i in range(4):
            j = (i + 1) % 4
            quad(prev[i], ring[i], ring[j], prev[j])
        prev = ring
    quad(prev[3], prev[2], prev[1], prev[0])                                   # tapa de la nariz
    # cuello: anillos desde la cara de abajo del craneo
    bot = [c[(-1, -1, -1)], c[(1, -1, -1)], c[(1, 1, -1)], c[(-1, 1, -1)]]
    nx, ny = neck_center
    prev = bot
    for (z, h) in (H['neck_n1'], H['neck_n2']):
        ring = [bm.verts.new((nx - h, ny - h, z)), bm.verts.new((nx + h, ny - h, z)),
                bm.verts.new((nx + h, ny + h, z)), bm.verts.new((nx - h, ny + h, z))]
        for i in range(4):
            j = (i + 1) % 4
            quad(prev[i], prev[j], ring[j], ring[i])
        prev = ring
    # ancla: el extremo del cuello queda abierto (se puentea con el cuerpo)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return bm


def subdivide_bm(bm, levels=1):
    me = bpy.data.meshes.new('_tmp_cage')
    bm.to_mesh(me)
    ob = bpy.data.objects.new('_tmp_cage', me)
    bpy.context.scene.collection.objects.link(ob)
    m = ob.modifiers.new('S', 'SUBSURF')
    m.levels = levels
    m.render_levels = levels
    m.boundary_smooth = 'ALL'
    dg = bpy.context.evaluated_depsgraph_get()
    out = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    bpy.data.objects.remove(ob, do_unlink=True)
    bpy.data.meshes.remove(me)
    return out


def round_skull(bm):
    """Acerca el craneo a un elipsoide para que no quede cubico."""
    H = HEAD
    sk = H['skull']
    cy, cz = (sk['y0'] + sk['y1']) / 2, (sk['z0'] + sk['z1']) / 2
    a, b, c = sk['x'], (sk['y1'] - sk['y0']) / 2, (sk['z1'] - sk['z0']) / 2
    for vt in bm.verts:
        p = vt.co
        if p.z < sk['z0'] - 0.0 or p.y < sk['y0'] + 0.0:
            continue
        w = smoothstep(sk['z0'], sk['z0'] + 0.10, p.z) * smoothstep(sk['y0'], sk['y0'] + 0.08, p.y)
        rho = math.sqrt((p.x / a) ** 2 + ((p.y - cy) / b) ** 2 + ((p.z - cz) / c) ** 2)
        if rho < 1e-6:
            continue
        k = H['round_k'] * w
        f = (1 - k) + k / rho
        vt.co = Vector((p.x * f, cy + (p.y - cy) * f, cz + (p.z - cz) * f))


def attach_head(bm):
    """Quita la tapa del cuello del cuerpo, anade la cabeza subdividida y puentea los anillos."""
    top_z = max(v.co.z for v in bm.verts)
    cap = [f for f in bm.faces if f.calc_center_median().z > top_z - 0.015]
    bmesh.ops.delete(bm, geom=cap, context='FACES')
    ring = set(v for e in bm.edges if e.is_boundary for v in e.verts)
    cen = sum((v.co for v in ring), Vector()) / len(ring)
    hn = max(abs(v.co.x - cen.x) for v in ring)
    HEAD['neck_n2'] = (HEAD['neck_n2'][0], hn)
    HEAD['neck_n1'] = (HEAD['neck_n1'][0], hn * 1.28)
    cage = build_head_cage((cen.x, cen.y))
    hm = subdivide_bm(cage, 1)
    cage.free()
    hb = bmesh.new()
    hb.from_mesh(hm)
    # quitar la tapa del extremo inferior del cuello de la jaula (4 quads bajo z=neck_n2)
    zmin = min(v.co.z for v in hb.verts)
    capf = [f for f in hb.faces if f.calc_center_median().z < zmin + 0.01]
    bmesh.ops.delete(hb, geom=capf, context='FACES')
    # alinear el plano del anillo de la jaula con el del cuerpo
    ring_h = set(v for e in hb.edges if e.is_boundary for v in e.verts)
    ch = sum((v.co for v in ring_h), Vector()) / len(ring_h)
    for v in hb.verts:
        v.co += Vector((cen.x - ch.x, cen.y - ch.y, 0)) * smoothstep(1.0, 0.89, v.co.z)
    round_skull(hb)
    hb.to_mesh(hm)
    hb.free()
    bm.from_mesh(hm)
    bpy.data.meshes.remove(hm)
    be = [e for e in bm.edges if e.is_boundary]
    bmesh.ops.bridge_loops(bm, edges=be, use_pairs=False, use_cyclic=True, use_merge=False, merge_factor=0.5, twist_offset=0)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])



def symmetrize_body(bm, keep_sign=1):
    """El Skin deja la union de la pelvis asimetrica: se corta por x=0, se descarta una mitad y se
    refleja la otra (malla simetrica en X, que es lo que pide el brief)."""
    for v in bm.verts:
        if abs(v.co.x) < 2e-4:
            v.co.x = 0.0
    res = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, 0),
                                 plane_no=(1, 0, 0), dist=1e-4, clear_inner=(keep_sign > 0),
                                 clear_outer=(keep_sign < 0))
    for v in bm.verts:
        if abs(v.co.x) < 2e-4:
            v.co.x = 0.0
    bmesh.ops.mirror(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], axis='X', merge_dist=2e-4,
                     matrix=Matrix.Identity(4))
    ng = [f for f in bm.faces if len(f.verts) > 4]
    if ng:
        bmesh.ops.triangulate(bm, faces=ng)
    seam = [v for v in bm.verts if abs(v.co.x) < 2e-4 and 0.2 < v.co.z < 0.6]
    for _ in range(2):
        bmesh.ops.smooth_vert(bm, verts=seam, factor=0.5, use_axis_x=False, use_axis_y=True, use_axis_z=True)
    zone = [v for v in bm.verts if abs(v.co.x) < 0.15 and 0.24 < v.co.z < 0.45]
    for _ in range(4):
        bmesh.ops.smooth_vert(bm, verts=zone, factor=0.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])


def finish_body(skin_ob, name='tento_body'):
    """Aplica Skin + Subsurf, da forma a las palas, apoya los pies y asigna materiales."""
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(skin_ob.evaluated_get(dg))
    me.name = name
    bm = bmesh.new()
    bm.from_mesh(me)
    attach_head(bm)
    symmetrize_body(bm)
    # palas: aplanar la mano (grosor 0,05 / ancho 0,18), giradas hacia fuera 40 grados
    a_ang = math.radians(40)
    n_ax = Vector((0, -math.cos(a_ang), math.sin(a_ang)))
    w_ax = Vector((0, math.sin(a_ang), math.cos(a_ang)))
    for vt in bm.verts:
        x = vt.co.x
        s = 1 if x > 0 else -1
        lam = smoothstep(.50, .565, abs(x))
        if lam <= 0 or not (.55 < vt.co.z < .9):
            continue
        c = Vector((s * .575, 0, .72))
        a_ax = Vector((s, 0, 0))
        d = vt.co - c
        da, dn, dw = d.dot(a_ax), d.dot(n_ax), d.dot(w_ax)
        sn = 1 + lam * (0.05 / 0.18 - 1)
        sw = 1 + lam * (1.0 - 1)
        vt.co = c + a_ax * da + n_ax * dn * sn + w_ax * dw * sw
    # torso: aplastar en Y (ancho 0,62 / fondo ~0,48), sin tocar brazos, piernas ni cabeza
    for vt in bm.verts:
        z, ax = vt.co.z, abs(vt.co.x)
        wz = smoothstep(.27, .36, z) * (1 - smoothstep(.80, .90, z))
        wx = 1 - smoothstep(.22, .32, ax) if z > .55 else 1.0
        vt.co.y = vt.co.y * (1 - TORSO_SQUASH * wz * wx)
    # apoyar los pies en z=0 y suelas planas
    zmin = min(vt.co.z for vt in bm.verts)
    for vt in bm.verts:
        vt.co.z -= zmin
        if vt.co.z < 0.012:
            vt.co.z = 0.0
    loose = [vt for vt in bm.verts if not vt.link_edges]
    if loose:
        bmesh.ops.delete(bm, geom=loose, context='VERTS')
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def _mat(name, hexcol, rough=0.75, metal=0.0):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    h = hexcol.lstrip('#')
    lin = [(int(h[i:i+2], 16) / 255) for i in (0, 2, 4)]
    lin = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in lin]
    b.inputs['Base Color'].default_value = (*lin, 1)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    m.diffuse_color = (*lin, 1)
    return m

PAL = {
    'pal_mole_fur': '#4A3F45', 'pal_mole_fur_light': '#6E5F66', 'pal_mole_skin': '#E8999A',
    'pal_cream': '#FFF6DF', 'pal_mole_eye': '#141014', 'pal_helmet': '#E8772E', 'pal_vest': '#355C7D',
    'pal_curb': '#5C3B26', 'pal_flag_cloth': '#D93A2B', 'pal_stick_wood': '#D9B37A',
    'pal_stick_metal': '#B8C2C8', 'pal_stick_grip': '#9C3B2A',
}
def get_mats():
    out = {}
    for k, h in PAL.items():
        out[k] = _mat(k, h, 0.4 if k == 'pal_stick_metal' else 0.75, 0.6 if k == 'pal_stick_metal' else 0.0)
    return out


def assign_body_materials(ob):
    mats = get_mats()
    me = ob.data
    me.materials.clear()
    for k in ('pal_mole_fur', 'pal_mole_fur_light', 'pal_mole_skin'):
        me.materials.append(mats[k])
    for p in me.polygons:
        c = p.center
        nrm = p.normal
        idx = 0
        if abs(c.x) > .50 and .55 < c.z < .9:
            idx = 2                                   # palas
        elif c.y < -.37 and c.z > .9:
            idx = 2                                   # ultimos 0,10 m del hocico y nariz
        elif c.z < .02 and nrm.z < -.5:
            idx = 2                                   # planta del pie
        elif c.y < -.15 and c.z > .9 and nrm.z < -.25:
            idx = 1                                   # barbilla del hocico
        elif nrm.y < -.15 and .355 < c.z < .60 and abs(c.x) < .34 and c.y < 0:
            idx = 1                                   # barriga
        p.material_index = idx


def stats(ob):
    me = ob.data
    ng = sum(1 for p in me.polygons if len(p.vertices) > 4)
    tris = sum(len(p.vertices) - 2 for p in me.polygons)
    return dict(verts=len(me.vertices), faces=len(me.polygons), ngons=ng, tris=tris)
