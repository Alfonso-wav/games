# T-630.2b fase 1: cara del humano diminuto. Parte de tiny_human_v0.blend (no lo sobreescribe) y escribe work2/th2_1.blend.
# Refina la malla alrededor de los ojos y de la quemadura, abre la fisura palpebral, apoya el borde de los parpados en el globo,
# hunde la cuenca, adelanta la ceja y modela cordones de quemadura. Quita ojos viejos, parpados de casquete y gorro de pelo.
import bpy, bmesh, math, sys, os
sys.path.insert(0, "./art/source/3d/characters/_scripts/T-630.2b")
from th_common import *
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
def log(*a): print("[F1]", *a, flush=True)
def mm(x): return x * 1e-3
bpy.ops.wm.open_mainfile(filepath=CH + "/tiny_human_v0.blend")
sc = bpy.context.scene
body = bpy.data.objects["TinyHuman_body"]; arm = bpy.data.objects["TinyHuman_body.rig"]
for n in ("eye_L", "eye_R", "eye_L_lid", "eye_R_lid", "hair_cap"):
    o = bpy.data.objects.get(n)
    if o: bpy.data.objects.remove(o, do_unlink=True)
me = body.data
bm = bmesh.new(); bm.from_mesh(me)
tri0 = sum(len(f.verts) - 2 for f in bm.faces)
log("tris inicio", tri0)
EYES = {"L": (+1, EYE_X), "R": (-1, -EYE_X)}
bvh = BVHTree.FromBMesh(bm)
SURF = {}
for side, (sx, ex) in EYES.items():
    hits = []; o = Vector((ex, -0.05, EYE_Z)); d = Vector((0, 1, 0))
    for k in range(4):
        h = bvh.ray_cast(o, d)
        if h[0] is None: break
        hits.append(round(h[0].y * 1e3, 2)); o = h[0] + d * 1e-5
    SURF[side] = hits[0]; log("ojo", side, "capas en el rayo (mm y)", hits)

# ---------- 1) refinado local ----------
def refine(sel_fn, label):
    bm.faces.ensure_lookup_table()
    fs = [f for f in bm.faces if sel_fn(f.calc_center_median())]
    es = list({e for f in fs for e in f.edges})
    bmesh.ops.subdivide_edges(bm, edges=es, cuts=1, use_grid_fill=True, quad_corner_type='STRAIGHT_CUT')
    log("refinado", label, "caras", len(fs))
for side, (sx, ex) in EYES.items():
    sy = SURF[side] * 1e-3
    for _k in range(1):
        refine(lambda c: ((c.x - ex) / mm(2.2)) ** 2 + ((c.z - EYE_Z) / mm(1.6)) ** 2 < 1 and c.y < sy + mm(1.2), "ojo " + side)
def in_burn(c):
    if c.z < NECK_Z or c.y > mm(-1.0): return False
    b, _, _ = burn_fields(np.array([c.x / S]), np.array([c.y / S]), np.array([c.z / S]))
    return b[0] > 0.35
refine(in_burn, "quemadura")
bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
bm.verts.ensure_lookup_table(); bm.faces.ensure_lookup_table()
dl = bm.verts.layers.deform.verify()
log("verts sin pesos tras refinar", sum(1 for v in bm.verts if len(v[dl]) == 0))

# ---------- 2) globo y parpados ----------
R_G = mm(0.80); R_L = R_G + mm(0.05)
CEN = {}
for side, (sx, ex) in EYES.items():
    CEN[side] = Vector((ex, mm(SURF[side]) * 0 + SURF[side] * 1e-3 + mm(0.88), EYE_Z))
    log("centro del globo", side, tuple(round(c * 1e3, 3) for c in CEN[side]))
def local(co, side):
    sx, ex = EYES[side]; return ((co.x - ex) * sx * 1e3, (co.z - EYE_Z) * 1e3)
