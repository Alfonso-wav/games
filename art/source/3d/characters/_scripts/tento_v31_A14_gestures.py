# tento_v31_A14_gestures.py - T-037.A14b: los 6 clips de gestos de Tento v31 (probe, flag, victory, victory_loop, defeat, defeat_loop). Blender 5.x sin interfaz.
# Autora: Yumiko Abad (animadora). Plan: art/plans/T-037.A14-gestos-v31.md. NO EJECUTADO (L-080: el animador no tiene shell). Lo corre Miriam (tech-artist).
#
# --- EJECUCION (Miriam) ----------------------------------------------------------------------------------------------------
#   0. py_compile de este fichero.
#   1. Copia de trabajo de art/source/3d/characters/tento_v31_game_rig_c.blend (con lighten_scene() para quitar las hebras de pelo).
#   2. blender.exe -b <copia>.blend --python <este fichero> -- --a14 [--probe-dist 0.95] [--only probe,flag] [--save] [--no-checks]
#      Sin --only construye los 6 clips en el orden del plan s6: probe, flag, victory, victory_loop, defeat_loop, defeat.
#      El script hace solo el entorno si falta: exec de tento_v3_A6_limp.py, tools/lib/blender/tento_v31_adapt.py, calibrate_v3(), real_setup().
#      Desde un runner que ya los cargo, basta exec de este fichero y llamar main([...]) o a cada funcion (probe_reach(), build_probe(), a14_check("probe")...).
#   3. PARADA: probe_reach() es el primer paso. Si la vara no llega (A14e: probe 0,95 m y flag 0,92 m, menos 3 cm de tolerancia, agachando hasta el maximo de PROBE_CR/FLAG_CR; imprime A14_NEED por nivel y A14_SOLVE con la z de mano necesaria vs disponible) el script
#      imprime la cifra (JSON tras la linea 'A14_REACH') y sale con codigo 4 SIN construir nada. Devolver la cifra a Yumiko.
#   4. Salida: log con 'A14_CHECK <clip>' (criterios del plan s7), 'A14_SUMMARY' (JSON), y los comandos de tiras (anim_strips.py) a ejecutar despues.
#      Exportar el glb con tools/lib/blender/export_tento_v31.py (modo --real). El glTF no lleva pose_markers: las marcas viven en board.json.
#
# --- MARCAS (leidas del codigo, no de la spec) -------------------------------------------------------------------------------
#   game/scripts/mole/mole_animator.gd:31-32  ->  MARKER_IMPACT = &"impact", MARKER_PLANT = &"plant".
#   game/scripts/mole/mole_animator_tree.gd:216-219 (marker_table) -> frame = round(delay_s x fps), con character.probe_impact_delay_s (0,10) y
#   character.flag_impact_delay_s (0,12) de board.json y animation.fps (30): impact en f3 (clip probe) y plant en f4 (clip flag).
#   NO son 'probe_hit' ni 'flag_plant' (esos nombres eran del encargo). El script lee board.json y se para si los frames no son 3 y 4 (las claves estan hechas para eso).
#
# --- CONVENCIONES (las mismas de A11/A6) ---------------------------------------------------------------------------------------
#   Delante = -Y, izquierda = +X. Inclinar hacia delante = +x en Spine/Chest/Head. Giro a la derecha = -z. La vara esta a la derecha (-X).
#   Todas las longitudes salen del rig por estado (L_UP, L_LO, STICK_GRIP, stick_rest_points, ...): ninguna fija (L-106). Las cifras que quedan son de DISENO (spec/plan).
#   El brazo derecho no usa el `cap` 0,248 de v2: lo lleva cada estado (`cap` = 0,97 x (L_UP + L_LO) = 0,33 con el brazo v31b).
#   La mano derecha DESLIZA por la vara (estado `gs` = metros extra de punta a mano sobre el agarre natural; offset del hueso `stick`, como en v2): asi la vara
#   puede quedar inclinada 60 grados con el hombro a 0,3 m de la mano. Sin ese deslizamiento el sondeo no llegaria nunca.
import bpy, math, sys, os, json
import numpy as np
from mathutils import Vector, Matrix, Euler

_PRE = dict(globals())            # espacio de nombres antes de este fichero: las cadenas v2/v3 que se cargan despues no deben pisar mis nombres (ease, state_at, build_*, VL_N...)

ROOT = "."
SD = ROOT + "/art/source/3d/characters/_scripts/"
LIMP_SCRIPT = SD + "tento_v3_A6_limp.py"
ADAPT_SCRIPT = ROOT + "/tools/lib/blender/tento_v31_adapt.py"
LYING_SCRIPT = SD + "tento_lying_pose.py"
BOARD_JSON = ROOT + "/game/data/minesweeper3d/board.json"
PREV_DIR = ROOT + "/art/source/3d/_previews/gestos_v31"

FPS = 30
MARKER_IMPACT = "impact"          # = MoleAnimator.MARKER_IMPACT (mole_animator.gd:31)
MARKER_PLANT = "plant"            # = MoleAnimator.MARKER_PLANT (mole_animator.gd:32)
ORDER = ("probe", "flag", "victory", "victory_loop", "defeat_loop", "defeat")
LENGTHS = {"probe": 12, "flag": 12, "victory": 36, "victory_loop": 60, "defeat": 15, "defeat_loop": 60}
LOOPS = ("victory_loop", "defeat_loop")
CONTACT_Z = 0.003                 # la punta toca la losa (criterio z <= 0,005)
# T-037.A14e (Yumiko): rediseno del alcance. La vara v31 mide 0,721 m y el brazo 0,34 (tope 0,33): con el hombro a 0,885 la mano no baja a la vara
# a 60 grados (mano z 0,32 vs minima ~0,55). Cuenta de diseno (T=0,375 hombro-cadera, R=0,30 en el plano): el techo geometrico es ~1,0-1,03 m
# con la vara a 35-45 grados y agachado al maximo; 1,4 m no existe con esta vara. 0,95 m deja la punta ~0,10 m dentro de la losa de delante
# (borde cercano a 1,05 m del centro de la casilla, board.json tile_size_m 2,0 / tile_gap_m 0,1) cuando Tento esta en el centro de la suya.
# Se resuelve agachandose (tronco + rodilla sana + cadera adelantada: Tento se CARGA sobre la vara) y agarrando alto (GRIP_MAX_FRAC 0,94).
PROBE_DIST = 0.95                 # diseno (A14e): distancia horizontal pie sano -> punta en el sondeo (antes 1,4: inalcanzable)
PROBE_DIST_SLACK = 0.03           # tolerancia de la comprobacion de alcance (minimo 0,92)
PROBE_ANG = 46.0                  # diseno: angulo de la vara respecto a la vertical en el contacto (probe 41-51)
FLAG_ANG = 30.0                   # diseno: flag 25-35 y >= 15 grados mas empinada que probe (A14e: antes 60 / 45)
FLAG_DIST_RATIO = 0.97            # diseno: la baliza va a la misma losa que el sondeo (antes 0,74: caia en la propia losa de Tento)
try:    # board.json -> animation manda; si falta una clave o el fichero, valen los fijos de arriba
    with open(BOARD_JSON, encoding="utf-8") as _fh:
        _an = json.load(_fh).get("animation", {})
    PROBE_DIST = float(_an.get("probe_reach_m", PROBE_DIST))
    PROBE_ANG = float(_an.get("probe_stick_deg", PROBE_ANG))
    FLAG_ANG = float(_an.get("flag_stick_deg", FLAG_ANG))
except Exception:
    pass
GRIP_MAX_FRAC = 0.94             # la mano no sube mas de esta fraccion del largo de la vara (agarra a ~4 cm del pomo; antes 0,88)
CROUCH_MARGIN = 0.15              # nivel de agachado extra sobre el minimo que alcanza (margen geometrico)
# Agachado por gesto: (valor a nivel 0, valor a nivel 1). lean = grados extra de tronco, dz = Hips z extra (m, rodilla sana se dobla),
# fwd = Hips hacia delante (m, Tento cae sobre la vara). Nivel 0 = el estado de clavado de v31 (lean 9, dz -0,03); el script busca el minimo que llega.
PROBE_CR = dict(lean=(9.0, 38.0), dz=(-0.03, -0.12), fwd=(0.0, 0.15))
FLAG_CR = dict(lean=(12.0, 30.0), dz=(-0.06, -0.12), fwd=(0.0, 0.10))
DELAY = {"head": 1, "neck": 1, "snout": 2, "quiver": 1, "flags": 2}      # retrasos secundarios (plan 0.3)
CTX = {"PT": None}                # punta clavada (x, y) del clip en construccion
_B = {}
_NONE_SUB = [0.0]


class A14Stop(Exception):
    """Parada pedida por el plan (alcance insuficiente, marcas distintas de f3/f4, falta algun clip previo)."""


# ====================================================================================================================
# Entorno
# ====================================================================================================================
def _argv():
    a = sys.argv
    return a[a.index("--") + 1:] if "--" in a else []


def setup_env():
    """Idempotente: carga limp + adapt si faltan, fija 30 fps, calibra y mide la vara real. Devuelve los informes."""
    g = globals()
    if "limp_state" not in g or "hand_rotation" not in g:
        exec(open(LIMP_SCRIPT, encoding="utf-8").read(), g)
        _restore_mine()
    if "real_setup" not in g:
        exec(open(ADAPT_SCRIPT, encoding="utf-8").read(), g)
        _restore_mine()
    if "Tento_game" in bpy.data.objects and g.get("BODY_OBJ") not in bpy.data.objects:
        g["BODY_OBJ"] = "Tento_game"
    sc = bpy.context.scene
    sc.render.fps = FPS
    sc.render.fps_base = 1.0
    rep = {"check_v3_bones": check_v3_bones(), "calibrate_v3": calibrate_v3(), "real_setup": real_setup()}
    if rep["check_v3_bones"]:
        raise A14Stop("faltan huesos: %s" % rep["check_v3_bones"])
    if rep["calibrate_v3"].get("blocking"):
        raise A14Stop("calibrate_v3 bloquea: %s" % rep["calibrate_v3"]["blocking"])
    return rep


_PATCHED = ("pose_with_grip", "pose_deltas", "calibrate_v3", "limp_state", "configure", "leg_absolute", "arm_absolute", "stick_ends", "stick_rest_points",
            "real_setup", "L_UP", "L_LO", "L_THIGH", "L_SHIN", "STICK_GRIP", "STICK_LEN", "ANK_H", "FOOT_X", "HEEL", "BALL", "HIPS_Z", "HIP_Y", "HIPS_LIFT",
            "need_drop", "ankle_pitch_offsets", "two_bone", "arm_obj", "BODY_OBJ", "ARM", "SIDE_L", "HIP_JOINT_FIX", "LEG_SCALE", "idle_limp_state", "idle_limp_grip")


def _ensure_lying():
    """Carga tento_lying_pose.py (lying_state, ly_fit, ...) sin que su cadena v2 pise lo del adapt/v3."""
    g = globals()
    if "lying_state" in g and "pose_state" in g and "_ly_jerk" in g:
        return
    keep = {k: g[k] for k in _PATCHED if k in g}
    exec(open(LYING_SCRIPT, encoding="utf-8").read(), g)
    for k, v in keep.items():
        g[k] = v
    _restore_mine()


def _restore_mine():
    """Las cadenas v2 (A11_02, A13_*) redefinen ease, lerp_any, state_at, frame_state, DELAY, _build, build_probe, build_flag, VL_N, build_victory*...:
    se vuelven a poner las de este fichero tras cada exec (_MINE se rellena al final del fichero)."""
    globals().update(globals().get("_MINE", {}))


def marker_frames():
    """Frames de impact (probe) y plant (flag) como los calcula MoleAnimatorTree.marker_table(): round(delay x fps), mitad hacia arriba."""
    try:
        with open(BOARD_JSON, encoding="utf-8") as fh:
            cfg = json.load(fh)
    except Exception:
        cfg = {}
    ch = cfg.get("character", {}) if isinstance(cfg, dict) else {}
    fps = float(cfg.get("animation", {}).get("fps", FPS)) if isinstance(cfg, dict) else float(FPS)
    f_imp = int(math.floor(float(ch.get("probe_impact_delay_s", 0.10)) * fps + 0.5))
    f_pla = int(math.floor(float(ch.get("flag_impact_delay_s", 0.12)) * fps + 0.5))
    return {"fps": fps, MARKER_IMPACT: f_imp, MARKER_PLANT: f_pla}


# ====================================================================================================================
# Utilidades de estado e interpolacion
# ====================================================================================================================
def u_from(ang_deg, hd_deg):
    """Direccion punta -> agarre. ang = grados respecto a la vertical; hd = rumbo horizontal (0 = el agarre queda detras de la punta, +Y; 90 = hacia -X)."""
    a, h = math.radians(ang_deg), math.radians(hd_deg)
    return Vector((-math.sin(a) * math.sin(h), math.sin(a) * math.cos(h), math.cos(a))).normalized()


def _to_arm(v):
    return arm_obj().matrix_world.inverted() @ Vector(v)


def _compose(base_e, delta_e):
    """Euler XYZ (grados) de aplicar delta DESPUES de base (ejes del armature)."""
    Rb = Euler([math.radians(a) for a in base_e[:3]], "XYZ").to_matrix()
    Rd = Euler([math.radians(a) for a in delta_e[:3]], "XYZ").to_matrix()
    return tuple(math.degrees(a) for a in (Rd @ Rb).to_euler("XYZ"))


def _zero(x):
    if isinstance(x, dict):
        return {k: _zero(v) for k, v in x.items()}
    if isinstance(x, (tuple, list)):
        return tuple(_zero(v) for v in x)
    return 0.0


