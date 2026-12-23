# tento_lying_pose.py - T-049p: clip `cine_lying` (60 f, bucle, 30 FPS) de Tento: tumbado en el suelo. Blender 5.3 sin interfaz. Yumiko Abad (animador).
# NO EJECUTADO ni probado (L-080: el animador no tiene shell). Lo corre Miriam (tech-artist). Sirve para el rig v2 y el v3/v31 (mismos nombres de hueso, V3_BONES).
# Para que sirve: plano 2 de la apertura (design/narrative/minesweeper3d/T-049-cine.md s2). Hoy se usa `defeat_loop` como sustituto.
#
# --- EJECUCION (Miriam) -------------------------------------------------------------------------------------------------
# Rig v2 (clip nuevo + glb con solo ese clip: malla + esqueleto + `cine_lying`):
#   blender.exe -b "<RIG_V2>.blend" --python "./art/source/3d/characters/_scripts/tento_lying_pose.py" -- --cine-lying --out "./art/source/3d/characters/tento_v2_cine.glb" --save
# Rig v3/v31: igual, con el .blend del v3 y `--v3` (carga tento_v3_A6_limp.py y calibrate_v3() antes de posar; imprime los huesos que falten):
#   blender.exe -b "<RIG_V3>.blend" --python "<este fichero>" -- --cine-lying --v3 --out "./art/source/3d/characters/tento_v31_cine.glb" --save
# Opciones tras `--cine-lying`: `--out <glb>` (por defecto tento_v2_cine.glb junto al .blend), `--save` (guarda el .blend con la accion `cine_lying` ANTES de exportar),
#   `--all` (exporta TODAS las acciones del .blend, modo ACTIONS, en vez de solo `cine_lying`: asi se regenera el glb de prueba con el clip nuevo dentro),
#   `--strips <carpeta>` (3 hojas PNG de contacto para revisar antes de entregar), `--no-export`.
# Un glTF no se puede "anadir a" otro: o `--all` (un solo glb con todos los clips) o el glb nuevo `tento_v2_cine.glb` (un clip) y el tech-artist lo pasa a la
# AnimationLibrary de Godot (mismo esqueleto = mismos nombres de hueso). Blender.exe: la ruta que ya uses en los otros runners (Blender 5.3).
# Desde el MCP (no recomendado, L-077): exec(open(<este fichero>).read()); ly_check_bones(); ly_fit(); build_cine_lying(); print(lying_report())
#
# --- QUE SE VE (decisiones del animador) -------------------------------------------------------------------------------------
# Tendido boca abajo y girado hacia el lado sano (derecho): la pierna de la ferula (izquierda) queda arriba y a la vista. Hocico pegado a la losa.
# Es lastima, no comedia: nada se mueve rapido salvo el tic, y el tic es pequeno (15 grados) y solo una pierna.
#  - respiracion lenta (1 por bucle = 2 s) ENTRECORTADA: la inspiracion sube a tirones (f7, catch en f9, f12, f18), pausa, y la espiracion baja con un temblor (f34-42)
#  - hocico: dos olfateos cortos en la inspiracion a tirones (f8, f11) y otro tarde (f44), como si buscara algo; bigotes caidos con temblor en esos momentos
#  - tic de la pierna izquierda (la de la ferula): sacudida de 2 f hacia arriba en f31, cae despacio en 7 f; replica al 45 % en f47. La pierna gira ENTERA
#    sobre la cadera (arco a distancia constante): la ferula no dobla la rodilla (leccion de A6v3b)
#  - vara caida junto a la mano derecha, abierta, apoyada en la losa, paralela al cuerpo (cuerpo de la vara sin moverse: nadie la sujeta)
#  - cabeza a la deriva 3 grados (a un lado y a otro, 1 vez por bucle), carcaj y banderitas con retraso sobre la respiracion y el tic
#
# --- A CONFIRMAR CON EL PRIMER FOTOGRAMA (no he podido verlo) ---------------------------------------------------------------
# 1) LY_ROLL: tras ly_fit(), `lying_report()['left_foot_above_right']` debe ser True. Si es False, cambiar el signo de LY_ROLL.
# 2) LY_FOOT_L/LY_FOOT_R (cabeceo del pie con las piernas hacia atras): 160-165 = empeine al suelo. Si el pie queda con la planta al suelo, probar 100-130.
# 3) LY_L (brazo izquierdo): signos de swing/out de arm_down con el torso horizontal; si el brazo atraviesa el torso, cambiar el signo de `out`.
# 4) LY_POLE / LY_YAW del brazo derecho (codo hacia fuera y arriba; palma arriba). Reglas del plan A13: yaw 100 es el agarre normal.
# 5) Rodilla de la ferula <= 20 grados en todo el clip (`knee_flex_left_max`); rodilla sana <= 35.
# 6) `snout_gap_cm` en el rango 0-2: si la casco/malla queda mas baja que el hocico, ly_fit() no puede bajar mas la cabeza: subir LY_NECK_X (+8) y repetir.
import bpy, math, sys, os
import numpy as np
from mathutils import Vector

