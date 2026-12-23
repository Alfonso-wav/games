# tento_v3_A6_limp.py - clips de la cojera de Tento v3 (T-037.A6v3 + v3b). Blender 5.3 sin interfaz. Plan y script: Yumiko Abad (animador).
# NO EJECUTADO ni probado (L-080: el animador no tiene shell). Lo corre Miriam (tech-artist) cuando Bruno entregue el rig v3.
# Plan, cifras y razones: art/plans/T-037.A6v3-cojera.md (seccion 9 = v3b)
# Adaptado de tento_v2_A6_limp.py (Miriam). Cambios de fondo:
#   - medidas v3 (cadera 0,46, pierna 0,17 + 0,19 + pie 0,08), calibradas desde el rig con calibrate_v3()
#   - ciclo 60/40 (apoyo malo 40 %): walk_limp 20 f, walk_limp_slow 30 f
#   - caida de pelvis de diseno (8-12 cm) por claves, nunca por debajo del minimo de la IK
#   - torso inclinado hacia la pata sana, cabeceo seco al recibir, vara como muleta con golpe de punta 1 f antes del pie malo
# v3b (T-054, referencias de Carlos): TODO se activa con parametros de LP (por defecto 0 = comportamiento v3a) y con V3B:
#   hike (pelvis sube en el balanceo de la mala), circ_deg (arco lateral de la ferula), vault (puntillas de la sana f12-f16),
#   shoulder_drop + elbow_bend (vara cargada), hold (retencion en el apoyo malo). build_walk_limp(v3b=False) devuelve la v3a.
# Uso (runner sin interfaz):
#   blender.exe -b <rig_v3>.blend --python <runner>   # el runner hace exec de este fichero y luego:
#   print(check_v3_bones()); print(calibrate_v3())     # PASO 0a: nombres de huesos y medidas reales
#   print(limp_feasibility())                          # PASO 0b (L-033, L-083): hundimiento minimo de cadera por paso bueno
#   build_all(); limp_report / knee_flex_report / limp_v3b_report / limp_check / limp_validation   # medidas y capturas
import bpy, math
import numpy as np
from mathutils import Vector

# TODO(Miriam): cuando existan copias v3 de las librerias, apuntar aqui. Mientras, las v2 sirven con las constantes sobreescritas abajo.
exec(open(r"./art/source/3d/characters/_scripts/tento_v2_A4_06_run.py", encoding="utf-8").read())

# --- huesos -----------------------------------------------------------------------------------------------------
# Las librerias v2 usan estos nombres literales. TODO(Bruno/Miriam): si el rig v3 los llama distinto, lo mas barato es RENOMBRAR
# los huesos del rig a estos nombres (no tocar las librerias). check_v3_bones() lista los que faltan.
V3_BONE_NAMES = ["Hips", "Spine", "Chest", "Neck", "Head",
                 "LeftUpperArm", "LeftLowerArm", "LeftHand", "RightUpperArm", "RightLowerArm", "RightHand",
                 "LeftUpperLeg", "LeftLowerLeg", "LeftFoot", "LeftToes", "RightUpperLeg", "RightLowerLeg", "RightFoot", "RightToes",
                 "stick", "quiver", "flag_1", "flag_2", "flag_3", "snout"]       # TODO: confirmar secundarios del v3 (carcaj/tubo, balizas, hocico)
V3_BONES = {n: n for n in V3_BONE_NAMES}                                          # v2 -> v3; hoy identidad (TODO)
BODY_OBJ = "tento_body"                                                           # TODO: nombre de la malla v3 (limp_report)


def check_v3_bones():
    arm = arm_obj()
    return [v for v in V3_BONES.values() if v not in arm.pose.bones]


# --- medidas v3 -------------------------------------------------------------------------------------------------
# Fuente: brief A8c de Carla + Bruno. Cadera (hueso Hips) 0,46; articulacion de la cadera 0,44 = tobillo 0,08 + pierna 0,36 (pierna recta).
# TODO(Miriam): calibrate_v3() lee del rig lo que pueda; HEEL/BALL salen de medir el pie (0,20 x 0,12 m) y se confirman con la malla.
# v3c (T-037.A6v3c): rig v31b (T-037.A9b) en reposo neutro y simetrico, pierna (muslo + cana) ~0,457 m. Estos valores son SOLO el punto de partida:
# calibrate_v3() los pisa con lo medido en el rig. Reparto muslo/cana supuesto con la proporcion 0,17:0,19 de v3a; HIPS_Z = tobillo + pierna + ~2 cm.
# LEG_EXPECT es lo que debe medir el rig: si no, calibrate_v3()["blocking"] no esta vacio y NO se ejecuta nada (se devuelve a Bruno).
LEG_EXPECT, LEG_TOL = 0.457, 0.02
V3 = dict(HIPS_Z=0.56, L_THIGH=0.216, L_SHIN=0.241, ANK_H=0.08, HEEL=0.085, BALL=0.115, FOOT_X=0.17,
          TIP_AHEAD=0.30, STICK_X=-0.33, GRIP_REL=(-0.05, -0.15, -0.20))
TH_CONTACT_BAD, TH_DRAG, TH_HS_G, TH_TO_G = 16.0, 30.0, -12.0, 14.0    # igual que v2: pie malo cae de punta, arrastra a 30, pie bueno talon -12 / despegue 45
HIPS_X_LEAN = 0.0


def apply_v3(**over):
    """Sobreescribe las constantes de las librerias v2 con las del v3 (las funciones las leen como globales)."""
    global HIPS_Z, L_THIGH, L_SHIN, LEG, ANK_H, HEEL, BALL, HEEL_P, BALL_P, FOOT_X, TIP_AHEAD, STICK_X, GRIP_REL
    c = dict(V3); c.update(over)
    HIPS_Z, L_THIGH, L_SHIN, ANK_H, HEEL, BALL = c["HIPS_Z"], c["L_THIGH"], c["L_SHIN"], c["ANK_H"], c["HEEL"], c["BALL"]
    LEG = L_THIGH + L_SHIN
    HEEL_P, BALL_P = HEEL, BALL
    FOOT_X, TIP_AHEAD, STICK_X, GRIP_REL = c["FOOT_X"], c["TIP_AHEAD"], c["STICK_X"], c["GRIP_REL"]
    return dict(LEG=round(LEG, 3), ANK_H=ANK_H, HIPS_Z=HIPS_Z, hip_joint_z_if_straight=round(ANK_H + LEG, 3))


apply_v3()