def lerp_any(a, b, t):
    if a is None and b is None:
        return None
    if a is None:
        a = _NONE_SUB[0]
    if b is None:
        b = _NONE_SUB[0]
    if isinstance(a, dict) or isinstance(b, dict):
        a = a if isinstance(a, dict) else _zero(b)
        b = b if isinstance(b, dict) else _zero(a)
        out = {}
        for k in set(a) | set(b):
            va = a[k] if k in a else _zero(b[k])
            vb = b[k] if k in b else _zero(a[k])
            out[k] = lerp_any(va, vb, t)
        return out
    if isinstance(a, (tuple, list)):
        return tuple(lerp_any(x, y, t) for x, y in zip(a, b))
    return a + (b - a) * t


def ease(name, t):
    t = max(0.0, min(1.0, t))
    if name == "out":
        return 1.0 - (1.0 - t) ** 2.2
    if name == "in":
        return t ** 2.0
    if name == "in14":                      # bajada de vara: llega con velocidad (plan 0.2)
        return t ** 1.4
    if name == "back":                      # remate con overshoot (~8 %)
        c1 = 1.1
        c3 = c1 + 1.0
        return 1.0 + c3 * (t - 1.0) ** 3 + c1 * (t - 1.0) ** 2
    if name == "hold":
        return 0.0
    if name == "lin":
        return t
    return t * t * (3.0 - 2.0 * t)


def state_at(keys, f):
    """keys = [(frame, estado, easing_hacia_esta_clave)]."""
    if f <= keys[0][0]:
        return keys[0][1]
    for (f0, s0, _e0), (f1, s1, e1) in zip(keys, keys[1:]):
        if f <= f1:
            return lerp_any(s0, s1, ease(e1, (f - f0) / float(f1 - f0)))
    return keys[-1][1]


def frame_state(keys, f):
    st = state_at(keys, f)
    st = {k: (dict(v) if isinstance(v, dict) else v) for k, v in st.items()}
    st["rot"] = dict(st["rot"])
    for key, dl in DELAY.items():
        sd = state_at(keys, f - dl)
        if key == "head":
            st["rot"]["Head"] = sd["rot"].get("Head", (0.0, 0.0, 0.0))
        elif key == "neck":
            st["rot"]["Neck"] = sd["rot"].get("Neck", (0.0, 0.0, 0.0))
        elif key == "snout":
            st["snout"] = sd["snout"]
        elif key == "quiver":
            st["quiver"] = sd["quiver"]
        elif key == "flags":
            st["flags"] = sd["flags"]
    return st


def lean(a, spine=0.55):
    """Inclinacion del tronco hacia delante (+) / atras (-) repartida en Spine y Chest (grados)."""
    return {"Spine": (spine * a, 0.0, 0.0), "Chest": ((1.0 - spine) * a, 0.0, 0.0)}


def nod(a, neck=0.4):
    """Cabeceo (+ = baja el hocico) repartido en Neck y Head."""
    return {"Neck": (neck * a, 0.0, 0.0), "Head": ((1.0 - neck) * a, 0.0, 0.0)}


def radd(*rots):
    """Suma dicts de rotaciones por hueso (grados, componente a componente)."""
    out = {}
    for r in rots:
        for k, v in r.items():
            o = out.get(k, (0.0, 0.0, 0.0))
            out[k] = (o[0] + v[0], o[1] + v[1], o[2] + v[2])
    return out


# ====================================================================================================================
# Base idle_limp f0 (referencia de todos los clips) y estado por defecto
# ====================================================================================================================
def base(force=False):
    """Mide una vez el estado de idle_limp f0 con las mismas formulas de build_idle_limp (tento_v3_A6_limp.py)."""
    if _B and not force:
        return _B
    arm = arm_obj()
    if arm.animation_data:
        arm.animation_data.action = None
    clear_pose(arm)
    n = globals()["IDLE_N"]
    dr = {}
    for i in (n - 1, 0, 1):
        dd, oo, ll = idle_limp_state(i)
        dr[i] = float(need_drop(arm, dd, oo, ll, 0.992))
    drop = max(0.25 * dr[n - 1] + 0.5 * dr[0] + 0.25 * dr[1] + 0.004, dr[0] + 0.002)
    clear_pose(arm)
    d, off, legs = idle_limp_state(0)
    off0 = (off["Hips"][0], 0.0, -drop)
    gs = idle_limp_grip()
    G0 = Vector(gs["G"])
    u0 = Vector(gs["u"]).normalized()
    pose_deltas(arm, d, {"Hips": off0}, None, None)
    Sh0 = arm.pose.bones["RightUpperArm"].head.copy()
    bone = arm.data.bones["stick"]
    rest = stick_rest_points()
    grip_rest = bone.matrix_local @ rest["grip"]
    g_rest = grip_rest - arm.data.bones["RightHand"].head_local
    _B.clear()
    _B.update(d=d, off0=off0, legs=legs, G0=G0, u0=u0, dG0=G0 - Sh0, Sh0=Sh0, g_rest=g_rest,
              stick_len=(rest["cap"] - rest["tip"]).length, ang0=math.degrees(math.acos(max(-1.0, min(1.0, u0.z)))),
              hd0=math.degrees(math.atan2(-u0.x, u0.y)), yaw=float(gs.get("yaw", 100.0)), pole=tuple(gs.get("pole", (-0.6, 1.0, 0.0))),
              thL0=float(legs["Left"][1]), ankR=Vector(legs["Right"][0]), drop=drop, tip0=Vector((0.0, 0.0, 0.0)))
    info = pose31(K31())
    _B["tip0"] = Vector(info["tip"])
    _NONE_SUB[0] = _B["tip0"].z
    return _B


def K31(**kw):
    """Estado de clave: parte de idle_limp f0 y sobrescribe. Angulos en grados, longitudes en metros.
    off = desplazamiento extra de Hips; rot = {hueso: (rx, ry, rz)} extra; dL/dR = (dx, dy, dz, d_cabeceo_pie) extra de los tobillos;
    thL = cabeceo del pie izq. (22 = de punta, 0 = plano); Gd = agarre extra (relativo al hombro); ghz = altura agarre-hombro;
    ang/hd = direccion de la vara; gs = deslizamiento de la mano por la vara; plant = peso de 'punta clavada' (1 = en CTX['PT']); tz = z de la punta clavada;
    tipz = z objetivo de la punta (cierre por medida; None = libre); Lw/Lik = pala izquierda por IK (dir x frac x largo de brazo, normal, yaw, polo)."""
    B = base_or_partial()
    st = dict(off=(0.0, 0.0, 0.0), rot={}, snout=0.0, whisker=0.0, quiver=(0.0, 0.0), flags=((0.0, 0.0), (0.0, 0.0), (0.0, 0.0)),
              dL=(0.0, 0.0, 0.0, 0.0), dR=(0.0, 0.0, 0.0, 0.0), thL=B["thL0"], Gd=(0.0, 0.0, 0.0), ghz=float(B["dG0"].z),
              ang=B["ang0"], hd=B["hd0"], gs=0.0, yaw=B["yaw"], pole=tuple(B["pole"]), plant=0.0, tz=CONTACT_Z, tipz=None, Lw=0.0,
              Lik=dict(dir=(0.2, -0.9, -0.3), frac=0.7, n=(0.2, -0.4, 1.0), yaw=100.0, pole=(0.6, 1.0, 0.1)))
    for k, v in kw.items():
        if k not in st:
            raise KeyError("K31: campo desconocido %s" % k)
        st[k] = dict(v) if isinstance(v, dict) else v
    return st


def base_or_partial():
    """K31() se llama dentro de base() (para medir tip0) cuando _B ya tiene lo necesario: devuelve _B tal cual."""
    return _B if _B else base()


def _deltas(st):
    B = base_or_partial()
    d = {k: tuple(v) for k, v in B["d"].items()}
    for bn, dl in st["rot"].items():
        d[bn] = _compose(d.get(bn, (0.0, 0.0, 0.0)), dl)
    sn = d.get("snout", (0.0, 0.0, 0.0))
    d["snout"] = (sn[0] + st["snout"], sn[1], sn[2])
    if st["whisker"]:
        d["whisker"] = (st["whisker"], 0.0, 0.0)
    q = d.get("quiver", (0.0, 0.0, 0.0))
    d["quiver"] = (q[0] + st["quiver"][0], q[1] + st["quiver"][1], q[2])
    for i, k in enumerate(("flag_1", "flag_2", "flag_3")):
        fl = d.get(k, (0.0, 0.0, 0.0))
        d[k] = (fl[0] + st["flags"][i][0], fl[1] + st["flags"][i][1], fl[2])
    d["LeftToes"] = (-max(0.0, st["thL"]), 0.0, 0.0)
    return d


def _offsets(st):
    B = base_or_partial()
    o = B["off0"]
    return {"Hips": (o[0] + st["off"][0], o[1] + st["off"][1], o[2] + st["off"][2])}


def _legs(st):
    """Tobillos como en idle_limp_state (pata mala de punta, 0,12 m atras), mas los desplazamientos del estado."""
    B = base_or_partial()
    thL = float(st["thL"])
    fo, z = ankle_pitch_offsets(thL)
    lx = FOOT_X + 0.01
    ly = -(-0.12 + fo)
    dl, dr_ = st["dL"], st["dR"]
    rx, ry, rz = B["legs"]["Right"][0]
    return {"Left": (Vector((lx + dl[0], ly + dl[1], z + dl[2])), thL + dl[3]),
            "Right": (Vector((rx + dr_[0], ry + dr_[1], rz + dr_[2])), B["legs"]["Right"][1] + dr_[3])}


_MX = Matrix.Diagonal((-1, 1, 1))


def left_ik31(arm, lik):
    """IK de la pala izquierda: muneca a frac x largo del brazo del hombro, en la direccion `dir` (sin longitudes fijas)."""
    SL = arm.pose.bones["LeftUpperArm"].head.copy()
    w = Vector(lik["dir"]).normalized() * (float(lik["frac"]) * (L_UP + L_LO))
    n = Vector(lik["n"])
    n = Vector((-n.x, n.y, n.z))
    Rh = _MX @ hand_rotation(n, lik.get("yaw", 100.0)) @ _MX
    return arm_absolute(arm, "Left", SL, SL + w, Rh, lik.get("pole", (0.6, 1.0, 0.0)))


def pose31(st, keyframe=None, refine=3):
    """Pone el personaje en el estado `st` (y opcionalmente inserta claves). La punta se ajusta POR MEDIDA con stick_ends() de la vara real."""
    B = base_or_partial()
    arm = arm_obj()
    deltas = _deltas(st)
    offs = _offsets(st)
    pose_deltas(arm, deltas, offs, None, None)
    absolute = {}
    for side, (ankle, fdeg) in _legs(st).items():
        Hh = arm.pose.bones[side + "UpperLeg"].head.copy()
        ab, _kn, _an = leg_absolute(arm, side, Hh, Vector(ankle), fdeg)
        absolute.update(ab)
    Sh = arm.pose.bones["RightUpperArm"].head.copy()
    if st["Lw"] > 1e-3:
        fk = {bn: arm.pose.bones[bn].matrix.to_3x3().to_quaternion() for bn in ("LeftUpperArm", "LeftLowerArm", "LeftHand")}
        abl, _el, _al = left_ik31(arm, st["Lik"])
        wl = max(0.0, min(1.0, float(st["Lw"])))
        for bn, q0 in fk.items():
            absolute[bn] = q0.slerp(Matrix(abl[bn]).to_quaternion(), wl).to_matrix()
    u = u_from(st["ang"], st["hd"])
    g = STICK_GRIP + float(st["gs"])
    Rh = hand_rotation(u, st["yaw"])
    cap = float(st.get("cap") or 0.97 * (L_UP + L_LO))
    w = max(0.0, min(1.0, float(st["plant"])))
    Gf = Sh + Vector((B["dG0"].x, B["dG0"].y, st["ghz"])) + Vector(st["Gd"])
    PT = CTX["PT"]
    Tp = Vector((PT[0], PT[1], st["tz"])) if PT is not None else None
    G = Gf.lerp(Tp + u * g, w) if (Tp is not None and w > 1e-6) else Gf
    stick_off = tuple(u * (STICK_GRIP - g))
    res = {}

    def apply(Gv, kf):
        Wr = Gv - Rh @ B["g_rest"]
        v = Wr - Sh
        clamped = v.length > cap
        if clamped:
            Wr = Sh + v * (cap / v.length)
        ab, _e, _a = arm_absolute(arm, "Right", Sh, Wr, Rh, st["pole"])
        ab2 = dict(absolute)
        ab2.update(ab)
        o2 = dict(offs)
        o2["stick"] = stick_off
        pose_deltas(arm, deltas, o2, kf, None, ab2)
        bpy.context.view_layer.update()
        tp, gp, _cp = stick_ends()
        res.update(tip=_to_arm(tp), grip=_to_arm(gp), W=Wr, Sh=Sh, G=Gv, clamped=clamped, wd=(Wr - Sh).length, cap=cap)
        return res["tip"]

    # A14m: el eje real de la vara (stick_ends) se desvia ~3 grados de u con hand_rotation(u): se corrige el rumbo de la mano (dos pasadas) para que el
    # eje real coincida con u, que es lo que supone el solver. Sin esto el ajuste por medida empuja la mano al tope del brazo y la punta queda 1,5 cm alta.
    u_h = Vector(u)
    for _c in range(2):
        apply(G, None)
        ax = (res["grip"] - res["tip"]).normalized()
        e = ax - u
        if e.length < 2e-3:
            break
        u_h = (u_h - e).normalized()
        Rh = hand_rotation(u_h, st["yaw"])
    for _ in range(refine):
        tip = apply(G, None)
        err = None
        if Tp is not None and w >= 0.999:
            err = Tp - tip
        elif st["tipz"] is not None:
            err = Vector((0.0, 0.0, float(st["tipz"]) - tip.z))
        if err is None or err.length < 5e-4:
            break
        G = G + err
    apply(G, keyframe)
    return dict(res)


