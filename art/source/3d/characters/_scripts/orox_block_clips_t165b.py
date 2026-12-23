# T-165b (retoque de tobillo: Pto walk 10->16, run 28->34 grados, Pc walk 0->2) sobre T-165 - clips idle / walk / run de Orox (30 fps, bucle exacto, IK de piernas por datos).
# Blender SIN interfaz, sobre la COPIA:
#   blender.exe -b art/source/3d/characters/orox_block_anim.blend --python orox_block_clips.py
# Guarda orox_block_anim.blend (acciones idle/walk/run, fake user) e imprime pies y velocidades medidas.
# Solo se keyean huesos de deformacion (sin sockets, sin ojos). Jerarquia intacta.
import bpy, math, sys, json
from mathutils import Matrix, Vector, Quaternion
exec(open(r"./tools/lib/blender/rig_humanoid_game.py", encoding="utf-8").read())  # pose_world
D = math.radians
FPS = 30
arm = bpy.data.objects["Orox_rig"]
B = arm.data.bones
I3 = Matrix.Identity(3)
def Rx(a): return Matrix.Rotation(a, 3, "X")
def Ry(a): return Matrix.Rotation(a, 3, "Y")
def Rz(a): return Matrix.Rotation(a, 3, "Z")
def sstep(x):
    x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)
H = {b.name: b.head_local.copy() for b in B}
ORDER = [b.name for b in B]
PARENT = {b.name: (b.parent.name if b.parent else None) for b in B}
KEYED = ["hips", "spine", "chest", "neck", "head", "shoulder_L", "shoulder_R", "upper_arm_L", "upper_arm_R",
         "forearm_L", "forearm_R", "hand_L", "hand_R", "thigh_L", "thigh_R", "shin_L", "shin_R", "foot_L", "foot_R",
         "toe_L", "toe_R"] + [f"tail_{s}_{i}" for s in "RL" for i in (1, 2, 3)]
for n in KEYED:
    assert n in H and B[n].use_deform, n
ANK = {s: H[f"foot_{s}"] for s in "LR"}
BALL = {s: H[f"toe_{s}"] for s in "LR"}          # punta del pie = bola del pie
FOOTV = {s: BALL[s] - ANK[s] for s in "LR"}       # tobillo -> bola (reposo)

def leg_ankle(s, hips_head, Rhip, a, b, g):
    """Tobillo para muslo abs Rz(g)Rx(a) y pierna abs Rz(g)Rx(b) (giro sobre el propio hueso)."""
    th = hips_head + Rhip @ (H[f"thigh_{s}"] - H["hips"])
    Rt, Rs = Rz(g) @ Rx(a), Rz(g) @ Rx(b)
    kn = th + Rt @ (H[f"shin_{s}"] - H[f"thigh_{s}"])
    return kn + Rs @ (ANK[s] - H[f"shin_{s}"])

def solve_leg(s, hips_head, Rhip, target, guess):
    x = list(guess)
    for _ in range(40):
        p = leg_ankle(s, hips_head, Rhip, *x)
        e = target - p
        if e.length < 1e-6: break
        J = Matrix().to_3x3(); J.zero()
        for j in range(3):
            y = list(x); y[j] += 1e-5
            col = (leg_ankle(s, hips_head, Rhip, *y) - p) / 1e-5
            for i in range(3): J[i][j] = col[i]
        try: dx = J.inverted() @ e
        except ValueError: break
        for j in range(3): x[j] += max(-0.3, min(0.3, dx[j]))
    p = leg_ankle(s, hips_head, Rhip, *x)
    return x, (target - p).length

def foot_traj(ph, duty, sh, lift, Pc, Pto):
    """ph 0..1 de la pierna. Devuelve (adelante fx, altura fz, cabeceo p heel-up) de la BOLA."""
    if ph < duty:
        t = ph / duty
        fx, fz = sh - 2 * sh * t, 0.0
        p = Pc * (1 - sstep(t / 0.35)) + Pto * sstep((t - 0.6) / 0.4)
    else:
        u = (ph - duty) / (1 - duty)
        e = sstep(u) if False else (3 * u * u - 2 * u ** 3)
        fx, fz = -sh + 2 * sh * e, lift * math.sin(math.pi * u)
        p = Pto + (Pc - Pto) * sstep(u)
    return fx, fz, p

