# tento_v2_A4_03_walk.py - clip `walk` de Tento v2 (T-021.A4). Blender 5.3. Yumiko Abad (animador).
#   exec(open(r"./art/source/3d/characters/_scripts/tento_v2_A4_03_walk.py", encoding="utf-8").read())
#   feasibility([(20, 0.40), (18, 0.36), (20, 0.36)])   # hundimiento de cadera necesario y extension maxima de pierna por variante
#   build_walk(N=18, S=0.36)                            # crea la accion `walk` (claves f0..fN, fN = f0), bucle
#   walk_report()                                       # deslizamiento de pie, punta de vara, anchura, altura de cadera
# Modelo: el cuerpo avanza s_f = S / (N/2) m por frame (en el sitio, los pies retroceden); cada pie pasa por talon (theta<0),
# plano, bola (theta>0) y balanceo (Hermite con velocidad de mundo 0 al despegar y casi 0 al apoyar). El pivote de apoyo
# esta fijo en el mundo: sin patinaje por construccion. La altura de cadera sale de la geometria (pierna <= EXT_MAX de su largo).
# Convenciones: delante = -Y, izquierda = +X. Todo en ejes del armature (ver A3_02).
import bpy, math
import numpy as np
from mathutils import Vector, Matrix

exec(open(r"./art/source/3d/characters/_scripts/tento_v2_A4_02_grip.py", encoding="utf-8").read())

LEG = L_THIGH + L_SHIN            # 0,235 m
HEEL, BALL, ANK_H = 0.075, 0.10, 0.065   # talon y bola respecto al tobillo (medidas del pie del cuerpo), altura del tobillo
TH_HS, TH_TO = -12.0, 50.0        # cabeceo del pie al apoyar (puntera arriba) y al despegar (grados, + = puntera abajo)


