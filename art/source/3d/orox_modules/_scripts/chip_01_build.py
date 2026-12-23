# T-273.1 chip_01 (Paco). blender -b --python chip_01_build.py
# Cuerpo y cover en +Y (0..15 mm), conector hacia -Y (0..-10 mm). Origen: centro de la cara de contacto.
import bpy, bmesh, math, os, random
import numpy as np
from mathutils import Vector
ROOT = r"./art/source/3d/orox_modules"
TEX = ROOT + "/textures"
mm = 0.001
random.seed(417); np.random.seed(417)
bpy.ops.wm.read_factory_settings(use_empty=True)

# ---------- atlas (px, 6.4 px/mm, 512^2). v/py crece hacia arriba (bottom-up de Blender)
PX = 6.4
def body_px(x, z): return ((x + 30) * PX, 256 + (z + 20) * PX)
ISL = {  # nombre: (centro mm de la pieza, centro px de la isla)
    "scr1": ((22, -13.5), (40, 40)), "scr2": ((10, 13), (90, 40)),
    "lens": ((10.5, -12), (140, 40)), "tape": ((24.5, 14), (230, 60)),
    "cap": ((-20, 5), (340, 60)), "ic": ((-20, -8), (340, 140)),
}
CONN = {"y": (450, 125), "z": (450, 225), "x": (470, 300)}  # islas del conector (v2: sin solape)
SIDE = (388, 345); SPX = 2.0  # isla de caras laterales: proyeccion de caja, 2 px/mm

def uv_apply(bm, faces, fn):
    uvl = bm.loops.layers.uv.verify()
    for f in faces:
        for l in f.loops:
            p = l.vert.co / mm
            u, v = fn(p, f)
            l[uvl].uv = (u / 512, v / 512)

def uv_side(p, f):
    n = f.normal
    if abs(n.x) > .85: al = p.z + 20
    elif abs(n.z) > .85: al = p.x + 30
    else: al = (p.x - p.z) * .7071 + 8
    al = min(max(al, 0), 59)
    return (SIDE[0] + al * SPX, SIDE[1] + min(max(p.y, 0), 15) * SPX)
def uv_body(p, f):
    return body_px(p.x, p.z) if abs(f.normal.y) >= .5 else uv_side(p, f)
def uv_island(name):
    (cx, cz), (px, py) = ISL[name]
    return lambda p, f: (px + (p.x - cx) * PX, py + (p.z - cz) * PX) if abs(f.normal.y) >= .5 else uv_side(p, f)
def uv_conn(p, f):
    n = f.normal; a = max(range(3), key=lambda i: abs(n[i]))
    if a == 1: ox, oy = CONN["y"]; return (ox + p.x * PX, oy + p.z * PX)
    if a == 2: ox, oy = CONN["z"]; return (ox + p.x * PX, oy + p.y * PX)
    ox, oy = CONN["x"]; return (ox + p.y * PX, oy + p.z * PX)

# ---------- geometria
def outline(x0=-30, x1=30, z0=-20, z1=20, ch=7):
    return [(x0, z0), (x1, z0), (x1, z1 - ch), (x1 - ch, z1), (x0, z1)]
def prism(bm, poly, y0, y1, mat=0):
    vb = [bm.verts.new((x * mm, y0 * mm, z * mm)) for x, z in poly]
    vt = [bm.verts.new((x * mm, y1 * mm, z * mm)) for x, z in poly]
    fs = []
    n = len(poly)
    fs.append(bm.faces.new(vt)); fs.append(bm.faces.new(vb[::-1]))
    for i in range(n):
        j = (i + 1) % n
        fs.append(bm.faces.new((vb[i], vb[j], vt[j], vt[i])))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    for f in fs: f.material_index = mat
    return fs
def box(bm, x0, x1, z0, z1, y0, y1, mat=0):
    return prism(bm, [(x0, z0), (x1, z0), (x1, z1), (x0, z1)], y0, y1, mat)
