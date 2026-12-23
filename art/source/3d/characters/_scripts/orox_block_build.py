# T-145.4 Fase 1 - Orox, bloque riggeado con la silueta C (Punta v2). Blockout facetado por envolventes convexas.
# Uso: blender.exe -b --python orox_block_build.py -- [--save art/source/3d/characters/orox_block.blend]
# Frente = -Y, izquierda del personaje = +X (convencion Blender), 1 u = 1 m, altura 1,40 m.
# Construye de cero (proceso propio: no toca el Blender abierto, L-077). No exporta: eso va en orox_block_export.py.
import bpy, bmesh, math, sys
import numpy as np
from mathutils import Vector, Matrix, Quaternion
from mathutils.bvhtree import BVHTree

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
def arg(k, d):
    return argv[argv.index(k) + 1] if k in argv else d
SAVE = arg("--save", r"./art/source/3d/characters/orox_block.blend")

bpy.ops.wm.read_factory_settings(use_empty=True)
scn = bpy.context.scene
scn.render.fps = 30

def lin(h):
    h = h.lstrip("#"); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return [(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4) for x in c] + [1]

MATS = {}
def mat(name, hexcol, rough, spec=0.3, emit=0.0):
    if name in MATS: return MATS[name]
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = lin(hexcol)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Specular IOR Level"].default_value = spec
    if emit:
        b.inputs["Emission Color"].default_value = lin(hexcol)
        b.inputs["Emission Strength"].default_value = emit
    MATS[name] = m; return m

CLOTH = mat("ms_orox_cloth", "#26272C", 0.88, 0.30)
CLOTH_OLD = mat("ms_orox_cloth_old", "#2F3034", 0.92, 0.25)
KNIT = mat("ms_orox_knit", "#2B2B30", 0.90, 0.25)
RUBBER = mat("ms_orox_rubber", "#1F2023", 0.72, 0.35)
TAPE = mat("ms_orox_tape", "#303036", 0.82, 0.30)
THREAD = mat("ms_orox_thread", "#4A4A50", 0.90, 0.25)
SOOT = mat("dy_soot", "#1C1D21", 0.62, 0.40)
# Ojos: un material por ojo (L-056: el izquierdo falla; el shader puede animarlos por separado) + el pixel quemado del izquierdo
EYE_R = mat("ms_orox_eye_R", "#2364FF", 0.5, 0.0, emit=2.0)
EYE_L = mat("ms_orox_eye_L", "#2364FF", 0.5, 0.0, emit=2.0)
EYE_DEAD = mat("ms_orox_eye_L_dead", "#0B2A7A", 0.5, 0.0, emit=0.55)

# ---------------------------------------------------------------- geometria
OBJS = {"Orox_body": bmesh.new(), "Orox_eye_L": bmesh.new(), "Orox_eye_R": bmesh.new()}
MATSLOT = {k: {} for k in OBJS}      # nombre material -> indice
GROUPS = {k: {} for k in OBJS}       # hueso -> [indices de vertice]
PARTS = []                           # registro (nombre, objeto, hueso, tris)

def hull_into(obj, name, pts, m, bone, bevel=0.006):
    bm = bmesh.new()
    for p in pts: bm.verts.new(Vector(p))
    res = bmesh.ops.convex_hull(bm, input=bm.verts[:])
    bmesh.ops.delete(bm, geom=res["geom_interior"], context="VERTS")
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(1.5), verts=bm.verts[:], edges=bm.edges[:])
    if bevel:
        ed = [e for e in bm.edges if len(e.link_faces) == 2 and e.calc_face_angle(0) > math.radians(25)]
        if ed:
            bmesh.ops.bevel(bm, geom=ed, offset=bevel, offset_type="OFFSET", segments=1, affect="EDGES")
    big = OBJS[obj]
    slots = MATSLOT[obj]
    if m.name not in slots: slots[m.name] = len(slots)
    mp = {}
    for v in bm.verts:
        nv = big.verts.new(v.co); mp[v] = nv
        GROUPS[obj].setdefault(bone, []).append(len(big.verts) - 1)
    for f in bm.faces:
        nf = big.faces.new([mp[v] for v in f.verts]); nf.material_index = slots[m.name]; nf.smooth = False
    tris = sum(len(f.verts) - 2 for f in bm.faces)
    PARTS.append((name, obj, bone, tris)); bm.free()

def P(name, pts, m=CLOTH, bone="chest", bevel=0.006, obj="Orox_body"):
    hull_into(obj, name, pts, m, bone, bevel)

def octo(cx, y0, y1, z, hw, cut):
    """Octogono irregular (esquinas cortadas). y0 = frente (-Y), y1 = espalda."""
    return [(cx - hw + cut, y0, z), (cx + hw - cut, y0, z), (cx + hw, y0 + cut, z), (cx + hw, y1 - cut, z),
            (cx + hw - cut, y1, z), (cx - hw + cut, y1, z), (cx - hw, y1 - cut, z), (cx - hw, y0 + cut, z)]

