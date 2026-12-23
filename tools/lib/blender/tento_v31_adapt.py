"""tento_v31_adapt.py - adaptador del rig Tento v3.1 (huesos en pose modelada, roll 0) a las librerias v2/v3 de la cojera (T-037.A10, Miriam).
exec DESPUES de tento_v3_A6_limp.py, en el mismo espacio global. Cambios minimos (las librerias asumian un rig v2 en T-pose con piernas rectas):
  1. ARM = 'Tento_rig'.
  2. Huesos de servicio temporales en memoria (stick, quiver, flag_1..3): no existen en el rig de juego. strip_helpers() los quita antes de exportar.
  3. leg_absolute / arm_absolute genericos: la orientacion de referencia sale del reposo real de cada hueso (en v2 era -Z / +-X fijo); largos por lado.
  4. El pie se orienta desde un pie PLANO (el reposo modelado lo tiene inclinado 15-53 grados), no desde su reposo.
  5. HIPS_LIFT: elevacion constante de Hips en todas las claves (la cadera modelada esta mas baja que tobillo+pierna).
  6. (T-037.A10c) stick_ends() sobre la vara REAL: punta, agarre y tapon salen de la malla Tento_stick en reposo, ligados al hueso `stick` y llevados
     con la pose. Vale con huesos de servicio reales (tras tento_v31_props_merge.py), con cualquier orientacion head/tail del hueso.
  Camino con huesos reales (sin add_helpers/strip_helpers/configure): ver real_setup() y `export_tento_v31.py --real`.
"""
import bpy, math
from mathutils import Vector, Matrix

ARM = "Tento_rig"
HELPERS = ("stick", "quiver", "flag_1", "flag_2", "flag_3")
HIPS_LIFT = 0.0
SIDE_L = {}
HIP_JOINT_FIX = {}
LEG_SCALE = {}


def add_helpers():
    arm = bpy.data.objects[ARM]
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode="EDIT")
    eb = arm.data.edit_bones
    if "stick" not in eb:
        h = eb["RightHand"].head.copy() + Vector((-0.07, 0, 0))
        b = eb.new("stick"); b.head = h; b.tail = h + Vector((0, 0, -1.345)); b.parent = eb["RightHand"]
        q = eb.new("quiver"); q.head = eb["Chest"].head + Vector((0, 0.10, 0.02)); q.tail = q.head + Vector((0, 0.05, 0.25)); q.parent = eb["Chest"]
        for i in (1, 2, 3):
            f = eb.new("flag_%d" % i); f.head = q.tail.copy() + Vector((0.02 * i, 0, 0)); f.tail = f.head + Vector((0, 0, 0.12)); f.parent = q
    bpy.ops.object.mode_set(mode="OBJECT")
    for n in HELPERS:
        arm.pose.bones[n].rotation_mode = "QUATERNION"


def strip_helpers():
    """Quita los huesos de servicio y sus curvas (el glb solo lleva los 21 huesos del rig de juego)."""
    arm = bpy.data.objects[ARM]
    for a in bpy.data.actions:
        for fc in list(fcurves_of(a)):
            if any(('"%s"' % n) in fc.data_path for n in HELPERS):
                fc_remove(a, fc)
    arm.animation_data.action = None
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode="EDIT")
    for n in HELPERS:
        if n in arm.data.edit_bones:
            arm.data.edit_bones.remove(arm.data.edit_bones[n])
    bpy.ops.object.mode_set(mode="OBJECT")


def fc_remove(act, fc):
    try:
        act.fcurves.remove(fc)
    except Exception:
        for lay in act.layers:
            for st in lay.strips:
                for cb in st.channelbags:
                    if fc in list(cb.fcurves):
                        cb.fcurves.remove(fc)


STICK_MESH = "Tento_stick"
_STICK_LOCAL = {}


