# T-630.6c8 b10: barrena de mano CARBURO (16A), malla definitiva, objeto suelto.
# blender -b --python b10_build.py   (escribe carburo_hand_drill.blend)
# Marco de la herramienta (mm): punta en -Y, eje de la barrena = eje Y (x=0,z=0), origen = centro del agarre derecho.
import sys, os, math
sys.path.insert(0, './art/source/3d/characters/_scripts/T-630.6c1')
from rlib import *
import bpy, bmesh
from mathutils import Vector, Matrix

OUT = CH + '/carburo_hand_drill.blend'
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.unit_settings.system = 'METRIC'; sc.unit_settings.scale_length = 1.0

M = [mat('#3A3D42', 0.55, 0.55, name='drill_acero'), mat('#8C8F93', 0.30, 0.80, name='drill_filo'),
     mat('#6F5E3C', 0.50, 0.70, name='drill_laton'), mat('#5C5043', 0.80, 0.0, name='drill_madera'),
     mat('#3B3029', 1.0, 0.0, name='drill_barro')]
ST, ED, BR, WD, MUD = 0, 1, 2, 3, 4

YC = -13.0                      # y del apice comun de los dos engranajes
GP = math.degrees(math.atan(6 / 16.0)); GC = 90.0 - GP
R1, R2 = 2.9, 4.0 / math.sin(math.radians(GC))
DA, DF, FT, PA = 6.7, 8.3, 0.42, 20.0


class P:
    def __init__(s): s.bm = bmesh.new()

    def add(s, mi, fn, *a, **k):
        n0 = len(s.bm.faces); r = fn(s.bm, *a, **k)
        fs = list(s.bm.faces)
        for f in fs[n0:]: f.material_index = mi; f.smooth = False
        return r


def cyl(p, mi, c, d, r, L, seg=10, cap=True):
    c = Vector(c); d = Vector(d).normalized()
    return p.add(mi, tube, [c - d * L / 2, c + d * L / 2], r, seg=seg, cap=cap)


def bx(p, mi, c, size): return p.add(mi, box, Vector(c), size)


def ring_plate(bm, c, d, ro, ri, h, seg=10):
    d = Vector(d).normalized(); a = Vector((1, 0, 0)) if abs(d.x) < 0.9 else Vector((0, 1, 0))
    u = d.cross(a).normalized(); v = d.cross(u).normalized(); c = Vector(c); L = {}
    for key, (r, s) in {'ot': (ro, 1), 'ob': (ro, -1), 'it': (ri, 1), 'ib': (ri, -1)}.items():
        L[key] = [bm.verts.new(c + d * (s * h / 2) + (u * math.cos(2 * math.pi * k / seg) + v * math.sin(2 * math.pi * k / seg)) * r) for k in range(seg)]
    for A, B in (('ot', 'ob'), ('it', 'ib'), ('ot', 'it'), ('ob', 'ib')):
        for k in range(seg): bm.faces.new((L[A][k], L[A][(k + 1) % seg], L[B][(k + 1) % seg], L[B][k]))


def finish(p, name, pivot, parent=None):
    bm = p.bm
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    used = sorted(set(f.material_index for f in bm.faces)); rm = {m: i for i, m in enumerate(used)}
    for f in bm.faces: f.material_index = rm[f.material_index]
    pv = Vector(pivot)
    for f in bm.faces: f.smooth = True
    for e in bm.edges:
        if len(e.link_faces) == 2 and e.calc_face_angle(0.0) > 0.6: e.smooth = False
    for v in bm.verts: v.co = (v.co - pv) * MM
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for m in used: me.materials.append(M[m])
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o)
    o.location = pv * MM - (parent.location if parent else Vector())
    if parent: o.parent = parent; o.matrix_parent_inverse = Matrix.Identity(4)
    return o


