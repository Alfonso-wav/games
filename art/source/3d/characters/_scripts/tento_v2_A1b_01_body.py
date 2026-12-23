# Tento v2 (direccion A, Capataz) - T-021.A1b - cuerpo rehecho desde el esqueleto de formas.
# Metodo: jaula de quads con topologia disenada a mano (anillos de 16 en torso y cabeza, 8 en
# brazos, piernas y hocico), posiciones OBJETIVO sobre la superficie deseada, ajuste de la jaula
# para que la superficie limite de Catmull-Clark pase por los objetivos, y Subsurf nivel 1 (limite)
# aplicado. Sin Skin (L-013). Eje: +Z arriba, mira a -Y. .L = +X. 1 unidad = 1 m.
#
# Topologia (polos de 5):
#  - hombro: agujero 2x2 en el lateral del torso (filas T3-T5, columnas k=15,0,1). Polos en las 4
#    esquinas: pectoral, omoplato y lo alto del hombro; la axila (T3,k0) es de valencia 4.
#  - entrepierna: rejilla 6x2 bajo el anillo T0; 4 polos en la tira central (delante y detras).
#  - hocico: agujero 2x2 en la cara (H1-H3, k=11..13); polos alrededor de la base del hocico.
#  - tapas (craneo, nariz, palas, plantas): rejillas con polos de 3 en zonas que no deforman.
import bpy, bmesh, math
from mathutils import Vector, Matrix

N = 16
def ang(k):
    return math.radians(22.5 * (k % N))

P = {}          # clave -> Vector objetivo
F = []          # (claves..., material)
FUR, LIGHT, SKIN = 0, 1, 2

# ------------------------------------------------------------------ parametros de forma
TORSO = [  # z, a (semiancho x), b delante, b detras, y centro
    (0.350, 0.245, 0.225, 0.225, 0.010),   # T0 cadera
    (0.450, 0.318, 0.285, 0.235, -0.005),  # T1 barriga (maximo)
    (0.555, 0.300, 0.255, 0.215, 0.000),   # T2
    (0.640, 0.262, 0.215, 0.195, 0.005),   # T3 axila
    (0.725, 0.228, 0.180, 0.182, 0.010),   # T4
    (0.818, 0.195, 0.150, 0.172, 0.022),   # T5 linea de hombros (trapecio)
]
HEAD = [  # z, a, b delante, b detras, y centro
    (0.895, 0.180, 0.135, 0.185, 0.030),   # H0 garganta / nuca
    (0.960, 0.205, 0.190, 0.200, 0.015),   # H1
    (1.065, 0.222, 0.205, 0.205, 0.005),   # H2 (ojos)
    (1.165, 0.208, 0.192, 0.195, 0.010),   # H3
    (1.245, 0.152, 0.142, 0.150, 0.015),   # H4
]
CAP_TOP_Z = 1.300
# zocalo del hombro (loop diagonal): centro, radios y giro hacia el cuello
SOCKET = dict(c=(0.212, 0.0, 0.728), ry=0.118, rz=0.108, tilt=20.0)
ARM = [  # x, z, ry, rz, giro (grados): A1 deltoides, A2 brazo, A3 codo, A4 muneca
    (0.292, 0.730, 0.106, 0.110, 14.0),
    (0.360, 0.724, 0.096, 0.098, 5.0),
    (0.430, 0.721, 0.090, 0.090, 0.0),
    (0.502, 0.720, 0.070, 0.070, 0.0),
]
# pala: dos anillos aplanados (x, semiancho, semigrosor) y punta; girada 30 grados hacia fuera
PADDLE = dict(rings=[(0.560, 0.085, 0.026), (0.630, 0.080, 0.022)], z=0.72, tip=0.668, twist=30.0)
SNOUT_BASE = dict(c=(0.0, 1.045), rx=0.125, rz=0.115)
SNOUT = [  # y, z, rx, rz   (inclinado ~8 grados hacia arriba). S2 = base de la nariz (rosa desde aqui)
    (-0.268, 1.057, 0.097, 0.088),
    (-0.400, 1.078, 0.064, 0.060),
    (-0.462, 1.088, 0.051, 0.048),
]
SNOUT_TIP = (-0.500, 1.094)
LEG = [  # z, cx, cy, r
    (0.255, 0.140, 0.020, 0.116),   # L1 cadera / pliegue del gluteo
    (0.160, 0.135, 0.005, 0.105),   # L2 rodilla
    (0.075, 0.140, 0.000, 0.080),   # L3 tobillo
]
FOOT = dict(z=0.036, cx=0.145, cy=-0.045, half_len=0.105, half_w=0.065)
CROTCH = dict(inner=(0.036, 0.015, 0.286), center=(0.0, 0.015, 0.282))