_SD = "./art/source/3d/characters/_scripts/"

# Librerias v2 (pose_state con IK de piernas y vara, S, deltas_of, _new_action, _finish, fcurves_of). Si ya estan cargadas (runner), no se recargan.
# Si antes se cargo el v3 (apply_v3), la cadena v2 pisaria sus constantes: se guardan y se reaplican.
if "pose_state" not in globals() or "_new_action" not in globals():
    _keep = {k: globals()[k] for k in ("L_UP", "L_LO", "STICK_GRIP") if k in globals()}
    _had_v3 = "apply_v3" in globals()
    exec(open(_SD + "tento_v2_A13_04_defeatloop_sniff.py", encoding="utf-8").read())
    if _had_v3:
        apply_v3(); globals().update(_keep)

# --- parametros -------------------------------------------------------------------------------------------------------------
LY_N = 60
LY_FLOOR = -0.003          # punto mas bajo del cuerpo (m); la losa esta en z=0
LY_SNOUT_TOL = 0.012       # el hocico (cola del hueso `snout`) a <= 1,2 cm de la losa en reposo (f0)
LY_PITCH = 84.0            # cadera hacia delante: 90 = tronco horizontal; 84 deja el pecho 1 cm mas alto que la pelvis
LY_ROLL = -22.0            # giro sobre el eje largo: negativo = lado izquierdo (la ferula) arriba. TODO signo (nota 1)
LY_TWIST = -6.0            # la cadera cae un poco de lado respecto al pecho
LY_CHEST_TWIST = 10.0      # el pecho vuelve hacia el otro lado: cuerpo "tirado", no alineado
LY_NECK_X, LY_HEAD_X, LY_HEAD_Z = 6.0, 12.0, 8.0     # LY_HEAD_X lo ajusta ly_fit() (hocico a la losa); LY_HEAD_Z = la cara girada hacia un lado
LY_LIFT = 0.008            # lo que sube el tronco al llenar (m)
LY_Z = 0.0                 # lo fija ly_fit()
LY_L = (-24.0, 4.0, 26.0)       # brazo izquierdo FK: swing, elbow, out. TODO signos (nota 3)
LY_YAW, LY_POLE = 100.0, (-0.5, 0.15, 1.0)    # mano derecha (agarre IK abierto); codo hacia fuera y arriba. TODO (nota 4)
LY_HAND = (-0.07, -0.06)   # mano derecha respecto al hombro en planta (x, y), m; z = LY_HAND_Z
LY_HAND_Z = 0.0361         # palma-centro sobre la losa; v3f: el objetivo es el minimo de la malla RightHand (LY_HAND_MIN/MAX_CM), cierre por medida
LY_CAP = 0.33              # v3f 12.7: tope muneca-hombro de la IK (0,97 x 0,340); sin el, A11_02 acerca la mano al hombro (cap 0,248 del brazo viejo)
LY_STICK_G = 0.60          # distancia punta -> agarre de la vara caida; el resto de la vara sale por delante de la mano (-Y)
LY_STICK_ANG = 8.0         # la vara abre 8 grados hacia fuera
LY_ANK_Z = 0.0801          # v3f 12.7: tobillo sobre la losa; cierre por medida (pies/cana >= +0,5 cm)
LY_R_L, LY_R_R = 0.985, 0.965      # alcance de la pierna / largo: ferula casi recta, pierna sana un pelo mas suelta
LY_AZ_L, LY_AZ_R = 14.0, -10.0     # abertura de las piernas desde +Y (atras), grados; + = hacia la izquierda
LY_FOOT_L, LY_FOOT_R = 165.0, 170.0     # v3g: pie der. 155 -> 170 (flexion plantar): garras y dedos de +(-2,8 / -2,2) a +2,0 cm sobre la losa
LY_QUIVER_TUCK = 20.0     # A10i: el carcaj (hijo de Chest, rigido, 3,7 cm de la espalda al mínimo) sobresalía hasta 35 cm del lomo tumbado; +20 grados en X lo pega (mediana 18,9 -> ~11 cm, mín >= 1 cm). Medido +25: mín 0,1 cm (toca)
LY_WHISK = 25.0           # A11f: cabeceo de whisker_L/R (grados, + = hacia arriba y atras en el tumbado; medido: bigotes -5,1 cm a -4 grados, +0,4 cm a 25, +0,65 a 30; puntas a >= 44 mm de la cabeza). Con 4 de v3g no habia hueso: -4,0
LY_TIC_DEG = 15.0          # elevacion extra de la pierna de la ferula en el tic (grados, sobre la cadera)
LY_KEYS_BREATH = {0: 0.0, 7: 0.50, 9: 0.46, 12: 0.62, 18: 1.0, 22: 1.0, 34: 0.46, 38: 0.50, 42: 0.40, 56: 0.04, 60: 0.0}

