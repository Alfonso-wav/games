# tento_v2_A4_02_grip.py - T-021.A4: brazo derecho con IK + vara agarrada, pose `pose_idle_grip`. Blender 5.3. Yumiko Abad.
#   exec(open(r"./art/source/3d/characters/_scripts/tento_v2_A4_02_grip.py", encoding="utf-8").read())
#   build_idle_grip()      # crea la accion pose_idle_grip (1 clave en f1, fake user) y devuelve las medidas
#   measure_grip()         # medidas de la pose cargada (punta, inclinacion, mano, tapon)
# Convenciones (verificadas con A3v): el hueso `stick` cuelga de RightHand con la cabeza en el agarre (0,07 m de la muneca,
# eje -X de la mano), cola hacia la punta, roll 0. En reposo la vara atraviesa el centro de la pala en vertical, asi que
# con la mano girada solo sobre Z (+ una inclinacion) la vara no necesita ni giro ni location propios: `stick` queda a 0.
import bpy, math
import numpy as np
from mathutils import Vector, Matrix

exec(open(r"./art/source/3d/characters/_scripts/tento_v2_A3_03_poses.py", encoding="utf-8").read())

L_UP, L_LO = 0.14, 0.115          # humero y antebrazo (cabeza a cabeza)
GRIP_OFF = 0.07                   # muneca -> centro de la pala (donde esta la cabeza de `stick`)
STICK_LEN, STICK_GRIP = 1.5, 0.55  # largo de la vara y distancia punta -> agarre


def arm_absolute(arm, side, S, W, hand_R, pole):
    """Brazo `side` ('Left'/'Right') con IK de 2 huesos: hombro S -> muneca W (ejes del armature). hand_R: Matrix3 de la mano
    respecto al reposo (giro del armature). pole: hacia donde apunta el codo. Devuelve {hueso: Matrix3 absoluta}."""
    S, W, pole = Vector(S), Vector(W), Vector(pole)
    sg = 1 if side == "Left" else -1
    v = W - S
    D = max(1e-5, min(v.length, (L_UP + L_LO) * 0.9995))
    u = v.normalized()
    x = (L_UP ** 2 - L_LO ** 2 + D * D) / (2 * D)
    h = math.sqrt(max(L_UP ** 2 - x * x, 0.0))
    p = pole - pole.dot(u) * u
    p = p.normalized() if p.length > 1e-6 else Vector((0, 1, 0))
    E_ = S + u * x + p * h
    A_ = S + u * D
    n = u.cross(-p).normalized()                      # normal del plano de flexion (eje de bisagra del codo)
    ref = _aim_matrix((sg, 0, 0), (0, 0, 1))
    out = {}
    for bn, ydir in ((side + "UpperArm", E_ - S), (side + "LowerArm", A_ - E_)):
        Rr = arm.data.bones[bn].matrix_local.to_3x3()
        out[bn] = _aim_matrix(ydir, n) @ ref.inverted() @ Rr
    out[side + "Hand"] = hand_R @ arm.data.bones[side + "Hand"].matrix_local.to_3x3()
    return out, E_, A_


def hand_rotation(u, yaw_deg):
    """Giro de la mano respecto al reposo (T-pose) para que la vara quede en la direccion u (punta->agarre): primero yaw sobre Z
    (hacia donde apunta la pala) y despues la inclinacion que lleva -Z a -u."""
    Rz_ = Matrix.Rotation(math.radians(yaw_deg), 3, "Z")
    tilt = Vector((0, 0, -1)).rotation_difference(-Vector(u).normalized()).to_matrix()
    return tilt @ Rz_


def stick_grip_point(T, u, g=STICK_GRIP):
    return Vector(T) + Vector(u).normalized() * g


