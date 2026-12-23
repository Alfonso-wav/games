# Tento v2 (direccion A) - T-021.A1b - paso 3: capturas de revision.
# turnaround en color y matcap (4 x 600 = 2400 px), camara de juego (45 grados, 10 m, fov 60) de
# espaldas, 3/4 delantero y 3/4 trasero sobre losa tapada y destapada a 640 y 1280 px, primeros planos
# de la cara, wireframe del hombro y medida en pixeles de las banderitas.
# Lo temporal va en la coleccion `_preview_tmp` y se borra al acabar (cleanup_preview).
import bpy, math, os
import numpy as np
from mathutils import Vector, Matrix

PREV = r"./art/source/3d/_previews/tento_v2/"
TILE_DIR = r"./art/source/3d/board/"
TMP = '_preview_tmp'
PFX = 'T-021.A1b_'


def _tmp_coll():
    c = bpy.data.collections.get(TMP) or bpy.data.collections.new(TMP)
    if c.name not in bpy.context.scene.collection.children:
        bpy.context.scene.collection.children.link(c)
    return c


def _look_at(obj, target):
    d = Vector(target) - obj.location
    obj.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()


def _add_cam(name, loc, target, ortho=None, fov_deg=None):
    cd = bpy.data.cameras.new(name)
    cam = bpy.data.objects.new(name, cd)
    _tmp_coll().objects.link(cam)
    cam.location = loc
    if ortho:
        cd.type = 'ORTHO'; cd.ortho_scale = ortho
    else:
        cd.sensor_fit = 'VERTICAL'; cd.angle = math.radians(fov_deg)
    cd.clip_start, cd.clip_end = 0.05, 100
    _look_at(cam, target)
    return cam


def _add_sun():
    ld = bpy.data.lights.new('sun_tmp', 'SUN')
    ld.energy = 3.0; ld.angle = math.radians(18)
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
    for eng in ('BLENDER_EEVEE', 'BLENDER_EEVEE_NEXT'):
        try:
            sc.render.engine = eng; break
        except TypeError:
            pass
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


def _cfg_workbench(w, h, light='MATCAP', color='SINGLE'):
    sc = bpy.context.scene
    sc.render.engine = 'BLENDER_WORKBENCH'
    sc.render.resolution_x, sc.render.resolution_y = w, h
    sc.render.resolution_percentage = 100
    sh = sc.display.shading
    sh.light = light
    if light == 'MATCAP':
        sh.studio_light = 'basic_side.exr'
    sh.color_type = color
    sh.single_color = (0.82, 0.82, 0.82)
    sh.show_cavity = False; sh.show_shadows = False; sh.show_object_outline = False
    sc.display.render_aa = '8'
    sc.view_settings.view_transform = 'Standard'
    sc.render.film_transparent = False
    sc.render.image_settings.file_format = 'PNG'


def _render(cam, path):
    sc = bpy.context.scene
    sc.camera = cam
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)
    return path


def tento_objects():
    return [o for o in bpy.data.objects if o.name.startswith('tento_') and o.type == 'MESH']


def _clear_cams():
    for o in list(_tmp_coll().objects):
        if o.type in ('CAMERA', 'LIGHT'):
            bpy.data.objects.remove(o, do_unlink=True)


def cleanup_preview():
    c = bpy.data.collections.get(TMP)
    if c:
        for o in list(c.objects):
            bpy.data.objects.remove(o, do_unlink=True)
        bpy.data.collections.remove(c)
    for ob in list(bpy.data.objects):
        if ob.name.startswith('tile_'):
            bpy.data.objects.remove(ob, do_unlink=True)
    for coll in (bpy.data.cameras, bpy.data.lights):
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


def _load_px(path):
    im = bpy.data.images.load(path)
    w, h = im.size
    a = np.empty(w * h * 4, dtype=np.float32)
    im.pixels.foreach_get(a)
    bpy.data.images.remove(im)
    return a.reshape(h, w, 4)


def _save_px(a, out):
    h, w = a.shape[:2]
    im = bpy.data.images.new('_tmp_save', w, h, alpha=True)
    im.pixels.foreach_set(a.ravel())
    im.filepath_raw = out
    im.file_format = 'PNG'
    im.save()
    bpy.data.images.remove(im)


def _stitch(paths, out):
    big = np.concatenate([_load_px(p) for p in paths], axis=1)
    _save_px(big, out)
    for p in paths:
        os.remove(p)