def ring_pt(z, a, bf, bb, yc, k):
    t = ang(k)
    c, s = math.cos(t), math.sin(t)
    b = bf if s < 0 else bb
    x = 0.0 if abs(c) < 1e-9 else a * c
    return Vector((x, yc + b * s, z))


def head_front_y(x, z):
    """y de la cara (delante) para colocar la base del hocico sobre la cabeza."""
    u = 1 - (x / 0.225) ** 2 - ((z - 1.065) / 0.235) ** 2
    return 0.005 - 0.205 * math.sqrt(max(u, 0.04))


# ------------------------------------------------------------------ vertices objetivo
def build_targets():
    P.clear(); F.clear()
    for i, (z, a, bf, bb, yc) in enumerate(TORSO):
        for k in range(N):
            P[('T', i, k)] = ring_pt(z, a, bf, bb, yc, k)
    for i, (z, a, bf, bb, yc) in enumerate(HEAD):
        for k in range(N):
            P[('H', i, k)] = ring_pt(z, a, bf, bb, yc, k)
    # hombros: los 8 vertices del agujero forman el loop diagonal del deltoides
    for s in (1, -1):
        cols = (15, 0, 1) if s > 0 else (9, 8, 7)     # delante, lado, detras
        # orden j: 0 abajo (axila), 1 abajo-detras, 2 detras, 3 arriba-detras, 4 arriba, 5 arriba-delante,
        #          6 delante, 7 abajo-delante
        hole = [('T', 3, cols[1]), ('T', 3, cols[2]), ('T', 4, cols[2]), ('T', 5, cols[2]),
                ('T', 5, cols[1]), ('T', 5, cols[0]), ('T', 4, cols[0]), ('T', 3, cols[0])]
        S = SOCKET
        tl = math.radians(S['tilt'])
        c0 = Vector((s * S['c'][0], S['c'][1], S['c'][2]))
        e_up = Vector((-s * math.sin(tl), 0, math.cos(tl)))
        for j, key in enumerate(hole):
            al = math.radians(270 + 45 * j)
            P[key] = c0 + Vector((0, S['ry'] * math.cos(al), 0)) + e_up * (S['rz'] * math.sin(al))
        # anillos del brazo
        prev = hole
        for i, (x, z, ry, rz, tdeg) in enumerate(ARM):
            tl = math.radians(tdeg)
            e_up = Vector((-s * math.sin(tl), 0, math.cos(tl)))
            ring = []
            for j in range(8):
                al = math.radians(270 + 45 * j)
                key = ('A', s, i, j)
                P[key] = Vector((s * x, 0, z)) + Vector((0, ry * math.cos(al), 0)) + e_up * (rz * math.sin(al))
                ring.append(key)
            for j in range(8):
                jj = (j + 1) % 8
                F.append(((prev[j], prev[jj], ring[jj], ring[j]), FUR))
            prev = ring
        # pala: anillo aplanado y girado 30 grados, y tapa 2x2
        pd = PADDLE
        tw = math.radians(pd['twist'])
        n_ax = Vector((0, -math.cos(tw), math.sin(tw)))   # grosor
        w_ax = Vector((0, math.sin(tw), math.cos(tw)))    # ancho
        for pi, (px, hw, ht) in enumerate(pd['rings']):
            ring = []
            for j in range(8):
                al = math.radians(270 + 45 * j)
                key = ('P', s, pi, j)
                P[key] = Vector((s * px, 0, pd['z'])) - n_ax * (ht * math.cos(al)) + w_ax * (hw * math.sin(al))
                ring.append(key)
            for j in range(8):
                jj = (j + 1) % 8
                F.append(((prev[j], prev[jj], ring[jj], ring[j]), SKIN))
            prev = ring
        C = ('PC', s)
        P[C] = Vector((s * pd['tip'], 0, pd['z']))
        for j in (0, 2, 4, 6):
            F.append(((ring[j], ring[j + 1], ring[(j + 2) % 8], C), SKIN))
    # torso: bandas (sin los agujeros de los brazos)
    holes = {(3, 15), (3, 0), (4, 15), (4, 0), (3, 7), (3, 8), (4, 7), (4, 8)}
    for i in range(len(TORSO) - 1):
        for k in range(N):
            if (i, k) in holes:
                continue
            kk = (k + 1) % N
            m = LIGHT if (i in (0, 1) and k in (10, 11, 12, 13)) else FUR
            F.append(((('T', i, k), ('T', i, kk), ('T', i + 1, kk), ('T', i + 1, k)), m))
    # cuello (T5 -> H0) y cabeza
    for k in range(N):
        kk = (k + 1) % N
        F.append(((('T', 5, k), ('T', 5, kk), ('H', 0, kk), ('H', 0, k)), FUR))
    snout_holes = {(1, 11), (1, 12), (2, 11), (2, 12)}
    for i in range(len(HEAD) - 1):
        for k in range(N):
            if (i, k) in snout_holes:
                continue
            kk = (k + 1) % N
            m = FUR
            F.append(((('H', i, k), ('H', i, kk), ('H', i + 1, kk), ('H', i + 1, k)), m))
    # tapa del craneo: rejilla 4x4 sobre H4
    zt, at, bt = HEAD[4][0], HEAD[4][1], HEAD[4][2]
    def gkey(u, v):
        bmap = {(4, 4): 2, (3, 4): 3, (2, 4): 4, (1, 4): 5, (0, 4): 6, (0, 3): 7, (0, 2): 8, (0, 1): 9,
                (0, 0): 10, (1, 0): 11, (2, 0): 12, (3, 0): 13, (4, 0): 14, (4, 1): 15, (4, 2): 0, (4, 3): 1}
        if (u, v) in bmap:
            return ('H', 4, bmap[(u, v)])
        return ('HC', u, v)
    for u in (1, 2, 3):
        for v in (1, 2, 3):
            x = 0.62 * at * (u - 2) / 2 * 1.35
            y = 0.012 + 0.62 * bt * (v - 2) / 2 * 1.35
            r2 = (x / (at * 1.05)) ** 2 + ((y - 0.012) / (bt * 1.05)) ** 2
            z = zt + (CAP_TOP_Z - zt) * math.sqrt(max(1 - r2, 0.0)) * 1.0
            P[('HC', u, v)] = Vector((0.0 if u == 2 else x, y, z))
    for u in range(4):
        for v in range(4):
            F.append(((gkey(u, v), gkey(u + 1, v), gkey(u + 1, v + 1), gkey(u, v + 1)), FUR))
    # hocico: el agujero de la cara es el anillo de la base
    hole = [('H', 1, 12), ('H', 1, 13), ('H', 2, 13), ('H', 3, 13), ('H', 3, 12), ('H', 3, 11),
            ('H', 2, 11), ('H', 1, 11)]
    sb = SNOUT_BASE
    for j, key in enumerate(hole):
        ph = math.radians(270 + 45 * j)
        x = sb['rx'] * math.cos(ph)
        z = sb['c'][1] + sb['rz'] * math.sin(ph)
        P[key] = Vector((0.0 if abs(x) < 1e-9 else x, head_front_y(x, z), z))
    prev = hole
    for i, (y, z, rx, rz) in enumerate(SNOUT):
        ring = []
        for j in range(8):
            ph = math.radians(270 + 45 * j)
            x = rx * math.cos(ph)
            P[('S', i, j)] = Vector((0.0 if abs(x) < 1e-9 else x, y, z + rz * math.sin(ph)))
            ring.append(('S', i, j))
        for j in range(8):
            jj = (j + 1) % 8
            m = SKIN if i == 2 else (LIGHT if j in (6, 7, 0, 1) else FUR)
            F.append(((prev[j], prev[jj], ring[jj], ring[j]), m))
        prev = ring
    C = ('SC',)
    P[C] = Vector((0, SNOUT_TIP[0], SNOUT_TIP[1]))
    for j in (0, 2, 4, 6):
        F.append(((prev[j], prev[j + 1], prev[(j + 2) % 8], C), SKIN))
    # entrepierna: rejilla 6x2 bajo T0; columnas c=0..6 (x de -X a +X), filas r=0..2 (delante a detras)
    def bkey(c, r):
        if r == 1 and c in (0, 6):
            return ('T', 0, 0 if c == 6 else 8)
        if r == 0:
            return ('T', 0, {0: 9, 1: 10, 2: 11, 3: 12, 4: 13, 5: 14, 6: 15}[c])
        if r == 2:
            return ('T', 0, {0: 7, 1: 6, 2: 5, 3: 4, 4: 3, 5: 2, 6: 1}[c])
        return ('B', c)
    ci = CROTCH['inner']
    P[('B', 4)] = Vector(ci)
    P[('B', 2)] = Vector((-ci[0], ci[1], ci[2]))
    P[('B', 3)] = Vector(CROTCH['center'])
    for c in (2, 3):
        for r in (0, 1):
            F.append(((bkey(c, r), bkey(c + 1, r), bkey(c + 1, r + 1), bkey(c, r + 1)), FUR))
    # piernas
    for s in (1, -1):
        c0, c1, c2 = (4, 5, 6) if s > 0 else (2, 1, 0)
        # j: 0 interior, 1 int-delante, 2 delante, 3 ext-delante, 4 exterior, 5 ext-detras, 6 detras, 7 int-detras
        hole = [bkey(c0, 1), bkey(c0, 0), bkey(c1, 0), bkey(c2, 0), bkey(c2, 1), bkey(c2, 2), bkey(c1, 2), bkey(c0, 2)]
        prev = hole
        for i, (z, cx, cy, r) in enumerate(LEG):
            ring = []
            for j in range(8):
                be = math.radians(180 + 45 * j)
                P[('L', s, i, j)] = Vector((s * (cx + r * math.cos(be)), cy + r * math.sin(be), z))
                ring.append(('L', s, i, j))
            for j in range(8):
                jj = (j + 1) % 8
                F.append(((prev[j], prev[jj], ring[jj], ring[j]), FUR))
            prev = ring
        ft = FOOT
        ring = []
        for j in range(8):
            be = math.radians(180 + 45 * j)
            P[('F', s, j)] = Vector((s * (ft['cx'] + ft['half_w'] * math.cos(be)),
                                     ft['cy'] + ft['half_len'] * math.sin(be), ft['z']))
            ring.append(('F', s, j))
        for j in range(8):
            jj = (j + 1) % 8
            F.append(((prev[j], prev[jj], ring[jj], ring[j]), FUR))
        C = ('FC', s)
        P[C] = Vector((s * ft['cx'], ft['cy'], 0.0))
        for j in (0, 2, 4, 6):
            F.append(((ring[j], ring[j + 1], ring[(j + 2) % 8], C), SKIN))
    return P, F