def stick_rest_points(force=False):
    """(punta, agarre, tapon) de la vara en el espacio local del hueso `stick`, medidos de la malla en reposo.
    Eje = direccion del hueso orientada hacia +Z (la punta es el extremo mas bajo); agarre = proyeccion del final de RightHand sobre el eje.
    Se mide una sola vez (la malla en reposo no cambia); force=True la vuelve a medir."""
    if _STICK_LOCAL and not force:
        return _STICK_LOCAL
    arm = bpy.data.objects[ARM]; bone = arm.data.bones["stick"]
    me = bpy.data.objects[STICK_MESH]
    pts = [arm.matrix_world.inverted() @ (me.matrix_world @ v.co) for v in me.data.vertices]
    axis = (bone.tail_local - bone.head_local).normalized()
    if axis.z < 0:
        axis = -axis
    org = bone.head_local
    ts = [(p - org).dot(axis) for p in pts]
    t0, t1 = min(ts), max(ts)
    ring = lambda sel: sum((p for p, t in zip(pts, ts) if sel(t)), Vector()) / max(1, sum(1 for t in ts if sel(t)))
    tip = ring(lambda t: t < t0 + 0.02); cap = ring(lambda t: t > t1 - 0.02)
    hand_tail = arm.data.bones["RightHand"].tail_local
    grip = org + axis * (hand_tail - org).dot(axis)
    inv = bone.matrix_local.inverted()
    _STICK_LOCAL.clear()
    _STICK_LOCAL.update(tip=inv @ tip, grip=inv @ grip, cap=inv @ cap)
    return _STICK_LOCAL


def stick_ends():
    """(punta, agarre, tapon) de la vara en mundo, con la pose actual. Sustituye a la v2 (que asumia head = mano, tail = suelo)."""
    arm = bpy.data.objects[ARM]
    if STICK_MESH not in bpy.data.objects:                  # vara temporal de add_helpers (head = agarre, tail = suelo): convencion v2
        pb = arm.pose.bones["stick"]
        head = arm.matrix_world @ pb.head; d = (arm.matrix_world @ pb.tail - head).normalized()
        return head + d * STICK_GRIP, head, head + d * STICK_GRIP - d * STICK_LEN
    L = stick_rest_points()
    M = arm.matrix_world @ arm.pose.bones["stick"].matrix
    return M @ L["tip"], M @ L["grip"], M @ L["cap"]


if not getattr(calibrate_v3, "_v31", False):
    _orig_calibrate_v3 = calibrate_v3


def _v31_calibrate_v3():
    """La distancia punta -> agarre sale de la vara real (la v2 la sacaba de GRIP_REL, pensado para una vara de 1,5 m)."""
    global STICK_GRIP
    rep = _orig_calibrate_v3()
    L = stick_rest_points()
    STICK_GRIP = (L["grip"] - L["tip"]).length
    globals()["STICK_GRIP"] = STICK_GRIP
    rep["STICK_GRIP"] = round(STICK_GRIP, 3); rep["stick_len"] = round((L["cap"] - L["tip"]).length, 3)
    return rep


_v31_calibrate_v3._v31 = True
calibrate_v3 = _v31_calibrate_v3


if not getattr(pose_with_grip, "_v31", False):
    _orig_pose_with_grip = pose_with_grip


def _v31_pose_with_grip(deltas, offsets, legs, grip, scales=None, keyframe=None, arm=None, left_extra=None):
    """La v2 pone la muneca en G + Rh @ (GRIP_OFF, 0, 0) (agarre a 7 cm de la muneca en X). En el v3.1 el agarre real de la vara esta en otro punto
    del hueso de la mano (g_rest = agarre - cabeza de RightHand en reposo, ejes de armature). Se mueve G para que el agarre REAL caiga en el G pedido:
    G' = G - Rh @ (g_rest + (GRIP_OFF, 0, 0)). Con la vara temporal de add_helpers no se corrige (devuelve la v2 intacta)."""
    if STICK_MESH in bpy.data.objects and "stick" in bpy.data.objects[ARM].data.bones:
        a = arm or arm_obj()
        g = dict(grip)
        G = Vector(g["G_fn"](a)) if "G_fn" in g else Vector(g["G"])
        g.pop("G_fn", None)
        bone = a.data.bones["stick"]
        grip_rest = bone.matrix_local @ stick_rest_points()["grip"]
        g_rest = grip_rest - a.data.bones["RightHand"].head_local
        Rh = hand_rotation(Vector(g["u"]).normalized(), g.get("yaw", 100.0))
        g["G"] = G - Rh @ (g_rest + Vector((GRIP_OFF, 0, 0)))
        grip = g
    return _orig_pose_with_grip(deltas, offsets, legs, grip, scales, keyframe, arm, left_extra)


_v31_pose_with_grip._v31 = True
pose_with_grip = _v31_pose_with_grip


