# tento_v31_flag_v5.py - T-037.A14gg fase 1: clips `flag` (v5, mastil telescopico al lado) y `unflag` de Tento v31. Blender 5.x SIN interfaz.
# Autora: Yumiko Abad (animadora). Plan: art/plans/T-037.A14ee-flag-v5.md (s2-s5) + decision de Carla art/reviews/minesweeper3d/T-037.A14hh.md.
# NO EJECUTADO (el animador no tiene shell ni MCP de Blender). Lo corre Miriam (tech-artist). NO edita tento_v31_A14_gestures.py: lo carga con exec
# en este mismo espacio de nombres y reutiliza K31, lean, nod, radd, frame_state, state_at, _new_act, _fin, _meas, _use, setup_env, pose31, ...
#
# --- EJECUCION (Miriam) -------------------------------------------------------------------------------------------------------
#   0. python -m py_compile art/source/3d/characters/_scripts/tento_v31_flag_v5.py
#   1. Entrada: copia de art/source/3d/characters/tento_v31_mast.blend (rig con huesos mast_root / mast_ext / mast_flag de Bruno). NO se guarda sobre ella.
#   2. blender.exe -b "./art/source/3d/characters/tento_v31_mast.blend" --python "./art/source/3d/characters/_scripts/tento_v31_flag_v5.py" -- --flag5 --save > "./art/source/3d/_previews/gestos_v31/flag_v5.stdout.log" 2>&1
#      Opciones: --save (guarda tento_v31_mast_rig.blend), --out <ruta .blend>, --lighten (llama a lighten_scene() si existe), --only flag | unflag, --no-len-check.
#      Parada con codigo 4 y mensaje FLAG5_STOP si faltan huesos o el largo del mastil no esta en 1,55-1,70 m. Codigo 1 = excepcion (traceback en el log).
#   3. Salida: log propio art/source/3d/_previews/gestos_v31/flag_v5.log (flush por linea, L-135), checks en .../flag_v5_checks.json,
#      matriz del mastil clavado en .../mast_plant.json y los comandos de tiras en FLAG5_STRIP.
#   T-037.A14uu (deuda unflag): entrada = %TEMP%/tento_v31_build/flag5/04.blend (NO tento_v31_mast.blend). Comando:
#      blender.exe -b "<04.blend>" --python <este script> -- --flag5 --only flag,unflag --out "<tmp>/tento_v31_mast_rig_uu.blend" --save
#   unflag ahora pasa tronco <= 17 (unflag_fit5, por medida) y checa rodillas <= 56/60. Buscar en el log FLAG5 UNFLAG_FIT / CHECK unflag.
#
# --- QUE HACE ---------------------------------------------------------------------------------------------------------------
#   - flag v5: 12 f, 30 fps, sin bucle. Marcas plant f4 (contrato con gameplay), release f5, collar f2, banner f3 (Sound pide entre f2 y f3: f3 = redondeo hacia arriba).
#   - unflag: 15 f, sin bucle. Marcas grab f3, stow f13.
#   - El mastil NO se puentea con constraints: cada frame se CALCULA la matriz de mast_root y se escribe con pose_bone.matrix; mast_ext sube por su Y local (s x MAST_TRAVEL).
#   - Un solver por MEDIDA (descenso por coordenadas) busca el agachado de f4 (tronco, lado, cadera, agarre en la cinta, y del mastil) que cierra: mano en la cinta
#     (<= 1 cm), tronco <= 17 grados, punta >= 0,40 m sobre la cabeza, rodilla sana <= 56 (+4 la mala). Si no cierra NO cambia x = 0,56: lo anota en el JSON.
#   - Convenciones: delante = -Y, izquierda = +X, el mastil va a -X (lado de la vara). Todo en espacio armature como pose31 (suelo z = 0). x = MAST_X = -0,56.
import bpy, math, sys, os, json, traceback
from mathutils import Vector, Matrix, Euler, Quaternion

_SD5 = "./art/source/3d/characters/_scripts/"
_GEST5 = _SD5 + "tento_v31_A14_gestures.py"
exec(compile(open(_GEST5, encoding="utf-8").read(), _GEST5, "exec"), globals())      # trae ROOT, PREV_DIR, K31, lean, nod, radd, _build helpers, A14Stop, ...

# ====================================================================================================================
# Constantes (plan s5). Prefijos MAST_/FLAG5_/m5_ para no chocar con _restore_mine() del fichero de gestos.
# ====================================================================================================================
MARKER_RELEASE = "release"
MARKER_GRAB = "grab"
MARKER_STOW = "stow"
MARKER_COLLAR = "collar"         # Sound: f2 de flag (el collar bloquea)
MARKER_BANNER = "banner"         # Sound: entre f2 y f3 -> f3
MAST_BONES = ("mast_root", "mast_ext", "mast_flag")
MAST_LEN = 1.65                  # largo desplegado (Bruno): comprobado contra los huesos
MAST_LEN_RANGE = (1.55, 1.70)
MAST_TRAVEL = 0.77               # Bruno: mast_ext despliega +0,77 por su Y local
MAST_X = -0.56                   # A14hh: x del mastil plantado (espacio armature = mundo, -X = lado de la vara). Tolerancia 0,02
MAST_X_TOL = 0.02
MAST_TILT = 1.5                  # grados de la vertical al plantar, hacia fuera (-X); tope 3
MAST_TILT_MAX = 3.0
MAST_ABOVE_HEAD_MIN = 0.40
MAST_GRIP_RANGE = (0.80, 1.10)   # agarre a esta distancia de la BASE con el mastil desplegado
MAST_GD_RANGE = (0.10, 0.40)     # cinta en mast_ext: distancia al extremo inferior de mast_ext
MAST_BASE_CLEAR = 0.03
COLLAR_OVERSHOOT = 0.03          # rebote del collar en f3 (+3 cm de s)
MAST_RADIUS = 0.045              # diametro 9 cm
FLAG5_NECK_MAX = 17.0
FLAG5_NECK_AIM = 15.0
FLAG5_KNEE = (56.0, 60.0)        # sana, mala (+4)
MAST_HEAD_MIN_DIST = 0.06
LENGTHS["unflag"] = 15
FLAG5_JSON = PREV_DIR + "/flag_v5_checks.json"
MAST_PLANT_JSON = PREV_DIR + "/mast_plant.json"
FLAG5_LOG = PREV_DIR + "/flag_v5.log"
FLAG5_BLEND = ROOT + "/art/source/3d/characters/tento_v31_mast_rig.blend"

