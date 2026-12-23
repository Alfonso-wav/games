# T-628.3a - interior transitable de la casa steampunk (Paco, artista 3D, 2026-12-22).
# Uso: blender.exe -b --python house_interior_build.py     (sin interfaz, CPU; REENTRANTE: parte de escena vacia)
# Reutiliza SIN modificar T-625.4_rooms.py: se lee su texto, se le aplican parches comprobados con assert
# (solo en memoria) y se ejecuta con exec. Asi el estudio y el dormitorio llevan los mismos muebles,
# posiciones y materiales que los aprobados, pero con huecos de 1,25 m, sin cielos, siluetas ni
# pasillos falsos, y en las coordenadas del mundo del guion (art/briefs/T-628_paseo_tento.md, seccion 2).
import bpy, sys, os, math, random, time, json
from math import radians
from mathutils import Vector, Matrix

ROOT = r"."
RS = ROOT + r"\art\source\3d\props\_scripts\T-625.4_rooms.py"
OUT = ROOT + r"\art\source\3d\rooms\steampunk\house_interior.blend"
PREV = ROOT + r"\art\source\3d\_previews\T-628"
LOG = PREV + r"\build_log.txt"
os.makedirs(PREV, exist_ok=True)
os.makedirs(os.path.dirname(OUT), exist_ok=True)
_lf = open(LOG, 'w', encoding='utf-8')


def log(*a):
    s = ' '.join(str(x) for x in a)
    print(s, flush=True)
    _lf.write(s + '\n')
    _lf.flush()


T0 = time.time()
# ----------------------------------------------------------------------------- parches en memoria
src = open(RS, encoding='utf-8').read().rstrip()
assert src.endswith("main()")
src = src[:-6]


def sub(old, new):
    global src
    assert src.count(old) == 1, ('parche no unico/ausente', old[:60], src.count(old))
    src = src.replace(old, new)


def region(start, end, new):
    global src
    assert src.count(start) == 1 and src.count(end) == 1, ('region', start[:40], end[:40])
    i, j = src.index(start), src.index(end)
    assert i < j
    src = src[:i] + new + src[j:]


sub("        self.hx, self.hy, self.H = hx, hy, H\n",
    "        self.hx, self.hy, self.H = hx, hy, H\n"
    "        self.top = H + .2; self.clip = {}; self.clipf = False; self.fb = .4; self.wz0 = -.3\n"
    "        self.slabs = None; self.base = None; self.fx0 = -1e9\n")

sub("def cuts(lo, hi, opens):",
    "def _cl(R, w, a, b):\n"
    "    if not R.clipf:\n        return (a, b)\n"
    "    c = R.clip.get(w)\n"
    "    if not c:\n        return (a, b)\n"
    "    a2, b2 = max(a, c[0]), min(b, c[1])\n"
    "    return (a2, b2) if b2 - a2 > .02 else None\n\n\n"
    "def cuts(lo, hi, opens):")

sub("    bx(M, 'burnt', -hx - .25, hx + .25, -hy - .25, hy + .25, -.4, -.03, bev=0)\n",
    "    _b = R.base or (-hx - .25, hx + .25, -hy - .25, hy + .25)\n"
    "    bx(M, 'burnt', _b[0], _b[1], _b[2], _b[3], -R.fb, -.03, bev=0)\n")

sub("            bx(M, rng.choice(keys), max(x0, -hx - .2) + .003, x1 - .003, y + .003, min(y + wd, hy + .02) - .003, -.035, zt, bev=.0015)\n",
    "            _ch = rng.choice(keys)\n"
    "            _xa = max(x0, -hx - .2, R.fx0) + .003\n"
    "            if x1 - .003 > _xa + .01:\n"
    "                bx(M, _ch, _xa, x1 - .003, y + .003, min(y + wd, hy + .02) - .003, -.035, zt, bev=.0015)\n")