def calibrate_v3():
    """Lee del rig v3 las longitudes reales y avisa si se alejan de las supuestas (muslo 0,17, cana 0,19, tobillo 0,08)."""
    global L_UP, L_LO, STICK_GRIP
    arm = arm_obj(); clear_pose(arm); bpy.context.view_layer.update()
    pb = arm.pose.bones
    hip, knee, ank = pb["LeftUpperLeg"].head.copy(), pb["LeftLowerLeg"].head.copy(), pb["LeftFoot"].head.copy()
    rep = apply_v3(L_THIGH=(knee - hip).length, L_SHIN=(ank - knee).length, ANK_H=ank.z, HIPS_Z=pb["Hips"].head.z, FOOT_X=abs(ank.x))
    L_UP = (pb["LeftLowerArm"].head - pb["LeftUpperArm"].head).length      # TODO: el brazo v3 es corto (<= 0,30 visible); se lee del rig
    L_LO = (pb["LeftHand"].head - pb["LeftLowerArm"].head).length
    S = pb["RightUpperArm"].head.copy()
    tip0 = Vector((STICK_X, -0.09, 0.0))
    STICK_GRIP = min(0.95, max(0.50, (S + Vector(GRIP_REL) - tip0).length))   # distancia punta -> agarre
    rep.update(hip_joint_z=round(hip.z, 3), foot_x=round(FOOT_X, 3), L_UP=round(L_UP, 3), L_LO=round(L_LO, 3), STICK_GRIP=round(STICK_GRIP, 3))
    # v3b: la cadera izquierda debe estar a ~FOOT_X del eje, porque el hike (pelvis +-5/8 grados) sube la cadera FOOT_X * sin(angulo)
    rep["hip_half_width"] = round(abs(hip.x), 3)
    warn, block = [], []
    hipR, kneeR, ankR = pb["RightUpperLeg"].head.copy(), pb["RightLowerLeg"].head.copy(), pb["RightFoot"].head.copy()
    legL, legR = (knee - hip).length + (ank - knee).length, (kneeR - hipR).length + (ankR - kneeR).length

    def _flex(h, k, a):
        c = (h - k).normalized().dot((a - k).normalized())
        return 180.0 - math.degrees(math.acos(max(-1.0, min(1.0, c))))
    rep.update(leg_L=round(legL, 3), leg_R=round(legR, 3), leg_asym_cm=round(abs(legL - legR) * 100, 2),
               rest_knee_flex_L=round(_flex(hip, knee, ank), 1), rest_knee_flex_R=round(_flex(hipR, kneeR, ankR), 1),
               hip_x_asym_cm=round(abs(hip.x + hipR.x) * 100, 2), foot_z_asym_cm=round(abs(ank.z - ankR.z) * 100, 2))
    # v3c: BLOQUEANTES. El rig de A9b tiene que estar en reposo neutro y simetrico. Si algo sale aqui, no se construye ningun clip.
    if abs(legL - legR) > 0.01:
        block.append("piernas desiguales (%.3f / %.3f m): rig no simetrico" % (legL, legR))
    if max(rep["rest_knee_flex_L"], rep["rest_knee_flex_R"]) > 4.0:
        block.append("rodilla doblada en reposo (%.1f / %.1f grados): rig no neutro" % (rep["rest_knee_flex_L"], rep["rest_knee_flex_R"]))
    if abs(LEG - LEG_EXPECT) > LEG_TOL:
        block.append("pierna %.3f m: se esperaban %.3f (A9b); rehacer v3c_pick() antes de fiarse de FIT" % (LEG, LEG_EXPECT))
    if abs(hip.z - (ANK_H + LEG)) > 0.02:
        block.append("la cadera no esta a tobillo+pierna (rig no recto en reposo)")
    if abs(hip.x + hipR.x) > 0.01 or abs(ank.z - ankR.z) > 0.01:
        block.append("caderas o tobillos no simetricos (x o z)")
    rep["blocking"] = block
    if abs(hip.x) < 0.10:
        warn.append("cadera a <0,10 m del eje: el hike sube menos de lo previsto (8 grados = %.1f cm); subir hike en V3B" % (100 * abs(hip.x) * math.sin(math.radians(8.0))))
    rep["warnings"] = warn
    return rep


# --- utilidades -------------------------------------------------------------------------------------------------
def _cyc(keys, t, N):
    """Hermite ciclico sobre claves (f, v) o (f, v, pendiente). Pendiente por defecto = Catmull-Rom. t y claves en frames de un ciclo de N."""
    ks = sorted(keys, key=lambda k: k[0]); n = len(ks)
    t = t % N
    if t < ks[0][0]:
        t += N
    i = 0
    for j in range(n):
        if ks[j][0] <= t:
            i = j
    f0, v0 = ks[i][0], ks[i][1]
    nxt = ks[(i + 1) % n]
    f1 = nxt[0] + (N if i == n - 1 else 0); v1 = nxt[1]

    def tan(k):
        if len(ks[k]) > 2 and ks[k][2] is not None:
            return ks[k][2]
        fp = ks[k - 1][0] - (N if k == 0 else 0)
        fn = ks[(k + 1) % n][0] + (N if k == n - 1 else 0)
        return (ks[(k + 1) % n][1] - ks[k - 1][1]) / (fn - fp)
    h = f1 - f0; s = (t - f0) / h
    m0, m1 = tan(i), tan((i + 1) % n)
    h00, h10, h01, h11 = 2 * s**3 - 3 * s**2 + 1, s**3 - 2 * s**2 + s, -2 * s**3 + 3 * s**2, s**3 - s**2
    return h00 * v0 + h10 * h * m0 + h01 * v1 + h11 * h * m1


def _h01(u):
    return u * u * (3 - 2 * u)


# Claves del ciclo de 20 f (se reescalan a N con tn = t * 20 / N). Cifras y razones en el plan, seccion 3.
DZ_SHAPE = [(0, .10), (2, .12), (4, .21), (5, .37), (6, .63), (7, 1.0), (8, .89), (10, .42), (12, .06), (14, 0.0), (17, .02), (19, .07)]  # 0 = pelvis alta (sobre la pata sana), 1 = minimo (recibe el pie sano)
LEAN_KEYS = [(0, -8.0), (3, -10.0), (6, -11.5), (8, -9.0), (11, -6.0), (14, -5.0), (17, -6.0)]   # inclinacion ABSOLUTA del tronco en y (- = hacia la derecha, la sana)
PITCH_KEYS = [(0, 0.0), (4, 0.5), (6.5, 4.0), (7.5, -1.5), (9, 0.0), (14, 0.5), (18, 0.0)]       # cabeceo extra del tronco (+ = adelante): cae sobre la pata mala y rebota al recibir
NOD_KEYS = [(0, 0.0), (1, 3.5), (3, 0.5), (6, 1.5), (7.5, 9.0), (9.5, 3.0), (12, 0.0), (16, 0.0)]  # cabeceo de cuello+cabeza (+ = baja la barbilla); pico seco en la recepcion f7,5
NOD_KEYS_B = [(0, 0.0), (1, 3.5), (3, 0.5), (6, 1.5), (7.5, 9.0), (8.7, 8.2), (10.7, 2.5), (12.5, 0.0), (16, 0.0)]   # v3b: la cabezada se retiene ~1,2 f en el pico


def dz_keys(hold):
    """v3b (rec. 5): retiene el minimo de la pelvis `hold` frames (escala de 20 f) y estira el resto de la subida. hold=0 devuelve DZ_SHAPE."""
    ks = [k for k in DZ_SHAPE if k[0] <= 7]
    if hold > 0:
        ks.append((7 + hold, 1.0))
    for f, v in DZ_SHAPE:
        if 7 < f <= 14:
            ks.append((7 + hold + (f - 7) * (7 - hold) / 7.0, v))
    ks += [k for k in DZ_SHAPE if k[0] > 14]
    return ks


# --- v3b: helpers de las 5 recomendaciones (cada uno vale 0 si su parametro de LP es 0) -----------------------------------
def _swing_u(t, P):
    """Fraccion del balanceo de la pierna mala (0 en drag_start tL, 1 en el contacto N), o None si esta en apoyo."""
    return None if t < P.tL else (t - P.tL) / float(P.N - P.tL)


def _hike_env(t, P):
    """Rec. 1: envolvente de la elevacion de pelvis (hip hiking): sin^2 sobre el balanceo de la mala, pico a mitad (f14)."""
    u = _swing_u(t, P)
    return 0.0 if u is None else math.sin(math.pi * u) ** 2


def _circ_env(t, P):
    """Rec. 2: envolvente del arco lateral de la ferula: sale en u~0.30-0.60, vuelve en u~0.80-0.98 (v3d: el arco maximo cae con el pie bajo la cadera)."""
    u = _swing_u(t, P)
    return 0.0 if u is None else sstep((u - 0.30) / 0.30) * (1.0 - sstep((u - 0.80) / 0.18))


def _circ_x(t, P):
    return P.circ_x * _circ_env(t, P)


def _clear(t, P):
    """Altura extra del pie malo en el balanceo (m), de la tabla que rellena solve_clear(). Sin tabla = 0."""
    if P.clear_tab is None:
        return 0.0
    i = int(t) % P.N; fr = t - int(t)
    return P.clear_tab[i] * (1.0 - fr) + P.clear_tab[(i + 1) % P.N] * fr


def _vault_pitch(t, P):
    """Rec. 3: puntillas de la pata sana (grados de bola). Rampa f10-12, meseta f12-16, rampa f16-18 (en escala de 20 f)."""
    if P.vault <= 0.0:
        return 0.0
    tn = (t * 20.0 / P.N) % 20.0
    if tn < 10.0 or tn >= 18.0:
        return 0.0
    return P.vault * sstep((tn - 10.0) / 2.0) * (1.0 - sstep((tn - 16.0) / 2.0))


def _vault_rise(t, P):
    """Lo que sube el tobillo sano por las puntillas (m). La cadera sube igual para mantener la pierna sana recta (vaulting)."""
    hr = FOOT_X * math.sin(math.radians(P.hike * _hike_env(t, P))) if P.hike > 0.0 else 0.0   # v3d: el hike pivota en la cadera sana
    v = _vault_pitch(t, P)
    if v <= 0.0:
        return hr
    th0 = good_foot(t, P)[1]
    return hr + ankle_pitch_offsets(th0 + v)[1] - ankle_pitch_offsets(th0)[1]


