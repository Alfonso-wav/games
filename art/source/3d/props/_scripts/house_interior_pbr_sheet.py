"""T-628.3c/3f - hoja de contacto del interior PBR, renderizada DESDE EL .GLB REIMPORTADO (Cycles CPU, sin interfaz).
blender.exe -b --python house_interior_pbr_sheet.py -- [ruta.glb]   (por defecto el .glb temporal _t3f)
Cuatro vistas (recibidor, estudio, pasillo, dormitorio) a altura de ojo de Tento (suelo + 1.6 m, lente 20 mm).
T-628.3f: pasillo con luz propia dentro + dos recortes cercanos (suelo/zocalo y cama); compone la hoja 3x2 con PIL (python de sistema: SHEET_COMPOSE=1).
Luces: las 3 del .blend + una luz lateral rasante por vista (luz de prueba oscura y lateral) + relleno debil."""
import bpy, sys, math, os
from mathutils import Vector
ROOT = '.'
TMPD = ROOT + '/art/source/3d/_previews/T-628/_t3f'
GLB = sys.argv[sys.argv.index('--') + 1] if '--' in sys.argv and len(sys.argv) > sys.argv.index('--') + 1 else TMPD + '/house_interior_new.glb'
BLEND = ROOT + '/art/source/3d/rooms/steampunk/house_interior.blend'
OUT = ROOT + '/art/source/3d/_previews/T-628/interior_pbr_sheet_v2.png'
W, H, SAMPLES = 800, 600, 48
# (nombre, camara xy, objetivo xy, z para buscar el suelo, mirada: bajada en m)
VIEWS = [('recibidor', (4.6, -2.3), (-2.0, -2.6), 2.5, 0.25),
         ('estudio', (-1.0, 0.4), (-4.6, 2.8), 2.5, 0.2),
         ('pasillo', (0.8, 2.3), (0.9, -0.9), 5.5, 0.15),
         ('dormitorio', (-0.9, 0.5), (-3.8, 3.0), 5.5, 0.2),
         ('cerca_suelo', (-1.6, 1.0), (-3.0, 2.0), 5.5, 0.75, 0.5),
         ('cerca_cama', (-2.3, 1.5), (-3.8, 3.0), 5.5, 0.5, 1.0)]

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=GLB)
with bpy.data.libraries.load(BLEND, link=False) as (src, dst):
    dst.objects = [n for n in src.objects if n.endswith('_light')]
for o in dst.objects:
    if o:
        bpy.context.scene.collection.objects.link(o)
        print('LUZ', o.name, o.data.type, round(o.data.energy, 1), tuple(round(x, 2) for x in o.matrix_world.translation))
sc = bpy.context.scene
sc.render.engine = 'CYCLES'
sc.cycles.device = 'CPU'
sc.cycles.samples = SAMPLES
sc.cycles.use_denoising = True
sc.cycles.max_bounces = 6
sc.render.resolution_x, sc.render.resolution_y = W, H
sc.render.image_settings.file_format = 'PNG'
sc.view_settings.view_transform = 'AgX'
sc.view_settings.look = 'None'
sc.view_settings.exposure = 0.0
w = bpy.data.worlds.new('w'); w.use_nodes = True
w.node_tree.nodes['Background'].inputs[0].default_value = (.25, .27, .3, 1)
w.node_tree.nodes['Background'].inputs[1].default_value = 0.4
sc.world = w
cd = bpy.data.cameras.new('cam'); cd.lens = 20; cd.clip_start = .02
cam = bpy.data.objects.new('cam', cd); sc.collection.objects.link(cam); sc.camera = cam
ld = bpy.data.lights.new('lat', 'AREA'); ld.size = 1.2; ld.energy = 0
lat = bpy.data.objects.new('lat', ld); sc.collection.objects.link(lat)
fd = bpy.data.lights.new('fill', 'POINT'); fd.energy = 0; fd.shadow_soft_size = .4
fill = bpy.data.objects.new('fill', fd); sc.collection.objects.link(fill)
pd = bpy.data.lights.new('pas', 'POINT'); pd.energy = 0; pd.shadow_soft_size = .15
pas = bpy.data.objects.new('pas', pd); sc.collection.objects.link(pas)
dg = bpy.context.evaluated_depsgraph_get()


def look(ob, frm, to):
    d = Vector(to) - Vector(frm)
    ob.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()


tiles = []
ONLY = os.environ.get('SHEET_VIEWS')
for name, (cx, cy), (tx, ty), zs, drop, *eh in VIEWS:
    eh = eh[0] if eh else 1.6
    if ONLY and name not in ONLY.split(','):
        continue
    dg.update()
    hit, loc, nrm, idx, obj, mat = sc.ray_cast(dg, Vector((cx, cy, zs)), Vector((0, 0, -1)), distance=6)
    fz = loc.z if hit else zs - 2.3
    eye = Vector((cx, cy, fz + eh))
    cam.location = eye
    look(cam, eye, (tx, ty, fz + eh - drop))
    dirv = (Vector((tx, ty, 0)) - Vector((cx, cy, 0))).normalized()
    side = Vector((-dirv.y, dirv.x, 0))
    lat.location = eye + dirv * 1.6 + side * 1.6 + Vector((0, 0, 0.1))
    look(lat, lat.location, eye + dirv * 2.2 - side * 0.8 - Vector((0, 0, 0.6)))
    fill.location = eye - dirv * 0.6 + Vector((0, 0, 0.9))
    pas.location = (0.9, 0.9, fz + 2.2)
    gain = 1.0
    for passno in range(2):  # pasada 0: prueba rapida que mide la luminancia; pasada 1: final con la luz ajustada
        ld.energy = 450 * gain; fd.energy = 60 * gain; pd.energy = (200 * gain if name == 'pasillo' else 0)
        sc.cycles.samples = 12 if passno == 0 else SAMPLES
        sc.render.resolution_percentage = 40 if passno == 0 else 100
        sc.render.filepath = TMPD + '/_v_' + name + '.png'
        bpy.ops.render.render(write_still=True)
        im = bpy.data.images.load(sc.render.filepath)
        px = list(im.pixels)
        lum = sum(0.2126 * px[i] + 0.7152 * px[i + 1] + 0.0722 * px[i + 2] for i in range(0, len(px), 4)) / (len(px) // 4)
        bpy.data.images.remove(im)
        print('VISTA', name, 'pasada', passno, 'ganancia', round(gain, 2), 'suelo z', round(fz, 3), 'luminancia media', round(lum, 3))
        if passno == 0:
            gain = min(max(gain * (0.16 / max(lum, 1e-3)) ** 1.5, 0.25), 40)
    tiles.append(sc.render.filepath)
print('TILES', tiles)
if os.environ.get('SHEET_COMPOSE') == '1':
    from PIL import Image
    sh = Image.new('RGB', (3 * 640, 2 * 480))
    for i, t in enumerate(tiles):
        sh.paste(Image.open(t).convert('RGB').resize((640, 480)), ((i % 3) * 640, (i // 3) * 480))
    sh.save(OUT)