def seg(p0, p1, w0, d0, w1, d1):
    p0, p1 = Vector(p0), Vector(p1); a = (p1 - p0).normalized()
    ref = Vector((0, 1, 0)) if abs(a.y) < 0.9 else Vector((1, 0, 0))
    s = a.cross(ref).normalized(); f = s.cross(a).normalized()
    pts = []
    for (p, w, d) in ((p0, w0, d0), (p1, w1, d1)):
        for sx in (-1, 1):
            for sf in (-1, 1):
                pts.append(tuple(p + s * sx * w / 2 + f * sf * d / 2))
    return pts

def box(c, w, d, h, rotz=0):
    x, y, z = c; pts = []
    for sx in (-1, 1):
        for sy in (-1, 1):
            for sz in (-1, 1):
                v = Vector((sx * w / 2, sy * d / 2, sz * h / 2)); v.rotate(Matrix.Rotation(rotz, 3, "Z"))
                pts.append((x + v.x, y + v.y, z + v.z))
    return pts

def obox(c, n, up, w, t, h):
    """Caja orientada: grosor t a lo largo de n (cara de contacto en c - n*t/2... la base queda en c), ancho w, alto h a lo largo de 'up'."""
    n = Vector(n).normalized(); up = (Vector(up) - n * Vector(up).dot(n)).normalized(); s = up.cross(n).normalized()
    c = Vector(c); pts = []
    for a in (-1, 1):
        for b in (-1, 1):
            for k in (0, 1):
                pts.append(tuple(c + s * a * w / 2 + up * b * h / 2 + n * k * t))
    return pts

def lerp_tab(z, zs, vs): return float(np.interp(z, zs, vs))

# ---- tablas de la cabeza (bloque facetado; 0,56 m de alto, 0,50 de ancho, 0,45 de fondo) ----
HZ = [0.84, 1.10, 1.40]
H_FRONT = [-0.335, -0.310, -0.290]
H_BACK = [0.105, 0.140, 0.110]
H_HW = [0.205, 0.250, 0.235]
H_CUT = [0.085, 0.080, 0.075]
def hring(z, slope=False):
    fr, bk, hw, ct = (lerp_tab(z, HZ, t) for t in (H_FRONT, H_BACK, H_HW, H_CUT))
    pts = octo(0.0, fr, bk, z, hw, ct)
    if slope:   # techo plano inclinado 10 grados hacia atras
        pts = [(x, y, z - (y - fr) * math.tan(math.radians(10))) for x, y, z in pts]
    return pts
def head_front(z): return lerp_tab(z, HZ, H_FRONT)

# ---- tronco inclinado ~18 grados (silueta C): centro c(z) ----
def tc(z): return 0.055 - 0.32 * (z - 0.50)
def thw(z): return 0.14 + 0.206 * (z - 0.50)
def tring(z, hw=None, dep=0.24, cut=0.04, dy=0.0):
    hw = thw(z) if hw is None else hw
    return octo(0.0, tc(z) - dep / 2 + dy, tc(z) + dep / 2 + dy, z, hw, cut)

# ======================================================== CABEZA (hueso head)
zc = 0.84 + 0.56 * 0.55                      # centro de la rendija
fy = head_front(zc)
RIDGE = 0.030          # arista central de la cara: 0,03 sobre 0,17 de semiancho = 10 grados por lado (brief 8-12)
def fplane(x, z):      # superficie frontal de la cara (dos planos que se juntan en x = 0)
    return head_front(z) - RIDGE * max(0.0, 1.0 - abs(x) / 0.17)
def hr(z, slope=False, roll=0.0):
    pts = hring(z, slope) + [(0.0, head_front(z) - RIDGE, z)]
    return [(x, y, zz + roll * (x - 0.235)) for x, y, zz in pts]    # techo con un balanceo lateral (asimetria); el punto mas alto queda a 1,40
P("head", hr(0.84) + hr(1.10) + hr(1.40, slope=True, roll=0.07), KNIT, "head", 0.011)
# rendija (dura, mas oscura), ceja que vuela 0,025 (borde superior) y pomulo: siguen los dos planos de la cara
def band(z0, z1, off0, off1, xs=(-0.15, 0.0, 0.15)):
    return [(x, fplane(x, z) + o, z) for x in xs for z, o in ((z0, off0), (z1, off1))]
