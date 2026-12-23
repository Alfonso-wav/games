# Tento v2 (direccion A) - T-021.1 - paso 3: capturas de revision (turnaround en color y matcap,
# camara de juego 45 grados / 10 m / fov 60 sobre losa tapada y destapada).
# Todo lo temporal (camaras, luces, losas, mundo) va en la coleccion `_preview_tmp` y se borra al acabar.
import bpy, math, os
import numpy as np
from mathutils import Vector, Matrix

PREV = r"./art/source/3d/_previews/tento_v2/"
TILE_DIR = r"./art/source/3d/board/"
TMP = '_preview_tmp'


def _tmp_coll():
    c = bpy.data.collections.get(TMP) or bpy.data.collections.new(TMP)
    if c.name not in bpy.context.scene.collection.children:
        bpy.context.scene.collection.children.link(c)
    return c


def hide_stick(flag):
    pass


def _look_at(obj, target):
    d = Vector(target) - obj.location
    obj.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()


def _add_cam(name, loc, target, ortho=None, fov_deg=None, vertical=True):
    cd = bpy.data.cameras.new(name)
    cam = bpy.data.objects.new(name, cd)
    _tmp_coll().objects.link(cam)
    cam.location = loc
    if ortho:
        cd.type = 'ORTHO'
        cd.ortho_scale = ortho
    else:
        cd.sensor_fit = 'VERTICAL' if vertical else 'AUTO'
        cd.angle = math.radians(fov_deg)
    cd.clip_start, cd.clip_end = 0.05, 100
    _look_at(cam, target)
    return cam


def _add_sun():
    ld = bpy.data.lights.new('sun_tmp', 'SUN')
    ld.energy = 3.0
    ld.angle = math.radians(18)
    sun = bpy.data.objects.new('sun_tmp', ld)
    _tmp_coll().objects.link(sun)
    sun.rotation_euler = Vector((-0.45, 0.55, -0.70)).to_track_quat('-Z', 'Y').to_euler()
    return sun


def _world(color_srgb=(0.78, 0.85, 0.91), strength=0.9):
    w = bpy.data.worlds.get('_preview_world') or bpy.data.worlds.new('_preview_world')
    w.use_nodes = True
    bg = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND')
    lin = [c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4 for c in color_srgb]
    bg.inputs['Color'].default_value = (*lin, 1)
    bg.inputs['Strength'].default_value = strength
    bpy.context.scene.world = w


def _cfg_eevee(w, h, samples=24):
    sc = bpy.context.scene
    try:
        sc.render.engine = 'BLENDER_EEVEE'
    except TypeError as e:
        print('engine', e)
    sc.render.resolution_x, sc.render.resolution_y = w, h
    sc.render.resolution_percentage = 100
    sc.render.film_transparent = False
    sc.view_settings.view_transform = 'Standard'
    sc.view_settings.look = 'None'
    sc.view_settings.exposure = 0.0
    try:
        sc.eevee.taa_render_samples = samples
    except Exception:
        pass
    sc.render.image_settings.file_format = 'PNG'


def _cfg_matcap(w, h, matcap='basic_side.exr'):
    sc = bpy.context.scene
    sc.render.engine = 'BLENDER_WORKBENCH'
    sc.render.resolution_x, sc.render.resolution_y = w, h
    sc.render.resolution_percentage = 100
    sh = sc.display.shading
    sh.light = 'MATCAP'
    sh.studio_light = matcap
    sh.color_type = 'SINGLE'
    sh.single_color = (0.82, 0.82, 0.82)
    sh.show_cavity = False
    sh.show_shadows = False
    sh.show_object_outline = False
    sc.display.render_aa = '8'
    sc.view_settings.view_transform = 'Standard'
    sc.render.film_transparent = False


def _render(cam, path):
    sc = bpy.context.scene
    sc.camera = cam
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)
    return path


def tento_objects():
    return [o for o in bpy.data.objects if o.name.startswith('tento_')]


def cleanup_preview():
    c = bpy.data.collections.get(TMP)
    if c:
        for o in list(c.objects):
            bpy.data.objects.remove(o, do_unlink=True)
        bpy.data.collections.remove(c)
    for ob in list(bpy.data.objects):
        if ob.name.startswith('tile_'):
            bpy.data.objects.remove(ob, do_unlink=True)
    for coll, pref in ((bpy.data.cameras, ''), (bpy.data.lights, '')):
        for d in list(coll):
            if d.users == 0:
                coll.remove(d)
    for w in list(bpy.data.worlds):
        if w.name == '_preview_world':
            bpy.context.scene.world = None
            bpy.data.worlds.remove(w)
    for m in list(bpy.data.meshes):
        if m.users == 0:
            bpy.data.meshes.remove(m)
    for m in list(bpy.data.materials):
        if m.users == 0:
            bpy.data.materials.remove(m)
    for im in list(bpy.data.images):
        if im.users == 0 or im.name.startswith('_tmp'):
            bpy.data.images.remove(im)


