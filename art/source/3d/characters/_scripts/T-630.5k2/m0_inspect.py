# T-630.5k2 m0: inventario de clothes4 (objetos, tris, bbox en mm, materiales, huesos, acciones).
import bpy, sys
from mathutils import Vector
SRC = "./art/source/3d/characters/tiny_human_v3d_clothes4.blend"
bpy.ops.wm.open_mainfile(filepath=SRC)
M = 0.001
rig = bpy.data.objects['TinyHuman_body.rig']
print("[M] huesos", len(rig.data.bones), "acciones", [(a.name, tuple(a.frame_range)) for a in bpy.data.actions])
print("[M] rig loc", tuple(round(c/M, 2) for c in rig.location), "pose_position", rig.data.pose_position)
tot = 0
for o in sorted(bpy.data.objects, key=lambda o: o.name):
    if o.type != 'MESH':
        print("[M]", o.type, o.name); continue
    o.data.calc_loop_triangles(); t = len(o.data.loop_triangles); tot += t
    ws = [o.matrix_world @ v.co for v in o.data.vertices]
    mn = Vector((min(p.x for p in ws), min(p.y for p in ws), min(p.z for p in ws))); mx = Vector((max(p.x for p in ws), max(p.y for p in ws), max(p.z for p in ws)))
    print("[M] %-24s tris %6d verts %6d  min %s max %s  mats %s parent %s mods %s vg %d" % (o.name, t, len(o.data.vertices), tuple(round(c/M, 1) for c in mn), tuple(round(c/M, 1) for c in mx), [m.name for m in o.data.materials], o.parent.name if o.parent else None, [m.type for m in o.modifiers], len(o.vertex_groups)))
print("[M] total tris", tot)
