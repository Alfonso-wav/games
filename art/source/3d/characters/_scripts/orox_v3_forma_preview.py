# T-209.0 - render de prueba de las 3 variantes (frontal, 3/4, perfil) con luz oscura: rim fuerte + key baja.
# Uso: blender.exe -b orox_v3_forma.blend --python orox_v3_forma_preview.py -- OUTDIR [SAMPLES]
import bpy, sys, math
from mathutils import Vector
a = sys.argv[sys.argv.index("--") + 1:]; OUT = a[0]; SAMPLES = int(a[1]) if len(a) > 1 else 48
scn = bpy.context.scene
scn.render.engine = "CYCLES"; scn.cycles.samples = SAMPLES; scn.cycles.use_denoising = True; scn.cycles.device = "CPU"
scn.view_settings.view_transform = "AgX"; scn.render.resolution_x = 700; scn.render.resolution_y = 900
w = bpy.data.worlds.new("w"); w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (0.012, 0.012, 0.016, 1); scn.world = w
def area(name, loc, target, energy, col, size):
    l = bpy.data.lights.new(name, "AREA"); l.energy = energy; l.color = col; l.size = size
    o = bpy.data.objects.new(name, l); scn.collection.objects.link(o); o.location = loc
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); return o
cam_d = bpy.data.cameras.new("cam"); cam = bpy.data.objects.new("cam", cam_d); scn.collection.objects.link(cam); scn.camera = cam
cam_d.type = "ORTHO"; cam_d.ortho_scale = 1.15
T = Vector((0, -0.02, 0.97))
views = {"front": (0, -4), "q34": (math.radians(38), -4), "side": (math.radians(90), -4)}
for name in ("A", "B", "C"):
    for c in bpy.data.collections: c.hide_render = (c.name != name)
    for vn, (az, d) in views.items():
        for o in [o for o in scn.objects if o.type == "LIGHT"]: bpy.data.objects.remove(o)
        # camara orbita sobre el personaje; az>0 = hacia +X (lado izquierdo del personaje)
        loc = T + Vector((math.sin(az) * 4, -math.cos(az) * 4, 0.0)); cam.location = loc
        cam.rotation_euler = (T - loc).to_track_quat("-Z", "Y").to_euler()
        def pos(az2, dist, h): return T + Vector((math.sin(az2) * dist, -math.cos(az2) * dist, h))
        area("key", pos(az - math.radians(65), 3.0, 0.55), T, 170, (0.85, 0.9, 1.0), 2.0)      # key baja y lateral
        area("rim1", pos(az + math.radians(140), 3.0, 0.7), T, 650, (0.45, 0.72, 1.0), 2.5)   # rim frio trasero
        area("rim2", pos(az - math.radians(150), 3.0, 0.5), T, 300, (0.6, 0.8, 1.0), 2.0)
        area("fill", pos(az, 3.0, 0.0), T, 10, (1, 1, 1), 6.0)
        scn.render.filepath = f"{OUT}/{name}_{vn}.png"; bpy.ops.render.render(write_still=True); print("RENDER", name, vn, flush=True)
