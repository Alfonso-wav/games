# T-630.6c20 x20: exporta tiny_human_v8 a glb en reposo, en memoria (NO guarda el .blend). Selecciona armature + todas las mallas visibles
# en render (sueltas o hijas) + el socket de la barrena; excluye hair_cards_full (oculta en render). export_apply aplica modificadores (Solidify)
# salvo el Armature. blender -b --python x20_export.py -- <v8.blend> <out.glb>
import sys, bpy
a = sys.argv[sys.argv.index('--') + 1:]; bpy.ops.wm.open_mainfile(filepath=a[0]); OUT = a[1]
rig = bpy.data.objects['TinyHuman_body.rig']
if rig.animation_data: rig.animation_data.action = None
for pb in rig.pose.bones: pb.location = (0, 0, 0); pb.rotation_quaternion = (1, 0, 0, 0); pb.rotation_euler = (0, 0, 0); pb.scale = (1, 1, 1)
rig.data.pose_position = 'REST'; bpy.context.view_layer.update()
bpy.ops.object.select_all(action='DESELECT') if bpy.context.object else None
inc, exc = [], []
dg = bpy.context.evaluated_depsgraph_get(); tris = 0
for o in bpy.data.objects:
    ok = False
    if o is rig or o.name == 'barrena_socket': ok = True
    elif o.type == 'MESH' and not o.hide_render and o.name != 'hair_cards_full': ok = True
    if o.type in ('LIGHT', 'CAMERA'): ok = False
    (inc if ok else exc).append(o)
for o in bpy.data.objects: o.select_set(False)
for o in inc:
    o.hide_set(False); o.hide_viewport = False; o.select_set(True)
bpy.context.view_layer.objects.active = rig
meshes = [o for o in inc if o.type == 'MESH']
for o in meshes:
    eo = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = eo.to_mesh(); me.calc_loop_triangles(); tris += len(me.loop_triangles); eo.to_mesh_clear()
print('[X] incluidos: mallas', len(meshes), 'tris evaluados', tris, '| excluidos', [(o.name, o.type) for o in exc][:14])
bpy.ops.export_scene.gltf(filepath=OUT, export_format='GLB', use_selection=True, export_apply=True, export_skins=True, export_animations=False, export_yup=True,
                          export_materials='EXPORT', export_image_format='AUTO', export_cameras=False, export_lights=False, export_extras=False, export_texcoords=True, export_normals=True)
import os; print('[X] glb', OUT, os.path.getsize(OUT) // 1024, 'KB (no se guarda el .blend)')