region("    # --- paredes con huecos (papel pintado)\n", "    # --- friso de madera, rodapie y moldura de techo",
       "    # --- paredes con huecos (papel pintado). T-628.3a: 'plain' no corta muro (solo friso), clip por muro, cotas propias\n"
       "    for w in 'NSEW':\n"
       "        L = R.length(w)\n"
       "        ext = .2 if w in 'NS' else 0.0\n"
       "        ops = [(o['u'] - o['w'] / 2, o['u'] + o['w'] / 2, o['z0'], o['z1']) for o in openings if o['wall'] == w and o['kind'] != 'plain']\n"
       "        segs = cuts(-L - ext, L + ext, [(a, b) for (a, b, _, _) in ops])\n"
       "        cl = R.clip.get(w)\n"
       "        if cl:\n"
       "            segs = [(max(a, cl[0]), min(b, cl[1])) for (a, b) in segs if min(b, cl[1]) - max(a, cl[0]) > .01]\n"
       "            ops = [q for q in ops if q[0] >= cl[0] - 1e-6 and q[1] <= cl[1] + 1e-6]\n"
       "        for (a, b) in segs:\n"
       "            R.wb(M, 'paper', w, a, b, 0, .2, R.wz0, R.top)\n"
       "        for (a, b, z0, z1) in ops:\n"
       "            if z0 > 0:\n"
       "                R.wb(M, 'paper', w, a, b, 0, .2, R.wz0, z0)\n"
       "            R.wb(M, 'paper', w, a, b, 0, .2, z1, R.top)\n")

sub("            if b - a < .05:\n                continue\n",
    "            if b - a < .05:\n                continue\n"
    "            _s = _cl(R, w, a, b)\n"
    "            if _s is None:\n                continue\n"
    "            a, b = _s\n")

sub("        R.wb(M, ko, w, -L - (.2 if w in 'NS' else 0), L + (.2 if w in 'NS' else 0), -.06, 0, H - .13, H, bev=.005)\n",
    "        _s = _cl(R, w, -L - (.2 if w in 'NS' else 0), L + (.2 if w in 'NS' else 0))\n"
    "        if _s is not None:\n"
    "            R.wb(M, ko, w, _s[0], _s[1], -.06, 0, H - .13, H, bev=.005)\n")

region("    # --- huecos: puertas y ventanas\n", "    # --- techo con vigas\n",
       "    # --- huecos (T-628.3a): puertas, marcos sin hoja y ventanas; jambas con resalte de 5 mm (sin caras coplanares)\n"
       "    for o in openings:\n"
       "        if o['kind'] == 'plain':\n"
       "            continue\n"
       "        w, u, wd, z0, z1 = o['wall'], o['u'], o['w'], o['z0'], o['z1']\n"
       "        a, b = u - wd / 2, u + wd / 2\n"
       "        if o['kind'] in ('door', 'frame'):\n"
       "            R.wb(M, 'walnut.z', w, a - .085, a + .005, -.04, .205, 0, z1 + .085, bev=.004)\n"
       "            R.wb(M, 'walnut.z', w, b - .005, b + .085, -.04, .205, 0, z1 + .085, bev=.004)\n"
       "            R.wb(M, 'walnut.x', w, a - .085, b + .085, -.04, .205, z1 - .005, z1 + .085, bev=.004)\n"
       "            R.wb(M, 'oak.x', w, a - .02, b + .02, -.03, .205, -.04, .0015, bev=0)  # umbral\n"
       "            if o['kind'] == 'door':\n"
       "                door(M, R, o)\n"
       "        else:\n"
       "            R.wb(M, 'walnut.z', w, a - .06, a + .005, -.035, .205, z0 - .05, z1 + .06, bev=.004)\n"
       "            R.wb(M, 'walnut.z', w, b - .005, b + .06, -.035, .205, z0 - .05, z1 + .06, bev=.004)\n"
       "            R.wb(M, 'walnut.x', w, a - .06, b + .06, -.035, .205, z1 - .005, z1 + .06, bev=.004)\n"
       "            R.wb(M, 'walnut.x', w, a - .09, b + .09, -.075, .1, z0 - .05, z0 + .01, bev=.005)   # alfeizar\n"
       "            R.wb(M, 'glass', w, a, b, .09, .1, z0, z1)\n"
       "            R.wb(M, 'burnt.z', w, u - .014, u + .014, .07, .12, z0, z1, bev=.002)\n"
       "            zm = (z0 + z1) / 2 + .1\n"
       "            R.wb(M, 'burnt.x', w, a, b, .07, .12, zm - .014, zm + .014, bev=.002)\n")

