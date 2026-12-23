# Tento v2 (direccion A) - T-021.A1b - paso 2: piezas rigidas reajustadas al cuerpo nuevo.
# Requiere `tento_body` (paso 1) y las funciones del paso 1 (get_mats). Coordenadas de mundo, origen
# de cada objeto en (0,0,0). Presupuesto: ~1.000 triangulos entre todas (total <= 4.000 sin la vara).
import bpy, bmesh, math
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

COLL = bpy.data.collections.get('tento_v2_block') or bpy.data.collections.new('tento_v2_block')
MATS = get_mats()


def new_obj(name, bm, mat_names, smooth=True):
    old = bpy.data.objects.get(name)
    if old:
        bpy.data.objects.remove(old, do_unlink=True)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me); bm.free()
    for m in mat_names:
        me.materials.append(MATS[m])
    for p in me.polygons:
        p.use_smooth = smooth
    ob = bpy.data.objects.new(name, me)
    COLL.objects.link(ob)
    return ob


def lathe(bm, prof, segs, band_mats, open_last=False):
    """Revoluciona un perfil [(r, z)...] alrededor de +Z. r=0 en un extremo = polo (abanico)."""
    rings = []
    for r, z in prof:
        if r < 1e-7:
            rings.append([bm.verts.new((0, 0, z))])
        else:
            rings.append([bm.verts.new((r * math.cos(2 * math.pi * i / segs), r * math.sin(2 * math.pi * i / segs), z))
                          for i in range(segs)])
    faces = []
    for k in range(len(prof) - 1):
        A, B = rings[k], rings[k + 1]
        for i in range(segs):
            j = (i + 1) % segs
            if len(A) == 1:
                f = bm.faces.new((A[0], B[i], B[j]))
            elif len(B) == 1:
                f = bm.faces.new((A[j], A[i], B[0]))
            else:
                f = bm.faces.new((A[i], A[j], B[j], B[i]))
            f.material_index = band_mats[k]
            faces.append(f)
    return rings, faces


def xform(bm, M, verts=None):
    bmesh.ops.transform(bm, matrix=M, verts=verts if verts is not None else bm.verts[:])


def body_bvh():
    ob = bpy.data.objects['tento_body']
    return BVHTree.FromObject(ob, bpy.context.evaluated_depsgraph_get())


def frame_from_z(d):
    """Matriz 4x4 que lleva +Z a la direccion d."""
    return Vector((0, 0, 1)).rotation_difference(d.normalized()).to_matrix().to_4x4()


def frame_upright(n):
    """Marco con +Z = n, +X horizontal (tangente) y +Y hacia arriba sobre la superficie."""
    n = n.normalized()
    x = Vector((0, 0, 1)).cross(n).normalized()
    y = n.cross(x).normalized()
    return Matrix((x, y, n)).transposed().to_4x4()


# ------------------------------------------------------------------ ojos, catchlight, parpados y mejillas
EYE_R = 0.0425            # O 0,085
PUPIL_R = 0.021           # O 0,042
EYE = dict(azim=47.0, z=1.135, sink=0.010, gaze_in=12.0, gaze_up=5.0,
           lid_cover=0.12, lid_tilt=4.0,
           cheek=dict(drop=0.054, half_w=0.058, half_h=0.042, out=0.031, sink=0.012))


def eye_frames(bvh):
    out = []
    for s in (1, -1):
        a = math.radians(EYE['azim'])
        d = Vector((s * math.sin(a), -math.cos(a), 0))
        hit = bvh.ray_cast(Vector((0, 0.0, EYE['z'])) + d * 0.05, d)
        loc, nrm = hit[0], hit[1]
        center = loc - nrm * EYE['sink']
        gi, gu = math.radians(EYE['gaze_in']), math.radians(EYE['gaze_up'])
        gaze = Vector((-s * math.sin(gi), -math.cos(gi), math.tan(gu))).normalized()
        out.append((s, center, nrm, gaze))
    return out


