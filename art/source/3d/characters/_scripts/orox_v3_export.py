# T-209.5 (+b: UV2) - exporta orox_v3.blend -> glb del juego. NO guarda el .blend. Llamada aparte (L-021):
# blender.exe -b orox_v3.blend --python orox_v3_export.py -- <salida.glb>
# T-209.5c: chip_take/chip_mount salen de una COPIA temporal de v3 tras orox_v3_chip_clips.py (no se guarda el .blend de Paco).
# idle sale de v3; walk/run se anexan de orox_v2.blend (mismo rig de 36 huesos, D-048a: rig intacto; brief 5 reutiliza clips).
# Sin texturas embebidas (export_image_format NONE): los materiales se enlazan por nombre a .tres externos (use_external en el .import).
import bpy, os, sys
OUT = sys.argv[sys.argv.index("--") + 1]
V2 = r"./art/source/3d/characters/orox_v2.blend"
with bpy.data.libraries.load(V2, link=False) as (src, dst):
    dst.actions = [n for n in ("walk", "run") if n in src.actions]
bpy.context.scene.render.fps = 30; bpy.context.scene.render.fps_base = 1.0  # clips a 30 fps como v2 (idle 3 s)
# T-209.5b: UV2 = copia de UVMap (los atlas horneados AO/normal/lowfreq van a escala 1 en UV2; el tile va en UV1 con uv1_scale).
body = bpy.data.objects["Orox_body"]
if "UV2" not in body.data.uv_layers:
    src = body.data.uv_layers["UVMap"]; act = body.data.uv_layers.active
    u2 = body.data.uv_layers.new(name="UV2")
    for i, d in enumerate(src.data): u2.data[i].uv = d.uv
    body.data.uv_layers.active = act  # el activo (UVMap) sigue siendo UV1; UV2 queda segundo
arm = bpy.data.objects["Orox_rig"]
keep = {"idle", "walk", "run", "chip_take", "chip_mount"}  # T-209.5c: chip_* de T-273.2 (sin bucle: loop_mode 0 en el .import)
for a in list(bpy.data.actions):
    if a.name not in keep: bpy.data.actions.remove(a)
for a in bpy.data.actions: a.use_fake_user = True
arm.animation_data.action = bpy.data.actions["idle"]
for o in bpy.data.objects:
    if o.name.endswith("_viz"): o.hide_viewport = True
    o.select_set(o is arm or (o.parent is arm and o.type == "MESH"))
props = dict(filepath=OUT, export_format="GLB", export_yup=True, export_apply=False, use_selection=True, use_visible=True,
    export_skins=True, export_def_bones=False, export_morph=True, export_animations=True, export_animation_mode="ACTIONS",
    export_cameras=False, export_lights=False, export_materials="EXPORT", export_image_format="NONE",
    export_force_sampling=True, export_optimize_animation_size=False)
valid = bpy.ops.export_scene.gltf.get_rna_type().properties.keys()
bpy.ops.export_scene.gltf(**{k: v for k, v in props.items() if k in valid})
print("EXPORT", os.path.getsize(OUT), sorted(a.name for a in bpy.data.actions))
