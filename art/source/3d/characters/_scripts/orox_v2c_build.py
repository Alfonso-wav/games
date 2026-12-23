# T-145.4c (retoques de Carla sobre T-145.4b: chaflan de mandibula, costura frontal, base y dientes del pico, tic del ojo izquierdo).
# T-145.4b Fase 2 - Orox v2 (revision de Carla sobre fase 1): pico bajo y aserrado, cabeza con mandibula y techo a 10 grados,
# albedo frio neutro, ojos con nucleo #2364FF y borde #0B2A7A, aristas de capa en la espalda. Misma jerarquia, huesos y 7 sockets que orox_block.
# Uso: blender.exe -b --python orox_v2_build.py -- [--save art/source/3d/characters/orox_v2.blend]
# Frente = -Y, izquierda del personaje = +X (convencion Blender), 1 u = 1 m, altura 1,40 m.
# Construye de cero (proceso propio: no toca el Blender abierto, L-077). No exporta: eso va en orox_block_export.py.
import bpy, bmesh, math, sys
import numpy as np
from mathutils import Vector, Matrix, Quaternion
from mathutils.bvhtree import BVHTree

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
def arg(k, d):
    return argv[argv.index(k) + 1] if k in argv else d
SAVE = arg("--save", r"./art/source/3d/characters/orox_v2.blend")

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
    b.inputs["Base Color"].default_value = lin(hexcol) if not emit else [0, 0, 0, 1]   # ojos: solo emision, sin sombreado (brief 4)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Specular IOR Level"].default_value = spec
    if emit:
        b.inputs["Emission Color"].default_value = lin(hexcol)
        b.inputs["Emission Strength"].default_value = emit
    MATS[name] = m; return m

CLOTH = mat("ms_orox_cloth", "#2A2B2E", 0.88, 0.30)
CLOTH_OLD = mat("ms_orox_cloth_old", "#323335", 0.92, 0.25)
KNIT = mat("ms_orox_knit", "#2E2F32", 0.90, 0.25)
RUBBER = mat("ms_orox_rubber", "#222325", 0.72, 0.35)
TAPE = mat("ms_orox_tape", "#333436", 0.82, 0.30)
THREAD = mat("ms_orox_thread", "#4A4B4D", 0.90, 0.25)
SOOT = mat("dy_soot", "#1E1F21", 0.62, 0.40)
# Ojos: un material por ojo (L-056: el izquierdo falla; el shader puede animarlos por separado) + el pixel quemado del izquierdo
EYE_EMIT = 2.2
EYE_R = mat("ms_orox_eye_R", "#2364FF", 0.5, 0.0, emit=EYE_EMIT)
EYE_L = mat("ms_orox_eye_L", "#2364FF", 0.5, 0.0, emit=EYE_EMIT)
EDGE_R = mat("ms_orox_eye_edge_R", "#0B2A7A", 0.5, 0.0, emit=EYE_EMIT)
EDGE_L = mat("ms_orox_eye_edge_L", "#0B2A7A", 0.5, 0.0, emit=EYE_EMIT)
# AgX no llega a #2364FF (T-145.4b, medido en Cycles): con emision 2,2 y color #2364FF el nucleo sale #B8D0F4 (lavado); lo mas cercano es color de escena (0,02; 0; 1,05) -> #2F59D3.
# El glb conserva el token y la fuerza del brief; estos valores (a fuerza 1) quedan como propiedad del material para que lookdev compense en Godot.
for _m, _rgb in ((EYE_L, (0.02, 0.0, 1.05)), (EYE_R, (0.02, 0.0, 1.05)), (EDGE_L, (0.012, 0.002, 0.19)), (EDGE_R, (0.012, 0.002, 0.19))):
    _m["agx_scene_rgb_at_strength_1"] = list(_rgb)
EYE_DEAD = mat("ms_orox_eye_L_dead", "#0B2A7A", 0.5, 0.0, emit=0.55)