# ------------------------------------------------------------------ jaula, ajuste y malla final
def build_cage_mesh(name='tento_body_cage'):
    used = {k for f, m in F for k in f}
    keys = [k for k in P if k in used]          # fuera los centros de los agujeros
    idx = {k: i for i, k in enumerate(keys)}
    me = bpy.data.meshes.new(name)
    me.from_pydata([P[k] for k in keys], [], [tuple(idx[k] for k in f) for f, m in F])
    mats = get_mats()
    for k in ('pal_mole_fur', 'pal_mole_fur_light', 'pal_mole_skin'):
        me.materials.append(mats[k])                # los huecos antes que los indices
    for poly, (f, m) in zip(me.polygons, F):
        poly.material_index = m
    bm = bmesh.new(); bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.to_mesh(me); bm.free()
    old = bpy.data.objects.get(name)
    if old:
        bpy.data.objects.remove(old, do_unlink=True)
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob, keys


def fit_cage(ob, iters=5, gain=0.9):
    """Mueve la jaula para que la superficie limite pase por los objetivos (los n primeros vertices
    del Subsurf son los limites de los vertices de la jaula)."""
    me = ob.data
    tgt = [v.co.copy() for v in me.vertices]
    mod = ob.modifiers.get('fit') or ob.modifiers.new('fit', 'SUBSURF')
    mod.levels = 1; mod.use_limit_surface = True
    err = 0
    for it in range(iters):
        dg = bpy.context.evaluated_depsgraph_get(); dg.update()
        ev = ob.evaluated_get(dg); em = ev.to_mesh()
        err = 0
        for i, v in enumerate(me.vertices):
            d = tgt[i] - em.vertices[i].co
            err = max(err, d.length)
            v.co += d * gain
            if abs(tgt[i].x) < 1e-9:
                v.co.x = 0.0
        ev.to_mesh_clear(); me.update()
    print('fit err max', round(err, 4))
    return ob


