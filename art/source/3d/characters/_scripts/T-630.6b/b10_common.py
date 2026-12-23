# T-630.6b b10: ropa comun sobre tiny_human_v3d (rig bajado al marco suelo). Guarda _work_common.blend
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rlib import *
from mats import M

bpy.ops.wm.open_mainfile(filepath=CH + "/tiny_human_v3d.blend")
sc = bpy.context.scene
rig = bpy.data.objects['TinyHuman_body.rig']
ob = lambda n: bpy.data.objects[n]
foot = zmin_group([ob('outfit_soles'), ob('outfit_boots')])
rig.location.z -= foot
bpy.context.view_layer.update()
print("[C] foot mm", foot / MM)
Mx = M()

C_BODY = get_coll('cuerpo'); C_COM = get_coll('ropa_comun')
for n in ['TinyHuman_body', 'TinyHuman_body.rig', 'beard_strands', 'brow_strands', 'eye_L', 'eye_L_lid', 'eye_R', 'eye_R_lid', 'hair_cards']:
    o = ob(n)
    for c in list(o.users_collection):
        c.objects.unlink(o)
    C_BODY.objects.link(o)


def bpos(name, tail=False):
    pb = rig.pose.bones[name]
    return (rig.matrix_world @ (pb.tail if tail else pb.head)) / MM


# ---- quitar lo viejo ----
for n in ['outfit_peto_back', 'outfit_peto_front', 'outfit_strap_L', 'outfit_strap_R', 'outfit_button', 'outfit_btnthread', 'outfit_peto_ties',
          'outfit_lacing', 'equip_hook', 'equip_lashing', 'equip_thimble', 'equip_thimble_straps']:
    bpy.data.objects.remove(ob(n), do_unlink=True)

# ---- jersey -> rodete + coraza + mangas (copias deformables) ----
jer = ob('outfit_jersey')
dg = bpy.context.evaluated_depsgraph_get()
je = jer.evaluated_get(dg); jm = je.to_mesh()
dom = []
for v in jer.data.vertices:
    best = max(v.groups, key=lambda g: g.weight) if len(v.groups) else None
    dom.append(jer.vertex_groups[best.group].name if best else '')
arm_f, rod_f, cor_f = [], [], []
for p in jm.polygons:
    cz = (je.matrix_world @ p.center).z / MM
    names = [dom[i] for i in p.vertices]
    isarm = sum(1 for nm in names if nm.startswith(('upperarm', 'lowerarm', 'hand'))) * 2 > len(names)
    isleg = sum(1 for nm in names if nm.startswith(('thigh', 'calf'))) * 2 > len(names)
    if isarm:
        arm_f.append(p.index)
    elif isleg:
        continue
    elif cz > 81.6:
        cx, cy = (je.matrix_world @ p.center).x / MM, (je.matrix_world @ p.center).y / MM
        if math.hypot(cx - 0.3, cy - 0.8) < 6.6:
            rod_f.append(p.index)
        else:
            cor_f.append(p.index)
    elif cz >= 45.5:
        cor_f.append(p.index)
je.to_mesh_clear()
print("[C] caras jersey arm/rod/cor", len(arm_f), len(rod_f), len(cor_f), "grupos", sorted(set(dom)))


def dup_part(src, name, keep, off, material, thick):
    o = src.copy(); o.data = src.data.copy(); o.name = name
    C_COM.objects.link(o)
    bm = bmesh.new(); bm.from_mesh(o.data)
    bm.faces.ensure_lookup_table()
    ks = set(keep)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.index not in ks], context='FACES')
    if name != 'v4_mangas':
        for _ in range(4):
            bm.faces.ensure_lookup_table()
            bad = [f for f in bm.faces if sum(1 for e in f.edges if e.is_boundary) >= 2]
            if not bad: break
            bmesh.ops.delete(bm, geom=bad, context='FACES')
    bm.normal_update()
    for v in bm.verts:
        v.co += v.normal * (off * MM)
    bm.to_mesh(o.data); bm.free()
    o.data.materials.clear(); o.data.materials.append(material)
    for p in o.data.polygons:
        p.use_smooth = True
    m = o.modifiers.new('grosor', 'SOLIDIFY')
    m.thickness = thick * MM; m.offset = -1.0
    return o