def cyl(bm, cx, cz, r, y0, y1, n):
    return prism(bm, [(cx + r * math.cos(2 * math.pi * i / n), cz + r * math.sin(2 * math.pi * i / n)) for i in range(n)], y0, y1)
def half_disc(cx, cz, r, ang, gap, sign, n=6):
    ca, sa = math.cos(ang), math.sin(ang)
    pts = []
    t0 = math.asin(gap / r)
    for i in range(n + 1):
        t = -math.pi / 2 + t0 + (math.pi - 2 * t0) * i / n  # semicirculo u>=gap
        u, w = r * math.cos(t), r * math.sin(t)
        pts.append((sign * u, w))
    out = []
    for u, w in pts:
        if sign < 0: pass
        out.append((cx + u * ca - w * sa, cz + u * sa + w * ca))
    return out if sign > 0 else out[::-1]
def screw(bm, cx, cz, ang, y0=15, hh=1.6):
    fs = []
    g = 0.35
    for s in (1, -1):
        pts = half_disc(0, 0, 1.8, ang, g, 1, 6)
        # desplazar mitad por el hueco y espejar
        ca, sa = math.cos(ang), math.sin(ang)
        pp = []
        for x, z in half_disc(0, 0, 1.8, 0, g, 1, 6):
            pp.append((s * x, z * s))
        pp = [(cx + u * ca - w * sa, cz + u * sa + w * ca) for u, w in (pp if s > 0 else pp[::-1])]
        fs += prism(bm, pp, y0, y0 + hh)
    return fs
def poly_area(p):
    return abs(sum(p[i][0] * p[(i + 1) % len(p)][1] - p[(i + 1) % len(p)][0] * p[i][1] for i in range(len(p)))) / 2

def make_obj(name, bm):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob)
    return ob

TAPE = [(20, 19), (22.5, 19), (29, 12.5), (29, 9), (24, 11)]
assert poly_area(TAPE) < 100 and all(x + z <= 43 for x, z in TAPE), poly_area(TAPE)