def pose_with_grip(deltas, offsets, legs, grip, scales=None, keyframe=None, arm=None, left_extra=None):
    """Pose completa con la vara en la mano derecha.
    grip = dict(G=agarre (mundo) o G_chest=agarre en ejes del hueso Chest, u=direccion punta->agarre (mundo),
                yaw=giro de la pala sobre Z en grados, pole=direccion del codo).
    Primero el torso (para conocer hombro y pecho), luego IK de piernas y del brazo derecho."""
    arm = arm or arm_obj()
    deltas = dict(deltas)
    pose_deltas(arm, deltas, offsets, None, scales)
    absolute, info = {}, {}
    for side, (ankle, fdeg) in (legs or {}).items():
        Hh = arm.pose.bones[side + "UpperLeg"].head.copy()
        ab, K, A = leg_absolute(arm, side, Hh, Vector(ankle), fdeg)
        absolute.update(ab); info[side] = (Hh, K, A)
    if "G_fn" in grip:               # agarre calculado sobre el torso ya posado (p. ej. anclado a Spine)
        G = Vector(grip["G_fn"](arm))
    else:
        G = Vector(grip["G"])
    u = Vector(grip["u"]).normalized()
    Rh = hand_rotation(u, grip.get("yaw", 100.0))
    W = G + Rh @ Vector((GRIP_OFF, 0, 0))
    S = arm.pose.bones["RightUpperArm"].head.copy()
    ab, E_, A_ = arm_absolute(arm, "Right", S, W, Rh, grip.get("pole", (-0.6, 1.0, 0.0)))
    absolute.update(ab)
    pose_deltas(arm, deltas, offsets, keyframe, scales, absolute)
    bpy.context.view_layer.update()
    info["grip"] = (G, W, E_, A_, u)
    return info


def stick_ends():
    """(punta, agarre/cabeza, tapon) de la vara en mundo (huesos: cabeza = agarre, cola = punta; tapon = punta + 1,5 m)."""
    arm = arm_obj()
    pb = arm.pose.bones["stick"]
    head = arm.matrix_world @ pb.head; tail = arm.matrix_world @ pb.tail
    d = (tail - head).normalized()
    tip = head + d * STICK_GRIP
    cap = tip - d * STICK_LEN
    return tip, head, cap


def measure_grip():
    tip, head, cap = stick_ends()
    ax = (cap - tip).normalized()
    lean = math.degrees(math.acos(max(-1, min(1, ax.z))))
    out_ang = math.degrees(math.atan2(ax.x, ax.z)); fwd_ang = math.degrees(math.atan2(-ax.y, ax.z))
    arm = arm_obj()
    ft = arm.pose.bones["RightFoot"].head
    hand = arm.pose.bones["RightHand"]
    # distancia de la cabeza de stick al eje de la pala (debe ser 0 por construccion)
    hc = arm.matrix_world @ ((hand.head + hand.tail) / 2)
    return {"tip": tuple(round(a, 3) for a in tip), "grip": tuple(round(a, 3) for a in head), "cap": tuple(round(a, 3) for a in cap),
            "lean_deg": round(lean, 1), "lean_out_deg(+ = tapon hacia -X exterior = negativo en x)": round(out_ang, 1), "lean_fwd_deg": round(fwd_ang, 1),
            "grip_height": round(head.z, 3), "tip_z": round(tip.z, 3), "cap_z": round(cap.z, 3),
            "tip_vs_foot_outer_x": round(abs(tip.x) - 0.218, 3), "tip_vs_foot_y": round(tip.y - (-0.04), 3)}


# --- pose de agarre de idle ----------------------------------------------------------------------------------
IDLE_TIP = Vector((-0.346, -0.09, 0.0))        # fase 2 (C1): 0,128 m por fuera del pie derecho (borde x = -0,218); en fase 1 era -0,338 (0,12 m)
IDLE_LEAN_OUT = 4.6                            # grados hacia fuera (tapon hacia -X): 4,0 en fase 1; limite de la guia +-5


def idle_grip_spec():
    a = math.radians(IDLE_LEAN_OUT)
    u = Vector((-math.sin(a), 0.0, math.cos(a)))        # punta -> agarre
    return dict(G=stick_grip_point(IDLE_TIP, u), u=u, yaw=100.0, pole=(-0.6, 1.0, 0.0))


def idle_grip_state():
    deltas = {}
    for sd, sg in SIDES:
        a = arm_down(sg, swing=4, elbow=8, out=-4)
        deltas[sd + "UpperArm"] = a["upper"]; deltas[sd + "LowerArm"] = a["lower"]
    return deltas, {}, ankles(), idle_grip_spec()


def build_idle_grip():
    arm = arm_obj()
    if arm.animation_data is None:
        arm.animation_data_create()
    d, o, legs, grip = idle_grip_state()
    old = bpy.data.actions.get("pose_idle_grip")
    if old:
        bpy.data.actions.remove(old)
    act = bpy.data.actions.new("pose_idle_grip"); act.use_fake_user = True
    arm.animation_data.action = act
    clear_pose(arm)
    pose_with_grip(d, o, legs, grip, keyframe=1)
    try:
        act.asset_mark()
    except Exception:
        pass
    res = measure_grip()
    return res