coraza = dup_part(jer, 'v4_coraza', cor_f, 0.35, Mx['rubber'], 1.0)
rodete = dup_part(jer, 'v4_rodete', rod_f, 0.6, Mx['wool'], 1.2)
mangas = dup_part(jer, 'v4_mangas', arm_f, 0.25, Mx['umbrella'], 0.4)
bpy.data.objects.remove(jer, do_unlink=True)

# ---- pantalon, botas, suelas ----
tro, boots, soles = ob('outfit_trousers'), ob('outfit_boots'), ob('outfit_soles')
for o, m in ((tro, Mx['canvas']), (boots, Mx['leather']), (soles, Mx['rubber']), (ob('equip_winch'), Mx['brass']), (ob('equip_thread'), Mx['linen'])):
    o.data.materials.clear(); o.data.materials.append(m)
    for c in list(o.users_collection):
        c.objects.unlink(o)
    C_COM.objects.link(o)
bpy.context.view_layer.update()

T_TORSO, bm_t = bvh_of([coraza, tro])
T_LEG, _ = bvh_of([tro])
T_SLV, _ = bvh_of([mangas])
T_ALL, _ = bvh_of([ob('TinyHuman_body'), coraza, rodete, ob('beard_strands'), mangas])
T_COR, _ = bvh_of([coraza])


def rad(theta, z, tree=T_TORSO, c=(0.0, 0.3)):
    d = Vector((math.sin(theta), -math.cos(theta), 0))
    c0 = Vector((c[0], c[1], z))
    dist, pt = ray(tree, c0 + d * 40, -d, 60)
    rho = 40 - dist if dist is not None else 9.0
    return c0 + d * rho, d


# ---- cinturon y diagonal ----
N = 64
bm = bmesh.new()
pts, nrm = [], []
for k in range(N):
    p, d = rad(2 * math.pi * k / N, 48.5)
    pts.append(p + d * 0.6); nrm.append(d)
ribbon(bm, pts, nrm, 8.0, 1.0, closed=True)
belt = new_obj('v4_cinturon', bm, Mx['leather'], C_COM)

bm = bmesh.new()
z0, kz = 62.0, 1.3
pts, nrm = [], []
for k in range(N):
    th = 2 * math.pi * k / N
    z = z0
    for _ in range(3):
        p, d = rad(th, z)
        z = z0 - kz * p.x
    p, d = rad(th, z)
    pts.append(p + d * 1.45); nrm.append(d)
ribbon(bm, pts, nrm, 8.0, 1.0, closed=True)
diag = new_obj('v4_diagonal', bm, Mx['leather'], C_COM)
p, d = rad(0, 48.5)
bm = bmesh.new()
fr_ = frame_from(d, (0, 0, 1))
for off_, sz_ in (((0, 3.5, 0), (10, 1.2, 1.4)), ((0, -3.5, 0), (10, 1.2, 1.4)), ((-4.4, 0, 0), (1.2, 8, 1.4)), ((4.4, 0, 0), (1.2, 8, 1.4)), ((0, 0, 0), (1.0, 6, 1.4))):
    box(bm, p + d * 1.4 + fr_ @ Vector(off_), sz_, fr_)
new_obj('v4_hebilla', bm, Mx['steel'], C_COM, smooth=False)

# ---- coraza: parche y 4 grapas en el costado derecho ----
th = -math.radians(55)
z = 62.0
bm = bmesh.new()
p, d = rad(th, z, tree=T_COR)
dist, hit, nrm_h = ray_n(T_COR, Vector((0, 0.3, z)) + d * 40, -d, 60)
n = Vector(nrm_h).normalized()
revolve(bm, [(0, 0), (6.0, 0), (6.0, 0.7), (5.3, 0.9), (0, 0.9)], p + n * 0.1, n, seg=28)
new_obj('v4_parche', bm, Mx['rubber_patch'], C_COM)
fr = frame_from(n, (0, 0, 1))
bm = bmesh.new()
for i in range(4):
    box(bm, p + n * 1.15 + fr @ Vector(((0.0), (i - 1.5) * 2.5, 0)), (10, 1.0, 0.6), fr)