def _design_drop(P, f):
    """Caida de diseno de la pelvis en el frame entero f (m), ya con la subida del vaulting restada. La usa solve_clear()."""
    d0 = P.drop_min + (P.drop_max - P.drop_min) * _cyc(P.dz_keys, f * 20.0 / P.N, 20)
    return d0 - _vault_rise(float(f), P)   # v3e G4: sin el corte a 0,006


class LP:
    """Parametros de un ciclo cojo v3. sg/sb = paso bueno/malo (m); tg = f de step_good; tL = f de drag_start (= fin del apoyo malo);
    b0 = adelanto de la cadera en f0 (m); swing = f de balanceo del pie bueno; drop_min/drop_max = caida de pelvis de diseno (m, positivos).
    v3b (todo 0 = v3a): hike = grados de pelvis que suben en el balanceo de la mala; circ_deg = abduccion de la ferula (arco lateral);
    vault = grados de bola (puntillas) de la sana; shoulder_drop = grados de hombro caido hacia la vara mientras carga; elbow_bend = m que sube
    el agarre al cargar (codo mas flexionado); hold = frames de retencion del minimo de pelvis (escala de 20 f); clear_max = altura maxima extra del
    pie malo en el aire; swing_ratio = largo de pierna max. al levantar el pie (0,98 = rodilla ~22 grados); pelvis_lo/hi = rango aceptado del recorrido."""
    def __init__(self, N=20, sg=0.52, sb=0.30, tg=7, tL=8, b0=0.04, swing=8, lift=0.07, stick_lift=0.14,
                 drop_min=0.010, drop_max=0.105, tip_ahead=None, press=0.03,
                 hike=0.0, circ_deg=0.0, vault=0.0, shoulder_drop=0.0, elbow_bend=0.0, hold=0.0,
                 clear_max=0.045, swing_ratio=0.99, sw_pow=1.0, swing_knee_max=25.0, pelvis_lo=0.085, pelvis_hi=0.13):
        self.N, self.sg, self.sb, self.tg, self.tL, self.b0 = N, sg, sb, tg, tL, b0
        self.D = sg + sb
        self.sf = self.D / N
        self.swing = swing
        self.tRl = tg + N - swing                           # f en que el pie bueno despega
        self.lift, self.stick_lift = lift, stick_lift
        self.drop_min, self.drop_max = drop_min, drop_max
        self.tip_ahead = TIP_AHEAD if tip_ahead is None else tip_ahead
        self.press = press
        self.stick_lead = max(1, int(round(N / 20.0)))      # la punta de la vara golpea 1 f (2 en el lento) antes que el pie malo
        self.hike, self.circ_deg, self.vault = hike, circ_deg, vault
        self.shoulder_drop, self.elbow_bend, self.hold = shoulder_drop, elbow_bend, hold
        self.clear_max, self.swing_ratio, self.swing_knee_max = clear_max, swing_ratio, swing_knee_max
        self.pelvis_lo, self.pelvis_hi = pelvis_lo, pelvis_hi
        self.sw_pow = sw_pow
        self.circ_x = 0.98 * LEG * math.sin(math.radians(circ_deg))   # v3c: 0,98 * pierna (LEG medido en el rig, ~0,457) = cadera-tobillo con la rodilla casi recta; 26 grados = 0,196 m
        self.dz_keys = dz_keys(hold)
        self.nod_keys = NOD_KEYS_B if hold > 0 else NOD_KEYS
        self.clear_tab = None                               # lo rellena solve_clear()

TH_DRAG_SLOW, TH_RAMP_SLOW = 38.0, 26.0   # A14yy: arrastre del clip lento (N>20); el rapido usa TH_DRAG


def bad_foot(t, P):
    """(pivote en el mundo, cabeceo) del pie malo. Cae de punta en f0, plano hasta tL-1,5, rueda a la punta y ARRASTRA hasta N."""
    N, tL = P.N, P.tL
    K = N / 20.0
    TD = TH_DRAG if N <= 20 else TH_DRAG_SLOW
    TR = TD if N <= 20 else TH_RAMP_SLOW     # A14yy: el lento rueda a TR antes de tL y sube a TD en 3K
    if t < tL:
        if t < 2.0 * K:
            th = TH_CONTACT_BAD * (1 - sstep(t / (2.0 * K)))
        elif t < tL - 1.5 * K:
            th = 0.0
        else:
            th = TR * sstep((t - (tL - 1.5 * K)) / (1.5 * K)) ** 2.2   # A14yy: rampa con potencia 2.2: la flexion de la mala en f=tL-1 no salta
        p = 0.0
    else:
        u = (t - tL) / (N - tL)
        p = P.D * _h01(u ** P.sw_pow)
        th = TD + (TH_CONTACT_BAD - TD) * sstep((u - 0.7) / 0.3)
        th = TR + (th - TR) * sstep((t - tL) / (3.0 * K))
    return p, th


def good_foot(t, P):
    N, tg, tRl = P.N, P.tg, P.tRl
    K = N / 20.0
    tt = t if t >= tg else t + N
    shift = 0.0 if t >= tg else P.D
    zl = 0.0
    if tt <= tRl:
        a = tt - tg
        th = TH_HS_G * (1 - sstep(a / (1.5 * K))) if a < 1.5 * K else 0.0
        if tt > tRl - 2.0 * K:
            th = TH_TO_G * sstep((tt - (tRl - 2.0 * K)) / (2.0 * K))
        p = P.sg
    else:
        u = (tt - tRl) / (tg + N - tRl)
        m0, m1 = 0.0, 0.25 * P.D
        h00, h10, h01, h11 = 2 * u**3 - 3 * u**2 + 1, u**3 - 2 * u**2 + u, -2 * u**3 + 3 * u**2, u**3 - u**2
        p = h00 * P.sg + h10 * m0 + h01 * (P.sg + P.D) + h11 * m1
        th = TH_TO_G + (TH_HS_G - TH_TO_G) * sstep(min(1.0, u * 1.3))
        zl = P.lift * math.sin(math.pi * u) ** 1.2
    return p - shift, th, zl


def stick_tip(t, P):
    """(avance en el mundo, altura) de la punta. Clavada desde N-lead (golpe) hasta tL, luego viaja y cae con velocidad (u**1.4: llegada seca)."""
    ta, tb = P.tL, P.N - P.stick_lead
    if t < ta:
        return P.tip_ahead, 0.0
    if t >= tb:
        return P.tip_ahead + P.D, 0.0
    u = (t - ta) / (tb - ta)
    return P.tip_ahead + P.D * _h01(u), P.stick_lift * math.sin(math.pi * u ** 1.4) ** 1.2


def _stick_load(t, P):
    """1 = la vara carga peso (clavada); 0 = en el aire. Sirve para hundir el agarre al cargar."""
    tb = P.N - P.stick_lead
    if t < P.tL - 1.0 or t >= tb:
        return 1.0
    if t < P.tL + 1.0:
        return 1.0 - sstep((t - (P.tL - 1.0)) / 2.0)
    if t < tb - 1.0:
        return 0.0
    return sstep((t - (tb - 1.0)) / 1.0)