# ====================================================================================================================
# Alcance (paso 0): hasta donde llega la punta con el brazo v31b
# ====================================================================================================================
def crouch_ps(cr, c):
    """Agachado a nivel c (0..1) de un dict CR: devuelve ps = dict(lean, dz, fwd, c)."""
    c = max(0.0, min(1.0, float(c)))
    return dict(lean=cr["lean"][0] + c * (cr["lean"][1] - cr["lean"][0]), dz=cr["dz"][0] + c * (cr["dz"][1] - cr["dz"][0]),
                fwd=cr["fwd"][0] + c * (cr["fwd"][1] - cr["fwd"][0]), c=c)


def _plant_state(ps, **kw):
    """Estado del cuerpo en el momento de clavar (para medir el hombro). ps = dict(lean, dz, fwd): tronco, Hips z y Hips adelante (-y)."""
    return K31(off=(0.0, -float(ps["fwd"]), float(ps["dz"])), rot=lean(float(ps["lean"])), **kw)


def reach_for(ang, ps, yaw=None, hd=0.0, n_gs=15):
    """Maximo alcance horizontal pie sano -> punta con la punta en CONTACT_Z, vara a `ang` de la vertical y el hombro del estado de clavado `ps`.
    Barre el deslizamiento de la mano por la vara (0 .. GRIP_MAX_FRAC x largo - agarre natural). Devuelve el mejor (el que mas lejos llega)."""
    B = base_or_partial()
    arm = arm_obj()
    st = _plant_state(ps)
    pose_deltas(arm, _deltas(st), _offsets(st), None, None)
    Sh = arm.pose.bones["RightUpperArm"].head.copy()
    u = u_from(ang, hd)
    Rh = hand_rotation(u, B["yaw"] if yaw is None else yaw)
    cap = 0.97 * (L_UP + L_LO)
    ank = B["ankR"]
    gs_max = max(0.0, GRIP_MAX_FRAC * B["stick_len"] - STICK_GRIP)
    best = dict(ang=ang, dist=0.0, gs=0.0, f=0.0, ok=False, tip=None, Sh=Sh)
    for k in range(n_gs + 1):
        gs = gs_max * k / float(n_gs)
        g = STICK_GRIP + gs
        Gz = CONTACT_Z + g * u.z
        f_ok = None
        f = 0.0
        while f <= 1.6:
            G = Vector((Sh.x + B["dG0"].x, Sh.y - f, Gz))
            W = G - Rh @ B["g_rest"]
            if (W - Sh).length <= cap:
                f_ok = f
            elif f_ok is not None:
                break
            f += 0.002
        if f_ok is None:
            continue
        G = Vector((Sh.x + B["dG0"].x, Sh.y - f_ok, Gz))
        tip = G - u * g
        dist = math.hypot(tip.x - ank.x, tip.y - ank.y)
        if dist > best["dist"]:
            best.update(dist=dist, gs=gs, f=f_ok, ok=True, tip=tip, g=g, hand_z=Gz)
    return best


def solve_crouch(ang, cr, target, label):
    """Nivel de agachado MINIMO (pasos de 0,1) con el que la punta llega a `target` (menos PROBE_DIST_SLACK); a ese nivel se suma CROUCH_MARGIN.
    Imprime una linea A14_NEED por nivel: z de mano NECESARIA (hombro z - tope del brazo) frente a la DISPONIBLE (punta en la losa + agarre x cos(ang)).
    Devuelve dict(ok, c, ps, r, need_z, avail_z, margin_z). Si ni a nivel 1 llega: ok=False con la cifra del nivel 1."""
    cap = 0.97 * (L_UP + L_LO)
    want = float(target) - PROBE_DIST_SLACK
    pick = None
    last = None
    for i in range(11):
        c = i / 10.0
        ps = crouch_ps(cr, c)
        r = reach_for(ang, ps)
        need_z = r["Sh"].z - cap
        avail_z = r.get("hand_z", CONTACT_Z + (STICK_GRIP + r["gs"]) * math.cos(math.radians(ang)))
        print("A14_NEED %s ang=%g c=%.1f lean=%.1f dz=%.3f fwd=%.3f | hombro_z=%.3f mano_z_necesaria>=%.3f disponible=%.3f | alcance=%.3f (pide %.3f) %s"
              % (label, ang, c, ps["lean"], ps["dz"], ps["fwd"], r["Sh"].z, need_z, avail_z, r["dist"], want, "OK" if (r["ok"] and r["dist"] >= want) else "no"))
        last = (c, ps, r, need_z, avail_z)
        if r["ok"] and r["dist"] >= want:
            pick = last
            break
    ok = pick is not None
    c, ps, r, need_z, avail_z = pick if ok else last
    if ok:
        c = min(1.0, c + CROUCH_MARGIN)
        ps = crouch_ps(cr, c)
        r = reach_for(ang, ps)
        need_z = r["Sh"].z - cap
        avail_z = r.get("hand_z", CONTACT_Z + (STICK_GRIP + r["gs"]) * math.cos(math.radians(ang)))
        ok = bool(r["ok"] and r["dist"] >= want)
    print("A14_SOLVE %s %s" % (label, json.dumps(dict(ok=ok, ang=ang, c=round(c, 2), lean=round(ps["lean"], 1), dz=round(ps["dz"], 3), fwd=round(ps["fwd"], 3),
                                                      hombro_z=round(r["Sh"].z, 3), mano_z_necesaria=round(need_z, 3), mano_z_disponible=round(avail_z, 3),
                                                      margen_z=round(avail_z - need_z, 3), alcance=round(r["dist"], 3), pedido=round(want, 3),
                                                      deslizamiento=round(r["gs"], 3)))))
    return dict(ok=ok, c=c, ps=ps, r=r, need_z=need_z, avail_z=avail_z, margin_z=avail_z - need_z)


def probe_reach(dist=None, lean_deg=None):
    """PASO 0 (A14e). Para probe Y flag: busca el agachado minimo (+ CROUCH_MARGIN) con el que la punta llega a la distancia pedida
    e imprime la z de mano NECESARIA frente a la DISPONIBLE (A14_NEED / A14_SOLVE / A14_REACH). Guarda los dos agachados en CTX['solved'].
    ok = ambos gestos cierran con margen; main() se para si no. lean_deg se ignora (queda por compatibilidad)."""
    dist = PROBE_DIST if dist is None else float(dist)
    B = base_or_partial()
    sp = solve_crouch(PROBE_ANG, PROBE_CR, dist, "probe")
    sf = solve_crouch(FLAG_ANG, FLAG_CR, dist * FLAG_DIST_RATIO, "flag")
    CTX["solved"] = {"probe": sp, "flag": sf}
    rep = dict(target_m=dist, flag_target_m=round(dist * FLAG_DIST_RATIO, 3), slack_m=PROBE_DIST_SLACK, ang=PROBE_ANG, flag_ang=FLAG_ANG,
               reach_m=round(sp["r"]["dist"], 3), flag_reach_m=round(sf["r"]["dist"], 3), grip_slide_m=round(sp["r"]["gs"], 3), flag_grip_slide_m=round(sf["r"]["gs"], 3),
               crouch_c=round(sp["c"], 2), flag_crouch_c=round(sf["c"], 2), hand_z_need=round(sp["need_z"], 3), hand_z_avail=round(sp["avail_z"], 3),
               flag_hand_z_need=round(sf["need_z"], 3), flag_hand_z_avail=round(sf["avail_z"], 3),
               STICK_GRIP=round(STICK_GRIP, 3), stick_len=round(B["stick_len"], 3), arm_len=round(L_UP + L_LO, 3), cap=round(0.97 * (L_UP + L_LO), 3),
               shoulder_z=round(sp["r"]["Sh"].z, 3), flag_shoulder_z=round(sf["r"]["Sh"].z, 3), ok=bool(sp["ok"] and sf["ok"]))
    print("A14_REACH " + json.dumps(rep))
    return rep


def plant_geometry(ang, ps, target_dist):
    """Punta clavada (x, y) y deslizamiento de mano para `ang`, el agachado `ps` y la distancia pedida (o la maxima si no llega)."""
    B = base_or_partial()
    r = reach_for(ang, ps)
    if not r["ok"]:
        raise A14Stop("sin alcance para ang=%s ps=%s" % (ang, ps))
    arm = arm_obj()
    st = _plant_state(ps)
    pose_deltas(arm, _deltas(st), _offsets(st), None, None)
    Sh = arm.pose.bones["RightUpperArm"].head.copy()
    u = u_from(ang, 0.0)
    Rh = hand_rotation(u, B["yaw"])
    cap = 0.97 * (L_UP + L_LO)
    ank = B["ankR"]
    want = min(target_dist, r["dist"] * 0.985)
    gs_max = max(0.0, GRIP_MAX_FRAC * B["stick_len"] - STICK_GRIP)
    pick = None
    for k in range(25):                                      # la mano mas baja (gs menor) que llega a `want`
        gs = gs_max * k / 24.0
        g = STICK_GRIP + gs
        Gz = CONTACT_Z + g * u.z
        lo, hi, fbest = 0.0, 1.6, None
        f = 0.0
        while f <= 1.6:
            G = Vector((Sh.x + B["dG0"].x, Sh.y - f, Gz))
            if ((G - Rh @ B["g_rest"]) - Sh).length <= cap:
                fbest = f
            elif fbest is not None:
                break
            f += 0.002
        if fbest is None:
            continue
        # dentro de [0, fbest] la distancia crece con f: se toma el f que da `want`
        for f in (x * 0.002 for x in range(int(fbest / 0.002) + 1)):
            G = Vector((Sh.x + B["dG0"].x, Sh.y - f, Gz))
            tip = G - u * g
            if math.hypot(tip.x - ank.x, tip.y - ank.y) >= want:
                pick = dict(gs=gs, tip=tip, dist=math.hypot(tip.x - ank.x, tip.y - ank.y))
                break
        if pick:
            break
    if pick is None:
        raise A14Stop("no hay agarre que alcance %.3f m con ang=%s" % (want, ang))
    return dict(PT=(pick["tip"].x, pick["tip"].y), gs=pick["gs"], dist=pick["dist"], wanted=target_dist, reach=r["dist"])


# ====================================================================================================================
# Accion: crear, cerrar, marcas
# ====================================================================================================================
def _fcs(act):
    try:
        return list(act.fcurves)
    except Exception:
        out = []
        for lay in act.layers:
            for stp in lay.strips:
                for cb in stp.channelbags:
                    out.extend(cb.fcurves)
        return out


def _new_act(name):
    arm = arm_obj()
    if arm.animation_data is None:
        arm.animation_data_create()
    old = bpy.data.actions.get(name)
    if old:
        old.use_fake_user = False
        arm.animation_data.action = None
        bpy.data.actions.remove(old)
    act = bpy.data.actions.new(name)
    act.use_fake_user = True
    arm.animation_data.action = act
    clear_pose(arm)
    return act


def _fin(act, n, cyclic=False, marks=()):
    arm = arm_obj()
    act.use_frame_range = True
    act.frame_start = 0
    act.frame_end = n
    for fc in _fcs(act):
        for kp in fc.keyframe_points:
            kp.interpolation = "BEZIER"
    if cyclic:
        try:
            act.use_cyclic = True
        except Exception:
            pass
    for nm, fr in marks:
        try:
            m = act.pose_markers.new(nm)
            m.frame = fr
        except Exception:
            pass
    arm.animation_data.action = None
    clear_pose(arm)


def _build(name, keys, n, extra=None, marks=(), final_state=None):
    """Una clave por frame (IK resuelta en cada frame y pasada a FK), de f0 a fN. final_state fuerza el estado exacto del ultimo frame (empalmes)."""
    act = _new_act(name)
    infos = {}
    for f in range(n + 1):
        st = final_state if (final_state is not None and f == n) else frame_state(keys, f)
        if extra:
            st = extra(st, f)
        infos[f] = pose31(st, keyframe=f)
    _fin(act, n, cyclic=(name in LOOPS), marks=marks)
    return infos


# ====================================================================================================================
# probe y flag
# ====================================================================================================================
LIK_PROBE = dict(dir=(-0.15, -0.93, -0.33), frac=0.95, n=(0.2, -0.4, 1.0), yaw=100.0, pole=(0.6, 1.0, 0.2))


def _need_marks():
    mk = marker_frames()
    if mk[MARKER_IMPACT] != 3 or mk[MARKER_PLANT] != 4:
        raise A14Stop("las marcas de board.json caen en f%s (impact) y f%s (plant); las claves de este script estan hechas para f3 y f4" % (mk[MARKER_IMPACT], mk[MARKER_PLANT]))
    return mk