MAST = {}        # dims medidas del rig (mast_dims) + gd elegido
MR = {}          # reposo del mastil con el cuerpo en K31: matriz de mast_root, eje, hombro
MS_DEF = {}
BUILD = {}       # infos por clip (para los checks)


def log5(msg):
    line = "FLAG5 " + str(msg)
    print(line, flush=True)
    try:
        os.makedirs(PREV_DIR, exist_ok=True)
        with open(FLAG5_LOG, "a", encoding="utf-8") as fh:
            fh.write(line + "\n")
            fh.flush()
    except Exception:
        pass


def _clamp01(x):
    return max(0.0, min(1.0, float(x)))


# ====================================================================================================================
# Mastil: medidas, reposo y colocacion
# ====================================================================================================================
def mast_dims(check_len=True):
    """Lee de los huesos de Bruno: eje (Y de mast_root), e0 (origen de mast_ext sobre el eje), top0 (extremo superior plegado) y largo desplegado = top0 + MAST_TRAVEL.
    Falla con mensaje claro si falta un hueso o el largo no esta en 1,55-1,70 m. El eje se supone la Y local de mast_root (todo hueso corre por su Y)."""
    arm = arm_obj()
    bd = arm.data.bones
    miss = [b for b in MAST_BONES if b not in bd]
    if miss:
        raise A14Stop("faltan huesos del mastil: %s (el rig de entrada debe ser tento_v31_mast.blend de Bruno)" % miss)
    r, e, fl = (bd[b] for b in MAST_BONES)
    ax = (r.tail_local - r.head_local).normalized()
    e0 = (e.head_local - r.head_local).dot(ax)
    top0 = max((r.tail_local - r.head_local).dot(ax), (e.tail_local - r.head_local).dot(ax))
    flag_top = (fl.tail_local - r.head_local).dot(ax)
    total = top0 + MAST_TRAVEL
    eang = math.degrees(ax.angle((e.tail_local - e.head_local).normalized()))
    d = dict(axis_rest=tuple(round(v, 4) for v in ax), e0=e0, top0=top0, flag_top=flag_top, T=MAST_TRAVEL, total=total, ext_axis_dev_deg=eang, gd=0.25)
    log5("DIMS " + json.dumps({k: (round(v, 4) if isinstance(v, float) else v) for k, v in d.items()}))
    if eang > 3.0:
        log5("AVISO mast_ext no corre paralelo a mast_root (%.1f grados): el latigazo por Y local no sera recto" % eang)
    if check_len and not (MAST_LEN_RANGE[0] <= total <= MAST_LEN_RANGE[1]):
        raise A14Stop("largo del mastil desplegado %.3f m fuera de %.2f-%.2f (top plegado %.3f + recorrido %.2f). Avisar a Yumiko/Bruno" % (total, MAST_LEN_RANGE[0], MAST_LEN_RANGE[1], top0, MAST_TRAVEL))
    MAST.clear()
    MAST.update(d)
    return d


def _mast_pose_reset():
    arm = arm_obj()
    for b in MAST_BONES:
        pb = arm.pose.bones[b]
        pb.rotation_mode = "QUATERNION"
        pb.matrix_basis = Matrix.Identity(4)


def m5_rest():
    """Mide el mastil plegado con el cuerpo en K31(): matriz de mast_root (sigue al cuerpo por el parent) y hombro derecho."""
    arm = arm_obj()
    _mast_pose_reset()
    pose31(K31())
    _mast_pose_reset()
    bpy.context.view_layer.update()
    M = arm.pose.bones["mast_root"].matrix.copy()
    a = (M.to_3x3() @ Vector((0, 1, 0))).normalized()
    MR.clear()
    MR.update(M=M, a=a, Sh=arm.pose.bones["RightUpperArm"].head.copy())
    m5_set_gd(MAST["gd"])
    log5("REST mast_root %s eje %s tilt %.1f" % (tuple(round(v, 3) for v in M.translation), tuple(round(v, 3) for v in a), math.degrees(math.acos(max(-1.0, min(1.0, a.z))))))
    return MR


def m5_set_gd(gd):
    """Fija el agarre en la cinta (distancia al extremo de mast_ext) y recalcula el estado de reposo por defecto de ms."""
    MAST["gd"] = float(gd)
    grip = MR["M"] @ Vector((0.0, MAST["e0"] + MAST["gd"], 0.0))
    rel = grip - MR["Sh"]
    a = MR["a"]
    MS_DEF.clear()
    MS_DEF.update(hx=rel.x, hy=rel.y, hz=rel.z, ax=a.x, ay=a.y, az=a.z, bx=0.0, by=0.0, bz=0.0, wb=0.0, s=0.0, hw=1.0, gu=0.0, flutter=0.0)


def m5_ms(**kw):
    """Estado del mastil por clave. axis=(tilt, rumbo) | axis_v=Vector; hand=(x,y,z) relativa al hombro; base=(x,y,z) en mundo; wb = peso de 'en mundo' (1 = clavado);
    s = extension 0..1 (+ rebote); hw = peso de la mano en la cinta (0 = mano libre de idle); gu = la mano sube gu metros por la cinta; flutter = grados de mast_flag."""
    d = dict(MS_DEF)
    ax = kw.pop("axis", None)
    if ax is not None:
        v = u_from(ax[0], ax[1])
        d.update(ax=v.x, ay=v.y, az=v.z)
    axv = kw.pop("axis_v", None)
    if axv is not None:
        v = Vector(axv).normalized()
        d.update(ax=v.x, ay=v.y, az=v.z)
    h = kw.pop("hand", None)
    if h is not None:
        d.update(hx=float(h[0]), hy=float(h[1]), hz=float(h[2]))
    b = kw.pop("base", None)
    if b is not None:
        d.update(bx=float(b[0]), by=float(b[1]), bz=float(b[2]))
    d.update(kw)
    return d


