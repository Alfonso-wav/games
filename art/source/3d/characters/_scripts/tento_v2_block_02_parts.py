# Tento v2 (direccion A) - T-021.1 - paso 2: piezas rigidas (ojos, parpados, casco, chaleco, carcaj,
# banderitas, vara, garras). Requiere `tento_body` ya creado (paso 1). Todo en coordenadas de mundo,
# origen de cada objeto en (0,0,0), sin transformaciones pendientes.
import bpy, bmesh, math
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

COLL = bpy.data.collections.get('tento_v2_block') or bpy.data.collections.new('tento_v2_block')
if COLL.name not in bpy.context.scene.collection.children:
    bpy.context.scene.collection.children.link(COLL)
MATS = get_mats()


def new_obj(name, bm, mat_names, smooth=True):
    old = bpy.data.objects.get(name)
    if old:
        bpy.data.objects.remove(old, do_unlink=True)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for m in mat_names:
        me.materials.append(MATS[m])
    for p in me.polygons:
        p.use_smooth = smooth
    ob = bpy.data.objects.new(name, me)
    COLL.objects.link(ob)
    return ob


def lathe(bm, prof, segs, band_mats, x_scale=1.0):
    """Revoluciona un perfil [(r, z)...] alrededor de Z. band_mats[k] = material de la banda k."""
    rings = []
    for r, z in prof:
        if r < 1e-6:
            rings.append([bm.verts.new((0, 0, z))])
        else:
            rings.append([bm.verts.new((r * math.cos(2 * math.pi * i / segs) * x_scale,
                                        r * math.sin(2 * math.pi * i / segs), z)) for i in range(segs)])
    for k in range(len(prof) - 1):
        A, B = rings[k], rings[k + 1]
        for i in range(segs):
            j = (i + 1) % segs
            if len(A) == 1:
                f = bm.faces.new((A[0], B[j], B[i]))
            elif len(B) == 1:
                f = bm.faces.new((A[i], A[j], B[0]))
            else:
                f = bm.faces.new((A[i], A[j], B[j], B[i]))
            f.material_index = band_mats[k]
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])


def xform(bm, M):
    bmesh.ops.transform(bm, matrix=M, verts=bm.verts[:])


def body_bvh():
    ob = bpy.data.objects['tento_body']
    return BVHTree.FromObject(ob, bpy.context.evaluated_depsgraph_get())


# ------------------------------------------------------------------ ojos y parpados
def make_eyes(bvh):
    """Ojo = esfera (blanco pal_cream) con la pupila pal_mole_eye en el polo que mira. Parpado de
    pelaje: casquete de esfera con espesor, pivote en el centro del ojo (hueso lid.L/R)."""
    out = []
    R, RL = 0.035, 0.0385
    for s, S in ((1, 'L'), (-1, 'R')):
        o = Vector((0, -0.07, 1.12))
        d = Vector((s * 0.55, -0.78, 0.22)).normalized()
        hit = bvh.ray_cast(o, d)
        loc, nrm = hit[0], hit[1]
        center = loc + nrm * 0.004
        gaze = Vector((s * 0.34, -0.93, 0.10)).normalized()
        up = (Vector((0, 0, 1)) - gaze * gaze.z).normalized()
        # ojo
        bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=10, v_segments=6, radius=R)
        for f in bm.faces:
            f.material_index = 1 if f.calc_center_median().z > 0.8 * R else 0
        xform(bm, Matrix.Translation(center) @ Vector((0, 0, 1)).rotation_difference(gaze).to_matrix().to_4x4())
        out.append(new_obj(f'tento_eye.{S}', bm, ['pal_cream', 'pal_mole_eye']))
        # parpado
        bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=10, v_segments=8, radius=RL)
        bm.faces.ensure_lookup_table()
        dele = [f for f in bm.faces if f.calc_center_median().z < RL * math.cos(math.radians(46))]
        bmesh.ops.delete(bm, geom=dele, context='FACES')
        bm.normal_update()
        bmesh.ops.solidify(bm, geom=bm.faces[:], thickness=-0.006)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
        xform(bm, Matrix.Translation(center) @ Vector((0, 0, 1)).rotation_difference(up).to_matrix().to_4x4())
        out.append(new_obj(f'tento_lid.{S}', bm, ['pal_mole_fur']))
    return out