sub("    bx(MC, 'plaster', -hx - .25, hx + .25, -hy - .25, hy + .25, H, H + .2, bev=0)\n",
    "    for sb in (R.slabs or [(-hx - .25, hx + .25, -hy - .25, hy + .25)]):\n"
    "        bx(MC, 'plaster', sb[0], sb[1], sb[2], sb[3], H, R.top, bev=0)\n")

region("    # pasillo oscuro tras el hueco\n", "def copper_run(", "    pass\n\n\n")

H = {'__name__': 'R4'}
exec(compile(src, 'T-625.4_patched', 'exec'), H)
G = H['G']
Room, mk_light, place_piece, place_desk, copper_run = [H[k] for k in ('Room', 'mk_light', 'place_piece', 'place_desk', 'copper_run')]
Mesh, bx, cyl, sph, lathe, pipe, clamp, wheel, gauge, hexc = [H[k] for k in ('Mesh', 'bx', 'cyl', 'sph', 'lathe', 'pipe', 'clamp', 'wheel', 'gauge', 'hexc')]
log('parches aplicados y T-625.4 cargado', round(time.time() - T0, 1), 's')

# ----------------------------------------------------------------------------- escena
bpy.ops.wm.read_factory_settings(use_empty=True)
G['MATC'].clear()
sc = bpy.context.scene
sc.render.engine = 'CYCLES'
sc.cycles.device = 'CPU'
wd_ = bpy.data.worlds.new('W_dark')
sc.world = wd_
wd_.use_nodes = True
bg = wd_.node_tree.nodes['Background']
bg.inputs['Color'].default_value = hexc('10131A')
bg.inputs['Strength'].default_value = .02

MANIFEST = dict(rooms={}, furniture={})


def grab(fn):
    before = set(bpy.data.objects.keys())
    r = fn()
    return [bpy.data.objects[k] for k in bpy.data.objects.keys() if k not in before], r


def finish_meshes(M, pre, off):
    objs, _ = grab(lambda: G['build'](M))
    for o in objs:
        o.name = pre + o.name
        o.location = off
    return objs


def room(name, R, openings, rng, off, extra=None, pre=None):
    pre = pre or name + '_'
    M, MC, MP = Mesh(), Mesh(), Mesh()
    H['build_shell'](M, MC, R, openings, 'y', 0, rng)
    if extra:
        extra(R, MP)
    o1 = finish_meshes(M, pre + 'shell_', off)
    o2 = finish_meshes(MP, pre + 'props_', off)
    o3 = finish_meshes(MC, pre + 'ceil_', off)
    MANIFEST['rooms'][name] = dict(offset=list(off), R=[R.hx, R.hy, R.H], n=len(o1) + len(o2) + len(o3))
    return o1 + o2 + o3


# ----------------------------------------------------------------------------- estudio
OFF_S = Vector((-2.4, 1.85, 0.6))
RS_ = Room(2.5, 2.25)
RS_.fb = .4
ops_s = [dict(kind='window', wall='N', u=0.0, w=1.5, z0=1.0, z1=2.4),
         dict(kind='door', wall='S', u=1.425, w=1.25, z0=0, z1=2.05, open=95, hinge=-1)]