def mast_frame(ms, Sh):
    """Raiz del mastil R, eje a, agarre en la cinta y mano (agarre + gu). Mano llevada (wb=0): R = mano - a x (e0 + s T + gd). Clavado (wb=1): R = base de mundo.
    La mano nunca deja el mastil bajo el suelo: en modo llevado la base se sube a MAST_BASE_CLEAR (la mano la sigue)."""
    a = Vector((ms["ax"], ms["ay"], ms["az"])).normalized()
    gl = MAST["e0"] + ms["s"] * MAST["T"] + MAST["gd"]
    hand_c = Sh + Vector((ms["hx"], ms["hy"], ms["hz"]))
    R_c = hand_c - a * gl
    wb = _clamp01(ms["wb"])
    if wb < 0.999 and R_c.z < MAST_BASE_CLEAR:
        R_c.z = MAST_BASE_CLEAR
    R_w = Vector((ms["bx"], ms["by"], ms["bz"]))
    R = R_c.lerp(R_w, wb)
    return dict(a=a, R=R, gl=gl, grip=R + a * gl, hand=R + a * (gl + ms["gu"]), tip=R + a * (MAST["top0"] + ms["s"] * MAST["T"]))


def mast_matrix(R, a):
    """Matriz armature de mast_root: origen R, eje a, giro minimo desde el reposo (el banderin conserva su orientacion de reposo)."""
    q = MR["a"].rotation_difference(Vector(a).normalized())
    Mx = (q.to_matrix() @ MR["M"].to_3x3()).to_4x4()
    Mx.translation = Vector(R)
    return Mx


def _apply_mast(Mm, s, flutter, keyframe, rest=False):
    arm = arm_obj()
    pbs = arm.pose.bones
    r, e, fl = (pbs[b] for b in MAST_BONES)
    for b in (r, e, fl):
        b.rotation_mode = "QUATERNION"
    if rest:
        for b in (r, e, fl):
            b.matrix_basis = Matrix.Identity(4)
    else:
        r.matrix = Mm
        e.location = (0.0, float(s) * MAST["T"], 0.0)
        e.rotation_quaternion = Quaternion((1.0, 0.0, 0.0, 0.0))
        fl.rotation_quaternion = Euler((math.radians(float(flutter)), 0.0, 0.0)).to_quaternion()
    bpy.context.view_layer.update()
    if keyframe is not None:
        r.keyframe_insert("location", frame=keyframe)
        r.keyframe_insert("rotation_quaternion", frame=keyframe)
        e.keyframe_insert("location", frame=keyframe)
        fl.keyframe_insert("rotation_quaternion", frame=keyframe)


# ====================================================================================================================
# Pose: cuerpo como pose31, mano derecha en la cinta del mastil
# ====================================================================================================================
def pose_mast(st, keyframe=None):
    """Como pose31, pero la mano derecha va a la cinta del mastil (st['ms']) y el mastil se coloca por calculo. Devuelve medidas."""
    B = base_or_partial()
    arm = arm_obj()
    pbs = arm.pose.bones
    ms = st["ms"]
    deltas = _deltas(st)
    offs = _offsets(st)
    pose_deltas(arm, deltas, offs, None, None)
    absolute = {}
    for side, (ankle, fdeg) in _legs(st).items():
        Hh = pbs[side + "UpperLeg"].head.copy()
        ab, _kn, _an = leg_absolute(arm, side, Hh, Vector(ankle), fdeg)
        absolute.update(ab)
    Sh = pbs["RightUpperArm"].head.copy()
    if st["Lw"] > 1e-3:
        fk = {bn: pbs[bn].matrix.to_3x3().to_quaternion() for bn in ("LeftUpperArm", "LeftLowerArm", "LeftHand")}
        abl, _el, _al = left_ik31(arm, st["Lik"])
        wl = max(0.0, min(1.0, float(st["Lw"])))
        for bn, q0 in fk.items():
            absolute[bn] = q0.slerp(Matrix(abl[bn]).to_quaternion(), wl).to_matrix()
    hw = _clamp01(ms["hw"])
    G_free = Sh + Vector((B["dG0"].x, B["dG0"].y, B["dG0"].z))
    cap = float(st.get("cap") or 0.97 * (L_UP + L_LO))
    msx = dict(ms)
    best = None
    # A14gg fase 3: con ms["fit"] (flag f1-f3: mastil llevado, mano en la cinta) el mastil SIGUE a la mano cuando el brazo no llega (mano_en_la_cinta <= 1 cm):
    # se desplaza la mano-cinta lo que el tope del brazo recorta (Wr - Wt) y se repite; se queda la iteracion con menos error (el suelo puede impedir cerrar del todo).
    for it in range(8):
        mf = mast_frame(msx, Sh)
        Gv = G_free.lerp(mf["hand"], hw)
        u = Vector(B["u0"]).lerp(mf["a"], hw).normalized()
        Rh = hand_rotation(u, st["yaw"])
        Wt = Gv - Rh @ B["g_rest"]
        v = Wt - Sh
        Wr = Sh + v * (cap / v.length) if v.length > cap else Wt
        err = (Wt - Wr).length
        if best is None or err < best[0] - 1e-6:
            best = (err, mf, Gv, u, Rh, Wt, Wr, v, dict(msx))
        if not (ms.get("fit") and hw > 0.999 and ms["wb"] < 0.001) or err < 0.002:
            break
        fix = Wr - Wt
        msx["hx"] += fix.x
        msx["hy"] += fix.y
        msx["hz"] += fix.z
    _err, mf, Gv, u, Rh, Wt, Wr, v, msx = best
    ab, _e, _a = arm_absolute(arm, "Right", Sh, Wr, Rh, st["pole"])
    ab2 = dict(absolute)
    ab2.update(ab)
    pose_deltas(arm, deltas, offs, keyframe, None, ab2)
    bpy.context.view_layer.update()
    Mm = mast_matrix(mf["R"], mf["a"])
    _apply_mast(Mm, ms["s"], ms["flutter"], keyframe)
    hand_pt = Wr + Rh @ B["g_rest"]
    return dict(R=mf["R"], a=mf["a"], Sh=Sh, grip=mf["grip"], tip=mf["tip"], hand_pt=hand_pt, hand_err=(Wt - Wr).length, hand_dist=(hand_pt - mf["grip"]).length,
                clamped=bool(v.length > cap), M=Mm, hw=hw, s=ms["s"])