# ---------------------------------------------------------------- geometria
OBJS = {"Orox_body": bmesh.new(), "Orox_eye_L": bmesh.new(), "Orox_eye_R": bmesh.new()}
MATSLOT = {k: {} for k in OBJS}      # nombre material -> indice
GROUPS = {k: {} for k in OBJS}       # hueso -> [indices de vertice]
PARTS = []                           # registro (nombre, objeto, hueso, tris)
PBND = {}                            # nombre -> (min, max) de la parte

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
    if bm.verts: PBND[name] = (tuple(min(v.co[i] for v in bm.verts) for i in range(3)), tuple(max(v.co[i] for v in bm.verts) for i in range(3)))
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

# ---- tablas de la cabeza (bloque facetado; 0,56 m de alto, 0,50 de ancho, 0,455 de fondo; mandibula en angulo, frente que retrocede 5 grados) ----
HZ = [0.84, 0.91, 0.98, 1.12, 1.40]
H_FRONT = [-0.235, -0.270, -0.305, -0.300, -0.275]
H_BACK = [0.055, 0.0775, 0.100, 0.125, 0.100]
# T-145.4c: chaflan de mandibula en las dos esquinas inferiores frontales: 0,07 m de alto (z 0,84-0,91), 0,035 de entrada por lado = 26,6 grados sobre la vertical
H_HW = [0.200, 0.235, 0.235, 0.245, 0.210]
H_CUT = [0.070, 0.0775, 0.085, 0.080, 0.070]
H_SEAM = [-0.03, -0.045, -0.06, -0.09, -0.17]     # costura lateral de la capucha: arista diagonal (arriba delante, abajo detras)
ROOF = math.radians(10)
RIDGE = 0.042          # arista central de la cara (T-145.4c, antes 0,030): ~15 grados por plano, ~30 de pliegue (brief 8-12, Carla >= 8)
RIDGE_B = 0.022        # arista central de la nuca
def lerp_tab(z, zs, vs): return float(np.interp(z, zs, vs))
def head_front(z): return lerp_tab(z, HZ, H_FRONT)
def head_back(z): return lerp_tab(z, HZ, H_BACK)
def hring(z, slope=False, roll=0.0):
    fr, bk, hw, ct, yr = (lerp_tab(z, HZ, t) for t in (H_FRONT, H_BACK, H_HW, H_CUT, H_SEAM))
    pts = octo(0.0, fr, bk, z, hw, ct)
    pts += [(0.0, fr - RIDGE, z), (0.0, bk + RIDGE_B, z), (hw + 0.014, yr, z), (-hw - 0.014, yr, z)]
    if slope:   # techo plano inclinado 10 grados hacia atras + cumbrera central (dos aguas, ~6 grados)
        zr = lambda y: z - (y - fr) * math.tan(ROOF)
        pts = [(x, y, zr(y)) for x, y, zz in pts] + [(0.0, fr + 0.08, zr(fr + 0.08) + 0.022), (0.0, bk - 0.06, zr(bk - 0.06) + 0.022)]
    return [(x, y, zz + roll * (x - 0.235)) for x, y, zz in pts]

# ---- tronco inclinado ~18 grados (silueta C): centro c(z) ----
def tc(z): return 0.055 - 0.32 * (z - 0.50)
def thw(z): return 0.14 + 0.206 * (z - 0.50)
def tring(z, hw=None, dep=0.24, cut=0.04, dy=0.0):
    hw = thw(z) if hw is None else hw
    return octo(0.0, tc(z) - dep / 2 + dy, tc(z) + dep / 2 + dy, z, hw, cut)

# ======================================================== CABEZA (hueso head)
zc = 0.84 + 0.56 * 0.55                      # centro de la rendija
fy = head_front(zc)
def fplane(x, z):      # superficie frontal de la cara (dos planos que se juntan en x = 0)
    return head_front(z) - RIDGE * max(0.0, 1.0 - abs(x) / 0.17)
P("head", hring(0.84) + hring(0.91) + hring(0.98) + hring(1.12) + hring(1.40, slope=True, roll=0.04), KNIT, "head", 0.011)
# rendija (dura, mas oscura), ceja que vuela 0,025 (borde superior) y pomulo: siguen los dos planos de la cara
def band(z0, z1, off0, off1, xs=(-0.15, 0.0, 0.15)):
    return [(x, fplane(x, z) + o, z) for x in xs for z, o in ((z0, off0), (z1, off1))]
