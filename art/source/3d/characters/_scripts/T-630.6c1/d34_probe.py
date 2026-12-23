# T-630.6c1 d34: de quien son los lazos claros en la pose de uso (solo lectura)
import sys, os, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from rlib import *
bpy.ops.wm.open_mainfile(filepath="./art/source/3d/characters/tiny_human_v4_common.blend")
rig = bpy.data.objects['TinyHuman_body.rig']
M = json.load(open("C:/tmp/c1/pose_uso.json"))
if rig.animation_data: rig.animation_data.action = None
rig.data.pose_position = 'POSE'
def depth(b):
    n = 0
    while b.parent: b = b.parent; n += 1
    return n
for pb in sorted(rig.pose.bones, key=lambda p: depth(p)):
    pb.matrix = Matrix(M[pb.name]); bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get()
for o in bpy.data.objects:
    if o.type != 'MESH': continue
    oe = o.evaluated_get(dg); me = oe.to_mesh()
    pts = [oe.matrix_world @ v.co for v in me.vertices]
    sel = [p for p in pts if p.x < -2 * MM and p.y < -8 * MM and 40 * MM < p.z < 66 * MM]
    if sel:
        print("[Q]", o.name, len(sel), "mats", [m.name for m in o.data.materials if m],
              "x", round(min(p.x for p in sel) / MM, 1), round(max(p.x for p in sel) / MM, 1),
              "y", round(min(p.y for p in sel) / MM, 1), round(max(p.y for p in sel) / MM, 1))
    oe.to_mesh_clear()
