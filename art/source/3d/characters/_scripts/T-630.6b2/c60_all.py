# T-630.6b2 c60: por variante: medidas guardada, renders guardada, pose con herramienta en uso (IK + dedos), medidas, renders uso, silueta, oscuro.
# Uso: blender -b --python c60_all.py -- A|B
import sys, os, random, itertools
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from rlib import *
from mathutils import Euler
V = sys.argv[sys.argv.index('--') + 1]
CHR = "./art/source/3d/characters/"
bpy.ops.wm.open_mainfile(filepath=os.path.join(HERE, f'_work_{V}.blend'))
ob = lambda n: bpy.data.objects[n]
sc = bpy.context.scene
PX = f"C:/tmp/f_{V}_"
rig = ob('TinyHuman_body.rig'); body = ob('TinyHuman_body')
dg = lambda: bpy.context.evaluated_depsgraph_get()
def ev_pts(o):
    oe = o.evaluated_get(dg()); me = oe.to_mesh(); mw = oe.matrix_world
    p = [mw @ v.co * 1000 for v in me.vertices]; oe.to_mesh_clear(); return p
EQ = [o for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith('v4' + V + '_')]
TOOL = ob('v4A_barrena_guardada' if V == 'A' else 'v4B_garra_guardada')
HELM = [o for o in EQ if any(k in o.name for k in ('casco', 'lampara', 'barras'))]
# ---------- medidas guardada ----------
hz = max(q.z for o in HELM for q in ev_pts(o)); bz = max(q.z for q in ev_pts(body))
print(f"[M1] {V} altura con casco {hz:.2f} mm; cuerpo sin casco {bz:.2f}")
arm = ('upperarm', 'lowerarm', 'hand', 'index', 'middle', 'thumb', 'pinky', 'ring')
oe = body.evaluated_get(dg()); me = oe.to_mesh(); TP = []
for vt in me.vertices:
    gs = [g for g in vt.groups if body.vertex_groups[g.group].name in rig.data.bones]
    if gs:
        nm = body.vertex_groups[max(gs, key=lambda x: x.weight).group].name
        if not nm.startswith(arm): TP.append(oe.matrix_world @ vt.co * 1000)
oe.to_mesh_clear()
TP = [p for p in TP if p.z > 38]
G = [q for o in EQ for q in ev_pts(o)] + [q for n in ('v4_coraza', 'v4_rodete') for q in ev_pts(ob(n))]
al = TP + G
print(f"[M5] {V} torso con equipo sin brazos ancho {max(p.x for p in al)-min(p.x for p in al):.1f} fondo {max(p.y for p in al)-min(p.y for p in al):.1f} (x {min(p.x for p in al):.1f}..{max(p.x for p in al):.1f}; y {min(p.y for p in al):.1f}..{max(p.y for p in al):.1f})")
for nm_, ls_ in [(o.name, ev_pts(o)) for o in EQ] + [(n, ev_pts(ob(n))) for n in ('v4_coraza', 'v4_rodete')]:
    print("[M5d]", V, nm_, "y", round(min(q.y for q in ls_), 1), round(max(q.y for q in ls_), 1), "x", round(min(q.x for q in ls_), 1), round(max(q.x for q in ls_), 1)) if (max(q.y for q in ls_) > 20 or min(q.y for q in ls_) < -13 or min(q.x for q in ls_) < -17 or max(q.x for q in ls_) > 13) else None
print("[M5d] torso", V, "y", round(min(p.y for p in TP), 1), round(max(p.y for p in TP), 1), "x", round(min(p.x for p in TP), 1), round(max(p.x for p in TP), 1))
hom = [q for n in ('v4_hombrera', 'v4_hombrera_remaches') if n in bpy.data.objects for q in ev_pts(ob(n))]
al2 = al + hom
print(f"[M5] {V} con hombrera ancho {max(p.x for p in al2)-min(p.x for p in al2):.1f} fondo {max(p.y for p in al2)-min(p.y for p in al2):.1f} (x {min(p.x for p in al2):.1f}..{max(p.x for p in al2):.1f}; y {min(p.y for p in al2):.1f}..{max(p.y for p in al2):.1f})")
tp = [q for q in ev_pts(TOOL)]; print(f"[M2] {V} herramienta guardada punta z max {max(q.z for q in tp):.1f}")
cam0 = Vector((0.0005, -0.08, 0.093))
def vis(p):
    dd = p - cam0; dist = dd.length; ok, loc, n, i, o, m = sc.ray_cast(dg(), cam0, dd.normalized(), distance=dist + 0.01)
    return (not ok) or (loc - cam0).length >= dist - 0.00025
