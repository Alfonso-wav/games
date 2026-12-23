# T-007d: previews a camara de juego (45 grados, 10 m, fov 60 vertical) con objetos temporales.
# Uso: exec(open(...).read()); shoot(out, target, offset, objs_fn, res=(1920,1080))
import bpy, math
from mathutils import Vector

def hexc(h):
    h = h.lstrip('#'); c = [int(h[i:i+2], 16) / 255 for i in (0, 2, 4)]
    c = [(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4) for x in c]
    return (*c, 1)

_tmp = []
def mat(hexcol, rough=0.6):
    m = bpy.data.materials.new('tmp_' + hexcol); m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    b.inputs['Base Color'].default_value = hexc(hexcol); b.inputs['Roughness'].default_value = rough
    _tmp.append(m); return m

def box(name, loc, size, hexcol, rough=0.6):
    bpy.ops.mesh.primitive_cube_add(location=loc); o = bpy.context.object; o.name = 'tmp_' + name
    o.scale = (size[0] / 2, size[1] / 2, size[2] / 2); o.data.materials.append(mat(hexcol, rough)); _tmp.append(o); return o

def cyl(name, loc, r, h, hexcol, rough=0.6):
    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=r, depth=h, location=(loc[0], loc[1], loc[2] + h / 2))
    o = bpy.context.object; o.name = 'tmp_' + name; o.data.materials.append(mat(hexcol, rough)); _tmp.append(o); return o

def shoot(out, target, offset, res=(1920, 1080), fov=60, sun_dir=(-35, 0, -40), crop=None, keep=False):
    sc = bpy.context.scene
    cam = bpy.data.objects.new('tmp_cam', bpy.data.cameras.new('tmp_cam')); sc.collection.objects.link(cam); _tmp.append(cam)
    cam.data.angle = math.radians(fov); cam.data.sensor_fit = 'VERTICAL'; cam.data.clip_end = 500
    t = Vector(target); cam.location = t + Vector(offset)
    cam.rotation_euler = (t - cam.location).to_track_quat('-Z', 'Y').to_euler()
    sd = bpy.data.lights.new('tmp_sun', 'SUN'); sd.energy = 3.0; sd.angle = math.radians(5)
    sun = bpy.data.objects.new('tmp_sun', sd); sc.collection.objects.link(sun); _tmp.append(sun)
    sun.rotation_euler = tuple(math.radians(a) for a in (50, 0, 35))
    w = bpy.data.worlds.new('tmp_w'); w.use_nodes = True
    bg = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND'); bg.inputs['Color'].default_value = (0.75, 0.82, 0.9, 1); bg.inputs['Strength'].default_value = 0.8
    old_w, old_cam = sc.world, sc.camera
    sc.world = w; sc.camera = cam
    sc.render.resolution_x, sc.render.resolution_y = res; sc.render.resolution_percentage = 100
    sc.render.filepath = out; sc.render.image_settings.file_format = 'PNG'
    try:
        sc.render.engine = 'BLENDER_EEVEE'
    except TypeError:
        sc.render.engine = [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items if 'EEVEE' in e.identifier][0]
    try:
        sc.view_settings.view_transform = 'Standard'
    except Exception:
        pass
    bpy.ops.render.render(write_still=True)
    sc.world, sc.camera = old_w, old_cam
    if keep:
        for x in (cam, sun):
            bpy.data.objects.remove(x, do_unlink=True); _tmp.remove(x)
    else:
        cleanup()

def assemble_board():
    """Monta 100 losas tapadas, bordillo, plataforma y un cilindro de 1,4 m (Tento) con los glb de game/. Todo con prefijo tmp_."""
    base = r"./game/assets/models/board/"
    src = {}
    for n in ['tile_covered', 'curb_straight', 'curb_corner', 'start_platform']:
        before = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=base + n + '.glb')
        new = [o for o in bpy.data.objects if o not in before]
        for o in new:
            o.name = 'tmp_src_' + o.name
            if o.type == 'MESH': src[n] = o
    coll = bpy.context.scene.collection
    made = []
    def inst(n, x, y, rz=0, z=0.0):
        o = src[n].copy(); o.rotation_mode = 'XYZ'; o.location = (x, y, z); o.rotation_euler = (0, 0, rz)
        o.name = 'tmp_i_' + n; coll.objects.link(o); made.append(o); return o
    for i in range(-9, 10, 2):
        for j in range(-9, 10, 2): inst('tile_covered', i, j)
    inst('start_platform', -1, -11)
    for x in range(-9, 10, 2):
        inst('curb_straight', x, 10.15, 0, -0.1)
        if x != -1: inst('curb_straight', x, -10.15, 0, -0.1)
    for y in range(-9, 10, 2):
        inst('curb_straight', 10.15, y, math.pi / 2, -0.1); inst('curb_straight', -10.15, y, math.pi / 2, -0.1)
    inst('curb_straight', -2.15, -11, math.pi / 2, -0.1); inst('curb_straight', 0.15, -11, math.pi / 2, -0.1); inst('curb_straight', -1, -12.15, 0, -0.1)
    for p in [(10.15, 10.15), (-10.15, 10.15), (10.15, -10.15), (-10.15, -10.15), (-2.15, -12.15), (0.15, -12.15), (-2.15, -10.15), (0.15, -10.15)]:
        inst('curb_corner', p[0], p[1], 0, -0.1)
    for s in src.values(): s.hide_render = True
    _tmp.extend(made); _tmp.extend(src.values())
    cyl('tento', (-1, -11, 0.05), 0.35, 1.4, '#6B4A3A')

def drop_tmp_all():
    for o in [o for o in bpy.data.objects if o.name.startswith('tmp_')]: bpy.data.objects.remove(o, do_unlink=True)
    for m in [m for m in bpy.data.meshes if m.users == 0]: bpy.data.meshes.remove(m)
    for m in [m for m in bpy.data.materials if m.users == 0 and (m.name.startswith('tmp_') or '.0' in m.name)]: bpy.data.materials.remove(m)
    for i in [i for i in bpy.data.images if i.users == 0]: bpy.data.images.remove(i)

def cleanup():
    global _tmp
    for x in _tmp:
        try:
            if isinstance(x, bpy.types.Object): bpy.data.objects.remove(x, do_unlink=True)
            elif isinstance(x, bpy.types.Material): bpy.data.materials.remove(x)
        except Exception:
            pass
    _tmp = []
    for w in [w for w in bpy.data.worlds if w.name.startswith('tmp_')]: bpy.data.worlds.remove(w)
    for l in [l for l in bpy.data.lights if l.name.startswith('tmp_')]: bpy.data.lights.remove(l)
    for c in [c for c in bpy.data.cameras if c.name.startswith('tmp_')]: bpy.data.cameras.remove(c)
    for m in [m for m in bpy.data.meshes if m.users == 0]: bpy.data.meshes.remove(m)
