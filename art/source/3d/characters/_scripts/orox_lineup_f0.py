# T-145.4 Fase 0 - lineup de 3 direcciones de Orox (Cuna, Caja, Punta). Blockout facetado.
# Uso: blender.exe -b --python orox_lineup_f0.py -- [--out png] [--save blend] [--quick]
import bpy, bmesh, math, sys
from mathutils import Vector, Matrix

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
def arg(k, d):
    return argv[argv.index(k) + 1] if k in argv else d
OUT = arg("--out", r"./art/source/3d/_previews/T-145.4_orox_lineup.png")
SAVE = arg("--save", r"./art/source/3d/characters/orox_lineup_f0.blend")
SAMPLES = 16 if "--quick" in argv else 64
PLATE = r"./game/tests/captures/T-079b/03_tento_v31d_juego.png"

bpy.ops.wm.read_factory_settings(use_empty=True)
scn = bpy.context.scene

def lin(h):
    h = h.lstrip("#"); c = [int(h[i:i+2], 16) / 255 for i in (0, 2, 4)]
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
KNIT = mat("ms_orox_knit", "#2B2B30", 0.90, 0.25)
RUBBER = mat("ms_orox_rubber", "#1F2023", 0.72, 0.35)
TAPE = mat("ms_orox_tape", "#303036", 0.82, 0.30)
THREAD = mat("ms_orox_thread", "#4A4A50", 0.90, 0.25)
SOOT = mat("dy_soot", "#1C1D21", 0.62, 0.40)
EYE = mat("ms_orox_eye", "#2364FF", 0.5, 0.0, emit=1.3)

COL = bpy.data.collections.new("orox_lineup"); scn.collection.children.link(COL)

def hull(name, pts, m, bevel=0.006, parent=None):
    bm = bmesh.new()
    for p in pts: bm.verts.new(Vector(p))
    bmesh.ops.convex_hull(bm, input=bm.verts[:])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(1.5), verts=bm.verts[:], edges=bm.edges[:])
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = False
    ob = bpy.data.objects.new(name, me); COL.objects.link(ob)
    ob.data.materials.append(m)
    if bevel:
        md = ob.modifiers.new("chamfer", "BEVEL"); md.width = bevel; md.segments = 1
        md.limit_method = "ANGLE"; md.angle_limit = math.radians(25)
    if parent: ob.parent = parent
    return ob

def ring(cx, cy, z, hw, hd, cut):
    # octogono irregular (esquinas cortadas)
    return [(cx - hw + cut, cy - hd, z), (cx + hw - cut, cy - hd, z), (cx + hw, cy - hd + cut, z),
            (cx + hw, cy + hd - cut, z), (cx + hw - cut, cy + hd, z), (cx - hw + cut, cy + hd, z),
            (cx - hw, cy + hd - cut, z), (cx - hw, cy - hd + cut, z)]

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