for nm in ('brow_strands', 'eye_L', 'eye_R'):
    P2 = [q * 0.001 for q in ev_pts(ob(nm))]; print("[M3]", V, nm, "visible", round(100 * sum(vis(q) for q in P2) / len(P2), 1), "%")
hp_ = [q for q in ev_pts(body) if q.z > 85]; nose = min(hp_, key=lambda q: q.y); print("[M3]", V, "nariz visible", vis(nose * 0.001 + Vector((0, -0.0003, 0))))
# ---------- renders guardada ----------
for o in bpy.data.objects:
    if o.type == 'MESH' and 'hombrera' in o.name and 'remache' not in o.name:
        o.data.shade_smooth()
setup_render(48, 420, 525); stage_studio(1.0, True); cam = make_cam()
def view(name, vn):
    dd, t, lens, dist = VIEWS[vn]; shoot(cam, PX + name + ".png", Vector(t) + Vector(dd).normalized() * dist, t, lens)
view('front', 'front'); view('back34', 'back34')
shoot(cam, PX + 'portL.png', Vector((0.0005, -0.0008, 0.093)) + Vector((1, -0.45, 0.08)).normalized() * 0.075, (0.0005, -0.0008, 0.0935), 85)
shoot(cam, PX + 'neckL.png', Vector((0.0005, -0.0008, 0.086)) + Vector((1, -0.5, 0.1)).normalized() * 0.05, (0.0005, -0.0008, 0.0855), 85)
shoot(cam, PX + 'neckR.png', Vector((0.0005, -0.0008, 0.086)) + Vector((-1, -0.5, 0.1)).normalized() * 0.05, (0.0005, -0.0008, 0.0855), 85)
# ---------- pose en uso ----------
CU = get_coll(V + '_herramienta_uso'); CS = get_coll(V + '_herramienta_guardada')
uso = TOOL.copy(); uso.data = TOOL.data.copy(); uso.name = TOOL.name.replace('guardada', 'uso')
for c in list(uso.users_collection): c.objects.unlink(uso)
CU.objects.link(uso)
for c in list(TOOL.users_collection): c.objects.unlink(TOOL)
CS.objects.link(TOOL); TOOL.hide_render = True; TOOL.hide_viewport = True
PIT = float(os.environ.get('PITCH', 50 if V == 'A' else 35)); sp, cp = math.sin(math.radians(PIT)), math.cos(math.radians(PIT))
XL, YL, ZL = Vector((1, 0, 0)), Vector((0, cp, sp)), Vector((0, -sp, cp))
Rm = Matrix((XL, YL, ZL)).transposed()
Gp = Vector((-4.0, -16.0, 58.0)) if V == 'A' else Vector((8.0, -15.0, 60.0))
uso.matrix_world = Matrix.Translation(Gp * MM) @ Rm.to_4x4()
Wl = lambda l: Gp + Rm @ Vector(l)
if V == 'A': H = {'l': (Wl((8, -1, 2.5)), Wl((8, -1, 11.5))), 'r': (Wl((0, 0, -5)), Wl((0, 0, 5)))}
else: H = {'l': (Wl((0, 0, -5.5)), Wl((0, 0, 5.5)))}
def mk_empty(n, p):
    e = bpy.data.objects.new(n, None); e.location = Vector(p) * MM; sc.collection.objects.link(e); return e
