"""tento_v31_flag_throw_build.py - T-392.3 (Paco): construye el clip `flag_throw` (16 f, 30 fps, f0-f15) en la base de Tento v31.
    blender.exe -b art/source/3d/characters/tento_v31_flag_throw_base.blend --python <este> -- [--save] [--dump out.json]
Reentrante: borra `flag_throw` si ya existe y lo rehace desde `idle_limp` f0. Sin --save no guarda el .blend.
Metodo: cada pose clave se resuelve con IK temporal (brazos y piernas) sobre empties que se borran al final; se lee la pose, se anula el IK
y se asigna a los huesos (solo FK en el .blend). flag_1 en f3-f7 sigue a RightHand (equivale a Child Of + bake: se asigna la matriz
mano @ offset cada frame y se keyea; nunca queda restriccion). Espaciado: claves cada 2 f en f0-f4 y f9-f15, cada 1 f en f5-f8."""
import bpy, math, sys, json
from mathutils import Vector, Quaternion, Euler, Matrix

RIG = "Tento_rig"
KEYS = [0, 2, 4, 5, 6, 7, 8, 9, 11, 13, 15]
# poses: rotaciones en grados, ejes ARMATURE (x derecha-mundo, y atras, z arriba; Tento mira -Y). hips_dz en metros.
# hand/elbow/lhand/lelbow: posiciones mundo deseadas (cola de la mano; codo = cabeza de LowerArm).
P = {
    0: None,  # idle_limp f0
    2: dict(hips=(0, 0, -2), hdz=-0.025, spine=(0, 0, -3), chest=(-2, 3, -5), neck=(0, 0, 5), head=(0, 0, 4), snout=(0, 0, 0), lid=0.25,
            hq=(0.7, (-0.22, -0.22, -0.02)), elbow=(-0.36, 0.0, 0.95)),
    4: dict(hips=(0, 0, -3), hdz=-0.05, spine=(-4, 0, -5), chest=(-8, 4.8, -7), neck=(0, 0, 8), head=(0, 0, 7), snout=(0, 0, 0), lid=0.5, tr_arm=(0, 0.8, 0),
            hq=(0.95, (-0.20, -0.08, 0.06)), elbow=(-0.45, 0.14, 1.18), lhand=(0.13, -0.12, 0.66), lelbow=(0.36, 0.05, 0.62)),
    5: dict(hips=(0, 0, -3), hdz=-0.065, spine=(-5, 0, -6), chest=(-9, 3.2, -8), neck=(1, 0, 9), head=(0, 0, 8), snout=(0, 0, 0), lid=0.55, tr_arm=(0, -0.8, 0),
            hand=(-0.36, 0.26, 1.36), elbow=(-0.50, 0.14, 1.28), lhand=(0.13, -0.12, 0.66), lelbow=(0.36, 0.05, 0.62)),
    6: dict(hips=(0, 0, -3), hdz=-0.05, spine=(2, 0, -3), chest=(2, -2, -2), neck=(0, 0, 2), head=(0, 0, 0), snout=(0, 0, 0), lid=0.5,
            hand=(-0.31, 0.02, 1.40), elbow=(-0.40, 0.04, 1.22), lhand=(0.13, -0.12, 0.66), lelbow=(0.36, 0.05, 0.62)),
    7: dict(hips=(0, 0, 5), hdz=-0.03, spine=(6, 0, 6), chest=(8, -2, 9), neck=(3, 0, -3), head=(-3, 0, -2), snout=(0, 0, 0), lid=0.4,
            hand=(-0.30, -0.20, 1.29), elbow=(-0.32, -0.19, 1.00), lhand=(0.13, -0.12, 0.66), lelbow=(0.36, 0.05, 0.62)),
    8: dict(hips=(0, 0, 8), hdz=-0.04, spine=(8, 0, 8), chest=(10, -1, 12), neck=(6, 0, -3), head=(6, 0, 0), snout=(8, 0, 0), lid=0.3,
            hand=(-0.30, -0.27, 1.22), elbow=(-0.32, -0.22, 0.98), lhand=(0.13, -0.12, 0.66), lelbow=(0.36, 0.05, 0.62)),
    9: dict(hips=(0, 0, 6), hdz=-0.04, spine=(5, 0, 6), chest=(6, 0, 8), neck=(4, 0, -1), head=(5, 0, 0), snout=(4, 0, 0), lid=0.25,
            hand=(-0.34, -0.22, 1.00), elbow=(-0.32, -0.14, 0.82), lhand=(0.15, -0.14, 0.64), lelbow=(0.38, 0.02, 0.62)),
    11: dict(hips=(0, 0, 2), hdz=-0.02, spine=(1, 0, 2), chest=(-2, 0, 3), neck=(0, 0, 0), head=(2, 0, 0), snout=(1, 0, 0), lid=0.1,
             hand=(-0.46, -0.12, 0.72), elbow=(-0.36, -0.06, 0.70)),
    13: dict(hips=(0, 0, 0), hdz=-0.005, spine=(0, 0, 0), chest=(1, 0, 1), neck=(0, 0, 0), head=(0, 0, 0), snout=(0, 0, 0), lid=0.03,
             hand=(-0.47, -0.09, 0.62), elbow=(-0.36, -0.04, 0.66)),
    15: None,
}
ARM_FREE = {2: 0, 11: 0, 13: 0}