def finalize(cage, name='tento_body'):
    mod = cage.modifiers.get('fit')
    mod.levels = 1
    dg = bpy.context.evaluated_depsgraph_get(); dg.update()
    me = bpy.data.meshes.new_from_object(cage.evaluated_get(dg))
    bm = bmesh.new(); bm.from_mesh(me)
    # plantas planas y pies en z = 0
    for v in bm.verts:
        if v.co.z < 0.012 and abs(v.co.x) > 0.05:
            v.co.z = 0.0
    zmin = min(v.co.z for v in bm.verts)
    for v in bm.verts:
        v.co.z -= zmin
        if abs(v.co.x) < 1e-5:
            v.co.x = 0.0
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.to_mesh(me); bm.free()
    for p in me.polygons:
        p.use_smooth = True
    old = bpy.data.objects.get(name)
    if old:
        bpy.data.objects.remove(old, do_unlink=True)
    me.name = name
    ob = bpy.data.objects.new(name, me)
    coll = bpy.data.collections.get('tento_v2_block')
    (coll or bpy.context.scene.collection).objects.link(ob)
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
    return {k: _mat(k, h, 0.4 if k == 'pal_stick_metal' else 0.75, 0.6 if k == 'pal_stick_metal' else 0.0)
            for k, h in PAL.items()}


def stats(ob):
    me = ob.data
    bm = bmesh.new(); bm.from_mesh(me)
    nm = sum(1 for e in bm.edges if not e.is_manifold)
    val = {}
    for v in bm.verts:
        val[len(v.link_edges)] = val.get(len(v.link_edges), 0) + 1
    bm.free()
    return dict(verts=len(me.vertices), faces=len(me.polygons),
                ngons=sum(1 for p in me.polygons if len(p.vertices) > 4),
                tris=sum(len(p.vertices) - 2 for p in me.polygons), non_manifold=nm, valence=val)


def build_body():
    build_targets()
    cage, keys = build_cage_mesh()
    fit_cage(cage)
    ob = finalize(cage)
    print('materiales', [m.name for m in ob.data.materials])   # heredados de la jaula, con sus indices
    cage.hide_set(True); cage.hide_render = True
    return ob, cage