tg = {}
for sd in H:
    sg = 1 if sd == 'l' else -1; Hc = (H[sd][0] + H[sd][1]) / 2
    e = mk_empty('ik_' + sd, Hc + Vector((sg * 3.4, 3.6, 4.5))); po = mk_empty('pole_' + sd, (sg * 30, 14, 62)); tg[sd] = (e, Hc, sg)
    c = rig.pose.bones['lowerarm_' + sd].constraints.new('IK'); c.target = e; c.pole_target = po; c.pole_angle = math.radians(-90 * sg); c.chain_count = 2; c.use_tail = True
bpy.context.view_layer.update()
dom = {}
for v in body.data.vertices:
    gs = [g for g in v.groups if body.vertex_groups[g.group].name in rig.data.bones]
    if gs: dom[v.index] = body.vertex_groups[max(gs, key=lambda x: x.weight).group].name
HANDP = ('hand', 'thumb', 'index', 'middle', 'ring', 'pinky')
CAND = {s: [(i, nm) for i, nm in dom.items() if nm.endswith('_' + s) and nm.startswith(HANDP)] for s in ('l', 'r')}
CURL = 2.0
def fdist(prefix, side, seg, allhand=False):
    p0, p1 = seg; ax = p1 - p0; L = ax.length; axn = ax / L
    oe = body.evaluated_get(dg()); me = oe.to_mesh(); mw = oe.matrix_world; md = 1e9; vs = me.vertices
    for i, nm in CAND[side]:
        if allhand or nm.startswith(prefix):
            q = mw @ vs[i].co * 1000; t = max(0, min(L, (q - p0).dot(axn))); md = min(md, (q - (p0 + axn * t)).length - 1.25)
    oe.to_mesh_clear(); return md
def setcurl(side, fing, t, sgn):
    for k, f in enumerate(('01', '02', '03')):
        pb = rig.pose.bones[f'{fing}_{f}_{side}']; pb.rotation_mode = 'XYZ'
        pb.rotation_euler = Euler((sgn * t * (1.0, 1.15, 0.9)[k] * (0.6 if fing == 'thumb' else 1.0), 0, 0))
    bpy.context.view_layer.update()
def closed(sd, seg):
    # score = suma |d_full| + 5 * suma max(0, -d_open): cerrar sin hueco y no atravesar con la mano abierta
    tot = 0
    for fing in ('thumb', 'index', 'middle'):
        bd = 1e9
        for sgn in (1, -1):
            setcurl(sd, fing, CURL, sgn); bd = min(bd, abs(fdist(fing, sd, seg)))
        setcurl(sd, fing, 0.0, 1); do = fdist(fing, sd, seg); tot += bd + 5 * max(0.0, -do)
    tot += 5 * max(0.0, -fdist('', sd, seg, allhand=True))
    return tot
