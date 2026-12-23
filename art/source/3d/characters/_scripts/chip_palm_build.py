# T-196 - chip `palm` de Orox (brief T-145.8 §2). Blender sin interfaz:
# blender.exe -b --python chip_palm_build.py -- [--out ruta.blend]
# Lee orox_v2.blend (solo lectura), anexa Orox en una copia de prueba, modela el modulo (placa de muneca + cable)
# y el parche de palma (pesado a la mano), alinea al socket y guarda chip_palm.blend.
import bpy, bmesh, math, random, json, sys, os
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
REPO = "."
SRC = REPO + "/art/source/3d/characters/orox_v2.blend"
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = argv[argv.index("--out") + 1] if "--out" in argv else REPO + "/art/source/3d/characters/chip_palm.blend"
bpy.ops.wm.read_factory_settings(use_empty=True)
rnd = random.Random(196)
# ---------- Orox (anexado, copia de prueba) ----------
with bpy.data.libraries.load(SRC, link=False) as (df, dt):
    dt.objects = list(df.objects)
tcol = bpy.data.collections.new("test_orox"); bpy.context.scene.collection.children.link(tcol)
for o in dt.objects:
    if o: tcol.objects.link(o)
rig = bpy.data.objects["Orox_rig"]; body = bpy.data.objects["Orox_body"]
for o in tcol.objects:
    if o.name.endswith("_viz"): o.hide_viewport = True; o.hide_render = True
rig.animation_data_clear()      # pose de reposo (socket medido en reposo)
def sock(name): return rig.matrix_world @ rig.data.bones[name].matrix_local
MF, MP = sock("socket_forearm_R"), sock("socket_palm_R")
dg = bpy.context.evaluated_depsgraph_get(); bev = body.evaluated_get(dg)
# ---------- paleta por etiqueta (albedo lineal, rugosidad) ----------
def lin(h):
    h = h.lstrip("#"); c = [int(h[i:i+2], 16) / 255 for i in (0, 2, 4)]
    return tuple((x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4) for x in c)
TAGS = {0: (lin("#1C1D21"), 0.80),   # dy_soot pintado
        1: (lin("#4A4C52"), 0.52),   # dy_iron en arista saltada
        2: (lin("#1D1E21"), 0.82),   # ms_orox_tape / cincha / cable
        3: (lin("#2F3034"), 0.92),   # lona vieja ms_orox_cloth_old
        4: (lin("#4A4A50"), 0.90),   # hilo ceniza ms_orox_thread
        5: (lin("#6A6C72"), 0.50),   # tornillo cambiado, hierro mas claro
        6: (lin("#6B4A32"), 0.55),   # dy_copper_old (solo punta de cable y 1 tornillo)
        7: (lin("#6E4A1E"), 0.60),   # Kapton ambar sucio, SIN emision
        8: (lin("#5A5C62"), 0.66),   # placa gris de palma, hierro gastado
        9: (lin("#2A2B30"), 0.78)}   # panel elevado de la placa, un punto mas claro