def pose_frame(P, phi, guess):
    """Una pose del ciclo. P = parametros; devuelve (rot dict, head dict, guess nuevo, residuo)."""
    c, s2 = math.cos(2 * math.pi * phi), math.sin(2 * math.pi * phi)
    rel = {}
    duty, sh = P["duty"], P["sh"]
    # --- cadera
    sway = P["sway"] * math.cos(2 * math.pi * (phi - duty / 2))
    bobv = -P["bob"] * math.cos(4 * math.pi * (phi - duty / 2)) + P.get("bob2", 0) * math.sin(2 * math.pi * phi)
    hh = H["hips"] + Vector((sway, 0, P["drop"] + bobv))
    yaw = -P["yaw"] * c
    rel["hips"] = Rz(yaw) @ Ry(P.get("roll", 0) * c) @ Rx(0)
    # --- columna
    ch = P["chest_yaw"]
    rel["spine"] = Rz(0.5 * (ch + P["yaw"]) * c) @ Rx(D(P["lean"]) * 0.5 if False else P["lean"] * 0.5)
    rel["chest"] = Rz(0.5 * (ch + P["yaw"]) * c) @ Rx(P["lean"] * 0.5 + P.get("breath_x", 0) * P.get("_b", 0))
    rel["neck"] = Rx(-P["lean"] * 0.35)
    rel["head"] = Rz(-0.8 * ch * c + P.get("head_yaw", 0) * s2) @ Rx(-P["lean"] * 0.45 + P.get("head_pitch", 0))
    # --- piernas (objetivo = bola en el mundo)
    abs_ov, res = {}, 0.0
    newg = {}
    Rhip = rel["hips"]
    fxs = {}
    for s, sg, ph in (("L", 1, phi), ("R", -1, (phi + 0.5) % 1.0)):
        if P.get("planted"):
            fx, fz, p = 0.0, 0.0, 0.0
        else:
            fx, fz, p = foot_traj(ph, duty, sh, P["lift"], P["Pc"], P["Pto"])
        fxs[s] = fx
        ball = BALL[s] + Vector((0, -fx, fz))
        tgt = ball - Rx(p) @ FOOTV[s]
        x, r = solve_leg(s, hh, Rhip, tgt, guess[s])
        newg[s] = x; res = max(res, r)
        a, b, g = x
        abs_ov[f"thigh_{s}"] = Rz(g) @ Rx(a)
        abs_ov[f"shin_{s}"] = Rz(g) @ Rx(b)
        abs_ov[f"foot_{s}"] = Rz(P.get("toe_out", 0) * sg) @ Rx(p)
        abs_ov[f"toe_{s}"] = Rz(P.get("toe_out", 0) * sg)
    # --- brazos (relativos al pecho). Adelante = giro negativo en X.
    for s, k in (("L", P["armL_k"]), ("R", 1.0)):
        other = "R" if s == "L" else "L"
        sw = (fxs[other] / sh) * P["arm_swing"] * k
        fwd = P["arm_base"] + sw
        rel[f"shoulder_{s}"] = Ry((-1 if s == "L" else 1) * (P.get("sh_lift", 0) * P.get("_b", 0) + (0 if s == "R" else 0)))
        up = Rx(-fwd)
        if s == "L": up = Ry(P["armL_adduct"]) @ up
        else: up = Ry(-P.get("armR_out", 0)) @ up
        rel[f"upper_arm_{s}"] = up
        flex = P["elbow"] + P["elbow_k"] * max(0.0, fwd - P["arm_base"]) + (P["armL_elbow"] if s == "L" else 0)
        rel[f"forearm_{s}"] = Rx(-flex)
    # --- cola de la capucha: lag armonico por segmento
    for sd, am in (("R", 1.0), ("L", 1.25)):
        for i in (1, 2, 3):
            lag = P["tail_lag"] * i
            base = P["tail_base"] * (0.9 if i == 1 else 1.0 if i == 2 else 0.8)
            ax = base + P["tail_amp"] * am * (0.6 + 0.2 * i) * math.sin(2 * math.pi * P["tail_h"] * (phi - lag))
            az = P["tail_side"] * am * i * math.sin(2 * math.pi * (phi - lag) * P["tail_hs"] + (0.7 if sd == "L" else 0))
            rel[f"tail_{sd}_{i}"] = Rz(az) @ Rx(ax)
    # --- absolutos desde relativos
    A = {}
    for n in ORDER:
        par = A[PARENT[n]] if PARENT[n] else I3
        if n in abs_ov: A[n] = abs_ov[n]
        elif n in rel: A[n] = rel[n] @ par
        else: A[n] = par
    rot = {n: A[n] for n in ORDER if n in rel or n in abs_ov}
    return rot, {"hips": hh}, newg, res