# ---------------- engranajes conicos (apice comun) ----------------
def gear_ring(N, gam, R, phase):
    g = math.radians(gam); Pd = 360.0 / N; k = math.tan(math.radians(PA)) / math.sin(g)
    hp = FT * Pd / 2; hr = min(hp + k * DF, 0.47 * Pd); ht = max(hp - k * DA, 0.1 * Pd); out = []
    for i in range(N):
        c = phase + i * Pd
        for dpsi, ph in ((-hr, gam - DF), (-ht, gam + DA), (ht, gam + DA), (hr, gam - DF)):
            psi = math.radians(c + dpsi); phr = math.radians(ph)
            out.append((psi, Vector((R * math.sin(phr) * math.cos(psi), R * math.sin(phr) * math.sin(psi), R * math.cos(phr)))))
    return out


def band(bm, A, B, mi_fn=None):
    n = len(A)
    for j in range(n):
        f = bm.faces.new((A[j], A[(j + 1) % n], B[(j + 1) % n], B[j])); f.material_index = mi_fn(j) if mi_fn else ST


def circ(bm, psis, r, z, Tr):
    return [bm.verts.new(Tr @ Vector((r * math.cos(a), r * math.sin(a), z))) for a in psis]


def fan(bm, hub, ring, mi=ST):
    """cierra el anillo de 4N puntos contra un anillo de N puntos (hub): 4 tramos del anillo por cada tramo del hub"""
    nh = len(hub); k = len(ring) // nh
    for h in range(nh):
        vs = [hub[h], hub[(h + 1) % nh]] + [ring[(h * k + k - i) % len(ring)] for i in range(k + 1)]
        f = bm.faces.new(vs); f.material_index = mi


def make_pinion(p):
    bm = p.bm; Tr = Matrix.Translation((0, YC, 0)) @ Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
    a1 = gear_ring(6, GP, R1, 90.0); a2 = gear_ring(6, GP, R2, 90.0)
    V1 = [bm.verts.new(Tr @ q[1]) for q in a1]; V2 = [bm.verts.new(Tr @ q[1]) for q in a2]
    band(bm, V1, V2, lambda j: ED if j % 4 == 1 else ST)
    ps = [q[0] for q in a2]; rs = 0.85
    S2 = circ(bm, ps, rs, R2 * math.cos(math.radians(GP)) + 0.25, Tr); band(bm, V2, S2)
    S3 = circ(bm, ps, rs, 11.0, Tr); band(bm, S2, S3); bm.faces.new(S3[::-1])
    S1 = circ(bm, ps, rs, R1 * math.cos(math.radians(GP)) - 0.2, Tr); band(bm, V1, S1)
    S0 = circ(bm, ps, rs, 1.45, Tr); band(bm, S1, S0); bm.faces.new(S0)
    # plato de enganche del fiador: estrella de 4 brazos con ojales (ningun diente), sobre el eje
    yp = -18.75
    cyl(p, ST, (0, yp, 0), (0, 1, 0), 1.25, 0.5, seg=12)
    for sx, sz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        bx(p, ST, (sx * 1.35, yp, sz * 1.35), (2.7 if sx else 0.9, 0.5, 2.7 if sz else 0.9))
        p.add(ST, ring_plate, (sx * 2.55, yp, sz * 2.55), (0, 1, 0), 0.78, 0.33, 0.5, 10)


def make_crown(p):
    bm = p.bm; Tr = Matrix.Translation((0, YC, 0))
    a1 = gear_ring(16, GC, R1, 281.25); a2 = gear_ring(16, GC, R2, 281.25)
    V1 = [bm.verts.new(Tr @ q[1]) for q in a1]; V2 = [bm.verts.new(Tr @ q[1]) for q in a2]
    band(bm, V1, V2, lambda j: ED if j % 4 == 1 else ST)
    ps = [q[0] for q in a2]
    W2 = circ(bm, ps, 4.25, 2.9, Tr); band(bm, V2, W2)
    hub_az = [math.radians(a1[4 * h][0] * 180 / math.pi) for h in range(16)]
    H1 = circ(bm, hub_az, 1.6, 2.2, Tr); fan(bm, H1, V1); bm.faces.new(H1)
    H2 = circ(bm, hub_az, 1.6, 2.9, Tr); fan(bm, H2, W2)
    T = circ(bm, hub_az, 1.6, 3.7, Tr)
    for j in range(16):
        f = bm.faces.new((H2[j], H2[(j + 1) % 16], T[(j + 1) % 16], T[j])); f.material_index = BR
    f = bm.faces.new(T); f.material_index = BR
    # ojete de laton del buje (reuso: rueda de despertador)
    p.add(BR, ring_plate, (0, YC, 3.05), (0, 0, 1), 2.1, 1.6, 0.45, 16)


