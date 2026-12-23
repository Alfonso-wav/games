import bpy, sys
from mathutils import Vector
bpy.ops.wm.open_mainfile(filepath="./art/source/3d/characters/tiny_human_v3d_clothes3.blend")
rig = bpy.data.objects['TinyHuman_body.rig']
print("[K] actions", [(a.name, a.frame_range[:]) for a in bpy.data.actions])
print("[K] bones", [b.name for b in rig.data.bones])
tr = lambda o: sum(len(p.vertices)-2 for p in o.data.polygons)
for o in bpy.data.objects:
    if o.type=='MESH':
        bb=[o.matrix_world@Vector(c) for c in o.bound_box]
        print("[K]", o.name, tr(o), len(o.data.vertices), "par", o.parent.name if o.parent else None, "mods", [m.type for m in o.modifiers], "vg", len(o.vertex_groups), "min", [round(min(v[i] for v in bb)*1000,2) for i in range(3)], "max", [round(max(v[i] for v in bb)*1000,2) for i in range(3)], "mats", [s.material.name for s in o.material_slots if s.material], "uv", [u.name for u in o.data.uv_layers])
ad = rig.animation_data
print("[K] act", ad.action.name if ad and ad.action else None, rig.data.pose_position)
for a in bpy.data.actions:
    print("[K]", a.name, [ (fc.data_path, fc.array_index) for l in a.layers for s in l.strips for cb in s.channelbags for fc in cb.fcurves][:6], sum(len(cb.fcurves) for l in a.layers for s in l.strips for cb in s.channelbags))