def build(key, root):
    """Cada direccion es una funcion de puntos. Frente = -Y. Altura total 1,40 m, 2,5 cabezas."""
    P = lambda n, pts, m=CLOTH, b=0.006: hull(f"{key}_{n}", pts, m, b, root)
    if key == "A":   # CUNA: cabeza trapecio invertido, mandibula estrecha, colas largas
        top, bot = 1.40, 0.84
        head = ring(0, 0.0, top, 0.29, 0.22, 0.09)
        head = [(x, y + (0.03 if z < top else 0), z - (0.035 if y > 0.1 else 0)) for x, y, z in head]  # techo cae atras
        jaw = ring(0.0, 0.05, bot, 0.11, 0.11, 0.045)
        mid = ring(0, 0.04, 1.16, 0.22, 0.19, 0.08)
        P("head", head + jaw + mid + [(0, -0.225, 1.33), (0, -0.08, 0.86)], KNIT, 0.011)
        fy = lambda z: -0.215 + 0.0 - (0.0 if z > 1.2 else 0.0) + (1.40 - z) * 0.13 + 0.0  # front plane: se retira hacia abajo
        shoulder = 0.40; hips_w = 0.24
        P("torso", [(-0.20, -0.11, 0.84), (0.20, -0.11, 0.84), (-0.20, 0.11, 0.84), (0.20, 0.11, 0.84),
                    (-0.13, -0.09, 0.50), (0.13, -0.09, 0.50), (-0.13, 0.09, 0.50), (0.13, 0.09, 0.50)])
        P("pelvis", box((0, 0, 0.47), 0.27, 0.19, 0.10))
        for sx in (-1, 1):
            P(f"leg{sx}", seg((sx * 0.07, 0, 0.45), (sx * 0.075, 0, 0.09), 0.14, 0.15, 0.09, 0.11))
            P(f"boot{sx}", seg((sx * 0.075, 0.01, 0.10), (sx * 0.075, -0.09, 0.0), 0.10, 0.12, 0.09, 0.16) + [(sx*0.075+0.045, 0.09, 0.0), (sx*0.075-0.045, 0.09, 0.0)], RUBBER, 0.005)
            dz = -0.02 if sx == 1 else 0
            P(f"upper{sx}", seg((sx * 0.22, 0, 0.82 + dz), (sx * 0.28, -0.02, 0.64 + dz), 0.09, 0.10, 0.07, 0.08))
            P(f"fore{sx}", seg((sx * 0.28, -0.02, 0.64 + dz), (sx * 0.29, -0.08, 0.47 + dz), 0.07, 0.08, 0.06, 0.07), TAPE, 0.004)
            P(f"hand{sx}", seg((sx * 0.29, -0.08, 0.47 + dz), (sx * 0.29, -0.10, 0.37 + dz), 0.065, 0.06, 0.07, 0.04), TAPE, 0.004)
        for i, (L, dx) in enumerate(((0.46, 0.05), (0.34, -0.06))):
            P(f"tail{i}", seg((dx * 0.5, 0.20, 1.04 + i * 0.05), (dx * 4.0, 0.36, 1.04 - L), 0.07, 0.014, 0.03, 0.012), KNIT, 0.003)
        fz = lambda z: -(0.215 - (1.40 - z) * 0.0)
        FRONT_Y = lambda z: -0.22 + (1.40 - z) * 0.286
    elif key == "B":  # CAJA: bloque, hombros cuadrados, vendas gruesas
        head = ring(0, 0, 1.40, 0.265, 0.235, 0.075) + ring(0, 0.015, 0.84, 0.24, 0.215, 0.075) + [(0, -0.252, 1.34), (0, -0.252, 0.90), (0, 0.19, 1.43)]
        P("head", head, KNIT, 0.011)
        P("torso", box((0, 0, 0.67), 0.46, 0.27, 0.34))
        P("pad_L", box((0.255, 0, 0.82 - 0.02), 0.11, 0.20, 0.05), TAPE, 0.005); P("pad_R", box((-0.255, 0, 0.82), 0.11, 0.20, 0.05), TAPE, 0.005)
        P("pelvis", box((0, 0, 0.47), 0.34, 0.24, 0.12))
        for sx in (-1, 1):
            P(f"leg{sx}", seg((sx * 0.09, 0, 0.45), (sx * 0.095, 0, 0.09), 0.17, 0.18, 0.15, 0.16))
            for k in range(3):
                zz = 0.14 + k * 0.07
                P(f"wrap{sx}{k}", box((sx * 0.095, 0, zz), 0.158, 0.168, 0.028, 0.06 * (k - 1)), TAPE, 0.004)
            P(f"boot{sx}", box((sx * 0.095, -0.03, 0.05), 0.15, 0.24, 0.10), RUBBER, 0.005)
            dz = -0.02 if sx == 1 else 0
            P(f"upper{sx}", seg((sx * 0.27, 0, 0.82 + dz), (sx * 0.30, -0.02, 0.62 + dz), 0.13, 0.14, 0.12, 0.13))
            P(f"fore{sx}", seg((sx * 0.30, -0.02, 0.62 + dz), (sx * 0.30, -0.08, 0.44 + dz), 0.12, 0.13, 0.11, 0.12), TAPE, 0.004)
            for k in range(3):
                P(f"fwrap{sx}{k}", box((sx * 0.30, -0.05, 0.57 + dz - k * 0.055), 0.128, 0.138, 0.03, 0.05), THREAD, 0.003)
            P(f"hand{sx}", box((sx * 0.30, -0.10, 0.375 + dz), 0.10, 0.09, 0.10), TAPE, 0.004)
        P("tail0", seg((0.03, 0.235, 1.02), (0.06, 0.28, 0.88), 0.09, 0.016, 0.06, 0.012), KNIT, 0.003)
        P("tail1", seg((-0.04, 0.235, 1.00), (-0.06, 0.27, 0.90), 0.08, 0.016, 0.05, 0.012), KNIT, 0.003)
        FRONT_Y = lambda z: -0.235
    else:  # C PUNTA: capucha con pico trasero bajo, encorvado, miembros finos
        lean = 0.16
        top = ring(0.0, -lean * 0.6, 1.37, 0.245, 0.20, 0.08)
        bot = ring(0.0, -lean, 0.80, 0.20, 0.19, 0.06)
        head = top + bot + [(0, 0.42, 0.97), (0, 0.15, 1.25), (0, 0.10, 0.88), (0, -0.305, 1.30), (0, -0.365, 0.86)]
        P("head", head, KNIT, 0.011)
        P("torso", [(-0.19, -0.19, 0.84), (0.19, -0.19, 0.84), (-0.19, 0.02, 0.86), (0.19, 0.02, 0.86),
                    (-0.12, -0.04, 0.50), (0.12, -0.04, 0.50), (-0.12, 0.12, 0.50), (0.12, 0.12, 0.50)])
        P("pelvis", box((0, 0.02, 0.47), 0.25, 0.19, 0.10))
        for sx in (-1, 1):
            P(f"thigh{sx}", seg((sx * 0.07, 0.02, 0.45), (sx * 0.08, -0.05, 0.25), 0.10, 0.11, 0.07, 0.08))
            P(f"shin{sx}", seg((sx * 0.08, -0.05, 0.25), (sx * 0.08, 0.02, 0.07), 0.07, 0.08, 0.06, 0.07), TAPE, 0.004)
            P(f"boot{sx}", seg((sx * 0.08, 0.04, 0.09), (sx * 0.08, -0.10, 0.0), 0.075, 0.09, 0.07, 0.14) + [(sx*0.08+0.04, 0.10, 0.0), (sx*0.08-0.04, 0.10, 0.0)], RUBBER, 0.005)
            dz = -0.02 if sx == 1 else 0
            P(f"upper{sx}", seg((sx * 0.20, -0.09, 0.82 + dz), (sx * 0.23, -0.16, 0.62 + dz), 0.065, 0.075, 0.05, 0.06))
            P(f"fore{sx}", seg((sx * 0.23, -0.16, 0.62 + dz), (sx * 0.23, -0.27, 0.46 + dz), 0.05, 0.06, 0.045, 0.05), TAPE, 0.004)
            P(f"hand{sx}", seg((sx * 0.23, -0.27, 0.46 + dz), (sx * 0.23, -0.30, 0.37 + dz), 0.055, 0.045, 0.06, 0.03), TAPE, 0.004)
        for i, (L, dx) in enumerate(((0.30, 0.05), (0.20, -0.05))):
            P(f"tail{i}", seg((dx * 0.5, 0.27, 1.02 + i * 0.04), (dx * 1.5, 0.44, 1.02 - L), 0.05, 0.014, 0.02, 0.012), KNIT, 0.003)
        FRONT_Y = lambda z: -0.20 - lean * 0.6 - (z - 1.37) * 0 + (1.37 - z) * 0.0 - (0.0)
        FRONT_Y = lambda z: -0.30 - 0.06 * (1.37 - z) / 0.57
        # corrige: techo -0.2-0.072 = -0.272 arriba, -0.20-0.12 = -0.32 abajo -> cara retrocede hacia arriba
    # comun: capucha - rendija, ceja, ojos, braga, cinturon, puerto
    zc = 0.84 + 0.56 * 0.55
    fy = FRONT_Y(zc)
    P("slit", [(x, y, z) for x in (-0.15, 0.15) for y in (fy - 0.006, fy + 0.012) for z in (zc - 0.0375, zc + 0.0375)], RUBBER, 0.002)
    P("brow", [(x, y, z) for x in (-0.16, 0.16) for y in (fy - 0.014, fy + 0.02) for z in (zc + 0.037, zc + 0.052)], KNIT, 0.003)
    for sx in (-1, 1):
        cx = sx * 0.0725; yy = fy - 0.004
        pts = [(cx - 0.0425, yy, zc - 0.002 + (0.006 if sx else 0)), (cx - 0.02, yy, zc + 0.0225), (cx + 0.02, yy, zc + 0.0225),
               (cx + 0.0425, yy, zc + 0.002), (cx + 0.02, yy, zc - 0.0225), (cx - 0.02, yy, zc - 0.0225)]
        # rabillo exterior hacia arriba 6 grados
        ex = cx + sx * 0.0425
        pts = [(x, y, z + (0.0045 if (x - cx) * sx > 0.03 else 0.0)) for x, y, z in pts]
        pts = pts + [(x, y - 0.003, z) for x, y, z in pts]
        e = hull(f"{key}_eye{sx}", pts, EYE, 0, root)
    # cinturon + hebilla, braga de 3 vueltas, puerto espalda
    bd = {"A": 0.20, "B": 0.25, "C": 0.20}[key]
    P("belt", box((0, 0.0 if key != "C" else 0.03, 0.50), 0.285 if key == "A" else (0.36 if key == "B" else 0.265), bd, 0.035), TAPE, 0.004)
    P("buckle", box((0, -bd / 2 - 0.006 + (0.03 if key == "C" else 0), 0.50), 0.05, 0.012, 0.04), SOOT, 0.003)
    for k in range(3):
        wz = 0.845 + k * 0.022
        P(f"neck{k}", box((0, 0.0 if key != "C" else -0.12, wz), {"A": 0.20, "B": 0.26, "C": 0.20}[key] - 0.02 * k, {"A": 0.18, "B": 0.24, "C": 0.20}[key], 0.024, 0.07 * (k - 1)), KNIT, 0.003)
    by = {"A": 0.115, "B": 0.14, "C": 0.125}[key]
    P("port_back", box((0, by + 0.002, 0.70), 0.16, 0.006, 0.20), SOOT, 0.003)
    for sx in (-1, 1):
        for sz in (0.62, 0.78):
            P(f"rivet{sx}{sz}", box((sx * 0.06, by + 0.007, sz), 0.012, 0.006, 0.012), THREAD, 0.0015)
    # solapa diagonal del pecho
    fb = {"A": -0.115, "B": -0.14, "C": -0.20}[key]
    P("lapel", [(-0.15, fb, 0.80), (-0.09, fb, 0.80), (0.11, fb, 0.52), (0.05, fb, 0.52), (-0.15, fb - 0.014, 0.80), (-0.09, fb - 0.014, 0.80), (0.11, fb - 0.014, 0.52), (0.05, fb - 0.014, 0.52)], THREAD, 0.002)