def limp_state(t, P):
    """Pose en el instante t (sin el hundimiento de cadera): devuelve d (rotaciones), off (offsets), legs, feet."""
    N = P.N
    tn = t * 20.0 / N
    w = 2 * math.pi * t / N
    sway = math.cos(2 * math.pi * (t - P.tL / 2.0) / N)         # +1 a mitad del apoyo malo (izq., +X), -1 a mitad del apoyo sano
    # v3b rec. 1: hip hiking. Roll negativo = lado izquierdo (la mala) arriba. Extra de P.hike grados en el balanceo de la mala.
    roll = -3.5 - 2.5 * sway - P.hike * _hike_env(t, P)         # pelvis en y: -6 (apoyo malo, el lado sano cae) .. -1 (apoyo sano) .. -1-hike (balanceo de la mala)
    # v3b rec. 4: hombro caido hacia la vara mientras carga (se suma a la inclinacion absoluta; Spine+Chest la absorben, la pelvis no).
    lean = _cyc(LEAN_KEYS, tn, 20) - P.shoulder_drop * _stick_load(t, P)   # tronco absoluto: -5 .. -11,5 hacia la derecha (la sana y la vara), -hombro caido
    delta = lean - roll                                         # lo que aportan Spine + Chest (el tronco no sigue a la pelvis: contrapeso del hike)
    pit = _cyc(PITCH_KEYS, tn, 20)
    nod = _cyc(P.nod_keys, tn, 20)
    d = {}
    d["Hips"] = E(("x", 2.0), ("y", roll), ("z", 4.0 * math.cos(w)))
    d["Spine"] = E(("x", 2.5 + 0.4 * pit), ("y", 0.4 * delta), ("z", -2.0 * math.cos(w)))
    d["Chest"] = E(("x", 3.5 + 0.6 * pit), ("y", 0.6 * delta), ("z", -3.0 * math.cos(w)))
    # TODO(Miriam): signo del cabeceo. Por A4_03 (+x en Hips/Spine = inclinar adelante) se asume +x = barbilla abajo. Verificar con 1 frame (f7).
    d["Neck"] = E(("x", -4.0 + 0.4 * nod), ("y", -0.15 * lean))
    d["Head"] = E(("x", -3.0 + 0.6 * nod), ("y", -0.25 * lean))
    # brazo izquierdo libre. TODO: el v3 lleva las palas por delante del pecho (brazo <= 0,30 m); arm_down viene del v2 (colgando). Amplitud reducida; retocar con el primer frame.
    swing = 4.0 + 8.0 * math.cos(2 * math.pi * (t - P.tg) / N)
    a = arm_down(1, swing=swing, elbow=14.0 - 6.0 * math.cos(2 * math.pi * (t - P.tg - 1.5) / N), out=-2.0)
    d["LeftUpperArm"], d["LeftLowerArm"] = a["upper"], a["lower"]
    d["LeftHand"] = E(("x", 5 * math.cos(2 * math.pi * (t - 3) / N)))
    off = {"Hips": (0.03 * sway - 0.01, 0.0, 0.0)}              # la cadera va a la pierna mala durante su apoyo; 1 cm de sesgo hacia la sana
    legs, feet = {}, {}
    p, th = bad_foot(t, P)                                      # pierna mala (izq.)
    bx = P.b0 + P.sf * t
    fo, z = ankle_pitch_offsets(th)
    # v3b rec. 2: circunduccion. El pie sale hacia fuera (arco en planta) y sube lo que la pierna casi recta permite (solve_clear); raspa al principio y al final.
    legs["Left"] = (Vector((FOOT_X + _circ_x(t, P), -(p + fo - bx), z + _clear(t, P))), th)
    d["LeftToes"] = E(("x", -max(0.0, th)))
    feet["Left"] = (p, th)
    p, th, zl = good_foot(t, P)                                 # pierna buena (der.)
    thv = th + _vault_pitch(t, P)                               # v3b rec. 3: puntillas en el apoyo medio (la bola queda fija; sube el tobillo)
    fo, z = ankle_pitch_offsets(thv)
    legs["Right"] = (Vector((-FOOT_X, -(p + fo - bx), z + zl)), thv)
    d["RightToes"] = E(("x", -max(0.0, thv)))
    feet["Right"] = (p, th)
    return d, off, legs, feet


def need_drop(arm, d, off, legs, target=0.992, hi=0.25, rise=0.0):
    """Hundimiento minimo de cadera (m) para que ninguna pierna pida mas de `target` de su largo. rise = subida posterior de la cadera (vaulting):
    se evalua ya con la cadera subida, asi que el hundimiento devuelto es el de diseno ANTES de restar la subida."""
    def r(dz):
        o = dict(off); o["Hips"] = (off["Hips"][0], 0.0, -dz + rise)
        return thigh_ratio(arm, d, o, legs)
    if r(0.0) <= target:
        return 0.0
    if r(hi) > target:
        return hi
    lo_, hi_ = 0.0, hi
    for _ in range(9):
        mid = 0.5 * (lo_ + hi_)
        if r(mid) > target:
            lo_ = mid
        else:
            hi_ = mid
    return hi_


def solve_clear(P, ratio=None):
    """v3b rec. 2: altura del pie malo en el balanceo = la maxima que deja la pierna a `ratio` de su largo (rodilla casi recta), limitada a P.clear_max
    y por la envolvente _circ_env. Forma cerrada, sin biseccion: con la cadera en su caida de diseno, z = Hip.z - sqrt(R^2 - dx^2 - dy^2) - tobillo.z.
    Rellena P.clear_tab (N valores) y la devuelve. La pierna sube con la cadera del hike: por eso el hike y el arco no flexionan la rodilla."""
    arm = arm_obj(); clear_pose(arm)
    ratio = P.swing_ratio if ratio is None else ratio
    P.clear_tab = [0.0] * P.N
    tab = []
    for f in range(P.N):
        t = float(f)
        env = _circ_env(t, P)
        if env <= 0.0 or P.clear_max <= 0.0:
            tab.append(0.0); continue
        d, off, legs, _ = limp_state(t, P)
        o = dict(off); o["Hips"] = (off["Hips"][0], 0.0, -_design_drop(P, f))
        pose_deltas(arm, d, o, None, None)
        Hh = arm.pose.bones["LeftUpperLeg"].head
        a = Vector(legs["Left"][0])
        rad = (ratio * LEG) ** 2 - (a.x - Hh.x) ** 2 - (a.y - Hh.y) ** 2
        zc = 0.0 if rad <= 0.0 else max(0.0, (Hh.z - math.sqrt(rad)) - a.z)
        tab.append(min(P.clear_max, zc) * env)
    P.clear_tab = tab
    clear_pose(arm)
    return [round(x, 3) for x in tab]


def limp_need(P, target=0.992, step=1.0):
    if P.clear_tab is None and (P.circ_x > 0.0 or P.hike > 0.0):
        solve_clear(P)
    arm = arm_obj(); clear_pose(arm)
    out = []
    for t in np.arange(0, P.N, step):
        d, off, legs, _ = limp_state(float(t), P)
        out.append((float(t), need_drop(arm, d, off, legs, target, rise=_vault_rise(float(t), P))))
    return out


def limp_feasibility(N=20, sgs=(0.52, 0.50, 0.48, 0.44), ratio=0.577, tg=7, tL=8, swing=8, b0s=(-0.02, 0.02, 0.04, 0.06, 0.09, 0.12), target=0.992, carla_max=0.12, extra=None):
    """PASO 0 (L-033, L-083): por cada paso bueno sg (malo = sg*ratio), el menor b0 por hundimiento maximo de cadera con la IK real.
    fits_carla = el hundimiento necesario cabe en los 8-12 cm que pide Carla (<= carla_max). Si el 0,52 no cabe, usar el siguiente.
    extra = parametros v3b de LP (p. ej. V3B['walk_limp']) para ver su efecto; por defecto geometria desnuda (v3a)."""
    extra = extra or {}
    res = []
    for sg in sgs:
        best = None
        for b0 in b0s:
            P = LP(N=N, sg=sg, sb=sg * ratio, tg=tg, tL=tL, b0=b0, swing=swing, **extra)
            nd = limp_need(P, target)
            mx = max(v for _, v in nd)
            if best is None or mx < best[1]:
                best = (b0, mx, nd)
        P = LP(N=N, sg=sg, sb=sg * ratio, swing=swing)
        res.append(dict(sg=sg, sb=round(sg * ratio, 3), b0=best[0], max_drop=round(best[1], 3), fits_carla=bool(best[1] <= carla_max), D=round(P.D, 3),
                        author_mps=round(P.D / (N / 30.0), 3), drops=[round(v, 3) for _, v in best[2]]))
    return res


def _drops_for(P, base=0.006, target=0.992, step=1.0):
    """Hundimiento de cadera por frame entero = max(diseno, minimo de la IK suavizado + base, minimo + 0,004) (sin la subida del vaulting).
    Devuelve (drops, need, design, rise): la caida final de cada frame es drops - rise."""
    nd = [v for _, v in limp_need(P, target, step)]
    n = len(nd)
    need = np.array(nd)
    sm = np.array([0.2 * need[i - 1] + 0.6 * need[i] + 0.2 * need[(i + 1) % n] for i in range(n)])
    design = np.array([P.drop_min + (P.drop_max - P.drop_min) * _cyc(P.dz_keys, f * 20.0 / P.N, 20) for f in range(n)])
    rise = np.array([_vault_rise(float(f), P) for f in range(n)])
    return np.maximum(np.maximum(design, np.where(sm > 1e-4, sm + base, -1.0)), np.where(need > 0.0, need + 0.004, -1.0)), need, design, rise   # v3e G5


