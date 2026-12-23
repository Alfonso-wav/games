# T-625.2 (Paco): escritorio de pedestales steampunk. Reentrante: parte de cero y reescribe el .blend. Blender -b --python.
exec(open("./art/source/3d/props/_scripts/T-625.2_common.py", encoding="utf-8").read())
reset_scene()
OUT = FS + "study/desk_pedestal_oak.blend"
with bpy.data.libraries.load(LIB + "sp_materials.blend", link=True, relative=False) as (s, d): d.materials = list(s.materials)
MT = {m.name: m for m in bpy.data.materials}
with bpy.data.libraries.load(LIB + "sp_hardware.blend", link=True, relative=False) as (s, d): d.meshes = [n for n in s.meshes if n.startswith("sp_")]
HW = {m.name: m for m in bpy.data.meshes}
sc = bpy.context.scene; COL = sc.collection
TOP = 0.76; UND = 0.725
IRON = (0.30, 0.28, 0.26, 1); W = (1, 1, 1, 1); LIGHT = (1.45, 1.3, 1.1, 1)
TONES = [1.0, 0.94, 1.06, 0.97, 1.03]
SPECIAL = {}   # tag -> factor de densidad


def T(v): return (v, v, v, 1)


def mi(fs, k):
    for f in fs: f.material_index = k
    return fs


def cuarteron(bm, fs):
    for f in fs:
        if abs(f.normal.x) > 0.99 and f.calc_area() > 0.1:
            bmesh.ops.inset_individual(bm, faces=[f], thickness=0.05, depth=-0.008, use_even_offset=True)


