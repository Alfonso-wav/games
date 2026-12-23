# tento_v2_A4_06_run.py - clip `run` de Tento v2 (T-021.A4 fase 2). Blender 5.3. Yumiko Abad (animador).
#   exec(open(r"./art/source/3d/characters/_scripts/tento_v2_A4_06_run.py", encoding="utf-8").read())
#   run_feasibility()            # PASO 0 (L-033): con la IK real, cabe 3 f de apoyo (0,30 m) + 2 f de vuelo (0,20 m)? -> cadera necesaria
#   build_run()                  # crea la accion `run` (10 f, fN = f0), bucle, marcas footstep en f0 y f5
# Modelo: ciclo de 10 f = 2 pasos de 5 f. Cada pie: apoyo 3 f (el suelo barre 0,10 m/f = 0,30 m) + balanceo 7 f; el paso (0,50 m) son
# 3 f de apoyo + 2 f de vuelo. El f0 es el contacto del pie izquierdo (igual que `walk`).
# Convenciones: delante = -Y, izquierda = +X. Ejes del armature.
import bpy, math
import numpy as np
from mathutils import Vector

exec(open(r"./art/source/3d/characters/_scripts/tento_v2_A4_04_report.py", encoding="utf-8").read())

RUN_N, RUN_S, RUN_STANCE = 10, 0.50, 3.0
RUN_TH_HS, RUN_TH_TO = -8.0, 42.0


class RP:
    def __init__(self, N=RUN_N, S=RUN_S, st=RUN_STANCE, F=0.11, lift=0.09, m0f=0.3, m1f=1.15, d0=0.03, A=0.04):
        self.N, self.S, self.st, self.F, self.lift, self.m0f, self.m1f, self.d0, self.A = N, S, st, F, lift, m0f, m1f, d0, A
        self.H = N / 2.0                 # periodo del rebote (un paso)
        self.sf = S / self.H             # m por frame (suelo)
        self.t_low = 1.5                 # cadera mas baja a mitad del apoyo; mas alta a mitad del vuelo (t = 4)


def run_foot_pose(tf, P):
    """(avance relativo a la cadera, altura del tobillo, cabeceo) del pie con tiempo propio tf en [0, N). tf = 0: contacto."""
    st, N = P.st, P.N
    fa, za = ankle_pitch_offsets(RUN_TH_HS)
    c0 = P.F - fa
    if tf < st:
        if tf < 0.7:
            th = RUN_TH_HS * (1 - sstep(tf / 0.7))
        elif tf < 1.5:
            th = 0.0
        else:
            u = (tf - 1.5) / (st - 1.5)
            th = RUN_TH_TO * u * u
        fo, z = ankle_pitch_offsets(th)
        return c0 + fo - P.sf * tf, z, th
    fo0, z0 = ankle_pitch_offsets(RUN_TH_TO)
    p0 = c0 + fo0 - P.sf * st
    Tsw = N - st
    u = (tf - st) / Tsw
    m0 = -P.sf * Tsw * P.m0f
    m1 = -P.sf * Tsw * P.m1f
    h00, h10, h01, h11 = 2 * u**3 - 3 * u**2 + 1, u**3 - 2 * u**2 + u, -2 * u**3 + 3 * u**2, u**3 - u**2
    f = h00 * p0 + h10 * m0 + h01 * P.F + h11 * m1
    z1 = ankle_pitch_offsets(RUN_TH_HS)[1]
    z = z0 + (z1 - z0) * sstep(u) + P.lift * math.sin(math.pi * u ** 0.75) ** 1.3
    th = RUN_TH_TO + (RUN_TH_HS - RUN_TH_TO) * sstep(min(1.0, u * 1.25))
    return f, z, th


def run_hips_z(t, P):
    g = 0.5 * (1 + math.cos(2 * math.pi * (t - P.t_low) / P.H))      # 1 a mitad de apoyo (abajo), 0 a mitad de vuelo (arriba)
    return -(P.d0 + P.A * g)


# dy: desplazamiento hacia atras de todo el personaje (m) para que, con la inclinacion de 11 grados, el radio quede <= 0,58 m desde el origen
RUN_TUNE = dict(roll=2.5, hip_dx=0.008, cs=0.6, cc=0.4, cn=0.23, ch=0.23, sway_ph=-0.1, lean=(4.0, 4.0, 3.5), neck=(-3.0, -3.0),
                amp=40.0, bias=-6.0, adv=0.0, out=-2.0, elbow=(45.0, 15.0), stick_fwd=13.7, dy=0.05, yaw=4.5)