P("slit", band(zc - 0.0375, zc + 0.0375, -0.003, -0.003) + band(zc - 0.0375, zc + 0.0375, 0.004, 0.004), RUBBER, "head", 0.002)
P("brow", band(zc + 0.0375, zc + 0.0375, -0.026, 0.004, (-0.17, 0.0, 0.17)) + band(zc + 0.0375, zc + 0.065, -0.026, -0.010, (-0.17, 0.0, 0.17)), KNIT, "head", 0.003)
P("cheek", band(zc - 0.0375, zc - 0.056, -0.008, -0.004) + band(zc - 0.0375, zc - 0.056, 0.004, 0.004), KNIT, "head", 0.002)
zw = lambda x: 0.93 + 0.30 * x
P("face_wrap", [(x, fplane(x, zw(x) + dz) + o, zw(x) + dz) for x in (-0.17, 0.0, 0.17) for dz in (-0.032, 0.032) for o in (-0.011, 0.003)], KNIT, "head", 0.003)
# 'pico' bajo de la silueta C: cuna que sale de la nuca a media altura, 0,24 m hacia atras y caida; la cabeza sigue siendo un bloque
yk = lerp_tab(1.0, HZ, H_BACK)
P("beak", [(-0.120, yk - 0.015, 1.105), (0.120, yk - 0.015, 1.105), (-0.120, yk - 0.015, 0.925), (0.120, yk - 0.015, 0.925),
           (-0.090, 0.22, 1.045), (0.050, 0.22, 1.045), (-0.090, 0.22, 0.93), (0.050, 0.22, 0.93),
           (-0.065, 0.37, 0.985), (-0.015, 0.37, 0.985), (-0.065, 0.35, 0.935), (-0.015, 0.35, 0.935)], KNIT, "head", 0.004)
P("beak_band", box((-0.02, 0.215, 0.985), 0.17, 0.03, 0.12, 0.0), TAPE, "head", 0.003)    # vuelta de cinta que ata el pico

# ======================================================== CUELLO: braga de 3 vueltas planas (hueso neck)
for k, (z, hw) in enumerate(((0.835, 0.225), (0.857, 0.195), (0.879, 0.165))):
    P(f"neck{k}", octo(0.0, tc(z) - 0.12 + 0.01 * k, tc(z) + 0.12 - 0.01 * k, z, hw, 0.05) + octo(0.0, tc(z + 0.022) - 0.12 + 0.01 * (k + 1), tc(z + 0.022) + 0.12 - 0.01 * (k + 1), z + 0.022, hw - 0.012, 0.05), KNIT, "neck", 0.003)

# ======================================================== TRONCO
P("torso_lo", tring(0.50) + tring(0.66), CLOTH, "spine", 0.006)
sh_top = octo(0.0, tc(0.865) - 0.105, tc(0.865) + 0.095, 0.865, 0.155, 0.05)
P("torso_hi", tring(0.66) + tring(0.84, 0.21, 0.24, 0.06) + sh_top, CLOTH, "chest", 0.006)
fz = lambda z: tc(z) - 0.12
P("lapel", [(-0.15, fz(0.82) - 0.001, 0.82), (-0.085, fz(0.82) - 0.001, 0.82), (0.11, fz(0.54) - 0.001, 0.54), (0.045, fz(0.54) - 0.001, 0.54),
            (-0.15, fz(0.82) - 0.013, 0.82), (-0.085, fz(0.82) - 0.013, 0.82), (0.11, fz(0.54) - 0.013, 0.54), (0.045, fz(0.54) - 0.013, 0.54)], THREAD, "chest", 0.002)
# remiendo de lona vieja en el costado derecho (-X) y cerco de tela doblada
P("patch_R", obox((-thw(0.72) + 0.004, tc(0.72) - 0.02, 0.70), (-1, 0, 0), (0, 0, 1), 0.10, 0.007, 0.11), CLOTH_OLD, "chest", 0.002)
P("belt", octo(0.0, tc(0.50) - 0.115, tc(0.50) + 0.115, 0.50 + 0.018, 0.15, 0.045) + octo(0.0, tc(0.50) - 0.115, tc(0.50) + 0.115, 0.50 - 0.018, 0.15, 0.045), TAPE, "hips", 0.004)
P("buckle", box((0.0, tc(0.50) - 0.119, 0.50), 0.05, 0.014, 0.04), SOOT, "hips", 0.003)
P("pelvis", box((0, 0.055, 0.455), 0.27, 0.20, 0.11), CLOTH, "hips", 0.006)
# faldones de la chaqueta (masa negra + tela sobrante): delantero largo a la derecha y dos traseros de distinto largo
P("skirt_front", [(-0.13, tc(0.50) - 0.125, 0.505), (0.15, tc(0.50) - 0.125, 0.505), (-0.13, tc(0.50) - 0.10, 0.505), (0.15, tc(0.50) - 0.10, 0.505),
                  (-0.15, -0.165, 0.375), (0.02, -0.19, 0.325), (-0.15, -0.14, 0.375), (0.02, -0.165, 0.325), (0.17, -0.15, 0.405), (0.17, -0.125, 0.405)], CLOTH, "hips", 0.004)