for side in EYES:
    C = CEN[side]; sx, ex = EYES[side]
    inner = [f for f in bm.faces if f.calc_center_median().y < C.y - mm(0.2) and all(fis_inside(*local(v.co, side), side) for v in f.verts)]
    log("caras de la fisura", side, len(inner))
    bmesh.ops.delete(bm, geom=inner, context='FACES')
    bm.verts.ensure_lookup_table()
    outline = fis_outline(side)
    # borde: vertices del agujero proyectados sobre el contorno de la fisura
    rim = [v for v in bm.verts if v.is_boundary and abs(v.co.x - ex) < mm(1.3) and abs(v.co.z - EYE_Z) < mm(0.9) and v.co.y < C.y - mm(0.2)]
    for v in rim:
        u, w = local(v.co, side); r = math.hypot(u, w) + 1e-9; dx, dy = u / r, w / r
        lo, hi = 0.0, 1.6
        for _ in range(24):
            mid = (lo + hi) / 2
            if fis_inside(dx * mid, dy * mid, side): lo = mid
            else: hi = mid
        v.co.x = ex + sx * dx * lo * 1e-3; v.co.z = EYE_Z + dy * lo * 1e-3
        v.tag = True
    log("vertices de borde", side, len(rim))
    # perfil del parpado: ajuste de las capas exteriores y la cuenca
    for v in bm.verts:
        if v.co.y > C.y - mm(0.1): continue
        u, w = local(v.co, side)
        if abs(u) > 3.0 or abs(w) > 2.6: continue
        # distancia (mm) al contorno de la fisura
        dd = float(np.min(np.hypot(outline[:, 0] - u, outline[:, 1] - w)))
        rho = math.hypot(u, w)
        inside = fis_inside(u, w, side)
        lid = 1 - float(sm(0.0, 0.55, dd))
        rr = min(rho * 1e-3, 0.93 * R_L)
        y_sph = C.y - math.sqrt(R_L ** 2 - rr ** 2)
        y_new = v.co.y + lid * (y_sph - v.co.y) if not (v.tag and dd < 1e-3) else y_sph
        if getattr(v, "tag", False) and dd < 0.02: y_new = y_sph
        # cuenca hundida y ceja
        socket = 0.16e-3 * math.exp(-(rho / 1.9) ** 2)
        brow = -0.12e-3 * math.exp(-(((abs(u) - 0.1) / 1.5) ** 2 + ((w - 1.05) / 0.45) ** 2))
        bag = -0.07e-3 * math.exp(-((u / 1.3) ** 2 + ((w + 0.85) / 0.35) ** 2))
        v.co.y = y_new + socket + brow + bag
    for v in bm.verts: v.tag = False
bm.normal_update()

# ---------- 3) relieve de la quemadura (solo cabeza y cuello, nunca por debajo del cuello) ----------
bm.normal_update()
cnt = 0
for v in bm.verts:
    if v.co.z < NECK_Z or v.co.y > mm(-0.5) and abs(v.co.x) < mm(2): continue
    X = np.array([v.co.x / S]); Y = np.array([v.co.y / S]); Z = np.array([v.co.z / S])
    b, dd, tp = burn_fields(X, Y, Z)
    if b[0] < 0.02: continue
    edge = float(sm(0.0, 0.6, b[0]))
    # cordones: bandas a lo largo del eje de la quemadura, torcidas por ruido
    ph = (dd[0] / S / 1e3) / 0.9 + 1.6 * (fbm3(X, Y, Z, 60, 2, off=3.0)[0] - 0.5) + 0.35 * tp[0]
    cord = math.exp(-((ph - round(ph)) / 0.22) ** 2)
    pit = fbm3(X, Y, Z, 150, 2, off=8.0)[0] - 0.5
    d = float(b[0]) * (-0.07e-3 + 0.11e-3 * cord * edge + 0.05e-3 * pit)      # piel tensa y hundida, cordones de 0,11 mm
    v.co += v.normal * d; cnt += 1