def _stitch(paths, out):
    arrs = []
    for p in paths:
        im = bpy.data.images.load(p)
        w, h = im.size
        a = np.empty(w * h * 4, dtype=np.float32)
        im.pixels.foreach_get(a)
        arrs.append(a.reshape(h, w, 4))
        bpy.data.images.remove(im)
    big = np.concatenate(arrs, axis=1)
    h, w = big.shape[:2]
    im = bpy.data.images.new('_tmp_stitch', w, h, alpha=True)
    im.pixels.foreach_set(big.ravel())
    im.filepath_raw = out
    im.file_format = 'PNG'
    im.save()
    bpy.data.images.remove(im)


def turnaround(prefix, mode='color', pw=600, ph=760):
    """frente, perfil (desde +X), espalda y 3/4. mode: 'color' o 'matcap'."""
    _world()
    if mode == 'color':
        _cfg_eevee(pw, ph)
        _add_sun()
    else:
        _cfg_matcap(pw, ph)
    tgt = (0, 0, 1.03)
    cams = [
        ('front', _add_cam('c_front', (0, -8, 1.03), tgt, ortho=2.3)),
        ('side', _add_cam('c_side', (8, 0, 1.03), tgt, ortho=2.3)),
        ('back', _add_cam('c_back', (0, 8, 1.03), tgt, ortho=2.3)),
    ]
    c34 = _add_cam('c_34', (3.0, -3.6, 2.3), tgt, fov_deg=26)
    cams.append(('34', c34))
    paths = []
    for n, c in cams:
        paths.append(_render(c, PREV + f'_tmp_{prefix}_{n}.png'))
    out = PREV + f'T-021.1_turnaround_{mode}.png'
    _stitch(paths, out)
    for p in paths:
        os.remove(p)
    return out


def _load_tile(kind):
    n = 'tile_' + kind
    with bpy.data.libraries.load(TILE_DIR + n + '.blend', link=False) as (a, b):
        b.objects = [n]
    o = b.objects[0]
    _tmp_coll().objects.link(o)
    return o


def gamecam(kind, yaw_deg, tag, W=1920, H=1080, crop=(640, 420), scale=1):
    """Camara de juego: pitch 45, 10 m, fov vertical 60. kind: covered|open (losa central).
    yaw_deg: giro de Tento sobre Z (0 = mira a la camara, 180 = de espaldas)."""
    _world(strength=0.8)
    _cfg_eevee(W * scale, H * scale, samples=24)
    _add_sun()
    tops = {'covered': 0.05, 'open': 0.0}
    tiles = []
    for ix in (-1, 0, 1):
        for iy in (-1, 0, 1):
            k = kind if (ix == 0 and iy == 0) else 'covered'
            t = _load_tile(k)
            t.location = (ix * 2.0, iy * 2.0, -tops[k])   # cara superior en z=0
            tiles.append(t)
    # Tento sobre la losa central: se gira una copia de trabajo moviendo los objetos
    objs = tento_objects()
    old = [(o, o.matrix_world.copy()) for o in objs]
    R = Matrix.Rotation(math.radians(yaw_deg), 4, 'Z')
    for o in objs:
        o.matrix_world = R @ o.matrix_world
    cam = _add_cam('c_game', (0, -10 * math.cos(math.radians(45)), 10 * math.sin(math.radians(45))), (0, 0, 0), fov_deg=60)
    path = PREV + f'_tmp_game_{tag}.png'
    _render(cam, path)
    for o, m in old:
        o.matrix_world = m
    # recorte 1:1 alrededor del centro de la losa
    im = bpy.data.images.load(path)
    w, h = im.size
    a = np.empty(w * h * 4, dtype=np.float32)
    im.pixels.foreach_get(a)
    a = a.reshape(h, w, 4)
    bpy.data.images.remove(im)
    cw, ch = crop[0] * scale, crop[1] * scale
    cx, cy = w // 2, h // 2 + int(0.5 * 93.5 * scale)   # el personaje queda algo por encima del centro de la losa
    x0, y0 = cx - cw // 2, cy - ch // 2
    a2 = a[y0:y0 + ch, x0:x0 + cw].copy()
    out = PREV + f'T-021.1_gamecam_{tag}.png'
    im2 = bpy.data.images.new('_tmp_crop', cw, ch, alpha=True)
    im2.pixels.foreach_set(a2.ravel())
    im2.filepath_raw = out
    im2.file_format = 'PNG'
    im2.save()
    bpy.data.images.remove(im2)
    os.remove(path)
    for t in tiles:
        bpy.data.objects.remove(t, do_unlink=True)
    for o in list(_tmp_coll().objects):
        if o.name.startswith(('c_game', 'sun_tmp')):
            bpy.data.objects.remove(o, do_unlink=True)
    return out