def log(*a):
    print("FT", *a)


def build(save, dump):
    rig = bpy.data.objects[RIG]
    pbs = rig.pose.bones
    sc = bpy.context.scene
    ad = rig.animation_data or rig.animation_data_create()
    prev_action, prev_slot = ad.action, getattr(ad, "action_slot", None)
    old = bpy.data.actions.get("flag_throw")
    if old:
        ad.action = None
        bpy.data.actions.remove(old)
    sc.render.fps = 30

    def upd():
        bpy.context.view_layer.update()

    # ---- idle f0
    idle = bpy.data.actions["idle_limp"]
    ad.action = idle
    ad.action_slot = idle.slots[0]
    sc.frame_set(0)
    upd()
    IDLE = {b.name: (b.location.copy(), b.rotation_quaternion.copy()) for b in pbs}
    IDLE_M = {b.name: b.matrix.copy() for b in pbs}
    foot_tail = {s: pbs[s + "Foot"].tail.copy() for s in ("Left", "Right")}
    knee_idle = {s: pbs[s + "LowerLeg"].head.copy() for s in ("Left", "Right")}
    hand_idle = pbs["RightHand"].tail.copy()
    ad.action = None
    for b in pbs:
        b.location, b.rotation_quaternion = IDLE[b.name][0].copy(), IDLE[b.name][1].copy()

    REST3 = {b.name: b.bone.matrix_local.to_3x3() for b in pbs}

    def reset():
        for b in pbs:
            b.location, b.rotation_quaternion = IDLE[b.name][0].copy(), IDLE[b.name][1].copy()

    def rotd(name, eul):
        if not eul or not any(eul):
            return
        E = Euler([math.radians(x) for x in eul], "XYZ").to_matrix()
        Rr = REST3[name]
        ql = (Rr.inverted() @ E @ Rr).to_quaternion()
        b = pbs[name]
        b.rotation_quaternion = (IDLE[name][1] @ ql)

    def empty(name, loc):
        e = bpy.data.objects.new(name, None)
        bpy.context.scene.collection.objects.link(e)
        e.location = loc
        return e

    tmp = []

    def mk_ik(bone, target, pole, chain, use_rot=False):
        c = pbs[bone].constraints.new("IK")
        c.target = target
        c.pole_target = pole
        c.chain_count = chain
        c.use_rotation = use_rot
        c.use_stretch = False
        return c

    # empties
    tg = {k: empty("T392_" + k, (0, 0, 0)) for k in ("RH", "RP", "LH", "LP", "LFt", "LFp", "RFt", "RFp")}
    tmp += list(tg.values())

    def sweep(c, pole_obj, bone_name, want, step=15):
        best = (1e9, 0)
        for ang in range(-180, 180, step):
            c.pole_angle = math.radians(ang)
            upd()
            d = (pbs[bone_name].head - Vector(want)).length
            if d < best[0]:
                best = (d, ang)
        c.pole_angle = math.radians(best[1])
        upd()
        return best

    def apply_ik(chain_bones, cons):
        # lee pose evaluada, anula IK, asigna matrices en orden
        mats = {n: pbs[n].matrix.copy() for n in chain_bones}
        for c in cons:
            c.mute = True
        upd()
        for n in chain_bones:
            pbs[n].matrix = mats[n]
            upd()

    sol = {}
    err = {}
    for f in KEYS:
        reset()
        spec = P[f]
        upd()
        if spec is None:
            sol[f] = {b.name: (b.location.copy(), b.rotation_quaternion.copy()) for b in pbs}
            continue
        hips = pbs["Hips"]
        hips.location = IDLE["Hips"][0] + REST3["Hips"].inverted() @ Vector((0, 0, spec["hdz"]))
        rotd("Hips", spec["hips"])
        rotd("Spine", spec["spine"])
        rotd("Chest", spec["chest"])
        rotd("Neck", spec["neck"])
        rotd("Head", spec["head"])
        rotd("snout", spec["snout"])
        # parpados: location y local (hueso lid.* se baja)
        for lid in ("lid.L", "lid.R"):
            b = pbs[lid]
            ang = spec["lid"] * 38
            E = Euler((math.radians(ang), 0, 0), "XYZ").to_matrix()
            Rr = REST3[lid]
            b.rotation_quaternion = IDLE[lid][1] @ (Rr.inverted() @ E @ Rr).to_quaternion()
        upd()
        Mw = rig.matrix_world
        hand_t = Vector(spec["hand"]) if "hand" in spec else None
        if "hq" in spec:  # mano relativa al segmento del carcaj (ya con la pose del cuerpo): (t, offset mundo)
            qh, qt = Mw @ pbs["quiver"].head, Mw @ pbs["quiver"].tail
            hand_t = qh + (qt - qh) * spec["hq"][0] + Vector(spec["hq"][1])
        cons = []
        # piernas
        for s, tt, pp in (("Left", "LFt", "LFp"), ("Right", "RFt", "RFp")):
            foot = pbs[s + "Foot"]
            tg[tt].matrix_world = Matrix.Translation(foot_tail[s]) @ IDLE_M[s + "Foot"].to_3x3().to_4x4()
            tg[pp].location = knee_idle[s] + Vector((0, -0.6, 0))
            c = mk_ik(s + "Foot", tg[tt], tg[pp], 3, use_rot=True)
            cons.append(c)
        upd()
        for s in ("Left", "Right"):
            c = [x for x in pbs[s + "Foot"].constraints if x.type == "IK"][0]
            kn = knee_idle[s] + Vector((0, 0, spec["hdz"] * 0.5))
            e = sweep(c, None, s + "LowerLeg", kn)
            err[(f, s + "leg")] = round(e[0], 3)
        # brazo derecho
        tg["RH"].location = hand_t
        tg["RP"].location = spec["elbow"]
        cR = mk_ik("RightHand", tg["RH"], tg["RP"], 3)
        cons.append(cR)
        # brazo izquierdo
        cL = None
        if "lhand" in spec:
            tg["LH"].location = spec["lhand"]
            tg["LP"].location = spec["lelbow"]
            cL = mk_ik("LeftHand", tg["LH"], tg["LP"], 3)
            cons.append(cL)
        upd()
        e = sweep(cR, None, "RightLowerArm", spec["elbow"])
        err[(f, "Relbow")] = round(e[0], 3)
        if cL:
            e = sweep(cL, None, "LeftLowerArm", spec["lelbow"])
        err[(f, "Rhand")] = round((pbs["RightHand"].tail - hand_t).length, 3)
        chain = ["RightUpperLeg", "RightLowerLeg", "RightFoot", "LeftUpperLeg", "LeftLowerLeg", "LeftFoot", "RightUpperArm", "RightLowerArm", "RightHand"]
        if cL:
            chain += ["LeftUpperArm", "LeftLowerArm", "LeftHand"]
        apply_ik(chain, cons)
        for b in pbs:
            for c in list(b.constraints):
                b.constraints.remove(c)
        upd()
        if "tr_arm" in spec:  # temblor de 0,5-1 grados en RightUpperArm (retencion f4-f5)
            Rr = REST3["RightUpperArm"]
            E = Euler([math.radians(x) for x in spec["tr_arm"]], "XYZ").to_matrix()
            pbs["RightUpperArm"].rotation_quaternion = pbs["RightUpperArm"].rotation_quaternion @ (Rr.inverted() @ E @ Rr).to_quaternion()
            upd()
        sol[f] = {b.name: (b.location.copy(), b.rotation_quaternion.copy()) for b in pbs}
        log("solved", f, "hand_err", err[(f, "Rhand")], "elbow_err", err[(f, "Relbow")], "legs", err[(f, "Leftleg")], err[(f, "Rightleg")])

    # ---- crear accion y keys
    act = bpy.data.actions.new("flag_throw")
    act.use_fake_user = True
    ad.action = act
    if hasattr(ad, "action_slot") and act.slots:
        ad.action_slot = act.slots[0]
    prevq = {}
    for f in KEYS:
        for b in pbs:
            l, q = sol[f][b.name]
            q = q.copy()
            if b.name in prevq and q.dot(prevq[b.name]) < 0:  # camino corto: sin saltos de signo entre claves
                q.negate()
            prevq[b.name] = q
            b.location, b.rotation_quaternion = l, q
            b.keyframe_insert("location", frame=f, group=b.name)
            b.keyframe_insert("rotation_quaternion", frame=f, group=b.name)
    # interpolacion: Bezier salvo cambios secos (parada del codo f6-f7 con interpolacion lineal/constante en el golpe)
    cb = act.layers[0].strips[0].channelbags[0]
    for fc in cb.fcurves:
        for kp in fc.keyframe_points:
            kp.interpolation = "BEZIER"
            kp.handle_left_type = kp.handle_right_type = "AUTO_CLAMPED"
    # ---- flag_1: f3..f7 en la mano, resto reposo
    fl = pbs["flag_1"]
    for f in (2, 8):
        pass
    sc.frame_set(0)
    for f in range(3, 8):
        sc.frame_set(f)
        upd()
        hb = pbs["RightHand"]
        # matriz: bandera con eje Y alineado a la mano, cabeza en la cola de la mano
        m = hb.matrix.copy()
        m = m @ Matrix.Translation((0, hb.length, 0))
        fl.matrix = m
        upd()
        fl.keyframe_insert("location", frame=f, group="flag_1")
        fl.keyframe_insert("rotation_quaternion", frame=f, group="flag_1")
    # constante en flag_1 para que salte exacto
    cb = act.layers[0].strips[0].channelbags[0]
    for fc in cb.fcurves:
        if '"flag_1"' in fc.data_path:
            for kp in fc.keyframe_points:
                kp.interpolation = "CONSTANT"
    # f8: reposo ya keyeado en KEYS (idle0 + IK no toca flag_1)
    # ---- marcadores
    for m in list(act.pose_markers):
        act.pose_markers.remove(m)
    act.pose_markers.new("grab").frame = 3
    act.pose_markers.new("release").frame = 7
    for o in tmp:
        bpy.data.objects.remove(o, do_unlink=True)
    ad.action = act
    if act.slots:
        ad.action_slot = act.slots[0]
    sc.frame_set(0)
    log("action", act.name, "range", tuple(act.frame_range), "markers", [(m.name, m.frame) for m in act.pose_markers])
    if dump:
        json.dump({str(k): v for k, v in err.items()}, open(dump, "w"))
    if prev_action is not None and prev_action != act:
        ad.action = prev_action
        if prev_slot is not None:
            ad.action_slot = prev_slot
    else:
        ad.action = None
    if save:
        bpy.ops.wm.save_mainfile()
        log("saved", bpy.data.filepath)


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    build("--save" in argv, argv[argv.index("--dump") + 1] if "--dump" in argv else None)
