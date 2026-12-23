# tento_v2_A13_02_idle.py - A13 fase 2: clip `idle` (90 f, bucle) de Tento v2. Blender 5.3. Yumiko Abad (animador).
#   exec(open(r"./art/source/3d/characters/_scripts/tento_v2_A13_02_idle.py", encoding="utf-8").read())
#   build_idle(); save()          # idle: UAL1 `Idle` (Idle_Loop, 75 f) retemporizado a 90 f + capa idle_style_add, horneado en el rig de Tento
#   width_report("idle")          # regla de anchura de la guia 7.2 (cuerpo+brazos <= 0,85 m; todo dentro de un circulo de 0,55 m)
# Datos de UAL: ual_idle.json = por frame el giro (en ejes del armature, relativo al reposo de UAL) de pelvis, spine_01, spine_03, neck_01, Head,
# clavicle_l, upperarm_l, lowerarm_l y la posicion de la pelvis. Se extrae importando el .glb en la escena (ver `extract_ual_idle` abajo; el
# import se borra al terminar). En Tento, cada hueso recibe el giro INCREMENTAL (W_hijo * W_padre^-1) relativo al frame 0 de UAL, de modo que
# el frame 0 de idle = pose base de Tento (vara de pie en la mano derecha, IK de agarre) y la respiracion/balanceo de UAL se suma encima.
import bpy, math, json
from mathutils import Matrix, Quaternion, Vector

exec(open(r"./art/source/3d/characters/_scripts/tento_v2_A13_01_victory.py", encoding="utf-8").read())

UAL_JSON = r"C:/Users/usuario/AppData/Local/Temp/claude/02bff579acb121c5/f840f448-9381-47c5-a859-2a9524fab17d/scratchpad/ual_idle.json"
UAL_JSON_KEEP = r"./art/source/3d/characters/_scripts/ual_idle_data.json"
IDLE_N, UAL_N = 90, 75
# capa idle_style_add: peso en la pierna izq. y brazo libre. El plan A12a pedia el brazo ABIERTO +12 grados, pero la regla de anchura (guia 7.2, <= 0,85 m)
# se rompe (98,5 cm); con el brazo 14 grados MAS CERRADO sale 83,7 cm. Gana la regla: STYLE_L_OPEN negativo (cierra el brazo, sigue con aire a la barriga, 16 cm)
STYLE_HIPS_Y, STYLE_SPINE_Y, STYLE_OFF_X, STYLE_L_OPEN = -4.0, 2.0, 0.015, -14.0


def _load():
    import os
    p = UAL_JSON_KEEP if os.path.exists(UAL_JSON_KEEP) else UAL_JSON
    return json.load(open(p))


def _q(d, k, t):
    """Cuaternion de UAL del hueso k en el instante t (frames de UAL, con bucle de 75 f), slerp entre frames."""
    a = int(math.floor(t)); u = t - a
    qa, qb = Quaternion(d["data"][k][a % UAL_N]), Quaternion(d["data"][k][(a + 1) % UAL_N])
    return qa.slerp(qb, u)


def style_w(i):
    """Capa de estilo: 3 claves (f0 0,9 / f45 1,0 / f90 0,9), suave. El peso en la pierna casi no varia: respira."""
    return 0.9 + 0.1 * (1 - math.cos(2 * math.pi * i / IDLE_N)) / 2


def idle_state(i, d=None):
    d = d or _load()
    t = i * UAL_N / float(IDLE_N)
    Wd = {k: (_q(d, k, t) @ _q(d, k, 0.0).inverted()).to_matrix() for k in d["data"]}
    inc = lambda c, p: (Wd[c] @ Wd[p].inverted())
    eul = lambda M: tuple(math.degrees(a) for a in M.to_euler("XYZ"))
    w = style_w(i)
    hips_M = Matrix.Rotation(math.radians(STYLE_HIPS_Y * w), 3, "Y") @ Wd["Hips"]
    spine_M = Matrix.Rotation(math.radians(STYLE_SPINE_Y * w), 3, "Y") @ inc("Spine", "Hips")
    pa = int(math.floor(t)); pu = t - pa
    pp = Vector(d["pos"][pa % UAL_N]).lerp(Vector(d["pos"][(pa + 1) % UAL_N]), pu) - Vector(d["pos"][0])
    off = (pp.x * d["scale"] + STYLE_OFF_X * w, pp.y * d["scale"], pp.z * d["scale"])
    up_x = eul(inc("LUpper", "LShoulder"))[0]
    lo_x = eul(inc("LLower", "LUpper"))[0]
    st = K13(off=off, hips=eul(hips_M), spine=eul(spine_M), chest=eul(inc("Chest", "Spine")), neck=eul(inc("Neck", "Chest")),
             head=eul(inc("Head", "Neck")), snout=0.8 * math.sin(2 * math.pi * i / IDLE_N + 0.6),
             L=dict(swing=4 - up_x, elbow=8 - lo_x, out=-4 + STYLE_L_OPEN * w), Lshoulder=eul(inc("LShoulder", "Chest")))
    return st


IDLE_F0 = idle_state(0)      # victory f0 = esta pose (A13 fase 2): victory_keys() la lee con globals().get("IDLE_F0")


def build_idle():
    d = _load()
    arm = arm_obj()
    if arm.animation_data is None:
        arm.animation_data_create()
    old = bpy.data.actions.get("idle")
    if old:
        old.use_fake_user = False; arm.animation_data.action = None; bpy.data.actions.remove(old)
    act = bpy.data.actions.new("idle"); act.use_fake_user = True
    arm.animation_data.action = act
    clear_pose(arm)
    for f in range(IDLE_N + 1):
        pose_state(idle_state(f % IDLE_N, d), keyframe=f)       # f90 = f0 exacto
    act.use_frame_range = True; act.frame_start = 0; act.frame_end = IDLE_N
    for fc in fcurves_of(act):
        for kp in fc.keyframe_points:
            kp.interpolation = "BEZIER"
    arm.animation_data.action = None; clear_pose(arm)
    return act.name


def width_report(act="idle", frames=range(0, 90, 6)):
    """Regla de anchura (guia 7.2): max ancho en X de cuerpo+brazos+palas y radio max en planta (XY) de todas las piezas, en cm."""
    arm = arm_obj(); arm.animation_data.action = bpy.data.actions[act]
    # la regla habla de cuerpo, brazos, palas y vara: se excluyen carcaj y banderitas (equipo de la espalda; las banderitas sobresalen 49 cm en +X
    # ya en la pose base de A9) y los detalles de la cara
    parts = ["tento_body", "tento_claws.L", "tento_claws.R", "tento_fingers.R", "tento_vest", "tento_helmet"]
    out = dict(width=0.0, radius=0.0, f_w=None, f_r=None)
    for f in frames:
        bpy.context.scene.frame_set(f)
        xs, rr = [], 0.0
        for n in parts + ["tento_stick"]:
            v, _, o = _wmesh(n); o.to_mesh_clear()
            if n != "tento_stick":
                xs += [p.x for p in v]
            rr = max(rr, max(math.hypot(p.x, p.y) for p in v))
        wdt = max(xs) - min(xs)
        if wdt > out["width"]: out["width"], out["f_w"] = wdt, f
        if rr > out["radius"]: out["radius"], out["f_r"] = rr, f
    arm.animation_data.action = None; clear_pose(arm)
    return {k: (round(v * 100, 1) if isinstance(v, float) else v) for k, v in out.items()}
