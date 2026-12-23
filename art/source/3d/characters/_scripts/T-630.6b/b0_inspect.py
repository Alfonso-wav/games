# T-630.6b b0: inspecciona tiny_human_v3d.blend: objetos, bboxes (mm), huesos clave, acciones, materiales
import bpy, sys
from mathutils import Vector
bpy.ops.wm.open_mainfile(filepath="./art/source/3d/characters/tiny_human_v3d.blend")
sc = bpy.context.scene
print("[I] unidad", sc.unit_settings.scale_length, "frame", sc.frame_current)
print("[I] actions", [(a.name, tuple(a.frame_range)) for a in bpy.data.actions])
rig = [o for o in bpy.data.objects if o.type == 'ARMATURE']
for r in rig:
    print("[I] rig", r.name, "loc", tuple(r.location), "huesos", len(r.data.bones), "pose_position", r.data.pose_position, "act", r.animation_data.action.name if r.animation_data and r.animation_data.action else None)
dg = bpy.context.evaluated_depsgraph_get()
tot = 0
for o in sorted(bpy.data.objects, key=lambda o: o.name):
    if o.type != 'MESH': print("[I]", o.name, o.type, tuple(round(c, 4) for c in o.location)); continue
    oe = o.evaluated_get(dg); me = oe.to_mesh()
    pts = [oe.matrix_world @ v.co for v in me.vertices]
    tr = sum(len(p.vertices) - 2 for p in me.polygons)
    tot += tr
    if pts:
        mn = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts))); mx = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
        print("[I]", o.name, "tris", tr, "par", o.parent.name if o.parent else None, "mods", [m.type for m in o.modifiers], "mat", [m.name for m in o.data.materials][:3],
              "min", tuple(round(c * 1000, 1) for c in mn), "max", tuple(round(c * 1000, 1) for c in mx))
    oe.to_mesh_clear()
print("[I] total tris", tot)
if rig:
    r = rig[0]
    for b in r.pose.bones:
        h = r.matrix_world @ b.head; t = r.matrix_world @ b.tail
        print("[B]", b.name, "par", b.parent.name if b.parent else None, "head", tuple(round(c * 1000, 1) for c in h), "tail", tuple(round(c * 1000, 1) for c in t))
print("[I] colecciones", [(c.name, len(c.objects)) for c in bpy.data.collections])
print("[I] materiales", [(m.name, m.users) for m in bpy.data.materials])
