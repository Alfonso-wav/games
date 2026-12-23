# tento_v2_A6_limp.py - clips provisionales de la cojera de Tento v2 (T-037.A6). Blender 5.3 sin interfaz. Miriam (tech-artist).
#   blender.exe -b mole_v2_anim_limp.blend --python <runner que haga exec de este fichero y llame a build_all()>
#   limp_feasibility(...)  # PASO 0 (L-033): hundimiento de cadera necesario con la IK real para un paso bueno/malo dado
#   build_walk_limp(), build_walk_limp_slow(), build_idle_limp(), build_all()
#   limp_report(name), limp_strip(name, frames, path)
# Modelo (marcha de dos tiempos con vara contralateral, spec V.3): en el sitio; el suelo avanza D = sg + sb por ciclo.
#   Pierna mala (izq.): cae de punta en f0, apoyada hasta `tL` (drag_start), luego ARRASTRA la punta hasta f N.
#   Pierna buena (der.): cae de talon en `tg` (step_good) a sg por delante, apoyada hasta `tRl`, luego balanceo.
#   Vara (mano der.): clavada a la altura del pie malo de f0 a tL, viaja con el pie malo. Cadera: hundimiento minimo que permite la IK.
import bpy, math
import numpy as np
from mathutils import Vector

exec(open(r"./art/source/3d/characters/_scripts/tento_v2_A4_06_run.py", encoding="utf-8").read())

HEEL_P, BALL_P = HEEL, BALL            # medidas del pie (de A4_03)
TH_CONTACT_BAD, TH_DRAG, TH_HS_G, TH_TO_G = 16.0, 30.0, -12.0, 45.0
TIP_AHEAD = 0.22                        # la punta cae 0,22 m por delante del pivote del pie malo (muleta: se planta delante y se pasa por encima)
STICK_X = -0.32                         # vara 0,10 m por fuera del pie derecho (borde -0,218)


class LP:
    """Parametros de un ciclo cojo. sg/sb = paso bueno/malo (m); tg = f de step_good; tL = f de drag_start; b0 = adelanto de la cadera en f0 (m)."""
    def __init__(self, N=14, sg=0.52, sb=0.30, tg=4, tL=5, b0=-0.05, swing=None, lift=0.05, stick_lift=0.10):
        self.N, self.sg, self.sb, self.tg, self.tL, self.b0 = N, sg, sb, tg, tL, b0
        self.D = sg + sb
        self.sf = self.D / N
        self.swing = swing if swing is not None else max(3, round(0.43 * N))
        self.tRl = tg + N - self.swing        # f en que el pie bueno despega
        self.lift, self.stick_lift = lift, stick_lift


def _h01(u):
    return u * u * (3 - 2 * u)


def bad_foot(t, P):
    """(pivote en el mundo, altura del tobillo, cabeceo) del pie malo; el tobillo = pivote + offset(th)."""
    N, tL = P.N, P.tL
    if t < tL:
        if t < 2.0:
            th = TH_CONTACT_BAD * (1 - sstep(t / 2.0))
        elif t < tL - 1.5:
            th = 0.0
        else:
            th = TH_DRAG * sstep((t - (tL - 1.5)) / 1.5)
        p = 0.0
    else:
        u = (t - tL) / (N - tL)
        p = P.D * _h01(u)
        th = TH_DRAG + (TH_CONTACT_BAD - TH_DRAG) * sstep((u - 0.7) / 0.3)
    return p, th


def good_foot(t, P):
    N, tg, tRl = P.N, P.tg, P.tRl
    tt = t if t >= tg else t + N
    shift = 0.0 if t >= tg else P.D
    zl = 0.0
    if tt <= tRl:
        a = tt - tg
        th = TH_HS_G * (1 - sstep(a / 1.5)) if a < 1.5 else 0.0
        if tt > tRl - 1.5:
            th = TH_TO_G * sstep((tt - (tRl - 1.5)) / 1.5)
        p = P.sg
    else:
        u = (tt - tRl) / (tg + N - tRl)
        Tsw = tg + N - tRl
        m0, m1 = 0.0, 0.25 * P.D
        h00, h10, h01, h11 = 2 * u**3 - 3 * u**2 + 1, u**3 - 2 * u**2 + u, -2 * u**3 + 3 * u**2, u**3 - u**2
        p = h00 * P.sg + h10 * m0 + h01 * (P.sg + P.D) + h11 * m1
        th = TH_TO_G + (TH_HS_G - TH_TO_G) * sstep(min(1.0, u * 1.3))
        zl = P.lift * math.sin(math.pi * u) ** 1.2
    return p - shift, th, zl