# ------------------------------------------------------------------ cuerpo (roble, caoba, cuero)
def build_body(seg=1):
    bm = new_bm(); b2 = 0.002 if seg == 1 else 0.003
    # tablero: barrido de contorno con perfil (retranqueo d, caida desde la cara superior)
    xo, yo = 0.70, 0.375; delta = 0.00075; joints = [-0.225, -0.075, 0.075, 0.225]
    P0, P1 = -0.31, 0.19
    rows = sorted([P0, P1] + [j + k for j in joints for k in (-delta, 0, delta)])
    cols_x = lambda xh: [-xh, -0.45, 0.45, xh]
    prof = [(0.002, 0), (0, 0.002), (0, 0.008), (0.006, 0.014), (0.006, 0.029), (0.012, 0.029), (0.012, 0.035)]
    tb = bmesh.new(); rings = []
    for (d, dz) in prof:
        xh, yh = xo - d, yo - d; z = TOP - dz; pts = []
        pts += [(x, -yh) for x in cols_x(xh)]; pts += [(xh, y) for y in rows]
        pts += [(x, yh) for x in cols_x(xh)[::-1]]; pts += [(-xh, y) for y in rows[::-1]]
        rings.append([tb.verts.new((x, y, z - (0.001 if (abs(y - round(y / 0.15) * 0.15 - 0.075) < 1e-6 or any(abs(y - j) < 1e-6 for j in joints)) and abs(x) > 0.46 else 0))) for x, y in pts])
    n = len(rings[0]); cols = []
    for i in range(6):
        for k in range(n): cols.append(None)
    fcol = []
    def bi(y): return min(4, max(0, int((y + 0.375) / 0.15)))
    for i in range(6):
        a, b = rings[i], rings[i + 1]
        for k in range(n):
            tb.faces.new([a[k], a[(k + 1) % n], b[(k + 1) % n], b[k]])
            yy = (a[k].co.y + a[(k + 1) % n].co.y) / 2; fcol.append(TONES[bi(yy)] * 0.97)
    R0 = rings[0]
    # top grid con cuenca del tapete 0,90 x 0,50 rebajada 2 mm
    xs = [-xo + 0.002, -0.45, 0.45, xo - 0.002]; yrow = [-yo + 0.002] + rows + [yo - 0.002]
    def vtx(ix, iy):
        x, y = xs[ix], yrow[iy]
        for v in R0:
            if abs(v.co.x - x) < 1e-6 and abs(v.co.y - y) < 1e-6: return v
        return tb.verts.new((x, y, TOP - (0.001 if any(abs(y - j) < 1e-6 for j in joints) else 0)))
    V = {(i, j): vtx(i, j) for i in range(4) for j in range(len(yrow))}
    j0, j1 = yrow.index(P0), yrow.index(P1)
    Pv = {(i, j): tb.verts.new((xs[i], yrow[j], TOP - 0.002)) for i in (1, 2) for j in range(j0, j1 + 1)}
    pad_faces = []
    for j in range(len(yrow) - 1):
        for i in range(3):
            inpocket = (i == 1 and j0 <= j < j1)
            if inpocket: continue
            tb.faces.new([V[(i, j)], V[(i + 1, j)], V[(i + 1, j + 1)], V[(i, j + 1)]]); fcol.append(TONES[bi((yrow[j] + yrow[j + 1]) / 2)])
    nwood = len(tb.faces)
    for j in range(j0, j1):
        tb.faces.new([Pv[(1, j)], Pv[(2, j)], Pv[(2, j + 1)], Pv[(1, j + 1)]]); fcol.append(1.0)
    for j in range(j0, j1):   # paredes del rebaje
        tb.faces.new([V[(1, j)], Pv[(1, j)], Pv[(1, j + 1)], V[(1, j + 1)]]); fcol.append(0.9)
        tb.faces.new([V[(2, j)], V[(2, j + 1)], Pv[(2, j + 1)], Pv[(2, j)]]); fcol.append(0.9)
    for i0, i1 in ((1, 2),):
        tb.faces.new([V[(i0, j0)], V[(i1, j0)], Pv[(i1, j0)], Pv[(i0, j0)]]); fcol.append(0.9)
        tb.faces.new([V[(i0, j1)], Pv[(i0, j1)], Pv[(i1, j1)], V[(i1, j1)]]); fcol.append(0.9)
    tb.faces.new(rings[-1][::-1]); fcol.append(0.8)
    bmesh.ops.recalc_face_normals(tb, faces=tb.faces)
    tg = tagn(); fs = _merge(bm, tb, tg, W); tb.free()
    tl = bm.faces.layers.int["tag"]; cl = bm.loops.layers.float_color["Color"]
    nside = 6 * n
    for idx, f in enumerate(fs):
        if idx >= nside + nwood and idx < len(fs) - 1 and abs(f.normal.z) > 0.9 and f.calc_center_median().x > -0.45 and f.calc_center_median().x < 0.45:
            pass
        for l in f.loops: l[cl] = T(fcol[idx])
    PADTAG = tagn()
    bm.normal_update()
    for idx, f in enumerate(fs):
        c = f.calc_center_median()
        if idx >= nwood and abs(f.normal.z) > 0.9 and f.calc_area() > 0.005 and abs(c.x) < 0.451 and P0 <= c.y <= P1:
            f.material_index = 2; f[tl] = PADTAG
            for l in f.loops: l[cl] = W
    SPECIAL[PADTAG] = 1.0
    lf = box(bm, (0.428, -0.288, TOP - 0.0005), (0.05, 0.05, 0.003), 0.0008, W, roty=-0.07, rotx=0.07, tag=PADTAG); mi(lf, 2)
    # pedestales
    for sx in (-1, 1):
        cx = sx * 0.48
        mi(box(bm, (cx, -0.015, 0.04), (0.38, 0.66, 0.08), 0.003, T(0.78)), 0)
        body = box(bm, (cx, -0.011, 0.4025), (0.40, 0.672, 0.645), b2, W); cuarteron(bm, body)
        for sgn in (-1, 1): box(bm, (cx + sgn * 0.185, -0.341, 0.4025), (0.03, 0.02, 0.645), b2, W)
        slots = []; z = 0.725; rail = [0.03, 0.0225, 0.0225, 0.05]; H = [0.12, 0.16, 0.24]
        z -= rail[0]; box(bm, (cx, -0.341, z + rail[0] / 2), (0.34, 0.02, rail[0]), b2, W)
        for k, h in enumerate(H):
            slots.append((z - h / 2, h)); z -= h
            if k < 2: box(bm, (cx, -0.341, z - rail[k + 1] / 2), (0.34, 0.02, rail[k + 1]), b2, W); z -= rail[k + 1]
        box(bm, (cx, -0.341, z - rail[3] / 2), (0.34, 0.02, rail[3]), b2, W)
        for k, (zc, h) in enumerate(slots):
            dz, ry = 0.0, 0.0
            if sx == -1 and k == 2: dz, ry = -0.003, math.radians(0.5)
            box(bm, (cx, -0.341, zc + dz), (0.334, 0.02, h - 0.006), b2, T(1.0 + 0.04 * (k - 1)), roty=ry)
    # frontales: faldon trasero, corona
    box(bm, (0, 0.315, 0.575), (0.56, 0.02, 0.30), b2, W)
    ca = (0.33, 0.30, 0.34, 1)
    M = lambda fs: mi(fs, 1)
    M(box(bm, (0, 0.235, 0.7675), (1.30, 0.28, 0.015), b2, W))
    for sx in (-1, 1):
        M(box(bm, (sx * 0.6425, 0.235, 0.8475), (0.015, 0.28, 0.175), b2, W))
        M(box(bm, (sx * 0.6425, 0.255, 1.0075), (0.015, 0.24, 0.145), b2, W))
        M(box(bm, (sx * 0.335, 0.235, 0.8475), (0.015, 0.28, 0.145), 0.0, W))
        M(box(bm, (sx * 0.485, 0.365, 0.8475), (0.30, 0.02, 0.145), 0.0, W))
    M(box(bm, (0, 0.235, 0.9275), (1.27, 0.28, 0.015), b2, W))
    M(box(bm, (0, 0.255, 1.07), (1.30, 0.24, 0.02), b2, W))
    M(box(bm, (0, 0.365, 1.0), (1.27, 0.02, 0.125), 0.0, W))
    tt = tagn()
    for k in range(1, 6): M(box(bm, (-0.635 + 1.27 * k / 6, 0.255, 1.0), (0.012, 0.24, 0.125), 0.0, W, tag=tt))
    for sx in (-1, 1):  # cajones pequenos de la corona + tirador de lengueta plana
        M(box(bm, (sx * 0.4925, 0.105, 0.8475), (0.279, 0.02, 0.130), b2, T(1.0 + 0.03 * sx)))
    # astillas D3 (geometria): 2 en el zocalo frontal, 1 en esquina del tablero (>=12 mm), 1 en un frente de cajon
    for (c, s, rz) in (((-0.55, -0.337, 0.045), (0.016, 0.003, 0.002), 0.35), ((0.40, -0.337, 0.03), (0.012, 0.003, 0.002), -0.5),
                        ((0.672, -0.367, TOP + 0.0015), (0.020, 0.003, 0.003), 0.7), ((0.48, -0.357, 0.50), (0.014, 0.0025, 0.002), 0.2)):
        mi(box(bm, c, s, 0.0, LIGHT, rotz=rz), 0)
    return bm