def make_eyes(bvh):
    objs = []
    for s, center, nrm, gaze in eye_frames(bvh):
        S = 'L' if s > 0 else 'R'
        # ojo: polo en la mirada; el anillo de 29,6 grados es el borde exacto de la pupila
        pa = math.degrees(math.asin(PUPIL_R / EYE_R))
        polar = [0, pa, 62, 105, 150]                       # abierto por detras, dentro de la cabeza
        prof = [(EYE_R * math.sin(math.radians(t)), EYE_R * math.cos(math.radians(t))) for t in polar]
        bm = bmesh.new()
        lathe(bm, prof, 10, [1, 0, 0, 0])
        # catchlight (pal_cream) arriba y hacia fuera de la pupila, pegado a la superficie
        up = (Vector((0, 0, 1)) - gaze * gaze.z).normalized()
        side = gaze.cross(up).normalized()
        xform(bm, Matrix.Translation(center) @ frame_from_z(gaze))
        cl_c = center + (gaze * math.cos(math.radians(14)) + (up * 0.75 + side * (-s) * 0.66).normalized() * math.sin(math.radians(14))).normalized() * (EYE_R + 0.0012)
        h = 0.0062
        q = [bm.verts.new(cl_c + up * h), bm.verts.new(cl_c - side * h), bm.verts.new(cl_c - up * h), bm.verts.new(cl_c + side * h)]
        f = bm.faces.new(q)
        f.material_index = 2
        bm.normal_update()
        if f.normal.dot(gaze) < 0:
            f.normal_flip()
        objs.append(new_obj(f'tento_eye.{S}', bm, ['pal_cream', 'pal_mole_eye', 'pal_cream']))
        # parpado: casquete de pelaje sobre el ojo, borde horizontal (esquina exterior 4 grados mas baja)
        RL = EYE_R + 0.0035
        h_cut = EYE_R - 2 * EYE_R * EYE['lid_cover']             # altura del borde sobre el centro
        t_cut = math.degrees(math.acos(h_cut / RL))
        prof = [(0, RL), (RL * math.sin(math.radians(t_cut * 0.55)), RL * math.cos(math.radians(t_cut * 0.55))),
                (RL * math.sin(math.radians(t_cut)), h_cut)]
        bm = bmesh.new()
        lathe(bm, prof, 8, [0, 0])
        # gira hacia fuera para que el borde baje en la esquina exterior y lo lleva al ojo
        xform(bm, Matrix.Translation(center) @ Matrix.Rotation(math.radians(s * EYE['lid_tilt']), 4, 'Y'))
        objs.append(new_obj(f'tento_lid.{S}', bm, ['pal_mole_fur']))
    return objs


