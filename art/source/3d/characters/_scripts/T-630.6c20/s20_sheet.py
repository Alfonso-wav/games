# T-630.6c6 j10: hoja de c5 + vistas de axila lateral, caderas, correa delante/detras, grapas y mano izquierda. Los paneles van en el orden de la lista, sin rotulo.
# blender -b --python j10_sheet.py -- <blend> <salida.png> <cols> <W> <H> <vista:luz:pose[:muestras]>,...
#   luz = cine | neutra ; pose = POSE | REST ; muestras = nombre de MUESTRAS para poner cartas de color junto a la pieza
import sys, os
sys.path.insert(0, "./art/source/3d/characters/_scripts/T-630.6c1")
from rlib import *
import numpy as np
a = sys.argv[sys.argv.index('--') + 1:]
SRC, OUTP, COLS, W, H = a[0], a[1], int(a[2]), int(a[3]), int(a[4]); SPEC = [s.split(':') for s in a[5].split(',')]
bpy.ops.wm.open_mainfile(filepath=SRC)
sc = bpy.context.scene; rig = bpy.data.objects['TinyHuman_body.rig']
ONLY = os.environ.get("ONLY")
if ONLY:
    for o in bpy.data.objects:
        if o.type == "MESH" and not o.name.startswith(tuple(ONLY.split(","))): o.hide_render = True
for o in bpy.data.objects:
    if o.name.startswith('stage_') or o.type == 'LIGHT': o.hide_render = True