new_obj('v4_grapas', bm, Mx['steel'], C_COM, smooth=False)

# ---- geofono en el pecho izquierdo + tubo a la oreja derecha ----
thg = math.radians(28)
pg, dg_ = rad(thg, 67.5, tree=T_COR)
dist, hit, nrm_h = ray_n(T_COR, Vector((0, 0.3, 67.5)) + dg_ * 40, -dg_, 60)
ng = Vector(nrm_h).normalized()
bm = bmesh.new()
revolve(bm, [(0, 0), (5.0, 0), (5.0, 3.0), (0, 3.0)], pg + ng * 0.2, ng, seg=28)
new_obj('v4_geofono', bm, Mx['steel'], C_COM)
bm = bmesh.new()
revolve(bm, [(0, 3.0), (4.0, 3.0), (4.0, 3.5), (0, 3.5)], pg + ng * 0.2, ng, seg=24)
new_obj('v4_geofono_membrana', bm, Mx['membrane'], C_COM)


def catmull(P, sub=6):
    out = []
    P = [Vector(p) for p in P]
    Q = [P[0]] + P + [P[-1]]
    for i in range(1, len(Q) - 2):
        p0, p1, p2, p3 = Q[i - 1], Q[i], Q[i + 1], Q[i + 2]
        for s in range(sub):
            t = s / sub
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
    out.append(P[-1])
    return out

ax_neck = (0.3, 0.8, 0)
ear = Vector((-6, 0.5, 90.5))
dist, hit, nrm_h = ray_n(T_ALL, Vector((-30, 0.5, 90.5)), Vector((1, 0, 0)), 40)
if hit is not None:
    ear = hit
print("[C] oreja derecha", tuple(round(c, 2) for c in ear))
ctrl = [pg + ng * 1.0 + Vector((0, 0, 4.5)), Vector((2.0, -9.2, 76.5)), Vector((0.0, -7.5, 82.8)), Vector((-3.6, -5.2, 87.0)), ear + Vector((-0.6, -0.6, 0.0))]
ctrl = [push_out(T_ALL, p, ax_neck, 0.9) if 0 < i < 4 else p for i, p in enumerate(ctrl)]
bm = bmesh.new()
tube(bm, catmull(ctrl), 0.6, seg=6)
new_obj('v4_geofono_tubo', bm, Mx['rubber'], C_COM)
bm = bmesh.new()
revolve(bm, [(0, 0), (1.4, 0), (1.4, 1.0), (0, 1.0)], ear + Vector((-0.5, 0, 0)), Vector((-1, 0, 0)), seg=12)
new_obj('v4_geofono_oliva', bm, Mx['steel'], C_COM)

# ---- ataduras de mangas ----
bm = bmesh.new()
for s in ('l', 'r'):
    for bn, t in (('upperarm_' + s, 0.9), ('lowerarm_' + s, 0.88)):
        h, tl = bpos(bn), bpos(bn, True)
        loop_band(bm, T_SLV, h + (tl - h) * t, tl - h, 0.35, 0.55, n=20, seg=6, ellip=1.4, r0=12)
new_obj('v4_ataduras_mangas', bm, Mx['linen'], C_COM)

# ---- botas: cana de camara, hasta 24 mm ----
def leg_c(s):
    th, kn, ft = bpos('thigh_' + s), bpos('calf_' + s), bpos('foot_' + s)
    def f(z):
        a, b = (kn, ft) if z < kn.z else (th, kn)
        t = (z - a.z) / (b.z - a.z) if abs(b.z - a.z) > 1e-6 else 0
        return a.lerp(b, t)
    return f

bm = bmesh.new()
for s in ('l', 'r'):
    stack_fit(bm, T_LEG, leg_c(s), [10.0, 12.0, 15.0, 19.0, 22.5, 24.0], [0.45, 0.55, 0.5, 0.55, 0.7, 0.95], thick=0.8, n=24, r0=8)
new_obj('v4_cana_botas', bm, Mx['rubber'], C_COM)