# ---------- constructor ----------
class Mesh:
    def __init__(s):
        s.bm = bmesh.new(); s.tag = s.bm.faces.layers.int.new("tag"); s.mi = s.bm.faces.layers.int.new("mi"); s.part = s.bm.faces.layers.int.new("part")
        s.curpart = 0
    def face(s, vs, tag, mi=0):
        try: f = s.bm.faces.new(vs)
        except ValueError: return None
        f[s.tag] = tag; f[s.mi] = mi; f[s.part] = s.curpart; return f
    def v(s, p): return s.bm.verts.new(p)
    def prism(s, poly, y0, y1, tag, bottom=True, mi=0, axis="Y"):
        # poly = [(x,z)], extruye en Y de y0 a y1
        b = [s.v((x, y0, z)) for x, z in poly]; t = [s.v((x, y1, z)) for x, z in poly]; n = len(poly); fs = []
        fs.append(s.face(t[::-1], tag, mi))
        if bottom: fs.append(s.face(b, tag, mi))
        for i in range(n): fs.append(s.face([b[i], b[(i+1) % n], t[(i+1) % n], t[i]][::-1], tag, mi))
        return b, t, fs
    def box(s, c, h, tag, mi=0, M=None, bottom=True):
        pts = [(-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)]
        vs = []
        for a, b, d in pts:
            p = Vector((c[0] + a*h[0], c[1] + b*h[1], c[2] + d*h[2]))
            if M is not None: p = M @ p
            vs.append(s.v(p))
        q = [(0,1,2,3),(4,7,6,5),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)]
        if not bottom: q = q[1:]
        for f in q: s.face([vs[i] for i in f], tag, mi)
        return vs
    def tube(s, pts, r, sides, tag, mi=0, cap_end=True, cap_start=True):
        # tubo de seccion poligonal por transporte paralelo
        pts = [Vector(p) for p in pts]; rings = []
        t0 = (pts[1] - pts[0]).normalized(); ref = Vector((0, 0, 1)) if abs(t0.z) < 0.9 else Vector((1, 0, 0))
        nrm = t0.cross(ref).normalized()
        for i, p in enumerate(pts):
            t = ((pts[min(i+1, len(pts)-1)] - pts[max(i-1, 0)])).normalized()
            nrm = (nrm - t * nrm.dot(t)).normalized(); bn = t.cross(nrm)
            rings.append([s.v(p + (nrm * math.cos(2*math.pi*k/sides) + bn * math.sin(2*math.pi*k/sides)) * r) for k in range(sides)])
        for i in range(len(rings) - 1):
            for k in range(sides):
                s.face([rings[i][k], rings[i][(k+1) % sides], rings[i+1][(k+1) % sides], rings[i+1][k]][::-1], tag, mi)
        if cap_start: s.face(rings[0][::-1], tag, mi)
        if cap_end: s.face(rings[-1], tag, mi)
        return rings
    def loop(s, c, t, rin, rout, w, sides, tag):
        # lazada de cordon: anillo plano alrededor del cable (sin cara interior)
        t = Vector(t).normalized(); ref = Vector((0, 0, 1)) if abs(t.z) < 0.9 else Vector((1, 0, 0)); n = t.cross(ref).normalized(); bn = t.cross(n)
        c = Vector(c); R = []
        for off, rad in ((-w/2, rin), (-w/2, rout), (w/2, rout), (w/2, rin)):
            R.append([s.v(c + t*off + (n*math.cos(2*math.pi*k/sides) + bn*math.sin(2*math.pi*k/sides)) * rad) for k in range(sides)])
        for a, b in ((0, 1), (1, 2), (2, 3)):
            for k in range(sides): s.face([R[a][k], R[a][(k+1) % sides], R[b][(k+1) % sides], R[b][k]], tag)
    def strip(s, path, zc, zw, th, tag, axis_z=True):
        # banda de tela (cincha) siguiendo un perfil 2D (u,y) y ancho zw; axis_z: u=x, ancho en z; si no u=z, ancho en x
        N = len(path); nr = []
        for i in range(N):
            a = Vector(path[max(i-1, 0)]); b = Vector(path[min(i+1, N-1)]); d = (b - a); nr.append(Vector((-d[1], d[0])).normalized())
        def P(u, y, w): return (u, y, w) if False else None
        L = []
        for side in (-1, 1):
            w = zc + side * zw / 2
            for sgn in (-1, 1):
                row = []
                for i in range(N):
                    u = path[i][0] + nr[i][0] * sgn * th/2; y = path[i][1] + nr[i][1] * sgn * th/2
                    row.append(s.v((u, y, w) if axis_z else (w, y, u)))
                L.append(row)
        # L[0]=side-1/in, L[1]=side-1/out, L[2]=side+1/in, L[3]=side+1/out
        for i in range(N - 1):
            s.face([L[1][i], L[1][i+1], L[3][i+1], L[3][i]], tag)       # exterior
            s.face([L[2][i], L[2][i+1], L[0][i+1], L[0][i]], tag)       # interior
            s.face([L[0][i], L[0][i+1], L[1][i+1], L[1][i]], tag)       # lado -
            s.face([L[3][i], L[3][i+1], L[2][i+1], L[2][i]], tag)       # lado +
        s.face([L[0][0], L[1][0], L[3][0], L[2][0]], tag); s.face([L[1][-1], L[0][-1], L[2][-1], L[3][-1]], tag)
    def xform(s, n0, M):
        s.bm.verts.ensure_lookup_table(); bmesh.ops.transform(s.bm, matrix=M, verts=list(s.bm.verts)[n0:])
    def count(s): s.bm.verts.ensure_lookup_table(); return len(s.bm.verts)
    def tris(s): return sum(len(f.verts) - 2 for f in s.bm.faces)
    def bevel(s, edges, off, tag):
        r = bmesh.ops.bevel(s.bm, geom=edges, offset=off, segments=1, affect="EDGES")
        for f in r["faces"]: f[s.tag] = tag
        return r