# ------------------------------------------------------------------ metal propio (laton/hierro, cobre, esmalte)
def build_metal():
    bm = new_bm(); xp = 0.672
    # cerradura de rueda en el costado derecho del pedestal derecho
    yc, zc = -0.160, 0.40; ys = yc + 0.042
    lock = box(bm, (xp + 0.002, yc - 0.03, zc), (0.004, 0.14, 0.22), 0.001, W); SPECIAL[lock[0][bm.faces.layers.int['tag']]] = 1.6
    # rueda: 24 dientes reales, modulo 3,5 mm, tip r=0.0455
    r_root, r_tip = 0.0376, 0.0455; pts = []
    for i in range(24):
        th = math.radians(i * 15)
        for dr, dt in ((r_root, -6.5), (r_tip, -2.6), (r_tip, 2.6), (r_root, 6.5)):
            a = th + math.radians(dt); pts.append((yc + dr * math.cos(a), zc + dr * math.sin(a)))
    tbm = new_bm(); prism(tbm, pts, xp + 0.010, xp + 0.020, W)
    ft = _merge(bm, tbm, tagn(), W); tbm.free()
    cyl(bm, (xp + 0.007, yc, zc), 0.012, 0.006, 'X', 10, color=W)
    # manivela
    ang = math.radians(-35); ex, ez = yc + 0.05 * math.cos(ang), zc + 0.05 * math.sin(ang)
    box(bm, ((xp + 0.0225), (yc + ex) / 2, (zc + ez) / 2), (0.003, 0.05, 0.008), 0.001, W, rotx=-ang)
    cyl(bm, (xp + 0.0255, ex, ez), 0.0045, 0.0065, 'X', 8, color=T(0.5))
    # guia con cremallera: carril derecho, carril izquierdo en dos tramos, barra y 45 dientes
    box(bm, (xp + 0.011, ys + 0.012, 0.40), (0.022, 0.004, 0.50), 0.0005, IRON)
    for z0, z1 in ((0.15, 0.34), (0.46, 0.65)): box(bm, (xp + 0.011, ys - 0.012, (z0 + z1) / 2), (0.022, 0.004, z1 - z0), 0.0005, IRON)
    box(bm, (xp + 0.014, ys + 0.003, 0.40), (0.012, 0.008, 0.50), 0.0004, IRON)
    tt = tagn()
    for k in range(45): box(bm, (xp + 0.014, ys - 0.0055, 0.16 + k * 0.011), (0.012, 0.0055, 0.0055), 0.0, IRON, tag=tt)
    # tubo neumatico (cobre): Ø0.05 desde el suelo, tras el pedestal izquierdo
    mc = lambda fs: mi(fs, 1)
    tx, ty = -0.30, 0.347; zel = 0.875
    mc(cyl(bm, (tx, ty, zel / 2), 0.025, zel, 'Z', 12, color=W)); mc(cyl(bm, (tx + 0.12, ty, zel), 0.025, 0.24, 'X', 12, color=W))
    mc(dome(bm, (tx, ty, zel), 0.0275, 'Z', 1, W, 10)); mc(dome(bm, (tx, ty, zel), 0.0275, 'Z', -1, W, 10)); mc(dome(bm, (tx + 0.24, ty, zel), 0.0275, 'Z', 1, W, 10)); mc(dome(bm, (tx + 0.24, ty, zel), 0.0275, 'Z', -1, W, 10))
    mc(cyl(bm, (tx + 0.24, ty, zel - 0.05), 0.025, 0.10, 'Z', 12, color=W))
    mc(cyl(bm, (tx, ty - 0.0225, zel), 0.012, 0.045, 'Y', 8, color=W))      # te hacia el manometro
    # cesta de tubos: marco de alambre (hierro)
    bx, bz = tx + 0.24, 0.80
    for sx in (-1, 1):
        for sy in (-1, 1): box(bm, (bx + sx * 0.04, 0.342 + sy * 0.028, 0.8025), (0.004, 0.004, 0.055), 0.0, IRON)
    for z in (0.778, 0.828):
        for sy in (-1, 1): box(bm, (bx, 0.342 + sy * 0.028, z), (0.084, 0.004, 0.004), 0.0, IRON)
        for sx in (-1, 1): box(bm, (bx + sx * 0.04, 0.342, z), (0.004, 0.060, 0.004), 0.0, IRON)
    tt = tagn()
    for k in range(5): box(bm, (bx - 0.032 + k * 0.016, 0.342, 0.778), (0.003, 0.058, 0.003), 0.0, IRON, tag=tt)
    # brazo de hierro de la bombilla atornillado al costado derecho de la corona
    box(bm, (0.652, 0.17, 1.0), (0.004, 0.07, 0.09), 0.001, IRON)
    for dy, dz in ((-0.025, 0.03), (0.025, 0.03), (-0.025, -0.03), (0.025, -0.03)): dome(bm, (0.654 + 0.0005, 0.17 + dy, 1.0 + dz), 0.004, 'X', 1, IRON, 6)
    box(bm, (0.662, 0.115, 1.0), (0.012, 0.11, 0.012), 0.001, IRON)
    cyl(bm, (0.662, 0.06, 0.985), 0.014, 0.03, 'Z', 10, color=W)      # portalamparas de laton
    cyl(bm, (0.662, 0.06, 0.968), 0.0125, 0.004, 'Z', 10, color=T(0.7))
    # esmalte: ampolla (vidrio opalino de bombilla, unica excepcion de rugosidad) + filamento
    for f in dome(bm, (0.662, 0.06, 0.935), 0.03, 'Z', -1, W, 12) + dome(bm, (0.662, 0.06, 0.935), 0.03, 'Z', 1, W, 12): f.material_index = 2
    for f in cyl(bm, (0.662, 0.06, 0.96), 0.012, 0.02, 'Z', 8, r2=0.02, color=W): f.material_index = 2
    for k in range(6): box(bm, (0.662, 0.06 + 0.005 * math.cos(k), 0.935 - 0.008 + k * 0.004), (0.012, 0.0015, 0.0015), 0.0, (1.6, 1.3, 0.8, 1), rotz=k * 0.5)
    return bm