def probe_keys(P):
    a, gs, ps = P["ang"], P["gs"], P["ps"]
    a0 = base_or_partial()["ang0"]
    pl = dict(plant=1.0, ang=a, gs=gs, Lw=1.0, Lik=LIK_PROBE)

    def pk(**kw):
        d = dict(pl)
        d.update(kw)
        return K31(**d)

    def cz(k):
        """Agachado a fraccion k del de clavado (A14e): Hips (adelante y abajo), tronco y pata mala acompanando (arrastra y despega 1,5 cm). k=1 en todo frame con la vara clavada."""
        return dict(off=(0.0, -k * ps["fwd"], k * ps["dz"]), ln=lean(k * ps["lean"]), dL=(0.0, -0.5 * k * ps["fwd"], 0.015 * k, 0.0))
    ks = [(0, K31(), "smooth")]
    z = cz(0.2)
    ks.append((1, K31(off=z["off"], rot=radd(z["ln"], nod(3.0)), dL=z["dL"], ang=a0 + 0.5 * (a - a0), gs=0.4 * gs, tipz=0.10, Lw=0.3, Lik=LIK_PROBE), "smooth"))
    z = cz(0.65)
    ks.append((2, K31(off=z["off"], rot=radd(z["ln"], nod(0.0)), dL=(0.0, z["dL"][1], 0.02, 0.0), ang=a + 2.0, gs=0.7 * gs, plant=0.35, tipz=0.30,
                      Lw=1.0, Lik=LIK_PROBE), "smooth"))
    z = cz(1.0)                                                                                                    # f3-f8: vara clavada, mismo agachado (si el hombro sube, el brazo no llega)
    ks.append((3, pk(off=z["off"], rot=radd(z["ln"], nod(-2.0)), dL=z["dL"]), "in14"))                              # TOC (impact = f3): punta en la losa
    ks.append((4, pk(off=z["off"], rot=radd(z["ln"], nod(3.0)), dL=z["dL"], tz=CONTACT_Z + 0.015, snout=15.0), "back"))      # rebote 1,5 cm; el hocico (retraso 2) baja despues
    ks.append((5, pk(off=z["off"], rot=radd(z["ln"], nod(12.0)), dL=z["dL"], snout=18.0), "out"))
    ks.append((7, pk(off=z["off"], rot=radd(z["ln"], nod(17.0)), dL=z["dL"], snout=20.0), "smooth"))
    ks.append((8, pk(off=z["off"], rot=radd(z["ln"], nod(17.0)), dL=z["dL"], snout=18.0), "smooth"))
    z = cz(0.97)
    ks.append((9, pk(off=z["off"], rot=radd(z["ln"], nod(8.0)), dL=z["dL"], snout=8.0, plant=0.9, Lw=0.8), "smooth"))
    z = cz(0.3)
    ks.append((10, K31(off=z["off"], rot=radd(z["ln"], nod(2.0)), dL=z["dL"], snout=2.0, ang=a0 + 0.3 * (a - a0), gs=0.2 * gs, tipz=0.05, Lw=0.5, Lik=LIK_PROBE), "smooth"))
    z = cz(0.08)
    ks.append((11, K31(off=z["off"], rot=z["ln"], dL=z["dL"], tipz=0.0, Lw=0.2, Lik=LIK_PROBE), "smooth"))
    ks.append((12, K31(), "out"))
    return ks


def build_probe(P=None):
    """Clip probe: 12 f, sin bucle, impact en f3 (calculado de board.json). Antes llama a probe_reach()."""
    _need_marks()
    base()
    if P is None:
        sv = (CTX.get("solved") or {}).get("probe") or solve_crouch(PROBE_ANG, PROBE_CR, PROBE_DIST, "probe")
        if not sv["ok"]:
            raise A14Stop("probe: ni agachado al maximo llega a %.3f m" % PROBE_DIST)
        gp = plant_geometry(PROBE_ANG, sv["ps"], PROBE_DIST)
        P = dict(ang=PROBE_ANG, gs=gp["gs"], PT=gp["PT"], dist=gp["dist"], ps=sv["ps"])
    CTX["PT"] = P["PT"]
    _need_marks()
    CTX["last_probe"] = P
    return _build("probe", probe_keys(P), LENGTHS["probe"], marks=((MARKER_IMPACT, 3),), final_state=K31())


def flag_keys(P):
    a, gs, ps = P["ang"], P["gs"], P["ps"]
    a0 = base_or_partial()["ang0"]
    pl = dict(plant=1.0, ang=a, gs=gs)

    def pk(**kw):
        d = dict(pl)
        d.update(kw)
        return K31(**d)

    def cz(k):
        """Agachado a fraccion k del de clavado (A14e): Hips adelante y abajo, tronco; el clavado cae sobre la vara. k ~ 1 en todo frame con la vara clavada."""
        return dict(off=(0.0, -k * ps["fwd"], k * ps["dz"]), ln=lean(k * ps["lean"]), dy=-0.5 * k * ps["fwd"], dz=0.015 * k)
    ks = [(0, K31(), "smooth")]
    ks.append((1, K31(off=(0.0, 0.0, -0.005), rot=lean(-2.0), ang=a0 + 0.3 * (a - a0), gs=0.5 * gs, tipz=0.30, ghz=0.02, dL=(0.0, 0.0, 0.0, 0.0)), "smooth"))
    ks.append((2, K31(off=(0.0, 0.0, 0.01), rot=radd(lean(0.0), nod(-2.0)), dL=(0.0, -0.025, 0.025, 0.0), ang=a, gs=gs, ghz=0.06), "smooth"))                   # mano >= 0,05 por encima del hombro
    z = cz(0.6)
    ks.append((3, K31(off=z["off"], rot=radd(z["ln"], nod(3.0)), dL=(0.0, -0.08 + z["dy"], z["dz"], 0.0), ang=a, gs=gs, ghz=0.0, plant=0.5, tipz=0.42), "in14"))   # bajada rapida
    z = cz(1.0)
    ks.append((4, pk(off=z["off"], rot=radd(z["ln"], nod(4.0)), dL=(0.0, -0.08 + z["dy"], z["dz"], 0.0)), "in"))                                               # PLANT (plant = f4)
    z = cz(0.99)
    ks.append((5, pk(off=z["off"], rot=radd(z["ln"], nod(5.0)), dL=(0.0, -0.08 + z["dy"], z["dz"], 0.0), quiver=(4.0, 0.0), flags=((3.2, 0.0), (-2.6, 0.0), (2.0, 0.0))), "back"))
    z = cz(0.97)
    ks.append((6, pk(off=z["off"], rot=radd(z["ln"], nod(5.0)), dL=(0.0, -0.06 + z["dy"], z["dz"], 0.0), quiver=(-2.0, 0.0), flags=((-1.6, 0.0), (1.3, 0.0), (-1.0, 0.0))), "out"))
    z = cz(0.93)
    ks.append((8, pk(off=z["off"], rot=radd(z["ln"], nod(2.0)), dL=(0.0, -0.03 + z["dy"], z["dz"], 0.0), plant=1.0, quiver=(0.8, 0.0)), "smooth"))
    z = cz(0.8)
    ks.append((9, pk(off=z["off"], rot=z["ln"], dL=(0.0, -0.015 + z["dy"], z["dz"], 0.0), plant=0.7, tipz=0.02), "smooth"))
    ks.append((11, K31(off=(0.0, 0.0, -0.004), rot=lean(1.0), tipz=0.0, Lw=0.0), "smooth"))
    ks.append((12, K31(), "out"))
    return ks


def build_flag(P=None):
    """Clip flag: 12 f, sin bucle, plant en f4. La vara llega mas empinada y mas rapida que en probe. Sin palmadita al carcaj (V.9)."""
    _need_marks()
    base()
    if P is None:
        probe = CTX.get("last_probe") or {}
        want = (probe.get("dist") or PROBE_DIST) * FLAG_DIST_RATIO
        sv = (CTX.get("solved") or {}).get("flag") or solve_crouch(FLAG_ANG, FLAG_CR, want, "flag")
        if not sv["ok"]:
            raise A14Stop("flag: ni agachado al maximo llega a %.3f m" % want)
        gp = plant_geometry(FLAG_ANG, sv["ps"], want)
        P = dict(ang=FLAG_ANG, gs=gp["gs"], PT=gp["PT"], dist=gp["dist"], ps=sv["ps"])
    CTX["PT"] = P["PT"]
    CTX["last_flag"] = P
    return _build("flag", flag_keys(P), LENGTHS["flag"], marks=((MARKER_PLANT, 4),), final_state=K31())


# ====================================================================================================================
# victory / victory_loop
# ====================================================================================================================
VL_N = 60


def _vl_b(i):
    """Respiracion de jadeo que se calma: corta (f0-20, 60 %) y larga (f20-60, 100 %). b(0) = b(60) = 0."""
    i = i % VL_N
    if i < 20:
        return 0.6 * 0.5 * (1.0 - math.cos(2.0 * math.pi * i / 20.0))
    return 0.5 * (1.0 - math.cos(2.0 * math.pi * (i - 20) / 40.0))


def _vl_sniff(i):
    i = i % VL_N
    if 40 <= i <= 46:
        return math.sin(math.pi * (i - 40) / 6.0) ** 2
    return 0.0


def _vl_rest(**over):
    """Reposo de la victoria: vara clavada en el sitio del idle, pelvis 3 cm hacia la vara (-X), tronco colgando de ella, pata mala plana y descansando."""
    kw = dict(plant=1.0, off=(-0.03, 0.0, -0.02), rot=radd(lean(5.0), nod(5.0)), thL=4.0, dL=(0.0, 0.0, 0.0, 0.0))
    kw.update(over)
    return kw


def vl_state(i):
    """victory_loop en el frame i (periodico: f60 = f0). Chest +-2,5 grados, Hips z +0,006, cabeza -3, hocico 3 grados a f40-46."""
    b = _vl_b(i)
    bq = _vl_b(i - DELAY["quiver"])
    bf = _vl_b(i - DELAY["flags"])
    kw = _vl_rest()
    st = K31(**kw)
    st["rot"] = radd(st["rot"], {"Chest": (-2.5 * b, 0.0, 0.0), "Head": (-3.0 * b, 0.0, 0.0), "Spine": (-0.8 * b, 0.0, 0.0)})
    st["off"] = (st["off"][0], st["off"][1], st["off"][2] + 0.006 * b)
    st["snout"] = 3.0 * _vl_sniff(i - DELAY["snout"])
    st["quiver"] = (-1.0 * bq, 0.0)
    st["flags"] = tuple((-1.0 * bf * m, 0.0) for m in (0.8, -0.65, 0.5))
    return st


def victory_keys():
    ks = [(0, K31(), "smooth")]
    ks.append((3, K31(off=(0.0, 0.0, 0.0), rot=radd(lean(-2.0), nod(-2.0)), tipz=0.06, dL=(0.0, 0.0, 0.005, 0.0)), "smooth"))
    ks.append((6, K31(rot=radd(lean(-3.0), nod(-4.0)), tipz=0.12, dL=(0.0, 0.0, 0.01, 0.0)), "smooth"))                         # sube 0,12 con esfuerzo
    ks.append((8, K31(rot=radd(lean(-1.0), nod(-2.0)), tipz=0.07, off=(0.0, 0.0, -0.004), dL=(0.0, 0.0, 0.01, 0.0)), "smooth"))
    ks.append((9, K31(plant=1.0, off=(0.0, 0.0, -0.01), rot=lean(1.0), dL=(0.0, 0.0, 0.0, 0.0)), "in"))                       # GOLPE 1 (flojo)
    ks.append((10, K31(tipz=0.05, off=(0.0, 0.0, -0.006), rot=lean(0.0)), "out"))
    ks.append((14, K31(tipz=0.14, off=(0.0, 0.0, 0.0), rot=lean(-1.0), dL=(0.0, 0.0, 0.0, 0.0)), "smooth"))
    ks.append((16, K31(tipz=0.16, rot=lean(-1.0)), "smooth"))                                                                     # sube 0,16 (mas alto que el primero)
    ks.append((17, K31(tipz=0.15, rot=lean(-1.0)), "smooth"))
    ks.append((18, K31(**_vl_rest(off=(-0.012, 0.0, -0.045), rot=radd(lean(6.0), nod(2.0)), thL=22.0)), "in14"))             # GOLPE 2 (mas fuerte, 1,3x)
    ks.append((19, K31(**_vl_rest(off=(-0.018, 0.0, -0.035), rot=radd(lean(5.0), nod(2.0)), thL=18.0)), "back"))             # rebota 1 cm
    ks.append((21, K31(**_vl_rest(off=(-0.02, 0.0, -0.04), rot=radd(lean(6.0), nod(3.0)), thL=12.0)), "out"))
    ks.append((24, K31(**_vl_rest(off=(-0.026, 0.0, -0.035), rot=radd(lean(5.0), nod(3.0), {"Chest": (-2.0, 0.0, 0.0)}), thL=8.0)), "smooth"))
    ks.append((30, K31(**_vl_rest(off=(-0.03, 0.0, -0.02), rot=radd(lean(5.0), nod(1.0), {"Chest": (-4.0, 0.0, 0.0)}), thL=4.0)), "smooth"))     # inhalacion larga
    ks.append((33, K31(**_vl_rest(off=(-0.03, 0.0, -0.02), rot=radd(lean(5.0), nod(5.0)), thL=4.0)), "smooth"))
    ks.append((36, vl_state(0), "smooth"))
    # hocico: dos sacudidas lentas de ~6 grados (f24-32 sin retraso; se ve 2 f despues)
    for f, v in ((26, 6.0), (28, 0.0), (30, 5.0), (32, 0.0)):
        for i, (kf, kst, ke) in enumerate(ks):
            if kf == f:
                kst["snout"] = v
    ks_ex = {26: 6.0, 28: 0.0, 32: 0.0}
    present = {kf for kf, _s, _e in ks}
    for f, v in ks_ex.items():
        if f not in present:
            ks.append((f, K31(**_vl_rest(off=(-0.028, 0.0, -0.028), rot=radd(lean(5.0), nod(4.0)), thL=6.0), snout=v), "smooth"))
    ks.sort(key=lambda k: k[0])
    for kf, kst, ke in ks:
        if kf == 30:
            kst["snout"] = 5.0
    return ks


def build_victory():
    """Clip victory: 36 f, sin bucle. f36 = victory_loop f0 exacto. Dos golpes de vara cansados (f9 flojo, f18 con 1,3x de velocidad), inhalacion y hocico."""
    base()
    CTX["PT"] = (base()["tip0"].x, base()["tip0"].y)
    return _build("victory", victory_keys(), LENGTHS["victory"], final_state=vl_state(0))


def build_victory_loop():
    """Clip victory_loop: 60 f, bucle. Una sola idea: el jadeo que se calma. f60 = f0."""
    base()
    CTX["PT"] = (base()["tip0"].x, base()["tip0"].y)
    act = _new_act("victory_loop")
    infos = {}
    for f in range(VL_N + 1):
        infos[f] = pose31(vl_state(f % VL_N), keyframe=f)
    _fin(act, VL_N, cyclic=True)
    return infos


# ====================================================================================================================
# defeat_loop (cine_lying + tos) y defeat (empujon + caida)
# ====================================================================================================================
def _cough(i):
    """Envolvente de la tos: espasmo grande f8-14 (sube en 2 f, baja en 4) y menor (60 %) f38-42."""
    return _ly_jerk(i, 8, 2, 4) + 0.6 * _ly_jerk(i, 38, 2, 2)


