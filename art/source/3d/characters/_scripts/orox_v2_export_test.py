# T-174c - export de PRUEBA orox_v2 -> _export/orox_v2_rig_test.glb. No guarda el .blend. eye_test y walk_test NO entran (L-206: lista explicita).
# blender.exe -b orox_v2.blend --python orox_v2_export_test.py
import bpy, os
KEEP = {"idle", "walk", "run"}
arm = bpy.data.objects["Orox_rig"]
for a in list(bpy.data.actions):
    if a.name not in KEEP: bpy.data.actions.remove(a)
arm.animation_data.action = bpy.data.actions["idle"]
for o in bpy.data.objects:
    if o.name.endswith("_viz"): o.hide_viewport = True
    o.select_set(o is arm or (o.parent is arm and o.type == "MESH"))
GLB = r"./art/source/3d/characters/_export/orox_v2_rig_test.glb"
props = dict(filepath=GLB, export_format="GLB", export_yup=True, export_apply=False, use_selection=True, use_visible=True,
    export_skins=True, export_def_bones=False, export_morph=True, export_animations=True, export_animation_mode="ACTIONS",
    export_cameras=False, export_lights=False, export_materials="EXPORT", export_force_sampling=True, export_optimize_animation_size=False)
valid = bpy.ops.export_scene.gltf.get_rna_type().properties.keys()
bpy.ops.export_scene.gltf(**{k: v for k, v in props.items() if k in valid})
print("EXPORT", os.path.getsize(GLB))