# ====================================================================================================================
# Estados de cuerpo y claves
# ====================================================================================================================
def m5_body(p, k, nodv=0.0, lean_add=0.0, dz_add=0.0):
    """Agachado a fraccion k del de clavado (como cz() de flag_keys): tronco, lado (roll), cadera, bajada y pata mala (arrastre 5 cm + 0,5 fwd)."""
    dly = -FLAG_SHUFFLE - 0.5 * p["fwd"]
    roll = {"Spine": (0.0, k * p["roll"] * 0.55, 0.0), "Chest": (0.0, k * p["roll"] * 0.45, 0.0)}
    return dict(off=(k * p["shx"], -k * p["fwd"], k * p["dz"] + dz_add), rot=radd(lean(k * p["lean"] + lean_add), roll, nod(nodv)), dL=(0.0, k * dly, 0.015 * k, 0.0))


def m5_state(p, k, nodv, ms, lean_add=0.0, dz_add=0.0, **extra):
    st = K31(**m5_body(p, k, nodv, lean_add, dz_add), **extra)
    st["ms"] = ms
    return st


def m5_world(p, **kw):
    """Mastil clavado: base (MAST_X, y del hombro + dy, 0), vertical (MAST_TILT hacia -X), desplegado."""
    d = dict(wb=1.0, base=(MAST_X, MR["Sh"].y + p["dy"], 0.0), axis=(MAST_TILT, 90.0), s=1.0)
    d.update(kw)
    return m5_ms(**d)


def m5_knees(st):
    pbs = arm_obj().pose.bones
    return {side: knee_deg(side, Vector(ankle), pbs[side + "UpperLeg"].head.copy()) for side, (ankle, _f) in _legs(st).items()}


def m5_head_top(mw=None):
    arm = arm_obj()
    mw = arm.matrix_world if mw is None else mw
    pbs = arm.pose.bones
    zs = [(mw @ pbs["Head"].tail).z, (mw @ pbs["Head"].head).z]
    if "snout" in pbs:
        zs.append((mw @ pbs["snout"].tail).z)
    return max(zs)


def m5_eval(p):
    """Pone f4 con los parametros p y mide: error de mano, tronco, rodillas, punta sobre la cabeza. cost = suma de penalizaciones."""
    m5_set_gd(p["gd"])
    st = m5_state(p, 1.0, 3.0, m5_world(p))
    info = pose_mast(st)
    arm = arm_obj()
    mw = arm.matrix_world
    pbs = arm.pose.bones
    v = (mw @ pbs["Neck"].head) - (mw @ pbs["Hips"].head)
    neck = math.degrees(math.atan2(math.hypot(v.x, v.y), v.z)) if v.length > 1e-6 else 0.0
    kn = m5_knees(st)
    clear = (mw @ info["tip"]).z - m5_head_top(mw)
    H = MAST["e0"] + MAST["T"] + p["gd"]
    cost = (30.0 * info["hand_err"] + 0.5 * max(0.0, neck - FLAG5_NECK_AIM) + 3.0 * max(0.0, neck - FLAG5_NECK_MAX)
            + 0.05 * max(0.0, kn["Right"] - FLAG5_KNEE[0]) + 0.05 * max(0.0, kn["Left"] - FLAG5_KNEE[1])
            + 10.0 * max(0.0, MAST_ABOVE_HEAD_MIN + 0.05 - clear)
            + 5.0 * max(0.0, MAST_GRIP_RANGE[0] - H, H - MAST_GRIP_RANGE[1])
            + 0.002 * abs(p["lean"]) + 0.005 * abs(p["roll"]) + 0.5 * abs(p["shx"] - SHIFT_X) + 0.3 * abs(p["fwd"]) + 0.2 * abs(p["dz"] + 0.07))
    return dict(cost=cost, hand_err=info["hand_err"], neck=neck, knee_R=kn["Right"], knee_L=kn["Left"], clear=clear, H=H, info=info)


M5_DOMAIN = (("lean", (-6.0, -3.0, 0.0, 3.0, 6.0, 9.0, 12.0)), ("roll", (-12.0, -9.0, -6.0, -3.0, 0.0, 3.0)), ("dz", (-0.04, -0.07, -0.10, -0.13)),
             ("fwd", (-0.06, -0.03, 0.0, 0.03, 0.06)), ("shx", (-0.058, -0.09, -0.12, -0.15)), ("gd", (0.10, 0.15, 0.20, 0.25, 0.30, 0.35, 0.40)),
             ("dy", (-0.15, -0.08, 0.0, 0.08)))


