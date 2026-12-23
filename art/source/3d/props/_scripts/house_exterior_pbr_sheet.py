"""T-628.3d / T-628.3h - hoja de contacto del exterior PBR, renderizada DESDE EL .GLB REIMPORTADO (Cycles CPU, sin interfaz).
blender.exe -b --python house_exterior_pbr_sheet.py -- [ruta.glb]   (por defecto el .glb de game/assets)
Cuatro vistas (3h): general de noche, porche y puerta a altura de Tento (1.7 m), esquina de ventana de cerca, zocalo con barro.
Variables: SHEET_OUT (png de la hoja; por defecto exterior_pbr_sheet_v2.png), SHEET_TMP (carpeta de las vistas), SHEET_VIEWS (filtro por nombre).
Luces: las del .blend (luna, relleno lunar, ventanas, fuegos) + una luz solar lateral y rasante de prueba cuya fuerza se ajusta
con una pasada rapida de 12 muestras para que la luminancia media quede ~0.15. Compone 2x2 con PIL (python de sistema: SHEET_COMPOSE=1)."""
import bpy, sys, os
from mathutils import Vector
ROOT = '.'
TMPD = os.environ.get('SHEET_TMP', 'C:/Users/usuario/AppData/Local/Temp/paco_t3d/sheet')
os.makedirs(TMPD, exist_ok=True)
GLB = sys.argv[sys.argv.index('--') + 1] if '--' in sys.argv and len(sys.argv) > sys.argv.index('--') + 1 else ROOT + '/game/assets/models/buildings/house_exterior.glb'
BLEND = ROOT + '/art/source/3d/buildings/steampunk/house_exterior.blend'
OUT = os.environ.get('SHEET_OUT', ROOT + '/art/source/3d/_previews/T-628/exterior_pbr_sheet_v2.png')
W, H, SAMPLES = 960, 640, int(os.environ.get('SHEET_SAMPLES', '48'))
# (nombre, camara, objetivo, lente, direccion horizontal de la luz de prueba desde el objetivo, elevacion grados)
VIEWS = [('general', (-24, -19, 1.7), (0.5, -2, 4.2), 28, (-1, -0.4), 14),
         ('porche_puerta', (-4.5, -9.5, 1.7), (-1.9, -4.3, 1.6), 24, (-1, -0.6), 18),
         ('ventana_esquina', (-6.3, -6.9, 5.9), (-4.0, -4.3, 5.5), 40, (-1, -0.7), 16),
         ('zocalo_barro', (-5.5, -8.5, 1.2), (-2.6, -4.6, 0.5), 28, (-1, -0.6), 14)]
ONLY = os.environ.get('SHEET_VIEWS')

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=GLB)
with bpy.data.libraries.load(BLEND, link=False) as (src, dst):
    dst.objects = [n for n in src.objects if n in ('moon', 'moon_fill', 'firebox', 'gaslamp') or n.startswith('w_')]
for o in dst.objects:
    if o:
        bpy.context.scene.collection.objects.link(o)
sc = bpy.context.scene
sc.render.engine = 'CYCLES'
sc.cycles.device = 'CPU'
sc.cycles.use_denoising = True
sc.cycles.max_bounces = 6
sc.render.resolution_x, sc.render.resolution_y = W, H
sc.render.image_settings.file_format = 'PNG'
sc.view_settings.view_transform = 'AgX'
w = bpy.data.worlds.new('w'); w.use_nodes = True
w.node_tree.nodes['Background'].inputs[0].default_value = (.12, .15, .22, 1)
w.node_tree.nodes['Background'].inputs[1].default_value = 0.35
sc.world = w
cd = bpy.data.cameras.new('cam'); cd.clip_start = .05; cd.clip_end = 600
cam = bpy.data.objects.new('cam', cd); sc.collection.objects.link(cam); sc.camera = cam
sd = bpy.data.lights.new('test', 'SUN'); sd.angle = 0.05; sd.color = (0.75, 0.85, 1.0)
sun = bpy.data.objects.new('test', sd); sc.collection.objects.link(sun)


def look(ob, frm, to):
    ob.rotation_euler = (Vector(to) - Vector(frm)).to_track_quat('-Z', 'Y').to_euler()


tiles = []
for name, eye, tgt, lens, hd, elev in VIEWS:
    if ONLY and name not in ONLY.split(','):
        continue
    cd.lens = lens
    cam.location = eye
    look(cam, eye, tgt)
    import math
    hv = Vector((hd[0], hd[1], 0)).normalized()
    sun.rotation_euler = (-hv * math.cos(math.radians(elev)) + Vector((0, 0, math.sin(math.radians(elev)))) ).to_track_quat('Z', 'Y').to_euler()
    # el sol apunta desde la direccion hv (elevada) hacia el objetivo: su -Z local debe ser -(hv*cos + z*sin)
    d = (hv * math.cos(math.radians(elev)) + Vector((0, 0, math.sin(math.radians(elev)))))
    sun.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
    gain = 1.0
    for passno in range(2):
        sd.energy = 1.2 * gain
        sc.cycles.samples = 12 if passno == 0 else SAMPLES
        sc.render.resolution_percentage = 40 if passno == 0 else 100
        sc.render.filepath = TMPD + '/_v_' + name + '.png'
        bpy.ops.render.render(write_still=True)
        im = bpy.data.images.load(sc.render.filepath)
        px = im.pixels[:]
        lum = sum(0.2126 * px[i] + 0.7152 * px[i + 1] + 0.0722 * px[i + 2] for i in range(0, len(px), 4)) / (len(px) // 4)
        bpy.data.images.remove(im)
        print('VISTA', name, 'pasada', passno, 'ganancia', round(gain, 2), 'luminancia', round(lum, 3))
        if passno == 0:
            gain = min(max(gain * (0.15 / max(lum, 1e-3)) ** 1.2, 0.2), 30)
    tiles.append(sc.render.filepath)
print('TILES', tiles)
if os.environ.get('SHEET_COMPOSE') == '1':
    from PIL import Image
    sh = Image.new('RGB', (2 * 800, 2 * 533))
    for i, t in enumerate(tiles):
        sh.paste(Image.open(t).convert('RGB').resize((800, 533)), ((i % 2) * 800, (i // 2) * 533))
    sh.save(OUT)