# ------------------------------------------------------------------ casco
import math as _m
_dome = [(0.222 * _m.cos(_m.radians(t)), 0.06 + 0.156 * _m.sin(_m.radians(t))) for t in (18, 36, 54, 72, 90)]
HELMET_PROF = [(0.0, 0.006), (0.192, 0.006), (0.226, 0.0), (0.229, 0.020), (0.222, 0.060)] + _dome
# bandas: 0 base, 1 canto, 2 pared baja, 3 FRANJA crema (z 0,02-0,06), resto cupula; indice 0 naranja, 1 crema
HELMET_BANDS = [0, 0, 0, 1] + [0] * 5


def make_helmet(center=(0, 0.02, 1.165), tilt_deg=-18.0, segs=16):
    bm = bmesh.new()
    lathe(bm, HELMET_PROF, segs, HELMET_BANDS)
    n_cup = len(bm.faces)
    # nervio central de delante atras (crema): sigue el arco del perfil exterior en el plano YZ
    outer = HELMET_PROF[2:]
    path = [(-r, z) for r, z in outer] + [(r, z) for r, z in reversed(outer[:-1])]
    rows = []
    for i, (y, z) in enumerate(path):
        a = path[max(i - 1, 0)]
        b = path[min(i + 1, len(path) - 1)]
        t = Vector((b[0] - a[0], b[1] - a[1]))
        n = Vector((t.y, -t.x)).normalized()
        if n.dot(Vector((y, z - 0.06))) < 0:
            n = -n
        base = Vector((y, z))
        w_out, w_in = 0.017, 0.010
        rows.append([bm.verts.new((-w_out, *(base - n * 0.007))), bm.verts.new((-w_in, *(base + n * 0.010))),
                     bm.verts.new((w_in, *(base + n * 0.010))), bm.verts.new((w_out, *(base - n * 0.007)))])
    rib = []
    for k in range(len(rows) - 1):
        A, B = rows[k], rows[k + 1]
        for i in range(3):
            f = bm.faces.new((A[i], A[i + 1], B[i + 1], B[i]))
            f.material_index = 1
            rib.append(f)
    # cerrar el nervio por debajo (queda dentro del casco) para que la malla sea cerrada
    for k in range(len(rows) - 1):
        A, B = rows[k], rows[k + 1]
        f = bm.faces.new((A[0], B[0], B[3], A[3]))
        f.material_index = 1
        rib.append(f)
    for r in (rows[0], rows[-1]):
        f = bm.faces.new((r[0], r[1], r[2], r[3]))
        f.material_index = 1
        rib.append(f)
    M = Matrix.Translation(center) @ Matrix.Rotation(math.radians(tilt_deg), 4, 'X')
    xform(bm, M)
    bm.normal_update()
    c0 = Vector(center) + Vector((0, 0, 0.0))
    bmesh.ops.recalc_face_normals(bm, faces=rib)
    return new_obj('tento_helmet', bm, ['pal_helmet', 'pal_cream'])


# ------------------------------------------------------------------ chaleco
def torso_profile(bvh, zs):
    prof = {}
    for z in zs:
        yf = bvh.ray_cast(Vector((0, 0, z)), Vector((0, -1, 0)))[3]
        yb = bvh.ray_cast(Vector((0, 0, z)), Vector((0, 1, 0)))[3]
        yc = (yb - yf) / 2
        zz = min(z, 0.585)
        a = bvh.ray_cast(Vector((0, yc, zz)), Vector((1, 0, 0)))[3]
        if z > 0.585:
            a *= 1 - 1.0 * (z - 0.585)
        prof[z] = (a, yc, (yf + yb) / 2)
    return prof


def ring_point(bvh, prof, z, phi, margin):
    """Punto sobre la superficie del torso (con margen) a altura z y angulo phi (0 = +x, 90 = +y).
    Radio por rayo contra el cuerpo; en la zona de los brazos (z alto, de lado) se usa la elipse."""
    zs = sorted(prof)
    zi = min(max(z, zs[0]), zs[-1])
    for k in range(len(zs) - 1):
        if zs[k] <= zi <= zs[k + 1]:
            t = (zi - zs[k]) / (zs[k + 1] - zs[k])
            a = prof[zs[k]][0] * (1 - t) + prof[zs[k + 1]][0] * t
            yc = prof[zs[k]][1] * (1 - t) + prof[zs[k + 1]][1] * t
            b = prof[zs[k]][2] * (1 - t) + prof[zs[k + 1]][2] * t
            break
    c, sn = math.cos(phi), math.sin(phi)
    # radio de la elipse en esa direccion
    r_ell = 1.0 / math.sqrt((c / a) ** 2 + (sn / b) ** 2)
    r = r_ell
    if not (z > 0.60 and abs(c) > 0.55):
        hit = bvh.ray_cast(Vector((0, yc, z)), Vector((c, sn, 0)))
        if hit[0] is not None and hit[3] < 0.42:
            r = hit[3]
    return Vector((c * (r + margin), yc + sn * (r + margin), z))