def build_spiral(p):
    pitch = 10.0; yt = -53.0; ye = -26.6; t = 0.6; rin = 1.2; rmax = 4.5
    cyl(p, ST, (0, -37.5, 0), (0, 1, 0), 1.4, 27.0, seg=8, cap=False)
    p.add(MUD, tube, [Vector((0, -51.0, 0)), Vector((0, -55.0, 0))], [1.4, 0.18], seg=8, cap=True)
    chips = [(7.9, 0.75, 0.55), (13.6, 0.6, 0.5), (4.4, 0.45, 0.45), (18.2, 0.5, 0.4)]   # (theta rad, hondo mm, ancho rad)
    bm = p.bm; n = int((ye - yt) / pitch * 18) + 1; prev = None; th0 = 0.0
    for i in range(n + 1):
        th = th0 + (ye - yt) / pitch * 2 * math.pi * i / n; y = yt + pitch * (th - th0) / (2 * math.pi)
        ro = min(rmax, 1.6 + (y - yt) * 0.9)
        for c, dep, w in chips:
            d = abs(th - c)
            if d < w: ro -= dep * math.cos(d / w * math.pi / 2) ** 2
        ring = [bm.verts.new(Vector((r * math.sin(th), y + s * t / 2, r * math.cos(th)))) for r, s in ((rin, -1), (rin, 1), (ro, 1), (ro, -1))]
        if prev:
            for j in range(4):
                f = bm.faces.new((prev[j], prev[(j + 1) % 4], ring[(j + 1) % 4], ring[j]))
                f.material_index = ED if j == 2 else (MUD if y < -47.0 else ST); f.smooth = False
        else: bm.faces.new(ring)
        prev = ring
    bm.faces.new(prev[::-1])
    # reparacion visible: manguito de laton con ligaduras de alambre
    cyl(p, BR, (0, -35.8, 0), (0, 1, 0), 2.0, 3.6, seg=10)
    for yy in (-37.2, -35.8, -34.4): cyl(p, BR, (0, yy, 0), (0, 1, 0), 2.18, 0.5, seg=10)
    # portabrocas (tuerca hexagonal reaprovechada) + collar + tornillo de apriete
    cyl(p, ST, (0, -24.9, 0), (0, 1, 0), 2.7, 2.6, seg=6)
    cyl(p, ED, (0, -26.25, 0), (0, 1, 0), 2.7, 0.3, seg=6)
    cyl(p, ST, (0, -22.8, 0), (0, 1, 0), 2.0, 1.6, seg=10)
    bx(p, BR, (2.5, -24.9, 0), (0.9, 0.9, 0.9))