def run_frame_state(t, P, grip_anchor):
    N, H = P.N, P.H
    w = 2 * math.pi * t / N
    T = RUN_TUNE
    sway = math.sin(2 * math.pi * (t / N - T["sway_ph"]))
    hips_yaw = -T["yaw"] * math.cos(w)
    chest_yaw = -1.3 * hips_yaw
    roll = T["roll"] * sway
    lh, ls, lc = T["lean"]
    d = {}
    d["Hips"] = E(("x", lh), ("y", roll), ("z", hips_yaw))
    d["Spine"] = E(("x", ls), ("y", -T["cs"] * roll), ("z", 0.35 * (chest_yaw - hips_yaw)))
    d["Chest"] = E(("x", lc), ("y", -T["cc"] * roll), ("z", 0.65 * (chest_yaw - hips_yaw)))
    tb = math.cos(2 * math.pi * (t - 1.5 - P.t_low) / H)
    d["Neck"] = E(("x", T["neck"][0] - 0.8 * tb), ("y", -T["cn"] * roll), ("z", 0.4 * -chest_yaw))
    d["Head"] = E(("x", T["neck"][1] + 1.0 * tb), ("y", -T["ch"] * roll), ("z", 0.6 * -chest_yaw))
    swing = -T["amp"] * math.cos(2 * math.pi * (t + T["adv"]) / N) + T["bias"]
    e0, ea = T["elbow"]
    elbow = e0 - ea * math.cos(2 * math.pi * (t - 1.0) / N)
    a = arm_down(1, swing=swing, elbow=elbow, out=T["out"])
    d["LeftUpperArm"], d["LeftLowerArm"] = a["upper"], a["lower"]
    d["LeftHand"] = E(("x", 8 * math.cos(2 * math.pi * (t - 2) / N)))
    # secundarios con retraso (2-3 f): carcaj, banderitas (abanico +-5 grados en el vuelo), hocico
    qb = math.cos(2 * math.pi * (t - 2.5 - P.t_low) / H)
    qs = math.sin(2 * math.pi * ((t - 2.5) / N - T["sway_ph"]))
    d["quiver"] = E(("x", -5.0 * qb), ("y", 3.0 * qs))
    for k, ph in (("flag_1", 3.0), ("flag_2", 3.5), ("flag_3", 4.0)):
        fb = math.cos(2 * math.pi * (t - ph - P.t_low) / H)
        d[k] = E(("x", -7.0 * fb), ("y", 4.0 * math.sin(2 * math.pi * ((t - ph) / N - T["sway_ph"])) - 5.0 * fb))
    d["snout"] = E(("x", 2.0 * math.cos(2 * math.pi * (t - 2.0 - P.t_low) / H)))
    off = {"Hips": (T["hip_dx"] * sway, T["dy"], run_hips_z(t, P))}
    legs, feet = {}, {}
    for side, sg, t0 in (("Left", 1, 0.0), ("Right", -1, N / 2.0)):
        tf = (t - t0) % N
        f, z, th = run_foot_pose(tf, P)
        legs[side] = (Vector((sg * 0.14, -f + T["dy"], z)), th)
        feet[side] = (tf, f, z, th)
        d[side + "Toes"] = E(("x", -max(0.0, th)))
    # vara: inclinada hacia delante siguiendo el tronco, punta siempre >= 0,20 m del suelo (L-031)
    fwd = math.radians(T["stick_fwd"] + 1.0 * math.cos(2 * math.pi * (t - 1.0 - P.t_low) / H))
    out = math.radians(2.0 + 0.5 * math.sin(2 * math.pi * ((t - 1.0) / N - T["sway_ph"])))
    u = Vector((-math.sin(out), -math.sin(fwd), math.cos(fwd) * math.cos(out)))
    Gr = Vector(grip_anchor["G_rest"]); hz = Vector((-0.26, 0.0, 0.72))
    grip = dict(G_fn=lambda arm_, g=Gr, h=hz: g + 0.7 * (arm_.pose.bones["RightUpperArm"].head - h) + 0.3 * (arm_.pose.bones["Hips"].head - Vector((0, 0, 0.32))),
                u=u, yaw=100.0, pole=(-0.15, 1.0, -0.15))
    return d, off, legs, grip, feet