def real_setup():
    """Rig con huesos de servicio REALES (tras tento_v31_props_merge.py): sin add_helpers/strip_helpers/configure.
    Fija solo HIP_Y (las caderas modeladas estan en y = +0,075) y mide la vara. Llamar tras exec de limp + adapt y despues de calibrate_v3()."""
    global HIP_Y
    db = bpy.data.objects[ARM].data.bones
    miss = [n for n in HELPERS if n not in db]
    if miss:
        raise RuntimeError("faltan huesos de servicio reales %s: pasar antes tento_v31_props_merge.py" % miss)
    HIP_Y = 0.5 * (db["LeftUpperLeg"].head_local.y + db["RightUpperLeg"].head_local.y)
    globals()["HIP_Y"] = HIP_Y
    return {"hip_y": round(HIP_Y, 3), "stick_rest": {k: [round(x, 3) for x in v] for k, v in stick_rest_points(True).items()}}


def _flat_foot(arm, bn):
    """Matriz (armature) del hueso del pie con el eje Y horizontal hacia -Y, mismo criterio de roll 0 que Blender."""
    b = arm.data.bones[bn]
    yv = (b.tail_local - b.head_local).normalized()
    q = yv.rotation_difference(Vector((0, -1, 0)))
    return q.to_matrix() @ b.matrix_local.to_3x3()


def leg_absolute(arm, side, hip, ankle, foot_deg, pole=(0, -1, 0)):
    th, sh, ft = side + "UpperLeg", side + "LowerLeg", side + "Foot"
    l1, l2 = SIDE_L.get(side, (L_THIGH, L_SHIN))
    K, A = two_bone(hip, ankle, l1, l2, pole)
    out = {}
    for bn, ydir in ((th, K - Vector(hip)), (sh, A - K)):
        Rr = arm.data.bones[bn].matrix_local.to_3x3()
        ref = _aim_matrix(Rr @ Vector((0, 1, 0)), pole)
        out[bn] = _aim_matrix(ydir, pole) @ ref.inverted() @ Rr
    out[ft] = Rx(foot_deg) @ _flat_foot(arm, ft)
    return out, K, A


def arm_absolute(arm, side, S, W, hand_R, pole):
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
    n = u.cross(-p).normalized()
    # referencia: el brazo de reposo real (hombro, codo, muneca del hueso), con el mismo calculo de normal
    bs, be, bh = (arm.data.bones[side + k] for k in ("UpperArm", "LowerArm", "Hand"))
    ur = (bh.head_local - bs.head_local).normalized()
    pr = (be.head_local - bs.head_local); pr = pr - pr.dot(ur) * ur
    pr = pr.normalized() if pr.length > 1e-4 else Vector((0, 1, 0))
    nr = ur.cross(-pr).normalized()
    out = {}
    for bn, ydir in ((side + "UpperArm", E_ - S), (side + "LowerArm", A_ - E_)):
        Rr = arm.data.bones[bn].matrix_local.to_3x3()
        ref = _aim_matrix(Rr @ Vector((0, 1, 0)), nr)
        out[bn] = _aim_matrix(ydir, n) @ ref.inverted() @ Rr
    out[side + "Hand"] = hand_R @ arm.data.bones[side + "Hand"].matrix_local.to_3x3()
    return out, E_, A_


if not getattr(pose_deltas, "_v31", False):
    _orig_pose_deltas = pose_deltas


def _v31_pose_deltas(arm, deltas, offsets=None, keyframe=None, scales=None, absolute=None):
    offsets = dict(offsets or {})
    if LEG_SCALE:
        scales = {**{bn: (v, v, v) for bn, v in LEG_SCALE.items()}, **(scales or {})}
    if "Hips" in offsets:
        o = offsets["Hips"]; offsets["Hips"] = (o[0], o[1], o[2] + HIPS_LIFT)
        for bn, dz in HIP_JOINT_FIX.items():            # caderas modeladas a 0,50 / 0,46: se igualan (offset de pose de los huesos de muslo)
            offsets.setdefault(bn, (0.0, 0.0, 0.0)); o2 = offsets[bn]; offsets[bn] = (o2[0], o2[1], o2[2] + dz)
    return _orig_pose_deltas(arm, deltas, offsets, keyframe, scales, absolute)


_v31_pose_deltas._v31 = True
pose_deltas = _v31_pose_deltas


