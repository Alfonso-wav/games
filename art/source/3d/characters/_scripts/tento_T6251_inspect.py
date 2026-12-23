"""T-625.1: inspecciona flag_throw (solo lectura): paso angular por frame de TODOS los huesos y salto de la punta del baston."""
import bpy, math
rig = bpy.data.objects["Tento_rig"]; pb = rig.pose.bones; sc = bpy.context.scene
act = bpy.data.actions["flag_throw"]
rig.animation_data.action = act; rig.animation_data.action_slot = act.slots[0]
M = rig.matrix_world
prev = {}; tip_prev = None; worst = {}
for f in range(0, 16):
    sc.frame_set(f); bpy.context.view_layer.update()
    big = []
    for b in pb:
        q = b.rotation_quaternion.copy()
        if b.name in prev:
            d = math.degrees(prev[b.name].rotation_difference(q).angle)
            if d > 20: big.append(f"{b.name}:{d:.0f}")
            worst[b.name] = max(worst.get(b.name, 0), d)
        prev[b.name] = q
    tip = M @ pb["stick"].tail
    j = (tip - tip_prev).length if tip_prev is not None else 0; tip_prev = tip.copy()
    print(f"f{f:2d} jump_tip={j:.3f} m  big>20deg: {big}")
print("worst per bone (>20):", {k: round(v) for k, v in worst.items() if v > 20})
