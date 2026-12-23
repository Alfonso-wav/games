# T-516: solo lectura. Rotacion (deg) y traslacion maximas respecto al reposo por hueso y accion, evaluando la pose.
import bpy, math
from mathutils import Quaternion
arm = bpy.data.objects['Tento_rig']
if not arm.animation_data: arm.animation_data_create()
watch = ['Neck', 'Head', 'snout', 'whisker_L', 'whisker_R', 'lid.L', 'lid.R']
sc = bpy.context.scene
print('fps', sc.render.fps)
for a in bpy.data.actions:
    arm.animation_data.action = a
    f0, f1 = int(a.frame_range[0]), int(a.frame_range[1])
    mx = {b: [0.0, 0.0, 0.0] for b in watch}  # rot deg max, loc max m, rot deg range-over-clip
    mn = {b: 999.0 for b in watch}
    for f in range(f0, f1 + 1):
        sc.frame_set(f)
        for b in watch:
            pb = arm.pose.bones[b]
            q = pb.rotation_quaternion.copy().normalized()
            ang = math.degrees(2 * math.acos(max(-1, min(1, abs(q.w)))))
            mx[b][0] = max(mx[b][0], ang)
            mx[b][1] = max(mx[b][1], pb.location.length)
    print(a.name, f0, f1, {b: f'{v[0]:.1f}deg/{v[1]*100:.1f}cm' for b, v in mx.items()})