def _ratio_run(P, arm, anchor, ts):
    r = 0.0
    for t in ts:
        d, off, legs, grip, feet = run_frame_state(float(t), P, anchor)
        r = max(r, thigh_ratio(arm, d, off, legs))
    return r


def min_d0(P, arm, anchor, target=0.98, ts=None):
    """Menor d0 (hundimiento base de cadera) con ningun instante por encima de `target` del largo de pierna."""
    ts = ts if ts is not None else np.arange(0, P.N, 0.5)
    lo, hi = 0.0, 0.12
    P.d0 = hi
    if _ratio_run(P, arm, anchor, ts) > target:
        return None
    for _ in range(9):
        mid = 0.5 * (lo + hi); P.d0 = mid
        if _ratio_run(P, arm, anchor, ts) > target:
            lo = mid
        else:
            hi = mid
    P.d0 = hi
    return hi


def tune_run(arm, anchor, target=0.965):
    """Elige F, m0f y d0 con la pierna <= target del largo en todo el ciclo y el menor hundimiento en el contacto."""
    best = None
    for F in (0.07, 0.08, 0.09, 0.10):
        for m0f in (0.3, 0.6):
            P = RP(F=F, lift=0.09, m0f=m0f)
            d0 = min_d0(P, arm, anchor, target, ts=np.arange(0, P.N, 0.25))
            if d0 is None:
                continue
            g_c = 0.5 * (1 + math.cos(2 * math.pi * (0 - P.t_low) / P.H))
            drop = d0 + P.A * g_c
            if best is None or drop < best[0] - 1e-4:
                best = (drop, F, m0f, d0)
    return best


def build_run(name="run", tune=True, **kw):
    arm = arm_obj()
    if arm.animation_data is None:
        arm.animation_data_create()
    anchor = make_anchor(arm)
    if tune:
        drop, F, m0f, d0 = tune_run(arm, anchor)
        kw.update(F=F, m0f=m0f, d0=d0)
    P = RP(**kw)
    old = bpy.data.actions.get(name)
    if old:
        bpy.data.actions.remove(old)
    act = bpy.data.actions.new(name); act.use_fake_user = True
    arm.animation_data.action = act
    clear_pose(arm)
    for f in range(P.N + 1):
        d, off, legs, grip, _ = frame_state_dispatch(float(f % P.N), P, anchor)
        pose_with_grip(d, off, legs, grip, keyframe=f)
    act.use_frame_range = True; act.frame_start = 0; act.frame_end = P.N
    try:
        act.use_cyclic = True
    except Exception:
        pass
    for m in list(act.pose_markers):
        act.pose_markers.remove(m)
    for f in (0, P.N // 2):
        mk = act.pose_markers.new("footstep"); mk.frame = f
    sc = bpy.context.scene
    sc.frame_start, sc.frame_end = 0, P.N
    sc["run_params"] = {"N": P.N, "S": P.S, "A": P.A, "d0": P.d0, "F": P.F, "m0f": P.m0f, "lift": P.lift}
    add_cycles(name)
    return dict(sc["run_params"])


def frame_state_dispatch(t, P, anchor):
    return run_frame_state(t, P, anchor)


def run_feasibility(target=0.98, Ss=(0.50,), Ns=(10,), sts=(3.0,), A=0.04):
    """PASO 0. Para cada (N, S, apoyo) busca F, m0f y lift con el menor hundimiento de cadera. Devuelve lista de dicts."""
    arm = arm_obj(); anchor = make_anchor(arm)
    res = []
    for N in Ns:
        for S in Ss:
            for st in sts:
                best = None
                for F in np.arange(0.06, 0.1701, 0.01):
                    for m0f in (0.0, 0.3, 0.6):
                        for lift in (0.06, 0.09):
                            P = RP(N=N, S=S, st=st, F=float(F), lift=lift, m0f=m0f, A=A)
                            d0 = min_d0(P, arm, anchor, target)
                            if d0 is None:
                                continue
                            g_c = 0.5 * (1 + math.cos(2 * math.pi * (0 - P.t_low) / P.H))
                            drop_c = d0 + A * g_c
                            if best is None or drop_c < best["drop_contact"]:
                                best = dict(N=N, S=S, st=st, F=round(float(F), 3), m0f=m0f, lift=lift, d0=round(d0, 4),
                                            drop_contact=round(drop_c, 4), drop_trough=round(d0 + A, 4), drop_peak=round(d0, 4))
                res.append(best)
    clear_pose(arm)
    return res