def make_clip(name, P, N):
    act = bpy.data.actions.new(name); act.use_fake_user = True
    arm.animation_data_create(); arm.animation_data.action = act
    guess = {"L": [0, 0, 0], "R": [0, 0, 0]}
    # calentar el solver con el frame 0 un par de veces
    for _ in range(2): _, _, guess, _ = pose_frame(P, 0.0, guess)
    stored, worst = {}, 0.0
    prevq = {}
    ballpos = {s: [] for s in "LR"}
    for f in range(N + 1):
        phi = (f % N) / N
        rot, head, guess, res = pose_frame(P, phi, guess)
        worst = max(worst, res)
        pose_world(arm, rot, head, frame=f, keyframe=False)
        for n in KEYED:
            pb = arm.pose.bones[n]
            if f == N:
                q, loc = stored[0][n]
            else:
                q, loc = pb.rotation_quaternion.copy(), pb.location.copy()
                if n in prevq and prevq[n].dot(q) < 0: q = -q
            if f < N: prevq[n] = q
            stored.setdefault(f, {})[n] = (q, loc)
            pb.rotation_quaternion = q
            pb.keyframe_insert("rotation_quaternion", frame=f, group=n)
            if n == "hips":
                pb.location = loc; pb.keyframe_insert("location", frame=f, group=n)
    for fc in act.layers[0].strips[0].channelbags[0].fcurves if hasattr(act, "layers") else []:
        for kp in fc.keyframe_points: kp.interpolation = "LINEAR"
    act.use_frame_range = True; act.frame_start, act.frame_end = 0, N
    try: act.use_cyclic = True
    except Exception: pass
    return act, worst

GAITS = {
 "idle": dict(N=90, planted=True, duty=.6, sh=.1, lift=0, Pc=0, Pto=0, sway=.004, bob=0.0, bob2=0.0, drop=-0.02, yaw=0.0, chest_yaw=D(1.2),
              lean=D(2.0), head_yaw=D(3.0), head_pitch=D(-1), arm_swing=0.0, arm_base=D(5), armL_k=1, armL_adduct=D(6), armL_elbow=D(8), armR_out=D(2),
              elbow=D(14), elbow_k=0, tail_base=D(7), tail_amp=D(5), tail_lag=0.09, tail_h=1, tail_side=D(2.5), tail_hs=1),
 "walk": dict(N=16, duty=.62, sh=.16, lift=.055, Pc=D(2), Pto=D(16), sway=.012, bob=.008, drop=-.07, yaw=D(4), chest_yaw=D(5), lean=D(8),
              head_yaw=0, arm_swing=D(15), arm_base=D(6), armL_k=.5, armL_adduct=D(6), armL_elbow=D(12), armR_out=D(1),
              elbow=D(28), elbow_k=0.6, tail_base=D(10), tail_amp=D(7), tail_lag=0.07, tail_h=2, tail_side=D(2.5), tail_hs=1),
 "run":  dict(N=12, duty=.40, sh=.18, lift=.11, Pc=D(8), Pto=D(34), sway=.008, bob=.016, drop=-.085, yaw=D(6), chest_yaw=D(9), lean=D(18),
              head_yaw=0, arm_swing=D(38), arm_base=D(14), armL_k=.65, armL_adduct=D(5), armL_elbow=D(10), armR_out=D(0),
              elbow=D(62), elbow_k=0.5, tail_base=D(42), tail_amp=D(7), tail_lag=0.06, tail_h=2, tail_side=D(2), tail_hs=1),
}
def breath_hook():
    pass