# --- v3c (T-037.A6v3c): rig v31b en reposo neutro y simetrico (A9b). PISA los valores de arriba, que eran de un rig doblado. ---------------------------
# Tento es redondo y grueso: boca abajo la cadera queda a ~0,12-0,18 m de la losa y eso es NORMAL (LY_Z alto no es el fallo). Lo que fallo en v3b fue el TOPE
# del cabeceo de la cabeza (30 grados) y una mano que no llegaba. Ahora ly_fit() sube, por este orden: cabeza -> cuello -> cabeceo de todo el cuerpo.
LY_PITCH, LY_NECK_X, LY_HEAD_X = 76.0, -30.0, 110.0        # v3f 12.7 (barrido A10e): hocico 2,2 cm, tronco apoyado; +cabeza SUBE el hocico
LY_HEAD_MAX, LY_NECK_MAX, LY_PITCH_MAX = 115.0, -30.0, 80.0  # topes v3f (con P > 90 la cadera sube)
LY_HAND_REACH = 0.97                                        # fraccion del largo del brazo que se le pide a la IK de la mano
LY_HAND_MIN_CM, LY_HAND_MAX_CM = 1.0, 2.0                     # v3f (Carla): malla de cada mano a 1-2 cm de la losa; la muneca ya no cuenta

# A11f: whisker_L / whisker_R (los crea tento_v31b_extra_merge.py) reciben el mismo cabeceo `st["whisker"]` (= LY_WHISK + temblor) en ejes del armature. Se envuelve
# deltas_of UNA vez (la marca evita envolverlo dos veces si el script se ejecuta de nuevo). Si los huesos no existen, pose_deltas los ignora.
if not getattr(deltas_of, "_ly_whisk", False):
    _ly_deltas_v2 = deltas_of

    def deltas_of(st):
        d = _ly_deltas_v2(st)
        w = st.get("whisker", 0.0)
        d["whisker_L"] = E(("x", w)); d["whisker_R"] = E(("x", w))
        return d
    deltas_of._ly_whisk = True
LY_BELLY = ("Hips", "Spine", "Chest")                            # grupos de vertices (peso >= 0,5) que cuentan como barriga/tronco

LY_REQ = ["Hips", "Spine", "Chest", "Neck", "Head", "LeftUpperArm", "LeftLowerArm", "LeftHand", "RightUpperArm", "RightLowerArm", "RightHand",
          "LeftUpperLeg", "LeftLowerLeg", "LeftFoot", "RightUpperLeg", "RightLowerLeg", "RightFoot", "stick", "snout"]
LY_PROBE_SKIP = ("splint", "ferula", "brace", "claw", "garra", "talon", "hook", "cuff")     # v3d N1: no son piel, no cuentan para apoyar en la losa
LY_OPT = ["whisker", "whisker_L", "whisker_R", "quiver", "flag_1", "flag_2", "flag_3", "LeftShoulder", "LeftToes", "RightToes"]    # si faltan, el clip sale igual sin ellos


def ly_check_bones():
    """Huesos que faltan: (obligatorios, opcionales). Obligatorios vacios = se puede animar. Usa V3_BONES si esta cargado (v3 -> v2: hoy identidad)."""
    pb = arm_obj().pose.bones
    mp = globals().get("V3_BONES", {})
    miss = lambda names: [n for n in names if mp.get(n, n) not in pb]
    return miss(LY_REQ), miss(LY_OPT)


# --- curvas -----------------------------------------------------------------------------------------------------------------
def _ly_sm(u):
    u = max(0.0, min(1.0, u))
    return u * u * (3 - 2 * u)


def _ly_bump(i, c, w):
    return math.exp(-((i - c) / w) ** 2)


