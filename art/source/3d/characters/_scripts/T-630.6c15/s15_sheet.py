# T-630.6c15 hoja de uso: tres cuartos delantero (2x2), perfil, tres cuartos trasero, mano izquierda, mano derecha; o rejilla de exploracion.
# blender -b --python s15_sheet.py -- <blend> <salida.png> <W> <H> <spec>;<spec>...   (GRID=n columnas -> rejilla de paneles iguales; si no, composicion de hoja)
#   spec = nombre:luz:pose   luz = cine | lampara | oscura | neutra ; nombre = vista de VIEWS o  x@tx,ty,tz@dx,dy,dz@dist@lens  (mm; tx,ty,tz o b=hueso=frac)
#   ONLY=prefijos (separados por coma): solo esas mallas se renderizan.  C15_FILL: energia del relleno de primer plano.  NOLAMP=1 sin luces de lampara
import sys, os
sys.path.insert(0, "./art/source/3d/characters/_scripts/T-630.6c1")
from rlib import *
import numpy as np
a = sys.argv[sys.argv.index('--') + 1:]
SRC, OUTP, W, H = a[0], a[1], int(a[2]), int(a[3]); SPEC = [s.split(':') for s in a[4].split(';')]
bpy.ops.wm.open_mainfile(filepath=SRC)
sc = bpy.context.scene; rig = bpy.data.objects['TinyHuman_body.rig']
ONLY = os.environ.get("ONLY")
if ONLY:
    for o in bpy.data.objects:
        if o.type == "MESH" and not o.name.startswith(tuple(ONLY.split(","))): o.hide_render = True
for o in bpy.data.objects:
    if o.name.startswith('stage_') or o.type == 'LIGHT': o.hide_render = True