# ------------------------------------------------------------------ cajon central (objeto aparte, pivote atras-centro, cerrado en 0)
def build_drawer_c():
    bm = new_bm(); ox, oy, oz = 0.0, 0.145, 0.675
    fz = 0.68 - oz
    box(bm, (0, -0.341 - oy, fz), (0.55, 0.02, 0.084), 0.002, W)
    for sx in (-1, 1):
        box(bm, (sx * 0.2625, -0.095 - oy + 0.0, 0.0), (0.012, 0.48, 0.07), 0.0015, W)
        for k in range(3): box(bm, (sx * 0.2683, -0.3235 - oy, -0.02 + k * 0.022), (0.003, 0.011, 0.011), 0.0006, LIGHT)   # colas de milano
        for k in range(3): box(bm, (sx * 0.2683, -0.3235 - oy, -0.009 + k * 0.022), (0.003, 0.011, 0.011), 0.0006, T(0.55))   # espigas oscuras
    box(bm, (0, -0.095 - oy, -0.031), (0.51, 0.48, 0.008), 0.001, W)
    box(bm, (0, -0.007, 0.0), (0.51, 0.012, 0.07), 0.001, W)
    return bm


# ------------------------------------------------------------------ UV: islas por (etiqueta, eje dominante), empaquetado por estanterias en 2048^2
def uv_pack(bms, dens=560.0, size=2048, pad=2):
    isl = []
    for bm in bms:
        bm.normal_update(); tl = bm.faces.layers.int["tag"]; uvl = bm.loops.layers.uv.verify(); groups = {}
        for f in bm.faces:
            n = f.normal; ax = max(range(3), key=lambda i: abs(n[i])); groups.setdefault((f[tl], ax, 1 if n[ax] > 0 else -1), []).append(f)
        for (tg, ax, sg), fl in groups.items():
            ia, ib = {0: (1, 2), 1: (0, 2), 2: (0, 1)}[ax]
            co = [(l.vert.co[ia] * (1 if sg > 0 or ax == 2 else 1), l.vert.co[ib]) for f in fl for l in f.loops]
            u0, u1 = min(c[0] for c in co), max(c[0] for c in co); v0, v1 = min(c[1] for c in co), max(c[1] for c in co)
            isl.append((bm, fl, ia, ib, u0, v0, u1 - u0, v1 - v0, SPECIAL.get(tg, 0.45 if (ax == 2 and sg < 0) else (0.6 if (ax == 1 and sg > 0) else 1.0)), uvl))
    def pack(d):
        x = y = rowh = 0; plc = []
        for it in sorted(isl, key=lambda t: -t[7] * t[8]):
            w = it[6] * d * it[8] + 2 * pad; h = it[7] * d * it[8] + 2 * pad
            if x + w > size: x = 0; y += rowh; rowh = 0
            plc.append((it, x, y)); x += w; rowh = max(rowh, h)
        return y + rowh, plc
    while True:
        hh, plc = pack(dens)
        if hh <= size: break
        dens *= 0.997
    for it, x, y in plc:
        bm, fl, ia, ib, u0, v0, w, h, fac, uvl = it; d = dens * fac
        for f in fl:
            for l in f.loops: l[uvl].uv = ((x + pad + (l.vert.co[ia] - u0) * d) / size, (y + pad + (l.vert.co[ib] - v0) * d) / size)
    return dens, hh, len(isl)