# ---- plantilla: set, luces, camara ----
GAP = 2.4
layout = {"A": -3.9, "B": -0.9, "C": 2.1}
roots = {}
for key, cx in layout.items():
    for view, dx, rz in (("q34", -0.8, math.radians(-42)), ("side", 0.0, math.radians(-90)), ("back", 0.8, math.radians(200))):
        r = bpy.data.objects.new(f"Orox_{key}_{view}", None); COL.objects.link(r)
        r.location = (cx + dx, 0, 0); r.rotation_euler[2] = rz
        roots[(key, view)] = r
# construir una vez por vista (cada root su malla)
for (key, view), r in roots.items():
    build(key, r)
    # renombrar para evitar colisiones: Blender sufija .001 solo
# esfera y capsula de referencia a la misma escala (cabeza y cuerpo)
ref_m = CLOTH
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.28, location=(4.7, 0, 1.12), segments=32, ring_count=16)
sph = bpy.context.active_object; sph.name = "ref_sphere"; sph.data.materials.append(ref_m)
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.25, location=(5.4, 0, 0.25), segments=24, ring_count=12)  # base para capsula
caps_b = bpy.context.active_object
bpy.data.objects.remove(caps_b)
bpy.ops.mesh.primitive_cylinder_add(radius=0.25, depth=0.9, location=(5.4, 0, 0.7), vertices=32)
cyl = bpy.context.active_object; cyl.name = "ref_capsule"; cyl.data.materials.append(ref_m)
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.25, location=(5.4, 0, 1.15), segments=32, ring_count=16); t = bpy.context.active_object
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.25, location=(5.4, 0, 0.25), segments=32, ring_count=16); b = bpy.context.active_object
for o in (cyl, t, b, sph):
    o.data.materials.clear(); o.data.materials.append(ref_m)
    for p in o.data.polygons: p.use_smooth = True
    COL.objects.link(o) if o.name not in COL.objects else None
    for c in list(o.users_collection):
        if c != COL: c.objects.unlink(o)