P("skirt_back_L", [(0.02, tc(0.50) + 0.10, 0.505), (0.17, tc(0.50) + 0.10, 0.505), (0.02, tc(0.50) + 0.125, 0.505), (0.17, tc(0.50) + 0.125, 0.505),
                   (0.02, 0.205, 0.33), (0.20, 0.200, 0.36), (0.02, 0.235, 0.33), (0.20, 0.228, 0.36)], CLOTH, "hips", 0.004)
P("skirt_back_R", [(-0.17, tc(0.50) + 0.10, 0.505), (-0.02, tc(0.50) + 0.10, 0.505), (-0.17, tc(0.50) + 0.125, 0.505), (-0.02, tc(0.50) + 0.125, 0.505),
                   (-0.19, 0.185, 0.415), (-0.03, 0.215, 0.37), (-0.19, 0.212, 0.415), (-0.03, 0.242, 0.37)], CLOTH, "hips", 0.004)

# ======================================================== PIERNAS (pantalon ancho hasta la rodilla, espinilla vendada, bota)
for sx, S in ((1, "L"), (-1, "R")):
    x = sx * 0.085
    P(f"thigh_{S}", seg((sx * 0.08, 0.055, 0.46), (x, 0.015, 0.235), 0.165, 0.17, 0.19, 0.175), CLOTH, f"thigh_{S}", 0.006)
    P(f"shin_{S}", seg((x, 0.015, 0.245), (x, 0.045, 0.095), 0.10, 0.105, 0.09, 0.095), TAPE, f"shin_{S}", 0.004)
    for k in range(3):   # vueltas de venda en espiral: cada vuelta es un escalon con arista
        zz = 0.205 - k * 0.045
        P(f"shinwrap_{S}{k}", box((x, 0.022 + k * 0.011, zz), 0.118, 0.122, 0.024, 0.08 * (k - 1)), THREAD if k == 1 else TAPE, f"shin_{S}", 0.003)
    P(f"boot_{S}", [(x + dx, y, z) for dx, y, z in ((-0.05, 0.09, 0.0), (0.05, 0.09, 0.0), (-0.055, -0.085, 0.0), (0.055, -0.085, 0.0), (-0.055, -0.088, 0.04), (0.055, -0.088, 0.04),
                                                      (-0.047, 0.085, 0.10), (0.047, 0.085, 0.10), (-0.047, 0.0, 0.12), (0.047, 0.0, 0.12))], RUBBER, f"foot_{S}", 0.004)
    P(f"toecap_{S}", [(x + dx, y, z) for dx in (-0.054, 0.054) for y, z in ((-0.080, 0.0), (-0.080, 0.045), (-0.125, 0.0), (-0.118, 0.022))], RUBBER, f"toe_{S}", 0.0)

# ======================================================== BRAZOS (hombro izquierdo 0,02 mas bajo: defecto)
dzL = -0.02
ARM = {}
for sx, S in ((1, "L"), (-1, "R")):
    dz = dzL if sx == 1 else 0.0
    sh = (sx * 0.20, -0.04, 0.775 + dz); el = (sx * 0.225, -0.06, 0.625 + dz); wr = (sx * 0.245, -0.105, 0.485 + dz); fg = (sx * 0.255, -0.130, 0.395 + dz)
    ARM[S] = (sh, el, wr, fg)
    P(f"shoulder_{S}", [(sx * 0.17, tc(0.86) - 0.09, 0.865 + dz), (sx * 0.17, tc(0.86) + 0.07, 0.865 + dz), (sx * 0.23, -0.10, 0.80 + dz), (sx * 0.23, 0.01, 0.80 + dz),
                        (sx * 0.20, -0.10, 0.72 + dz), (sx * 0.20, 0.01, 0.72 + dz)], CLOTH, f"upper_arm_{S}", 0.006)
    P(f"upper_arm_{S}", seg(sh, el, 0.115, 0.115, 0.105, 0.105), CLOTH, f"upper_arm_{S}", 0.006)
    P(f"forearm_{S}", seg(el, wr, 0.100, 0.100, 0.088, 0.088), TAPE, f"forearm_{S}", 0.004)
    # puño de manga sobrante (tela heredada): aro + dos lenguetas deshilachadas de distinto largo
    wv = Vector(wr); ev = Vector(el); a = (wv - ev).normalized()
    P(f"cuff_{S}", seg(wv - a * 0.03, wv + a * 0.04, 0.118, 0.118, 0.125, 0.125), CLOTH, f"forearm_{S}", 0.004)
    P(f"hand_{S}", seg(wr, fg, 0.078, 0.05, 0.082, 0.045), TAPE, f"hand_{S}", 0.004)
    P(f"thumb_{S}", box((sx * 0.245 - sx * 0.0, -0.095 + (-0.0), 0.455 + dz), 0.026, 0.034, 0.05, 0.0), TAPE, f"hand_{S}", 0.003)
    for k in range(2):
        P(f"fwrap_{S}{k}", seg(Vector(wr) + (Vector(fg) - Vector(wr)) * (0.25 + 0.4 * k), Vector(wr) + (Vector(fg) - Vector(wr)) * (0.37 + 0.4 * k), 0.09, 0.062, 0.09, 0.062), THREAD if k else TAPE, f"hand_{S}", 0.002)