def build(lod):
    bm = bmesh.new()
    O = outline()
    groups = []  # (faces, uvfn)
    # carcasa
    if lod == 0:
        cas = prism(bm, O, 0, 10)
        frame = []
        for (a, b, c, d) in [(-30, -9.6, -20, -17.5), (-30, -9.6, 17.5, 20), (-30, -27.5, -20, 20), (-12, -9.6, -20, 20)]:
            frame += box(bm, a, b, c, d, 10, 12.5)
        # cover en 3 barras
        cov = []
        zs = [(-20, -7.4), (-6.6, 5.0), (5.8, 20)]
        for i, (za, zb) in enumerate(zs):
            xs = -8.8
            if i < 2:
                cov += box(bm, xs, 30, za, zb, 10, 15)
            else:
                cov += prism(bm, [(xs, za), (30, za), (30, 13), (23, 20), (xs, 20)], 10, 15)
        # tablero y componentes
        board = box(bm, -27.5, -12, -17.5, 17.5, 10, 10.6)
        comp = cyl(bm, -20, 5, 3, 10.6, 14.5, 12) + box(bm, -24, -16, -11, -5, 10.6, 12.2)
        comp += cyl(bm, -15, 12, 1.6, 10.6, 13, 8)
        sc1 = screw(bm, 22, -13.5, 0.0); sc2 = screw(bm, 10, 13, math.pi / 2)
        con = box(bm, -9, 9, -4, 4, -7, 0) + box(bm, -8, 8, -2.6, 2.6, -10, -7)
        for f in cas + frame + cov + board: pass
        body_f = cas + frame + cov + board
        lens = box(bm, 8, 13, -14.5, -9.5, 15, 15.8, mat=1)
        tape = prism(bm, TAPE, 15, 15.3)
        bm.faces.ensure_lookup_table()
        # bevel aristas superiores (cover) y conector
        edges = set()
        for f in cov + con:
            for e in f.edges: edges.add(e)
        bmesh.ops.bevel(bm, geom=list(edges), offset=0.7 * mm, segments=2, affect='EDGES')
        # recoger caras por zona tras el bevel (por posicion)
        for f in bm.faces:
            c = f.calc_center_median() / mm
            f.material_index = 1 if (f.material_index == 1) else 0
        uvs = {}
        for f in bm.faces:
            c = f.calc_center_median() / mm
            k = None
            if c.y < -0.01: k = "conn"
            elif f.material_index == 1: k = "lens"
            elif c.y >= 14.9 and any(abs(c.x - cx) < 2.3 and abs(c.z - cz) < 2.3 for cx, cz in [(22, -13.5), (10, 13)]) and c.y > 15.0:
                k = "scr1" if abs(c.x - 22) < 3 else "scr2"
            elif c.y > 15.0 and c.y < 15.4 and abs(c.x - 24.5) < 7 and abs(c.z - 14) < 8: k = "tape"
            elif 10.5 < c.y < 15 and abs(c.x + 20) < 5 and -12 < c.z < 6.5 and c.x < -15.5: k = "ic" if c.z < -4.5 else "cap"
            elif 10.5 < c.y < 15 and abs(c.x + 15) < 2 and 10 < c.z < 14: k = "cap"
            uvs[f] = k or "body"
        # screws: dos tornillos por posicion
        for f, k in list(uvs.items()):
            c = f.calc_center_median() / mm
            if c.y > 14.99 and k in ("body", "scr1", "scr2") and (c.x - 22) ** 2 + (c.z + 13.5) ** 2 < 4.2 ** 2 and c.y > 15.0 and f.calc_area() / mm ** 2 < 6: uvs[f] = "scr1"
            if c.y > 14.99 and (c.x - 10) ** 2 + (c.z - 13) ** 2 < 4.2 ** 2 and c.y > 15.0 and f.calc_area() / mm ** 2 < 6: uvs[f] = "scr2"
    else:
        cas = prism(bm, O, 0, 15)
        board = box(bm, -27.5, -12, -17.5, 17.5, 15, 15.01)
        lens = box(bm, 8, 13, -14.5, -9.5, 15, 15.8, mat=1)
        tape = prism(bm, TAPE, 15, 15.3)
        edges = set()
        for f in cas:
            if f.normal.y > .5:
                for e in f.edges: edges.add(e)
        bmesh.ops.bevel(bm, geom=list(edges), offset=1.0 * mm, segments=1, affect='EDGES')
        uvs = {}
        for f in bm.faces:
            c = f.calc_center_median() / mm
            if f.material_index == 1: k = "lens"
            elif c.y > 15.0 and c.y < 15.4 and abs(c.x - 24.5) < 7 and abs(c.z - 14) < 8: k = "tape"
            else: k = "body"
            uvs[f] = k
    # UVs
    for f, k in uvs.items():
        fn = {"body": uv_body, "conn": uv_conn}.get(k) or uv_island(k)
        uv_apply(bm, [f], fn)
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    for f in bm.faces: f.smooth = False
    ob = make_obj("chip_01" if lod == 0 else "chip_01_LOD1", bm)
    return ob