# ---------------- construccion ----------------
root_p = P()
# culata: media bobina de madera
cyl(root_p, WD, (0, 0.8, 0), (0, 1, 0), 3.4, 8.8, seg=14)            # cuerpo y -3.6..5.2
cyl(root_p, WD, (0, 6.1, 0), (0, 1, 0), 6.0, 1.8, seg=16)            # brida trasera y 5.2..7.0
cyl(root_p, ST, (0, -4.3, 0), (0, 1, 0), 3.7, 1.4, seg=14)           # virola de acero
cyl(root_p, ED, (0, -3.55, 0), (0, 1, 0), 3.72, 0.2, seg=14)
# bastidor tipo movimiento de reloj
bx(root_p, ST, (0, -13.7, -3.9), (10.8, 8.6, 0.8))
bx(root_p, ST, (0, -19.95, -3.9), (3.2, 4.9, 0.8))
bx(root_p, ST, (0, -20.8, -2.6), (3.4, 2.0, 3.4)); cyl(root_p, ST, (0, -20.8, 0), (0, 1, 0), 1.5, 2.0, seg=10)
for sx in (-1, 1):
    bx(root_p, ST, (sx * 1.1, -14.4, -2.3), (0.7, 1.0, 4.0))
    bx(root_p, ST, (sx * 2.2, -7.15, -3.3), (0.9, 6.7, 1.6))        # carriles hacia la culata
    bx(root_p, ST, (sx * 2.2, -8.1, -5.2), (0.9, 1.4, 2.2))         # orejas del pivote del fiador
    # guarda del fiador (alambre en arco)
    arc = [Vector((sx * 2.2, -10.8, -3.9))] + [Vector((sx * 2.2, -6.4 + 4.4 * math.cos(math.radians(a)), -4.2 + 4.4 * math.sin(math.radians(a)))) for a in range(180, 361, 30)] + [Vector((sx * 2.2, -2.0, -2.3))]
    root_p.add(ST, tube, arc, 0.3, seg=6, cap=True)
bx(root_p, ST, (0, -14.4, -0.75), (2.5, 1.0, 0.9))
for sx in (-1, 1):
    for sy in (-1, 1): cyl(root_p, ST, (sx * 4.7, YC + sy * 3.4, 0.0), (0, 0, 1), 0.6, 7.0, seg=8)
# tambor del muelle: 14 de diametro x 6, sobre la corona
cyl(root_p, ST, (0, YC, 3.65), (0, 0, 1), 7.0, 0.5, seg=24)
cyl(root_p, ST, (0, YC, 6.4), (0, 0, 1), 6.6, 5.0, seg=24)
cyl(root_p, ST, (0, YC, 9.15), (0, 0, 1), 7.0, 0.5, seg=24)
cyl(root_p, BR, (0, YC, 6.4), (0, 0, 1), 6.72, 0.9, seg=24)           # banda de laton (acento)
for k in range(6):
    a = k * math.pi / 3 + 0.3; cyl(root_p, ED if k == 2 else ST, (5.0 * math.cos(a), YC + 5.0 * math.sin(a), 9.55), (0, 0, 1), 0.5, 0.4, seg=6)
cyl(root_p, ST, (0, YC, 9.65), (0, 0, 1), 1.9, 0.5, seg=10)
# asa izquierda (+X): barra de 2,5 x 9, puntales y ojal para la correa
for yy in (-17.5, -11.5): root_p.add(ST, tube, [Vector((5.0, yy, -3.9)), Vector((8.4, yy, -3.0))], 0.5, seg=8, cap=True)
cyl(root_p, WD, (8.6, -14.5, -2.6), (0, 1, 0), 1.25, 9.0, seg=10)
ring_pts = [Vector((8.6, -9.2 + 1.2 * math.cos(math.radians(a)), -2.6 + 1.2 * math.sin(math.radians(a)))) for a in range(0, 361, 36)]
root_p.add(ST, tube, ring_pts, 0.28, seg=6, cap=False)
root = finish(root_p, 'carburo_hand_drill', (0, 0, 0))

sp = P(); build_spiral(sp); spiral = finish(sp, 'carburo_drill_spiral', (0, -39.0, 0), root)
pp = P(); make_pinion(pp); pinion = finish(pp, 'carburo_drill_pinion', (0, -19.4, 0), root)
cp = P(); make_crown(cp); crown = finish(cp, 'carburo_drill_crown', (0, YC, 2.2), root)