def _grip_for(P, t, arm):
    """Agarre G y direccion u (punta -> agarre). La punta la dicta stick_tip; al cargar peso el agarre cae `press` (muleta) y, en v3b,
    sube `elbow_bend` (codo mas flexionado, rec. 4; el hombro caido ya lo mueve S)."""
    S = arm.pose.bones["RightUpperArm"].head.copy()
    bx = P.b0 + P.sf * t
    tp, tz = stick_tip(t, P)
    tip = Vector((STICK_X, -(tp - bx), tz))
    ld = _stick_load(t, P)
    Gd = S + Vector(GRIP_REL) - Vector((0.0, 0.0, P.press * ld - P.elbow_bend * ld))
    u = (Gd - tip).normalized()
    G = tip + u * STICK_GRIP
    return G, u, tip


def build_limp(name, P, base=0.006):
    arm = arm_obj()
    if arm.animation_data is None:
        arm.animation_data_create()
    drops, need, design, rise = _drops_for(P, base)
    final = drops - rise                                        # v3b: la cadera sube con las puntillas de la sana
    old = bpy.data.actions.get(name)
    if old:
        old.use_fake_user = False; arm.animation_data.action = None; bpy.data.actions.remove(old)
    act = bpy.data.actions.new(name); act.use_fake_user = True
    arm.animation_data.action = act
    clear_pose(arm)
    rng = max(1e-3, float(final.max() - final.min()))
    for f in range(P.N + 1):
        t = float(f % P.N)
        d, off, legs, feet = limp_state(t, P)
        dz = float(final[int(t)])
        off["Hips"] = (off["Hips"][0], 0.0, -dz)

        def bob(dt):                                            # secundarios con retraso sobre el rebote de cadera
            return (final[int(round(t - dt)) % P.N] - final.mean()) / rng
        d["quiver"] = E(("x", -6.0 * bob(2.5)), ("y", 2.0 * math.sin(2 * math.pi * (t - 2.5) / P.N)))
        for k, ph in (("flag_1", 3.0), ("flag_2", 3.5), ("flag_3", 4.0)):
            d[k] = E(("x", -8.0 * bob(ph)), ("y", 3.0 * math.sin(2 * math.pi * (t - ph) / P.N)))
        d["snout"] = E(("x", 1.5 * bob(3.0)))
        pose_deltas(arm, d, off, None, None)
        G, u, tip = _grip_for(P, t, arm)
        grip = dict(G=G, u=u, yaw=100.0, pole=(-0.15, 1.0, -0.15))       # TODO: pole/yaw del codo v3 (brazo corto); ajustar con el primer frame
        pose_with_grip(d, off, legs, grip, keyframe=f)
    act.use_frame_range = True; act.frame_start = 0; act.frame_end = P.N
    try:
        act.use_cyclic = True
    except Exception:
        pass
    for m in list(act.pose_markers):
        act.pose_markers.remove(m)
    # step_bad / step_good / drag_start son los de la spec V.3. stick_plant es NUEVA (golpe de la vara): pedirla a game-designer/tech-artist antes de exportar.
    for mn, mf in (("step_bad", 0), ("step_good", P.tg), ("drag_start", P.tL), ("stick_plant", P.N - P.stick_lead)):
        mk = act.pose_markers.new(mn); mk.frame = mf
    add_cycles(name)
    arm.animation_data.action = None; clear_pose(arm)
    bpy.context.scene["limp_" + name] = {"N": P.N, "S": P.D / 2.0, "sg": P.sg, "sb": P.sb, "tg": P.tg, "tL": P.tL, "tRl": P.tRl, "b0": P.b0,
                                        "max_drop": float(final.max()), "need_max": float(need.max()),
                                        "drops": [round(float(x), 4) for x in final], "rise": [round(float(x), 4) for x in rise],
                                        "hike": P.hike, "circ_deg": P.circ_deg, "vault": P.vault, "shoulder_drop": P.shoulder_drop, "hold": P.hold,
                                        "clear_tab": [round(float(x), 4) for x in (P.clear_tab or [])]}
    return {"name": name, "N": P.N, "max_drop": round(float(final.max()), 3), "min_drop": round(float(final.min()), 3),
            "pelvis_range": round(float(final.max() - final.min()), 3), "ik_need_max": round(float(need.max()), 3),
            "ik_beats_design": bool(need.max() > P.drop_max + 0.004),
            "vault_rise_max": round(float(rise.max()), 3), "clear_max_used": round(float(max(P.clear_tab or [0.0])), 3)}


# Parametros elegidos con la cuenta a mano del plan (seccion 2). TODO(Miriam): confirmar con limp_feasibility() y, si el 0,52 pide > 0,12 m, usar FALLBACK.
FIT = {"walk_limp": dict(N=20, sg=0.52, sb=0.30, tg=7, tL=8, b0=0.04, swing=8, drop_min=0.010, drop_max=0.105),
       "walk_limp_slow": dict(N=30, sg=0.40, sb=0.22, tg=10, tL=12, b0=0.05, swing=12, drop_min=0.010, drop_max=0.075)}
FALLBACK = {"walk_limp": dict(sg=0.48, sb=0.28, b0=0.04, drop_max=0.09),
            "walk_limp_slow": dict(sg=0.36, sb=0.21, b0=0.04, drop_max=0.07)}
# v3b (plan, seccion 9). Se aplican encima de FIT. Orden de ajuste si la silueta a 4 m no se lee: 1) circ_deg (+4), 2) hike, 3) vault.
V3B = {"walk_limp": dict(hike=5.0, circ_deg=18.0, vault=8.0, shoulder_drop=4.0, elbow_bend=0.025, press=0.0, hold=1.2,
                         clear_max=0.045, swing_knee_max=25.0, pelvis_lo=0.08, pelvis_hi=0.13),
       "walk_limp_slow": dict(hike=8.0, circ_deg=15.0, vault=10.0, shoulder_drop=5.0, elbow_bend=0.025, press=0.0, hold=1.2,
                              clear_max=0.04, swing_knee_max=25.0, pelvis_lo=0.08, pelvis_hi=0.13)}


def build_walk_limp(fallback=False, v3b=True, **kw):
    p = dict(FIT["walk_limp"]); p.update(FALLBACK["walk_limp"] if fallback else {}); p.update(V3B["walk_limp"] if v3b else {}); p.update(kw)
    return build_limp("walk_limp", LP(**p))


# --- v3c (T-037.A6v3c) -------------------------------------------------------------------------------------------------------
# Rig v31b (A9b): reposo neutro y simetrico, pierna ~0,457 m. PISA los FIT / FALLBACK / V3B de arriba, que eran de v3a/v3b (pierna 0,36 m y rig doblado).
# Cuenta a mano (plan, seccion 10): caida minima = L - sqrt((0,985 L)^2 - (s/2)^2), con s = sg - 0,02. Paso 0,56 -> 9,7 cm; 0,60 -> 11,3 cm (pero 1,42 m/s).
# Velocidad de autor limitada a 1,35 m/s (TimeScale >= 0,93 para los 1,25 m/s de V.3) y, en el lento, a 0,70 m/s. La ferula no se dobla: la caida de diseno
# se queda a <= 2-3 cm de lo que pide la IK (con 10 cm en el rapido, la flexion de la mala en doble apoyo es ~23 grados; con 7,5 cm en el lento serian 42).
FIT["walk_limp"].update(sg=0.54, sb=0.30, b0=0.04, drop_max=0.100, lift=0.045, sw_pow=0.80, drop_min=-0.006)   # v3e G6; v3d (peldano 4a probado con 0.60: sin mejora, revertido) (plan 11.2)
FIT["walk_limp_slow"].update(sg=0.425, sb=0.23, b0=0.05, drop_max=0.062, lift=0.040, sw_pow=0.70, drop_min=-0.006)
FALLBACK["walk_limp"] = dict(sg=0.50, sb=0.29, b0=0.04, drop_max=0.080)
FALLBACK["walk_limp_slow"] = dict(sg=0.40, sb=0.22, b0=0.04, drop_max=0.055)
# Silueta a 4 m (Carlos: primero circ_deg). Arco = 0,98 * 0,457 * sin(circ): 26 grados = 0,196 m, 22 grados = 0,168 m (v3b: 0,108 y 0,090). Vara que sube mas.
V3B["walk_limp"].update(hike=4.0, vault=6.0, circ_deg=20.0, clear_max=0.060, swing_ratio=0.9965, shoulder_drop=5.0, stick_lift=0.20, pelvis_lo=0.08)
V3B["walk_limp_slow"].update(hike=6.0, vault=8.0, circ_deg=18.0, clear_max=0.065, swing_ratio=0.99, shoulder_drop=6.0, stick_lift=0.18, pelvis_lo=0.068)
V3C_SPEED_CAP = {"walk_limp": 1.35, "walk_limp_slow": 0.70}       # m/s de autor
V3C_MIN_DROP = {"walk_limp": 0.070, "walk_limp_slow": 0.045}   # v3e G3 #      # caida minima que se pide a la IK (el lento no llega a 8 cm sin doblar la ferula)


