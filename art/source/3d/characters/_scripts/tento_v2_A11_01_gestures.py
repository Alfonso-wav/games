# tento_v2_A11_01_gestures.py - clips `probe` y `flag` de Tento v2 (T-021.A11). Blender 5.3. Yumiko Abad (animador).
#   exec(open(r"./art/source/3d/characters/_scripts/tento_v2_A11_01_gestures.py", encoding="utf-8").read())
#   show_key("probe", 3)         # carga la pose de un fotograma clave (sin accion) para mirarla
#   build_probe(); build_flag()  # crean las acciones `probe` y `flag` (13 claves f0..f12, 12 f = 0,40 s, no cíclicas, marcas impact/plant)
# Convenciones de A3/A4: delante = -Y, izquierda = +X, ejes del armature. Cada fotograma clave es un diccionario de estado (ver S()).
# La vara se coloca por la PUNTA (T, mundo) o por (g, elevacion, azimut) desde la mano; la mano derecha desliza por la vara (offset de `stick`).
import bpy, math
import numpy as np
from mathutils import Vector, Matrix

exec(open(r"./art/source/3d/characters/_scripts/tento_v2_A9_02_views.py", encoding="utf-8").read())

STICK_G0 = 0.55          # distancia punta -> agarre con la que esta modelado el hueso `stick` (idle)
IDLE_G = {"d": None}


def _lerp(a, b, t):
    return a + (b - a) * t


def S(**kw):
    """Estado de un fotograma clave. Todo en grados y metros. Valores por defecto = idle."""
    st = dict(off=(0, 0, 0), hips=(0, 0, 0), spine=(0, 0, 0), chest=(0, 0, 0), neck=(0, 0, 0), head=(0, 0, 0), snout=0.0, whisker=0.0,
              quiver=(0, 0), flags=((0, 0), (0, 0), (0, 0)), L=dict(swing=4, elbow=8, out=-4), Lhand=(0, 0, 0), Lshoulder=(0, 0, 0),
              d=None, T=None, g=None, el=None, az=0.0, yaw=100.0, pole=(-0.6, 1.0, 0.0), idle=False, legs=None, lpaw=None)
    st.update(kw)
    return st


def deltas_of(st):
    d = {}
    d["Hips"] = E(("x", st["hips"][0]), ("y", st["hips"][1]), ("z", st["hips"][2]))
    d["Spine"] = E(("x", st["spine"][0]), ("y", st["spine"][1]), ("z", st["spine"][2]))
    d["Chest"] = E(("x", st["chest"][0]), ("y", st["chest"][1]), ("z", st["chest"][2]))
    d["Neck"] = E(("x", st["neck"][0]), ("y", st["neck"][1]), ("z", st["neck"][2]))
    d["Head"] = E(("x", st["head"][0]), ("y", st["head"][1]), ("z", st["head"][2]))
    d["snout"] = E(("x", st["snout"]))
    d["whisker"] = E(("x", st["whisker"]))
    d["quiver"] = E(("x", st["quiver"][0]), ("y", st["quiver"][1]))
    for i, k in enumerate(("flag_1", "flag_2", "flag_3")):
        d[k] = E(("x", st["flags"][i][0]), ("y", st["flags"][i][1]))
    # brazo izquierdo (FK): colgando + balanceo + codo + apertura; la mano se afina con Lhand
    a = arm_down(1, swing=st["L"]["swing"], elbow=st["L"]["elbow"], out=st["L"]["out"])
    d["LeftUpperArm"], d["LeftLowerArm"] = a["upper"], a["lower"]
    d["LeftHand"] = E(("x", st["Lhand"][0]), ("y", st["Lhand"][1]), ("z", st["Lhand"][2]))
    if any(st["Lshoulder"]):
        d["LeftShoulder"] = E(("x", st["Lshoulder"][0]), ("y", st["Lshoulder"][1]), ("z", st["Lshoulder"][2]))
    # brazo derecho: lo coloca el IK de agarre (pose_with_grip); aqui solo base
    return d


def pose_state(st, keyframe=None):
    """Coloca el personaje en el estado `st` y (opcional) inserta claves en `keyframe`."""
    arm = arm_obj()
    if st["idle"]:
        d, o, legs, grip = idle_grip_state()
        dd = deltas_of(S())
        dd.update(d)
        # idle exacto: solo los brazos de idle_grip_state; el resto, en reposo
        pose_with_grip(dd, o, legs, grip, keyframe=keyframe)
        return None
    deltas = deltas_of(st)
    for sd, sg in SIDES:
        if sd == "Right":
            a = arm_down(sg, swing=4, elbow=8, out=-4)
            deltas["RightUpperArm"], deltas["RightLowerArm"] = a["upper"], a["lower"]
    offsets = {"Hips": tuple(st["off"])}
    legs = st["legs"] or ankles()
    pose_deltas(arm, deltas, offsets, None, None)
    absolute, info = {}, {}
    for side, (ankle, fdeg) in legs.items():
        Hh = arm.pose.bones[side + "UpperLeg"].head.copy()
        ab, K, A = leg_absolute(arm, side, Hh, Vector(ankle), fdeg)
        absolute.update(ab); info[side] = (Hh, K, A)
    Sh = arm.pose.bones["RightUpperArm"].head.copy()
    G = Sh + Vector(st["d"])
    if st["T"] is not None:
        T = Vector(st["T"]); v = T - G; g = v.length; u = -v / g
    else:
        el, az, g = math.radians(st["el"]), math.radians(st["az"]), st["g"]
        v = Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el)))
        u = -v
    Rh = hand_rotation(u, st["yaw"])
    W = G + Rh @ Vector((GRIP_OFF, 0, 0))
    ab, E_, A_ = arm_absolute(arm, "Right", Sh, W, Rh, st["pole"])
    absolute.update(ab)
    offsets["stick"] = tuple(u * (STICK_G0 - g))
    pose_deltas(arm, deltas, offsets, keyframe, None, absolute)
    bpy.context.view_layer.update()
    info["grip"] = (G, W, E_, A_, u, g)
    return info


def stick_tip_cap():
    """(punta, tapon) de la vara: extremos de la malla por proyeccion sobre su eje (hueso `stick`)."""
    arm = arm_obj()
    pb = arm.pose.bones["stick"]
    ax = (pb.tail - pb.head).normalized()          # cabeza -> cola(punta)
    dg = bpy.context.evaluated_depsgraph_get()
    c = _eval_obj_coords(bpy.data.objects["tento_stick"], dg)
    s = (c - np.array(pb.head)) @ np.array(ax)
    return Vector(c[int(np.argmax(s))]), Vector(c[int(np.argmin(s))])