def configure(equalize=True):
    """Calibra para el v3.1. Las piernas del rig miden 0,39 (izq.) y 0,457 (der.): con una cadera comun la buena se doblaba 60-110 grados.
    equalize=True escala uniformemente cada pierna (hueso muslo, los hijos heredan) hasta la media: izq. x1,086, der. x0,927."""
    global HIPS_LIFT, HIP_JOINT_FIX, LEG_SCALE
    arm = bpy.data.objects[ARM]; db = arm.data.bones
    SIDE_L.clear()
    raw = {}
    for sd in ("Left", "Right"):
        raw[sd] = ((db[sd + "UpperLeg"].tail_local - db[sd + "UpperLeg"].head_local).length, (db[sd + "LowerLeg"].tail_local - db[sd + "LowerLeg"].head_local).length)
    tot = {sd: sum(raw[sd]) for sd in raw}
    mean = 0.5 * (tot["Left"] + tot["Right"])
    LEG_SCALE = {sd + "UpperLeg": (mean / tot[sd] if equalize else 1.0) for sd in raw}
    globals()["LEG_SCALE"] = LEG_SCALE
    for sd in raw:
        k = LEG_SCALE[sd + "UpperLeg"]
        SIDE_L[sd] = (raw[sd][0] * k, raw[sd][1] * k)
    zl, zr = db["LeftUpperLeg"].head_local.z, db["RightUpperLeg"].head_local.z
    zm = 0.5 * (zl + zr)
    HIP_JOINT_FIX = {"LeftUpperLeg": zm - zl, "RightUpperLeg": zm - zr}
    globals()["HIP_JOINT_FIX"] = HIP_JOINT_FIX
    ank = 0.047
    rep = apply_v3(L_THIGH=SIDE_L["Left"][0], L_SHIN=SIDE_L["Left"][1], ANK_H=ank, HIPS_Z=db["Hips"].head_local.z, FOOT_X=0.19, HEEL=0.036, BALL=0.095)
    HIPS_LIFT = (ank + L_THIGH + L_SHIN) - zm
    globals()["HIPS_LIFT"] = HIPS_LIFT
    rep.update(raw_legs={k: [round(a, 3), round(b, 3)] for k, (a, b) in raw.items()}, leg_scale={k: round(v, 3) for k, v in LEG_SCALE.items()},
               hips_lift=round(HIPS_LIFT, 3), hip_fix={k: round(v, 3) for k, v in HIP_JOINT_FIX.items()})
    return rep


def lighten_scene():
    """Copia de trabajo: quita los sistemas de particulas del pelo (2,3 M de hebras: cada fotograma tardaba minutos) y la malla alta. El glb no lleva pelo (lo pinta el shell de Godot)."""
    for o in list(bpy.data.objects):
        if o.type == "MESH":
            for m in list(o.modifiers):
                if m.type == "PARTICLE_SYSTEM":
                    o.modifiers.remove(m)
    hi = bpy.data.objects.get("Tento_high")
    if hi is not None:
        bpy.data.objects.remove(hi, do_unlink=True)


def _foot_idx():
    body = bpy.data.objects[BODY_OBJ]
    gi = {g.index: g.name for g in body.vertex_groups}
    res = {"Left": [], "Right": []}
    for v in body.data.vertices:
        for g in v.groups:
            if gi[g.group] in ("LeftFoot", "LeftToes") and g.weight > 0.5: res["Left"].append(v.index)
            if gi[g.group] in ("RightFoot", "RightToes") and g.weight > 0.5: res["Right"].append(v.index)
    return res


# Las caderas del v3.1 estan en y = +0,075 (torso encorvado); la libreria pone los pies respecto a y = 0. Se desplazan los objetivos de pie en y.
HIP_Y = 0.0
if not getattr(limp_state, "_v31", False):
    _orig_limp_state = limp_state


def _v31_limp_state(t, P):
    d, off, legs, feet = _orig_limp_state(t, P)
    legs = {sd: (Vector(a) + Vector((0.0, HIP_Y, 0.0)), th) for sd, (a, th) in legs.items()}
    return d, off, legs, feet


_v31_limp_state._v31 = True
limp_state = _v31_limp_state
if not getattr(configure, "_v31", False):
    _orig_configure = configure


def _v31_configure(equalize=True):
    global HIP_Y
    rep = _orig_configure(equalize)
    db = bpy.data.objects[ARM].data.bones
    HIP_Y = 0.5 * (db["LeftUpperLeg"].head_local.y + db["RightUpperLeg"].head_local.y)
    globals()["HIP_Y"] = HIP_Y
    rep["hip_y"] = round(HIP_Y, 3)
    return rep


_v31_configure._v31 = True
configure = _v31_configure