t.name = "ref_capsule_top"; b.name = "ref_capsule_bot"

# suelo (baldosa tapada ms_tile_base) y fondo con la captura de la sala
TILE = mat("ms_tile_base", "#B8AE9C", 0.88, 0.2)
bpy.ops.mesh.primitive_plane_add(size=1, location=(0.3, 0.0, 0)); floor = bpy.context.active_object
floor.name = "floor_tile"; floor.scale = (14, 9, 1); floor.data.materials.append(TILE)
bpy.ops.mesh.primitive_plane_add(size=1, location=(0.3, 3.8, 1.45)); wall = bpy.context.active_object
wall.name = "wall_plate"; wall.rotation_euler = (math.pi / 2, 0, 0); wall.scale = (13, 7.3, 1)
wm = bpy.data.materials.new("plate"); wm.use_nodes = True; nt = wm.node_tree
for n in list(nt.nodes): nt.nodes.remove(n)
img = bpy.data.images.load(PLATE); tex = nt.nodes.new("ShaderNodeTexImage"); tex.image = img
em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Strength"].default_value = 2.6
out = nt.nodes.new("ShaderNodeOutputMaterial")
uvm = nt.nodes.new("ShaderNodeMapping"); uvc = nt.nodes.new("ShaderNodeTexCoord")
nt.links.new(uvc.outputs["UV"], uvm.inputs["Vector"]); nt.links.new(uvm.outputs["Vector"], tex.inputs["Vector"])
nt.links.new(tex.outputs["Color"], em.inputs["Color"]); nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
wall.data.materials.append(wm)