def sstep(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


# Ajustes de fase 2 (C2, C3): roll = balanceo de pera (grados), hip_dx = desplazamiento lateral de cadera (m),
# out = separacion del brazo izquierdo (grados, ver arm_down), bias = sesgo del balanceo (+ = adelante), adv = adelanto del pico (frames),
# amp = amplitud del balanceo izquierdo (grados)
# Valores finales de fase 2 (C2: casco 0,02-0,03 m p-p con la pera rodando +-6 grados en la cadera; C3: pala izquierda visible >=9 f).
# Los de fase 1 eran: hip_dx=0.02, out=-3.5, bias=0, adv=0, amp=25, cs=0.5, cc=0.4, cn=-0.6, ch=-0.5, sway_ph=0.03
WALK_TUNE = dict(roll=6.0, hip_dx=0.012, out=-1.5, bias=-12.0, adv=-1.0, amp=20.0, cs=0.6, cc=0.4, cn=0.23, ch=0.23, sway_ph=0.03)
# sway_ph=0.03: pico lateral del casco en f5 (A=0,035, dobladillo 2,8 cm, casco 0,0235 m p-p). Con sway_ph=-0.1667 el pico cae en `down` (f1,5)
# como pidio Carla, pero A sube a 0,05 y el dobladillo a 3,25 cm en f14 (>3 cm): decision pendiente de Carla.
# cs, cc, cn, ch: contrarrotacion de balanceo (fraccion de `roll`, signo - = contra la cadera) en spine, chest, neck y head


class WP:
    """Parametros del ciclo."""
    def __init__(self, N=18, S=0.36, ps=0.56, F=0.17, lift=0.05, drop_min=0.012):
        self.N, self.S, self.ps, self.F, self.lift, self.drop_min = N, S, ps, F, lift, drop_min
        self.H = N / 2.0
        self.sf = S / self.H                 # m por frame
        self.t_low = 1.5 * N / 20.0          # cadera mas baja un poco despues del contacto
        self.A = 0.04                        # hundimiento extra de cadera (se ajusta en feasibility/auto)
        self.phi_flat, self.phi_hr = 0.10, 0.34


def ankle_pitch_offsets(th):
    """(avance, altura) del tobillo respecto al pivote: talon si th<0, bola si th>0 (plano: ambos coinciden con th=0)."""
    r = math.radians(th)
    if th <= 0:
        return HEEL * math.cos(r) + ANK_H * math.sin(r), ANK_H * math.cos(r) - HEEL * math.sin(r)
    return -BALL * math.cos(r) + ANK_H * math.sin(r) + HEEL + BALL, BALL * math.sin(r) + ANK_H * math.cos(r)


def foot_pose(phi, P):
    """(avance relativo a la cadera, altura del tobillo, cabeceo) del pie con fase phi en [0,1). phi=0: contacto de talon."""
    N, ps = P.N, P.ps
    fa, za = ankle_pitch_offsets(TH_HS)
    c0 = P.F - fa                                         # avance del talon plantado (relativo a la cadera en phi=0)
    def theta(ph):
        if ph < P.phi_flat:
            return TH_HS * (1 - sstep(ph / P.phi_flat))
        if ph < P.phi_hr:
            return 0.0
        if ph < ps:
            u = (ph - P.phi_hr) / (ps - P.phi_hr)
            return TH_TO * u * u                          # el talon sube despacio y rueda rapido sobre la bola
        return None
    if phi < ps:
        th = theta(phi)
        fo, z = ankle_pitch_offsets(th)
        return c0 + fo - P.sf * N * phi, z, th
    # balanceo
    th0 = TH_TO
    f0, z0 = ankle_pitch_offsets(th0)
    p0 = c0 + f0 - P.sf * N * ps
    Tsw = N * (1 - ps)
    u = (phi - ps) / (1 - ps)
    m0 = -P.sf * Tsw * 1.0
    m1 = -P.sf * Tsw * 0.45
    h00, h10, h01, h11 = 2 * u**3 - 3 * u**2 + 1, u**3 - 2 * u**2 + u, -2 * u**3 + 3 * u**2, u**3 - u**2
    f = h00 * p0 + h10 * m0 + h01 * P.F + h11 * m1
    z1 = ankle_pitch_offsets(TH_HS)[1]
    z = z0 + (z1 - z0) * sstep(u) + P.lift * math.sin(math.pi * u) ** 1.2
    th = th0 + (TH_HS - th0) * sstep(min(1.0, u * 1.35))
    return f, z, th


def hips_bounce(t, P):
    g = 0.5 * (1 + math.cos(2 * math.pi * (t - P.t_low) / P.H))
    return -(P.drop_min + P.A * g)


def frame_state(t, P, grip_anchor):
    """Estado de la pose en el instante t (puede ser fraccionario para los retrasos): devuelve (deltas, offsets, legs, grip, aux)."""
    N, H = P.N, P.H
    w = 2 * math.pi * t / N
    # --- torso -------------------------------------------------------------------------------------------------
    sway = math.sin(2 * math.pi * (t / N - WALK_TUNE["sway_ph"]))   # + = hacia la izquierda; pico en t = N*(0,25 + sway_ph)
    hips_yaw = -5.0 * math.cos(w)                           # la cadera gira con la pierna adelantada
    chest_yaw = -1.25 * hips_yaw                            # hombros a la contra
    roll = WALK_TUNE["roll"] * sway                         # balanceo de pera
    bob = math.cos(2 * math.pi * (t - P.t_low) / H)         # +1 en el punto mas bajo
    lean = 2.5
    d = {}
    d["Hips"] = E(("x", 1.0), ("y", roll), ("z", hips_yaw))
    d["Spine"] = E(("x", 0.8), ("y", -WALK_TUNE["cs"] * roll), ("z", 0.35 * (chest_yaw - hips_yaw)))
    d["Chest"] = E(("x", 0.7), ("y", -WALK_TUNE["cc"] * roll), ("z", 0.65 * (chest_yaw - hips_yaw)))
    tb = math.cos(2 * math.pi * (t - 1.5 - P.t_low) / H)    # cabeza con 1,5 f de retraso
    d["Neck"] = E(("x", -1.2 - 0.8 * tb), ("y", -WALK_TUNE["cn"] * roll), ("z", 0.4 * -chest_yaw))
    d["Head"] = E(("x", -1.3 + 1.2 * tb), ("y", -WALK_TUNE["ch"] * roll), ("z", 0.6 * -chest_yaw))
    # brazo izquierdo libre: balanceo +-25, codo mas flexionado hacia delante, abierto 18 grados del cuerpo
    swing = -WALK_TUNE["amp"] * math.cos(2 * math.pi * (t + WALK_TUNE["adv"]) / N) + WALK_TUNE["bias"]
    elbow = 16.0 - 10.0 * math.cos(2 * math.pi * (t - 1.5) / N)
    a = arm_down(1, swing=swing, elbow=elbow, out=WALK_TUNE["out"])
    d["LeftUpperArm"], d["LeftLowerArm"] = a["upper"], a["lower"]
    d["LeftHand"] = E(("x", 6 * math.cos(2 * math.pi * (t - 3) / N)))
    # secundarios con retraso: carcaj 2,5 f, banderitas 4 f, hocico 2 f
    qb = math.cos(2 * math.pi * (t - 2.5 - P.t_low) / H)
    qs = math.sin(2 * math.pi * ((t - 2.5) / N - 0.03))
    d["quiver"] = E(("x", -4.0 * qb), ("y", 3.0 * qs))
    for i, (k, ph) in enumerate((("flag_1", 4.0), ("flag_2", 4.5), ("flag_3", 5.0))):
        fb = math.cos(2 * math.pi * (t - ph - P.t_low) / H)
        d[k] = E(("x", -6.0 * fb), ("y", 4.0 * math.sin(2 * math.pi * ((t - ph) / N - 0.03))))
    d["snout"] = E(("x", 1.8 * math.cos(2 * math.pi * (t - 3.0 - P.t_low) / H)))
    off = {"Hips": (WALK_TUNE["hip_dx"] * sway, 0.0, hips_bounce(t, P))}
    # --- piernas: pie izquierdo phi = t/N, derecho phi = t/N - 0,5 ---------------------------------------------------
    legs, feet = {}, {}
    for side, sg, ph0 in (("Left", 1, 0.0), ("Right", -1, 0.5)):
        phi = ((t / N) - ph0) % 1.0
        f, z, th = foot_pose(phi, P)
        legs[side] = (Vector((sg * 0.14, -f, z)), th)
        feet[side] = (phi, f, z, th)
        d[side + "Toes"] = E(("x", -max(0.0, th)))        # la puntera se queda plana en el suelo al rodar sobre la bola
    # --- vara: agarre anclado a Spine, casi quieta, inclinada 2-3 grados hacia delante ---------------------------------
    anchor = grip_anchor
    swayg = 1.5 * math.sin(2 * math.pi * ((t - 1.0) / N - 0.03))
    fwd = math.radians(3.0 + 1.5 * math.cos(2 * math.pi * (t - 2.0 - P.t_low) / H))
    out = math.radians(2.0 + 0.5 * swayg)
    u = Vector((-math.sin(out), -math.sin(fwd), math.cos(fwd) * math.cos(out)))
    # el agarre sigue solo la traslacion de la cadera (rebote y balanceo lateral), no sus giros: la mano casi no oscila (+-5 grados)
    Gr = Vector(anchor["G_rest"]); hz = Vector((-0.26, 0.0, 0.72))
    # (mezcla 70 % hombro / 30 % cadera: la mano acompana al hombro y el brazo derecho casi no oscila respecto al tronco)
    grip = dict(G_fn=lambda arm_, g=Gr, h=hz: g + 0.7 * (arm_.pose.bones["RightUpperArm"].head - h) + 0.3 * (arm_.pose.bones["Hips"].head - Vector((0, 0, 0.32))), u=u, yaw=100.0, pole=(-0.15, 1.0, -0.15))
    return d, off, legs, grip, feet


def make_anchor(arm, G_rest=(-0.32, -0.20, 0.83), bone="Spine"):
    """Agarre en la pose de reposo -> coordenadas locales del hueso (sigue al torso)."""
    clear_pose(arm); bpy.context.view_layer.update()
    b = arm.data.bones[bone]
    return {"bone": bone, "G_local": b.matrix_local.inverted() @ Vector(G_rest), "G_rest": tuple(G_rest)}


def thigh_ratio(arm, d, off, legs):
    pose_deltas(arm, d, off, None, None)
    r = []
    for side in ("Left", "Right"):
        Hh = arm.pose.bones[side + "UpperLeg"].head
        r.append((Vector(legs[side][0]) - Hh).length / LEG)
    return max(r)


def _max_ratio(P, arm, anchor):
    return max(thigh_ratio(arm, *frame_state(float(f), P, anchor)[:3]) for f in range(P.N))


def tune_A(P, arm, anchor, target=0.985, Fs=None):
    """Busca el menor hundimiento extra A (y el avance F del contacto) tal que ningun frame pida mas de `target` del largo de pierna.
    Devuelve (A, F, ratio maximo) o (A, F, ratio) del mejor intento si no llega a A=0,10."""
    best = None
    for A in np.arange(0.0, 0.1001, 0.005):
        P.A = float(A)
        for F in (Fs or np.arange(0.11, 0.2001, 0.01)):
            P.F = float(F)
            mx = _max_ratio(P, arm, anchor)
            if best is None or mx < best[2]:
                best = (P.A, P.F, mx)
            if mx <= target:
                return P.A, P.F, mx
    P.A, P.F = best[0], best[1]
    return best


def feasibility(variants, target=0.985):
    """Para cada (N, S): (A, F, ratio) minimos de hundimiento extra de cadera y avance de contacto con pierna <= target del largo."""
    arm = arm_obj(); out = {}
    anchor = make_anchor(arm)
    for N, S in variants:
        P = WP(N, S)
        A, F, mx = tune_A(P, arm, anchor, target)
        out[(N, S)] = (round(A, 3), round(F, 3), round(mx, 3), "drop_total_contacto~%.3f" % (P.drop_min + A))
    clear_pose(arm)
    return out


def build_walk(N=18, S=0.36, name="walk", tune=True, AF=None, **kw):
    """AF=(A, F): usa esos valores sin buscar (rapido, para probar ajustes de WALK_TUNE)."""
    arm = arm_obj()
    if arm.animation_data is None:
        arm.animation_data_create()
    P = WP(N, S, **kw)
    anchor = make_anchor(arm)
    if AF is not None:
        P.A, P.F = AF
    elif tune:
        P.A, P.F, mx = tune_A(P, arm, anchor)
    old = bpy.data.actions.get(name)
    if old:
        bpy.data.actions.remove(old)
    act = bpy.data.actions.new(name); act.use_fake_user = True
    arm.animation_data.action = act
    clear_pose(arm)
    for f in range(N + 1):
        d, off, legs, grip, _ = frame_state(float(f % N), P, anchor)
        pose_with_grip(d, off, legs, grip, keyframe=f)
    act.use_frame_range = True; act.frame_start = 0; act.frame_end = N
    try:
        act.use_cyclic = True
    except Exception:
        pass
    for m in list(act.pose_markers):
        act.pose_markers.remove(m)
    for f in (0, N // 2):
        mk = act.pose_markers.new("footstep"); mk.frame = f
    sc = bpy.context.scene
    sc.frame_start, sc.frame_end = 0, N
    bpy.context.scene["walk_params"] = {"N": N, "S": S, "A": P.A, "ps": P.ps, "F": P.F}
    return {"N": N, "S": S, "A_extra_drop": round(P.A, 4), "frames": N + 1}


def fcurves_of(act):
    """L-032: Blender 5.x guarda las fcurves en action.layers[].strips[].channelbags[]."""
    out = []
    for ly in act.layers:
        for st in ly.strips:
            for cb in st.channelbags:
                out += list(cb.fcurves)
    return out