def finish(m, name, accent_mat, base_mat):
    bm = m.bm; bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    me = bpy.data.meshes.new(name); bm.to_mesh(me)
    ca = me.color_attributes.new("Col", "FLOAT_COLOR", "CORNER"); ra = me.attributes.new("Rgh", "FLOAT", "CORNER")
    tg = [f[m.tag] for f in bm.faces]; mi = [f[m.mi] for f in bm.faces]
    for f, poly in zip(tg, me.polygons):
        col, rg = TAGS[f]; j = 1 + (rnd.random() - 0.5) * 0.24
        for li in poly.loop_indices:
            ca.data[li].color = (col[0]*j, col[1]*j, col[2]*j, 1); ra.data[li].color if False else None
            ra.data[li].value = min(1, max(0.3, rg + (rnd.random() - 0.5) * 0.06))
    for p, i in zip(me.polygons, mi): p.material_index = i
    me.materials.append(base_mat); me.materials.append(accent_mat)
    for p in me.polygons: p.use_smooth = False
    return me
# ---------- materiales ----------
def mk_module_mat():
    m = bpy.data.materials.new("ms_orox_module"); m.use_nodes = True; nt = m.node_tree
    pb = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    vc = nt.nodes.new("ShaderNodeVertexColor"); vc.layer_name = "Col"
    at = nt.nodes.new("ShaderNodeAttribute"); at.attribute_name = "Rgh"; at.attribute_type = "GEOMETRY"
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 260; nz.inputs["Detail"].default_value = 6
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.08; bp.inputs["Distance"].default_value = 0.002
    nt.links.new(vc.outputs["Color"], pb.inputs["Base Color"]); nt.links.new(at.outputs["Fac"], pb.inputs["Roughness"])
    nt.links.new(nz.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], pb.inputs["Normal"])
    pb.inputs["Metallic"].default_value = 0.0; pb.inputs["Specular IOR Level"].default_value = 0.2
    return m