def _ly_kv(keys, f):
    """Valor en f (0..LY_N), suavizado entre claves: cada clave frena, asi la inspiracion sube a tirones."""
    ks = sorted(keys)
    for a, b in zip(ks, ks[1:]):
        if f <= b:
            return keys[a] + (keys[b] - keys[a]) * _ly_sm((f - a) / float(b - a))
    return keys[ks[-1]]


def _ly_breath(i):
    return _ly_kv(LY_KEYS_BREATH, i % LY_N)


def _ly_jerk(i, a, up, down):
    """Sacudida: sube en `up` f, cae en `down` f (0 fuera). Periodica: i se toma modulo LY_N."""
    i = i % LY_N
    if i < a or i > a + up + down:
        return 0.0
    if i < a + up:
        return _ly_sm((i - a) / float(up))
    return 1.0 - _ly_sm((i - a - up) / float(down))


def _ly_tic(i):
    return _ly_jerk(i, 31, 2, 7) + 0.45 * _ly_jerk(i, 47, 2, 5)


# --- pose -------------------------------------------------------------------------------------------------------------------
def _ly_heads(st):
    """Posicion (ejes del armature) de cadera izquierda/derecha y hombro derecho con el torso en el estado st."""
    arm = arm_obj()
    pose_deltas(arm, deltas_of(st), {"Hips": tuple(st["off"])}, None, None)
    pb = arm.pose.bones
    return {n: pb[n].head.copy() for n in ("LeftUpperLeg", "RightUpperLeg", "RightUpperArm")}


def _ly_leg(H, ratio, az_deg, tic_deg):
    """Tobillo a ratio*largo de la cadera H, en un arco: el pie descansa en LY_ANK_Z y el tic gira la pierna entera hacia arriba (distancia constante)."""
    r = ratio * (L_THIGH + L_SHIN)
    s = max(-0.95, min(0.95, (LY_ANK_Z - H.z) / r))
    el = math.asin(s) + math.radians(tic_deg)
    az = math.radians(az_deg)
    return H + Vector((r * math.sin(az) * math.cos(el), r * math.cos(az) * math.cos(el), r * math.sin(el)))


def lying_state(i, z=None, head_x=None):
    i = i % LY_N
    z = LY_Z if z is None else z
    hx = LY_HEAD_X if head_x is None else head_x
    b = _ly_breath(i)
    ph = 2 * math.pi * i / LY_N
    tic = _ly_tic(i)
    tic_lag = _ly_tic(i - 2)
    pul = _ly_bump(i, 8, 1.1) + 0.8 * _ly_bump(i, 11, 1.1) + 0.7 * _ly_bump(i, 44, 1.6)       # olfateos: dentro de la inspiracion a tirones y uno tarde
    env = _ly_bump(i, 9.5, 3.0) + 0.8 * _ly_bump(i, 44, 2.5)
    q = -1.0 * _ly_breath(i - 3) + 1.5 * tic_lag
    st = S(off=(0.0, 0.0, z + LY_LIFT * b),
           hips=(LY_PITCH, LY_ROLL + 0.6 * tic, LY_TWIST + 0.8 * math.sin(ph - 0.8)),
           spine=(-2.0 - 1.0 * b, 0.4 * tic, 0.0),
           chest=(-3.0 - 2.0 * b, 0.0, LY_CHEST_TWIST + 0.8 * b),
           neck=(LY_NECK_X + 0.5 * b + 1.0 * pul, 0.0, 0.0),
           head=(hx + 1.5 * b + 1.2 * pul, 0.0, LY_HEAD_Z + 3.0 * math.sin(ph - 1.0)),
           snout=3.5 * pul,
           whisker=LY_WHISK + 2.5 * (1 if i % 2 else -1) * env,
           quiver=(q + LY_QUIVER_TUCK, 0.0),
           flags=tuple((q * m, 0.0) for m in (0.8, -0.65, 0.5)),
           L=dict(swing=LY_L[0] + 0.8 * b, elbow=LY_L[1], out=LY_L[2]),
           idle=False, yaw=LY_YAW, pole=LY_POLE)
    st["cap"] = LY_CAP
    hd = _ly_heads(st)
    Sh = hd["RightUpperArm"]
    G = _ly_hand(Sh)                # la mano no sigue al hombro en z: descansa en la losa
    a = math.radians(LY_STICK_ANG)
    T = G + Vector((-LY_STICK_G * math.sin(a), LY_STICK_G * math.cos(a), 0.02 - G.z))     # punta detras (+Y), a ras de losa; el resto de la vara sale hacia delante
    st["d"] = tuple(G - Sh)
    st["T"] = tuple(T)
    st["legs"] = {"Left": (_ly_leg(hd["LeftUpperLeg"], LY_R_L, LY_AZ_L, LY_TIC_DEG * tic), LY_FOOT_L - 8.0 * tic),
                  "Right": (_ly_leg(hd["RightUpperLeg"], LY_R_R, LY_AZ_R, 0.0), LY_FOOT_R)}
    return st