# desgarro cosido en el hombro izquierdo: 4 puntadas de hilo gris
for k in range(4):
    P(f"stitch{k}", box((0.205 - 0.0, -0.045 + 0.022 * (k - 1.5), 0.846 + dzL + 0.0), 0.03, 0.007, 0.006, 0.45 if k % 2 else -0.45), THREAD, "chest", 0.0)

# ======================================================== OJOS (objetos aparte: material y hueso propios por ojo)
ey = fplane(0.0725, zc) - 0.0055
for sx, S, M in ((1, "L", EYE_L), (-1, "R", EYE_R)):
    cx = sx * 0.0725
    pts = [(cx - 0.0425, zc - 0.002), (cx - 0.025, zc + 0.0215), (cx, zc + 0.0225), (cx + 0.025, zc + 0.0190), (cx + 0.0425, zc + 0.002), (cx + 0.025, zc - 0.0185), (cx, zc - 0.0225), (cx - 0.025, zc - 0.0215)]
    pts = [(x, z + (0.0045 if (x - cx) * sx > 0.03 else 0.0)) for x, z in pts]   # rabillo exterior 6 grados arriba
    pts = [(x, fplane(x, zc) - 0.0055, z) for x, z in pts]
    pts = pts + [(x, y - 0.003, z) for x, y, z in pts]
    P(f"eye_{S}", pts, M, f"eye_{S}", 0.0, obj=f"Orox_eye_{S}")
# pixel quemado del ojo izquierdo: placa diminuta que brilla menos (en el tercio exterior inferior)
dx0 = 0.0725 + 0.012
P("eye_L_dead", [(dx0 + a, fplane(dx0, zc) - 0.0097, zc - 0.009 + b) for a, b in ((-0.006, 0), (0.006, 0), (0.0, 0.006), (0.0, -0.006), (-0.004, 0.004), (0.004, -0.004))], EYE_DEAD, "eye_L", 0.0, obj="Orox_eye_L")

# ======================================================== BVH del cuerpo (sin colas) para colocar los sockets sobre la superficie
OBJS["Orox_body"].normal_update()      # sin esto las normales de las caras salen (0,0,0) y los sockets con normal del impacto quedan de longitud 0
bvh = BVHTree.FromBMesh(OBJS["Orox_body"])
def surf(origin, direction):
    h = bvh.ray_cast(Vector(origin), Vector(direction).normalized(), 3.0)
    assert h[0] is not None, f"sin impacto {origin} {direction}"
    return h[0], h[1]

SOCK = {}   # nombre -> (padre, pos, n, up)
def sock(name, parent, origin, direction, n=None, up=(0, 0, 1)):
    p, hn = surf(origin, direction)
    SOCK[name] = (parent, p, Vector(n).normalized() if n is not None else Vector(hn).normalized(), Vector(up))
    return SOCK[name]
# T-153: seis sockets del brief + socket_palm_R (chip SONDEO de la palma derecha, T-145.7)
sock("socket_back", "chest", (0, 0.6, 0.72), (0, -1, 0), None, (0, -0.30, 0.95))
fe = lambda S, t: Vector(ARM[S][1]).lerp(ARM[S][2], t)
for S, sx in (("L", 1), ("R", -1)):
    c = fe(S, 0.55); a = (Vector(ARM[S][2]) - Vector(ARM[S][1])).normalized()
    sock(f"socket_forearm_{S}", f"forearm_{S}", c + Vector((sx * 0.4, 0, 0)), (-sx, 0, 0), None, -a)
tp = Vector((-0.40, fy + 0.04, zc))
sock("socket_temple_R", "head", tp, (1, 0, 0), (-math.cos(math.radians(15)), math.sin(math.radians(15)), 0), (0, 0, 1))
sock("socket_belt_L", "hips", (0.5, tc(0.56), 0.56), (-1, 0, 0), None, (0, 0, 1))
sh = Vector((0.085, 0.03, 0.17))
sock("socket_shin_L", "shin_L", sh + Vector((0.6 * math.sin(math.radians(30)), -0.6 * math.cos(math.radians(30)), 0)), (-math.sin(math.radians(30)), math.cos(math.radians(30)), 0),
     (math.sin(math.radians(30)), -math.cos(math.radians(30)), 0), (0, 0.05, 0.15))