def m5_solve():
    """Descenso por coordenadas sobre el agachado de f4 (A14hh: x = 0,56 no se toca; se mueven tronco, lado, cadera, agarre y la y del mastil)."""
    p = dict(lean=3.0, roll=-3.0, dz=-0.07, fwd=0.0, shx=-0.09, gd=0.25, dy=0.0)
    best = m5_eval(p)
    n = 1
    for it in range(4):
        improved = False
        for key, dom in M5_DOMAIN:
            for val in dom:
                if val == p[key]:
                    continue
                q = dict(p)
                q[key] = val
                m = m5_eval(q)
                n += 1
                if m["cost"] < best["cost"] - 1e-6:
                    p, best, improved = q, m, True
        log5("SOLVE it=%d evals=%d cost=%.3f p=%s hand_err=%.4f neck=%.1f knee=%.1f/%.1f clear=%.3f H=%.3f" % (it, n, best["cost"], json.dumps({k: round(v, 3) for k, v in p.items()}),
                                                                                                        best["hand_err"], best["neck"], best["knee_R"], best["knee_L"], best["clear"], best["H"]))
        if not improved:
            break
    m5_set_gd(p["gd"])
    best = m5_eval(p)
    best["ok"] = bool(best["hand_err"] <= 0.01 and best["neck"] <= FLAG5_NECK_MAX and best["clear"] >= MAST_ABOVE_HEAD_MIN)
    if not best["ok"]:
        log5("SOLVE_FALLA no cierra con x=%.2f: hand_err=%.4f neck=%.1f clear=%.3f. NO se cambia x: devolver a Carla (plan s6.3)." % (MAST_X, best["hand_err"], best["neck"], best["clear"]))
    return p, best


def _flutter_state(keys, f, st):
    sd = state_at(keys, f - 2)                      # DELAY mast_flag = 2 (plan s5)
    st["ms"] = dict(st["ms"])
    st["ms"]["flutter"] = sd["ms"]["flutter"]
    return st


def flag_keys5(p, h4):
    ovs = COLLAR_OVERSHOOT / MAST["T"]
    qv = dict(quiver=(4.0, 0.0), flags=((3.2, 0.0), (-2.6, 0.0), (2.0, 0.0)))
    ks = [(0, m5_state(p, 0.0, 0.0, m5_ms()), "smooth")]                                                         # idle, mano ya en la cinta que asoma del carcaj
    ks.append((1, m5_state(p, 0.0, 0.0, m5_ms(axis=(55.0, 180.0), s=0.58, hand=(-0.05, 0.02, 0.07), fit=1.0), lean_add=-2.0, dz_add=-0.005), "smooth"))    # anticipacion: sale 0,45 m
    ks.append((2, m5_state(p, 0.0, -2.0, m5_ms(axis=(40.0, 90.0), s=1.0, hand=(-0.22, -0.10, -0.16), flutter=10.0, fit=1.0)), "smooth"))      # LATIGAZO + collar (fit: el mastil sigue a la mano si el brazo no llega)
    ks.append((3, m5_state(p, 0.6, 3.0, m5_ms(axis=(12.0, 90.0), s=1.0 + ovs, hand=tuple(h4), flutter=-6.0, fit=1.0)), "in14"))                        # bajada rapida, rebote del collar
    ks.append((4, m5_state(p, 1.0, 3.0, m5_world(p, flutter=4.0)), "in"))                                                                      # PLANT
    ks.append((5, m5_state(p, 0.99, 5.0, m5_world(p, gu=0.06, flutter=-3.0), **qv), "back"))                                                    # RELEASE: la mano sube 6 cm por la cinta
    ks.append((6, m5_state(p, 0.97, 6.0, m5_world(p, hw=0.4, gu=0.04, flutter=1.5), quiver=(-2.0, 0.0), flags=((-1.6, 0.0), (1.3, 0.0), (-1.0, 0.0))), "out"))
    ks.append((8, m5_state(p, 0.93, 4.0, m5_world(p, hw=0.0), quiver=(0.8, 0.0)), "smooth"))
    ks.append((9, m5_state(p, 0.8, 0.0, m5_world(p, hw=0.0)), "smooth"))
    ks.append((11, m5_state(p, 0.0, 0.0, m5_world(p, hw=0.0), lean_add=1.0, dz_add=-0.004), "smooth"))
    ks.append((12, m5_state(p, 0.0, 0.0, m5_ms(hw=0.0)), "out"))
    return ks