def build_cine_lying(z=None, head_x=None):
    arm, act = _new_action("cine_lying", LY_N)
    for f in range(LY_N + 1):
        pose_state(lying_state(f % LY_N, z, head_x), keyframe=f)          # f60 = f0 exacto
    act.use_fake_user = True
    _finish(arm, act, LY_N)
    try:
        act.use_cyclic = True
    except Exception:
        pass
    return act.name


# --- ajuste a la losa -------------------------------------------------------------------------------------------------------
def _ly_meshes(gear=False):
    """Mallas del personaje (hijas del armature o con modificador Armature). gear=False deja fuera vara, carcaj y banderitas (no cuentan para el suelo)."""
    arm = arm_obj(); out = []
    for o in bpy.data.objects:
        n = o.name.lower()
        if o.type != "MESH" or o.hide_render or any(k in n for k in ("ground", "a3", "sil")):
            continue
        if not gear and any(k in n for k in ("stick", "quiver", "flag") + LY_PROBE_SKIP):
            continue
        if o.parent == arm or any(m.type == "ARMATURE" and m.object == arm for m in o.modifiers):
            out.append(o.name)
    return out


_LY_MASKS = {}


def _ly_mask(names):
    """v3f: vertices de BODY_OBJ con peso >= 0,5 en alguno de esos grupos (cacheado)."""
    key = (BODY_OBJ,) + tuple(names)
    if key not in _LY_MASKS:
        o = bpy.data.objects[BODY_OBJ]; idx = {vg.index for vg in o.vertex_groups if vg.name in names}
        m = np.zeros(len(o.data.vertices), bool)
        for v in o.data.vertices:
            w = [ge.weight for ge in v.groups if ge.group in idx]
            if w and max(w) >= 0.5:
                m[v.index] = True
        _LY_MASKS[key] = m
    return _LY_MASKS[key]


def _ly_zs():
    """z de mundo de todos los vertices evaluados de BODY_OBJ."""
    dg = bpy.context.evaluated_depsgraph_get(); o = bpy.data.objects[BODY_OBJ].evaluated_get(dg); me = o.to_mesh()
    co = np.empty(len(me.vertices) * 3, dtype=np.float32); me.vertices.foreach_get("co", co); M = np.array(o.matrix_world)
    z = co.reshape(-1, 3) @ M[2, :3] + M[2, 3]; o.to_mesh_clear()
    return z


def _ly_gmin(names):
    """z minima (m) de los vertices de esos grupos."""
    z = _ly_zs(); m = _ly_mask(names)
    return float(z[m].min()) if m.any() else None


def _ly_minz():
    """v3f: z minima de la barriga (Hips/Spine/Chest), no de la piel entera (que incluia pies y manos)."""
    return _ly_gmin(LY_BELLY)


def _ly_probe(frames, z, hx):
    """(z minima del cuerpo en esos frames, z de la punta del hocico en el primero)."""
    arm = arm_obj(); mz, sz = 1e9, None
    for k, f in enumerate(frames):
        pose_state(lying_state(f, z, hx))
        mz = min(mz, _ly_minz())
        if k == 0:
            sz = (arm.matrix_world @ arm.pose.bones["snout"].tail).z
    return mz, sz