def dloop_state(i):
    """Estado S de A11_02 (lo consume pose_state de la cadena v2): cine_lying en el frame i + dos tosidos. Periodico (60 f)."""
    N = globals()["LY_N"]
    st = lying_state(i % N)
    c = _cough(i % N)
    o = st["off"]
    st["off"] = (o[0], o[1], o[2] + 0.02 * c)                                  # la espalda sube 2 cm
    h = st["head"]
    st["head"] = (h[0] - 8.0 * c, h[1], h[2])                                 # el hocico se despega ~2 cm (signo: + = baja; comprobar con la tira)
    ch = st["chest"]
    st["chest"] = (ch[0], ch[1], ch[2] + 2.0 * c * (1 if (i % 2) else -1))   # hombros sacuden 2 grados
    return st


def build_defeat_loop():
    """Clip defeat_loop: 60 f, bucle, BOCA ABAJO (= cine_lying, decision del Productor) con dos tosidos. Necesita ly_fit() cerrado (A10g): lo llama si LY_Z es 0."""
    _ensure_lying()
    g = globals()
    fit = None
    if not g.get("LY_Z"):
        fit = ly_fit()
    N = g["LY_N"]
    act = _new_act("defeat_loop")
    for f in range(N + 1):
        pose_state(dloop_state(f % N), keyframe=f)
    _fin(act, N, cyclic=True)
    return fit


def capture_pose():
    arm = arm_obj()
    return {pb.name: (pb.rotation_quaternion.copy(), Vector(pb.location), Vector(pb.scale)) for pb in arm.pose.bones}


def _sstep(u):
    u = max(0.0, min(1.0, u))
    return u * u * (3.0 - 2.0 * u)


_ARMS = ("LeftShoulder", "LeftUpperArm", "LeftLowerArm", "LeftHand", "RightShoulder", "RightUpperArm", "RightLowerArm", "RightHand")
_PROPS = ("stick", "quiver", "flag_1", "flag_2", "flag_3")
_LEGS = ("LeftUpperLeg", "LeftLowerLeg", "LeftFoot", "LeftToes", "RightUpperLeg", "RightLowerLeg", "RightFoot", "RightToes")


def _defeat_w(bn, f):
    """Peso idle -> tumbado por hueso: brazos y vara primero (la onda los abre), piernas despues, pelvis y tronco cuando cede la rodilla (f3-12)."""
    if bn in _ARMS:
        t0, t1 = 0.0, 7.0
    elif bn in _PROPS:
        t0, t1 = 0.0, 8.0
    elif bn in _LEGS:
        t0, t1 = 2.0, 11.0
    elif bn == "Hips":
        t0, t1 = 3.0, 12.0
    else:
        t0, t1 = 2.0, 12.0
    return _sstep((f - t0) / (t1 - t0))


def _push_extra(bn, f):
    """La onda empuja: tronco atras (-20 grados sobre el eje X del armature) en f0-6, maximo en f3. Se pasa a ejes locales del hueso."""
    if bn not in ("Spine", "Chest") or f >= 6:
        return None
    k = math.sin(math.pi * f / 6.0)
    a = math.radians(-20.0 * (0.55 if bn == "Spine" else 0.45) * k)
    R = Matrix.Rotation(a, 3, "X")
    M = arm_obj().data.bones[bn].matrix_local.to_3x3()
    return (M.inverted() @ R @ M).to_quaternion()


def apply_blend(A, B, f, keyframe=None):
    arm = arm_obj()
    for pb in arm.pose.bones:
        n = pb.name
        qa, la, sa = A[n]
        qb, lb, sb = B[n]
        w = _defeat_w(n, f)
        if w >= 1.0:
            q, lo, sc = qb.copy(), lb.copy(), sb.copy()
        elif w <= 0.0:
            q, lo, sc = qa.copy(), la.copy(), sa.copy()
        else:
            q, lo, sc = qa.slerp(qb, w), la.lerp(lb, w), sa.lerp(sb, w)
        ex = _push_extra(n, f)
        if ex is not None:
            q = q @ ex
        pb.rotation_mode = "QUATERNION"
        pb.rotation_quaternion = q.normalized()
        pb.location = lo
        pb.scale = sc
        if keyframe is not None:
            pb.keyframe_insert("rotation_quaternion", frame=keyframe, group=n)
            if not pb.bone.use_connect:
                pb.keyframe_insert("location", frame=keyframe, group=n)
            if (sc - Vector((1.0, 1.0, 1.0))).length > 1e-6:
                pb.keyframe_insert("scale", frame=keyframe, group=n)
    bpy.context.view_layer.update()


def build_defeat():
    """Clip defeat: 15 f, sin bucle, DENTRO DEL NEGRO. idle f0 -> empujon (tronco -20, vara suelta) -> cede la rodilla -> boca abajo -> defeat_loop f0 exacto.
    Mezcla por hueso (slerp) entre la pose idle y la de defeat_loop f0, con un empujon extra: nadie lo ve, nada bloquea R. Necesita defeat_loop construido."""
    _ensure_lying()
    if "defeat_loop" not in bpy.data.actions:
        raise A14Stop("defeat necesita la accion defeat_loop (construirla antes)")
    base()
    arm = arm_obj()
    if arm.animation_data:
        arm.animation_data.action = None
    CTX["PT"] = (base()["tip0"].x, base()["tip0"].y)
    clear_pose(arm)
    pose31(K31())
    A = capture_pose()
    clear_pose(arm)
    pose_state(dloop_state(0))
    Bp = capture_pose()
    n = LENGTHS["defeat"]
    act = _new_act("defeat")
    for f in range(n + 1):
        apply_blend(A, Bp, f, keyframe=f)
    _fin(act, n)
    return {"frames": n}


BUILDERS = {"probe": build_probe, "flag": build_flag, "victory": build_victory, "victory_loop": build_victory_loop,
            "defeat_loop": build_defeat_loop, "defeat": build_defeat}


# ====================================================================================================================
# Comprobaciones (criterios del plan s7)
# ====================================================================================================================
def _use(name):
    arm = arm_obj()
    act = bpy.data.actions[name]
    if arm.animation_data is None:
        arm.animation_data_create()
    arm.animation_data.action = act
    try:
        if arm.animation_data.action_slot is None and len(act.slots):
            arm.animation_data.action_slot = act.slots[0]
    except Exception:
        pass
    return act


def _meas(f):
    bpy.context.scene.frame_set(int(f))
    bpy.context.view_layer.update()
    arm = arm_obj()
    mw = arm.matrix_world
    pb = arm.pose.bones
    tip, grip, cap = stick_ends()
    return dict(f=int(f), tip=Vector(tip), grip=Vector(grip), footR=mw @ pb["RightFoot"].head, footL=mw @ pb["LeftFoot"].head, hips=mw @ pb["Hips"].head,
                chest=mw @ pb["Chest"].head, neck=mw @ pb["Neck"].head, headt=mw @ pb["Head"].tail, sh=mw @ pb["RightUpperArm"].head, palmL=mw @ pb["LeftHand"].tail, shL=mw @ pb["LeftUpperArm"].head,
                wrist=mw @ pb["RightHand"].head, snq=pb["snout"].rotation_quaternion.copy())


def _body_min_z():
    name = globals().get("BODY_OBJ")
    ob = bpy.data.objects.get(name) if name else None
    if ob is None:
        ob = bpy.data.objects.get("Tento_game")
    if ob is None:
        return None
    dg = bpy.context.evaluated_depsgraph_get()
    eo = ob.evaluated_get(dg)
    me = eo.to_mesh()
    co = np.empty(len(me.vertices) * 3, dtype=np.float32)
    me.vertices.foreach_get("co", co)
    M = np.array(eo.matrix_world)
    z = co.reshape(-1, 3) @ M[2, :3] + M[2, 3]
    eo.to_mesh_clear()
    return float(z.min())


def _curve_values(name, f):
    return {(fc.data_path, fc.array_index): fc.evaluate(f) for fc in _fcs(bpy.data.actions[name])}


def _max_diff(name_a, fa, name_b, fb):
    va, vb = _curve_values(name_a, fa), _curve_values(name_b, fb)
    keys = set(va) & set(vb)
    if not keys:
        return None
    return max(abs(va[k] - vb[k]) for k in keys)


def _angle_from_vertical(m):
    d = (m["grip"] - m["tip"]).normalized()
    return math.degrees(math.acos(max(-1.0, min(1.0, d.z))))


def _xy_drift(pts):
    xs = [p.x for p in pts]
    ys = [p.y for p in pts]
    return math.hypot(max(xs) - min(xs), max(ys) - min(ys))


