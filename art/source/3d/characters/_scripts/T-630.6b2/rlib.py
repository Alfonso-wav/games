# T-630.6b: libreria comun. Unidades: se construye en mm y se escribe en metros (x0.001).
import bpy, bmesh, math, os, sys
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

CH = "./art/source/3d/characters"
PREV = "./art/source/3d/_previews"
MM = 0.001


def srgb2lin(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def hexc(h):
    h = h.lstrip('#')
    return tuple(srgb2lin(int(h[i:i + 2], 16) / 255.0) for i in (0, 2, 4)) + (1.0,)


_MATS = {}


def mat(hexv, rough=0.6, metal=0.0, emit=None, name=None):
    key = (hexv, round(rough, 3), metal, emit, name)
    if key in _MATS and _MATS[key].name in bpy.data.materials:
        return _MATS[key]
    m = bpy.data.materials.new(name or f"v4_{hexv.lstrip('#')}_{int(rough*100)}_{int(metal*10)}")
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = hexc(hexv)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if emit:
        b.inputs["Emission Color"].default_value = hexc(emit[0])
        b.inputs["Emission Strength"].default_value = emit[1]
    m.diffuse_color = hexc(hexv)
    _MATS[key] = m
    return m


def new_obj(name, bm, material, coll, smooth=True, recalc=True):
    """bm en mm -> objeto en metros, sin padre; devuelve el objeto."""
    me = bpy.data.meshes.new(name)
    if recalc:
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bmesh.ops.scale(bm, vec=(MM, MM, MM), verts=bm.verts, space=Matrix.Identity(4))
    bm.normal_update()
    bm.to_mesh(me)
    bm.free()
    me.materials.append(material)
    if smooth:
        for p in me.polygons:
            p.use_smooth = True
    o = bpy.data.objects.new(name, me)
    coll.objects.link(o)
    return o


def get_coll(name, parent=None):
    c = bpy.data.collections.get(name)
    if not c:
        c = bpy.data.collections.new(name)
        (parent or bpy.context.scene.collection).children.link(c)
    return c


# ---------- primitivas (mm) ----------
def tube(bm, pts, radii, seg=10, cap=True, ellip=None, up=Vector((0, 1, 0))):
    """Tubo a lo largo de una polilinea. radii: lista o float. ellip: factor para el eje 2. devuelve anillos."""
    n = len(pts)
    if not isinstance(radii, (list, tuple)):
        radii = [radii] * n
    rings = []
    prev_n = None
    for i, p in enumerate(pts):
        p = Vector(p)
        t = (Vector(pts[min(i + 1, n - 1)]) - Vector(pts[max(i - 1, 0)])).normalized()
        if prev_n is None:
            a = up if abs(t.dot(up)) < 0.95 else Vector((1, 0, 0))
            u = t.cross(a).normalized()
        else:
            u = (prev_n - t * prev_n.dot(t)).normalized()
        prev_n = u
        v = t.cross(u).normalized()
        e = ellip or 1.0
        ring = [bm.verts.new(p + u * math.cos(2 * math.pi * k / seg) * radii[i] + v * math.sin(2 * math.pi * k / seg) * radii[i] * e) for k in range(seg)]
        rings.append(ring)
    for i in range(n - 1):
        for k in range(seg):
            bm.faces.new((rings[i][k], rings[i][(k + 1) % seg], rings[i + 1][(k + 1) % seg], rings[i + 1][k]))
    if cap:
        for r, rev in ((rings[0], True), (rings[-1], False)):
            c = bm.verts.new(sum((v.co for v in r), Vector()) / seg)
            for k in range(seg):
                f = (r[k], r[(k + 1) % seg], c) if not rev else (r[(k + 1) % seg], r[k], c)
                bm.faces.new(f)
    return rings


def revolve(bm, prof, axis_o, axis_d, seg=24, closed_top=False):
    """prof: lista (r, h) a lo largo de axis_d desde axis_o. Revolucion completa."""
    d = Vector(axis_d).normalized()
    a = Vector((1, 0, 0)) if abs(d.x) < 0.9 else Vector((0, 1, 0))
    u = d.cross(a).normalized(); v = d.cross(u).normalized()
    o = Vector(axis_o)
    rings = []
    for (r, h) in prof:
        if r < 1e-6:
            rings.append([bm.verts.new(o + d * h)])
        else:
            rings.append([bm.verts.new(o + d * h + u * math.cos(2 * math.pi * k / seg) * r + v * math.sin(2 * math.pi * k / seg) * r) for k in range(seg)])
    for i in range(len(prof) - 1):
        A, B = rings[i], rings[i + 1]
        for k in range(seg):
            k2 = (k + 1) % seg
            if len(A) == 1 and len(B) > 1:
                bm.faces.new((A[0], B[k2], B[k]))
            elif len(B) == 1 and len(A) > 1:
                bm.faces.new((A[k], A[k2], B[0]))
            elif len(A) > 1:
                bm.faces.new((A[k], A[k2], B[k2], B[k]))
    return rings


def box(bm, c, size, rot=None):
    m = Matrix.Translation(c)
    if rot is not None:
        m = m @ rot.to_4x4()
    r = bmesh.ops.create_cube(bm, size=1.0, matrix=m @ Matrix.Diagonal(Vector((size[0], size[1], size[2], 1))))
    return r["verts"]


def rot_to(d, up=Vector((0, 0, 1))):
    """Matriz 3x3 con eje Z local = d."""
    return Vector(d).normalized().to_track_quat('Z', 'Y').to_matrix()


def helix(bm, o, d, r_core, r_out, length, pitch, turns_wire=1.0, seg=8, steps_per_turn=14, wire=0.9):
    """Espiral de sacacorchos: hilo de seccion circular radio 'wire' que gira con radio r_out-wire alrededor del eje."""
    d = Vector(d).normalized()
    a = Vector((1, 0, 0)) if abs(d.x) < 0.9 else Vector((0, 1, 0))
    u = d.cross(a).normalized(); v = d.cross(u).normalized()
    n = int(length / pitch * steps_per_turn) + 1
    pts = []
    for i in range(n + 1):
        h = length * i / n
        ang = 2 * math.pi * h / pitch
        pts.append(Vector(o) + d * h + (u * math.cos(ang) + v * math.sin(ang)) * (r_out - wire))
    return tube(bm, pts, wire, seg=seg)


# ---------- mundo ----------
def world_mesh_data(obj):
    dg = bpy.context.evaluated_depsgraph_get()
    oe = obj.evaluated_get(dg)
    me = oe.to_mesh()
    return oe, me


def bvh_of(objs):
    bm = bmesh.new()
    dg = bpy.context.evaluated_depsgraph_get()
    for o in objs:
        oe = o.evaluated_get(dg)
        me = oe.to_mesh()
        me.transform(oe.matrix_world)
        bm.from_mesh(me)
        oe.to_mesh_clear()
    bmesh.ops.triangulate(bm, faces=bm.faces)
    t = BVHTree.FromBMesh(bm)
    return t, bm


def ray(tree, o, d, maxd=1e9):
    """o,d en mm (Vector); el arbol esta en metros. devuelve distancia en mm o None."""
    r = tree.ray_cast(Vector(o) * MM, Vector(d).normalized(), maxd * MM)
    if r[0] is None:
        return None, None
    return r[3] / MM, r[1] / MM


# ---------- render ----------
def setup_render(samples=48, rx=800, ry=1000, gpu=True):
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    if gpu:
        sc.cycles.device = 'GPU'
        pr = bpy.context.preferences.addons['cycles'].preferences
        pr.compute_device_type = 'OPTIX'
        pr.get_devices()
        for d in pr.devices:
            d.use = True
    sc.cycles.samples = samples
    sc.cycles.use_denoising = True
    sc.render.resolution_x = rx
    sc.render.resolution_y = ry
    sc.render.image_settings.file_format = 'PNG'
    sc.render.film_transparent = False
    try:
        sc.view_settings.view_transform = 'Standard'
    except Exception:
        pass
    return sc


def add_light(name, loc, energy, color, size, target, kind='AREA'):
    sc = bpy.context.scene
    d = bpy.data.lights.new(name, kind)
    d.energy = energy
    d.color = color
    if kind == 'AREA':
        d.size = size
    else:
        d.shadow_soft_size = size
    o = bpy.data.objects.new(name, d)
    sc.collection.objects.link(o)
    o.location = loc
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    return o


def make_cam():
    sc = bpy.context.scene
    cd = bpy.data.cameras.new("c")
    cam = bpy.data.objects.new("c", cd)
    sc.collection.objects.link(cam)
    sc.camera = cam
    cd.clip_start = 0.0005
    cd.clip_end = 60
    return cam


def shoot(cam, path, loc, tgt, lens):
    sc = bpy.context.scene
    cam.data.lens = lens
    cam.location = Vector(loc)
    cam.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)
    print("[R] render", path, flush=True)