def make_vest(bvh, segs=20, margin=0.016):
    zs = [0.47, 0.51, 0.555, 0.60, 0.66, 0.715, 0.765]
    prof = torso_profile(bvh, zs)
    bm = bmesh.new()
    rings = []
    for z in zs:
        rings.append([bm.verts.new(ring_point(bvh, prof, z, 2 * math.pi * i / segs, margin)) for i in range(segs)])
    for k in range(len(zs) - 1):
        for i in range(segs):
            j = (i + 1) % segs
            f = bm.faces.new((rings[k][i], rings[k][j], rings[k + 1][j], rings[k + 1][i]))
            f.material_index = 1 if k == 0 else 0     # franja crema en el bajo
    dele = []
    for f in bm.faces:
        c = f.calc_center_median()
        for sx in (1, -1):
            if (c - Vector((sx * 0.235, 0, 0.725))).length < 0.125:
                dele.append(f)
    bmesh.ops.delete(bm, geom=list(set(dele)), context='FACES')
    bm.normal_update()
    bmesh.ops.solidify(bm, geom=bm.faces[:], thickness=-0.012)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return new_obj('tento_vest', bm, ['pal_vest', 'pal_cream']), prof


# ------------------------------------------------------------------ carcaj, correa y banderitas
def make_quiver(bvh, prof, tilt_deg=20.0):
    # eje del carcaj apoyado en la espalda: base abajo a la izquierda, boca arriba a la derecha
    def back_y(x, z):
        hit = bvh.ray_cast(Vector((x, 0, z)), Vector((0, 1, 0)))
        return hit[0].y
    r_mid = 0.055
    base = Vector((-0.07, back_y(-0.07, 0.46) + r_mid + 0.005, 0.46))
    L = 0.42
    ang = math.radians(tilt_deg)
    axis = Vector((math.sin(ang), 0, math.cos(ang)))
    top = base + axis * L
    # la boca no debe hundirse en la espalda: empujar en Y si hace falta
    need = back_y(top.x, top.z) + 0.062 + 0.005 - top.y
    if need > 0:
        base.y += need
    prof_q = [(0.0, 0.0), (0.040, 0.0), (0.048, 0.04), (0.056, 0.20), (0.061, 0.38), (0.065, 0.42),
              (0.052, 0.42), (0.0, 0.395)]
    bm = bmesh.new()
    lathe(bm, prof_q, 10, [0] * 7)
    M = Matrix.Translation(base) @ Matrix.Rotation(ang, 4, 'Y')
    xform(bm, M)
    # correa: bandolera diagonal sobre el chaleco (plano inclinado que corta el torso)
    strap_n, w, th = 28, 0.045, 0.012
    zc, A, phi0 = 0.545, 0.07, math.radians(225)
    P = []
    for i in range(strap_n):
        phi = 2 * math.pi * i / strap_n
        z = zc + A * math.cos(phi - phi0)
        P.append(ring_point(bvh, prof, z, phi, 0.016 + 0.010))
    bm2 = bmesh.new()
    rows = []
    for i in range(strap_n):
        p = P[i]
        t = (P[(i + 1) % strap_n] - P[i - 1]).normalized()
        up = (Vector((0, 0, 1)) - t * t.z).normalized()      # ancho de la cinta: vertical, perpendicular a la marcha
        rows.append((bm2.verts.new(p + up * w / 2), bm2.verts.new(p - up * w / 2)))
    for i in range(strap_n):
        j = (i + 1) % strap_n
        bm2.faces.new((rows[i][0], rows[j][0], rows[j][1], rows[i][1]))
    bm2.normal_update()
    # orientar normales hacia fuera
    for f in bm2.faces:
        c = f.calc_center_median()
        if f.normal.dot(Vector((c.x, c.y - prof[0.555][1], 0))) < 0:
            f.normal_flip()
    bmesh.ops.solidify(bm2, geom=bm2.faces[:], thickness=-th)
    bmesh.ops.recalc_face_normals(bm2, faces=bm2.faces[:])
    mesh2 = bpy.data.meshes.new('tmp_strap')
    bm2.to_mesh(mesh2)
    bm2.free()
    bm.from_mesh(mesh2)
    bpy.data.meshes.remove(mesh2)
    ob = new_obj('tento_quiver', bm, ['pal_curb'])
    return ob, M, L


