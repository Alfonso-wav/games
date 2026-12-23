# T-630.6c10 a01: huesos y pose del rig (SOLO LECTURA).  blender -b --python a01_rig.py -- <blend>
import bpy, sys, math
a = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.open_mainfile(filepath=a[0])
rig = bpy.data.objects['TinyHuman_body.rig']
print('rig action', rig.animation_data.action.name if rig.animation_data and rig.animation_data.action else None, 'pose_position', rig.data.pose_position)
for pb in rig.pose.bones:
    m = rig.matrix_world @ pb.head; t = rig.matrix_world @ pb.tail
    print('%-16s par %-14s head %6.2f %6.2f %6.2f tail %6.2f %6.2f %6.2f | mode %s q %s e %s loc %s' % (pb.name, pb.parent.name if pb.parent else '-', *(m * 1000), *(t * 1000), pb.rotation_mode,
          tuple(round(x, 3) for x in pb.rotation_quaternion), tuple(round(math.degrees(x), 1) for x in pb.rotation_euler), tuple(round(x * 1000, 2) for x in pb.location)))
if rig.animation_data and rig.animation_data.action:
    ac = rig.animation_data.action
    try:
        fcs = list(ac.fcurves)
    except Exception:
        fcs = []
        for l in ac.layers:
            for s in l.strips:
                for cb in s.channelbags: fcs += list(cb.fcurves)
    print('fcurves', len(fcs), sorted(set(f.data_path.split('"')[1] for f in fcs if '"' in f.data_path))[:60])