def study_extra(R, MP):
    e = R.hx - .06
    copper_run(MP, [(e, -1.3, 2.62), (e, R.hy - .06, 2.62), (1.1, R.hy - .06, 2.62)])
    copper_run(MP, [(e, 1.45, 2.62), (e, 1.45, .12), (e - .2, 1.45, .12)], r=.02)
    wheel(MP, 'iron', (e - .05, 1.45, 1.25), (-1, 0, 0), .06)
    gauge(MP, (e - .035, 1.45, 1.75), (-1, 0, 0))
    for zz in (1.3, 2.0):
        clamp(MP, (e, 1.45, zz), (0, 0, 1), .02)
    cyl(MP, 'soot', (0, -.25, 2.78), (0, -.25, 2.36), .006, seg=6)
    lathe(MP, 'brass', [(.018, 2.36), (.026, 2.34), (.026, 2.27), (.02, 2.25)], (0, -.25, 0), (0, 0, 1), 14)
    sph(MP, 'filament', (0, -.25, 2.2), .042, sz=1.25, seg=12, rings=8)


room('study', RS_, ops_s, random.Random(6254), OFF_S, study_extra)
FURN = {}   # nombre -> (local pos, rot, empty)


def furn(room_name, key, em, lpos, rot, off):
    em.location = Vector(lpos) + off
    FURN[room_name + '/' + key] = dict(local=list(lpos), rot=rot, off=list(off))
    return em


R = RS_
off = OFF_S
furn('study', 'desk_pedestal_oak', place_desk('desk_pedestal_oak', (0, 0, 0), 0), (0, R.hy - .383 - .045, 0), 0, off)
em, _ = place_piece('bookcase_pipes', 3, (0, 0, 0), 90); furn('study', 'bookcase_pipes', em, (-R.hx + .2 + .05, .95, 0), 90, off)
em, _ = place_piece('armchair_wing', 1, (0, 0, 0), 100); furn('study', 'armchair_wing', em, (-1.55, -.55, 0), 100, off)
em, _ = place_piece('floor_lamp_gas', 8, (0, 0, 0), 180); furn('study', 'floor_lamp_gas', em, (-2.0, -1.55, 0), 180, off); lamp_em = em
em, _ = place_piece('wall_clock_gears', 6, (0, 0, 0), -90); furn('study', 'wall_clock_gears', em, (R.hx - .047, .3, 0), -90, off)
bpy.context.view_layer.update()
mk_light('POINT', 'study_gas_lamp_light', lamp_em.matrix_world @ Vector((0, 0, 1.30)), 120, 'FFC27A', size=.03, hide=False)
mk_light('POINT', 'study_bulb_light', Vector((0, -.25, 2.15)) + OFF_S, 300, 'FF9A45', size=.05, hide=False)
log('estudio listo', round(time.time() - T0, 1), 's')

# ----------------------------------------------------------------------------- dormitorio (piso alto)
OFF_B = Vector((-2.55, 2.0, 3.9))
RB_ = Room(2.35, 2.1)
RB_.fb = .25
RB_.wz0 = -.2
ops_b = [dict(kind='window', wall='W', u=.5, w=1.2, z0=1.0, z1=2.4),
         dict(kind='door', wall='E', u=-.975, w=1.25, z0=0, z1=2.05, open=-95, hinge=1)]


def bed_extra(R, MP):
    e = R.hy - .06
    copper_run(MP, [(-R.hx + .06, e, 2.45), (R.hx - .06, e, 2.45)])
    copper_run(MP, [(-1.5, e, 2.45), (-1.5, e, .12), (-1.5, e - .2, .12)], r=.02)
    wheel(MP, 'iron', (-1.5, e - .05, 1.2), (0, -1, 0), .06)
    gauge(MP, (-1.5, e - .035, 1.7), (0, -1, 0))
    for zz in (1.35, 2.0):
        clamp(MP, (-1.5, e, zz), (0, 0, 1), .02)
    cyl(MP, 'soot', (.1, -.25, 2.78), (.1, -.25, 2.38), .006, seg=6)
    lathe(MP, 'brass', [(.018, 2.38), (.026, 2.36), (.026, 2.29), (.02, 2.27)], (.1, -.25, 0), (0, 0, 1), 14)
    sph(MP, 'filament', (.1, -.25, 2.22), .042, sz=1.25, seg=12, rings=8)