def turnaround(mode='color', pw=600, ph=760):
    _world()
    if mode == 'color':
        _cfg_eevee(pw, ph); _add_sun()
    else:
        _cfg_workbench(pw, ph)
    tgt = (0, 0, 0.75)
    cams = [('front', _add_cam('c_front', (0, -8, 0.75), tgt, ortho=1.95)),
            ('side', _add_cam('c_side', (8, 0, 0.75), tgt, ortho=1.95)),
            ('back', _add_cam('c_back', (0, 8, 0.75), tgt, ortho=1.95)),
            ('34', _add_cam('c_34', (3.0, -3.6, 2.2), (0, 0, 0.72), fov_deg=26))]
    paths = [_render(c, PREV + f'_tmp_ta_{n}.png') for n, c in cams]
    _stitch(paths, PREV + f'{PFX}turnaround_{mode}.png')
    _clear_cams()


def _load_tile(kind):
    n = 'tile_' + kind
    with bpy.data.libraries.load(TILE_DIR + n + '.blend', link=False) as (a, b):
        b.objects = [n]
    o = b.objects[0]
    _tmp_coll().objects.link(o)
    return o


class Yaw:
    """Gira a Tento sobre Z (0 = mira a la camara de juego, 180 = de espaldas) y lo devuelve al salir."""
    def __init__(self, deg):
        self.deg = deg
    def __enter__(self):
        self.old = [(o, o.matrix_world.copy()) for o in tento_objects()]
        R = Matrix.Rotation(math.radians(self.deg), 4, 'Z')
        for o, m in self.old:
            o.matrix_world = R @ m
    def __exit__(self, *a):
        for o, m in self.old:
            o.matrix_world = m


GAME_CAM = (0, -10 * math.cos(math.radians(45)), 10 * math.sin(math.radians(45)))


def _tiles(kind):
    tops = {'covered': 0.05, 'open': 0.0}
    out = []
    for ix in (-1, 0, 1):
        for iy in (-1, 0, 1):
            k = kind if (ix == 0 and iy == 0) else 'covered'
            t = _load_tile(k)
            t.location = (ix * 2.0, iy * 2.0, -tops[k])
            out.append(t)
    return out


def gamecam(kind, yaw_deg, tag, W=1920, H=1080, crop=(640, 420), scale=1, keep_full=False):
    """Camara de juego: pitch 45, 10 m al centro de la losa, fov vertical 60. Recorte centrado en Tento."""
    _world(strength=0.8)
    _cfg_eevee(W * scale, H * scale, samples=24)
    _add_sun()
    tiles = _tiles(kind)
    cam = _add_cam('c_game', GAME_CAM, (0, 0, 0), fov_deg=60)
    path = PREV + f'_tmp_game_{tag}.png'
    with Yaw(yaw_deg):
        _render(cam, path)
    a = _load_px(path)
    os.remove(path)
    h, w = a.shape[:2]
    cw, ch = crop[0] * scale, crop[1] * scale
    cx, cy = w // 2, h // 2 + int(0.5 * 93.5 * scale)
    x0, y0 = cx - cw // 2, cy - ch // 2
    out = PREV + f'{PFX}gamecam_{tag}.png'
    _save_px(a[y0:y0 + ch, x0:x0 + cw].copy(), out)
    for t in tiles:
        bpy.data.objects.remove(t, do_unlink=True)
    _clear_cams()
    return out


def gamecam_face(kind, yaw_deg, tag, H=512, W=640):
    """Primer plano de la cara desde la posicion de la camara de juego (mismo punto de vista, teleobjetivo)."""
    _world(strength=0.8)
    _cfg_eevee(W, H, samples=32)
    _add_sun()
    tiles = _tiles(kind)
    with Yaw(yaw_deg):
        head = Matrix.Rotation(math.radians(yaw_deg), 4, 'Z') @ Vector((0, -0.12, 1.12))
        d = (head - Vector(GAME_CAM)).length
        fov = 2 * math.degrees(math.atan(0.36 / d))
        cam = _add_cam('c_face', GAME_CAM, head, fov_deg=fov)
        _render(cam, PREV + f'{PFX}face_gamecam_{tag}.png')
    for t in tiles:
        bpy.data.objects.remove(t, do_unlink=True)
    _clear_cams()


def face_closeups(H=512):
    _world()
    _cfg_eevee(H, H, samples=32)
    _add_sun()
    tgt = (0, -0.16, 1.11)
    c1 = _add_cam('c_ff', (0, -6, 1.13), tgt, ortho=0.62)
    c2 = _add_cam('c_f34', (2.6, -3.6, 1.7), tgt, fov_deg=8.5)
    p = [_render(c1, PREV + '_tmp_ff.png'), _render(c2, PREV + '_tmp_f34.png')]
    _stitch(p, PREV + f'{PFX}face_closeup_color.png')
    _clear_cams()