# etiquetas
def label(txt, x, y=-1.6, size=0.17):
    c = bpy.data.curves.new("t_" + txt, "FONT"); c.body = txt; c.size = size; c.align_x = "CENTER"
    o = bpy.data.objects.new("label_" + txt, c); scn.collection.objects.link(o)
    o.location = (x, -0.6, 0.002); o.rotation_euler = (0, 0, 0)
    lm = bpy.data.materials.new("lbl"); lm.use_nodes = True
    nn = lm.node_tree.nodes; nn["Principled BSDF"].inputs["Base Color"].default_value = (0.02, 0.02, 0.02, 1)
    c.materials.append(lm); return o
labels = [label("A · CUÑA", layout["A"]), label("B · CAJA", layout["B"]), label("C · PUNTA", layout["C"]),
          label("ESFERA", 4.7), label("CÁPSULA", 5.4)]
for o in labels:
    o.rotation_euler = (math.radians(0), 0, 0)

# luces: llave lateral calida (cine) + contraluz frio azulado + relleno minimo
def area(name, loc, rot, energy, col, size):
    l = bpy.data.lights.new(name, "AREA"); l.energy = energy; l.color = col; l.size = size
    o = bpy.data.objects.new(name, l); scn.collection.objects.link(o); o.location = loc; o.rotation_euler = rot; return o
area("key_side", (-7, -4, 4.2), (math.radians(62), 0, math.radians(-55)), 2600, (1.0, 0.72, 0.45), 4)
area("rim_cool", (6, 4.2, 3.0), (math.radians(-118), 0, math.radians(-30)), 1200, (0.45, 0.75, 1.0), 3)
area("fill", (0, -9, 1.5), (math.radians(90), 0, 0), 120, (1.0, 0.85, 0.7), 8)
scn.world = bpy.data.worlds.new("w"); scn.world.use_nodes = True
scn.world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.01, 0.01, 0.012, 1)
scn.world.node_tree.nodes["Background"].inputs["Strength"].default_value = 1.0

cam = bpy.data.cameras.new("cam"); cam.type = "ORTHO"; cam.ortho_scale = 11.4
co = bpy.data.objects.new("cam", cam); scn.collection.objects.link(co); scn.camera = co
co.location = (0.3, -10.88, 6.07); co.rotation_euler = (math.radians(65), 0, 0)
scn.render.resolution_x = 2400; scn.render.resolution_y = 740; scn.render.resolution_percentage = 100
scn.render.engine = "CYCLES"; scn.cycles.samples = SAMPLES; scn.cycles.use_denoising = True
scn.cycles.device = "CPU"
try: scn.view_settings.view_transform = "AgX"
except TypeError: pass