hc = Vector(ARM["R"][3]).lerp(ARM["R"][2], 0.45)
# palma derecha: la cara interna (hacia el cuerpo, +X) de la mano derecha; arriba = hacia la muñeca
SOCK["socket_palm_R"] = ("hand_R", hc + Vector((0.041, 0, 0)), Vector((1, 0, 0)), Vector(ARM["R"][2]) - Vector(ARM["R"][3]))

# Puertos vacios (placas de dy_soot, esquinas achaflanadas, 0,006 de grosor) debajo de cada socket
PORT = {"socket_back": (0.16, 0.20), "socket_forearm_L": (0.05, 0.08), "socket_forearm_R": (0.05, 0.08), "socket_temple_R": (0.04, 0.05),
        "socket_belt_L": (0.06, 0.07), "socket_shin_L": (0.05, 0.08), "socket_palm_R": (0.045, 0.055)}
for nm, (par, pos, n, up) in SOCK.items():
    w, h = PORT[nm]
    P("port_" + nm[7:], obox(pos - n * 0.001, n, up, w, 0.007, h), SOOT, par, 0.003)
    SOCK[nm] = (par, pos + n * 0.006, n, up)   # la cabeza del hueso queda sobre la superficie vestida (cara del puerto)
pb_ = SOCK["socket_back"]
for sx in (-1, 1):
    for dz in (-0.07, 0.07):
        c = pb_[1] + Vector((sx * 0.06, 0, 0)) + pb_[3].normalized() * dz
        P("rivet", obox(c, pb_[2], pb_[3], 0.012, 0.005, 0.012), THREAD, "chest", 0.0015)

# ======================================================== COLAS de la capucha: salen del nudo hacia los lados y cuelgan fuera de la envolvente del socket de la espalda
TAIL = {}
def tail(S, p0, dirs, lens, w0, w1):
    p = Vector(p0); wd = [w0 + (w1 - w0) * i / len(lens) for i in range(len(lens) + 1)]; pts = [p.copy()]
    for i, (d, L) in enumerate(zip(dirs, lens)):
        q = p + Vector(d).normalized() * L
        ragged = i == len(lens) - 1
        sp = seg(p, q, wd[i], 0.016, wd[i + 1], 0.014)
        ax = (q - p).normalized(); R = Matrix.Rotation(math.radians(38 if S == "R" else -38), 3, ax)   # cintas giradas: se leen de espaldas Y de perfil
        mid = (p + q) / 2; sp = [tuple(mid + R @ (Vector(v) - mid)) for v in sp]
        P(f"tail_{S}{i+1}", sp, KNIT, f"tail_{S}_{i+1}", 0.003)
        pts.append(q); p = q
    TAIL[S] = pts
tail("R", (-0.040, 0.360, 0.970), [(-0.080, -0.010, -0.055), (-0.070, -0.020, -0.115), (-0.010, -0.020, -0.130)], [0.097, 0.140, 0.100], 0.115, 0.060)
tail("L", (0.040, 0.360, 0.970), [(0.075, -0.010, -0.045), (0.055, -0.010, -0.045), (0.015, -0.005, -0.055)], [0.088, 0.071, 0.057], 0.095, 0.050)

# ---- comprobacion: las colas no entran en la envolvente del socket de la espalda (0,30 x 0,36 x 0,22) ----
bp, bn, bu = SOCK["socket_back"][1], SOCK["socket_back"][2], SOCK["socket_back"][3].normalized()
bs = bu.cross(bn).normalized(); bad = 0
for v in OBJS["Orox_body"].verts:
    d = v.co - bp
    if abs(d.dot(bs)) < 0.15 and abs(d.dot(bu)) < 0.18 and 0 < d.dot(bn) < 0.22 and v.index in set(i for k, l in GROUPS["Orox_body"].items() if k.startswith("tail_") for i in l):
        bad += 1
print("COLAS_EN_ENVOLVENTE_ESPALDA", bad)

# ======================================================== ARMADURA
arm_data = bpy.data.armatures.new("Orox_rig")
arm = bpy.data.objects.new("Orox_rig", arm_data)
scn.collection.objects.link(arm)
bpy.context.view_layer.objects.active = arm
bpy.ops.object.mode_set(mode="EDIT")
EB = arm_data.edit_bones
def bone(name, head, tail, parent=None, deform=True, up=None, roll=0.0):
    b = EB.new(name); b.head = Vector(head); b.tail = Vector(tail); b.use_deform = deform
    if parent: b.parent = EB[parent]
    if up is not None: b.align_roll(Vector(up))
    else: b.roll = roll
    return b
