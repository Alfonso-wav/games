# T-391 renders de la hoja de contacto (headless): blender -b can_0417.blend --python can_0417_render.py -- <carpeta_salida>
import bpy, math, sys, os
from mathutils import Vector
out = sys.argv[sys.argv.index("--") + 1]
os.makedirs(out, exist_ok=True)
sc = bpy.context.scene
sc.render.engine = "CYCLES"
sc.cycles.device = "CPU"; sc.cycles.samples = 56; sc.cycles.use_denoising = True
sc.cycles.max_bounces = 6
sc.render.resolution_x = sc.render.resolution_y = 640
sc.render.image_settings.file_format = "PNG"
sc.view_settings.view_transform = "Filmic" if "Filmic" in [i.identifier for i in bpy.types.ColorManagedViewSettings.bl_rna.properties["view_transform"].enum_items] else "AgX"
sc.view_settings.look = "None"
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (0.006, 0.006, 0.008, 1); w.node_tree.nodes["Background"].inputs[1].default_value = 1.0
views = {  # nombre: (posicion camara, objetivo, lente mm)
    "1_tres_cuartos": (Vector((-0.22, -0.30, 0.20)), Vector((0, 0.005, 0.085)), 70),
    "2_perfil_tapa_asa": (Vector((0.42, 0.0, 0.10)), Vector((0, 0.01, 0.092)), 70),
    "3_cenital_interior": (Vector((0.0, -0.04, 0.42)), Vector((0, 0.005, 0.0)), 70),
    "4_detalle_0417": (Vector((0.0, -0.20, 0.066)), Vector((0, -0.0375, 0.058)), 70),
}
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam
lt = bpy.data.objects.new("luz", bpy.data.lights.new("luz", "POINT")); sc.collection.objects.link(lt)
lt.data.energy = 60; lt.data.color = (1.0, 0.70, 0.40); lt.data.shadow_soft_size = 0.02
fill = bpy.data.objects.new("relleno", bpy.data.lights.new("relleno", "POINT")); sc.collection.objects.link(fill)
fill.data.energy = 1.2; fill.data.color = (0.45, 0.55, 0.75)
for name, (pos, tgt, lens) in views.items():
    cam.location = pos; cam.data.lens = lens
    d = (tgt - pos).normalized(); cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    right = d.cross(Vector((0, 0, 1))).normalized() if abs(d.z) < 0.95 else Vector((1, 0, 0))
    up = right.cross(d).normalized()
    lt.location = pos - right * 0.14 + up * 0.14 - d * 0.0 + (tgt - pos).normalized() * 0.02   # arriba-izquierda de la camara
    fill.location = pos + right * 0.25 + up * 0.05
    if name.startswith("3"):
        lt.location = Vector((-0.10, -0.06, 0.20)); lt.data.energy = 25
    elif name.startswith("4"):
        lt.data.energy = 6
    else:
        lt.data.energy = 60
    sc.render.filepath = os.path.join(out, name + ".png")
    bpy.ops.render.render(write_still=True)
print("RENDER_OK")
