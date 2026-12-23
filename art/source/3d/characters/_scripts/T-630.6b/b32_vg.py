import bpy
bpy.ops.wm.open_mainfile(filepath="./art/source/3d/characters/_scripts/T-630.6b/_work_A_pose.blend")
for o in bpy.data.objects:
    if o.type == 'MESH' and not o.name.startswith('v4'):
        n = sum(1 for v in o.data.vertices if v.groups)
        print("[V]", o.name, len(o.data.vertices), "vg", len(o.vertex_groups), "conpeso", n, [m.type for m in o.modifiers], [g.name for g in o.vertex_groups if "_l" in g.name.lower() or "L" == g.name[-1]])