def shoulder_wire(W=700, H=700):
    """Hombro izquierdo en alambre (frente y espalda): copia del cuerpo con Wireframe sobre el cuerpo gris."""
    body = bpy.data.objects['tento_body']
    wire = bpy.data.objects.new('_wire', body.data)
    _tmp_coll().objects.link(wire)
    m = wire.modifiers.new('W', 'WIREFRAME')
    m.thickness = 0.0022; m.use_replace = True; m.use_even_offset = True
    mat = bpy.data.materials.get('_wire_mat') or bpy.data.materials.new('_wire_mat')
    mat.diffuse_color = (0.02, 0.02, 0.02, 1)
    wire.data = body.data.copy()
    wire.data.materials.clear(); wire.data.materials.append(mat)
    hidden = []
    for o in tento_objects():
        if o.name != 'tento_body' and not o.hide_render:
            o.hide_render = True; hidden.append(o)
    _world((0.30, 0.30, 0.32), 1.0)
    _cfg_workbench(W, H, light='STUDIO', color='MATERIAL')
    for mt in body.data.materials:
        mt['_dc'] = list(mt.diffuse_color)
        mt.diffuse_color = (0.75, 0.75, 0.75, 1)
    tgt = (0.24, 0, 0.70)
    cams = [_add_cam('c_wf', (0.30, -3, 0.85), tgt, ortho=0.62), _add_cam('c_wb', (0.30, 3, 0.85), tgt, ortho=0.62),
            _add_cam('c_wu', (0.6, -0.4, 0.25), (0.25, 0.0, 0.66), fov_deg=50)]
    p = [_render(c, PREV + f'_tmp_w{i}.png') for i, c in enumerate(cams)]
    _stitch(p, PREV + f'{PFX}wire_shoulder.png')
    for mt in body.data.materials:
        mt.diffuse_color = mt['_dc']; del mt['_dc']
    for o in hidden:
        o.hide_render = False
    me = wire.data
    bpy.data.objects.remove(wire, do_unlink=True); bpy.data.meshes.remove(me)
    _clear_cams()


def flag_pixels(kind='covered', yaw_deg=180, W=1920, H=1080, crop=(640, 420)):
    """Mide en pixeles las banderitas en la captura de espaldas: tinte la tela de verde puro (emision),
    renderiza el mismo plano y cuenta las manchas visibles (con oclusion)."""
    mat = bpy.data.materials['pal_flag_cloth']
    nt = mat.node_tree
    b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    old = tuple(b.inputs['Base Color'].default_value)
    em_in = b.inputs.get('Emission Color') or b.inputs.get('Emission')
    old_em = tuple(em_in.default_value); old_es = b.inputs['Emission Strength'].default_value
    b.inputs['Base Color'].default_value = (0, 1, 0, 1)
    em_in.default_value = (0, 1, 0, 1); b.inputs['Emission Strength'].default_value = 5.0
    try:
        out = gamecam(kind, yaw_deg, '_mask_tmp', W, H, crop)
    finally:
        b.inputs['Base Color'].default_value = old
        em_in.default_value = old_em; b.inputs['Emission Strength'].default_value = old_es
    a = _load_px(out)
    os.remove(out)
    m = (a[..., 1] > 0.6) & (a[..., 0] < 0.45) & (a[..., 2] < 0.45)
    h, w = m.shape
    seen = np.zeros_like(m)
    comps = []
    for y in range(h):
        for x in range(w):
            if m[y, x] and not seen[y, x]:
                st = [(y, x)]; seen[y, x] = True; pts = []
                while st:
                    cy, cx = st.pop(); pts.append((cy, cx))
                    for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                        ny, nx = cy + dy, cx + dx
                        if 0 <= ny < h and 0 <= nx < w and m[ny, nx] and not seen[ny, nx]:
                            seen[ny, nx] = True; st.append((ny, nx))
                ys = [p[0] for p in pts]; xs = [p[1] for p in pts]
                comps.append(dict(px=len(pts), h=max(ys) - min(ys) + 1, w=max(xs) - min(xs) + 1,
                                  x=(min(xs), max(xs)), y=(h - 1 - max(ys), h - 1 - min(ys))))
    comps.sort(key=lambda c: -c['px'])
    return comps
