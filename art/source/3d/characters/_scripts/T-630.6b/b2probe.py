import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rlib import *
bpy.ops.wm.open_mainfile(filepath=os.path.join(os.path.dirname(os.path.abspath(__file__)), '_work_common.blend'))
body = bpy.data.objects['TinyHuman_body']
dg = bpy.context.evaluated_depsgraph_get()
oe = body.evaluated_get(dg); me = oe.to_mesh()
pts = [oe.matrix_world @ v.co * 1000 for v in me.vertices]
hp = [p for p in pts if p.z > 86]
print("[P] head bbox", [round(min(getattr(p, a) for p in hp), 1) for a in 'xyz'], [round(max(getattr(p, a) for p in hp), 1) for a in 'xyz'])
for z in (80, 84, 88, 92, 96, 99):
    ps = [p for p in pts if abs(p.z - z) < 1.0 and p.z > 78]
    if ps: print("[P] z", z, "x", round(min(p.x for p in ps), 1), round(max(p.x for p in ps), 1), "y", round(min(p.y for p in ps), 1), round(max(p.y for p in ps), 1))
rig = bpy.data.objects['TinyHuman_body.rig']
for b in rig.pose.bones:
    if any(k in b.name for k in ('hand', 'index', 'middle', 'thumb', 'lowerarm', 'upperarm', 'neck', 'head', 'spine_03', 'clavicle')) and b.name.endswith(('_l', '_r', 'l_01', 'l_02', 'head', 'neck_01', 'spine_03', '_01', '_02', '_03')) :
        h = rig.matrix_world @ b.head * 1000; t = rig.matrix_world @ b.tail * 1000
        print("[P]", b.name, tuple(round(c, 1) for c in h), tuple(round(c, 1) for c in t))
for o in bpy.data.objects:
    if o.type == 'MESH' and o.name.startswith(('v4_', 'outfit', 'equip')):
        pass
tr = bvh_of([coraza for coraza in [bpy.data.objects['v4_coraza']]])[0]
for z in (55, 62, 70, 78):
    d, p = ray(tr, Vector((0, 40, z)), Vector((0, -1, 0)), 80)
    d2, p2 = ray(tr, Vector((0, -40, z)), Vector((0, 1, 0)), 80)
    print("[P] coraza z", z, "back y", round(p.y, 1) if p is not None else None, "front y", round(p2.y, 1) if p2 is not None else None)