room('bedroom', RB_, ops_b, random.Random(6255), OFF_B, bed_extra)
R = RB_
off = OFF_B
em, _ = place_piece('bed_brass_heater', 4, (0, 0, 0), 0); furn('bedroom', 'bed_brass_heater', em, (0, R.hy - 1.041 - .055, 0), 0, off)
em, _ = place_piece('trunk_campaign', 7, (0, 0, 0), 90); furn('bedroom', 'trunk_campaign', em, (-R.hx + .271 + .055, .5, 0), 90, off)
em, _ = place_piece('wardrobe_wheel_lock', 9, (0, 0, 0), -90); furn('bedroom', 'wardrobe_wheel_lock', em, (R.hx - .3 - .055, .9, 0), -90, off)
em, _ = place_piece('sideboard_plate_warmer', 5, (0, 0, 0), 180); furn('bedroom', 'sideboard_plate_warmer', em, (-.4, -R.hy + .26 + .055, 0), 180, off)
mk_light('POINT', 'bedroom_bulb_light', Vector((.1, -.25, 2.15)) + OFF_B, 260, 'FF9A45', size=.05, hide=False)
log('dormitorio listo', round(time.time() - T0, 1), 's')

# ----------------------------------------------------------------------------- recibidor
CEN_R = Vector((1.15, -2.35, 0.6))
RR_ = Room(3.75, 1.75)
RR_.top = 3.0 + .28
RR_.clip = {'N': (-.85, 3.95)}      # x >= 0.3: el resto del muro N es el muro S del estudio
RR_.slabs = [(-3.95, -.85, -1.95, 1.75), (-.85, 3.95, -1.95, 1.95)]
ops_r = [dict(kind='plain', wall='N', u=-2.125, w=1.25, z0=0, z1=2.05),             # puerta del estudio (la abre el estudio)
         dict(kind='frame', wall='S', u=-2.375, w=1.25, z0=0, z1=2.1),              # puerta principal (hoja: no es mia)
         dict(kind='frame', wall='S', u=2.65, w=1.2, z0=0, z1=2.1),                 # hueco de la torre, sin hoja
         dict(kind='window', wall='S', u=.4, w=1.2, z0=1.0, z1=2.4)]               # ventana S, x 0.95..2.15


def recib_extra(R, MP):
    # perchero vacio en el muro N (x 1.7..2.5) y UN tubo de cobre en el muro E
    bx(MP, 'walnut.x', .55, 1.35, 1.72, 1.755, 1.45, 1.6, bev=.004)
    for xx in (.62, .83, 1.05, 1.27):
        cyl(MP, 'brass', (xx, 1.72, 1.52), (xx, 1.60, 1.52), .008, seg=8)
        sph(MP, 'brass', (xx, 1.60, 1.52), .013, seg=8, rings=5)
        cyl(MP, 'brass', (xx, 1.60, 1.52), (xx, 1.60, 1.575), .008, seg=8)
    e = R.hx - .06
    copper_run(MP, [(e, -1.6, 2.45), (e, 1.6, 2.45)])


room('recib', RR_, ops_r, random.Random(6256), CEN_R, recib_extra)
log('recibidor listo', round(time.time() - T0, 1), 's')