def zmin_group(objs):
    dg = bpy.context.evaluated_depsgraph_get()
    m = 1e9
    for o in objs:
        oe = o.evaluated_get(dg)
        me = oe.to_mesh()
        for v in me.vertices:
            m = min(m, (oe.matrix_world @ v.co).z)
        oe.to_mesh_clear()
    return m


def stage_studio(kmul=0.5, floor=True):
    """Luz de prueba oscura y lateral de 5a/5l (key calida a un lado, rim y relleno frios)."""
    sc = bpy.context.scene
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.012, 0.016, 0.026, 1)
    w.node_tree.nodes["Background"].inputs[1].default_value = 1.0
    K = 0.057; c = Vector((0, 0, 0.05))
    add_light("key", (c.x + 1.4 * K, c.y - 1.2 * K, c.z + 0.5 * K), 230 * kmul * K * K, hexc('#FFBE86')[:3], 0.6 * K, c)
    add_light("rim", (c.x - 1.5 * K, c.y + 1.3 * K, c.z + 0.6 * K), 70 * K * K, hexc('#8FAAD6')[:3], 0.8 * K, c)
    add_light("fill", (c.x - 0.5 * K, c.y - 2.2 * K, c.z + 0.2 * K), 30 * K * K, hexc('#8FAAD6')[:3], 1.2 * K, c)
    if floor:
        bpy.ops.mesh.primitive_plane_add(size=20 * K, location=(0, 0, 0)); fl = bpy.context.object; fl.name = "stage_floor"
        fl.data.materials.append(mat('#241A13', 0.8, name="v4_floor"))
    return c