# ------------------------------------------------------------------ ensamblaje
def bake_pass(): pass


def build_all():
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    for c in list(bpy.data.collections): bpy.data.collections.remove(c)
    bmb = build_body(1); bmm = build_metal(); bmd = build_drawer_c()
    for bmx in (bmb, bmm, bmd):
        bmx.normal_update(); bmesh.ops.delete(bmx, geom=[f for f in bmx.faces if f.normal.z < -0.9 and f.calc_center_median().z < 0.002], context='FACES')
    dens, hh, ni = uv_pack([bmb, bmm, bmd])
    body = to_obj(bmb, "desk_pedestal_oak_body", [MT["sp_oak"], MT["sp_mahogany"], MT["sp_leather"]]); smooth(body)
    mtl = to_obj(bmm, "desk_pedestal_oak_metal", [MT["sp_brass"], MT["sp_copper"], MT["sp_enamel"]]); smooth(mtl)
    dc = to_obj(bmd, "desk_pedestal_oak_drawer_c", [MT["sp_oak"]], loc=(0.0, 0.145, 0.675)); smooth(dc)
    # herrajes enlazados (la malla es la de la biblioteca)
    n = [0]
    def inst(mesh, loc, rz=0.0, name="hw"):
        n[0] += 1; ob = bpy.data.objects.new("desk_pedestal_oak_%s_%02d" % (name, n[0]), HW[mesh]); ob.location = loc; ob.rotation_euler[2] = rz; COL.objects.link(ob); return ob
    H = [0.12, 0.16, 0.24]; rails = [0.03, 0.0225, 0.0225, 0.05]
    for sx in (-1, 1):
        cx = sx * 0.48; z = 0.725 - rails[0]; slots = []
        for k, h in enumerate(H):
            slots.append((z - h / 2, h)); z -= h + (rails[k + 1] if k < 2 else 0)
        for k, (zc, h) in enumerate(slots):
            dz = -0.003 if (sx == -1 and k == 2) else 0.0
            if k == 0: pos = [(cx, zc - 0.012)]
            else: pos = [(cx - 0.075, zc), (cx + 0.075, zc)]
            for j, (x, zz) in enumerate(pos):
                porc = (sx == -1 and k == 2 and j == 1) or (sx == 1 and k == 0)
                inst("sp_pull_porcelain" if porc else "sp_pull_brass", (x, -0.351, zz + dz), name="pull")
            if sx == 1: inst("sp_keyhole", (cx, -0.351, zc + dz + (0.032 if k == 0 else 0.0)), name="keyhole")
    for sx in (-0.075, 0.075):
        pb = inst("sp_pull_brass", (sx, -0.351, 0.68), name="pull"); pb.parent = dc; pb.matrix_parent_inverse = dc.matrix_world.inverted()   # cajon central (cuelga del cajon)
    # cantoneras: esquinas verticales de los pedestales (8), 3 remaches de 6 mm; una sin remache (oxido)
    for sx, (xl, xr) in ((-1, (-0.68, -0.28)), (1, (0.28, 0.68))):
        for (x, y, rz) in ((xl, -0.351, 0.0), (xr, -0.351, math.pi / 2), (xr, 0.325, math.pi), (xl, 0.325, 3 * math.pi / 2)):
            inst("sp_cantonera_missing" if (sx == 1 and x == xr and y < 0) else "sp_cantonera", (x, y, 0.665), rz, "cantonera")
    for k in range(3): pass
    # remaches de la placa de la cerradura (8, paso 60 mm, Ø9) y herrajes del tubo
    yc, zc = -0.160, 0.40
    for dy in (-0.06, 0.0, 0.06):
        for dz in (-0.06, 0.0, 0.06):
            if dy == 0 and dz == 0: continue
            inst("sp_rivet_9", (0.672 + 0.004, yc - 0.03 + dy, zc + dz), math.pi / 2, "rivet")
    tx, ty = -0.30, 0.347
    for z, rz in ((0.04, math.pi), (0.44, math.pi), (0.84, math.pi / 2)): inst("sp_clamp_tube", (tx, ty, z), rz, "clamp")
    inst("sp_fitting_tube", (tx, ty, 0.7425), 0.0, "fitting")
    inst("sp_manometer_63", (tx, ty - 0.040, 0.875), 0.0, "gauge")
    # colision: 4 cajas de 12 triangulos (rodillas libres)
    bmc = bmesh.new()
    for c, s in (((-0.48, -0.015, 0.3625), (0.40, 0.68, 0.725)), ((0.48, -0.015, 0.3625), (0.40, 0.68, 0.725)), ((0, 0, 0.7425), (1.40, 0.75, 0.035)), ((0, 0.235, 0.92), (1.30, 0.28, 0.32))):
        tb = bmesh.new(); bmesh.ops.create_cube(tb, size=1.0)
        for v in tb.verts: v.co = Vector((v.co.x * s[0] + c[0], v.co.y * s[1] + c[1], v.co.z * s[2] + c[2]))
        vm = {v: bmc.verts.new(v.co) for v in tb.verts}
        for f in tb.faces: bmc.faces.new([vm[v] for v in f.verts])
        tb.free()
    me = bpy.data.meshes.new("desk_pedestal_oak-convcolonly"); bmc.to_mesh(me); bmc.free()
    col = bpy.data.objects.new("desk_pedestal_oak-convcolonly", me); COL.objects.link(col); col.display_type = 'WIRE'; col.hide_render = True
    return dens, hh, ni


