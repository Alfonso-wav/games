# T-630.5k2 m30 sondeo: dedos en relaxed_pose_outfit, posiciones de pies y caderas en reposo.
import bpy, math
bpy.ops.wm.open_mainfile(filepath="C:/tmp5k2/p2.blend")
M = 0.001; D = bpy.data.objects; rig = D['TinyHuman_body.rig']; ad = rig.animation_data; P = rig.pose.bones; sc = bpy.context.scene
rig.data.pose_position = 'POSE'
for an in ('relaxed_pose_outfit', 'idle_pose'):
    ad.action = bpy.data.actions[an]; ad.action_slot = ad.action.slots[0]; sc.frame_set(1); bpy.context.view_layer.update()
    print("[Q] accion", an)
    for b in P:
        if any(k in b.name for k in ('thumb', 'index', 'middle', 'ring', 'pinky')) and b.name.endswith('_r'):
            ax, an_ = b.rotation_quaternion.to_axis_angle()
            print("[Q]  %-16s eje %s ang %.0f" % (b.name, tuple(round(c, 2) for c in ax), math.degrees(an_)))
ad.action = None
for b in P: b.rotation_quaternion = (1, 0, 0, 0); b.location = (0, 0, 0)
bpy.context.view_layer.update()
for n in ('thigh_l', 'thigh_r', 'calf_l', 'calf_r', 'foot_l', 'foot_r', 'ball_l', 'ball_r', 'upperarm_l', 'upperarm_r', 'lowerarm_l', 'lowerarm_r', 'hand_l', 'hand_r', 'clavicle_l', 'pelvis'):
    h = P[n].head; t = P[n].tail
    print("[Q] reposo %-11s head %s tail %s" % (n, tuple(round(c/M, 1) for c in h), tuple(round(c/M, 1) for c in t)))
print("[Q] huesos", len(rig.data.bones))