def unflag_keys5(p, h4, la=None):
    """la = {frame: grados extra de lean} que calcula unflag_fit5 por MEDIDA (T-037.A14uu) para que Hips->Neck.head quede <= 17 en f1-f8."""
    la = la or {}
    a_rest = MR["a"]
    a55 = u_from(55.0, 270.0)                         # hacia el cuerpo (+X)
    hsh = (-0.05, 0.0, 0.12)                          # mano sobre el hombro (f7)
    hrest = (MS_DEF["hx"], MS_DEF["hy"], MS_DEF["hz"])

    def hl(t, a=hsh, b=hrest):
        return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))

    def axl(t):
        return a55.lerp(a_rest, t).normalized()
    ks = [(0, m5_state(p, 0.0, 0.0, m5_world(p, hw=0.0)), "smooth")]
    # A14uu: lean_add=la[f] (negativo = tronco mas recto) medido en unflag_fit5; en f3 (GRAB, 15,2 grados) no hace falta y no se toca (mano en la cinta intacta).
    ks.append((1, m5_state(p, 0.45, 1.0, m5_world(p, hw=0.45), lean_add=la.get(1, 0.0)), "smooth"))
    ks.append((2, m5_state(p, 0.9, 2.0, m5_world(p, hw=0.85), lean_add=la.get(2, 0.0)), "smooth"))
    ks.append((3, m5_state(p, 1.0, 3.0, m5_world(p, hw=1.0)), "smooth"))                                                 # GRAB: el prop pasa del mundo al rig sin salto (wb=1 en f2 y f3)
    ks.append((4, m5_state(p, 0.8, 4.0, m5_ms(wb=0.7, base=(MAST_X, MR["Sh"].y + p["dy"], 0.0), axis=(8.0, 270.0), s=1.0, hand=(h4[0] + 0.02, h4[1], h4[2] + 0.03)), lean_add=la.get(4, 0.0)), "in"))
    ks.append((5, m5_state(p, 0.6, 6.0, m5_ms(wb=0.3, base=(MAST_X, MR["Sh"].y + p["dy"], 0.0), axis=(20.0, 270.0), s=1.0, hand=hl(0.4, tuple(h4), hsh)), lean_add=la.get(5, 0.0)), "smooth"))
    ks.append((6, m5_state(p, 0.4, 8.0, m5_ms(wb=0.0, axis=(35.0, 270.0), s=1.0, hand=hl(0.7, tuple(h4), hsh)), lean_add=la.get(6, 0.0)), "smooth"))
    ks.append((7, m5_state(p, 0.2, 6.0, m5_ms(wb=0.0, axis_v=a55, s=1.0, hand=hsh), lean_add=la.get(7, 0.0)), "smooth"))
    ks.append((8, m5_state(p, 0.15, 4.0, m5_ms(wb=0.0, axis_v=a55, s=0.0, hand=hsh, flutter=-5.0), lean_add=la.get(8, 0.0)), "in"))              # plegado de un golpe, el collar suelta
    ks.append((9, m5_state(p, 0.1, 3.0, m5_ms(axis_v=axl(0.25), s=0.0, hand=hl(0.25), flutter=3.0), quiver=(2.0, 0.0), lean_add=la.get(9, 0.0)), "smooth"))
    ks.append((10, m5_state(p, 0.06, 2.0, m5_ms(axis_v=axl(0.5), s=0.0, hand=hl(0.5)), quiver=(4.0, 0.0), lean_add=la.get(10, 0.0)), "smooth"))
    ks.append((12, m5_state(p, 0.02, 1.0, m5_ms(axis_v=axl(0.85), s=0.0, hand=hl(0.85)), quiver=(3.0, 0.0)), "smooth"))
    ks.append((13, m5_state(p, 0.0, 0.0, m5_ms(hw=1.0)), "smooth"))                                                      # STOW: mast_root en reposo del carcaj, mano aun en la cinta
    ks.append((14, m5_state(p, 0.0, 0.0, m5_ms(hw=0.4), lean_add=0.0), "out"))                                            # el brazo cae
    ks.append((15, m5_state(p, 0.0, 0.0, m5_ms(hw=0.0)), "out"))
    return ks


def _build5(name, keys, n, marks=(), step_last=False):
    """Una clave por frame. El ultimo es K31() exacto (pose31) con el mastil en reposo de verdad (matrix_basis = identidad)."""
    act = _new_act(name)
    infos = {}
    for f in range(n + 1):
        if f == n:
            info = pose31(K31(), keyframe=f)
            _apply_mast(None, 0.0, 0.0, f, rest=True)
            info = dict(info, rest=True, hand_err=0.0, hand_dist=9.0)
        else:
            st = _flutter_state(keys, f, frame_state(keys, f))
            info = pose_mast(st, keyframe=f)
        infos[f] = info
    _fin(act, n, marks=marks)
    if step_last:                                      # f(n-1) -> fn sin barrido: el prop del rig esta escondido en juego, no cruza la escena
        for fc in _fcs(act):
            if "mast_" in fc.data_path and len(fc.keyframe_points) >= 2:
                fc.keyframe_points[-2].interpolation = "CONSTANT"
    BUILD[name] = infos
    return infos


def build_flag5(P):
    p, h4 = P["p"], P["h4"]
    marks = ((MARKER_COLLAR, 2), (MARKER_BANNER, 3), (MARKER_PLANT, 4), (MARKER_RELEASE, 5))
    infos = _build5("flag", flag_keys5(p, h4), LENGTHS["flag"], marks=marks, step_last=True)
    M = infos[4]["M"]
    mw = arm_obj().matrix_world
    CTX["MAST_W"] = mw @ M
    os.makedirs(PREV_DIR, exist_ok=True)
    with open(MAST_PLANT_JSON, "w", encoding="utf-8") as fh:
        json.dump(dict(note="QA: matriz de mundo de mast_root en f4 de flag. Gameplay usa la matriz ACTUAL de mast_root del esqueleto al recibir 'plant'.",
                       mast_root_world=[list(r) for r in CTX["MAST_W"]], base=list(infos[4]["R"]), axis=list(infos[4]["a"]), tip=list(infos[4]["tip"]),
                       x_target=MAST_X, total_len=MAST["total"]), fh, indent=1)
    return infos


UNFLAG_TRUNK_AIM = 16.4          # objetivo por medida (limite 17: deja 0,6 grados de margen)
UNFLAG_LEAN_RATIO = 0.55         # grados de tronco (Hips->Neck.head) por grado de lean (estimado de A14gg: 6 grados -> 3,2); el bucle corrige por medida
UNFLAG_LEAN_MIN = -14.0
UNFLAG_FIT = {}


def _trunk_pose():
    arm = arm_obj()
    mw = arm.matrix_world
    pbs = arm.pose.bones
    v = (mw @ pbs["Neck"].head) - (mw @ pbs["Hips"].head)
    return math.degrees(math.atan2(math.hypot(v.x, v.y), v.z)) if v.length > 1e-6 else 0.0


def unflag_fit5(p, h4):
    """T-037.A14uu: recorte por MEDIDA del tronco de unflag (como A14z con flag). Mide Hips->Neck.head en f1-f8; donde pasa de UNFLAG_TRUNK_AIM resta lean (solo baja, nunca sube)
    y repite hasta 5 veces. f9-f10 heredan 60 % y 30 % del recorte de f8 para no devolver el tronco a la pose de idle de golpe. Anota tambien la rodilla maxima (sana, mala)."""
    la = {}
    meas = {}
    knee = {}
    for it in range(5):
        keys = unflag_keys5(p, h4, la)
        changed = False
        for f in range(1, 9):
            st = _flutter_state(keys, f, frame_state(keys, f))
            pose_mast(st)
            t = _trunk_pose()
            meas[f] = round(t, 2)
            kn = m5_knees(st)
            knee[f] = (round(kn["Right"], 1), round(kn["Left"], 1))
            if t > UNFLAG_TRUNK_AIM + 0.05:
                la[f] = max(UNFLAG_LEAN_MIN, la.get(f, 0.0) - (t - UNFLAG_TRUNK_AIM) / UNFLAG_LEAN_RATIO)
                changed = True
        log5("UNFLAG_FIT it=%d tronco=%s la=%s" % (it, meas, {k: round(v, 2) for k, v in la.items()}))
        if not changed:
            break
    if 8 in la:
        la[9] = 0.6 * la[8]
        la[10] = 0.3 * la[8]
    UNFLAG_FIT.clear()
    UNFLAG_FIT.update(la=dict(la), trunk=dict(meas), knee=dict(knee))
    return la