def ly_fit(frames=(0, 18, 36), iters=7):
    """1) z de la cadera constante: el punto mas bajo en `frames` queda en LY_FLOOR. 2) cabeceo de la cabeza (LY_HEAD_X, biseccion 0..30): el menor que deja
    el hocico a <= LY_SNOUT_TOL de la losa en f0. Devuelve LY_Z, LY_HEAD_X y el hueco del hocico (m). Con la z constante, la respiracion sube el tronco de verdad."""
    global LY_Z, LY_HEAD_X
    arm = arm_obj()
    if arm.animation_data:
        arm.animation_data.action = None
    clear_pose(arm)

    def zfit(hx, z):
        for _ in range(2):
            mz, sz = _ly_probe(frames, z, hx)
            z += LY_FLOOR - mz
        mz, sz = _ly_probe(frames, z, hx)
        return z, sz - LY_FLOOR
    z = LY_Z
    z, gap = zfit(LY_HEAD_X, z)
    if gap > LY_SNOUT_TOL:
        lo, hi = LY_HEAD_X, 30.0
        for _ in range(iters):
            mid = 0.5 * (lo + hi)
            zm, gm = zfit(mid, z)
            if gm > LY_SNOUT_TOL:
                lo = mid
            else:
                hi = mid; z, gap = zm, gm
        LY_HEAD_X = hi
        z, gap = zfit(LY_HEAD_X, z)
    LY_Z = z
    clear_pose(arm)
    return dict(LY_Z=round(LY_Z, 4), LY_HEAD_X=round(LY_HEAD_X, 2), snout_gap_cm=round(gap * 100, 2))


# --- medidas ----------------------------------------------------------------------------------------------------------------
def _ly_hand(Sh):
    """v3c: agarre de la mano derecha. Palma en la losa (LY_HAND_Z) si el brazo llega; si no, lo mas bajo que deja LY_HAND_REACH del largo del brazo
    (antes la IK se quedaba corta y la mano acababa a 31 cm). El hueco que quede lo avisa ly_fit() en hand_wrist_z_cm / hand_ok."""
    reach = LY_HAND_REACH * (L_UP + L_LO)
    dz = math.sqrt(max(0.0, reach * reach - LY_HAND[0] ** 2 - LY_HAND[1] ** 2))
    return Vector((Sh.x + LY_HAND[0], Sh.y + LY_HAND[1], max(LY_HAND_Z, Sh.z - dz)))


def _ly_minz_by():
    """z minima (cm) de cada malla del personaje con la pose actual: dice QUE toca la losa (cuerpo, aletas de pelo, cabeza...)."""
    dg = bpy.context.evaluated_depsgraph_get(); out = {}
    for n in _ly_meshes(gear=True):
        o = bpy.data.objects[n].evaluated_get(dg); me = o.to_mesh()
        if len(me.vertices):
            co = np.empty(len(me.vertices) * 3, dtype=np.float32); me.vertices.foreach_get("co", co)
            M = np.array(o.matrix_world)
            out[n] = round(float((co.reshape(-1, 3) @ M[2, :3] + M[2, 3]).min()) * 100, 1)
        o.to_mesh_clear()
    return out


def ly_fit(frames=(0,), iters=0):
    """v3f (12.7): postura fija (LY_PITCH/LY_NECK_X/LY_HEAD_X); solo ajusta LY_Z para que la barriga quede en LY_FLOOR (3 pasadas). Devuelve los parametros,
    el hueco del hocico y los minimos por grupo en f0."""
    global LY_Z
    arm = arm_obj()
    if arm.animation_data:
        arm.animation_data.action = None
    clear_pose(arm)

    def zfit(z, fr):
        for _ in range(3):
            mz, sz = _ly_probe(fr, z, LY_HEAD_X)
            z += LY_FLOOR - mz
        mz, sz = _ly_probe(fr, z, LY_HEAD_X)
        return z, sz - LY_FLOOR
    z, gap = zfit(LY_Z, (0,))
    if tuple(frames) != (0,):
        z, gap = zfit(z, tuple(frames))
    LY_Z = z
    pose_state(lying_state(0))
    wrist = arm.pose.bones["RightHand"].head.z
    by = _ly_minz_by()
    mins = ly_group_mins()
    clear_pose(arm)
    return dict(LY_Z=round(LY_Z, 4), LY_HEAD_X=round(LY_HEAD_X, 2), LY_NECK_X=round(LY_NECK_X, 2), LY_PITCH=round(LY_PITCH, 2), snout_gap_cm=round(gap * 100, 2),
                steps=[], hand_wrist_z_cm=round(wrist * 100, 1), group_min_cm=mins,
                hand_ok=bool(all(LY_HAND_MIN_CM <= mins[g] <= LY_HAND_MAX_CM for g in ("RightHand", "LeftHand"))),
                lowest_by_mesh_cm=by, gear_min_cm={n: v for n, v in by.items() if any(k in n.lower() for k in LY_PROBE_SKIP)})


LY_GROUPS = ("Hips", "Spine", "Chest", "RightHand", "LeftHand", "RightFoot", "RightLowerLeg", "LeftFoot")