# ---- render 1: color ----
bpy.ops.wm.save_as_mainfile(filepath=SAVE)
col_path = OUT.replace(".png", "_col_tmp.png")
scn.render.filepath = col_path; scn.render.image_settings.file_format = "PNG"
bpy.ops.render.render(write_still=True)

# ---- render 2: siluetas (fondo blanco, todo negro) ----
for o in (floor, wall) + tuple(labels): o.hide_render = True
mo = bpy.data.materials.new("sil"); mo.use_nodes = True
nn = mo.node_tree.nodes; nn.clear(); e = nn.new("ShaderNodeEmission"); e.inputs["Color"].default_value = (0, 0, 0, 1)
oo = nn.new("ShaderNodeOutputMaterial"); mo.node_tree.links.new(e.outputs[0], oo.inputs[0])
scn.view_layers[0].material_override = mo
scn.world.node_tree.nodes["Background"].inputs["Color"].default_value = (1, 1, 1, 1)
scn.world.node_tree.nodes["Background"].inputs["Strength"].default_value = 1.0
scn.view_settings.view_transform = "Standard"
scn.cycles.samples = 24; scn.cycles.use_denoising = False
for l in [o for o in scn.objects if o.type == "LIGHT"]: l.hide_render = True
sil_path = OUT.replace(".png", "_sil_tmp.png")
scn.render.filepath = sil_path
bpy.ops.render.render(write_still=True)

# ---- composicion: color + tira de siluetas a 200 px de alto ----
import numpy as np
def load(p):
    im = bpy.data.images.load(p); w, h = im.size
    a = np.array(im.pixels[:], dtype=np.float32).reshape(h, w, 4); return a
c = load(col_path); s = load(sil_path)
H, W = c.shape[:2]
pxm = W / cam.ortho_scale                         # px por metro
fig_px = 1.4 * pxm                                # alto de una figura en la imagen color
k = 200.0 / fig_px                                # escala para que Orox mida 200 px
sh, sw = int(H * k), int(W * k)
# reescalado por promediado de bloques (numpy) a ~k
def resize(a, nh, nw):
    ys = (np.arange(nh) / k).astype(int).clip(0, a.shape[0] - 1); xs = (np.arange(nw) / k).astype(int).clip(0, a.shape[1] - 1)
    # supersample 3x3
    acc = 0
    for oy in (0.0, 0.33, 0.66):
        for ox in (0.0, 0.33, 0.66):
            yy = ((np.arange(nh) + oy) / k).astype(int).clip(0, a.shape[0] - 1); xx = ((np.arange(nw) + ox) / k).astype(int).clip(0, a.shape[1] - 1)
            acc = acc + a[yy][:, xx]
    return acc / 9
small = resize(s, sh, sw)
# umbral suave -> silueta limpia
panel_h = 260
panel = np.ones((panel_h, W, 4), dtype=np.float32)
x0 = (W - sw) // 2
# la banda de figuras en la imagen: base del suelo; recortamos el alto util centrado en las figuras
dark = (small[..., 0] < 0.5).any(axis=1)
rows = np.where(dark)[0]; r0, r1 = rows.min(), rows.max()
band = small[max(0, r0 - 12):r1 + 12]
panel[(panel_h - band.shape[0]) // 2:(panel_h - band.shape[0]) // 2 + band.shape[0], x0:x0 + sw] = band
panel[..., 3] = 1
final = np.concatenate([panel, c], axis=0)  # origen abajo: panel debajo
im = bpy.data.images.new("final", W, H + panel_h)
im.pixels = final.flatten()
im.filepath_raw = OUT; im.file_format = "PNG"; im.save()
import os
os.remove(col_path); os.remove(sil_path)
print("OK", OUT, W, H + panel_h, "px/m", pxm, "k", k)
# estadisticas
for key in "ABC":
    n = sum(len(o.data.polygons) for o in bpy.data.objects if o.type == "MESH" and o.name.startswith(key + "_"))
print("done")