def make_flags(M, L):
    """3 banderitas: mastil pal_stick_wood + tela pal_flag_cloth, asomando de la boca del carcaj."""
    out = []
    offs = [(-0.028, -0.006), (0.0, 0.016), (0.028, -0.006)]
    fans = [-11, 0, 11]
    dirs = [-1, 1, 1]
    mouth = 0.42
    for k in range(3):
        bm = bmesh.new()
        mast_len, mast_base = 0.46, 0.17            # arranca dentro del carcaj
        prof = [(0, mast_base), (0.008, mast_base), (0.008, mast_base + mast_len), (0, mast_base + mast_len)]
        lathe(bm, prof, 6, [0, 0, 0])
        top = mast_base + mast_len
        # tela: pennant (prisma triangular)
        d = dirs[k]
        t0, t1 = top - 0.012, top - 0.150
        tri = [(0.007 * d, 0, t0), (0.007 * d, 0, t1), (0.165 * d, 0, (t0 + t1) / 2)]
        a = [bm.verts.new((x, -0.002, z)) for x, y, z in tri]
        b = [bm.verts.new((x, 0.002, z)) for x, y, z in tri]
        cloth = [bm.faces.new(a), bm.faces.new(b[::-1])]
        for i in range(3):
            j = (i + 1) % 3
            cloth.append(bm.faces.new((a[i], a[j], b[j], b[i])))
        for f in bm.faces:
            f.material_index = 0
        for f in cloth:
            f.material_index = 1
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
        ox, oy = offs[k]
        local = Matrix.Translation((ox, oy, 0)) @ Matrix.Rotation(math.radians(fans[k]), 4, 'Y')
        xform(bm, M @ local)
        out.append(new_obj(f'tento_flag_{k + 1}', bm, ['pal_stick_wood', 'pal_flag_cloth']))
    return out


# ------------------------------------------------------------------ vara (guia 7.6), de pie en T-pose
def make_stick(hand_x=-0.585, hand_z=0.72, grip_from_tip=1.35):
    bm = bmesh.new()
    # perfil medido desde la punta (s) hacia atras; z local = -s
    prof_s = [(0.0, 0.0), (0.12, 0.020), (0.12, 0.024), (0.15, 0.024), (0.15, 0.020), (1.22, 0.020),
              (1.22, 0.025), (1.47, 0.025), (1.487, 0.019), (1.50, 0.0)]
    mats = ['pal_stick_metal', 'pal_stick_metal', 'pal_stick_metal', 'pal_stick_metal', 'pal_stick_wood',
            'pal_stick_grip', 'pal_stick_grip', 'pal_stick_grip', 'pal_stick_metal']
    names = ['pal_stick_metal', 'pal_stick_wood', 'pal_stick_grip']
    prof = [(r, -s) for s, r in prof_s]
    lathe(bm, prof, 8, [names.index(m) for m in mats])
    # punta hacia arriba: la punta esta en z=0; subirla para que la empunadura quede a la altura de la mano
    xform(bm, Matrix.Translation((hand_x, 0.0, hand_z + grip_from_tip)))
    return new_obj('tento_stick', bm, names)


# ------------------------------------------------------------------ garras (4 por pala)
def make_claws(bvh):
    out = []
    a_ang = math.radians(40)
    w_ax = Vector((0, math.sin(a_ang), math.cos(a_ang)))
    for s, S in ((1, 'L'), (-1, 'R')):
        bm = bmesh.new()
        for off in (-0.063, -0.021, 0.021, 0.063):
            c = Vector((s * 0.575, 0, 0.72)) + w_ax * off
            start = c + Vector((s * 0.2, 0, 0))
            hit = bvh.ray_cast(start, Vector((-s, 0, 0)))
            if hit[0] is None:
                continue
            base = hit[0] - Vector((s * 0.006, 0, 0))     # algo hundida en la pala
            prof = [(0.0, 0.0), (0.017, 0.0), (0.012, 0.024), (0.0, 0.046)]
            b2 = bmesh.new()
            lathe(b2, prof, 4, [0, 0, 0])
            # eje del cono (+Z) -> +/-X
            R = Vector((0, 0, 1)).rotation_difference(Vector((s, 0, 0))).to_matrix().to_4x4()
            bmesh.ops.transform(b2, matrix=Matrix.Translation(base) @ R, verts=b2.verts[:])
            me = bpy.data.meshes.new('tmp_claw')
            b2.to_mesh(me)
            b2.free()
            bm.from_mesh(me)
            bpy.data.meshes.remove(me)
        out.append(new_obj(f'tento_claws.{S}', bm, ['pal_cream']))
    return out
