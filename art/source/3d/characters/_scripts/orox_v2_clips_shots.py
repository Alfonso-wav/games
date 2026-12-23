# T-174a - vistas laterales de walk y run de orox_v2.blend (Workbench, camara ortografica lateral) + posiciones de pantalla de la bola
# de cada pie. Blender SIN interfaz, no guarda el .blend:
#   blender.exe -b art/source/3d/characters/orox_v2.blend --python orox_v2_clips_shots.py -- <carpeta_salida>
# Salida: <carpeta>/<clip>_<frame>.png y <carpeta>/shots.json {"clip_frame": {"L": [px,py], "R": [...], "ground_y": py}}
# Luego orox_v2_clips_sheet.py marca contactos y arma la hoja con contact_sheet.py.
import bpy, sys, json, os
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

out = sys.argv[sys.argv.index("--") + 1]
os.makedirs(out, exist_ok=True)
SIZE = 420
sc = bpy.context.scene
arm = bpy.data.objects["Orox_rig"]
sc.render.engine = "BLENDER_WORKBENCH"
sc.render.resolution_x = sc.render.resolution_y = SIZE
sc.render.image_settings.file_format = "PNG"
sc.display.shading.light = "STUDIO"
sc.display.shading.color_type = "SINGLE"
sc.display.shading.single_color = (0.62, 0.63, 0.66)
sc.display.shading.show_cavity = False
sc.view_settings.view_transform = "Standard"
sc.world = sc.world or bpy.data.worlds.new("w")
sc.world.color = (0.55, 0.56, 0.6)
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam)
cam.data.type = "ORTHO"; cam.data.ortho_scale = 1.75
cam.location = (6.0, 0.0, 0.70); cam.rotation_euler = (1.5707963, 0, 1.5707963)   # mira a -X, +Z arriba; derecha de imagen = +Y (frente -Y a la izquierda)
sc.camera = cam
for o in bpy.data.objects:
    if o.name.endswith("_viz"): o.hide_render = True
dg0 = None
info = {}
PLAN = (("walk", (0, 4, 8, 12)), ("run", (0, 3, 6, 9)))
if "--extra" in sys.argv:    # vistas extra de diagnostico: reposo (sin accion) e idle en f0 y f45
    PLAN = (("rest", (0,)), ("idle", (0, 45)))
for clip, frames in PLAN:
    if clip == "rest":
        arm.animation_data.action = None
        for pb in arm.pose.bones:
            pb.rotation_mode = "QUATERNION"; pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0); pb.scale = (1, 1, 1)
    else:
        arm.animation_data.action = bpy.data.actions[clip]
    for f in frames:
        sc.frame_set(f)
        bpy.context.view_layer.update()
        key = f"{clip}_{f:02d}"
        sc.render.filepath = os.path.join(out, key + ".png")
        bpy.ops.render.render(write_still=True)
        def px(v):
            c = world_to_camera_view(sc, cam, v)
            return [round(c.x * SIZE, 1), round((1 - c.y) * SIZE, 1)]
        d = {}
        for s in "LR":
            pb = arm.pose.bones[f"toe_{s}"]
            d[s] = px(arm.matrix_world @ pb.head)
        d["ground_y"] = px(Vector((0, 0, 0)))[1]
        info[key] = d
json.dump(info, open(os.path.join(out, "shots.json"), "w"))
print("SHOTS", len(info))