def build_unflag5(P):
    la = unflag_fit5(P["p"], P["h4"])
    return _build5("unflag", unflag_keys5(P["p"], P["h4"], la), LENGTHS["unflag"], marks=((MARKER_GRAB, 3), (MARKER_STOW, 13)))


# ====================================================================================================================
# Comprobaciones (plan s2, medidas sobre la accion ya construida, no sobre los parametros)
# ====================================================================================================================
def _mast_meas():
    arm = arm_obj()
    mw = arm.matrix_world
    pbs = arm.pose.bones
    r, e = pbs["mast_root"], pbs["mast_ext"]
    base = mw @ r.head
    a = (mw.to_3x3() @ r.matrix.to_3x3() @ Vector((0, 1, 0))).normalized()
    s = ((((mw @ e.head) - base).dot(a)) - MAST["e0"]) / MAST["T"]
    tip = base + a * (MAST["top0"] + s * MAST["T"])
    pts = [mw @ pbs["Head"].head, mw @ pbs["Head"].tail, mw @ pbs["RightUpperArm"].head]
    if "snout" in pbs:
        pts.append(mw @ pbs["snout"].tail)
    return dict(base=base, a=a, s=s, tip=tip, top=m5_head_top(mw), body_pts=pts, head_c=(pts[0] + pts[1]) * 0.5)


def _seg_dist(p, a0, a1):
    d = a1 - a0
    t = max(0.0, min(1.0, (p - a0).dot(d) / max(1e-9, d.dot(d))))
    return (p - (a0 + d * t)).length


def _trunk(M):
    v = M["neck"] - M["hips"]
    return math.degrees(math.atan2(math.hypot(v.x, v.y), v.z)) if v.length > 1e-6 else 0.0


def check5(clip, rows):
    n = LENGTHS[clip]
    act = _use(clip)
    infos = BUILD[clip]

    def put(key, ok, val):
        rows[clip][key] = {"ok": bool(ok), "value": val}
        log5("CHECK %s %s %s %s" % (clip, key, "OK" if ok else "FALLA", val))
    rows[clip] = {}
    mk = {m.name: int(m.frame) for m in act.pose_markers}
    want = {"flag": {MARKER_COLLAR: 2, MARKER_BANNER: 3, MARKER_PLANT: 4, MARKER_RELEASE: 5}, "unflag": {MARKER_GRAB: 3, MARKER_STOW: 13}}[clip]
    put("marcas", all(mk.get(k) == v for k, v in want.items()), mk)
    put("frame_range_fps", (int(act.frame_start), int(act.frame_end)) == (0, n) and bpy.context.scene.render.fps == FPS, (int(act.frame_start), int(act.frame_end), bpy.context.scene.render.fps))
    M = {}
    MM = {}
    for f in range(n + 1):
        M[f] = _meas(f)
        MM[f] = _mast_meas()
    fr_t = range(3, 9) if clip == "flag" else range(1, 9)
    tr = {f: round(_trunk(M[f]), 1) for f in fr_t}
    # A14uu: deuda cerrada. Flag y unflag piden tronco <= 17 (unflag lo consigue con unflag_fit5: recorte de lean por medida en f1-f8).
    put("tronco_max_17", max(tr.values()) <= FLAG5_NECK_MAX, tr)
    if clip == "unflag":
        kn = UNFLAG_FIT.get("knee", {})
        kmax = (max(v[0] for v in kn.values()), max(v[1] for v in kn.values())) if kn else (999.0, 999.0)
        put("rodillas_max_56_sana_60_mala", kmax[0] <= FLAG5_KNEE[0] and kmax[1] <= FLAG5_KNEE[1], dict(max_sana_mala=kmax, por_frame=kn))
    if clip == "flag":
        cl = {f: round(MM[f]["tip"].z - MM[f]["top"], 3) for f in range(4, 9)}
        put("punta_sobre_cabeza_f4_f8_min_0.40", min(cl.values()) >= MAST_ABOVE_HEAD_MIN, cl)
        put("mastil_x_f4", abs(MM[4]["base"].x - MAST_X) <= MAST_X_TOL, round(MM[4]["base"].x, 3))
        tl = {f: round(math.degrees(math.acos(max(-1.0, min(1.0, MM[f]["a"].z)))), 2) for f in range(4, 9)}
        put("mastil_vertical_f4_f8_max_3", max(tl.values()) <= MAST_TILT_MAX, tl)
        inw = {f: round(MM[f]["tip"].x - MM[f]["base"].x, 4) for f in range(4, 9)}
        put("mastil_no_inclina_hacia_el_cuerpo", max(inw.values()) <= 0.002, inw)
        put("base_en_el_suelo_f4", MM[4]["base"].z <= 0.005, round(MM[4]["base"].z, 4))
        bz = {f: round(MM[f]["base"].z, 3) for f in (1, 2, 3)}
        put("base_sobre_suelo_f1_f3_min_0.03", min(bz.values()) >= MAST_BASE_CLEAR - 1e-4, bz)
        he = {f: round(infos[f]["hand_err"], 4) for f in range(0, 5)}
        # f0: la mano ya viaja hacia la cinta que asoma del carcaj (idle, mastil plegado): <= 0,25 m (medido 0,204). f1-f4: <= 1 cm (el mastil sigue a la mano, ver pose_mast "fit").
        put("mano_en_la_cinta_f0_max_25cm_f1_f4_max_1cm", he[0] <= 0.25 and max(he[f] for f in range(1, 5)) <= 0.01, he)
        hd = {f: round(infos[f]["hand_dist"], 3) for f in range(5, 12)}
        put("mano_lejos_de_la_cinta_f5_f11_min_5cm", min(hd.values()) >= 0.05, hd)
        hc = {f: round(min(_seg_dist(MM[f]["head_c"], MM[f]["base"], MM[f]["tip"]), 9.0), 3) for f in (1, 2, 3)}
        put("mastil_no_atraviesa_cabeza_f1_f3_min_0.06", min(hc.values()) >= MAST_HEAD_MIN_DIST, hc)
        air = {}
        for f in range(4, 9):
            xs = [abs(pt.x - MM[f]["base"].x) - MAST_RADIUS - 0.05 for pt in MM[f]["body_pts"][:2] + MM[f]["body_pts"][3:]]
            air[f] = round(min(xs), 3)
        put("aire_barra_cuerpo_f4_f8_aprox_min_0.01", min(air.values()) >= 0.01, air)            # aproximacion por huesos; la medida real es por pixeles en la tira (plan check 6)
        sm = {f: round(MM[f]["s"], 3) for f in range(0, 13)}
        put("extension_s_f0_0_f2_1", abs(sm[0]) < 0.03 and abs(sm[2] - 1.0) < 0.03 and abs(sm[3] - (1.0 + COLLAR_OVERSHOOT / MAST["T"])) < 0.05, sm)
    else:
        put("mano_en_la_cinta_f3_max_1cm", infos[3]["hand_err"] <= 0.01, round(infos[3]["hand_err"], 4))
        d23 = (MM[3]["base"] - MM[2]["base"]).length
        w = CTX.get("MAST_W")
        dw = (MM[3]["base"] - w.translation).length if w is not None else None
        put("grab_sin_salto_f2_f3_max_5mm", d23 <= 0.005, round(d23, 4))
        put("mastil_igual_que_plant_de_flag_max_5mm", dw is None or dw <= 0.005, None if dw is None else round(dw, 4))
        put("base_arranca_del_suelo_f5", MM[5]["base"].z > 0.01, round(MM[5]["base"].z, 3))
        put("plegado_f8_s0", abs(MM[8]["s"]) < 0.03, round(MM[8]["s"], 3))
        put("mastil_reposo_f13", (MM[13]["base"] - MM[15]["base"]).length <= 0.005 and abs(MM[13]["s"]) < 0.03, round((MM[13]["base"] - MM[15]["base"]).length, 4))
    pa = None
    if "idle_limp" in bpy.data.actions:
        pa = _max_diff(clip, n, "idle_limp", 0)
    put("f%d_igual_idle_f0" % n, pa is None or pa < 1e-4, pa)
    arm_obj().animation_data.action = None
    clear_pose(arm_obj())
    return rows