VIEWS = {"front": ((0, -1, 0.05), (0, 0, 0.05), 50, 0.19), "front3": ((-0.6, -0.8, 0.25), (0, 0, 0.05), 50, 0.19),
         "side_R": ((-1, 0, 0.03), (0, 0, 0.05), 50, 0.19), "side_L": ((1, 0, 0.03), (0, 0, 0.05), 50, 0.19),
         "back": ((0, 1, 0.05), (0, 0, 0.05), 50, 0.19), "back34": ((0.6, 0.8, 0.2), (0, 0, 0.05), 50, 0.19),
         "head": ((0, -1, 0.08), (0, -0.003, 0.0905), 85, 0.06)}


# ---------- anadidos T-630.6b ----------
def ribbon(bm, pts, nrms, w, t, closed=False):
    """Cinta de seccion rectangular w x t a lo largo de pts; nrms = cara plana (normal)."""
    n = len(pts); rings = []
    for i, p in enumerate(pts):
        a = Vector(pts[(i + 1) % n] if (closed or i < n - 1) else p)
        b = Vector(pts[(i - 1) % n] if (closed or i > 0) else p)
        if closed or 0 < i < n - 1:
            tg = (a - b).normalized()
        elif i == 0:
            tg = (Vector(pts[1]) - Vector(p)).normalized()
        else:
            tg = (Vector(p) - Vector(pts[n - 2])).normalized()
        nr = Vector(nrms[i]); nr = (nr - tg * nr.dot(tg)).normalized()
        sd = tg.cross(nr).normalized(); p = Vector(p)
        rings.append([bm.verts.new(p + sd * (w / 2) * sx + nr * (t / 2) * sy) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    m = n if closed else n - 1
    for i in range(m):
        A = rings[i]; B = rings[(i + 1) % n]
        for k in range(4):
            bm.faces.new((A[k], A[(k + 1) % 4], B[(k + 1) % 4], B[k]))
    if not closed:
        bm.faces.new(rings[0][::-1]); bm.faces.new(rings[-1])
    return rings


def circ_dirs(axis, n):
    axis = Vector(axis).normalized()
    a = Vector((1, 0, 0)) if abs(axis.x) < 0.9 else Vector((0, 1, 0))
    u = axis.cross(a).normalized(); v = axis.cross(u).normalized()
    return axis, [u * math.cos(2 * math.pi * k / n) + v * math.sin(2 * math.pi * k / n) for k in range(n)]


def fit_ring(tree, c, axis, off, n=24, r0=40.0):
    """Radios por rayos de fuera hacia dentro (superficie mas externa). devuelve [(punto, dir)]."""
    axis, dirs = circ_dirs(axis, n)
    out = []; last = None
    for d in dirs:
        dist, pt = ray(tree, Vector(c) + d * r0, -d, r0 + 20)
        rho = (r0 - dist) if dist is not None else (last if last is not None else 4.0)
        last = rho
        out.append((Vector(c) + d * (rho + off), d))
    return out


def ray_n(tree, o, d, maxd=1e9):
    r = tree.ray_cast(Vector(o) * MM, Vector(d).normalized(), maxd * MM)
    if r[0] is None:
        return None, None, None
    return r[3] / MM, r[0] / MM, r[1]


def loop_band(bm, tree, c, axis, off, r, n=24, seg=6, ellip=1.0, r0=40.0):
    """Anillo de seccion circular (radio r) pegado a la superficie con holgura off."""
    axis = Vector(axis).normalized()
    P = fit_ring(tree, c, axis, off, n, r0)
    rings = []
    for k in range(n):
        p, d = P[k]
        rings.append([bm.verts.new(p + d * math.cos(2 * math.pi * j / seg) * r + axis * math.sin(2 * math.pi * j / seg) * r * ellip) for j in range(seg)])
    for k in range(n):
        A = rings[k]; B = rings[(k + 1) % n]
        for j in range(seg):
            bm.faces.new((A[j], A[(j + 1) % seg], B[(j + 1) % seg], B[j]))
    return [p for p, d in P]


def stack_fit(bm, tree, cfun, zs, offs, thick=0.8, n=24, r0=40.0):
    """Tubo hueco que sigue una superficie: anillos a alturas zs con holgura offs[i]; cfun(z) da el centro."""
    outer = []; inner = []
    for z, of in zip(zs, offs):
        c = Vector(cfun(z)); c.z = z
        P = fit_ring(tree, c, (0, 0, 1), of, n, r0)
        outer.append([bm.verts.new(p) for p, d in P])
        inner.append([bm.verts.new(p - d * thick) for p, d in P])
    for ring_set in (outer, inner):
        for i in range(len(zs) - 1):
            for k in range(n):
                k2 = (k + 1) % n
                bm.faces.new((ring_set[i][k], ring_set[i][k2], ring_set[i + 1][k2], ring_set[i + 1][k]))
    for ring in (0, -1):
        for k in range(n):
            k2 = (k + 1) % n
            bm.faces.new((outer[ring][k], outer[ring][k2], inner[ring][k2], inner[ring][k]))
    return outer


def push_out(tree, p, axis_pt, min_d, it=40):
    """Aleja p del eje (radialmente) hasta quedar a >= min_d mm de la superficie del arbol."""
    p = Vector(p)
    for _ in range(it):
        loc, nrm, idx, dist = tree.find_nearest(p * MM)
        if loc is not None and dist / MM >= min_d:
            break
        dr = p - Vector(axis_pt); dr.z = 0
        if dr.length < 1e-6:
            dr = Vector((0, -1, 0))
        p = p + dr.normalized() * 0.2
    return p


def frame_from(origin_n, up_hint):
    """Rotacion con Z = normal (hacia afuera) y Y lo mas cerca de up_hint."""
    z = Vector(origin_n).normalized()
    y = (Vector(up_hint) - z * Vector(up_hint).dot(z)).normalized()
    x = y.cross(z).normalized()
    return Matrix((x, y, z)).transposed()