bone("hips", (0, 0.055, 0.42), (0, 0.055, 0.50))
bone("spine", (0, 0.055, 0.50), (0, tc(0.66), 0.66), "hips")
bone("chest", (0, tc(0.66), 0.66), (0, tc(0.84), 0.84), "spine")
bone("neck", (0, tc(0.84), 0.84), (0, -0.09, 0.89), "chest")
bone("head", (0, -0.09, 0.89), (0, -0.09, 1.40), "neck")
for S, sx in (("L", 1), ("R", -1)):
    sh, el, wr, fg = ARM[S]
    bone(f"shoulder_{S}", (sx * 0.05, tc(0.80), 0.79), (sx * 0.20, -0.04, sh[2]), "chest")
    bone(f"upper_arm_{S}", sh, el, f"shoulder_{S}")
    bone(f"forearm_{S}", el, wr, f"upper_arm_{S}")
    bone(f"hand_{S}", wr, fg, f"forearm_{S}")
    x = sx * 0.085
    bone(f"thigh_{S}", (sx * 0.08, 0.055, 0.44), (x, 0.015, 0.245), "hips")
    bone(f"shin_{S}", (x, 0.015, 0.245), (x, 0.045, 0.09), f"thigh_{S}")
    bone(f"foot_{S}", (x, 0.045, 0.09), (x, -0.085, 0.045), f"shin_{S}")
    bone(f"toe_{S}", (x, -0.085, 0.045), (x, -0.135, 0.02), f"foot_{S}")
    cx = sx * 0.0725
    bone(f"eye_{S}", (cx, ey, zc - 0.0225), (cx, ey, zc + 0.0225), "head")     # pivote abajo: el parpadeo cierra de abajo arriba
for S in ("R", "L"):
    pts = TAIL[S]
    for i in range(3):
        bone(f"tail_{S}_{i+1}", pts[i], pts[i + 1], "head" if i == 0 else f"tail_{S}_{i}")
for nm, (par, pos, n, up) in SOCK.items():
    bone(nm, pos, pos + n * 0.05, par, deform=False, up=up)
bpy.ops.object.mode_set(mode="OBJECT")

# ======================================================== OBJETOS de malla, grupos de vertices, shape keys
OB = {}
for oname, bm in OBJS.items():
    me = bpy.data.meshes.new(oname); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(oname, me); scn.collection.objects.link(ob)
    inv = {v: k for k, v in MATSLOT[oname].items()}
    for i in range(len(inv)): me.materials.append(bpy.data.materials[inv[i]])
    for b, idx in GROUPS[oname].items():
        ob.vertex_groups.new(name=b).add(idx, 1.0, "REPLACE")
    ob.parent = arm
    md = ob.modifiers.new("Armature", "ARMATURE"); md.object = arm
    OB[oname] = ob
# parpadeo como shape key por ojo (ademas del hueso eye_*): colapsa hacia el borde inferior
for S in ("L", "R"):
    ob = OB[f"Orox_eye_{S}"]; me = ob.data
    ob.shape_key_add(name="Basis")
    k = ob.shape_key_add(name="eye_blink")
    k.value = 0.0                                   # en reposo el ojo esta abierto (el valor por defecto de la clave nueva es 1)
    zmin = min(v.co.z for v in me.vertices)
    for i, v in enumerate(me.vertices):
        k.data[i].co = Vector((v.co.x, v.co.y, zmin + (v.co.z - zmin) * 0.06))

# empties _viz (T-153): cuelgan del Armature con Copy Transforms al hueso socket, en la coleccion orox_viz (fuera del glb)
viz = bpy.data.collections.new("orox_viz"); scn.collection.children.link(viz)
for nm in SOCK:
    e = bpy.data.objects.new(nm + "_viz", None); e.empty_display_type = "ARROWS"; e.empty_display_size = 0.05
    viz.objects.link(e); e.parent = arm
    c = e.constraints.new("COPY_TRANSFORMS"); c.target = arm; c.subtarget = nm

# ======================================================== ANDAR DE PRUEBA (walk_test, 20 fotogramas a 30 fps) y eye_test
bpy.context.view_layer.objects.active = arm
pose = arm.pose
for pb in pose.bones: pb.rotation_mode = "QUATERNION"
def qw(name, axis, ang):
    """Rotacion de 'ang' rad alrededor de un eje del MUNDO (en reposo), expresada en el marco local del hueso."""
    ax = (pose.bones[name].bone.matrix_local.to_3x3().inverted() @ Vector(axis)).normalized()
    return Quaternion(ax, ang)
def lw(name, v):
    return pose.bones[name].bone.matrix_local.to_3x3().inverted() @ Vector(v)
