"""T-629.14 rotura del suelo del estudio, abierta y cerrada:
blender -b --factory-startup --python build_breach.py
Ejes locales = ejes de la casa; origen = centro de la abertura, en la superficie del suelo (z=0). Abertura 0,35 (X) x 0,25 (Y)."""
import sys
import math
import random

sys.path.insert(0, r"./art/source/3d/environment/_scripts/T-629.14")
import bpy
import bmesh
from mathutils import Vector, noise, Matrix
import t629_14_common as C

sm = C.smooth
HX, HY = 0.175, 0.125
T = 0.035  # grosor del tablon


def shell(bm, nx, ny, nz, fn):
    V = {}

    def v(i, j, k):
        key = (i, j, k)
        if key not in V:
            V[key] = bm.verts.new(fn(i, j, k))
        return V[key]

    fs = []
    for j in range(ny):
        for k in range(nz):
            fs.append(bm.faces.new([v(0, j, k), v(0, j + 1, k), v(0, j + 1, k + 1), v(0, j, k + 1)]))
            fs.append(bm.faces.new([v(nx, j, k), v(nx, j + 1, k), v(nx, j + 1, k + 1), v(nx, j, k + 1)]))
    for i in range(nx):
        for k in range(nz):
            fs.append(bm.faces.new([v(i, 0, k), v(i + 1, 0, k), v(i + 1, 0, k + 1), v(i, 0, k + 1)]))
            fs.append(bm.faces.new([v(i, ny, k), v(i + 1, ny, k), v(i + 1, ny, k + 1), v(i, ny, k + 1)]))
    for i in range(nx):
        for j in range(ny):
            fs.append(bm.faces.new([v(i, j, 0), v(i + 1, j, 0), v(i + 1, j + 1, 0), v(i, j + 1, 0)]))
            fs.append(bm.faces.new([v(i, j, nz), v(i + 1, j, nz), v(i + 1, j + 1, nz), v(i, j + 1, nz)]))
    bmesh.ops.recalc_face_normals(bm, faces=fs)
    return fs


def prism(bm, p0, p1, r, mat):
    d = (Vector(p1) - Vector(p0))
    ax = d.normalized()
    up = Vector((0, 0, 1)) if abs(ax.z) < 0.9 else Vector((1, 0, 0))
    a = ax.cross(up).normalized() * r
    b = ax.cross(a).normalized() * r
    ring0 = [bm.verts.new(Vector(p0) + s) for s in (a + b, -a + b, -a - b, a - b)]
    ring1 = [bm.verts.new(Vector(p1) + s * 0.55) for s in (a + b, -a + b, -a - b, a - b)]
    fs = [bm.faces.new([ring0[i], ring0[(i + 1) % 4], ring1[(i + 1) % 4], ring1[i]]) for i in range(4)]
    fs.append(bm.faces.new(ring0[::-1]))
    fs.append(bm.faces.new(ring1))
    bmesh.ops.recalc_face_normals(bm, faces=fs)
    for f in fs:
        f.material_index = mat


def board_mesh(L, w, sgn, broken, seed, nxc=16, nyc=8):
    """Tabla con origen en la bisagra (extremo sujeto); el extremo libre va hacia sgn*X."""
    bm = bmesh.new()
    rr = random.Random(seed)
    sp = [(rr.uniform(-0.4, 0.4), rr.uniform(0.04, 0.10)) for _ in range(2)]

    def fn(i, j, k):
        t = i / nxc
        x = L * t
        y = -w / 2 + w * j / nyc
        z = -T / 2 + T * k / 2
        if broken:
            yy = y / w
            ln = 0.012 + 0.030 * abs(noise.noise(Vector((yy * 7.0 + seed, 1.3, 0.0))))
            ln += 0.014 * (1 if (j % 2) else 0) * rr.random() * 0
            for (c, h) in sp:
                ln += h * math.exp(-((yy - c) / 0.10) ** 2)
            ln *= 1.0 + (0.45 if k == 2 else (0.15 if k == 1 else -0.2))   # la cara de arriba sale mas larga: cuña
            x = x * (L - ln) / L if t > 0.35 else x
            # los dientes mas lejos de la bisagra se retuercen un poco
            z += 0.004 * sm(0.6, 1.0, t) * noise.noise(Vector((x * 30, y * 30, seed)))
            y += 0.004 * sm(0.6, 1.0, t) * noise.noise(Vector((x * 30 + 4, y * 30, seed)))
        return Vector((sgn * x, y, z))

    fs = shell(bm, nxc, nyc, 2, fn)
    for f in fs:
        c = f.calc_center_median()
        f.material_index = 1 if (broken and (abs(c.x) > L * 0.80 or abs(f.normal.x) > 0.5)) else 0
    return bm