def ly_group_mins():
    """z minima (cm sobre la losa, z=0) por grupo con la pose actual: barriga (Hips/Spine/Chest), manos, pies y cana."""
    z = _ly_zs(); out = {"belly": round(float(z[_ly_mask(LY_BELLY)].min()) * 100, 2)}
    for g in LY_GROUPS[3:]:
        m = _ly_mask((g,))
        out[g] = round(float(z[m].min()) * 100, 2) if m.any() else None
    return out


LY_VIS_MIN_CM = -1.0        # v3g: ninguna malla visible (dedos y garras incluidos; sin vara, carcaj ni banderitas) por debajo de esto


def ly_visible_mins():
    """v3g: z minima (cm) de cada malla visible del personaje, sin el atrezo (vara, carcaj, banderitas), con la pose actual."""
    return {n: v for n, v in _ly_minz_by().items() if not any(k in n.lower() for k in ("stick", "quiver", "flag"))}


def lying_report(step=2):
    arm = arm_obj(); act = bpy.data.actions["cine_lying"]
    arm.animation_data.action = act
    minz, gap, ankL, kneeL, kneeR, fabove, handz = [], [], [], [], [], [], []
    gm = {}; vm = {}

    def knee(side):
        pb = arm.pose.bones
        h, k, a = pb[side + "UpperLeg"].head, pb[side + "LowerLeg"].head, pb[side + "Foot"].head
        c = (h - k).normalized().dot((a - k).normalized())
        return 180.0 - math.degrees(math.acos(max(-1.0, min(1.0, c))))
    for f in list(range(0, LY_N + 1, step)) + [LY_N]:
        bpy.context.scene.frame_set(f)
        pb = arm.pose.bones
        minz.append(_ly_minz())
        gap.append((arm.matrix_world @ pb["snout"].tail).z - LY_FLOOR)
        ankL.append(pb["LeftFoot"].head.z)
        fabove.append(pb["LeftFoot"].head.z - pb["RightFoot"].head.z)
        kneeL.append(knee("Left")); kneeR.append(knee("Right"))
        handz.append(pb["RightHand"].head.z)
        for k, v in ly_group_mins().items():
            gm.setdefault(k, []).append(v)
        for k, v in ly_visible_mins().items():
            vm.setdefault(k, []).append(v)
    mx = 0.0
    for fc in fcurves_of(act):
        mx = max(mx, abs(fc.evaluate(0) - fc.evaluate(LY_N)))
    res = dict(min_body_z_cm=round(min(minz) * 100, 2), snout_gap_cm=(round(min(gap) * 100, 2), round(max(gap) * 100, 2)),
               ankle_L_lift_cm=round((max(ankL) - ankL[0]) * 100, 1), left_foot_above_right=bool(np.mean(fabove) > 0.0),
               knee_flex_left_max=round(max(kneeL), 1), knee_flex_right_max=round(max(kneeR), 1),
               hand_R_z_cm=(round(min(handz) * 100, 1), round(max(handz) * 100, 1)), loop_max_diff=round(mx, 6))
    res["group_min_cm_f0"] = {k: v[0] for k, v in gm.items()}
    res["group_min_cm_range"] = {k: (min(v), max(v)) for k, v in gm.items()}
    res["mesh_min_cm_range"] = {k: (min(v), max(v)) for k, v in vm.items()}
    res["ok"] = {"malla_visible(>=-1cm)": min(min(v) for v in vm.values()) >= LY_VIS_MIN_CM, "hocico_a_la_losa(<=3cm)": min(gap) * 100 <= 3.0, "barriga(>=-0.5cm)": min(gm["belly"]) >= -0.5,
                 "manos_1_2cm_f0": all(LY_HAND_MIN_CM <= gm[h][0] <= LY_HAND_MAX_CM for h in ("RightHand", "LeftHand")),
                 "pies_cana(>=0.5cm)": all(min(gm[g]) >= 0.5 for g in ("RightFoot", "RightLowerLeg", "LeftFoot")), "ferula_recta(<=20)": max(kneeL) <= 20.0,
                 "bucle(<1e-4)": mx < 1e-4, "tic_visible(>=3cm)": res["ankle_L_lift_cm"] >= 3.0, "ferula_arriba": res["left_foot_above_right"]}
    arm.animation_data.action = None; clear_pose(arm)
    return res