GRID = {'l': ((1.5, 3.0, 4.5), (0.0, 2.5, 5.0), (-2.0, 1.0, 4.0, 7.0)), 'r': ((0.5, 2.0, 3.5), (-1.0, 1.5, 4.0, 6.5), (-3.0, 0.0, 3.0, 6.0))}
for sd in H:
    e, Hc, sg = tg[sd]; best = (1e9, None)
    cns = rig.pose.bones['lowerarm_' + sd].constraints[0]
    def tryp(wx, wy, wz, pa):
        off = Vector((sg * wx, wy, wz)); e.location = (Hc + off) * MM; cns.pole_angle = math.radians(pa * sg); bpy.context.view_layer.update()
        return closed(sd, H[sd])
    bestp = (-90.0,)
    for wx, wy, wz in itertools.product(*GRID[sd]):
        o = tryp(wx, wy, wz, -90.0)
        if o < best[0]: best = (o, Vector((sg * wx, wy, wz))); bestp = (wx, wy, wz, -90.0)
    if best[0] > 1.0:
        # la rejilla no cierra: busqueda aleatoria ampliada (muneca y angulo del codo) y refinado
        rnd = random.Random(7)
        for _ in range(110):
            c_ = (rnd.uniform(-1.5, 7.0), rnd.uniform(-4.0, 10.0), rnd.uniform(-6.0, 9.0), rnd.choice((-90.0, -45.0, 0.0, 45.0, 90.0, 135.0)))
            o = tryp(*c_)
            if o < best[0]: best = (o, Vector((sg * c_[0], c_[1], c_[2]))); bestp = c_
        for sig in (1.0, 0.5, 0.25):
            for _ in range(30):
                c_ = (bestp[0] + rnd.gauss(0, sig), bestp[1] + rnd.gauss(0, sig), bestp[2] + rnd.gauss(0, sig), bestp[3] + rnd.gauss(0, 15 * sig))
                o = tryp(*c_)
                if o < best[0]: best = (o, Vector((sg * c_[0], c_[1], c_[2]))); bestp = c_
    tryp(*bestp); print("[P]", V, sd, "pole angulo", bestp[3])
    print("[P]", V, sd, "desplazamiento muneca", tuple(round(c, 2) for c in best[1]), "suma", round(best[0], 2))
    for fing in ('thumb', 'index', 'middle'):
        bs = None
        for sgn in (1, -1):
            setcurl(sd, fing, CURL, sgn); d1 = fdist(fing, sd, H[sd])
            if bs is None or d1 < bs[1]: bs = (sgn, d1)
        sgn = bs[0]; lo, hi = 0.0, CURL
        for _ in range(14):
            mid = (lo + hi) / 2; setcurl(sd, fing, mid, sgn)
            if fdist(fing, sd, H[sd]) > 0.2: lo = mid
            else: hi = mid
        setcurl(sd, fing, hi, sgn); print("[M6]", V, sd, fing, "curl", round(hi, 3), "hueco", round(fdist(fing, sd, H[sd]), 3))
    print("[M6]", V, sd, "penetracion min mano completa (neg = atraviesa)", round(fdist('', sd, H[sd], allhand=True), 3))
    for fing in ('thumb', 'index', 'middle'):
        print("[M6]", V, sd, fing, "distancia final", round(fdist(fing, sd, H[sd]), 3))
if V == 'B':
    # mano derecha sin nada que sujetar: brazo relajado junto al costado, dedos medio cerrados
    rl = mk_empty('ik_r', (-15.5, -3.0, 49.0)); po = mk_empty('pole_r', (-30, 14, 62))
    c = rig.pose.bones['lowerarm_r'].constraints.new('IK'); c.target = rl; c.pole_target = po; c.pole_angle = math.radians(90); c.chain_count = 2; c.use_tail = True
    for fing, cv in (('thumb', 0.35), ('index', 0.55), ('middle', 0.7), ('ring', 0.8), ('pinky', 0.9)):
        try:
            for k, f in enumerate(('01', '02', '03')):
                pb = rig.pose.bones[f'{fing}_{f}_r']; pb.rotation_mode = 'XYZ'; pb.rotation_euler = Euler((-cv * (1.0, 1.15, 0.9)[k] * (0.6 if fing == 'thumb' else 1.0), 0, 0))
        except KeyError as ex:
            print("[P] sin hueso", ex)
    bpy.context.view_layer.update()
    hr = rig.pose.bones['hand_r'].head
    print("[P] B mano derecha relajada, hand_r en mm", tuple(round(c * 1000, 1) for c in (rig.matrix_world @ hr)))
# renders en uso
setup_render(48, 420, 525); stage_studio(1.0, True)
view('uso', 'front3')
setup_render(64, 1000, 1250); stage_studio(float(os.environ.get('KS', 0.55)), True)
shoot(cam, PX + 'single.png', Vector((0.0, -0.012, 0.053)) + Vector((0.75, -1, 0.22)).normalized() * 0.31, (0.0, -0.012, 0.053), 85)
bpy.ops.wm.save_as_mainfile(filepath=CHR + f"tiny_human_v4_blockout_{V}.blend")
print("[C] colecciones", [c.name for c in bpy.data.collections])
# siluetas
setup_render(16, 400, 500)
for o in bpy.data.objects:
    if o.type == 'LIGHT' or o.name.startswith('stage_floor'): o.hide_render = True