def a14_check(clip, verbose=True):
    """Criterios medibles del plan s7. Devuelve {criterio: (ok, valor)}; imprime 'A14_CHECK <clip> <criterio> OK/FALLA valor'. Las que piden ojo (legibilidad) van a las tiras."""
    n = LENGTHS[clip]
    act = _use(clip)
    rows = {}

    def put(key, ok, val):
        rows[key] = (bool(ok), val)
        if verbose:
            print("A14_CHECK %s %s %s %s" % (clip, key, "OK" if ok else "FALLA", val))
    put("frame_range", (int(act.frame_start), int(act.frame_end)) == (0, n), (int(act.frame_start), int(act.frame_end)))
    put("fps", bpy.context.scene.render.fps == FPS and bpy.context.scene.render.fps_base == 1.0, bpy.context.scene.render.fps)
    M = {f: _meas(f) for f in range(n + 1)}
    if clip in LOOPS:
        d = _max_diff(clip, 0, clip, n)
        put("bucle_f0_fN", d is not None and d < 1e-4, d)
    if clip == "victory":
        d = _max_diff("victory", n, "victory_loop", 0) if "victory_loop" in bpy.data.actions else None
        put("empalme_victory_f36_loop_f0", d is None or d < 1e-4, d if d is not None else "PENDIENTE: victory_loop aun no existe (late_checks lo mide al final)")
    if clip == "defeat":
        d = _max_diff("defeat", n, "defeat_loop", 0) if "defeat_loop" in bpy.data.actions else None
        put("empalme_defeat_f15_loop_f0", d is not None and d < 1e-4, d)
    ref = None
    if "idle_limp" in bpy.data.actions and clip in ("probe", "flag", "victory", "defeat"):
        _use("idle_limp")
        ref = _meas(0)
        _use(clip)
        for f in ((0, n) if clip in ("probe", "flag") else (0,)):
            m = M[f]
            e = max((m["footR"] - ref["footR"]).length, (m["footL"] - ref["footL"]).length, (m["hips"] - ref["hips"]).length, (m["grip"] - ref["grip"]).length)
            put("igual_idle_f%d" % f, e <= 0.005, round(e, 4))
    if clip in ("probe", "flag", "victory", "victory_loop"):
        dr = _xy_drift([M[f]["footR"] for f in M])
        put("pie_sano_sin_resbalar", dr <= 0.005, round(dr, 4))
    if clip != "defeat" and clip != "defeat_loop":
        dl = _xy_drift([M[f]["footL"] for f in M])
        put("pata_mala_deriva_xy", dl <= (0.09 if clip in ("probe", "flag") else (0.03 if clip == "victory" else 0.02)), round(dl, 4))      # A14e: en probe/flag la pata mala se arrastra con la cadera adelantada (<= 9 cm)
        arm_len = L_UP + L_LO
        rr = max((M[f]["wrist"] - M[f]["sh"]).length for f in M) / arm_len
        put("arm_reach_check", rr < 0.9995, round(rr, 4))
    if clip in ("probe", "flag"):
        cf = 3 if clip == "probe" else 4
        tz = M[cf]["tip"].z
        put("punta_en_contacto_f%d" % cf, tz <= 0.005, round(tz, 4))
        pre = [M[cf - 1]["tip"].z, M[cf - 2]["tip"].z]
        put("no_toca_antes", all(z > 0.03 for z in pre), [round(z, 3) for z in pre])
        last = {"probe": 8, "flag": 8}[clip]
        dd = _xy_drift([M[f]["tip"] for f in range(cf, last + 1)])
        put("vara_clavada_estable", dd <= 0.01, round(dd, 4))
        put("angulo_vara_contacto", (40.0 <= _angle_from_vertical(M[cf]) <= 52.0) if clip == "probe" else (0.0 <= _angle_from_vertical(M[cf]) <= 10.0),
            round(_angle_from_vertical(M[cf]), 1))                                                              # A14u: probe 46 +-5, flag 0-10 (vara vertical; diferencia >= 30)
        sp = (M[cf]["tip"] - M[cf - 1]["tip"]).length
        put("velocidad_punta_m_por_f", True, round(sp, 3))
        hx = abs(M[3]["hips"].x - M[3]["footR"].x) if clip == "probe" else abs(M[4]["hips"].x - M[4]["footR"].x)
        put("peso_en_la_sana", hx <= 0.05, round(hx, 4))
    if clip == "probe":
        palm = M[3]["shL"].y - M[3]["palmL"].y
        put("pala_izq_adelante_del_hombro", palm >= 0.30, round(palm, 3))
        q0 = M[0]["snq"]
        ang = {f: math.degrees(q0.rotation_difference(M[f]["snq"]).angle) for f in M}
        put("hocico_quieto_hasta_f3", max(ang[f] for f in range(0, 4)) <= 3.0, round(max(ang[f] for f in range(0, 4)), 1))
        put("escucha_f6_f8", max(ang[f] for f in (6, 7, 8)) >= 15.0, round(max(ang[f] for f in (6, 7, 8)), 1))
        sp_probe = (M[3]["tip"] - M[2]["tip"]).length
        CTX["sp_probe"] = sp_probe
    if clip == "flag":
        sp_flag = (M[4]["tip"] - M[3]["tip"]).length
        sp_probe = CTX.get("sp_probe")
        put("recorrido_punta_f3_f4", sp_flag >= 0.35, round(sp_flag, 3))
        if sp_probe:
            put("velocidad_flag_vs_probe", sp_flag >= 1.3 * sp_probe, round(sp_flag / sp_probe, 2))
        put("no_palmadita_carcaj", True, "sin IK a la pala izq. al carcaj (V.9)")
        # A14z: la silueta real del torso es Hips->Neck.head (A14u medía Hips->Chest.head, solo el primer segmento: 15 grados con 22,5 reales); tope 18 grados
        tors = {}
        headang = {}
        for f in range(4, 9):
            v = M[f]["neck"] - M[f]["hips"]
            tors[f] = math.degrees(math.atan2(math.hypot(v.x, v.y), v.z)) if v.length > 1e-6 else 0.0
            vh = M[f]["headt"] - M[f]["hips"]
            headang[f] = math.degrees(math.atan2(math.hypot(vh.x, vh.y), vh.z)) if vh.length > 1e-6 else 0.0
        put("flag_torso_vertical_f4_f8", max(tors.values()) <= FLAG_NECK_MAX, {f: round(a, 1) for f, a in tors.items()})
        put("flag_hips_head_tail_info_f4_f8", True, {f: round(a, 1) for f, a in headang.items()})        # informativo (antes 45 grados): cabeza algo caida, sin tapar el torso
        put("flag_mano_sobre_hombro_f2", M[2]["wrist"].z > M[2]["sh"].z, round(M[2]["wrist"].z - M[2]["sh"].z, 3))
        put("flag_vara_delante_del_pecho_f4", abs(M[4]["tip"].y - M[4]["sh"].y) <= 0.45, round(M[4]["tip"].y - M[4]["sh"].y, 3))
        # A14z: la vara va hacia el eje (|x| <= 0,2) y por delante del pecho (Tento mira a -Y: delante = y menor que la del pecho), estable en f4-f8
        txs = {f: M[f]["tip"].x for f in range(4, 9)}
        put("flag_vara_en_el_eje_x_f4_f8", max(abs(x) for x in txs.values()) <= 0.2, {f: round(x, 3) for f, x in txs.items()})
        dys = {f: M[f]["tip"].y - M[f]["chest"].y for f in range(4, 9)}
        put("flag_vara_delante_del_pecho_y_f4_f8", max(dys.values()) <= -0.05, {f: round(d, 3) for f, d in dys.items()})
    if clip == "victory":
        for cf in (9, 18):
            tz = M[cf]["tip"].z
            put("punta_en_contacto_f%d" % cf, tz <= 0.005, round(tz, 4))
            pre = [M[cf - 1]["tip"].z, M[cf - 2]["tip"].z]
            put("no_toca_antes_f%d" % cf, all(z > 0.03 for z in pre), [round(z, 3) for z in pre])
        v1 = (M[9]["tip"] - M[8]["tip"]).length
        v2 = (M[18]["tip"] - M[17]["tip"]).length
        put("golpe2_1_3x_golpe1", v2 >= 1.3 * v1, round(v2 / v1, 2) if v1 > 1e-6 else None)
        drop = M[17]["hips"].z - min(M[f]["hips"].z for f in range(18, 22))
        rebound = max(M[f]["hips"].z for f in range(19, 23)) - min(M[f]["hips"].z for f in range(18, 21))
        put("pelvis_golpe2_caida", 0.02 <= drop <= 0.03, round(drop, 4))
        put("pelvis_golpe2_rebote", 0.008 <= rebound <= 0.012, round(rebound, 4))
    if clip == "victory_loop":
        dd = _xy_drift([M[f]["tip"] for f in M])
        put("vara_clavada_estable", dd <= 0.003, round(dd, 4))
        amp = max(M[f]["chest"].z for f in M) - min(M[f]["chest"].z for f in M)
        put("amplitud_respiracion_chest_z", amp <= 0.03, round(amp, 4))
    if clip == "defeat_loop":
        rise = M[10]["chest"].z - M[8]["chest"].z
        put("tos_grande_f8_f10", 0.015 <= rise <= 0.025, round(rise, 4))
        rise2 = M[40]["chest"].z - M[38]["chest"].z
        put("tos_menor_f38_f40", rise2 >= 0.6 * 0.015 * 0.8, round(rise2, 4))
    if clip in ("defeat_loop", "defeat"):
        try:
            for f in ((0, 14, 41) if clip == "defeat_loop" else (n,)):
                _at(f)
                print("A14_CHECK %s tumbado_f%d %s" % (clip, f, json.dumps(lying_report(), default=str)))
        except KeyError as ex:
            print("A14_CHECK %s tumbado AVISO accion ausente (%s): lying_report necesita cine_lying; el suelo_malla_min_z de este clip no es fiable sin ella" % (clip, ex))
        except Exception as ex:
            print("A14_CHECK %s tumbado ERROR %s" % (clip, ex))
    try:
        if clip not in ("defeat", "defeat_loop") and "knee_flex_report" in globals():
            print("A14_CHECK %s rodilla %s" % (clip, json.dumps(knee_flex_report(clip, n), default=str)))
    except Exception as ex:
        print("A14_CHECK %s rodilla ERROR %s" % (clip, ex))
    zmin = []
    for f in range(0, n + 1, max(1, n // 12)):
        bpy.context.scene.frame_set(f)
        bpy.context.view_layer.update()
        z = _body_min_z()
        if z is not None:
            zmin.append(z)
    if zmin:
        put("suelo_malla_min_z", min(zmin) >= -0.005, round(min(zmin), 4))
    put("legibilidad_silueta", True, "REVISION VISUAL: tira 'sil' (probe vs flag; pata mala visible)")
    arm_obj().animation_data.action = None
    clear_pose(arm_obj())
    return rows


def _at(f):
    bpy.context.scene.frame_set(int(f))
    bpy.context.view_layer.update()


# ====================================================================================================================
# Tiras y main
# ====================================================================================================================
STRIP_FRAMES = {"probe": "0,1,2,3,4,6,8,10,12", "flag": "0,1,2,3,4,6,8,10,12", "victory": "0,6,9,12,18,24,30,36", "victory_loop": "0,10,20,30,40,50,60",
                "defeat": "0,3,6,9,12,15", "defeat_loop": "0,8,11,14,28,41,50,60"}


def strip_commands(src="<copia de trabajo .blend o glb>"):
    cmds = []
    for clip in ORDER:
        views = "lateral,q34,sil,top" if clip in ("probe", "flag") else "lateral,q34,sil"
        cmds.append('blender.exe -b "%s" --python tools/lib/blender/anim_strips.py -- --src "%s" --clip %s --frames %s --views %s --out "%s/%s.png"'
                    % (src, src, clip, STRIP_FRAMES[clip], views, PREV_DIR, clip))
    return cmds


def main(argv=None):
    """Orden del plan s6: entorno -> probe_reach() (parada si no llega) -> probe, flag, victory, victory_loop, defeat_loop, defeat -> comprobaciones."""
    global PROBE_DIST
    argv = list(_argv() if argv is None else argv)

    def opt(name, default=None):
        return argv[argv.index(name) + 1] if name in argv and argv.index(name) + 1 < len(argv) else default
    dist = float(opt("--probe-dist", PROBE_DIST))
    only = [c for c in (opt("--only", "") or "").split(",") if c] or list(ORDER)
    summary = {"clips": {}, "markers": None, "reach": None}
    try:
        summary["env"] = setup_env()
        print("A14_ENV " + json.dumps(summary["env"], default=str))
        summary["markers"] = _need_marks()
        base()
        rep = {"ok": True} if "--skip-reach" in argv else probe_reach(dist)
        summary["reach"] = rep
        if not rep["ok"]:
            print("A14_STOP ni agachado al maximo cierra el alcance: probe %.3f m (pide %.3f), flag %.3f m (pide %.3f); mano z necesaria/disponible probe %.3f/%.3f, flag %.3f/%.3f. Mandar a Yumiko las lineas A14_NEED y A14_SOLVE."
                  % (rep["reach_m"], dist - PROBE_DIST_SLACK, rep["flag_reach_m"], dist * FLAG_DIST_RATIO - PROBE_DIST_SLACK, rep["hand_z_need"], rep["hand_z_avail"],
                     rep["flag_hand_z_need"], rep["flag_hand_z_avail"]))
            print("A14_SUMMARY " + json.dumps(summary, default=str))
            sys.exit(4)
        PROBE_DIST = dist
        for clip in ORDER:
            if clip not in only:
                continue
            res = BUILDERS[clip]()
            summary["clips"][clip] = {"built": True, "frames": LENGTHS[clip], "loop": clip in LOOPS, "info": (res if isinstance(res, dict) and clip in ("defeat_loop", "defeat") else None)}
            if "--no-checks" not in argv:
                rows = a14_check(clip)
                summary["clips"][clip]["checks"] = {k: [v[0], v[1]] for k, v in rows.items()}
        summary["strip_commands"] = strip_commands()
        for c in summary["strip_commands"]:
            print("A14_STRIP " + c)
        if "--save" in argv:
            bpy.ops.wm.save_mainfile()
            summary["saved"] = bpy.data.filepath
    except A14Stop as ex:
        print("A14_STOP %s" % ex)
        summary["stop"] = str(ex)
        print("A14_SUMMARY " + json.dumps(summary, default=str))
        sys.exit(4)
    print("A14_SUMMARY " + json.dumps(summary, default=str))
    return summary


# ====================================================================================================================
# T-037.A14j (Yumiko, 2026-12-15). NO EJECUTADO (L-080). Este bloque SUSTITUYE a las definiciones de mas arriba (en Python gana la ultima):
# reach_for/solve_crouch/probe_reach/plant_geometry/_plant_state/probe_keys/build_probe/flag_keys/build_flag, y envuelve victory_keys y main.
# Por que:
#   1. EMPUJON DE RAIZ (T-037.A14i: gameplay empuja 0,15 m en el sondeo y 0,10 m al plantar, en f0-f3). El clip ya no pone la punta a 0,95 m:
#      probe 0,80 m y flag 0,83 m desde el pie sano (claves board.json animation.probe_clip_reach_m / flag_clip_reach_m; respaldo probe_reach_m - 0,15).
#   2. SANA EN CUCLILLAS (rodilla 88-90 grados): el agachado ya no se compra con Hips a ras de suelo. Busca por MEDIDA (knees_for) la combinacion
#      tronco inclinado + cadera algo atras + bajada pequena con la rodilla sana <= 56 grados (luego 62, luego 70 si no hay solucion). Cojo agotado
#      que se carga sobre la vara: espalda encorvada, culo atras, la vara como tercer apoyo.
#   3. LA PUNTA NO CLAVABA (19 cm en probe f3, 7,6 cm en flag f4): el solver asumia la vara apuntando a hd=0 y las claves usaban hd0 del idle: la mano
#      quedaba lateral y el brazo (tope 0,33) se cortaba. Ahora todas las claves de clavado llevan hd=PLANT_HD. Ademas cierre por MEDIDA (_close_plant):
#      posa el fotograma de contacto, mide tip_z y la distancia a CTX['PT'] y, si no cierra, acorta el alcance pedido 1,5 cm y repite (A14_CLOSE).
#   4. PESO EN LA SANA: Hips 5,8 cm hacia la vara (-X) (hx 0,095 -> ~0,037, criterio <= 0,05). Pala izq. mas adelantada (>= 0,30 del hombro).
#   5. PROBE vs FLAG: angulo 43 / 26 (17 grados), mano sobre el hombro en flag (ghz 0,10), flag mas rapida (tip f3 a 0,46 m, probe f2 a 0,22 m).
# ====================================================================================================================
PROBE_PUSH_M = 0.15
FLAG_PUSH_M = 0.10
PROBE_DIST = 0.80
FLAG_DIST = 0.35                  # A14u: la baliza se clava EN VERTICAL delante del pecho (antes 0,83); el empujon de raiz pone el resto
PROBE_ANG = 43.0
FLAG_ANG = 5.0                    # A14u: vara casi vertical (0-10 grados de la vertical; antes 26)
PLANT_HD = 0.0                    # rumbo de la vara al clavar (0 = la mano queda justo detras de la punta, +Y): el mismo en solver y en claves
SHIFT_X = -0.058                  # Hips hacia la vara/pierna sana (-X) a pleno agachado
FLAG_SHUFFLE = 0.05               # la pata mala se arrastra 5 cm hacia delante al plantar (antes 8)
KNEE_STAGES = (56.0, 62.0, 70.0)  # tope de rodilla sana por etapa; la pata mala (ferula) admite +4
LEAN_MAX = {"probe": 52.0, "flag": 10.0}      # A14z: Spine+Chest de flag 7-10 grados en total (A14u: 15; A14t: 34). build_flag lo recorta aun mas por MEDIDA hasta Hips->Neck.head <= 18
FLAG_TIP_X = -0.15                # A14z: x de la punta de la vara en flag (|x| <= 0,2: en el eje, delante del pecho; antes -0,5, a un lado)
FLAG_NECK_MAX = 18.0              # A14z: Hips->Neck.head desde la vertical, f4-f8 (criterio)
FLAG_NECK_AIM = 16.0              # objetivo del recorte de tronco (2 grados de margen)
FLAG_LEAN_FLOOR = -6.0            # el recorte nunca endereza Spine+Chest por debajo de esto (grados, - = hacia atras)
try:
    with open(BOARD_JSON, encoding="utf-8") as _fh2:
        _an2 = json.load(_fh2).get("animation", {})
    PROBE_PUSH_M = float(_an2.get("probe_root_push_m", PROBE_PUSH_M))
    FLAG_PUSH_M = float(_an2.get("flag_root_push_m", FLAG_PUSH_M))
    _pd = float(_an2.get("probe_clip_reach_m", float(_an2.get("probe_reach_m", PROBE_DIST + PROBE_PUSH_M)) - PROBE_PUSH_M))
    PROBE_DIST = _pd if 0.6 <= _pd <= 0.9 else PROBE_DIST
    _fd = float(_an2.get("flag_clip_reach_m", FLAG_DIST))
    FLAG_DIST = _fd if 0.2 <= _fd <= 0.5 else FLAG_DIST           # A14u: un valor viejo de board.json (0,83) se ignora: la baliza vertical no llega tan lejos
    PROBE_ANG = float(_an2.get("probe_clip_stick_deg", PROBE_ANG))
    _fa = float(_an2.get("flag_clip_stick_deg", FLAG_ANG))
    FLAG_ANG = _fa if 0.0 <= _fa <= 10.0 else FLAG_ANG            # A14u: idem, un 26 viejo se ignora
except Exception:
    pass


def knee_deg(side, ankle, hip):
    """Flexion de rodilla (0 = recta) por ley de cosenos con los largos del rig (SIDE_L por lado)."""
    l1, l2 = globals().get("SIDE_L", {}).get(side, (L_THIGH, L_SHIN))
    d = (Vector(ankle) - Vector(hip)).length
    c = (l1 * l1 + l2 * l2 - d * d) / (2.0 * l1 * l2)
    return 180.0 - math.degrees(math.acos(max(-1.0, min(1.0, c))))


def _mk_ps(kind, lean_d, dz, fwd):
    """Agachado de clavado: tronco extra (grados), Hips z (m), Hips adelante (-y; negativo = cadera atras), Hips x (shx) y arrastre de la pata mala (dly)."""
    dly = (-0.5 * fwd) if kind == "probe" else (-FLAG_SHUFFLE - 0.5 * fwd)
    return dict(lean=float(lean_d), dz=float(dz), fwd=float(fwd), shx=SHIFT_X, dly=dly, c=max(0.0, min(1.0, (lean_d - 9.0) / 43.0)), kind=kind)


def _plant_state(ps, **kw):
    return K31(off=(float(ps.get("shx", 0.0)), -float(ps["fwd"]), float(ps["dz"])), rot=lean(float(ps["lean"])),
               dL=(0.0, float(ps.get("dly", 0.0)), 0.015, 0.0), **kw)


def knees_for(ps):
    """(rodillas {Left, Right} en grados, hombro derecho) del estado de clavado ps, medidos en el rig."""
    arm = arm_obj()
    st = _plant_state(ps)
    pose_deltas(arm, _deltas(st), _offsets(st), None, None)
    kn = {}
    for side, (ankle, _f) in _legs(st).items():
        kn[side] = knee_deg(side, ankle, arm.pose.bones[side + "UpperLeg"].head.copy())
    return kn, arm.pose.bones["RightUpperArm"].head.copy()


def _tip_gx(ps, Sh, B):
    """A14z: x de la mano al clavar. Flag = FLAG_TIP_X (vara en el eje, delante del pecho); probe y el resto = el agarre lateral del idle (Sh.x + dG0.x)."""
    if ps is not None and ps.get("kind") == "flag":
        return float(FLAG_TIP_X)
    return Sh.x + B["dG0"].x


def _tip_dist(Sh, B, u, g, Gz, f, ank, gx=None):
    G = Vector((Sh.x + B["dG0"].x if gx is None else gx, Sh.y - f, Gz))
    tip = G - u * g
    return math.hypot(tip.x - ank.x, tip.y - ank.y), tip


REACH_CAP_FRAC = 0.97


def reach_window(ang, ps, want, Sh=None, n_gs=12, slack_hi=0.02):
    """Ventana de alcance con la punta en la losa: para cada agarre (gs) las f (mano delante del hombro) que el brazo alcanza dan distancias
    [d_lo, d_hi]. ok = existe un gs (el mas bajo) con d_lo <= want <= d_hi - slack_hi. Devuelve tambien dmin_any / dmax_any (diagnostico)."""
    B = base_or_partial()
    arm = arm_obj()
    if Sh is None:
        st = _plant_state(ps)
        pose_deltas(arm, _deltas(st), _offsets(st), None, None)
        Sh = arm.pose.bones["RightUpperArm"].head.copy()
    u = u_from(ang, PLANT_HD)
    gr = hand_rotation(u, B["yaw"]) @ B["g_rest"]
    cap = REACH_CAP_FRAC * (L_UP + L_LO)   # A14m: holgura del brazo para el ajuste por medida (el eje real de la vara se desvia ~3 grados de u)
    ank = B["ankR"]
    gs_max = max(0.0, GRIP_MAX_FRAC * B["stick_len"] - STICK_GRIP)
    out = dict(ok=False, Sh=Sh, dist=0.0, gs=0.0, f=0.0, tip=None, hand_z=0.0, dmin_any=9.0, dmax_any=0.0)
    gx = _tip_gx(ps, Sh, B)
    for k in range(n_gs + 1):
        gs = gs_max * k / float(n_gs)
        g = STICK_GRIP + gs
        Gz = CONTACT_Z + g * u.z
        fs = []
        for i in range(161):
            f = 0.005 * i
            if ((Vector((gx, Sh.y - f, Gz)) - gr) - Sh).length <= cap:
                fs.append(f)
        if not fs:
            continue
        d_lo = _tip_dist(Sh, B, u, g, Gz, fs[0], ank, gx)[0]
        d_hi = _tip_dist(Sh, B, u, g, Gz, fs[-1], ank, gx)[0]
        out["dmin_any"] = min(out["dmin_any"], d_lo)
        out["dmax_any"] = max(out["dmax_any"], d_hi)
        if (not out["ok"]) and d_lo <= want <= d_hi - slack_hi:
            for f in fs:
                dd, tip = _tip_dist(Sh, B, u, g, Gz, f, ank, gx)
                if dd >= want:
                    out.update(ok=True, dist=dd, gs=gs, f=f, tip=tip, hand_z=Gz, g=g)
                    break
    return out


def reach_for(ang, ps, yaw=None, hd=0.0, n_gs=15):
    """Compatibilidad con A14e: devuelve el alcance maximo (dist) de la ventana."""
    w = reach_window(ang, ps, 0.0, slack_hi=-9.0)
    return dict(ang=ang, dist=w["dmax_any"], gs=w["gs"], f=w["f"], ok=w["dmax_any"] > 0.0, tip=w["tip"], Sh=w["Sh"], hand_z=w["hand_z"])


def solve_crouch(ang, cr, target, label):
    """A14j. Busca el agachado de MENOR esfuerzo (tronco + cadera atras + bajada) con rodilla sana <= tope de etapa y una ventana de alcance que contenga
    `target` (distancia de la punta al pie sano EN EL CLIP). `cr` se ignora (compatibilidad). Imprime A14_NEED (5 mejores de la etapa) y A14_SOLVE."""
    kind = "probe" if label == "probe" else "flag"
    cap = 0.97 * (L_UP + L_LO)
    leans = [9.0 + 3.0 * i for i in range(int((LEAN_MAX[kind] - 9.0) / 3.0) + 1)]
    if kind == "flag":     # A14z: Spine+Chest 7-10 grados en total
        leans = [7.0, 8.5, 10.0]
    cands = []
    # A14u: flag = torso erguido, cadera sobre el pie o algo adelantada (la vara vertical queda cerca del pecho) y cojera por RODILLAS (dz -0,04..-0,10).
    fwds = (0.06, 0.03, 0.0, -0.03, -0.06, -0.09) if kind == "flag" else (0.0, -0.03, -0.06, -0.09, -0.12)
    dzs = (-0.04, -0.06, -0.08, -0.10) if kind == "flag" else (-0.02, -0.04, -0.06, -0.08, -0.10, -0.12)
    for fwd in fwds:
        for dz in dzs:
            for lean_d in leans:
                ps = _mk_ps(kind, lean_d, dz, fwd)
                kn, Sh = knees_for(ps)
                cands.append((ps, kn, Sh))
    cache = {}
    best_gap = None
    chosen = None
    stage_used = None
    for stage in KNEE_STAGES:
        okl = []
        for i, (ps, kn, Sh) in enumerate(cands):
            if kn["Right"] > stage or kn["Left"] > stage + 4.0:
                continue
            if i not in cache:
                cache[i] = reach_window(ang, ps, target, Sh=Sh)
                w = cache[i]
                gap = max(w["dmin_any"] - target, target - w["dmax_any"]) if w["dmax_any"] > 0.0 else 9.0
                if best_gap is None or gap < best_gap[0]:
                    best_gap = (gap, i)
            w = cache[i]
            if w["ok"]:
                if kind == "flag":     # A14u: el torso ya es casi vertical; se prefiere el agachado de rodillas tipico (dz ~ -0,06), no el mas barato
                    cost = (ps["lean"] - 9.0) / 43.0 + 0.6 * max(0.0, kn["Right"]) / 60.0 + 0.5 * abs(ps["fwd"]) / 0.12 + 0.6 * abs(ps["dz"] + 0.06) / 0.12
                else:
                    cost = (ps["lean"] - 9.0) / 43.0 + 1.2 * max(0.0, kn["Right"]) / 60.0 + 0.5 * abs(ps["fwd"]) / 0.12 + 0.3 * abs(ps["dz"]) / 0.12
                okl.append((cost, i))
        okl.sort()
        for cost, i in okl[:5]:
            ps, kn, Sh = cands[i]
            w = cache[i]
            print("A14_NEED %s stage=%.0f ang=%g lean=%.0f dz=%.3f fwd=%.3f | rodilla R/L=%.1f/%.1f hombro_z=%.3f | ventana %.3f..%.3f gs=%.3f coste=%.2f"
                  % (label, stage, ang, ps["lean"], ps["dz"], ps["fwd"], kn["Right"], kn["Left"], Sh.z, w["dmin_any"], w["dmax_any"], w["gs"], cost))
        if okl:
            chosen = okl[0][1]
            stage_used = stage
            break
    ok = chosen is not None
    i = chosen if ok else (best_gap[1] if best_gap else 0)
    ps, kn, Sh = cands[i]
    w = cache.get(i) or reach_window(ang, ps, target, Sh=Sh)
    need_z = Sh.z - cap
    avail_z = w["hand_z"] if w["ok"] else CONTACT_Z + (STICK_GRIP + w["gs"]) * math.cos(math.radians(ang))
    print("A14_SOLVE %s %s" % (label, json.dumps(dict(ok=ok, stage=stage_used, ang=ang, lean=ps["lean"], dz=ps["dz"], fwd=ps["fwd"], shx=ps["shx"], knee_R=round(kn["Right"], 1),
                                                      knee_L=round(kn["Left"], 1), hombro_z=round(Sh.z, 3), ventana=[round(w["dmin_any"], 3), round(w["dmax_any"], 3)],
                                                      pedido=round(float(target), 3), gs=round(w["gs"], 3), dist=round(w["dist"], 3)))))
    return dict(ok=ok, c=ps["c"], ps=ps, r=dict(dist=w["dist"] if w["ok"] else w["dmax_any"], gs=w["gs"], Sh=Sh), need_z=need_z, avail_z=avail_z, margin_z=avail_z - need_z, knees=kn)


def probe_reach(dist=None, lean_deg=None):
    """PASO 0 (A14j): agachado de probe (alcance `dist`, 0,80) y de flag (FLAG_DIST, 0,83) con rodilla sana <= 56-62. ok = ambos cierran."""
    dist = PROBE_DIST if dist is None else float(dist)
    B = base_or_partial()
    sp = solve_crouch(PROBE_ANG, None, dist, "probe")
    sf = solve_crouch(FLAG_ANG, None, FLAG_DIST, "flag")
    CTX["solved"] = {"probe": sp, "flag": sf}
    rep = dict(target_m=dist, flag_target_m=FLAG_DIST, slack_m=PROBE_DIST_SLACK, ang=PROBE_ANG, flag_ang=FLAG_ANG,
               reach_m=round(sp["r"]["dist"], 3), flag_reach_m=round(sf["r"]["dist"], 3), grip_slide_m=round(sp["r"]["gs"], 3), flag_grip_slide_m=round(sf["r"]["gs"], 3),
               crouch_c=round(sp["c"], 2), flag_crouch_c=round(sf["c"], 2), hand_z_need=round(sp["need_z"], 3), hand_z_avail=round(sp["avail_z"], 3),
               flag_hand_z_need=round(sf["need_z"], 3), flag_hand_z_avail=round(sf["avail_z"], 3),
               knee_R=round(sp["knees"]["Right"], 1), flag_knee_R=round(sf["knees"]["Right"], 1), push_probe_m=PROBE_PUSH_M, push_flag_m=FLAG_PUSH_M,
               STICK_GRIP=round(STICK_GRIP, 3), stick_len=round(B["stick_len"], 3), arm_len=round(L_UP + L_LO, 3), cap=round(0.97 * (L_UP + L_LO), 3),
               shoulder_z=round(sp["r"]["Sh"].z, 3), flag_shoulder_z=round(sf["r"]["Sh"].z, 3), ok=bool(sp["ok"] and sf["ok"]))
    print("A14_REACH " + json.dumps(rep))
    return rep


def plant_geometry(ang, ps, target_dist):
    """Punta clavada (x, y) y deslizamiento de mano para `ang`, el agachado `ps` y la distancia pedida (agarre mas bajo que la alcanza)."""
    w = reach_window(ang, ps, float(target_dist), slack_hi=0.0)
    if not w["ok"]:
        raise A14Stop("sin ventana de alcance para %.3f m con ang=%s ps=%s (ventana %.3f..%.3f)" % (target_dist, ang, ps, w["dmin_any"], w["dmax_any"]))
    return dict(PT=(w["tip"].x, w["tip"].y), gs=w["gs"], dist=w["dist"], wanted=target_dist, reach=w["dmax_any"])


def _close_plant(label, keys_fn, P, want, frame):
    """Cierre por MEDIDA: posa el fotograma de contacto con CTX['PT'] y mide tip_z (<= 2 mm sobre la losa) y la distancia a PT (<= 1 cm).
    Si no cierra (brazo al tope, vara desviada), acorta el alcance 1,5 cm y repite. Imprime A14_CLOSE por intento."""
    for it in range(8):
        CTX["PT"] = P["PT"]
        info = pose31(frame_state(keys_fn(P), frame), refine=6)
        ez = info["tip"].z - CONTACT_Z
        exy = math.hypot(info["tip"].x - P["PT"][0], info["tip"].y - P["PT"][1])
        print("A14_CLOSE %s f%d it=%d pedido=%.3f dist=%.3f tip_z=%.4f err_xy=%.4f clamped=%s muneca=%.3f tope=%.3f"
              % (label, frame, it, want, P["dist"], info["tip"].z, exy, info["clamped"], info["wd"], info["cap"]))
        if ez <= 0.002 and exy <= 0.01:
            return P
        want -= 0.015
        gp = plant_geometry(P["ang"], P["ps"], want)
        P = dict(P, gs=gp["gs"], PT=gp["PT"], dist=gp["dist"])
    raise A14Stop("%s: el clavado no cierra en f%d tras 8 intentos (tip_z %.4f)" % (label, frame, info["tip"].z))


LIK_PROBE = dict(dir=(-0.15, -0.96, -0.22), frac=0.97, n=(0.2, -0.4, 1.0), yaw=100.0, pole=(0.6, 1.0, 0.2))


def probe_keys(P):
    a, gs, ps = P["ang"], P["gs"], P["ps"]
    B0 = base_or_partial()
    a0, hd0 = B0["ang0"], B0["hd0"]
    pl = dict(plant=1.0, ang=a, gs=gs, hd=PLANT_HD, Lw=1.0, Lik=LIK_PROBE)

    def pk(**kw):
        d = dict(pl)
        d.update(kw)
        return K31(**d)

    def cz(k):
        """Agachado a fraccion k del de clavado: tronco, cadera atras/abajo y hacia la pierna sana; la pata mala acompana (despega 1,5 cm). k=1 con la vara clavada."""
        return dict(off=(k * ps["shx"], -k * ps["fwd"], k * ps["dz"]), ln=lean(k * ps["lean"]), dL=(0.0, k * ps["dly"], 0.015 * k, 0.0))
    ks = [(0, K31(), "smooth")]
    z = cz(0.2)
    ks.append((1, K31(off=z["off"], rot=radd(z["ln"], nod(3.0)), dL=z["dL"], ang=a0 + 0.5 * (a - a0), hd=0.5 * hd0, gs=0.4 * gs, tipz=0.10, Lw=0.3, Lik=LIK_PROBE), "smooth"))
    z = cz(0.65)
    ks.append((2, K31(off=z["off"], rot=radd(z["ln"], nod(0.0)), dL=(0.0, z["dL"][1], 0.02, 0.0), ang=a + 2.0, hd=PLANT_HD, gs=0.7 * gs, plant=0.35, tipz=0.22,
                      Lw=1.0, Lik=LIK_PROBE), "smooth"))
    z = cz(1.0)                                                                                                    # f3-f8: vara clavada, mismo agachado
    ks.append((3, pk(off=z["off"], rot=radd(z["ln"], nod(-2.0)), dL=z["dL"]), "in14"))                              # TOC (impact = f3): punta en la losa
    ks.append((4, pk(off=z["off"], rot=radd(z["ln"], nod(3.0)), dL=z["dL"], tz=CONTACT_Z + 0.015, snout=15.0), "back"))      # rebote 1,5 cm
    ks.append((5, pk(off=z["off"], rot=radd(z["ln"], nod(12.0)), dL=z["dL"], snout=18.0), "out"))
    ks.append((7, pk(off=z["off"], rot=radd(z["ln"], nod(17.0)), dL=z["dL"], snout=20.0), "smooth"))
    ks.append((8, pk(off=z["off"], rot=radd(z["ln"], nod(17.0)), dL=z["dL"], snout=18.0), "smooth"))
    z = cz(0.97)
    ks.append((9, pk(off=z["off"], rot=radd(z["ln"], nod(8.0)), dL=z["dL"], snout=8.0, plant=0.9, Lw=0.8), "smooth"))
    z = cz(0.3)
    ks.append((10, K31(off=z["off"], rot=radd(z["ln"], nod(2.0)), dL=z["dL"], snout=2.0, ang=a0 + 0.3 * (a - a0), hd=0.3 * hd0, gs=0.2 * gs, tipz=0.05, Lw=0.5, Lik=LIK_PROBE), "smooth"))
    z = cz(0.08)
    ks.append((11, K31(off=z["off"], rot=z["ln"], dL=z["dL"], tipz=0.0, Lw=0.2, Lik=LIK_PROBE), "smooth"))
    ks.append((12, K31(), "out"))
    return ks


def build_probe(P=None):
    """Clip probe: 12 f, sin bucle, impact en f3. Alcance de CLIP 0,80 m (el resto lo pone el empujon de raiz de gameplay). Clavado cerrado por medida."""
    _need_marks()
    base()
    if P is None:
        sv = (CTX.get("solved") or {}).get("probe") or solve_crouch(PROBE_ANG, None, PROBE_DIST, "probe")
        if not sv["ok"]:
            raise A14Stop("probe: no hay agachado con rodilla <= %.0f que llegue a %.3f m (ventana %.3f)" % (KNEE_STAGES[-1], PROBE_DIST, sv["r"]["dist"]))
        gp = plant_geometry(PROBE_ANG, sv["ps"], PROBE_DIST)
        P = dict(ang=PROBE_ANG, gs=gp["gs"], PT=gp["PT"], dist=gp["dist"], ps=sv["ps"])
        P = _close_plant("probe", probe_keys, P, PROBE_DIST, 3)
    CTX["PT"] = P["PT"]
    _need_marks()
    CTX["last_probe"] = P
    return _build("probe", probe_keys(P), LENGTHS["probe"], marks=((MARKER_IMPACT, 3),), final_state=K31())


def flag_keys(P):
    a, gs, ps = P["ang"], P["gs"], P["ps"]
    B0 = base_or_partial()
    a0, hd0 = B0["ang0"], B0["hd0"]
    pl = dict(plant=1.0, ang=a, gs=gs, hd=PLANT_HD)

    def pk(**kw):
        d = dict(pl)
        d.update(kw)
        return K31(**d)

    def cz(k):
        """Agachado a fraccion k del de clavado. dy = arrastre de la pata mala (incluye el paso de 5 cm)."""
        return dict(off=(k * ps["shx"], -k * ps["fwd"], k * ps["dz"]), ln=lean(k * ps["lean"]), dy=k * ps["dly"], dz=0.015 * k)
    ks = [(0, K31(), "smooth")]
    ks.append((1, K31(off=(0.0, 0.0, -0.005), rot=lean(-2.0), ang=a0 + 0.3 * (a - a0), hd=0.5 * hd0, gs=0.5 * gs, tipz=0.30, ghz=0.05, dL=(0.0, 0.0, 0.0, 0.0)), "smooth"))
    ks.append((2, K31(off=(0.0, 0.0, 0.01), rot=radd(lean(0.0), nod(-2.0)), dL=(0.0, -0.025, 0.025, 0.0), ang=a, hd=PLANT_HD, gs=gs, ghz=0.10, tipz=0.42), "smooth"))        # mano 10 cm SOBRE el hombro (A14m: tipz fijo; con None el frame_state lo dejaba en 0 y la punta tocaba la losa en f2)
    z = cz(0.6)
    ks.append((3, K31(off=z["off"], rot=radd(z["ln"], nod(3.0)), dL=(0.0, z["dy"], z["dz"], 0.0), ang=a, hd=PLANT_HD, gs=gs, ghz=0.0, plant=0.5, tipz=0.46), "in14"))   # bajada rapida
    z = cz(1.0)
    ks.append((4, pk(off=z["off"], rot=radd(z["ln"], nod(3.0)), dL=(0.0, z["dy"], z["dz"], 0.0)), "in"))                                                    # PLANT (plant = f4)
    z = cz(0.99)
    ks.append((5, pk(off=z["off"], rot=radd(z["ln"], nod(5.0)), dL=(0.0, z["dy"], z["dz"], 0.0), quiver=(4.0, 0.0), flags=((3.2, 0.0), (-2.6, 0.0), (2.0, 0.0))), "back"))
    z = cz(0.97)
    ks.append((6, pk(off=z["off"], rot=radd(z["ln"], nod(6.0)), dL=(0.0, z["dy"], z["dz"], 0.0), quiver=(-2.0, 0.0), flags=((-1.6, 0.0), (1.3, 0.0), (-1.0, 0.0))), "out"))      # A14z: cabeza algo caida (nod 6, antes 12): agotado, pero sin tapar la silueta del torso
    z = cz(0.93)
    ks.append((8, pk(off=z["off"], rot=radd(z["ln"], nod(4.0)), dL=(0.0, z["dy"], z["dz"], 0.0), plant=1.0, quiver=(0.8, 0.0)), "smooth"))
    z = cz(0.8)
    ks.append((9, pk(off=z["off"], rot=z["ln"], dL=(0.0, z["dy"], z["dz"], 0.0), plant=0.7, tipz=0.02), "smooth"))
    ks.append((11, K31(off=(0.0, 0.0, -0.004), rot=lean(1.0), tipz=0.0, Lw=0.0), "smooth"))
    ks.append((12, K31(), "out"))
    return ks


def _flag_neck_angle(P, frames=(4, 6, 8)):
    """A14z: peor angulo desde la vertical de Hips->Neck.head (la silueta del torso) en los fotogramas de flag dados, con las claves de P."""
    arm = arm_obj()
    mw = arm.matrix_world
    CTX["PT"] = P["PT"]
    worst = 0.0
    for f in frames:
        pose31(frame_state(flag_keys(P), f), refine=6)
        bpy.context.view_layer.update()
        v = (mw @ arm.pose.bones["Neck"].head) - (mw @ arm.pose.bones["Hips"].head)
        a = math.degrees(math.atan2(math.hypot(v.x, v.y), v.z)) if v.length > 1e-6 else 0.0
        worst = max(worst, a)
    return worst


def build_flag(P=None):
    """Clip flag (A14u): 12 f, sin bucle, plant en f4. Torso casi vertical (<= 15 grados), vara clavada EN VERTICAL (5 grados) delante del pecho,
    alcance de CLIP 0,35 m (el empujon de raiz pone el resto), rodillas dobladas y cabeza caida (cojo agotado), mano sobre el hombro en f2. Sin palmadita (V.9)."""
    _need_marks()
    base()
    if P is None:
        sv = (CTX.get("solved") or {}).get("flag") or solve_crouch(FLAG_ANG, None, FLAG_DIST, "flag")
        if not sv["ok"]:
            raise A14Stop("flag: no hay agachado con rodilla <= %.0f que llegue a %.3f m (ventana %.3f)" % (KNEE_STAGES[-1], FLAG_DIST, sv["r"]["dist"]))
        gp = plant_geometry(FLAG_ANG, sv["ps"], FLAG_DIST)
        P = dict(ang=FLAG_ANG, gs=gp["gs"], PT=gp["PT"], dist=gp["dist"], ps=sv["ps"])
        # A14z: recorte de tronco por MEDIDA. La base del idle_limp ya inclina ~10-13 grados; se mide Hips->Neck.head y se resta de Spine+Chest lo que sobre
        for _t in range(3):
            worst = _flag_neck_angle(P)
            print("A14_TORSO flag it=%d spine+chest=%.1f Hips->Neck.head max f4/f6/f8=%.1f (objetivo %.1f, tope %.1f)" % (_t, P["ps"]["lean"], worst, FLAG_NECK_AIM, FLAG_NECK_MAX))
            if worst <= FLAG_NECK_AIM + 1.0:
                break
            ps2 = dict(P["ps"], lean=max(FLAG_LEAN_FLOOR, P["ps"]["lean"] - (worst - FLAG_NECK_AIM)))
            if ps2["lean"] >= P["ps"]["lean"] - 1e-6:
                break
            try:
                gp2 = plant_geometry(FLAG_ANG, ps2, FLAG_DIST)
            except A14Stop as ex:
                print("A14_TORSO flag sin ventana de alcance con spine+chest=%.1f: se queda con el anterior (%s)" % (ps2["lean"], ex))
                break
            P = dict(ang=FLAG_ANG, gs=gp2["gs"], PT=gp2["PT"], dist=gp2["dist"], ps=ps2)
        P = _close_plant("flag", flag_keys, P, FLAG_DIST, 4)
    CTX["PT"] = P["PT"]
    CTX["last_flag"] = P
    return _build("flag", flag_keys(P), LENGTHS["flag"], marks=((MARKER_PLANT, 4),), final_state=K31())


# victory (T-037.A14k): la caida de pelvis del golpe 2 pasa de 0,045 a ~0,027 (criterio 0,02-0,03) con rebote ~0,010
_victory_keys_orig = victory_keys


def victory_keys():
    fix = {18: -0.027, 19: -0.0165, 21: -0.026, 24: -0.027}
    out = []
    for f, st, e in _victory_keys_orig():
        if f in fix:
            o = st["off"]
            st["off"] = (o[0], o[1], fix[f])
        out.append((f, st, e))
    return out


def late_checks():
    """Empalme victory f36 -> victory_loop f0 (victory se construye ANTES que el bucle: en a14_check aun no existe y daba None)."""
    if "victory" in bpy.data.actions and "victory_loop" in bpy.data.actions:
        d = _max_diff("victory", LENGTHS["victory"], "victory_loop", 0)
        print("A14_CHECK victory empalme_victory_f36_loop_f0 %s %s" % ("OK" if (d is not None and d < 1e-4) else "FALLA", d))


_main_orig = main


def main(argv=None):
    res = _main_orig(argv)
    try:
        late_checks()
    except Exception as ex:
        print("A14_CHECK late ERROR %s" % ex)
    return res


if "BUILDERS" in globals():
    BUILDERS.update(probe=build_probe, flag=build_flag)

_MINE = {k: v for k, v in globals().items() if (k not in _PRE or _PRE[k] is not v) and k not in ("_PRE", "_MINE")}

if "--a14" in sys.argv:
    main()