P("slit", band(zc - 0.0375, zc + 0.0375, -0.003, -0.003) + band(zc - 0.0375, zc + 0.0375, 0.004, 0.004), RUBBER, "head", 0.002)
P("brow", band(zc + 0.0375, zc + 0.0375, -0.026, 0.004, (-0.17, 0.0, 0.17)) + band(zc + 0.0375, zc + 0.065, -0.026, -0.010, (-0.17, 0.0, 0.17)), KNIT, "head", 0.003)
P("cheek", band(zc - 0.0375, zc - 0.056, -0.008, -0.004) + band(zc - 0.0375, zc - 0.056, 0.004, 0.004), KNIT, "head", 0.002)
zw = lambda x: 0.93 + 0.30 * x
P("face_wrap", [(x, fplane(x, zw(x) + dz) + o, zw(x) + dz) for x in (-0.17, 0.0, 0.17) for dz in (-0.032, 0.032) for o in (-0.011, 0.003)], KNIT, "head", 0.003)
# venda diagonal en la nuca (35 grados): rompe la losa negra de espaldas
zh = lambda x: 1.06 + 0.70 * x
P("hood_band", [(x, head_back(zh(x) + dz) + RIDGE_B * (1.0 - abs(x) / 0.17) + o, zh(x) + dz) for x in (-0.16, 0.0, 0.16) for dz in (-0.028, 0.028) for o in (-0.004, 0.012)], TAPE, "head", 0.003)
# PICO v3 (T-145.4c): base de 0,09 -> 0,07 m de alto (>= 0,05 de Carla), tres tiras rotas de 0,065 m en la raiz y dientes que cuelgan de la cara inferior:
# de perfil el borde de abajo se lee aserrado. Mismo largo (punta del diente central en yb + 0,228).
yb = head_back(0.93)
P("beak", [(sx * 0.105, yb - 0.02, z) for sx in (-1, 1) for z in (0.975, 0.885)] + [(sx * 0.095, yb + 0.11, z) for sx in (-1, 1) for z in (0.968, 0.898)], KNIT, "head", 0.004)
BEAK_TIPS = {}
BEAK_TEETH = 0
for k, (xc, w, ln, dz) in enumerate(((-0.068, 0.040, 0.105, 0.000), (0.0, 0.046, 0.128, -0.006), (0.066, 0.038, 0.085, 0.010))):
    y0, y1 = yb + 0.10, yb + 0.10 + ln
    zt0, zb0 = 0.960, 0.895                 # alto de la tira en la raiz: 0,065
    zt1, zb1 = 0.934 + dz, 0.910 + dz       # y en la punta: 0,024
    P(f"beak_strip{k}", [(xc - w / 2, y0, zt0), (xc + w / 2, y0, zt0), (xc - w / 2, y0, zb0), (xc + w / 2, y0, zb0),
                         (xc - w * 0.12, y1, zt1), (xc + w * 0.12, y1, zt1), (xc - w * 0.12, y1 - 0.01, zb1), (xc + w * 0.12, y1 - 0.01, zb1)], KNIT, "head", 0.002)
    BEAK_TIPS[k] = y1
    # dientes: cuñas que cuelgan del borde inferior, inclinadas hacia la punta (de perfil rompen la linea del borde)
    for j, (fa, fb, drop) in enumerate(((0.10, 0.34, 0.034), (0.46, 0.70, 0.030))):
        ya, yc = y0 + (y1 - y0) * fa, y0 + (y1 - y0) * fb
        zl = lambda y: zb0 + (zb1 - zb0) * (y - y0) / (y1 - y0)
        wk = w * (0.80 - 0.15 * ((ya - y0) / (y1 - y0)))
        P(f"beak_tooth{k}{j}", [(xc - wk / 2, ya, zl(ya) + 0.006), (xc + wk / 2, ya, zl(ya) + 0.006), (xc - wk / 2, yc, zl(yc) + 0.006), (xc + wk / 2, yc, zl(yc) + 0.006),
                                (xc - wk * 0.10, yc + 0.012, zl(yc) - drop), (xc + wk * 0.10, yc + 0.012, zl(yc) - drop)], KNIT, "head", 0.0015)
        BEAK_TEETH += 1