def stick_tip(t, P):
    """(avance mundo, altura) de la punta de la vara: clavada de 0 a tL, luego viaja con el pie malo."""
    if t < P.tL:
        return TIP_AHEAD, 0.0
    u = (t - P.tL) / (P.N - P.tL)
    return TIP_AHEAD + P.D * _h01(u), P.stick_lift * math.sin(math.pi * u) ** 1.2


def limp_state(t, P):
    """Pose en el instante t (sin el hundimiento de cadera): devuelve d (rotaciones), off (offsets), legs, aux."""
    N = P.N
    bx = P.b0 + P.sf * t
    w = 2 * math.pi * t / N
    # balanceo lateral: la cadera va a la pierna mala (izq., +X) durante su apoyo y el tronco se inclina hacia la buena (der.)
    sway = math.cos(2 * math.pi * (t - P.tL / 2.0) / N)         # +1 a mitad del apoyo malo
    roll = -3.0 * sway                                          # hundimiento del lado sin apoyo (se afina con la imagen)
    d = {}
    d["Hips"] = E(("x", 2.0), ("y", roll), ("z", 4.0 * math.cos(w)))
    d["Spine"] = E(("x", 1.5), ("y", 0.8 * -roll - 3.0), ("z", -2.0 * math.cos(w)))
    d["Chest"] = E(("x", 2.5), ("y", 0.5 * -roll - 5.0), ("z", -3.0 * math.cos(w)))
    d["Neck"] = E(("x", -2.5), ("y", 0.25 * roll + 4.0))
    d["Head"] = E(("x", -2.0), ("y", 0.25 * roll + 3.0))
    # brazo izquierdo (libre): adelante cuando la pierna buena (der.) esta delante
    swing = 6.0 + 14.0 * math.cos(2 * math.pi * (t - P.tg) / N)
    a = arm_down(1, swing=swing, elbow=14.0 - 6.0 * math.cos(2 * math.pi * (t - P.tg - 1.5) / N), out=-2.0)
    d["LeftUpperArm"], d["LeftLowerArm"] = a["upper"], a["lower"]
    d["LeftHand"] = E(("x", 5 * math.cos(2 * math.pi * (t - 3) / N)))
    off = {"Hips": (0.018 * sway, 0.0, 0.0)}
    legs, feet = {}, {}
    # pierna mala (izq.)
    p, th = bad_foot(t, P)
    fo, z = ankle_pitch_offsets(th)
    legs["Left"] = (Vector((0.14, -(p + fo - bx), z)), th)
    d["LeftToes"] = E(("x", -max(0.0, th)))
    feet["Left"] = (p, th)
    # pierna buena (der.)
    p, th, zl = good_foot(t, P)
    fo, z = ankle_pitch_offsets(th)
    legs["Right"] = (Vector((-0.14, -(p + fo - bx), z + zl)), th)
    d["RightToes"] = E(("x", -max(0.0, th)))
    feet["Right"] = (p, th)
    return d, off, legs, feet


def _dn(f, P):
    return f % P.N


def need_drop(arm, d, off, legs, target=0.985, hi=0.20):
    def r(dz):
        o = dict(off); o["Hips"] = (off["Hips"][0], 0.0, -dz)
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


def limp_need(P, target=0.985, step=1.0):
    arm = arm_obj(); clear_pose(arm)
    out = []
    for t in np.arange(0, P.N, step):
        d, off, legs, _ = limp_state(float(t), P)
        out.append((float(t), need_drop(arm, d, off, legs, target)))
    return out


