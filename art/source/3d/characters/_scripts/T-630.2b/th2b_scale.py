# T-630.2b: imagen de escala en la casa real (house_interior.blend solo se lee: append, nunca se guarda).
# Humano y Tento de pie sobre el suelo del recibidor. Vista general + vista a ras de suelo.
import bpy, math, os
from mathutils import Vector
OUT = "C:/Users/usuario/humano_lab/work2/r6"; os.makedirs(OUT, exist_ok=True)
CH = "./art/source/3d/characters"
bpy.ops.wm.open_mainfile(filepath=CH + "/tiny_human_v0b.blend")
sc = bpy.context.scene
hum = [o for o in sc.objects]
def app(path):
    with bpy.data.libraries.load(path, link=False) as (s, d): d.objects = list(s.objects)
    r = [o for o in d.objects if o]
    for o in r: sc.collection.objects.link(o)
    return r
house = app("./art/source/3d/rooms/steampunk/house_interior.blend")
tento = app(CH + "/tento_v31_game.blend")
for o in tento:
    if "high" in o.name.lower(): o.hide_render = True; o.hide_viewport = True
tento = [o for o in tento if not o.hide_render]
bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get()
FX, FY = 1.6, -2.3
hit, loc, nor, idx, ob, mat = sc.ray_cast(dg, Vector((FX, FY, 3.0)), Vector((0, 0, -1)))
print("[SC] suelo", hit, loc, ob.name if ob else None, flush=True)
fz = loc.z
# Tento: z minimo evaluado
def zmin(objs):
    m = 1e9
    for o in objs:
        if o.type == 'MESH':
            oe = o.evaluated_get(dg)
            for v in oe.data.vertices: m = min(m, (oe.matrix_world @ v.co).z)
    return m
tz = zmin(tento); print("[SC] tento zmin", tz, flush=True)
for o in tento:
    if o.parent is None: o.location += Vector((FX, FY, fz - tz))
bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
pts = [o.evaluated_get(dg).matrix_world @ v.co for o in tento if o.type == 'MESH' for v in o.evaluated_get(dg).data.vertices]
mn = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts))); mx = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
print("[SC] tento bbox", tuple(round(c, 3) for c in mn), tuple(round(c, 3) for c in mx), flush=True)
# humano delante de Tento, a 0.40 m del frente (-Y), de pie en el suelo
HX, HY = FX - 0.10, mn.y - 0.35
hit2, loc2, *_ = sc.ray_cast(dg, Vector((HX, HY, 3.0)), Vector((0, 0, -1))); print("[SC] suelo humano", loc2.z, flush=True)
for o in hum:
    if o.parent is None: o.location += Vector((HX, HY, loc2.z))
bpy.context.view_layer.update()
sc.render.engine = 'CYCLES'; sc.cycles.samples = 96; sc.cycles.use_denoising = True; sc.cycles.device = 'GPU'
try:
    pr = bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type = 'OPTIX'; pr.get_devices()
    for d in pr.devices: d.use = True
except Exception as e: print(e)
def light(n, loc, e, col, size, tgt):
    d = bpy.data.lights.new(n, 'AREA'); d.energy = e; d.color = col; d.size = size
    o = bpy.data.objects.new(n, d); sc.collection.objects.link(o); o.location = loc
    o.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
tg = Vector((HX, HY, fz + 0.05))
light("hkey", (HX + 0.7, HY - 0.7, fz + 0.5), 60, (1.0, 0.745, 0.525), 0.3, tg)
light("hrim", (HX - 0.8, HY + 0.5, fz + 0.7), 50, (0.56, 0.67, 0.84), 0.5, tg)
light("gkey", (FX + 1.6, FY - 2.0, fz + 2.0), 500, (1.0, 0.745, 0.525), 0.8, Vector((FX, FY, fz + 0.7)))
light("grim", (FX - 1.8, FY + 1.0, fz + 2.2), 400, (0.56, 0.67, 0.84), 1.0, Vector((FX, FY, fz + 0.7)))
cd = bpy.data.cameras.new("c"); cam = bpy.data.objects.new("c", cd); sc.collection.objects.link(cam); sc.camera = cam
cd.clip_start = 0.002; cd.clip_end = 50
def shoot(name, loc, tgt, lens, rx, ry):
    cd.lens = lens; cam.location = loc; cam.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    sc.render.resolution_x = rx; sc.render.resolution_y = ry; sc.render.filepath = f"{OUT}/{name}.png"; sc.render.image_settings.file_format = 'PNG'
    bpy.ops.render.render(write_still=True); print("[SC] rendered", name, flush=True)
mid = Vector((FX, (FY + HY) / 2, fz + 0.62))
mid = Vector((FX - 0.4, (FY + HY) / 2 - 0.1, fz + 0.62))
if os.environ.get("TH_ONLY") != "floor": shoot("general", Vector((FX - 4.0, (FY + HY) / 2 - 0.1, fz + 0.50)), mid, 40, 2000, 1250)
# a ras de suelo: camara a la altura de sus ojos (~0.09 m), humano grande, Tento de fondo
if os.environ.get("TH_ONLY") != "general": shoot("floor", Vector((HX + 0.12, HY - 0.30, fz + 0.045)), Vector((HX - 0.015, HY, fz + 0.055)), 30, 2000, 1250)
print("[SC] OK")