def v3c_pick(clip="walk_limp", sgs=None, apply=True):
    """PASO 0 de v3c: con la pierna medida del rig, elige el MENOR paso bueno que cae lo pedido y no pasa del tope de velocidad. Si ninguno cumple, el mayor
    que respeta velocidad y 0,12 m (compromiso=True: avisar a Yumiko). apply=True escribe sg, sb, b0 y drop_max en FIT[clip]. Llamarla ANTES de build_all()."""
    cfg = FIT[clip]; fast = clip == "walk_limp"
    sgs = sgs or (cfg["sg"],)   # v3e G1: solo el paso ya elegido
    res = limp_feasibility(N=cfg["N"], sgs=sgs, ratio=cfg["sb"] / cfg["sg"], tg=cfg["tg"], tL=cfg["tL"], swing=cfg["swing"], extra=dict(V3B[clip], sw_pow=cfg.get("sw_pow", 1.0), lift=cfg.get("lift", 0.07)))
    legal = [r for r in res if r["fits_carla"] and r["author_mps"] <= V3C_SPEED_CAP[clip]]
    ok = [r for r in legal if r["max_drop"] >= V3C_MIN_DROP[clip]]
    pick, comp = (min(ok, key=lambda r: r["sg"]), False) if ok else ((max(legal, key=lambda r: r["sg"]), True) if legal else (None, True))
    if pick and apply:
        cfg.update(b0=pick["b0"], drop_max=round(min(0.105 if fast else 0.065, pick["max_drop"] + 0.004), 3))
    return dict(pick=pick, compromiso=comp, table=[{k: r[k] for k in ("sg", "sb", "b0", "max_drop", "fits_carla", "author_mps")} for r in res])


def v3c_rung(clip, rung):
    """Escalera si la silueta a 4 m no se lee (orden de Carlos: primero circ_deg). Devuelve kw para build_walk_limp / build_walk_limp_slow:
    0 = V3B; 1 = circ +4; 2 = circ +8; 3 = circ +8 y vara +4 cm; 4 = ademas hike +2. Tras cada peldano, limp_check: el recorrido de Hips <= 0,13."""
    b = V3B[clip]; kw = {}
    if rung >= 1:
        kw["circ_deg"] = b["circ_deg"] + (4.0 if rung == 1 else 8.0)
    if rung >= 3:
        kw["stick_lift"] = b["stick_lift"] + 0.04
    if rung >= 4:
        kw["hike"] = b["hike"] + 2.0
    return kw


def build_walk_limp_slow(fallback=False, v3b=True, **kw):
    p = dict(FIT["walk_limp_slow"]); p.update(FALLBACK["walk_limp_slow"] if fallback else {}); p.update(V3B["walk_limp_slow"] if v3b else {}); p.update(kw)
    return build_limp("walk_limp_slow", LP(**p))


# --- idle_limp ----------------------------------------------------------------------------------------------------
IDLE_N = 108                                                     # spec V.9: 3,6 s


def idle_limp_state(i):
    """Peso >= 70 % en la pata derecha (cadera desplazada 0,065 m hacia ella), pelvis inclinada 8 grados (cadera izq. +0,04 m),
    tronco 8 grados a la derecha, pie izq. de punta por detras con la rodilla casi recta. Tic de la pierna mala f66-75 y f84-89."""
    t = float(i)
    N = IDLE_N
    br = math.sin(2 * math.pi * t / N)                           # respiracion
    br2 = math.sin(2 * math.pi * (t - 5) / N)

    def bump(a, b, h):
        if t < a or t > b:
            return 0.0
        u = (t - a) / (b - a)
        return h * math.sin(math.pi * u) ** 2
    tic = bump(66, 75, 1.0) + bump(84, 89, 0.45)
    d = {}
    d["Hips"] = E(("x", 2.0), ("y", -8.0 + 0.4 * br), ("z", 1.2 * br))
    d["Spine"] = E(("x", 2.5 + 1.0 * br), ("y", 0.5 * br2))
    d["Chest"] = E(("x", 3.5 + 1.8 * br2), ("y", 0.0))
    d["Neck"] = E(("x", -4.0 - 0.8 * br2), ("y", 2.5))
    d["Head"] = E(("x", -3.0 - 0.8 * br2), ("y", 3.0), ("z", 1.5 * math.sin(2 * math.pi * (t - 20) / N)))
    a = arm_down(1, swing=4 + 0.8 * br2, elbow=8, out=-4)       # TODO: brazo izquierdo v3 (pala por delante del pecho)
    d["LeftUpperArm"], d["LeftLowerArm"] = a["upper"], a["lower"]
    d["snout"] = E(("x", 0.9 * math.sin(2 * math.pi * t / N + 0.6)))
    d["quiver"] = E(("x", -1.2 * br2))
    for k, ph in (("flag_1", 3.0), ("flag_2", 3.5), ("flag_3", 4.0)):
        d[k] = E(("x", -1.5 * math.sin(2 * math.pi * (t - ph) / N)), ("y", 1.0 * math.sin(2 * math.pi * (t - ph) / N)))
    thL = 22.0 - 12.0 * tic                                      # talon levantado; el tic lo baja y adelanta un poco el pie
    fo, z = ankle_pitch_offsets(thL)
    legs = {"Left": (Vector((FOOT_X + 0.01, -(-0.12 + fo) - 0.03 * tic, z + 0.025 * tic)), thL),
            "Right": (Vector((-(FOOT_X - 0.03), 0.0, ANK_H)), 0.0)}
    d["LeftToes"] = E(("x", -max(0.0, thL)))
    off = {"Hips": (-0.065, 0.0, 0.0)}
    return d, off, legs


def idle_limp_grip():
    """Vara de apoyo del idle: la punta 0,13 m por fuera del pie derecho y 6 grados hacia fuera (carga algo de peso)."""
    tip = Vector((-(FOOT_X + 0.06 + 0.13), -0.09, 0.0))          # TODO: 0,06 = medio ancho del pie v3
    a = math.radians(6.0)
    u = Vector((-math.sin(a), 0.0, math.cos(a)))
    return dict(G=stick_grip_point(tip, u, STICK_GRIP), u=u, yaw=100.0, pole=(-0.6, 1.0, 0.0))


def build_idle_limp(base=0.004):
    arm = arm_obj()
    if arm.animation_data is None:
        arm.animation_data_create()
    old = bpy.data.actions.get("idle_limp")
    if old:
        old.use_fake_user = False; arm.animation_data.action = None; bpy.data.actions.remove(old)
    act = bpy.data.actions.new("idle_limp"); act.use_fake_user = True
    arm.animation_data.action = act
    clear_pose(arm)
    gs = idle_limp_grip()
    clear_pose(arm)
    drops = []
    for i in range(IDLE_N):
        d, off, legs = idle_limp_state(i)
        drops.append(need_drop(arm, d, off, legs, 0.992))
    dr = np.array(drops)
    dr = np.maximum(np.array([0.25 * dr[i - 1] + 0.5 * dr[i] + 0.25 * dr[(i + 1) % IDLE_N] for i in range(IDLE_N)]) + base, dr + 0.002)
    for f in range(IDLE_N + 1):
        i = f % IDLE_N
        d, off, legs = idle_limp_state(i)
        off["Hips"] = (off["Hips"][0], 0.0, -float(dr[i]) - 0.004 * math.sin(2 * math.pi * i / IDLE_N))
        pose_with_grip(d, off, legs, gs, keyframe=f)
    act.use_frame_range = True; act.frame_start = 0; act.frame_end = IDLE_N
    try:
        act.use_cyclic = True
    except Exception:
        pass
    add_cycles("idle_limp")
    arm.animation_data.action = None; clear_pose(arm)
    return {"name": "idle_limp", "N": IDLE_N, "max_drop": round(float(dr.max()), 3)}