def make_cheeks(bvh):
    """Mejillas de pelaje bajo cada ojo (empujan el parpado inferior: ojo sonriente). Rigidas a `head`."""
    bm = bmesh.new()
    for s, center, nrm, gaze in eye_frames(bvh):
        b2 = bmesh.new()
        prof = [(0, 1.0), (0.80, 0.62), (1.0, -0.15)]
        lathe(b2, prof, 8, [0, 0, 0])
        # cupula aplastada: ancho 0,12, alto 0,09, saliente 0,03 sobre la piel, centrada 0,07 bajo el
        # centro del ojo: su borde de arriba queda por delante del 10 % de abajo del ojo
        C = EYE['cheek']
        hit = bvh.find_nearest(center + Vector((0, 0, -C['drop'])))
        base, n = hit[0], hit[1]
        M = Matrix.Translation(base - n * C['sink']) @ frame_upright(n) @ \
            Matrix.Diagonal((C['half_w'], C['half_h'], C['out'] + C['sink'], 1))
        xform(b2, M)
        me = bpy.data.meshes.new('_tmp'); b2.to_mesh(me); b2.free(); bm.from_mesh(me); bpy.data.meshes.remove(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return new_obj('tento_cheeks', bm, ['pal_mole_fur'])


# ------------------------------------------------------------------ casco
def helmet_profile():
    dome = [(0.0, 0.172), (0.110, 0.160), (0.178, 0.122), (0.214, 0.076)]
    return dome + [(0.224, 0.040), (0.226, 0.002), (0.214, -0.008), (0.196, -0.002)]
# bandas: cupula x3, pared baja, FRANJA crema (0,04), canto, bajo
HELMET_BANDS = [0, 0, 0, 0, 1, 0, 0]
HELMET = dict(tilt=-18.0, y=0.055, segs=14)


def build_helmet_bm():
    bm = bmesh.new()
    prof = helmet_profile()
    lathe(bm, prof, HELMET['segs'], HELMET_BANDS)
    # nervio central crema de delante atras sobre la cupula (3 caras visibles)
    path = []
    outer = prof[:5]
    for r, z in reversed(outer):
        path.append((-r, z))
    for r, z in outer[1:]:
        path.append((r, z))
    rows = []
    for i, (y, z) in enumerate(path):
        a = path[max(i - 1, 0)]; b = path[min(i + 1, len(path) - 1)]
        t = Vector((b[0] - a[0], b[1] - a[1])).normalized()
        n = Vector((t.y, -t.x))
        if n.dot(Vector((y, z - 0.03))) < 0:
            n = -n
        base = Vector((y, z))
        w_out, w_in = 0.018, 0.011
        rows.append([bm.verts.new((-w_out, *(base - n * 0.006))), bm.verts.new((-w_in, *(base + n * 0.009))),
                     bm.verts.new((w_in, *(base + n * 0.009))), bm.verts.new((w_out, *(base - n * 0.006)))])
    for k in range(len(rows) - 1):
        A, B = rows[k], rows[k + 1]
        for i in range(3):
            f = bm.faces.new((A[i], A[i + 1], B[i + 1], B[i])); f.material_index = 1
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return bm


def place_helmet(bvh, clearance=0.006):
    """Baja el casco (inclinado 18 grados hacia atras) hasta que se apoya en el craneo."""
    bm0 = build_helmet_bm()
    pts = [v.co.copy() for v in bm0.verts]
    bm0.free()
    R = Matrix.Rotation(math.radians(HELMET['tilt']), 4, 'X')
    best = None
    z = 1.40
    while z > 1.0:
        M = Matrix.Translation((0, HELMET['y'], z)) @ R
        ok = True
        for p in pts:
            q = M @ p
            hit = bvh.find_nearest(q)
            if hit[0] is None:
                continue
            d = (q - hit[0]).dot(hit[1])
            if d < clearance:
                ok = False; break
        if not ok:
            break
        best = z
        z -= 0.004
    M = Matrix.Translation((0, HELMET['y'], best)) @ R
    bm = build_helmet_bm()
    xform(bm, M)
    return new_obj('tento_helmet', bm, ['pal_helmet', 'pal_cream']), best


# ------------------------------------------------------------------ chaleco (sale de la topologia del cuerpo)
VEST = dict(z_hem=0.495, z_stripe=0.560, gap=0.017, edge_gap=0.004, drop_rings=(0.597,))


def make_vest():
    body = bpy.data.objects['tento_body']
    bm = bmesh.new(); bm.from_mesh(body.data)
    bm.verts.ensure_lookup_table()
    S = SOCKET
    tl = math.radians(S['tilt'])

    def arm_side(p):
        s = 1 if p.x > 0 else -1
        c0 = Vector((s * S['c'][0], S['c'][1], S['c'][2]))
        n = Vector((s * math.cos(tl), 0, math.sin(tl)))
        return (p - c0).dot(n) > 0.015
    zt = TORSO[5][0] + 0.03
    keep = []
    for f in bm.faces:
        vs = [v.co for v in f.verts]
        if all(v.z >= VEST['z_hem'] - 1e-3 for v in vs) and all(v.z <= zt for v in vs) and \
           not arm_side(f.calc_center_median()) and f.calc_center_median().z < TORSO[5][0] + 0.012:
            keep.append(f)
    keep_set = set(keep)
    dele = [f for f in bm.faces if f not in keep_set]
    bmesh.ops.delete(bm, geom=dele, context='FACES')
    loose = [v for v in bm.verts if not v.link_faces]
    bmesh.ops.delete(bm, geom=loose, context='VERTS')
    # quitar un anillo intermedio (sin tocar el contorno): menos triangulos, la forma no cambia
    for zr in VEST['drop_rings']:
        ring = [e for e in bm.edges if not e.is_boundary and all(abs(v.co.z - zr) < 0.012 for v in e.verts)
                and abs(e.verts[0].co.z - e.verts[1].co.z) < 0.01]
        if ring:
            bmesh.ops.dissolve_edges(bm, edges=ring, use_verts=True)
    bm.normal_update()
    bnd = set(v for e in bm.edges if e.is_boundary for v in e.verts)
    near = set(n for v in bnd for e in v.link_edges for n in e.verts) - bnd
    off = {}
    for v in bm.verts:
        g = VEST['edge_gap'] if v in bnd else (VEST['gap'] * 0.8 if v in near else VEST['gap'])
        off[v] = v.normal * g
    for v, o in off.items():
        v.co += o
    for f in bm.faces:
        f.material_index = 1 if f.calc_center_median().z < VEST['z_stripe'] else 0
    ng = [f for f in bm.faces if len(f.verts) > 4]
    print('vest ngons', len(ng))
    return new_obj('tento_vest', bm, ['pal_vest', 'pal_cream'])


# ------------------------------------------------------------------ carcaj, correa y banderitas
QUIVER = dict(mouth=(0.190, 0.812), tilt=15.0, length=0.36, r=0.058)
FLAGS = dict(angles=(8.0, 20.0, 32.0), tops=(1.405, 1.300, 1.195), cloth_w=0.140, cloth_h=0.105, mast_r=0.0075)


def quiver_frame(bvh):
    mx, mz = QUIVER['mouth']
    ang = math.radians(QUIVER['tilt'])
    axis = Vector((math.sin(ang), 0, math.cos(ang)))
    mouth = Vector((mx, 0, mz))
    base = mouth - axis * QUIVER['length']
    vest = bpy.data.objects['tento_vest']
    vb = BVHTree.FromObject(vest, bpy.context.evaluated_depsgraph_get())
    # apoyado en la espalda (sobre el chaleco): y = espalda + radio
    def back_y(p):
        hits = [h for h in (vb.ray_cast(Vector((p.x, -0.2, p.z)), Vector((0, 1, 0))),
                            bvh.ray_cast(Vector((p.x, 0.0, p.z)), Vector((0, 1, 0)))) if h[0] is not None]
        ys = []
        for h in hits:
            ys.append(h[0].y)
        return max(ys)
    y = max(back_y(base), back_y(base + axis * 0.5 * QUIVER['length']), back_y(mouth - axis * 0.04)) + QUIVER['r'] + 0.006
    mouth.y = y; base.y = y
    return base, mouth, axis


def make_quiver(bvh):
    base, mouth, axis = quiver_frame(bvh)
    L = QUIVER['length']; r = QUIVER['r']
    prof = [(0.0, 0.0), (r * 0.80, 0.0), (r * 0.93, 0.05), (r, L * 0.55), (r * 1.08, L), (r * 0.86, L - 0.002), (r * 0.70, L - 0.05)]
    bm = bmesh.new()
    lathe(bm, prof, 8, [0] * 6)
    M = Matrix.Translation(base) @ frame_from_z(axis)
    xform(bm, M)
    # correa: bandolera del hombro izquierdo a la cadera derecha, sobre el chaleco
    vest = bpy.data.objects['tento_vest']
    vb = BVHTree.FromObject(vest, bpy.context.evaluated_depsgraph_get())
    top = Vector((0.125, 0, 0.84)); low = Vector((-0.27, 0, 0.545))
    u = (top - low).normalized(); c = (top + low) * 0.5
    Y = Vector((0, 1, 0))
    n_pl = u.cross(Y).normalized()
    pts, nrms = [], []
    nseg = 16
    for i in range(nseg):
        a = 2 * math.pi * i / nseg
        d = u * math.cos(a) + Y * math.sin(a)
        h1 = vb.ray_cast(c + d * 0.6, -d)            # desde fuera hacia dentro: primera cara del chaleco
        h2 = bvh.ray_cast(c + d * 0.6, -d)
        cand = [h for h in (h1, h2) if h[0] is not None]
        h = min(cand, key=lambda h: h[3])
        pts.append(h[0]); nrms.append(h[1])
    rows = []
    w = 0.042
    for i in range(nseg):
        p, n = pts[i], nrms[i]
        rows.append((bm.verts.new(p + n_pl * w / 2 + n * 0.003), bm.verts.new(p + n * 0.010),
                     bm.verts.new(p - n_pl * w / 2 + n * 0.003)))
    for i in range(nseg):
        j = (i + 1) % nseg
        for k in range(2):
            bm.faces.new((rows[i][k], rows[j][k], rows[j][k + 1], rows[i][k + 1]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    # normales de la correa hacia fuera
    for f in bm.faces:
        cc = f.calc_center_median()
        hit = bvh.find_nearest(cc)
        if hit[0] is not None and f.normal.dot(cc - hit[0]) < 0 and len(f.verts) == 4 and (cc - base).length > 0.12:
            pass
    return new_obj('tento_quiver', bm, ['pal_curb']), base, mouth, axis


def make_flags(mouth, axis):
    """3 banderitas en abanico (+-12 grados alrededor de 20), tela de cara a la espalda, escalonadas en
    altura para que no se crucen ni se tapen a camara de juego."""
    out = []
    for k, (a_deg, ztop) in enumerate(zip(FLAGS['angles'], FLAGS['tops'])):
        a = math.radians(a_deg)
        d = Vector((math.sin(a), 0, math.cos(a)))
        start = mouth - axis * 0.10                       # nace dentro del carcaj
        t = (ztop - start.z) / d.z
        top = start + d * t
        bm = bmesh.new()
        # mastil: prisma de 4 lados
        r = FLAGS['mast_r']
        ring0 = [bm.verts.new(start + Vector((r * math.cos(q), r * math.sin(q), 0))) for q in (0.785, 2.356, 3.927, 5.498)]
        ring1 = [bm.verts.new(top + Vector((r * math.cos(q), r * math.sin(q), 0.0))) for q in (0.785, 2.356, 3.927, 5.498)]
        for i in range(4):
            j = (i + 1) % 4
            bm.faces.new((ring0[i], ring0[j], ring1[j], ring1[i])).material_index = 0
        bm.faces.new(ring1).material_index = 0
        # tela: triangulo de 0,14 x 0,105 hacia fuera (+X), con 4 mm de grosor (cerrado)
        w, h = FLAGS['cloth_w'], FLAGS['cloth_h']
        p0 = top + Vector((0.004, 0, -0.006)); p1 = p0 + Vector((0, 0, -h)); p2 = p0 + Vector((w, 0, -h * 0.5))
        A = [bm.verts.new(p + Vector((0, -0.002, 0))) for p in (p0, p1, p2)]
        B = [bm.verts.new(p + Vector((0, 0.002, 0))) for p in (p0, p1, p2)]
        cl = [bm.faces.new(A), bm.faces.new(B[::-1])]
        for i in range(3):
            j = (i + 1) % 3
            cl.append(bm.faces.new((A[i], A[j], B[j], B[i])))
        for f in cl:
            f.material_index = 1
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
        out.append(new_obj(f'tento_flag_{k + 1}', bm, ['pal_stick_wood', 'pal_flag_cloth']))
    return out


# ------------------------------------------------------------------ garras (4 por pala, 0,04 m, separadas)
def make_claws(bvh):
    out = []
    pd = PADDLE
    tw = math.radians(pd['twist'])
    w_ax = Vector((0, math.sin(tw), math.cos(tw)))
    n_ax = Vector((0, -math.cos(tw), math.sin(tw)))
    for s, S in ((1, 'L'), (-1, 'R')):
        bm = bmesh.new()
        # en fila a lo ancho de la punta, apuntando hacia delante con un abanico suave
        for o in (-0.060, -0.020, 0.020, 0.060):
            br = math.radians(16 * o / 0.06)
            d = (Vector((s, 0, 0)) * math.cos(br) + w_ax * math.sin(br)).normalized()
            start = Vector((s * 0.80, 0, pd['z'])) + w_ax * o
            hit = bvh.ray_cast(start, Vector((-s, 0, 0)))
            if hit[0] is None:
                continue
            base = hit[0] - d * 0.010
            tip = base + d * 0.042
            side = d.cross(n_ax).normalized()
            rb = 0.0115
            vs = [bm.verts.new(base + n_ax * rb), bm.verts.new(base + side * rb),
                  bm.verts.new(base - n_ax * rb), bm.verts.new(base - side * rb)]
            t = bm.verts.new(tip)
            for i in range(4):
                bm.faces.new((vs[i], vs[(i + 1) % 4], t))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
        out.append(new_obj(f'tento_claws.{S}', bm, ['pal_cream']))
    return out


def tris(ob):
    return sum(len(p.vertices) - 2 for p in ob.data.polygons)