def make_idle(N=90):
    """Idle con respiracion: se parametriza con _b por frame (hombros + pecho)."""
    P = dict(GAITS["idle"]); act = bpy.data.actions.new("idle"); act.use_fake_user = True
    arm.animation_data_create(); arm.animation_data.action = act
    guess = {"L": [0, 0, 0], "R": [0, 0, 0]}
    for _ in range(2): _, _, guess, _ = pose_frame(P, 0.0, guess)
    stored, prevq, worst = {}, {}, 0.0
    for f in range(N + 1):
        phi = (f % N) / N
        b = 0.5 - 0.5 * math.cos(2 * math.pi * (phi + 0.10 * math.sin(2 * math.pi * phi)))   # inhala ~45 %, exhala ~55 %
        P["_b"] = b; P["breath_x"] = D(-1.4); P["sh_lift"] = D(2.2)
        P["bob2"] = 0.0
        rot, head, guess, res = pose_frame(P, phi, guess)
        # el hombro izquierdo (defecto) sube algo menos
        worst = max(worst, res)
        pose_world(arm, rot, head, frame=f, keyframe=False)
        for n in KEYED:
            pb = arm.pose.bones[n]
            if f == N: q, loc = stored[0][n]
            else:
                q, loc = pb.rotation_quaternion.copy(), pb.location.copy()
                if n in prevq and prevq[n].dot(q) < 0: q = -q
                prevq[n] = q
            stored.setdefault(f, {})[n] = (q, loc)
            pb.rotation_quaternion = q; pb.keyframe_insert("rotation_quaternion", frame=f, group=n)
            if n == "hips": pb.location = loc; pb.keyframe_insert("location", frame=f, group=n)
    for fc in act.layers[0].strips[0].channelbags[0].fcurves:
        for kp in fc.keyframe_points: kp.interpolation = "LINEAR"
    act.use_frame_range = True; act.frame_start, act.frame_end = 0, N
    try: act.use_cyclic = True
    except Exception: pass
    return act, worst

def measure(act, N, P):
    """Pies sin patinar: con la accion evaluada de verdad (frame_set), bola de cada pie en apoyo."""
    arm.animation_data.action = act
    sc = bpy.context.scene
    out = {}
    pts = {s: {} for s in "LR"}
    for f in range(N + 1):
        sc.frame_set(f)
        for s in "LR":
            pts[s][f] = arm.pose.bones[f"toe_{s}"].head.copy()
    for s, off in (("L", 0.0), ("R", 0.5)):
        fr = [f for f in range(N) if ((f / N + off) % 1.0) < P["duty"] - 1e-9]
        # el apoyo puede cruzar el frame 0: reordenar
        if fr and 0 in fr and (N - 1) in fr:
            start = next(f for f in fr if (f - 1) % N not in fr)
            fr = [(start + i) % N for i in range(len(fr))]
        ys = []
        for i, f in enumerate(fr):
            p = pts[s][f]; ys.append((i, p))
        if len(ys) >= 2:
            i0, p0 = ys[0]; i1, p1 = ys[-1]
            vel = (p1 - p0) / (i1 - i0)                     # m por frame
            dev = max(((p - (p0 + vel * (i - i0))).length for i, p in ys))
            out[s] = {"frames": len(fr), "max_slip_mm": round(dev * 1000, 2), "speed_mps": round(-vel.y * FPS, 3), "lateral_mm": round(abs(vel.x) * 1000, 2)}
    out["min_ball_z_mm"] = round(min(p.z for s in "LR" for p in pts[s].values()) * 1000, 1)
    return out

if __name__ == "__main__" or True:
    sc = bpy.context.scene; sc.render.fps = FPS; sc.render.fps_base = 1.0
    for n in ("idle", "walk", "run"):
        if n in bpy.data.actions: bpy.data.actions.remove(bpy.data.actions[n])
    report = {}
    act_i, w = make_idle(); report["idle"] = {"residual_mm": round(w * 1000, 3)}
    for n in ("walk", "run"):
        P = GAITS[n]; act, w = make_clip(n, P, P["N"])
        report[n] = {"residual_mm": round(w * 1000, 3), "N": P["N"], "cycle_s": round(P["N"] / FPS, 3), "formula_v": round(2 * P["sh"] / (P["duty"] * P["N"] / FPS), 3)}
        report[n].update(measure(act, P["N"], P))
    # reposo + dejar idle asignada
    arm.animation_data.action = bpy.data.actions["idle"]
    sc.frame_start, sc.frame_end = 0, 90
    sc.frame_set(0)
    print("REPORT", json.dumps(report))
    bpy.ops.wm.save_as_mainfile(filepath=r"./art/source/3d/characters/orox_block_rig_t165b.blend")
    print("SAVED")