log("vertices con relieve de quemadura", cnt)
bm.normal_update()
bm.to_mesh(me); bm.free(); me.update()
for p in me.polygons: p.use_smooth = True
log("tris cuerpo", sum(len(p.vertices) - 2 for p in me.polygons), "ngons", sum(1 for p in me.polygons if len(p.vertices) > 4))

# ---------- 3b) presupuesto: decimar la parte trasera de la cabeza (la tapa el pelo), nunca por debajo del cuello ----------
vg = body.vertex_groups.get("dec") or body.vertex_groups.new(name="dec")
nb = 0
gi_prot = [body.vertex_groups[n].index for n in ("ears", "lips", "nose") if n in body.vertex_groups]
Bv = burn_fields(np.array([v.co.x / S for v in me.vertices]), np.array([v.co.y / S for v in me.vertices]), np.array([v.co.z / S for v in me.vertices]))[0]
for v in me.vertices:
    if v.co.z <= mm(83.0): continue
    if any(g.group in gi_prot and g.weight > 0.01 for g in v.groups): continue
    if Bv[v.index] > 0.02: continue
    if v.co.y < mm(-5.0) and min(math.hypot(v.co.x - ex, v.co.z - EYE_Z) for (_, ex) in EYES.values()) < mm(3.6): continue
    if v.co.y < mm(-6.8) and v.co.z < mm(91.8) and v.co.z > mm(85.0) and abs(v.co.x) < mm(5.5) and False: continue
    vg.add([v.index], 1.0, 'REPLACE'); nb += 1
log("verts en la zona a decimar", nb, "tris cabeza (z>83)", sum(len(p.vertices) - 2 for p in me.polygons if all(me.vertices[i].co.z > mm(83) for i in p.vertices)))
if float(os.environ.get('DEC_RATIO', '0')) > 0:
  for m_ in body.modifiers: m_.show_viewport = False
  dm = body.modifiers.new("dec", 'DECIMATE'); dm.ratio = float(os.environ.get("DEC_RATIO", "0.35")); dm.vertex_group = "dec"; dm.invert_vertex_group = False; dm.use_collapse_triangulate = True
  bpy.context.view_layer.objects.active = body
  for o in bpy.data.objects: o.select_set(False)
  body.select_set(True)
  bpy.ops.object.modifier_apply(modifier="dec")
  for m_ in body.modifiers: m_.show_viewport = True
  body.vertex_groups.remove(body.vertex_groups["dec"])
me = body.data
log("tris cuerpo tras decimar", sum(len(p.vertices) - 2 for p in me.polygons))

# ---------- 4) ojos ----------
def make_eye(side):
    C = CEN[side]
    b2 = bmesh.new(); bmesh.ops.create_uvsphere(b2, u_segments=48, v_segments=24, radius=R_G, calc_uvs=True)
    for v in b2.verts:                                   # cornea algo abombada alrededor del polo del iris
        t = math.acos(max(-1, min(1, v.co.z / R_G)))
        if t < 0.55: v.co *= 1 + 0.055 * (1 - t / 0.55)
    bmesh.ops.rotate(b2, verts=b2.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(math.radians(85), 3, 'X'))
    bmesh.ops.translate(b2, verts=b2.verts, vec=C)
    m = bpy.data.meshes.new("eye_" + side); b2.to_mesh(m); b2.free()
    for p in m.polygons: p.use_smooth = True
    o = bpy.data.objects.new("eye_" + side, m); sc.collection.objects.link(o)
    hv = o.vertex_groups.new(name="head"); hv.add(list(range(len(m.vertices))), 1.0, 'REPLACE')
    o.parent = arm; am = o.modifiers.new("Armature", 'ARMATURE'); am.object = arm
    return o
for side in EYES: make_eye(side)
sc["lm2"] = {"cenL": list(CEN["L"]), "cenR": list(CEN["R"]), "R_G": R_G, "surfL": SURF["L"], "surfR": SURF["R"]}
bpy.ops.wm.save_as_mainfile(filepath=WORK + "/th2_1.blend")
log("OK")