base_mat = mk_module_mat()
eye = bpy.data.materials["ms_orox_eye_L"]; acc = eye.copy(); acc.name = "ms_orox_module_accent"
ab = next(n for n in acc.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
eye_str = next(n for n in eye.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Emission Strength"].default_value
ab.inputs["Emission Strength"].default_value = eye_str * 0.4     # montado/reposo 0,4 (brief: 0,3-0,5); ojos = 1,0
ab.inputs["Roughness"].default_value = 0.5
for k in list(acc.keys()): pass
# ============ MODULO (marco del socket: +Y sale, +Z arriba/codo, +X = Y x Z; origen en la cara de contacto) ============
M = Mesh(); skin = -0.0156     # medido por rayo: la piel esta 1,56 cm bajo el hueso socket; la almohadilla lo cubre
# almohadilla de lona
b, t, fs = M.prism([(-0.037,-0.057),(0.037,-0.057),(0.037,0.057),(-0.037,0.057)], skin, -0.001, 3)
M.bevel([e for f in fs[:1] for e in f.edges], 0.0015, 3)
# placa (octogono achaflanado 0,06 x 0,10), 0 a 0,022
c = 0.006; hx, hz = 0.03, 0.05
poly = [(-hx+c,-hz),(hx-c,-hz),(hx,-hz+c),(hx,hz-c),(hx-c,hz),(-hx+c,hz),(-hx,hz-c),(-hx,-hz+c)]
b, t, fs = M.prism(poly, -0.0005, 0.022, 0)
# abolladura: la esquina (+x,+z) se hunde 1,5 mm hacia dentro y 1,5 mm abajo
M.bm.verts.ensure_lookup_table()
for v in M.bm.verts:
    if abs(v.co.x - hx) < 0.0075 and abs(v.co.z - hz) < 0.0075 and v.co.y > -0.0004 and (v.co.x > hx - c - 0.001 and v.co.z > hz - c - 0.001) and (v.co.x + v.co.z) > (hx + hz - 2*c - 0.001):
        d = Vector((-1, 0, -1)).normalized() * 0.0015; v.co += Vector((d.x, 0, d.z))
        if v.co.y > 0.01: v.co.y -= 0.0015
def fix(m): bmesh.ops.recalc_face_normals(m.bm, faces=list(m.bm.faces)); m.bm.normal_update()
fix(M)
def topface(m, ycut): return [f for f in m.bm.faces if len(f.verts) >= 8 and all(v.co.y > ycut for v in f.verts) and f.normal.y > 0.9][0]
top = topface(M, 0.019)
M.bevel(list(top.edges), 0.0012, 1)
fix(M)
top = topface(M, 0.019)
r = bmesh.ops.inset_region(M.bm, faces=[top], thickness=0.0045, depth=0)
for f in r["faces"]: f[M.tag] = 9
top[M.tag] = 9
for v in top.verts: v.co.y += 0.0006
PTOP = 0.0226
# cincha 2x2: 2 de envoltura (en X) y 2 longitudinales (en Z), 8 mm, cosidas
def arc_profile(h):
    return [(-0.0445,skin+0.0012),(-0.0395,skin+0.0006),(-0.0385,-0.0010),(-0.0315,0.0015),(-0.0315,h),(-0.0150,h),(0.0,h),(0.0150,h),(0.0315,h),(0.0315,0.0015),(0.0385,-0.0010),(0.0395,skin+0.0006),(0.0445,skin+0.0012)]
for zc in (-0.028, 0.028): M.strip(arc_profile(PTOP + 0.0010), zc, 0.008, 0.002, 2)
lp = [(-0.0650,skin+0.0012),(-0.0595,skin+0.0006),(-0.0580,-0.0010),(-0.0540,0.0015),(-0.0510,0.0215),(-0.0450,PTOP+0.0030),(0.0,PTOP+0.0030),(0.0450,PTOP+0.0030),(0.0510,0.0215),(0.0540,0.0015),(0.0580,-0.0010),(0.0595,skin+0.0006),(0.0650,skin+0.0012)]
for xc in (-0.012, 0.012): M.strip(lp, xc, 0.008, 0.002, 2, axis_z=False)
# tornillos (2): uno cambiado (hierro claro) y uno con cobre viejo; cabeza ranurada
def screw(x, z, tag):
    b, t, fs = M.prism([(x + 0.0035*math.cos(2*math.pi*k/8), z + 0.0035*math.sin(2*math.pi*k/8)) for k in range(8)], PTOP - 0.0005, PTOP + 0.0030, tag, bottom=False)
    fix(M); top = [f for f in M.bm.faces if len(f.verts)==8 and all(abs(v.co.y-(PTOP+0.0030))<1e-6 for v in f.verts) and abs(sum(v.co.x for v in f.verts)/8-x)<1e-6][0]; r = bmesh.ops.inset_region(M.bm, faces=[top], thickness=0.0012, depth=0)
    for v in top.verts: v.co.y -= 0.0007
screw(-0.0225, 0.0385, 5); screw(0.0225, -0.0385, 6)
# piloto azul de 3 mm, reposo 0,4 (unico emisivo; material accent)
b, t, fs = M.prism([(0.0015*math.cos(2*math.pi*k/8), 0.0015*math.sin(2*math.pi*k/8) - 0.001) for k in range(8)], PTOP - 0.0005, PTOP + 0.0012, 0, bottom=False, mi=1)
PILOT_TOP = PTOP + 0.0012
# pasacable y primer tramo del cable (sale de la placa por el extremo de la muneca, -Z)
M.box((0.014, 0.0095, -0.0505), (0.0052, 0.0033, 0.0030), 0)
stub = [(0.014, 0.0095, -0.049), (0.014, 0.0088, -0.0535), (0.0145, 0.0035, -0.0575), (0.015, -0.0050, -0.0590), (0.0155, skin + 0.0020, -0.0600)]
M.tube(stub, 0.0020, 6, 2)
# 3 lazadas de cordon (ceniza) y un parche de cinta Kapton ambar sucio sobre la funda rota (< 1 cm2, sin emision)
def pt_on(p, u):   # punto y tangente a lo largo de la polilinea
    L = [(Vector(stub[i+1]) - Vector(stub[i])).length for i in range(len(stub)-1)]; d = u * sum(L)
    for i, l in enumerate(L):
        if d <= l or i == len(L) - 1: a, bb = Vector(stub[i]), Vector(stub[i+1]); return a.lerp(bb, min(d / l, 1)), (bb - a).normalized()
        d -= l
for u in (0.28, 0.5, 0.74):
    c_, t_ = pt_on(stub, u); M.loop(c_, t_, 0.0017, 0.0031, 0.0012, 6, 4)
c_, t_ = pt_on(stub, 0.62); M.loop(c_, t_, 0.0019, 0.0027, 0.0070, 6, 7)
M.bm.verts.ensure_lookup_table()
mesh_mod = finish(M, "chip_palm", acc, base_mat)
tris_mod = M.tris()
# ============ PARCHE DE PALMA + CABLE (malla de la mano: pesos a hand_R/forearm_R) ============
H = Mesh()
# marco de palma: origen = centro de la cara de la palma (socket_palm_R); +Y sale de la palma
Pinv = MP.inverted(); zc = -0.012
def ell(a, bq, n=20, ang0=0): return [(bq*math.cos(2*math.pi*k/n + ang0), zc + a*math.sin(2*math.pi*k/n + ang0)) for k in range(n)]   # (x,z) en marco de palma
rings = []
for (a, bq, y) in ((0.035, 0.025, 0.0), (0.0335, 0.0238, 0.0036), (0.0275, 0.0178, 0.0036), (0.0265, 0.0168, 0.0008)):
    rings.append([H.v((x, y, z)) for x, z in ell(a, bq)])
n = 20
for i in range(3):
    for k in range(n): H.face([rings[i][k], rings[i][(k+1) % n], rings[i+1][(k+1) % n], rings[i+1][k]][::-1], 3)
H.face([v for v in rings[3]][::1], 0)       # fondo oscuro (la tela abierta enseña el interior)
# placa gris con inicial grabada (6 mm, boolean) y 4 puntos de pulso (accent a 0,4)
pc = [(-0.0145+0.004, -0.023+zc), (0.0145-0.004, -0.023+zc), (0.0145, -0.023+0.004+zc), (0.0145, 0.023-0.004+zc), (0.0145-0.004, 0.023+zc), (-0.0145+0.004, 0.023+zc), (-0.0145, 0.023-0.004+zc), (-0.0145, -0.023+0.004+zc)]
Pl = Mesh(); Pl.prism(pc, 0.0008, 0.0030, 8, bottom=False); fix(Pl)
topP = [f for f in Pl.bm.faces if len(f.verts) == 8 and all(abs(v.co.y - 0.0030) < 1e-6 for v in f.verts)][0]
Pl.bevel(list(topP.edges), 0.0008, 1); fix(Pl)
# cortador: K de 6 mm de alto, trazo 0,8 mm, 0,7 mm de profundidad
Cu = Mesh(); xK = -0.0065; yc = 0.0030 - 0.0007 + 0.0020
Cu.box((xK - 0.0018, yc, zc), (0.0004, 0.0020 + 0.0005, 0.0030), 0)
for sg in (1, -1):
    ang = math.atan2(0.0030, 0.0024)
    Mr = Matrix.Translation((xK + 0.0006, 0, zc + sg*0.0015)) @ Matrix(((math.cos(sg*ang), 0, -math.sin(sg*ang), 0), (0, 1, 0, 0), (math.sin(sg*ang), 0, math.cos(sg*ang), 0), (0, 0, 0, 1)))
    Cu.box((0, yc, 0), (0.0021, 0.0025, 0.0004), 0, M=Mr)
fix(Cu)
def tmp_obj(m, name):
    me = bpy.data.meshes.new(name); m.bm.to_mesh(me); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o
po = tmp_obj(Pl, "tmp_plate"); co = tmp_obj(Cu, "tmp_cut")
bm_ = po.modifiers.new("b", "BOOLEAN"); bm_.operation = "DIFFERENCE"; bm_.solver = "EXACT"; bm_.object = co
dg2 = bpy.context.evaluated_depsgraph_get(); me2 = bpy.data.meshes.new_from_object(po.evaluated_get(dg2))
tagattr = me2.attributes.get("tag")
n_before = len(H.bm.faces); H.bm.from_mesh(me2)
H.bm.faces.ensure_lookup_table()
for i, f in enumerate(list(H.bm.faces)[n_before:]):
    f[H.tag] = (tagattr.data[i].value if tagattr else 8) if i < len(me2.polygons) else 8; f[H.mi] = 0; f[H.part] = 0
plate_tris_after = sum(len(f.verts) - 2 for f in list(H.bm.faces)[n_before:])
bpy.data.objects.remove(po); bpy.data.objects.remove(co)
dots = []
for k in range(4):
    z = zc + (k - 1.5) * 0.0105; x = 0.0072
    H.prism([(x + 0.0015*math.cos(2*math.pi*j/6), z + 0.0015*math.sin(2*math.pi*j/6)) for j in range(6)], 0.0030, 0.0038, 8, bottom=False, mi=1)
# puntadas ceniza: 14 radiales de 5 mm alrededor del ovalo, una mas larga
for k in range(14):
    ang = 2*math.pi*k/14 + 0.15; a_, b_ = 0.035 + 0.0045, 0.025 + 0.0045
    cx, cz = b_*math.cos(ang), zc + a_*math.sin(ang)
    L = 0.008 if k == 5 else 0.005; tx, tz = math.cos(ang)*0.0 + 0.0, 0.0
    dirx, dirz = math.cos(ang) / (b_), math.sin(ang) / (a_); nn = math.hypot(dirx, dirz); dirx, dirz = dirx/nn, dirz/nn
    Mrot = Matrix(((dirx, 0, -dirz), (0, 1, 0), (dirz, 0, dirx)))
    # caja delgada orientada radialmente (largo = L en el eje local X)
    pts = []
    for sx, sy, sz in ((-1,0,-1),(1,0,-1),(1,0,1),(-1,0,1)):
        pass
    H.box((0, 0.0004, 0), (L/2, 0.0004, 0.0004), 4, M=Matrix.Translation((cx, 0, cz)) @ Matrix(((dirx, 0, -dirz, 0), (0, 1, 0, 0), (dirz, 0, dirx, 0), (0, 0, 0, 1))), bottom=False)
H_palm_n = H.count()
# cable: tramo dorsal (muneca) + banda de cinta + tramo de palma (3 cm, 2 lazadas), punta de cobre pelada
def ray_out(p, d=Vector((1, 0, 0)), far=0.4):
    ok, loc, nn, i = bev.ray_cast(p - d*far*0.5, d, distance=far)
    return loc if ok else None
A = MF @ Vector((0.0155, skin + 0.0020, -0.0600))        # final del tramo del modulo
hand_top = 0.494
H.curpart = 1
dors = []
band_top = 0.486
for i in range(11):
    z = A.z + (band_top - 0.0005 - A.z) * i / 10; y = A.y + 0.0
    loc = None
    ok, loc_, nn, ii = bev.ray_cast(Vector((-0.5, y, z)), Vector((1, 0, 0)), distance=0.6)
    loc = loc_ if ok else Vector((A.x, y, z))
    dors.append(Vector((loc.x - 0.0021, y, z)))
dors[0] = A
# suavizado y banda
for _ in range(2):
    dors = [dors[0]] + [(dors[i-1] + dors[i]*2 + dors[i+1]) / 4 for i in range(1, len(dors)-1)] + [dors[-1]]
dors.append(dors[-1] + Vector((0.0045, 0, -0.0070)))      # se mete bajo la banda
H.tube(dors, 0.0020, 6, 2, cap_start=False)
# banda de cinta alrededor de la muneca/mano (bbox de la mano + 3 mm), 1,4 cm de alto
vg = {g.index: g.name for g in body.vertex_groups}
hv = [v.co for v in body.data.vertices if sum(g.weight for g in v.groups if vg[g.group] == "hand_R") > 0.5]
x0, x1 = min(v.x for v in hv), max(v.x for v in hv); y0, y1 = min(v.y for v in hv), max(v.y for v in hv)
H.curpart = 2
bz0, bz1 = 0.472, 0.486
bvs = H.box(((x0 + x1) / 2, (y0 + y1) / 2, (bz0 + bz1) / 2), ((x1 - x0) / 2 + 0.003, (y1 - y0) / 2 + 0.003, (bz1 - bz0) / 2), 2)
bx_out = x0 - 0.003; bx_in = x1 + 0.003
# tramo de palma: Bezier desde el borde inferior de la banda hasta el borde del parche; largo expuesto 3 cm
H.curpart = 3
pf = lambda x, y, z: MP @ Vector((x, y, z))
st = pf(0.006, 0.0030, 0.0)
st = Vector((bx_in + 0.0008, st.y, bz0 + 0.0030))
st_f = Pinv @ st
en_f = Vector((0.0, 0.0053, zc + 0.0205)); tip_f = Vector((0.0, 0.0042, zc + 0.0160))
def bez(p0, p1, p2, p3, n=10):
    return [(p0*(1-t)**3 + p1*3*(1-t)**2*t + p2*3*(1-t)*t**2 + p3*t**3) for t in [i/n for i in range(n+1)]]
def blen(pts): return sum((pts[i+1]-pts[i]).length for i in range(len(pts)-1))
lo, hi = 0.0, 0.05
for _ in range(30):
    mid = (lo + hi) / 2
    c1 = st_f + Vector((mid, 0.0, -0.002)); c2 = en_f + Vector((mid * 0.6, 0.0, 0.016))
    pts_f = bez(st_f, c1, c2, en_f); pts_f = [Vector((p.x, max(p.y, 0.0035) if i > 4 else p.y, p.z)) for i, p in enumerate(pts_f)]
    L_ = blen(pts_f)
    if L_ < 0.030: lo = mid
    else: hi = mid
palm_pts = [pf(*p) for p in pts_f]
# punta de cobre pelada: ultimos 3 mm bajando a la placa
H.tube(palm_pts, 0.0020, 6, 2, cap_start=False, cap_end=False)
tip_pts = [Vector(palm_pts[-1]), MP @ tip_f]
H.tube(tip_pts, 0.0011, 6, 6)
# lazadas en el tramo de palma (2) -> total 5 con las 3 del modulo
def pt_poly(P, u):
    Ls = [(P[i+1] - P[i]).length for i in range(len(P)-1)]; d = u * sum(Ls)
    for i, l in enumerate(Ls):
        if d <= l or i == len(Ls)-1: return P[i].lerp(P[i+1], min(d/l, 1)), (P[i+1]-P[i]).normalized()
        d -= l
for u in (0.38, 0.72):
    c_, t_ = pt_poly(palm_pts, u); H.loop(c_, t_, 0.0017, 0.0031, 0.0012, 6, 4)
# transformar la parte de palma (se construyo en marco de palma hasta H_palm_n) a mundo
H.bm.verts.ensure_lookup_table()
bmesh.ops.transform(H.bm, matrix=MP, verts=list(H.bm.verts)[:H_palm_n])
# boolean: inicial grabada (K de 6 mm, 0,7 mm de profundidad) -> aplicar solo a la placa gris
mesh_h = finish(H, "palm_patch", acc, base_mat)
tris_h = H.tris()
# objetos
mod_col = bpy.data.collections.new("chip_palm"); bpy.context.scene.collection.children.link(mod_col)
chip = bpy.data.objects.new("chip_palm", mesh_mod); mod_col.objects.link(chip); chip.location = (1.5, 0, 0)
mounted = bpy.data.objects.new("chip_palm_mounted", mesh_mod); tcol.objects.link(mounted)
P = rig.matrix_world @ rig.pose.bones["socket_forearm_R"].matrix @ Matrix.Translation((0, rig.pose.bones["socket_forearm_R"].length, 0))
mounted.parent = rig; mounted.parent_type = "BONE"; mounted.parent_bone = "socket_forearm_R"
mounted.matrix_parent_inverse = P.inverted() @ MF
patch = bpy.data.objects.new("palm_patch", mesh_h); tcol.objects.link(patch)
patch.parent = rig; patch.matrix_parent_inverse = rig.matrix_world.inverted()
for nm in ("hand_R", "forearm_R"): patch.vertex_groups.new(name=nm)
patch.data.update(); bm2 = bmesh.new(); bm2.from_mesh(mesh_h)
# pesos por parte: 0,1,3 -> mano; banda y tramo dorsal (parte 1,2) 50/50 con el antebrazo
pl = bm2.faces.layers.int.get("part")
part_of_vert = {}
bm2.free()
for poly, pr in zip(mesh_h.polygons, [0]*len(mesh_h.polygons)): pass
# las capas bmesh no pasan a la malla: recalcular desde H
partmap = {}
for f in H.bm.faces:
    for v in f.verts: partmap.setdefault(v.index, set()).add(f[H.part])
mh = patch.data
for vi, parts_ in partmap.items():
    if vi >= len(mh.vertices): continue
    if parts_ & {1, 2}: patch.vertex_groups["hand_R"].add([vi], 0.5, "REPLACE"); patch.vertex_groups["forearm_R"].add([vi], 0.5, "REPLACE")
    else: patch.vertex_groups["hand_R"].add([vi], 1.0, "REPLACE")
am = patch.modifiers.new("Armature", "ARMATURE"); am.object = rig
info = {"tris_module": tris_mod, "tris_patch_part": tris_h, "total_before_boolean": tris_mod + tris_h, "skin_gap_m": -skin, "dors_len_m": blen(dors), "palm_exposed_len_m": blen([Vector(p) for p in palm_pts]), "bez_bulge": mid}
# --- comprobaciones ---
vm = [v.co for v in mesh_mod.vertices]
info["module_local_bbox_m"] = [round(max(v[i] for v in vm) - min(v[i] for v in vm), 4) for i in range(3)]
info["module_local_min"] = [round(min(v[i] for v in vm), 4) for i in range(3)]; info["module_local_max"] = [round(max(v[i] for v in vm), 4) for i in range(3)]
dg3 = bpy.context.evaluated_depsgraph_get()
info["mounted_vs_socket_matrix_err"] = max(abs(a - b) for ra, rb in zip(mounted.matrix_world.to_4x4(), MF) for a, b in zip(ra, rb))
bvb = BVHTree.FromObject(body, dg3)
mv = [mounted.matrix_world @ v.co for v in mesh_mod.vertices]
bm3 = bmesh.new(); bm3.from_mesh(mesh_mod); bm3.transform(mounted.matrix_world)
bvm = BVHTree.FromBMesh(bm3); info["overlap_pairs_module_vs_body"] = len(bvm.overlap(bvb))
acc_area = sum(p.area for p in mesh_mod.polygons if p.material_index == 1) * 1e4
acc_area_top = acc_area / 2   # solo la cara visible (la tapa; el cilindro tiene lados)
info["module_emissive_cm2_all_faces"] = round(acc_area, 3)
info["patch_emissive_cm2_all_faces"] = round(sum(p.area for p in mesh_h.polygons if p.material_index == 1) * 1e4, 3)
info["plate_tris_patch"] = plate_tris_after
info["module_emissive_top_cm2"] = round(sum(p.area for p in mesh_mod.polygons if p.material_index == 1 and p.normal.y > 0.9) * 1e4, 3)
info["patch_emissive_top_cm2"] = round(sum(p.area for p in mesh_h.polygons if p.material_index == 1 and (MP.inverted().to_3x3() @ p.normal).y > 0.9) * 1e4, 3)
info["slots_module"] = [m.name for m in mesh_mod.materials]; info["slots_patch"] = [m.name for m in mesh_h.materials]
info["screws"] = 2; info["lazadas"] = 3 + 2
print("CHIP_INFO", json.dumps(info))
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print("SAVED", OUT)