# ---- rodilleras (placas curvas pegadas a la pierna) ----
def wrap_plate(bm, tree, cfun, zc, hh, uw, off, thick, nu=7, nv=4, r0=8.0):
    outer, inner = [], []
    for i in range(nv + 1):
        z = zc + hh * (i / nv - 0.5) * 2 / 2 * 1.0
        z = zc - hh / 2 + hh * i / nv
        c = Vector(cfun(z)); c.z = z
        dist, pt = ray(tree, c + Vector((0, -r0, 0)), Vector((0, 1, 0)), r0 + 20)
        rho = (r0 - dist) if dist is not None else 4.5
        ro, ri = [], []
        for j in range(nu + 1):
            u = -uw / 2 + uw * j / nu
            ph = u / max(rho, 2.0)
            d = Vector((math.sin(ph), -math.cos(ph), 0))
            dd, pp = ray(tree, c + d * r0, -d, r0 + 20)
            rr = (r0 - dd) if dd is not None else rho
            ro.append(bm.verts.new(c + d * (rr + off + thick))); ri.append(bm.verts.new(c + d * (rr + off)))
        outer.append(ro); inner.append(ri)
    for i in range(nv):
        for j in range(nu):
            bm.faces.new((outer[i][j], outer[i][j + 1], outer[i + 1][j + 1], outer[i + 1][j]))
            bm.faces.new((inner[i][j], inner[i + 1][j], inner[i + 1][j + 1], inner[i][j + 1]))
    for i in range(nv):
        bm.faces.new((outer[i][0], outer[i + 1][0], inner[i + 1][0], inner[i][0]))
        bm.faces.new((outer[i][nu], inner[i][nu], inner[i + 1][nu], outer[i + 1][nu]))
    for j in range(nu):
        bm.faces.new((outer[0][j], inner[0][j], inner[0][j + 1], outer[0][j + 1]))
        bm.faces.new((outer[nv][j], outer[nv][j + 1], inner[nv][j + 1], inner[nv][j]))

bm = bmesh.new(); bs = bmesh.new(); bt = bmesh.new()
for s_, sx in (('l', 1), ('r', -1)):
    kn = bpos('calf_' + s_)
    cf = leg_c(s_)
    zc = kn.z + 0.5
    wrap_plate(bm, T_LEG, cf, zc, 13.0, 12.0, 0.25, 2.0, nu=12, nv=8)
    for j in (-1, 0, 1):
        wrap_plate(bt, T_LEG, cf, zc + j * 4.4, 3.0, 10.0, 2.2, 0.9, nu=10, nv=1)
    for dz in (-8.6, 8.6):
        cz = zc + dz
        loop_band(bs, T_LEG, cf(cz), (0, 0, 1), 0.5, 0.4, n=22, seg=6, ellip=2.5, r0=8)
new_obj('v4_rodilleras', bm, Mx['rubber'], C_COM)
new_obj('v4_rodilleras_tacos', bt, Mx['rubber_wear'], C_COM)
new_obj('v4_rodilleras_tiras', bs, Mx['leather'], C_COM)

# ---- hombrera derecha ----
T_SH, _ = bvh_of([ob('TinyHuman_body'), coraza, mangas])
def sh_hit(x):
    return ray_n(T_SH, Vector((x, 0.8, 115)), Vector((0, 0, -1)), 60)[1]
for xx in (-5,-6,-7,-8,-9,-10,-11,-12,-13): print("[C] sh", xx, sh_hit(xx))
p1, p2 = sh_hit(-9.0), sh_hit(-13.0)
print("[C] hombro derecho", p1, p2)
ax = (p2 - p1).normalized()
yv = Vector((0, 1, 0))
n = ax.cross(yv).normalized()
if n.z < 0: n = -n
fr = frame_from(n, (0, -1, 0))
ctr = (p1 + p2) * 0.5 + n * 0.9 + Vector((0, 0, 0))
bm = bmesh.new()
box(bm, ctr, (11, 10, 1.5), fr)
new_obj('v4_hombrera', bm, Mx['leather'], C_COM, smooth=False)

out = os.path.join(os.path.dirname(os.path.abspath(__file__)), '_work_common.blend')
bpy.ops.wm.save_as_mainfile(filepath=out)
print("[C] guardado", out)
