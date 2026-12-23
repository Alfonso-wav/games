# T-165b - exporta idle/walk/run de orox_block_anim.blend a orox_block_rig.glb (llamada aparte, L-021).
import bpy, os
arm = bpy.data.objects["Orox_rig"]
clips = {"idle": 90, "walk": 16, "run": 12}
for a in list(bpy.data.actions):
    if a.name not in clips: bpy.data.actions.remove(a)
arm.animation_data.action = bpy.data.actions["idle"]
for o in bpy.data.objects:
    if o.name.endswith("_viz"): o.hide_viewport = True
    o.select_set(o is arm or o.parent is arm and o.type in ("MESH",))
GLB = r"./art/source/3d/characters/orox_block_rig_t165b.glb"
props = dict(filepath=GLB, export_format="GLB", export_yup=True, export_apply=False, use_selection=True, use_visible=True,
    export_skins=True, export_def_bones=False, export_animations=True, export_animation_mode="ACTIONS",
    export_cameras=False, export_lights=False, export_materials="EXPORT", export_force_sampling=True, export_optimize_animation_size=False)
valid = bpy.ops.export_scene.gltf.get_rna_type().properties.keys()
bpy.ops.export_scene.gltf(**{k: v for k, v in props.items() if k in valid})
print("EXPORT", os.path.getsize(GLB))