def build_all(fallback=False, v3b=True):
    return [build_walk_limp(fallback=fallback, v3b=v3b), build_walk_limp_slow(fallback=fallback, v3b=v3b), build_idle_limp()]


# --- medidas ------------------------------------------------------------------------------------------------------
def limp_windows(P):
    """Ventanas sin resbalon: pie malo plano (f2 .. tL-2), pie bueno plano (tg+2 .. tRl-1)."""
    return {"Left": (2, P.tL - 2), "Right": (P.tg + 2, P.tRl - 1)}


def limp_report(name, N, sf, windows):
    """Pies bajo el suelo, agarre de la vara, punta, hundimiento de cadera y deslizamiento de los pies durante su apoyo.
    pelvis_range = recorrido de la cadera izquierda (incluye el hike); hips_z_range = recorrido del hueso Hips (centro: caida + puntillas, sin hike)."""
    arm = arm_obj(); act = bpy.data.actions[name]
    arm.animation_data.action = act
    fi = _foot_idx(); body = bpy.data.objects[BODY_OBJ]
    minz, hipz, hipsz, grip_h, tip_z, lean, track = [], [], [], [], [], [], {"Left": [], "Right": []}
    for f in range(N + 1):
        bpy.context.scene.frame_set(f)
        dg = bpy.context.evaluated_depsgraph_get()
        cb = _eval_obj_coords(body, dg)
        for sd in ("Left", "Right"):
            track[sd].append(cb[fi[sd]])
        minz.append(min(cb[fi["Left"]][:, 2].min(), cb[fi["Right"]][:, 2].min()))
        hipz.append(arm.pose.bones["LeftUpperLeg"].head.z)
        hipsz.append(arm.pose.bones["Hips"].head.z)
        tip, head, cap = stick_ends()
        grip_h.append(head.z); tip_z.append(tip.z)
        ax = (cap - tip).normalized(); lean.append(math.degrees(math.atan2(-ax.y, ax.z)))
    slip = {}
    for sd, (f0, f1) in windows.items():
        byk = {}
        for f in range(int(f0), int(f1) + 1):
            q = track[sd][f]; k = int(np.argmin(q[:, 2]))
            if q[k, 2] < 0.004:
                byk.setdefault(k, []).append(q[k, 1] - sf * f)
        slip[sd] = round(max([max(v) - min(v) for v in byk.values() if len(v) > 1] or [0.0]), 4)
    res = dict(min_foot_z=round(float(min(minz)), 4), hip_z_range=(round(float(min(hipz)), 3), round(float(max(hipz)), 3)),
               pelvis_range=round(float(max(hipz) - min(hipz)), 3),
               hips_z_range=round(float(max(hipsz) - min(hipsz)), 3),
               grip_height=(round(float(min(grip_h)), 3), round(float(max(grip_h)), 3)), tip_z=(round(float(min(tip_z)), 3), round(float(max(tip_z)), 3)),
               stick_lean_fwd_deg=(round(min(lean), 1), round(max(lean), 1)), foot_slip_m=slip)
    mx = 0.0
    for fc in fcurves_of(act):
        mx = max(mx, abs(fc.evaluate(0) - fc.evaluate(N)))
    res["loop_max_diff"] = round(mx, 6)
    arm.animation_data.action = None; clear_pose(arm)
    return res


def knee_flex_report(name, N):
    """Flexion de rodilla (grados, 0 = recta) por frame y lado. La pata mala lleva ferula: ver limp_check."""
    arm = arm_obj(); arm.animation_data.action = bpy.data.actions[name]
    out = {"Left": [], "Right": []}
    for f in range(N + 1):
        bpy.context.scene.frame_set(f)
        for sd in out:
            h = arm.pose.bones[sd + "UpperLeg"].head; k = arm.pose.bones[sd + "LowerLeg"].head; a = arm.pose.bones[sd + "Foot"].head
            c = (h - k).normalized().dot((a - k).normalized())
            out[sd].append(round(180.0 - math.degrees(math.acos(max(-1.0, min(1.0, c)))), 1))
    arm.animation_data.action = None; clear_pose(arm)
    return out


def limp_v3b_report(name, P):
    """v3b: mide las 5 recomendaciones sobre el rig posado. Todo en grados salvo lo marcado. Los signos de `tilt` y `shoulder_slope`
    (+ = izquierda arriba / hombro derecho mas bajo) se asumen: si `hike_peak_swing` sale NEGATIVO, el signo de roll esta invertido.
    Devuelve las medidas y `ok` (True = pasa). Umbrales en el plan, seccion 9."""
    N = P.N
    arm = arm_obj(); arm.animation_data.action = bpy.data.actions[name]
    tilt, circ, rz, shs, elb = [], [], [], [], []
    for f in range(N + 1):
        bpy.context.scene.frame_set(f)
        pb = arm.pose.bones
        hl, hr = pb["LeftUpperLeg"].head, pb["RightUpperLeg"].head
        tilt.append(math.degrees(math.atan2(hl.z - hr.z, hl.x - hr.x)))
        al = pb["LeftFoot"].head
        circ.append(math.degrees(math.atan2(abs(al.x - hl.x), max(1e-3, hl.z - al.z))))
        rz.append(pb["RightFoot"].head.z)
        sl, sr = pb["LeftUpperArm"].head, pb["RightUpperArm"].head
        shs.append(math.degrees(math.atan2(sl.z - sr.z, sl.x - sr.x)))
        s, e, h = pb["RightUpperArm"].head, pb["RightLowerArm"].head, pb["RightHand"].head
        c = (s - e).normalized().dot((h - e).normalized())
        elb.append(180.0 - math.degrees(math.acos(max(-1.0, min(1.0, c)))))
    arm.animation_data.action = None; clear_pose(arm)
    tL = int(P.tL)
    swing_f = range(tL, N)                                       # balanceo de la mala
    loaded = shs[0:tL]                                           # vara cargando
    free = shs[tL + 2:N - 2]                                     # vara en el aire
    vk = [f for f in range(N) if _vault_pitch(float(f), P) >= 0.99 * P.vault] if P.vault > 0 else []
    rep = dict(hike_peak_swing=round(max(tilt[f] for f in swing_f), 1), tilt_range=(round(min(tilt), 1), round(max(tilt), 1)),
               circ_peak_deg=round(max(circ[f] for f in swing_f), 1),
               vault_ankle_rise_m=round(max(rz[f] for f in (vk or [0])) - min(rz[0:N]), 3),
               shoulder_drop_delta=round(float(np.mean(loaded) - np.mean(free)), 1) if free else 0.0,
               elbow_flex_loaded=round(float(np.mean(elb[0:tL])), 1), elbow_flex_free=round(float(np.mean(elb[tL + 2:N - 2])), 1) if free else 0.0)
    rep["ok"] = {"hike(>=hike)": rep["hike_peak_swing"] >= P.hike if P.hike > 0 else True,
                 "circunduccion(>=0.8*circ)": rep["circ_peak_deg"] >= 0.8 * P.circ_deg,
                 "puntillas(>=0.01m)": rep["vault_ankle_rise_m"] >= 0.01 if P.vault > 0 else True,
                 "hombro_cae(>=0.8*sd)": rep["shoulder_drop_delta"] >= 0.8 * P.shoulder_drop,
                 "codo_flexionado(>=20)": rep["elbow_flex_loaded"] >= 20.0 if P.elbow_bend > 0 else True}
    return rep