# ----------------------------------------------------------------------------- torre (6 peldaños, cerrada y oscura)
MT = Mesh()
bx(MT, 'paper', 2.8, 3.0, -7.0, -4.3, 0.3, 4.85)
bx(MT, 'paper', 4.6, 4.8, -7.0, -4.3, 0.3, 4.85)
bx(MT, 'soot', 2.8, 4.8, -7.0, -6.8, 0.3, 4.85)                 # fondo: a negro
bx(MT, 'plaster', 2.8, 4.8, -7.0, -4.1, 4.85, 5.0)               # techo
bx(MT, 'paper', 2.8, 4.8, -4.3, -4.1, 3.88, 4.85)                # frontal sobre el techo del recibidor
bx(MT, 'burnt', 3.0, 4.6, -6.8, -4.3, 0.2, 0.57)                 # base del suelo
bx(MT, 'oak.x', 3.0, 4.6, -4.9, -4.3, 0.565, 0.6)                # rellano plano, cota 0.6
RISE, TREAD = .183, .27
for i in range(1, 7):
    yf = -4.9 - TREAD * (i - 1)
    yb = -4.9 - TREAD * i if i < 6 else -6.8
    zt = 0.6 + RISE * i
    bx(MT, 'walnut.x', 3.0, 4.6, yb, yf, 0.5, zt - .02, bev=0)
    bx(MT, 'oak.x', 3.0, 4.6, yb, yf + .025, zt - .035, zt, bev=.003)
# pasamanos de latón en el muro E, 0.9 m sobre los cantos
XR = 4.545


def zr(y):
    if y >= -4.9:
        return 0.783 + .9
    if y >= -6.25:
        return 0.783 + .678 * (-4.9 - y) + .9
    return 1.698 + .9


pts = [(XR, -4.55, zr(-4.55)), (XR, -4.9, zr(-4.9)), (XR, -6.25, zr(-6.25)), (XR, -6.7, zr(-6.7))]
pipe(MT, 'brass', pts, .02)
for yb_ in (-4.65, -5.45, -6.2, -6.65):
    cyl(MT, 'brass', (4.6, yb_, zr(yb_) - .02), (XR, yb_, zr(yb_) - .02), .008, seg=8)
    cyl(MT, 'brass', (4.6, yb_, zr(yb_) - .02), (4.595, yb_, zr(yb_) - .02), .026, seg=10)
objs = finish_meshes(MT, 'tower_', Vector((0, 0, 0)))
MANIFEST['rooms']['tower'] = dict(offset=[0, 0, 0], n=len(objs))
log('torre lista', round(time.time() - T0, 1), 's')

# ----------------------------------------------------------------------------- pasillo alto
CEN_C = Vector((0.8, 0.75, 3.9))
RC_ = Room(0.8, 1.75)
RC_.fb = .2
RC_.wz0 = -.15
RC_.clip = {'W': (-1.75, -1.05), 'N': (-.8, 1.0)}
RC_.clipf = True
RC_.fx0 = -.8
RC_.base = (-.75, .8 + .25, -2.0, 2.0)
RC_.slabs = [(-.75, 1.05, -2.0, 2.0), (-1.0, -.75, -2.0, -1.1)]
ops_c = [dict(kind='plain', wall='W', u=.275, w=1.25, z0=0, z1=2.05)]
room('corridor', RC_, ops_c, random.Random(6257), CEN_C, None)
log('pasillo listo', round(time.time() - T0, 1), 's')

# ----------------------------------------------------------------------------- limpieza y guardar
# el escritorio trae sus LOD ocultos (_high, _lod1, _lod2) en el origen, sin padre y con hide_render: fuera
for o in list(bpy.data.objects):
    if o.type == 'MESH' and o.name.startswith('desk_pedestal_oak_') and o.name.split('_')[-1] in ('high', 'lod1', 'lod2'):
        bpy.data.objects.remove(o, do_unlink=True)
for o in bpy.data.objects:
    if o.type == 'MESH':
        for p in o.data.polygons:
            p.use_smooth = p.use_smooth
bpy.ops.wm.save_as_mainfile(filepath=OUT)
MANIFEST['furniture'] = FURN
json.dump(MANIFEST, open(PREV + r'\manifest.json', 'w'), indent=1)
nm = sum(1 for o in bpy.data.objects if o.type == 'MESH')
tris = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in bpy.data.objects if o.type == 'MESH')
log('GUARDADO', OUT, 'mallas', nm, 'tris', tris, 'luces', [o.name for o in bpy.data.objects if o.type == 'LIGHT'], round(time.time() - T0, 1), 's')