setup_render(int(os.environ.get('SAMPLES', '96')), W, H); before = set(bpy.data.objects); stage_studio(1.25, True); cam = make_cam()
floor = [o for o in bpy.data.objects if o not in before and o.name.startswith('stage_floor')][0]; floor.location.z = 0.00029
_so = bpy.data.objects['outfit_soles'].evaluated_get(bpy.context.evaluated_depsgraph_get()); _me = _so.to_mesh(); SOLE_MIN = min((_so.matrix_world @ v.co).z for v in _me.vertices); _so.to_mesh_clear()
floor.location.z = SOLE_MIN; print('[L] suela min mm', round(SOLE_MIN * 1000, 3), '-> suelo de la hoja a esa altura')
CINE = [o for o in bpy.data.objects if o not in before and o.type == 'LIGHT']; w_cine = sc.world
K = 0.057
w_dark = bpy.data.worlds.new('dark'); w_dark.use_nodes = True; w_dark.node_tree.nodes['Background'].inputs[0].default_value = (0.01, 0.01, 0.012, 1); w_dark.node_tree.nodes['Background'].inputs[1].default_value = 0.02
w_neu = bpy.data.worlds.new('neutral'); w_neu.use_nodes = True; w_neu.node_tree.nodes['Background'].inputs[0].default_value = (1, 1, 1, 1); w_neu.node_tree.nodes['Background'].inputs[1].default_value = 0.55
KEYN = add_light('neutral_key', (0, 0, 1), 1.0, (1, 1, 1), 1.0 * K, (0, 0, 0.05)); KEYN.hide_render = True
def lamp_lights():
    fo = bpy.data.objects['lamp_socket'].matrix_world.translation.copy()
    # eje de la lampara: del casco hacia delante (el reflector abre hacia donde apunta el empty)
    rf = bpy.data.objects['c7_lampara_reflector']; dg = bpy.context.evaluated_depsgraph_get(); oe = rf.evaluated_get(dg); me = oe.to_mesh()
    P = [oe.matrix_world @ v.co for v in me.vertices]; oe.to_mesh_clear()
    cen = sum(P, Vector()) / len(P); ymin = min(p.y for p in P); front = [p for p in P if p.y < ymin + 0.0004]; fc = sum(front, Vector()) / len(front)
    axis = (fc - cen); axis.y = min(axis.y, -1e-4); axis = axis.normalized() if axis.length > 1e-6 else Vector((0, -1, 0))
    sp = bpy.data.lights.new('c7_foco', 'SPOT'); sp.energy = float(os.environ.get('C7_SPOT', '2.2')); sp.color = (1.0, 0.776, 0.541); sp.spot_size = math.radians(60); sp.spot_blend = 0.35; sp.shadow_soft_size = 0.0015
    o1 = bpy.data.objects.new('c7_foco', sp); sc.collection.objects.link(o1); o1.location = fo; o1.rotation_euler = axis.to_track_quat('-Z', 'Y').to_euler()
    pl = bpy.data.lights.new('c7_spill', 'POINT'); pl.energy = float(os.environ.get('C7_SPILL', '0.12')); pl.color = (1.0, 0.776, 0.541); pl.shadow_soft_size = 0.0015
    o2 = bpy.data.objects.new('c7_spill', pl); sc.collection.objects.link(o2); o2.location = fo
    bm = bmesh.new(); vs = [bm.verts.new((sx * .3, 0, sz * .2)) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; bm.faces.new(vs); me = bpy.data.meshes.new('wall'); bm.to_mesh(me); bm.free()
    mm = mat('#4A3F34', 0.95, 0, name='c7_pared_tierra'); me.materials.append(mm); wl = bpy.data.objects.new('c7_pared', me); sc.collection.objects.link(wl)
    rc = bpy.data.collections.new('c7_reciben_luz'); sc.collection.children.link(rc)
    for o in list(bpy.data.objects):
        if o.type == 'MESH' and not o.name.startswith('c7_lampara') and o is not wl: rc.objects.link(o)
    rc.objects.link(wl)
    for lo in (o1, o2): lo.light_linking.receiver_collection = rc
    print('[L] eje de la lampara', [round(v, 3) for v in axis], 'foco', [round(v * 1000, 2) for v in fo])
    return o1, o2, wl
FL, SPILL, wall = lamp_lights()
for o in (FL, SPILL, wall): o.hide_render = True
def ev(n):
    o = bpy.data.objects[n]; oe = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = oe.to_mesh(); P = [oe.matrix_world @ v.co for v in me.vertices]; oe.to_mesh_clear(); return P
def bone(n, t=0.0):
    b = rig.pose.bones[n]; return rig.matrix_world @ (b.head.lerp(b.tail, t))
FB = Vector((0, 0, 0.0525))
VIEWS = {
    'u_tres': lambda: (Vector((-.002, -.012, .054)), (.62, -1, .22), .27, 85),
    'u_perfil': lambda: (Vector((.0, -.016, .056)), (1, -.05, .1), .21, 85),
    'u_tras': lambda: (Vector((.0, -.012, .056)), (-.7, 1, .25), .21, 85),
}
def parse_view(name):
    if name in VIEWS: return VIEWS[name]()
    p = name.split('@'); t = p[1]
    if t.startswith('b='): _, bn, fr = t.split('='); tgt = bone(bn, float(fr))
    else: tgt = Vector([float(v) * 0.001 for v in t.split(',')])
    d = [float(v) for v in p[2].split(',')]; return tgt, d, float(p[3]) * 0.001, float(p[4])
FILL = bpy.data.lights.new('c15_relleno', 'AREA'); FILL.size = 0.03; FILL.color = (1.0, 0.82, 0.62)
FILLO = bpy.data.objects.new('c15_relleno', FILL); sc.collection.objects.link(FILLO); FILLO.hide_render = True
tmp = os.environ.get('TEMP', 'C:/tmp').replace('\\', '/') + '/c15_panel_%d_' % os.getpid(); files = []
for i, s in enumerate(SPEC):
    name, luz, pose = s[0], s[1], s[2]; rig.data.pose_position = pose; bpy.context.view_layer.update()
    tgt, d, dist, lens = parse_view(name); d = Vector(d).normalized(); neu = luz == 'neutra'; osc = luz == 'oscura'; lam = luz in ('lampara', 'oscura') and not os.environ.get('NOLAMP')
    for l in CINE: l.hide_render = neu or osc
    sc.world = w_dark if osc else (w_neu if neu else w_cine); KEYN.hide_render = not neu; floor.hide_render = neu or osc
    for o in (FL, SPILL): o.hide_render = not lam
    wall.hide_render = not osc
    for o in bpy.data.objects:
        if o.name.startswith('c7_lampara_llama'): o.hide_render = False
    fo = bpy.data.objects['lamp_socket'].matrix_world.translation.copy()
    FL.location = fo + Vector((0, -.0025, 0)); SPILL.location = fo + Vector((0, -.004, -.002))
    if osc: wall.location = (0, fo.y - 0.30, .05)
    close = (dist < 0.1) and not osc; FILLO.hide_render = not close
    if close:
        side = d.cross(Vector((0, 0, 1))).normalized(); lp = tgt + (d + side * .5 + Vector((0, 0, .6))).normalized() * .05
        FILLO.location = lp; FILLO.rotation_euler = (tgt - lp).to_track_quat('-Z', 'Y').to_euler(); FILL.energy = float(os.environ.get('C15_FILL', '0.12'))
    if os.environ.get('GRID') is None: k = 2 if i == 0 else 1
    else: k = 1
    sc.render.resolution_x = W * k; sc.render.resolution_y = H * k
    f = tmp + '%02d.png' % i; cam.data.type = 'PERSP'; shoot(cam, f, tgt + d * dist, tgt, lens); files.append(f)
    im_ = bpy.data.images.load(f); px_ = np.array(im_.pixels[:], dtype=np.float32).reshape(-1, 4); Y_ = px_[:, 0] * .2126 + px_[:, 1] * .7152 + px_[:, 2] * .0722
    print('[L] panel %d %s %s: quemado (Y>0.95) %.2f %%, media %.2f' % (i, name[:28], luz, 100.0 * float((Y_ > 0.95).mean()), float(Y_.mean())))
GRID = os.environ.get('GRID')
if GRID:
    COLS = int(GRID); R = (len(files) + COLS - 1) // COLS; canvas = np.zeros((H * R, W * COLS, 4), dtype=np.float32); canvas[..., 3] = 1
    for i, f in enumerate(files):
        im = bpy.data.images.load(f); px = np.array(im.pixels[:], dtype=np.float32).reshape(H, W, 4); r, c = divmod(i, COLS); y0 = (R - 1 - r) * H; canvas[y0:y0 + H, c * W:(c + 1) * W] = px; os.remove(f)
else:
    R = 2; COLS = 4; canvas = np.zeros((H * R, W * COLS, 4), dtype=np.float32); canvas[..., 3] = 1
    SLOT = [(0, 0), (0, 2), (0, 3), (1, 2), (1, 3)]
    for i, f in enumerate(files):
        k = 2 if i == 0 else 1; im = bpy.data.images.load(f); px = np.array(im.pixels[:], dtype=np.float32).reshape(H * k, W * k, 4); r, c = SLOT[i]; y0 = (R - r - k) * H; canvas[y0:y0 + H * k, c * W:(c + k) * W] = px; os.remove(f)
out = bpy.data.images.new('sheet', canvas.shape[1], canvas.shape[0], alpha=False); out.pixels = canvas.ravel().tolist(); out.filepath_raw = OUTP; out.file_format = 'PNG'; out.save(); print('[D] hoja', OUTP, canvas.shape[1], canvas.shape[0])