def limp_check(rep, flex, P, rep3b=None):
    """Criterios del plan (seccion 5 y 9) sobre los informes. True = pasa. Los umbrales estan en el plan; cambiarlos alli y aqui a la vez.
    El recorrido de pelvis se mide con el hueso Hips (hips_z_range) si existe; la cadera izquierda (pelvis_range) queda como dato."""
    pr = rep.get("hips_z_range", rep["pelvis_range"])
    K = P.N / 20.0
    trans = {0, 1, int(P.tL), P.N - 2, P.N - 1, P.N}
    tL_ = int(P.tL); t_end = tL_ + int(round(4 * K))
    L_ = flex["Left"]
    a_, b_ = int(round(P.tg + 5 * K)), int(round(P.tRl - 2 * K))
    R_ = flex["Right"]
    out = {"pelvis_%d_%dcm" % (round(P.pelvis_lo * 100), round(P.pelvis_hi * 100)): P.pelvis_lo <= pr <= P.pelvis_hi,
           "ferula_recta_en_apoyo_malo(<=35, f0-1<=45)": max([L_[f] for f in range(0, tL_) if f not in (0, 1)] or [0.0]) <= 35.0 and max(L_[0:2]) <= 45.0,
           "ferula_despegue(<=58)": max(L_[tL_:t_end + 1]) <= 58.0,
           "sana_recta_en_apoyo(<=30)": max(R_[a_:b_ + 1]) <= 30.0,
           "sana_transicion(<=45)": max(list(R_[int(P.tg):a_ + 1]) + list(R_[b_:int(P.tRl) + 1])) <= 45.0,
           "sana_balanceo(<=80)": max(list(R_[int(P.tRl):]) + list(R_[: int(P.tg) + 1])) <= 80.0,
           "sin_resbalon(<=0.02)": max(rep["foot_slip_m"].values()) <= 0.02,
           "pies_sobre_suelo(>=-0.004)": rep["min_foot_z"] >= -0.004,
           "bucle(<1e-4)": rep["loop_max_diff"] < 1e-4,
           "punta_vara_toca_suelo": rep["tip_z"][0] <= 0.005}
    print("LIMP_RAW R", [round(float(x), 2) for x in R_[a_:b_ + 1]], "L", [round(float(x), 2) for x in L_[t_end + 1:P.N]])
    print("LIMP_CHECK hips_z_range", rep.get("hips_z_range"), "pelvis_lo", P.pelvis_lo, "a,b", a_, b_)
    if P.circ_x > 0.0 or P.hike > 0.0:
        out["ferula_recta_en_balanceo(<=30)"] = max(L_[t_end + 1:P.N] or [0.0]) <= 30.0   # v3e G7
    if rep3b:
        out.update(rep3b["ok"])
    return out


# --- tiras y triptico de validacion (Carla, punto 5: 3 fotogramas de la misma fase a camara de juego) ----------------------------
VIEWS["limp_side"] = ((3.0, 0.0, 0.7), (0, 0, 0.7), 45)
VIEWS["limp_q34"] = ((2.2, -2.4, 1.0), (0, 0, 0.7), 45)
VIEWS["limp_g4_back"] = ((0.0, 4.0 * math.cos(math.radians(45)), 4.0 * math.sin(math.radians(45)) + 0.6), (0, 0, 0.65), 50)   # a 4 m, de espaldas y desde arriba, como el juego
VIEWS["limp_g4_34"] = ((2.0, 2.8, 2.5), (0, 0, 0.65), 50)                                                                       # a 4 m, 3/4 trasero izquierdo (ve la pata mala y la vara)
# v3b: planta (cenital puro) a 4 m. El pie sale 0,05 m en Y para que la camara no pierda el eje "arriba". Delante del personaje = abajo en la imagen.
# La camara de juego esta alta: aqui el arco de la ferula (circunduccion) se lee mejor que la caida vertical de la pelvis.
VIEWS["limp_g4_top"] = ((0.0, 0.05, 4.0), (0, 0, 0.3), 50)


def _silhouette_on():
    """Silueta negra sobre fondo blanco: material de anulacion negro (emision), mundo blanco, vista Standard, suelo oculto. Devuelve el estado a restaurar."""
    sc = bpy.context.scene; vl = bpy.context.view_layer
    st = {"override": vl.material_override, "vt": sc.view_settings.view_transform, "hidden": [], "world": None}
    mat = bpy.data.materials.get("limp_sil_black") or bpy.data.materials.new("limp_sil_black")
    mat.use_nodes = True
    nt = mat.node_tree; nt.nodes.clear()
    em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (0.0, 0.0, 0.0, 1.0)
    out = nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(em.outputs[0], out.inputs[0])
    vl.material_override = mat
    sc.view_settings.view_transform = "Standard"
    w = sc.world
    if w is not None:
        w.use_nodes = True
        bg = w.node_tree.nodes.get("Background")
        if bg is not None:
            st["world"] = (bg, tuple(bg.inputs["Color"].default_value), float(bg.inputs["Strength"].default_value))
            bg.inputs["Color"].default_value = (1.0, 1.0, 1.0, 1.0); bg.inputs["Strength"].default_value = 1.0
    for o in bpy.data.objects:
        if any(k in o.name.lower() for k in ("ground", "floor", "suelo")) and not o.hide_render:
            o.hide_render = True; st["hidden"].append(o)
    return st


def _silhouette_off(st):
    sc = bpy.context.scene
    bpy.context.view_layer.material_override = st["override"]
    sc.view_settings.view_transform = st["vt"]
    if st["world"]:
        bg, col, strength = st["world"]
        bg.inputs["Color"].default_value = col; bg.inputs["Strength"].default_value = strength
    for o in st["hidden"]:
        o.hide_render = False


def limp_strip(name, frames, path, size=340, views=("limp_side", "limp_q34"), silhouette=False):
    arm = arm_obj(); arm.animation_data.action = bpy.data.actions[name]
    ensure_world_light(); ground_plane()
    import os
    os.makedirs(PREV + "/_tmp", exist_ok=True)
    st = _silhouette_on() if silhouette else None
    rows = []
    try:
        for v in views:
            row = []
            for f in frames:
                bpy.context.scene.frame_set(int(f))
                pth = "%s/_tmp/limp_%s_%s_%d%s.png" % (PREV, name, v, int(f), "_sil" if silhouette else "")
                _shoot(v, pth, size)
                im = load_img(pth)
                draw_text(im, "f%d" % int(f), 4, 4, scale=3)
                row.append(im)
            rows.append(np.concatenate(row, axis=1))
    finally:
        if st is not None:
            _silhouette_off(st)
    sheet = np.concatenate(rows, axis=0)
    save_img(sheet, path)
    arm.animation_data.action = None; clear_pose(arm)
    return path


def limp_top_trail(name, path, size=600, step=2):
    """v3b rec. 2 y 5: estela cenital del balanceo de la mala. Superpone (minimo de pixeles) las siluetas en planta de los frames de
    drag_start..N-1 cada `step`: el arco lateral de la ferula (circunduccion) se ve como una media luna. Si no se ve, subir circ_deg antes que hike."""
    sc = bpy.context.scene["limp_" + name]
    N, tL = int(sc["N"]), int(sc["tL"])
    arm = arm_obj(); arm.animation_data.action = bpy.data.actions[name]
    ensure_world_light(); ground_plane()
    import os
    os.makedirs(PREV + "/_tmp", exist_ok=True)
    st = _silhouette_on()
    acc = None
    try:
        for f in range(tL, N, step):
            bpy.context.scene.frame_set(int(f))
            pth = "%s/_tmp/limp_%s_trail_%d.png" % (PREV, name, int(f))
            _shoot("limp_g4_top", pth, size)
            im = load_img(pth)
            acc = im.copy() if acc is None else np.minimum(acc, im)
    finally:
        _silhouette_off(st)
    draw_text(acc, "f%d-f%d" % (tL, N - 1), 4, 4, scale=3)
    save_img(acc, path)
    arm.animation_data.action = None; clear_pose(arm)
    return path


def limp_validation(name, path, frames=None, silhouette_path=None, trail_path=None):
    """Triptico para Carla: apoyo malo (f5), aire (stick_plant) y apoyo sano pleno (pelvis alta). walk_limp (N=20): f5, f19, f14. Lento (N=30): f8, f28, f21.
    v3b: filas camara de juego (de espaldas y desde arriba), 3/4 trasero y PLANTA a 4 m (limp_g4_top). Si se pasa silhouette_path, segunda hoja en
    negro sobre blanco (prueba de silueta a 4 m, rec. 5: un revisor sin contexto debe señalar la pata mala); si se pasa trail_path, la estela cenital.
    Devuelve la ruta (str) o, si hay extras, un dict con todas."""
    N = bpy.context.scene["limp_" + name]["N"]
    fr = frames or (round(5 * N / 20), N - max(1, round(N / 20)), round(14 * N / 20))
    views = ("limp_g4_back", "limp_g4_34", "limp_g4_top")
    out = {"color": limp_strip(name, fr, path, size=480, views=views)}
    if silhouette_path:
        out["silhouette"] = limp_strip(name, fr, silhouette_path, size=480, views=("limp_g4_back", "limp_g4_top"), silhouette=True)
    if trail_path:
        out["trail"] = limp_top_trail(name, trail_path)
    return out["color"] if len(out) == 1 else out