# ---------- texturas
def paint():
    N = 512
    alb = np.zeros((N, N, 3), np.float32); rough = np.full((N, N), .7, np.float32)
    met = np.full((N, N), .8, np.float32); ao = np.ones((N, N), np.float32); h = np.zeros((N, N), np.float32)
    yy, xx = np.mgrid[0:N, 0:N].astype(np.float32)
    noise = np.random.rand(N, N).astype(np.float32)
    def blur(a, k=5):
        for _ in range(2):
            a = (a + np.roll(a, 1, 0) + np.roll(a, -1, 0) + np.roll(a, 1, 1) + np.roll(a, -1, 1)) / 5
        return a
    soft = blur(blur(noise))
    soft = (soft - soft.min()) / (soft.max() - soft.min())
    def S(c): return np.array(c, np.float32) / 255
    def setc(mask, c, r, m):
        alb[mask] = c; rough[mask] = r; met[mask] = m
    def bm_(x0, x1, z0, z1):  # mascara region cuerpo (mm)
        px0, py0 = body_px(x0, z0); px1, py1 = body_px(x1, z1)
        return (xx >= px0) & (xx < px1) & (yy >= py0) & (yy < py1)
    # base global (islas incluidas): carcasa
    base = S((58, 61, 65)); 
    alb[:] = base * (0.92 + 0.16 * noise[..., None]); rough[:] = .62 + .16 * soft; met[:] = .70 + .15 * soft
    # board
    brd = bm_(-27.5, -12, -17.5, 17.5)
    alb[brd] = S((31, 42, 36)) * (0.9 + .2 * noise[brd][:, None]); rough[brd] = .7; met[brd] = .1
    for tz in (-12, -4, 4, 12):
        m = bm_(-26, -13, tz - .3, tz + .3); setc(m, S((122, 91, 68)), .5, .8); h[m] += .4
        for px in (-26, -13):
            m = bm_(px - .9, px + .9, tz - .9, tz + .9); setc(m, S((122, 91, 68)), .45, .8); h[m] += .6
    # ranura frontal y ranuras de cover (grime + profundidad)
    slots = [bm_(-9.6, -8.8, -20, 20), bm_(-8.8, 30, -7.4, -6.6), bm_(-8.8, 30, 5.0, 5.8)]
    for m in slots:
        alb[m] = S((42, 36, 29)); rough[m] = .9; met[m] = .1; ao[m] = .35; h[m] -= .8
    # grime de bordes de ranura (halo)
    for (x0, x1, z0, z1) in [(-9.6, -8.8, -20, 20), (-8.8, 30, -7.4, -6.6), (-8.8, 30, 5.0, 5.8)]:
        m = bm_(x0 - 1.2, x1 + 1.2, z0 - 1.2, z1 + 1.2) & (soft > .45) & ~bm_(x0, x1, z0, z1)
        alb[m] = alb[m] * .55 + S((42, 36, 29)) * .45; rough[m] = .85; ao[m] = .6
    # desgaste de borde dy_iron (<=2mm) en perimetro del cuerpo y barras
    full = bm_(-30, 30, -20, 20)
    def edge_wear(x0, x1, z0, z1, w=1.3):
        outer = bm_(x0, x1, z0, z1); inner = bm_(x0 + w, x1 - w, z0 + w, z1 - w)
        m = outer & ~inner & (soft > .52)
        alb[m] = S((84, 87, 92)); rough[m] = .5; met[m] = .9; ao[m] = 1
    edge_wear(-30, 30, -20, 20); edge_wear(-8.8, 30, -20, -7.4); edge_wear(-8.8, 30, 5.8, 20)
    # arañazos
    for _ in range(26):
        x = random.uniform(-8, 29); z = random.uniform(-20, 20); l = random.uniform(2, 9)
        a = random.uniform(-.4, .4)
        for t in np.linspace(0, l, 40):
            m = bm_(x + t * math.cos(a), x + t * math.cos(a) + .25, z + t * math.sin(a), z + t * math.sin(a) + .25)
            alb[m] = alb[m] * .7 + S((84, 87, 92)) * .3; h[m] -= .15
    # islas
    def isl(name, w, hh):
        (cx, cz), (px, py) = ISL[name]
        return (xx >= px - w * PX) & (xx < px + w * PX) & (yy >= py - hh * PX) & (yy < py + hh * PX), px, py
    for nm, tone in (("scr1", (96, 99, 104)), ("scr2", (126, 112, 98))):
        m, px, py = isl(nm, 2.4, 2.4)
        setc(m, S(tone), .5, .9); ao[m] = .8
        sl = (np.abs(xx - px) < .5 * PX if nm == "scr1" else np.abs(yy - py) < .5 * PX) & m
        alb[sl] = S((30, 30, 32)); h[sl] -= 1; ao[sl] = .3
        rim = m & (soft > .5); alb[rim] = alb[rim] * .8 + S((107, 58, 31)) * .2
    m, px, py = isl("lens", 3.2, 3.2); setc(m, S((42, 120, 255)), .3, 0.0)
    m, px, py = isl("tape", 6, 7); setc(m, S((138, 90, 30)), .8, 0.0); alb[m] *= (0.85 + .15 * soft[m][:, None]); h[m] += .1
    m, px, py = isl("cap", 4.5, 4.5); setc(m, S((70, 62, 55)), .6, .5)
    stripe = m & (np.abs(xx - px) < 1.1 * PX); alb[stripe] = S((120, 120, 118)); 
    m, px, py = isl("ic", 5.5, 4.5); setc(m, S((24, 25, 28)), .55, .1)
    for k in range(6):
        pm = m & (np.abs(yy - (py + 3.5 * PX)) < .8 * PX) & (np.abs(xx - (px - 4 * PX + k * 1.6 * PX)) < .45 * PX); setc(pm, S((120, 120, 120)), .45, .9)
    # conector (cobre dy_copper_old) + patina en base, pines en normal
    cu = S((122, 91, 68)); pat = S((79, 107, 94))
    for key, (ox, oy), w, hh in (("y", CONN["y"], 9.5, 4.5), ("z", CONN["z"], 9.5, 10.5), ("x", CONN["x"], 10.5, 4.5)):
        if key == "z":
            m = (np.abs(xx - ox) < w * PX) & (yy > oy - 10.5 * PX) & (yy < oy + .5 * PX)
        elif key == "x":
            m = (xx > ox - 10.5 * PX) & (xx < ox + .5 * PX) & (np.abs(yy - oy) < hh * PX)
        else:
            m = (np.abs(xx - ox) < w * PX) & (np.abs(yy - oy) < hh * PX)
        setc(m, cu * (.9 + .2 * noise[m][:, None]), .58, .9)
        if key == "z":
            base_ = m & (yy > oy - 3.5 * PX); f = (soft[base_]) ; alb[base_] = alb[base_] * (1 - f[:, None] * .8) + pat * f[:, None] * .8
        if key == "x":
            base_ = m & (xx > ox - 3.5 * PX); f = soft[base_]; alb[base_] = alb[base_] * (1 - f[:, None] * .8) + pat * f[:, None] * .8
    ox, oy = CONN["y"]
    for k in range(6):
        pm = (np.abs(xx - (ox + (-6.25 + 2.5 * k) * PX)) < .5 * PX) & (np.abs(yy - oy) < 1.6 * PX)
        h[pm] += 1.0; setc(pm, S((150, 120, 90)), .5, .9)
    pm = (np.abs(xx - ox) < 9 * PX) & (np.abs(yy - oy) < 4 * PX); ao[pm & (soft > .6)] = .6
    # caras laterales (proyeccion de caja): chapa oscura, grime vertical, desgaste gris oscuro
    sx0, sy0 = SIDE
    sm = (xx >= sx0) & (xx < sx0 + 60 * SPX) & (yy >= sy0) & (yy < sy0 + 15 * SPX + 1)
    alb[sm] = S((50, 52, 56)) * (.85 + .3 * noise[sm][:, None]); rough[sm] = .7; met[sm] = .7
    g = sm & (soft > .55); alb[g] = alb[g] * .6 + S((42, 36, 29)) * .4; rough[g] = .88; met[g] = .2
    rows = sm & ((yy < sy0 + 3) | (yy > sy0 + 15 * SPX - 3) | (soft > .72)) & (soft > .42)
    alb[rows] = S((84, 87, 92)); rough[rows] = .55; met[rows] = .85
    # AO de grime desde alturas negativas
    ao = np.minimum(ao, 1 - np.clip(-blur(h), 0, 1) * .6)
    # normal
    k = 2.2
    dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * k + (np.random.rand(N, N) - .5) * .02
    dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * k
    n = np.dstack([-dx, -dy, np.ones_like(h)]); n /= np.linalg.norm(n, axis=2, keepdims=True)
    nrm = n * .5 + .5
    return alb, nrm, np.dstack([ao, rough, met]), 