sc.render.engine = 'BLENDER_WORKBENCH'; sc.display.shading.light = 'FLAT'; sc.display.shading.color_type = 'SINGLE'; sc.display.shading.single_color = (0, 0, 0)
sc.world.color = (1, 1, 1); sc.render.film_transparent = False; sc.display.render_aa = '8'
view('sil_uso', 'front3')
TOOL.hide_render = False; uso.hide_render = True
for o in bpy.data.objects:
    if o.type == 'EMPTY' and o.name.startswith('ik_'): pass
for pb in rig.pose.bones:
    for c in list(pb.constraints): pb.constraints.remove(c)
    pb.rotation_mode = 'XYZ'; pb.rotation_euler = (0, 0, 0)
bpy.context.view_layer.update()
view('sil_back34', 'back34')
# oscuro (estado guardado: ya sin pose)
setup_render(96, 800, 560)
sc.render.engine = 'CYCLES'; setup_render(96, 800, 560)
for o in bpy.data.objects:
    if o.type == 'LIGHT' or o.name.startswith('stage_floor'): o.hide_render = True
w = bpy.data.worlds.new('dk'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (0, 0, 0, 1); w.node_tree.nodes['Background'].inputs[1].default_value = 0.0
sk = ob('lamp_socket'); spt = sk.matrix_world.translation.copy(); fw = sk.matrix_world.to_quaternion() @ Vector((0, 0, -1))
nose_y = nose.y * 0.001
WALLY = min(nose_y, spt.y - 0.008) - 0.032     # pared de tierra delante de la cara: devuelve la luz del casco
bpy.ops.mesh.primitive_plane_add(size=0.5, location=(0, WALLY, 0.09), rotation=(math.pi / 2, 0, 0)); wall = bpy.context.object
mt = bpy.data.materials.new('v4_tierra'); mt.use_nodes = True; nt = mt.node_tree; bs = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 260; nz.inputs['Detail'].default_value = 10
cr_ = nt.nodes.new('ShaderNodeValToRGB'); cr_.color_ramp.elements[0].color = hexc('#3B3029'); cr_.color_ramp.elements[1].color = hexc('#7A6A58')
nt.links.new(nz.outputs['Fac'], cr_.inputs['Fac']); nt.links.new(cr_.outputs['Color'], bs.inputs['Base Color']); bs.inputs['Roughness'].default_value = 0.9
wall.data.materials.append(mt)
col = '#FFC68A' if V == 'A' else '#FFBE86'; cone = 60 if V == 'A' else 40; k0 = 1.0 if V == 'A' else 0.7
def mkl(kind, power):
    ld = bpy.data.lights.new('h_' + kind, kind); ld.energy = power; ld.color = hexc(col)[:3]; lo = bpy.data.objects.new('h_' + kind, ld); sc.collection.objects.link(lo); return lo, ld
spo, spd = mkl('SPOT', 0.05 * k0); spd.spot_size = math.radians(cone); spd.spot_blend = 0.6; spd.shadow_soft_size = 0.002
spo.location = spt; spo.rotation_euler = fw.to_track_quat('-Z', 'Y').to_euler()
pto, ptd = mkl('POINT', 0.005 * k0); ptd.shadow_soft_size = 0.15; pto.location = spt + Vector((0, 0.002, 0))
camloc = Vector((0.062, nose_y - 0.014, 0.0945)); tgt = Vector((0.0, nose_y + 0.012, 0.0925))
shoot(cam, "C:/tmp/f_dark0.png", camloc, tgt, 50)
im = bpy.data.images.load("C:/tmp/f_dark0.png"); px = list(im.pixels)[0::4]; px.sort(); p97 = px[int(len(px) * 0.97)]
k = max(0.3, min(0.6 / max(p97, 1e-4), 5000)); print("[D]", V, "p97", round(p97, 4), "escala", round(k, 2)); spd.energy *= k; ptd.energy *= k
shoot(cam, PX + "dark.png", camloc, tgt, 50)