def lying_strips(folder, frames=(0, 9, 18, 31, 33, 38, 47, 56), size=420):
    """Tres vistas (lado, 3/4, a ras de losa como el plano 2) x los frames clave. Devuelve las rutas."""
    arm = arm_obj(); arm.animation_data.action = bpy.data.actions["cine_lying"]
    ensure_world_light(); ground_plane()
    cam = ensure_cam("LYcam"); setup_render(size, size)
    os.makedirs(folder, exist_ok=True)
    views = {"side": ((2.0, 0.0, 0.3), (0, 0, 0.08), 45), "q34": ((1.2, -1.3, 0.55), (0, 0, 0.06), 45), "low": ((0.5, -1.5, 0.12), (0, 0, 0.08), 40)}
    out = []
    for vn, (loc, tgt, lens) in views.items():
        row = []
        for f in frames:
            bpy.context.scene.frame_set(f)
            aim(cam, loc, tgt, lens)
            p = render_to("%s/_lying_%s_%d.png" % (folder, vn, f), cam)
            im = load_img(p); draw_text(im, "f%d" % f, 4, 4, scale=3); row.append(im)
        sheet = np.concatenate(row, axis=1)
        pth = "%s/cine_lying_%s.png" % (folder, vn); save_img(sheet, pth); out.append(pth)
    arm.animation_data.action = None; clear_pose(arm)
    return out


# --- exportacion glb --------------------------------------------------------------------------------------------------------
def export_cine(path, only_clip=True):
    """glb con malla + esqueleto + clips. only_clip=True: solo `cine_lying` (pista NLA con su nombre). False: todas las acciones (modo ACTIONS).
    Si se usa only_clip, cambia las pistas NLA del Blender en memoria: NO guardar el .blend despues."""
    arm = arm_obj(); act = bpy.data.actions["cine_lying"]
    bpy.context.scene.render.fps = 30
    if only_clip:
        ad = arm.animation_data
        ad.action = None
        for t in list(ad.nla_tracks):
            ad.nla_tracks.remove(t)
        tr = ad.nla_tracks.new(); tr.name = "cine_lying"
        stp = tr.strips.new("cine_lying", 0, act)
        try:
            if getattr(stp, "action_slot", None) is None and len(act.slots):
                stp.action_slot = act.slots[0]
        except Exception:
            pass
    for o in bpy.context.view_layer.objects:
        o.select_set(False)
    for o in [arm] + [bpy.data.objects[n] for n in _ly_meshes(gear=True)]:
        o.select_set(True)
    bpy.context.view_layer.objects.active = arm
    os.makedirs(os.path.dirname(path), exist_ok=True)
    kw = dict(filepath=path, export_format="GLB", use_selection=True, export_apply=False, export_animations=True,
              export_animation_mode="NLA_TRACKS" if only_clip else "ACTIONS", export_yup=True, export_force_sampling=True,
              export_optimize_animation_size=False)
    try:
        bpy.ops.export_scene.gltf(**kw)
    except TypeError:                                          # nombres de opcion distintos en esta version: lo minimo
        bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_selection=True, export_animations=True)
    return dict(path=path, bytes=os.path.getsize(path) if os.path.exists(path) else 0, only_clip=only_clip)


# --- ejecucion desde la linea de comandos -----------------------------------------------------------------------------------
def _ly_main():
    a = sys.argv
    if "--" not in a or "--cine-lying" not in a[a.index("--"):]:
        return
    if "--real" in a:                                          # lo ejecuta export_tento_v31.py (--real --cine-lying): el hace el ajuste; evita la pasada previa con el rig sin adaptar
        return
    args = a[a.index("--") + 1:]
    opt = lambda k, d=None: args[args.index(k) + 1] if k in args and args.index(k) + 1 < len(args) else d
    bpy.context.scene.render.fps = 30
    if "--v3" in args:
        exec(open(_SD + "tento_v3_A6_limp.py", encoding="utf-8").read(), globals())
        print("LYING calibrate_v3:", calibrate_v3())
    req, optn = ly_check_bones()
    print("LYING huesos que faltan: obligatorios=%s opcionales=%s" % (req, optn))
    if req:
        print("LYING ABORTA: faltan huesos obligatorios (renombrar en el rig a los de V3_BONES)")
        return
    print("LYING fit:", ly_fit())
    print("LYING build:", build_cine_lying())
    rep = lying_report()
    print("LYING report:", rep)
    if opt("--strips"):
        print("LYING strips:", lying_strips(opt("--strips")))
    if "--save" in args:
        bpy.ops.wm.save_mainfile()
        print("LYING guardado:", bpy.data.filepath)
    if "--no-export" not in args:
        out = opt("--out", os.path.join(os.path.dirname(bpy.data.filepath or "C:/"), "tento_v2_cine.glb"))
        print("LYING export:", export_cine(out, only_clip="--all" not in args))


_ly_main()
