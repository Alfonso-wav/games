import bpy, bmesh, mathutils
print("SCENE", bpy.context.scene.unit_settings.scale_length, bpy.context.scene.render.fps)
for o in bpy.data.objects:
    tris = 0
    if o.type=='MESH':
        o.data.calc_loop_triangles(); tris=len(o.data.loop_triangles)
    print(o.name, o.type, o.parent.name if o.parent else None, tuple(round(x,4) for x in o.location), tuple(round(x,4) for x in o.dimensions), tris, [m.type for m in o.modifiers], [s.material.name if s.material else None for s in o.material_slots])
for a in bpy.data.actions: print("ACT", a.name)
arm=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
print(len(arm.data.bones))
for b in arm.data.bones:
    print(b.name, b.parent.name if b.parent else None, tuple(round(x*1000,1) for x in b.head_local), tuple(round(x*1000,1) for x in b.tail_local))
print("POSE", arm.animation_data.action.name if arm.animation_data else None)