def make_board(name, L, w, sgn, loc, rot, mat_wood, M, broken, seed, nails):
    bm = board_mesh(L, w, sgn, broken, seed)
    rr = random.Random(seed + 50)
    if broken:
        for n in range(nails):
            x = sgn * L * rr.uniform(0.25, 0.7)
            y = rr.uniform(-w * 0.3, w * 0.3)
            prism(bm, (x, y, -T / 2 + 0.001), (x + rr.uniform(-0.004, 0.004), y + rr.uniform(-0.004, 0.004), -T / 2 - rr.uniform(0.012, 0.024)), 0.0014, 2)
    C.uv_world(bm, 0.25, "wood")
    o = C.new_obj(bm, name, [mat_wood, M["split"], M["nail"]])
    for p in o.data.polygons:
        p.use_smooth = False
    o.location = loc
    o.rotation_euler = rot
    return o


def build(opened):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    noise.seed_set(1429)
    M = C.make_materials()
    root = bpy.data.objects.new("study_floor_breach" + ("" if opened else "_closed"), None)
    bpy.context.scene.collection.objects.link(root)
    objs = []
    zc = -T / 2
    ra = math.radians
    if opened:
        # franja A (y -0.115..0.021) y franja B (y 0.03..0.125); izquierda walnut/oak segun el estudio
        L = HX
        objs.append(make_board("board_A_L", L, 0.136, 1, (-HX, -0.047, zc), (0, ra(-36), ra(-5)), M["walnut"], M, True, 11, 3))
        objs.append(make_board("board_A_R", L, 0.136, -1, (HX, -0.047, zc), (0, ra(21), ra(-5)), M["oak"], M, True, 12, 2))
        objs.append(make_board("board_B_L", L, 0.095, 1, (-HX, 0.0775, zc), (0, ra(-54), ra(5)), M["walnut"], M, True, 13, 3))
        objs.append(make_board("board_B_R", L, 0.095, -1, (HX, 0.0775, zc), (0, ra(14), ra(4)), M["walnut"], M, True, 14, 2))
        # fragmento suelto sobre el suelo y tablon caido en el pozo
        objs.append(make_board("board_C_loose", 0.16, 0.07, 1, (0.215, 0.20, 0.019), (0, 0, ra(24)), M["oak"], M, True, 15, 1))
        objs.append(make_board("board_D_fallen", 0.22, 0.08, 1, (-0.14, -0.06, -0.03), (0, ra(62), ra(-16)), M["walnut"], M, True, 16, 2))
    else:
        Lc = HX - 0.0015
        objs.append(make_board("board_A_L", Lc, 0.136, 1, (-HX, -0.047, zc), (0, 0, 0), M["walnut"], M, False, 11, 0))
        objs.append(make_board("board_A_R", Lc, 0.136, -1, (HX, -0.047, zc), (0, 0, 0), M["oak"], M, False, 12, 0))
        objs.append(make_board("board_B_L", Lc, 0.095, 1, (-HX, 0.0775, zc), (0, 0, 0), M["walnut"], M, False, 13, 0))
        objs.append(make_board("board_B_R", Lc, 0.095, -1, (HX, 0.0775, zc), (0, 0, 0), M["walnut"], M, False, 14, 0))
        bm = bmesh.new()
        shell(bm, 1, 1, 1, lambda i, j, k: Vector((-0.20 + 0.40 * i, -0.15 + 0.30 * j, -0.05 + 0.006 * k)))
        C.uv_world(bm, 0.25, "tri")
        u = C.new_obj(bm, "closed_underlay", [M["black"]])
        objs.append(u)

    if opened:
        # ---------------- pozo (paredes de tierra, borde de tablon arriba, fondo negro)
        bm = bmesh.new()
        NS, NK = 64, 13
        depths = [0.0, -0.035] + [-0.035 - 0.265 * q / (NK - 2) for q in range(1, NK - 1)]

        def perim(s):
            # rectangulo de 0,35 x 0,25 recorrido de 0 a 1
            P = 2 * (2 * HX + 2 * HY)
            d = s * P
            if d < 2 * HX:
                return Vector((-HX + d, -HY, 0)), Vector((0, 1, 0))
            d -= 2 * HX
            if d < 2 * HY:
                return Vector((HX, -HY + d, 0)), Vector((-1, 0, 0))
            d -= 2 * HY
            if d < 2 * HX:
                return Vector((HX - d, HY, 0)), Vector((0, -1, 0))
            d -= 2 * HX
            return Vector((-HX, HY - d, 0)), Vector((1, 0, 0))

        rings = []
        for k in range(NK):
            ring = []
            for q in range(NS):
                p, n = perim(q / NS)
                z = depths[k]
                if k >= 2:
                    dd = (-z - 0.035) / 0.265
                    shrink = 0.028 * dd + 0.020 * dd * dd
                    nz_ = noise.fractal(Vector((p.x * 14, p.y * 14, z * 14 + 2)), 0.6, 2.0, 3)
                    p = p + n * (shrink + 0.018 * nz_ * sm(0.0, 0.2, dd))
                ring.append(bm.verts.new((p.x, p.y, z)))
            rings.append(ring)
        pf = []
        for k in range(NK - 1):
            for q in range(NS):
                f = bm.faces.new([rings[k][q], rings[k][(q + 1) % NS], rings[k + 1][(q + 1) % NS], rings[k + 1][q]])
                f.material_index = 2 if k == 0 else 0
                pf.append(f)
        cap = bm.faces.new(rings[-1][::-1])
        cap.material_index = 1
        bmesh.ops.recalc_face_normals(bm, faces=pf + [cap])
        # normales hacia dentro del pozo: comprobar con el centro
        ctr = Vector((0, 0, -0.1))
        for f in pf:
            if f.normal.dot(f.calc_center_median() - Vector((ctr.x, ctr.y, f.calc_center_median().z))) > 0:
                f.normal_flip()
        if cap.normal.z < 0:
            cap.normal_flip()
        C.uv_world(bm, 0.25, "tri")
        pit = C.new_obj(bm, "breach_pit", [M["soil"], M["black"], M["oak"]])
        for p in pit.data.polygons:
            p.use_smooth = (p.material_index == 0)
        objs.append(pit)

        # ---------------- tierra empujada hacia fuera + terrones
        bm = bmesh.new()
        NP = 44
        LX, LY = 0.42, 0.37

        def pm(s):
            return 0.35 * s + 0.65 * s ** 3

        def rd(x, y):
            dx, dy = abs(x) - HX, abs(y) - HY
            return math.hypot(max(dx, 0), max(dy, 0)) + min(max(dx, dy), 0)

        def hh(x, y):
            d = rd(x, y)
            base = 0.020 * math.exp(-max(d, 0) / 0.075) + 0.007 * noise.fractal(Vector((x * 16, y * 16, 3)), 0.6, 2.0, 4)
            south = 1.0 + 0.7 * sm(0.0, -0.12, y)   # el empuje viene del sur, de donde sube el tunel
            return max(base * south * (1 - sm(0.12, 0.24, d)), 0.0) + 0.0008

        PV = {}

        def pvx(i, j):
            if (i, j) not in PV:
                x, y = LX * pm(-1 + 2 * i / NP), LY * pm(-1 + 2 * j / NP)
                edge = min(i, j, NP - i, NP - j)
                z = 0.0008 if edge == 0 else hh(x, y)
                PV[(i, j)] = bm.verts.new((x, y, z))
            return PV[(i, j)]

        gf = []
        for i in range(NP):
            for j in range(NP):
                xm, ym = LX * pm(-1 + 2 * (i + 0.5) / NP), LY * pm(-1 + 2 * (j + 0.5) / NP)
                if abs(xm) < HX and abs(ym) < HY:
                    continue
                gf.append(bm.faces.new([pvx(i, j), pvx(i + 1, j), pvx(i + 1, j + 1), pvx(i, j + 1)]))
        bmesh.ops.recalc_face_normals(bm, faces=gf)
        for f in gf:
            if f.normal.z < 0:
                f.normal_flip()
        rng = random.Random(3)
        for n in range(18):
            ang = rng.uniform(0, math.tau)
            r_ = rng.uniform(0.0, 1.0)
            x, y = (HX + 0.02 + 0.13 * r_) * math.cos(ang), (HY + 0.02 + 0.13 * r_) * math.sin(ang)
            sz = rng.uniform(0.007, 0.022)
            res = bmesh.ops.create_uvsphere(bm, u_segments=8, v_segments=5, radius=1.0)
            rot = Matrix.Rotation(rng.uniform(0, 6.28), 3, "Z")
            for v in res["verts"]:
                p = Vector((v.co.x * sz * rng.uniform(1.0, 1.4), v.co.y * sz, v.co.z * sz * 0.65))
                p += p.normalized() * 0.2 * sz * noise.noise(Vector((p.x * 80 + n, p.y * 80, p.z * 80)))
                v.co = rot @ p + Vector((x, y, hh(x, y) + sz * 0.3))
        C.uv_world(bm, 0.25, "tri")
        earth = C.new_obj(bm, "breach_earth", [M["soil"]])
        for p in earth.data.polygons:
            p.use_smooth = True
        objs.append(earth)

        # ---------------- astillas sueltas
        bm = bmesh.new()
        rng = random.Random(5)
        for n in range(16):
            x, y = rng.uniform(-0.26, 0.26), rng.uniform(-0.2, 0.2)
            if abs(x) < HX and abs(y) < HY:
                x = math.copysign(HX + rng.uniform(0.02, 0.08), x or 1)
            ln = rng.uniform(0.05, 0.16)
            a = rng.uniform(-0.4, 0.4)
            z0 = hh(x, y) + 0.001
            prism(bm, (x, y, z0 + 0.0015), (x + ln * math.cos(a), y + ln * math.sin(a), z0 + 0.0015 + rng.uniform(0, 0.006)), 0.0022, 1)
        C.uv_world(bm, 0.25, "wood")
        spl = C.new_obj(bm, "breach_splinters", [M["oak"], M["split"], M["nail"]])
        for p in spl.data.polygons:
            p.use_smooth = False
        objs.append(spl)

    lamp = bpy.data.objects.new("lamp_point", None)
    bpy.context.scene.collection.objects.link(lamp)
    lamp.empty_display_type = "SPHERE"
    lamp.empty_display_size = 0.01
    lamp.location = (0.02, -0.02, -0.14)
    objs.append(lamp)
    for o in objs:
        o.parent = root
    bpy.context.view_layer.update()
    name = "study_floor_breach" + ("" if opened else "_closed")
    bpy.ops.wm.save_as_mainfile(filepath=C.ENVDIR + "/" + name + ".blend")
    print("BREACH", name, "tris", C.tri_count([o for o in objs if o.type == "MESH"]))


build(True)
build(False)