dens, hh, ni = build_all()
for o in bpy.data.objects: o.select_set(False)
print("UV density px/m", round(dens, 1), "atlas height used", round(hh), "islands", ni)
tr = 0; dg = bpy.context.evaluated_depsgraph_get()
for o in bpy.data.objects:
    if o.type == 'MESH' and not o.hide_render:
        t = sum(len(p.vertices) - 2 for p in o.evaluated_get(dg).to_mesh().polygons); tr += t; print(o.name, t) if not o.name.startswith("desk_pedestal_oak_pull") else None
print("TRIS", tr)
os.makedirs(os.path.dirname(OUT), exist_ok=True)
def joined(name, srcs):
    obs = []
    for o in srcs:
        c = o.copy(); c.data = o.evaluated_get(dg).to_mesh().copy(); c.parent = None; c.matrix_world = o.matrix_world.copy(); COL.objects.link(c); obs.append(c)
    bpy.ops.object.select_all(action='DESELECT')
    for c in obs: c.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]; bpy.ops.object.join(); j = bpy.context.view_layer.objects.active; j.name = name; j.data.name = name
    return j
vis = [o for o in bpy.data.objects if o.type == 'MESH' and not o.hide_render]
lodsrc = [o for o in vis if o.name != "desk_pedestal_oak-convcolonly"]
colH = bpy.data.collections.new("_high"); colL = bpy.data.collections.new("_lod"); sc.collection.children.link(colH); sc.collection.children.link(colL)
hi = joined("desk_pedestal_oak_high", [o for o in lodsrc if o.name in ("desk_pedestal_oak_body", "desk_pedestal_oak_metal", "desk_pedestal_oak_drawer_c")])
bv = hi.modifiers.new("bevel", 'BEVEL'); bv.width = 0.0025; bv.segments = 3; bv.limit_method = 'ANGLE'; bv.angle_limit = math.radians(25)
for c in hi.users_collection: c.objects.unlink(hi)
colH.objects.link(hi); hi.hide_render = True; hi.hide_set(True)
for nm, tgt in (("desk_pedestal_oak_lod1", 4800), ("desk_pedestal_oak_lod2", 1450)):
    lo = joined(nm, lodsrc); t0 = sum(len(p.vertices) - 2 for p in lo.data.polygons)
    md = lo.modifiers.new("dec", 'DECIMATE'); md.ratio = min(1.0, tgt / t0)
    bpy.context.view_layer.objects.active = lo; bpy.ops.object.modifier_apply(modifier="dec")
    print(nm, "tris", sum(len(p.vertices) - 2 for p in lo.data.polygons), "from", t0)
    for c in lo.users_collection: c.objects.unlink(lo)
    colL.objects.link(lo); lo.hide_render = True; lo.hide_set(True)
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
bpy.ops.file.make_paths_relative(); bpy.ops.wm.save_mainfile()