kp = P()
cyl(kp, ST, (0, YC, 10.8), (0, 0, 1), 0.8, 2.8, seg=8)
cyl(kp, ED, (0, YC, 12.3), (0, 0, 1), 1.4, 0.6, seg=6)
cyl(kp, BR, (0, YC, 9.95), (0, 0, 1), 1.75, 0.1, seg=10)
cyl(kp, ST, (0, YC, 10.5), (0, 0, 1), 1.6, 1.0, seg=10)
bx(kp, ST, (-3.0, YC, 10.5), (6.0, 1.6, 1.0)); cyl(kp, ST, (-6.0, YC, 10.5), (0, 0, 1), 1.0, 1.0, seg=10)
cyl(kp, BR, (-6.0, YC, 11.1), (0, 0, 1), 0.45, 3.2, seg=8); cyl(kp, BR, (-6.0, YC, 12.3), (0, 0, 1), 0.8, 0.4, seg=8)
crank = finish(kp, 'carburo_drill_crank', (0, YC, 10.5), root)
ap = P()
bx(ap, ST, (-7.5, YC, 11.5), (3.0, 1.4, 1.0)); cyl(ap, ST, (-6.0, YC, 11.5), (0, 0, 1), 0.9, 1.0, seg=10); cyl(ap, ST, (-9.0, YC, 11.5), (0, 0, 1), 0.9, 1.0, seg=10)
cyl(ap, WD, (-9.0, YC, 13.8), (0, 0, 1), 0.95, 3.4, seg=10); cyl(ap, BR, (-9.0, YC, 12.3), (0, 0, 1), 1.08, 0.6, seg=10)
arm2 = finish(ap, 'carburo_drill_crank_arm2', (-6.0, YC, 11.5), crank)

fp = P(); fy, fz = -8.1, -5.4
cyl(fp, ST, (0, -13.4, -2.55), (0, 1, 0), 0.3, 10.9, seg=8)                       # varilla-fiador
bx(fp, ST, (0, fy, -3.8), (0.8, 0.9, 3.3))
bx(fp, ST, (0, -6.3, -5.6), (0.8, 4.4, 0.8))
bx(fp, ED, (0, -4.2, -6.1), (0.8, 1.0, 1.8))
cyl(fp, ST, (0, fy, fz), (1, 0, 0), 0.4, 5.4, seg=8); cyl(fp, BR, (2.75, fy, fz), (1, 0, 0), 0.7, 0.3, seg=8); cyl(fp, BR, (-2.75, fy, fz), (1, 0, 0), 0.7, 0.3, seg=8)
fiador = finish(fp, 'carburo_drill_fiador', (0, fy, fz), root)

# estados: lista (manivela desplegada) y guardada (segundo brazo plegado 180 grados sobre el primero)
root['estado'] = 'lista'; root['T'] = 'T-630.6c8'
arm2.rotation_mode = 'XYZ'
for nm, ang in (('drill_stored', math.pi), ('drill_ready', 0.0)):
    arm2.animation_data_clear() if arm2.animation_data else None
    arm2.rotation_euler = (0, 0, ang); arm2.keyframe_insert('rotation_euler', index=2, frame=1)
    act = arm2.animation_data.action; act.name = nm; act.use_fake_user = True
    arm2.animation_data.action = None if nm == 'drill_stored' else act
arm2.rotation_euler = (0, 0, 0)

tt = 0
for o in bpy.data.objects:
    if o.type == 'MESH':
        t = sum(len(q.vertices) - 2 for q in o.data.polygons); tt += t
        bb = [o.matrix_world @ Vector(c) for c in o.bound_box]
        print('OBJ %-28s tris %5d loc_mm %s  bb_mm x[%.1f,%.1f] y[%.1f,%.1f] z[%.1f,%.1f]' % (o.name, t, [round(x * 1000, 2) for x in o.location],
              min(v.x for v in bb) * 1000, max(v.x for v in bb) * 1000, min(v.y for v in bb) * 1000, max(v.y for v in bb) * 1000, min(v.z for v in bb) * 1000, max(v.z for v in bb) * 1000))
print('TOTAL tris', tt)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print('[D] guardado', OUT)