def limp_feasibility(N=14, sgs=(0.52, 0.48, 0.44, 0.40, 0.36, 0.32), ratio=0.577, tg=4, tL=5, b0s=(-0.10, -0.05, 0.0, 0.05), target=0.985):
    """PASO 0 (L-033): por cada paso bueno sg (malo = sg*ratio) el menor b0 por hundimiento maximo de cadera con la IK real."""
    res = []
    for sg in sgs:
        best = None
        for b0 in b0s:
            P = LP(N=N, sg=sg, sb=sg * ratio, tg=tg, tL=tL, b0=b0)
            nd = limp_need(P, target)
            mx = max(v for _, v in nd)
            if best is None or mx < best[1]:
                best = (b0, mx, nd)
        P = LP(N=N, sg=sg, sb=sg * ratio)
        res.append(dict(sg=sg, sb=round(sg * ratio, 3), b0=best[0], max_drop=round(best[1], 3), D=round(P.D, 3),
                        author_mps=round(P.D / (N / 30.0), 3), drops=[round(v, 3) for _, v in best[2]]))
    return res


def _drops_for(P, base=0.010, target=0.985, step=1.0):
    """Hundimiento de cadera por frame entero: minimo de la IK (+ base), suavizado y nunca por debajo del minimo."""
    nd = [v for _, v in limp_need(P, target, step)]
    n = len(nd)
    need = np.array(nd)
    sm = np.array([0.2 * need[i - 1] + 0.6 * need[i] + 0.2 * need[(i + 1) % n] for i in range(n)])
    return np.maximum(sm + base, need + 0.004)


def _grip_for(P, t, arm, rel=(0.0, -0.10, -0.20)):
    """Agarre G y direccion u (punta -> agarre) con la punta clavada/viajando; G sobre la esfera de 0,55 m en torno a la punta, cerca del hombro."""
    S = arm.pose.bones["RightUpperArm"].head.copy()
    bx = P.b0 + P.sf * t
    tp, tz = stick_tip(t, P)
    tip = Vector((STICK_X, -(tp - bx), tz))
    Gd = S + Vector(rel)
    u = (Gd - tip).normalized()
    G = tip + u * STICK_GRIP
    return G, u, tip


def build_limp(name, P, base=0.010, marks=None, hold_markers=True):
    arm = arm_obj()
    if arm.animation_data is None:
        arm.animation_data_create()
    drops = _drops_for(P, base)
    old = bpy.data.actions.get(name)
    if old:
        old.use_fake_user = False; arm.animation_data.action = None; bpy.data.actions.remove(old)
    act = bpy.data.actions.new(name); act.use_fake_user = True
    arm.animation_data.action = act
    clear_pose(arm)
    for f in range(P.N + 1):
        t = float(f % P.N)
        d, off, legs, feet = limp_state(t, P)
        dz = float(drops[int(t)])
        off["Hips"] = (off["Hips"][0], 0.0, -dz)
        # secundarios (carcaj, banderitas, hocico) con retraso sobre el rebote de cadera
        def bob(dt):
            return (drops[int(round(t - dt)) % P.N] - drops.mean()) / max(1e-3, drops.max() - drops.min())
        d["quiver"] = E(("x", -5.0 * bob(2.5)), ("y", 2.0 * math.sin(2 * math.pi * (t - 2.5) / P.N)))
        for k, ph in (("flag_1", 3.0), ("flag_2", 3.5), ("flag_3", 4.0)):
            d[k] = E(("x", -6.0 * bob(ph)), ("y", 3.0 * math.sin(2 * math.pi * (t - ph) / P.N)))
        d["snout"] = E(("x", 1.5 * bob(3.0)))
        pose_deltas(arm, d, off, None, None)
        G, u, tip = _grip_for(P, t, arm)
        grip = dict(G=G, u=u, yaw=100.0, pole=(-0.15, 1.0, -0.15))
        pose_with_grip(d, off, legs, grip, keyframe=f)
    act.use_frame_range = True; act.frame_start = 0; act.frame_end = P.N
    try:
        act.use_cyclic = True
    except Exception:
        pass
    for m in list(act.pose_markers):
        act.pose_markers.remove(m)
    for mn, mf in (("step_bad", 0), ("step_good", P.tg), ("drag_start", P.tL)):
        mk = act.pose_markers.new(mn); mk.frame = mf
    add_cycles(name)
    arm.animation_data.action = None; clear_pose(arm)
    bpy.context.scene["limp_" + name] = {"N": P.N, "S": P.D / 2.0, "sg": P.sg, "sb": P.sb, "tg": P.tg, "tL": P.tL, "b0": P.b0,
                                        "max_drop": float(drops.max()), "drops": [round(float(x), 4) for x in drops]}
    return {"name": name, "N": P.N, "max_drop": round(float(drops.max()), 3), "mean_drop": round(float(drops.mean()), 3)}