P("beak_band", box((0.0, yb + 0.012, 0.93), 0.250, 0.030, 0.120, 0.0), TAPE, "head", 0.003)    # vuelta de cinta que ata el pico

# ======================================================== CUELLO: braga de 3 vueltas planas (hueso neck)
for k, (z, hw) in enumerate(((0.835, 0.178), (0.857, 0.162), (0.879, 0.146))):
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

# ---- aristas de capa de la espalda (T-145.4b): dos solapas de distinto largo a cada lado del panel del socket + dos tirantes que lo enmarcan ----
def backpt(x, z, off):
    hw = thw(z); cut = 0.04 + 0.02 * max(0.0, (z - 0.66) / 0.18)
    return (x, tc(z) + 0.12 - max(0.0, abs(x) - (hw - cut)) + off, z)
def flat(pts_xz, off0=-0.003, off1=0.016):
    return [backpt(x, z, o) for x, z in pts_xz for o in (off0, off1)]
P("flap_L", flat([(0.125, 0.835), (0.205, 0.835), (0.118, 0.610), (0.190, 0.565)]), CLOTH, "chest", 0.004)
P("flap_R", flat([(-0.125, 0.835), (-0.205, 0.835), (-0.118, 0.585), (-0.190, 0.640)]), CLOTH, "chest", 0.004)
P("strap_L", flat([(0.0875, 0.855), (0.1125, 0.855), (0.0825, 0.525), (0.1075, 0.525)], -0.003, 0.013), TAPE, "chest", 0.0025)
P("strap_R", flat([(-0.0875, 0.855), (-0.1125, 0.855), (-0.0825, 0.525), (-0.1075, 0.525)], -0.003, 0.013), TAPE, "chest", 0.0025)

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
    # codo: pliegue en V (cuna) hacia atras y costura de manga con arista en la parte exterior del brazo
    ex, ey_, ez = el
    P(f"elbow_fold_{S}", [(ex + dx, ey_ + 0.056, ez) for dx in (-0.048, 0.048)] + [(ex + dx, ey_ + 0.040, ez + dz) for dx in (-0.048, 0.048) for dz in (-0.045, 0.045)], CLOTH, f"upper_arm_{S}", 0.003)
    P(f"sleeve_seam_{S}", seg(Vector(sh) + Vector((sx * 0.052, 0.03, -0.01)), Vector(el) + Vector((sx * 0.050, 0.03, 0.03)), 0.034, 0.014, 0.030, 0.014), THREAD, f"upper_arm_{S}", 0.002)
# desgarro cosido en el hombro izquierdo: 4 puntadas de hilo gris
for k in range(4):
    P(f"stitch{k}", box((0.205 - 0.0, -0.045 + 0.022 * (k - 1.5), 0.846 + dzL + 0.0), 0.03, 0.007, 0.006, 0.45 if k % 2 else -0.45), THREAD, "chest", 0.0)

# ======================================================== OJOS (objetos aparte: material y hueso propios por ojo)
ey = fplane(0.0725, zc) - 0.0055
for sx, S, M, ME in ((1, "L", EYE_L, EDGE_L), (-1, "R", EYE_R, EDGE_R)):
    cx = sx * 0.0725
    base = [(cx - 0.0425, zc - 0.002), (cx - 0.025, zc + 0.0215), (cx, zc + 0.0225), (cx + 0.025, zc + 0.0190), (cx + 0.0425, zc + 0.002), (cx + 0.025, zc - 0.0185), (cx, zc - 0.0225), (cx - 0.025, zc - 0.0215)]
    base = [(x, z + (0.0045 if (x - cx) * sx > 0.03 else 0.0)) for x, z in base]   # rabillo exterior 6 grados arriba
    def almond(pts2, dy, k=1.0):
        mx = sum(p[0] for p in pts2) / len(pts2); mz = sum(p[1] for p in pts2) / len(pts2)
        q = [(mx + (x - mx) * k, mz + (z - mz) * k) for x, z in pts2]
        q = [(x, fplane(x, zc) - 0.0055 + dy, z) for x, z in q]
        return q + [(x, y - 0.003, z) for x, y, z in q]
    P(f"eye_edge_{S}", almond(base, 0.0), ME, f"eye_{S}", 0.0, obj=f"Orox_eye_{S}")           # borde azul saturado #0B2A7A
    P(f"eye_{S}", almond(base, -0.0012, 0.70), M, f"eye_{S}", 0.0, obj=f"Orox_eye_{S}")      # nucleo #2364FF (no blanco)