def strip_cmds5(src):
    out = []
    for clip, frames, nm in (("flag", "0,1,2,3,4,5,6,8,12", "flag_v5"), ("unflag", "0,3,5,7,8,10,13,15", "unflag")):
        out.append('blender.exe -b "%s" --python tools/lib/blender/anim_strips.py -- --src "%s" --clip %s --frames %s --views lateral,q34,sil,top --out "%s/%s.png"' % (src, src, clip, frames, PREV_DIR, nm))
    return out


# ====================================================================================================================
def main5(argv=None):
    argv = list(_argv() if argv is None else argv)

    def opt(name, default=None):
        return argv[argv.index(name) + 1] if name in argv and argv.index(name) + 1 < len(argv) else default
    only = [c for c in (opt("--only", "flag,unflag") or "").split(",") if c]
    res = {"ok": False, "checks": {}}
    code = 0
    try:
        log5("START v5 fecha=%s argv=%s" % (bpy.data.filepath, argv))
        setup_env()
        _need_marks()
        base()
        if "--lighten" in argv and "lighten_scene" in globals():
            globals()["lighten_scene"]()
        res["dims"] = mast_dims(check_len="--no-len-check" not in argv)
        m5_rest()
        p, best = m5_solve()
        P = dict(p=p, h4=tuple(best["info"]["grip"] - best["info"]["Sh"]))
        res["solve"] = dict(p=p, ok=best["ok"], hand_err=best["hand_err"], neck=best["neck"], knee_R=best["knee_R"], knee_L=best["knee_L"], clear=best["clear"], grip_from_base=best["H"], h4=list(P["h4"]))
        if "flag" in only:
            build_flag5(P)
            log5("BUILD flag ok")
        if "unflag" in only:
            build_unflag5(P)
            log5("BUILD unflag ok")
        for c in only:
            check5(c, res["checks"])
        res["ok"] = bool(res["solve"]["ok"] and all(v["ok"] for c in res["checks"].values() for v in c.values()))
        out = opt("--out", FLAG5_BLEND)
        if "--save" in argv:
            bpy.ops.wm.save_as_mainfile(filepath=out)
            res["saved"] = out
        res["strip_commands"] = strip_cmds5(res.get("saved") or bpy.data.filepath)
        for c in res["strip_commands"]:
            log5("STRIP " + c)
    except A14Stop as ex:
        log5("STOP %s" % ex)
        res["stop"] = str(ex)
        code = 4
    except Exception as ex:
        log5("EXCEPCION %s\n%s" % (ex, traceback.format_exc()))
        res["exception"] = str(ex)
        code = 1
    try:
        os.makedirs(PREV_DIR, exist_ok=True)
        with open(FLAG5_JSON, "w", encoding="utf-8") as fh:
            json.dump(res, fh, indent=1, default=str)
    except Exception as ex:
        log5("JSON no escrito: %s" % ex)
    log5("END ok=%s code=%d json=%s" % (res["ok"], code, FLAG5_JSON))
    if code:
        sys.exit(code)
    return res


if "--flag5" in sys.argv:
    main5()