setup_render(96, W, H); before = set(bpy.data.objects); stage_studio(1.25, True); cam = make_cam()
floor = [o for o in bpy.data.objects if o not in before and o.name.startswith('stage_floor')][0]; floor.location.z = 0.00029
CINE = [o for o in bpy.data.objects if o not in before and o.type == 'LIGHT']; w_cine = sc.world
w = bpy.data.worlds.new('neutral'); w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (1, 1, 1, 1); w.node_tree.nodes['Background'].inputs[1].default_value = 0.55
K = 0.057; KEYN = add_light('neutral_key', (0, 0, 1), 1.0, (1, 1, 1), 1.0 * K, (0, 0, 0.05))   # se recoloca por vista
KEYN.hide_render = True
w_dark = bpy.data.worlds.new('dark'); w_dark.use_nodes = True; w_dark.node_tree.nodes['Background'].inputs[0].default_value = (0.01, 0.01, 0.012, 1); w_dark.node_tree.nodes['Background'].inputs[1].default_value = 0.02
def _lamp_lights():
    fo = bpy.data.objects['lamp_socket'].matrix_world.translation.copy()
    sp = bpy.data.lights.new('c7_foco', 'SPOT'); sp.energy = float(os.environ.get('C7_SPOT', '2.2')); sp.color = (1.0, 0.776, 0.541); sp.spot_size = math.radians(60); sp.spot_blend = 0.35; sp.shadow_soft_size = 0.0015
    o1 = bpy.data.objects.new('c7_foco', sp); sc.collection.objects.link(o1); o1.location = fo; o1.rotation_euler = Vector((0, -1, 0)).to_track_quat('-Z', 'Y').to_euler()
    pl = bpy.data.lights.new('c7_spill', 'POINT'); pl.energy = float(os.environ.get('C7_SPILL', '0.12')); pl.color = (1.0, 0.776, 0.541); pl.shadow_soft_size = 0.0015
    o2 = bpy.data.objects.new('c7_spill', pl); sc.collection.objects.link(o2); o2.location = fo
    bm = bmesh.new(); vs = [bm.verts.new((sx * .3, 0, sz * .2)) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; bm.faces.new(vs); me = bpy.data.meshes.new('wall'); bm.to_mesh(me); bm.free()
    mm = mat('#4A3F34', 0.95, 0, name='c7_pared_tierra'); me.materials.append(mm); wl = bpy.data.objects.new('c7_pared', me); sc.collection.objects.link(wl)
    # el foco y el resplandor no iluminan la propia lampara (la llama la ilumina por dentro): vinculacion de luces
    rc = bpy.data.collections.new('c7_reciben_luz'); sc.collection.children.link(rc)
    for o in list(bpy.data.objects):
        if o.type == 'MESH' and not o.name.startswith('c7_lampara') and o not in (wl,): rc.objects.link(o)
    rc.objects.link(wl)
    for lo in (o1, o2): lo.light_linking.receiver_collection = rc
    return o1, o2, wl
FL, SPILL, wall = _lamp_lights(); DARK = [FL, SPILL, wall]
# T-630.6c19 s19: entorno para que el metal tenga algo que reflejar (tarjetas emisivas invisibles a la camara) y contraluz frio tenue para el panel oscuro.
CARDS = []
def _card(name, loc, size, col, strength, aim=(0, 0, .06)):
    bm_ = bmesh.new(); hx, hy = size; vs_ = [bm_.verts.new((sx * hx / 2, sy * hy / 2, 0)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; bm_.faces.new(vs_)
    me_ = bpy.data.meshes.new(name); bm_.to_mesh(me_); bm_.free()
    m_ = bpy.data.materials.new(name); m_.use_nodes = True; nt_ = m_.node_tree; nt_.nodes.clear(); out_ = nt_.nodes.new('ShaderNodeOutputMaterial'); em_ = nt_.nodes.new('ShaderNodeEmission')
    em_.inputs['Color'].default_value = (col[0], col[1], col[2], 1); em_.inputs['Strength'].default_value = strength; nt_.links.new(em_.outputs[0], out_.inputs[0])
    me_.materials.append(m_); o_ = bpy.data.objects.new(name, me_); sc.collection.objects.link(o_); o_.location = loc
    o_.rotation_euler = (Vector(aim) - Vector(loc)).to_track_quat('Z', 'Y').to_euler(); o_.visible_camera = False; o_.visible_shadow = False; CARDS.append(o_); return o_
_card('c19_card_top', (.10, -.18, .30), (.25, .25), (1.0, .82, .60), 9.0)        # softbox calido arriba delante
_card('c19_card_warm_l', (.26, -.20, .06), (.05, .25), (1.0, .78, .55), 14.0)     # tira calida a la izquierda del personaje
_card('c19_card_cool_r', (-.28, .12, .10), (.06, .30), (.55, .72, 1.0), 14.0)     # tira fria detras a la derecha
_card('c19_flag_floor', (0, 0, -.02), (.7, .7), (0, 0, 0), 0.0)                   # banderas negras: suelo y lado derecho
_card('c19_flag_right', (-.32, -.05, .08), (.25, .3), (0, 0, 0), 0.0)
for _sx in (1, -1):
    rl_ = bpy.data.lights.new('c19_rim%d' % _sx, 'AREA'); rl_.energy = float(os.environ.get('C19_RIM', '0.07')); rl_.color = (.55, .70, 1.0); rl_.size = .08
    ro_ = bpy.data.objects.new('c19_rim%d' % _sx, rl_); sc.collection.objects.link(ro_); ro_.location = (_sx * .13, .14, .12); ro_.rotation_euler = (Vector((0, 0, .07)) - ro_.location).to_track_quat('-Z', 'Y').to_euler(); DARK.append(ro_); ro_.hide_render = True
for o in DARK: o.hide_render = True
def ev(n):
    o = bpy.data.objects[n]; oe = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = oe.to_mesh(); P = [oe.matrix_world @ v.co for v in me.vertices]; oe.to_mesh_clear(); return P
def cen(n, side=None, zr=None):
    P = ev(n)
    if side: P = [p for p in P if p.x * side > 0] or P
    if zr: P = [p for p in P if zr[0] < p.z * 1000 < zr[1]] or P
    return Vector([(min(p[i] for p in P) + max(p[i] for p in P)) / 2 for i in range(3)])
def bone(n, t=0.0):
    b = rig.pose.bones[n]; return rig.matrix_world @ (b.head.lerp(b.tail, t))
FB = Vector((0, 0, 0.0525)); HC = Vector((.0005, -.0012, .0925))
def socket(n='lamp_socket'): return bpy.data.objects[n].matrix_world.translation.copy()
VIEWS7 = {
    'perfil_l': lambda: (FB, (1, -.04, .06), .30, 85), 'perfil_r': lambda: (FB, (-1, -.04, .06), .30, 85),
    'retrato': lambda: (HC, (.12, -1, .12), .062, 85), 'retrato3': lambda: (HC, (-.55, -1, .15), .062, 85), 'retrato_l': lambda: (HC, (1, -.25, .1), .062, 85), 'retrato_r': lambda: (HC, (-1, -.2, .1), .062, 85), 'retrato_t': lambda: (HC, (0, -.3, 1), .062, 85), 'nuca': lambda: (HC, (0, 1, .15), .062, 85), 'nuca_l': lambda: (HC, (.6, 1, .2), .062, 85),
    'gaso': lambda: (Vector((.0055, .0085, .060)), (.2, 1, .12), .062, 85), 'gaso3': lambda: (Vector((.0055, .0085, .060)), (-.7, 1, .2), .062, 85), 'gaso_s': lambda: (Vector((.0055, .0085, .060)), (1, .1, .1), .062, 85),
    'cartuchos': lambda: (Vector((-.007, -.010, .056)), (-.8, -.6, .2), .05, 85), 'cartuchos_f': lambda: (Vector((-.007, -.010, .056)), (-.2, -1, .15), .05, 85), 'gaso_all': lambda: (Vector((.0055, .0085, .064)), (.5, 1, .25), .09, 85), 'espalda_alta': lambda: (Vector((.0, .004, .083)), (.2, 1, .2), .07, 85),
    'oscuro': lambda: (socket() + Vector((0, -.15, -.012)), (-1, .5, .08), .40, 27), 'oscuro_f': lambda: (Vector((.0, -.0075, .0925)), (-.8, -.55, .12), .085, 85),
}
VIEWS7['cart_der'] = lambda: (Vector((-.0145, -.002, .048)), (-1, -.3, .12), .06, 85)
VIEWS7['tres_tras'] =lambda: (FB, (-.65, 1, .12), .30, 85)
VIEWS7['oscuro_m'] = lambda: (Vector((0, -.003, .072)), (-.55, -1, .1), .19, 85)
VIEWS7['bar_det'] = lambda: (Vector((-.006, .015, .068)), (-.6, 1, .3), .10, 85)
VIEWS7['bar_s'] = lambda: (Vector((-.002, .012, .066)), (-1, .05, .05), .11, 85)
VIEWS7['bar_top'] = lambda: (Vector((-.006, .016, .062)), (-.2, .4, 1), .10, 85)
VIEWS7['gaso_s2'] = lambda: (Vector((.0055, .0085, .064)), (1, .05, .1), .075, 85)
VIEWS7['hebilla2'] = lambda: (cen('v4_hebilla'), (.1, -1, .15), .03, 85)
VIEWS5 = {   # nombre: (objetivo, direccion, distancia, lente)
    'frente': lambda: (FB, (0, -1, .06), .30, 85), 'detras': lambda: (FB, (0, 1, .06), .30, 85), 'tres': lambda: (FB, (.65, -1, .12), .30, 85), 'tres_der': lambda: (FB, (-.65, -1, .12), .30, 85),
    'zoom_r': lambda: (bone('upperarm_r', 0) + Vector((.0015, -.005, .0055)), (-.75, -1, .2), .017, 85), 'zoom_r2': lambda: (bone('upperarm_r', 0) + Vector((.0015, -.005, .0045)), (-1, -.55, .5), .02, 85), 'tubo': lambda: (cen('v4_geofono_tubo'), (-.5, -1, .15), .06, 85), 'esclavina_l': lambda: (cen('v4_rodete') + Vector((.007, .002, -.002)), (.7, .9, .7), .045, 85), 'esclavina_r': lambda: (cen('v4_rodete') + Vector((-.007, .002, -.002)), (-.8, -.5, .8), .045, 85),
    'puno_l': lambda: (bone('lowerarm_l', .85), (.8, -.7, .25), .055, 85), 'puno_r': lambda: (bone('lowerarm_r', .85), (-.8, -.7, .25), .055, 85), 'puno_int': lambda: (bone('lowerarm_l', .85), (.3, -1, -.35), .055, 85),
    'codo_l': lambda: (bone('lowerarm_l', .05), (.9, -.5, .1), .06, 85), 'codo_r': lambda: (bone('lowerarm_r', .05), (-.7, .8, .1), .06, 85),
    'axila_f': lambda: (bone('upperarm_l', .25), (.15, -1, .0), .06, 85), 'axila_d': lambda: (bone('upperarm_l', .25), (.1, 1, .05), .06, 85), 'axila_fr': lambda: (bone('upperarm_r', .25), (-.1, -1, .0), .06, 85), 'axila_dr': lambda: (bone('upperarm_r', .25), (-.1, 1, .05), .06, 85),
    'sisa_r': lambda: (bone('upperarm_r', 0) + Vector((.001, -.005, .002)), (-.75, -1, .2), .036, 85), 'sisa_l': lambda: (bone('upperarm_l', 0) + Vector((-.001, -.005, .002)), (.75, -1, .2), .036, 85), 'sisa_dr': lambda: (bone('upperarm_r', 0) + Vector((.001, .005, .002)), (-.75, 1, .1), .036, 85), 'cuello': lambda: (cen('v4_rodete'), (.2, -.3, 1), .07, 85),
    'bufanda': lambda: (cen('v4_rodete'), (.45, -1, .3), .062, 85), 'bufanda_d': lambda: (cen('v4_rodete'), (-.5, 1, .4), .062, 85), 'bufanda_l': lambda: (cen('v4_rodete'), (1, -.2, .15), .062, 85),
    'hombrera': lambda: (cen('v4_hombrera'), (-1, -.55, .5), .055, 85), 'hombrera_d': lambda: (cen('v4_hombrera'), (-.7, .9, .6), .055, 85),
    'torno': lambda: (cen('equip_winch'), (1, .15, .12), .075, 85), 'torno_f': lambda: (cen('equip_winch'), (.7, -.9, .15), .075, 85), 'torno_d': lambda: (cen('equip_winch') + Vector((-.004, 0, -.002)), (.5, 1, .1), .085, 85),
    'ax_r_f': lambda: (bone('upperarm_r', .2), (-.35, -1, .0), .055, 85), 'ax_r_s': lambda: (bone('upperarm_r', .2) + Vector((.002, 0, 0)), (-1, -.05, .0), .055, 85), 'ax_r_b': lambda: (bone('upperarm_r', .2), (-.35, 1, .0), .055, 85),
    'ax_l_f': lambda: (bone('upperarm_l', .2), (.35, -1, .0), .055, 85), 'ax_l_s': lambda: (bone('upperarm_l', .2) + Vector((-.002, 0, 0)), (1, -.05, .0), .055, 85), 'ax_l_b': lambda: (bone('upperarm_l', .2), (.35, 1, .0), .055, 85),
    'cad_r': lambda: (Vector((-.010, 0, .053)), (-1, -.35, .15), .055, 85), 'cad_r_b': lambda: (Vector((-.008, .003, .053)), (-.7, 1, .25), .055, 85), 'cad_l': lambda: (Vector((.010, 0, .053)), (1, -.45, .25), .055, 85), 'cad_l_b': lambda: (Vector((.008, .003, .053)), (.7, 1, .25), .055, 85),
    'diag_f': lambda: (Vector((-.002, -.008, .068)), (-.25, -1, .1), .1, 85), 'diag_b': lambda: (Vector((-.002, .006, .066)), (-.25, 1, .1), .1, 85),
    'grapas': lambda: (cen('v4_parche'), (-1, -.65, .05), .045, 85), 'grapas_f': lambda: (cen('v4_parche'), (-.35, -1, .05), .045, 85), 'grapas_s': lambda: (cen('v4_parche'), (-1, .1, .1), .045, 85),
    'mano_l': lambda: (bone('hand_l', 1.0), (.75, -.7, .2), .045, 85), 'mano_l2': lambda: (bone('hand_l', 1.0), (.2, -1, .0), .045, 85), 'mano_l3': lambda: (bone('hand_l', 1.0), (-.6, -1, .1), .045, 85), 'mano_l4': lambda: (bone('hand_l', 1.0), (1, .3, .0), .045, 85),
    'munon': lambda: (Vector((.0185, -.0132, .0483)), (.9, -.5, .1), .024, 85), 'munon2': lambda: (Vector((.0185, -.0132, .0483)), (1, .4, -.1), .024, 85), 'munon3': lambda: (Vector((.0185, -.0132, .0483)), (.3, -1, -.2), .024, 85),
    'mano_r': lambda: (bone('hand_r', 1.0), (-.75, -.7, .2), .045, 85), 'mano_r4': lambda: (bone('hand_r', 1.0), (-1, .3, .0), .045, 85),
    'hebilla': lambda: (cen('v4_hebilla'), (.1, -1, .15), .055, 85), 'diag_d': lambda: (Vector((0, .008, .063)), (0, 1, .1), .1, 85), 'pierna': lambda: (bone('thigh_l', .7), (.9, -.8, .1), .085, 85),
}
VIEWS7['pp_l'] = lambda: (Vector((0, .008, .066)), (1, 0, 0), .30, 85)      # perfil puro ortografico: su izquierda
VIEWS7['pp_r'] = lambda: (Vector((0, .008, .066)), (-1, 0, 0), .30, 85)     # su derecha
VIEWS7['suj_hi'] = lambda: (Vector((-.0105, .013, .066)), (-1, .75, .35), .055, 85)
VIEWS7['suj_lo'] = lambda: (Vector((-.007, .014, .047)), (-.75, .8, -.35), .055, 85)
VIEWS7['suj'] = lambda: (Vector((-.007, .013, .058)), (-1, .55, .12), .085, 85)
VIEWS7['mochila_l'] = lambda: (Vector((.004, .010, .066)), (.8, .9, .3), .11, 85)
VIEWS7['perfil_l'] = lambda: (FB, (1, -.04, .06), .40, 85)      # c19: cuerpo entero sin cortar
VIEWS7['botas_f'] = lambda: (Vector((0, -.002, .014)), (.35, -1, .25), .05, 85)       # c20
VIEWS7['botas_d'] = lambda: (Vector((0, .002, .014)), (-.35, 1, .25), .05, 85)
VIEWS7['botas_l'] = lambda: (Vector((0, 0, .014)), (1, -.1, .2), .05, 85)
VIEWS7['rod_f'] = lambda: (Vector((0, -.003, .026)), (.2, -1, .15), .05, 85)
VIEWS7['pose_f'] = lambda: (FB, (.15, -1, .08), .36, 85)      # c20: cuerpo entero para las poses de deformacion
VIEWS7['pose_t'] = lambda: (FB, (.8, -.7, .1), .36, 85)
VIEWS7['mano_a'] =lambda: (bone('hand_l', .6), (.75, -.7, .2), .028, 85)
VIEWS7['mano_b'] = lambda: (bone('hand_l', .6), (.2, -1, .1), .028, 85)
VIEWS7['mano_c'] = lambda: (bone('hand_l', .6), (-.6, -1, .1), .028, 85)
VIEWS7['mano_d'] = lambda: (bone('hand_l', .6), (1, .3, .05), .028, 85)
VIEWS7['mano_e'] = lambda: (bone('hand_l', .6), (.3, -.4, 1), .028, 85)
MUESTRAS = {'ropa': ['#3A3D3A', '#5A5344', '#3D3029', '#3F454B'], 'torno': ['#6F5E3C', '#9A8048', '#8A7F6C', '#3D3029'], 'pierna': ['#5A5344', '#232425', '#3D3029', '#7A6A58']}
tmp = os.environ.get('TEMP', 'C:/tmp').replace('\\', '/') + '/c5_panel_%d_' % os.getpid(); files = []; rep = []
for i, s in enumerate(SPEC):
    name, luz, pose = s[0], s[1], s[2]
    if pose.startswith('P_'):
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import p20_poses; p20_poses.apply(rig, pose)
    else: rig.data.pose_position = pose
    bpy.context.view_layer.update()
    tgt, d, dist, lens = (VIEWS7.get(name) or VIEWS5[name])(); d = Vector(d).normalized(); neu = luz == 'neutra'; osc = luz == 'oscura'
    for l in CINE: l.hide_render = neu or osc
    sc.world = w_dark if osc else (w if neu else w_cine); KEYN.hide_render = not neu; floor.hide_render = neu or osc; chips = []
    for o in DARK: o.hide_render = not osc
    for o in CARDS: o.hide_render = osc
    for o in bpy.data.objects:
        if o.name.startswith('c7_lampara_llama'): o.hide_render = False
    if osc:
        fo = socket(); WALLY = fo.y - 0.30; wall.location = (0, WALLY, .05); FL.location = fo + Vector((0, -.0025, 0)); SPILL.location = fo + Vector((0, -.004, -.002))
    if neu:
        side = d.cross(Vector((0, 0, 1))).normalized(); lp = tgt + (d + side * -.7 + Vector((0, 0, .7))).normalized() * .15
        KEYN.location = lp; KEYN.rotation_euler = (tgt - lp).to_track_quat('-Z', 'Y').to_euler(); KEYN.data.energy = 0.45 * math.pi * math.pi * .15 ** 2 * 1.25   # ~0,45 de blanco de frente
        if len(s) > 3:
            hw = dist * 36 / lens / 2 * min(1, W / H); hh = hw * H / W if W <= H else dist * 36 / lens / 2 * H / W; hw = hh * W / H
            up = side.cross(d).normalized(); cs = hw * .2
            for k, hx in enumerate(MUESTRAS[s[3]]):
                bm = bmesh.new(); c = tgt - side * 0 + side * (-hw * .78 + k * cs * 1.15) - up * hh * .86 + d * dist * .0
                vs = [bm.verts.new(c + side * sx * cs / 2 + up * sy * cs / 2) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; bm.faces.new(vs); me = bpy.data.meshes.new('chip'); bm.to_mesh(me); bm.free()
                m = mat(hx, 1.0, name='chip_' + hx[1:]); m.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value = 0.0; me.materials.append(m); o = bpy.data.objects.new('chip', me); sc.collection.objects.link(o); chips.append(o)
    f = tmp + '%02d.png' % i; cam.data.type = 'ORTHO' if name.startswith('pp_') else 'PERSP'; cam.data.ortho_scale = .062 * max(1, H / W); shoot(cam, f, tgt + d * dist, tgt, lens); files.append(f)
    if osc:
        im_ = bpy.data.images.load(f); px_ = np.array(im_.pixels[:], dtype=np.float32).reshape(-1, 4); Y_ = px_[:, 0] * .2126 + px_[:, 1] * .7152 + px_[:, 2] * .0722
        print('[L] oscuro: pixeles con L*>98: %.3f %% del cuadro; maximo Y %.2f' % (100.0 * float((Y_ > 0.9).mean()), float(Y_.max())))
    for o in chips: o.hide_render = True
R = (len(files) + COLS - 1) // COLS; canvas = np.zeros((H * R, W * COLS, 4), dtype=np.float32); canvas[..., 3] = 1
for i, f in enumerate(files):
    im = bpy.data.images.load(f); px = np.array(im.pixels[:], dtype=np.float32).reshape(H, W, 4); r, c = divmod(i, COLS); y0 = (R - 1 - r) * H; canvas[y0:y0 + H, c * W:(c + 1) * W] = px; os.remove(f)
out = bpy.data.images.new('sheet', W * COLS, H * R, alpha=False); out.pixels = canvas.ravel().tolist(); out.filepath_raw = OUTP; out.file_format = 'PNG'; out.save(); print('[D] hoja', OUTP, W * COLS, H * R)