# parametros elegidos con limp_feasibility (ver informe T-037.A6); se rellenan al ajustar
# Paso 0 (T-037.A6, L-033): con la pierna de 0,235 m, el paso bueno de la spec (0,52 m) y el plan B (0,48 m) NO caben (la cadera tendria que bajar
# > 0,20 m). El mayor que cabe con hundimiento <= 0,06 m es 0,33 / 0,19 m (rapido) y 0,30 / 0,173 m (lento); b0 = adelanto de la cadera en f0.
FIT = {"walk_limp": dict(sg=0.33, sb=0.19, b0=0.085), "walk_limp_slow": dict(sg=0.30, sb=0.173, b0=0.05)}


def build_walk_limp(**kw):
    p = dict(N=14, sg=0.52, sb=0.30, tg=4, tL=5, b0=-0.05); p.update(FIT.get("walk_limp", {})); p.update(kw)
    return build_limp("walk_limp", LP(**p))


def build_walk_limp_slow(**kw):
    p = dict(N=24, sg=0.44, sb=0.26, tg=8, tL=10, b0=-0.03); p.update(FIT.get("walk_limp_slow", {})); p.update(kw)
    return build_limp("walk_limp_slow", LP(**p))


# --- idle_limp -----------------------------------------------------------------------------------------------
IDLE_N = 96


def idle_limp_state(i):
    t = float(i)
    N = IDLE_N
    br = math.sin(2 * math.pi * t / N)                              # respiracion (3,2 s)
    br2 = math.sin(2 * math.pi * (t - 4) / N)
    # tic de la pierna mala: dos sacudidas cortas (f58-66 y f72-77), el pie se despega un poco y vuelve
    def bump(a, b, h):
        if t < a or t > b:
            return 0.0
        u = (t - a) / (b - a)
        return h * math.sin(math.pi * u) ** 2
    tic = bump(58, 66, 1.0) + bump(72, 77, 0.45)
    d = {}
    d["Hips"] = E(("x", 1.0), ("y", -3.5 + 0.4 * br), ("z", 1.0 * br))
    d["Spine"] = E(("x", 1.0 + 0.9 * br), ("y", 2.0))
    d["Chest"] = E(("x", 2.0 + 1.6 * br2), ("y", -3.5))
    d["Neck"] = E(("x", -3.0 - 0.8 * br2), ("y", 1.0))
    d["Head"] = E(("x", -2.5 - 0.8 * br2), ("y", 1.5), ("z", 1.2 * math.sin(2 * math.pi * (t - 20) / N)))
    a = arm_down(1, swing=4 + 0.8 * br2, elbow=8, out=-4)
    d["LeftUpperArm"], d["LeftLowerArm"] = a["upper"], a["lower"]
    d["snout"] = E(("x", 0.9 * math.sin(2 * math.pi * t / N + 0.6)))
    d["quiver"] = E(("x", -1.2 * br2))
    for k, ph in (("flag_1", 3.0), ("flag_2", 3.5), ("flag_3", 4.0)):
        d[k] = E(("x", -1.5 * math.sin(2 * math.pi * (t - ph) / N)), ("y", 1.0 * math.sin(2 * math.pi * (t - ph) / N)))
    # pierna mala: descansa sobre la punta (talon levantado), un poco atrasada; el tic la levanta y la adelanta
    thL = 14.0 - 10.0 * tic
    fo, z = ankle_pitch_offsets(thL)
    legs = {"Left": (Vector((0.15, -(-0.03 + fo) - 0.025 * tic, z + 0.022 * tic)), thL),
            "Right": (Vector((-0.14, 0.0, 0.065)), 0.0)}
    d["LeftToes"] = E(("x", -max(0.0, thL)))
    off = {"Hips": (-0.022, 0.0, 0.0)}
    return d, off, legs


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
    gs = idle_grip_spec()
    clear_pose(arm)
    drops = []
    for i in range(IDLE_N):
        d, off, legs = idle_limp_state(i)
        drops.append(need_drop(arm, d, off, legs, 0.985))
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