# pixel quemado del ojo izquierdo: placa diminuta que brilla menos (en el tercio exterior inferior)
dx0 = 0.0725 + 0.012
P("eye_L_dead", [(dx0 + a, fplane(dx0, zc) - 0.0107, zc - 0.009 + b) for a, b in ((-0.006, 0), (0.006, 0), (0.0, 0.006), (0.0, -0.006), (-0.004, 0.004), (0.004, -0.004))], EYE_DEAD, "eye_L", 0.0, obj="Orox_eye_L")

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
tail("R", (-0.165, 0.080, 0.955), [(-0.050, 0.030, -0.070), (-0.045, 0.015, -0.115), (-0.010, 0.000, -0.120)], [0.085, 0.115, 0.085], 0.105, 0.055)
tail("L", (0.165, 0.080, 0.955), [(0.060, 0.025, -0.060), (0.035, 0.010, -0.075), (0.012, 0.005, -0.075)], [0.085, 0.075, 0.060], 0.090, 0.048)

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

# TIC del ojo IZQUIERDO (D-019, brief O11; T-145.4c): shape key "eye_tic" (0 = reposo, 1 = mitad de superficie emisiva: el ojo pierde la mitad de su luz)
# + propiedad personalizada eye_tic (0..1) en Orox_eye_L que gobierna por driver la emision de ms_orox_eye_L / ms_orox_eye_edge_L (2,2 -> 1,1 a eye_tic = 1).
# Nunca se apaga del todo (A2.4): el minimo es 0,5. En reposo (eye_tic = 0) los dos ojos son identicos. El ojo derecho NO tiene tic.
obL = OB["Orox_eye_L"]; meL = obL.data
kt = obL.shape_key_add(name="eye_tic"); kt.value = 0.0
zmid = zc
for i, v in enumerate(meL.vertices):
    kt.data[i].co = Vector((v.co.x, v.co.y, zmid + (v.co.z - zmid) * 0.5))
obL["eye_tic"] = 0.0
obL.id_properties_ui("eye_tic").update(min=0.0, max=1.0, description="Tic del ojo izquierdo: 0 reposo, 1 = mitad de emision (D-019). Nunca llega a 0 de luz.")
for mm in (EYE_L, EDGE_L):
    sock_ = next(n for n in mm.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Emission Strength"]
    fc = sock_.driver_add("default_value"); dr_ = fc.driver; dr_.type = "SCRIPTED"; dr_.expression = f"{EYE_EMIT} * (1 - 0.5 * tic)"
    vv = dr_.variables.new(); vv.name = "tic"; vv.type = "SINGLE_PROP"; vv.targets[0].id = obL; vv.targets[0].data_path = '["eye_tic"]'
    mm["tic_emission_rest"] = EYE_EMIT; mm["tic_emission_min_factor"] = 0.5

# empties _viz (T-153): cuelgan del Armature con Copy Transforms al hueso socket, en la coleccion orox_viz (fuera del glb)
viz = bpy.data.collections.new("orox_viz"); scn.collection.children.link(viz)
for nm in SOCK:
    e = bpy.data.objects.new(nm + "_viz", None); e.empty_display_type = "ARROWS"; e.empty_display_size = 0.05; e.hide_viewport = True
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
for k in ("head","beak","beak_strip0","beak_strip1","beak_strip2","beak_tooth00","beak_tooth10","beak_tooth21","hood_band"): print("BND", k, tuple(round(c, 3) for c in PBND[k][0]), tuple(round(c, 3) for c in PBND[k][1]))
print("SOCKETS", {k: tuple(round(c, 3) for c in v[1]) for k, v in SOCK.items()})
bpy.ops.wm.save_as_mainfile(filepath=SAVE)
print("GUARDADO", SAVE)