def lin2s(c): return np.where(c <= .0031308, c * 12.92, 1.055 * np.power(np.clip(c, 1e-6, 1), 1 / 2.4) - .055)

def mkimg(name, arr, cs):
    print("MK", name, float(arr.mean()), arr.shape, arr.dtype)
    img = bpy.data.images.new(name, 512, 512, alpha=False, float_buffer=True)
    img.colorspace_settings.name = cs
    rgba = np.dstack([arr, np.ones(arr.shape[:2], np.float32)])
    img.pixels = rgba.astype(np.float32).ravel().tolist(); img.update(); print('PX', img.pixels[2000])
    p = f"{TEX}/{name}.png"; img.filepath_raw = p; img.file_format = 'PNG'; img.save(); img.pack()
    return img

def S2L(c): return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)

def materials(imgs):
    mats = []
    m = bpy.data.materials.new("ms_orox_module"); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); b = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(b.outputs[0], out.inputs[0])
    ta = nt.nodes.new("ShaderNodeTexImage"); ta.image = imgs[0]
    tn = nt.nodes.new("ShaderNodeTexImage"); tn.image = imgs[1]
    to = nt.nodes.new("ShaderNodeTexImage"); to.image = imgs[2]
    nm = nt.nodes.new("ShaderNodeNormalMap"); sp = nt.nodes.new("ShaderNodeSeparateColor")
    nt.links.new(ta.outputs[0], b.inputs["Base Color"]); nt.links.new(tn.outputs[0], nm.inputs["Color"])
    nt.links.new(nm.outputs[0], b.inputs["Normal"]); nt.links.new(to.outputs[0], sp.inputs[0])
    nt.links.new(sp.outputs[1], b.inputs["Roughness"]); nt.links.new(sp.outputs[2], b.inputs["Metallic"])
    mats.append(m)
    a = bpy.data.materials.new("ms_orox_module_accent"); a.use_nodes = True; nt = a.node_tree
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (.01, .08, .3, 1); b.inputs["Roughness"].default_value = .3
    b.inputs["Emission Color"].default_value = (S2L(.165), S2L(.47), 1.0, 1)[0:4] if False else (0.0232, 0.1878, 1.0, 1)
    b.inputs["Emission Strength"].default_value = 1.2
    mats.append(a)
    return mats

# ---------- main
alb, nrm, orm = paint()[:3] if False else (None, None, None)
res = paint()
alb, nrm, orm = res[0], res[1], res[2]
imgs = [mkimg("chip_01_albedo", np.clip(alb, 0, 1), "sRGB"), mkimg("chip_01_normal", nrm, "Non-Color"), mkimg("chip_01_orm", orm, "Non-Color")]
mats = materials(imgs)
o0 = build(0); o1 = build(1)
for o in (o0, o1):
    for m in mats: o.data.materials.append(m)
    o.location = (0, 0, 0)
# medidas
for o in (o0, o1):
    bb = [v.co for v in o.data.vertices]
    print("MEAS", o.name, "tris", len(o.data.polygons), "bbox_mm",
          [round((max(v[i] for v in bb) - min(v[i] for v in bb)) / mm, 2) for i in range(3)],
          "min", [round(min(v[i] for v in bb) / mm, 2) for i in range(3)])
a_png = alb
cas = alb[(alb.sum(2) > 0)]
print("TAPE_area_mm2", round(poly_area(TAPE), 1), "lens_mm2", 25)
bpy.ops.wm.save_as_mainfile(filepath=ROOT + "/chip_01.blend")