def key(name, f, q=None, loc=None, sc=None):
    pb = pose.bones[name]
    if q is not None: pb.rotation_quaternion = q; pb.keyframe_insert("rotation_quaternion", frame=f)
    if loc is not None: pb.location = loc; pb.keyframe_insert("location", frame=f)
    if sc is not None: pb.scale = sc; pb.keyframe_insert("scale", frame=f)
X = (1, 0, 0); Z = (0, 0, 1); Y = (0, 1, 0)
D = math.radians
arm.animation_data_create()
act = bpy.data.actions.new("walk_test"); act.use_fake_user = True; arm.animation_data.action = act
N = 20
for f in range(0, N + 1, 2):
    th = 2 * math.pi * f / N
    for S, ph in (("L", 0.0), ("R", math.pi)):
        t = th + ph
        fwd = D(22) * math.sin(t)                 # muslo: adelante positivo
        flex = D(6) + D(30) * max(0.0, math.cos(t)) ** 1.5
        key(f"thigh_{S}", f, qw(f"thigh_{S}", X, -fwd))
        key(f"shin_{S}", f, qw(f"shin_{S}", X, +flex))
        key(f"foot_{S}", f, qw(f"foot_{S}", X, fwd - flex + D(8) * max(0.0, -math.cos(t))))
        g = -D(15 if S == "R" else 9) * math.sin(t)  # brazo opuesto; el izquierdo, mas pegado al cuerpo (defecto)
        key(f"upper_arm_{S}", f, qw(f"upper_arm_{S}", X, -g))
        key(f"forearm_{S}", f, qw(f"forearm_{S}", X, -(D(10) + D(10) * max(0.0, g / D(15)))))
    key("hips", f, qw("hips", Z, D(4) * math.sin(th)), loc=lw("hips", (0.008 * math.sin(th), 0, 0.010 * math.cos(2 * th) + 0.002)))
    key("chest", f, qw("chest", Z, -D(6) * math.sin(th)))
    key("head", f, qw("head", Z, D(3) * math.sin(th)) @ qw("head", X, D(2) * math.cos(2 * th)))
    for S, amp in (("R", 1.0), ("L", 1.3)):
        for i in range(1, 4):
            a = D(8 + 5 * i) * amp * math.sin(th - 0.8 * i)
            key(f"tail_{S}_{i}", f, qw(f"tail_{S}_{i}", X, a) @ qw(f"tail_{S}_{i}", Z, 0.5 * a))
for pb in pose.bones:
    pb.rotation_quaternion = Quaternion((1, 0, 0, 0)); pb.location = (0, 0, 0); pb.scale = (1, 1, 1)
act2 = bpy.data.actions.new("eye_test"); act2.use_fake_user = True; arm.animation_data.action = act2
def blink(S, f0, depth=0.05):
    for f, s in ((f0 - 1, 1.0), (f0 + 1, depth), (f0 + 5, 1.0)):
        key(f"eye_{S}", f, sc=(1, s, 1))
blink("R", 30); blink("L", 32)                       # el izquierdo va 2 fotogramas tarde
blink("R", 75); blink("L", 77)
for f, s in ((97, 1.0), (98, 0.35), (99, 1.0), (101, 0.1), (102, 1.0), (104, 0.5), (105, 1.0), (107, 0.0001 + 0.2), (109, 1.0)):
    key("eye_L", f, sc=(1, s, 1))                    # chisporroteo del ojo izquierdo (derrota): solo el izquierdo
key("eye_R", 0, sc=(1, 1, 1)); key("eye_R", 120, sc=(1, 1, 1)); key("eye_L", 0, sc=(1, 1, 1)); key("eye_L", 120, sc=(1, 1, 1))
for pb in pose.bones:
    pb.rotation_quaternion = Quaternion((1, 0, 0, 0)); pb.location = (0, 0, 0); pb.scale = (1, 1, 1)
arm.animation_data.action = act
scn.frame_set(0)
for pb in pose.bones:   # el .blend se guarda en reposo
    pb.rotation_quaternion = Quaternion((1, 0, 0, 0)); pb.location = (0, 0, 0); pb.scale = (1, 1, 1)
scn.frame_start, scn.frame_end = 0, N

# ======================================================== informe numerico
dg = bpy.context.evaluated_depsgraph_get()
tot = sum(p[3] for p in PARTS); zs = [v.co.z for v in OB["Orox_body"].data.vertices]
print("TRIS", tot, "partes", len(PARTS), "zmin", round(min(zs), 3), "zmax", round(max(zs), 3), "huesos", len(arm_data.bones))
for oname in OBJS: print("TRIS_OBJ", oname, sum(p[3] for p in PARTS if p[1] == oname))
print("SOCKETS", {k: tuple(round(c, 3) for c in v[1]) for k, v in SOCK.items()})
bpy.ops.wm.save_as_mainfile(filepath=SAVE)
print("GUARDADO", SAVE)