def build_all():
    return [build_walk_limp(), build_walk_limp_slow(), build_idle_limp()]


# --- medidas -------------------------------------------------------------------------------------------------
def limp_report(name, N, sf, windows):
    """Pies bajo el suelo, agarre de la vara, punta, hundimiento de cadera y deslizamiento de los pies durante su apoyo.
    windows = {'Left': (f0, f1), 'Right': (f0, f1)} (apoyo en el que NO debe haber resbalon)."""
    arm = arm_obj(); act = bpy.data.actions[name]
    arm.animation_data.action = act
    fi = _foot_idx(); body = bpy.data.objects["tento_body"]
    minz, hipz, grip_h, tip_z, lean, track = [], [], [], [], [], {"Left": [], "Right": []}
    for f in range(N + 1):
        bpy.context.scene.frame_set(f)
        dg = bpy.context.evaluated_depsgraph_get()
        cb = _eval_obj_coords(body, dg)
        for sd in ("Left", "Right"):
            track[sd].append(cb[fi[sd]])
        minz.append(min(cb[fi["Left"]][:, 2].min(), cb[fi["Right"]][:, 2].min()))
        hipz.append(arm.pose.bones["LeftUpperLeg"].head.z)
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
               grip_height=(round(float(min(grip_h)), 3), round(float(max(grip_h)), 3)), tip_z=(round(float(min(tip_z)), 3), round(float(max(tip_z)), 3)),
               stick_lean_fwd_deg=(round(min(lean), 1), round(max(lean), 1)), foot_slip_m=slip)
    mx = 0.0
    for fc in fcurves_of(act):
        mx = max(mx, abs(fc.evaluate(0) - fc.evaluate(N)))
    res["loop_max_diff"] = round(mx, 6)
    arm.animation_data.action = None; clear_pose(arm)
    return res


def arm_reach_check(name, N):
    """Distancia hombro -> muneca / largo del brazo por frame (>= 0,9995 = el IK recorta y la vara no llega al agarre pedido)."""
    arm = arm_obj(); arm.animation_data.action = bpy.data.actions[name]
    mx = 0.0
    for f in range(N + 1):
        bpy.context.scene.frame_set(f)
        S = arm.pose.bones["RightUpperArm"].head; Wp = arm.pose.bones["RightHand"].head
        mx = max(mx, (Wp - S).length / (L_UP + L_LO))
    arm.animation_data.action = None; clear_pose(arm)
    return round(mx, 4)


# --- tiras de previsualizacion ----------------------------------------------------------------------------------
VIEWS["limp_side"] = ((2.3, 0.0, 0.6), (0, 0, 0.5), 45)
VIEWS["limp_q34"] = ((1.6, -1.8, 0.8), (0, 0, 0.5), 45)


def limp_strip(name, frames, path, size=340, views=("limp_side", "limp_q34")):
    arm = arm_obj(); arm.animation_data.action = bpy.data.actions[name]
    ensure_world_light(); ground_plane()
    import os
    os.makedirs(PREV + "/_tmp", exist_ok=True)
    rows = []
    for v in views:
        row = []
        for f in frames:
            bpy.context.scene.frame_set(int(f))
            pth = "%s/_tmp/limp_%s_%s_%d.png" % (PREV, name, v, int(f))
            _shoot(v, pth, size)
            im = load_img(pth)
            draw_text(im, "f%d" % int(f), 4, 4, scale=3)
            row.append(im)
        rows.append(np.concatenate(row, axis=1))
    sheet = np.concatenate(rows, axis=0)
    save_img(sheet, path)
    arm.animation_data.action = None; clear_pose(arm)
    return path
