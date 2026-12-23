# tento_v2_A13_01_victory.py - A13 fase 1: C7 (rebote del carcaj en `probe`) y clip `victory` de Tento v2. Blender 5.3. Yumiko Abad (animador).
#   exec(open(r"./art/source/3d/characters/_scripts/tento_v2_A13_01_victory.py", encoding="utf-8").read())
#   build_probe(); quiver_table()      # C7: probe con carcaj (3 claves Bezier f3/f4/f9) y tabla de giro local f3-f9
#   build_victory(); save()            # victory (36 f, no bucle)
#   strips13()                         # tiras T-021.A11_probe.png y T-021.A13_victory.png
import bpy, math
import numpy as np
from mathutils import Vector, Matrix

exec(open(r"./art/source/3d/characters/_scripts/tento_v2_A11_02_clips.py", encoding="utf-8").read())

# --- C7: carcaj en `probe` -------------------------------------------------------------------------------------------
# 3 claves Bezier en `quiver`: f3 = 0 (toc), f4 = pico, f9 = 0. La curva Bezier (asas planas) da la caida f5-f8. Las banderitas
# repiten la curva con 1 f de retraso y sus multiplicadores (los mismos que en `flag`).
Q_PEAK = 3.8
FLAG_MUL = (0.8, -0.65, 0.5)


def q_curve(f, f0, f1, f2, peak):
    """Valor de la curva de 3 claves (f0=0, f1=peak, f2=0) con Bezier de asas planas (smoothstep a cada tramo)."""
    if f <= f0 or f >= f2:
        return 0.0
    sm = lambda u: u * u * (3 - 2 * u)
    if f <= f1:
        return peak * sm((f - f0) / float(f1 - f0))
    return peak * (1 - sm((f - f1) / float(f2 - f1)))


def probe_extra13(st, f):
    st = probe_extra(st, f)
    q = q_curve(f, 3, 4, 9, Q_PEAK)
    st["quiver"] = (q, 0.0)
    qf = q_curve(f, 4, 5, 10, Q_PEAK)
    st["flags"] = tuple((qf * m, 0.0) for m in FLAG_MUL)
    return st


def _prune(act, bone_prefixes, keep):
    """Deja solo las claves `keep` (frames) en las curvas de los huesos dados."""
    n = 0
    for fc in fcurves_of(act):
        if any(('pose.bones["%s"]' % b) in fc.data_path for b in bone_prefixes):
            kps = list(fc.keyframe_points)
            for kp in reversed(kps):
                if int(round(kp.co[0])) not in keep:
                    fc.keyframe_points.remove(kp)
                    n += 1
            fc.update()
    return n


def build_probe():
    info = _build("probe", probe_keys(), probe_extra13, marks=(("impact", 3),))
    act = bpy.data.actions["probe"]
    _prune(act, ["quiver"], (3, 4, 9))
    _prune(act, ["flag_1", "flag_2", "flag_3"], (4, 5, 10))
    for fc in fcurves_of(act):
        for kp in fc.keyframe_points:
            kp.interpolation = "BEZIER"
            kp.handle_left_type = kp.handle_right_type = "AUTO_CLAMPED"
        fc.update()
    arm_obj().animation_data.action = None; clear_pose()
    return info


def quiver_table(act="probe", frames=range(2, 11)):
    return quiver_local(act, frames)


# --- victory (36 f, no bucle) -----------------------------------------------------------------------------------------
# f0 idle | f1-2 agacha (anticipacion) | f3-5 sube la vara | f6 arriba, de puntillas, columna atras | f7-8 baja rapido
# f9 GOLPE 1 (punta al suelo, cuerpo -2 cm) | f10-13 rebote y asienta | f14 vara a media altura | f16 carga 2 (mas alta)
# f17 baja | f18 GOLPE 2 (cuerpo -4 cm, remate BACK) | f19-23 rebote | f24 pecho fuera + palmada al pecho (f26) | f30 pecho al maximo
# | f36 de pie estable, vara de pie (= pose idle de vara), pecho fuera, hocico en 0.
# Convencion: pecho fuera = Spine/Chest en -x (inclinar hacia delante = +x). Los "+8..10 grados" del plan son este arco, en negativo.
TIP0 = tuple(IDLE_TIP)


def K13(tz=0.0, tp=0.0, **kw):
    """K() con piernas de puntillas (tz = sube el tobillo en m, tp = cabeceo del pie en grados) en todas las claves (legs nunca None)."""
    kw["legs"] = ankles(dz=(tz, tz), pitch=(tp, tp))
    return K(**kw)


def victory_keys():
    D_IDLE = tuple(IDLE_ST["d"])
    LA_UP = dict(w=(0.15, -0.05, 0.15), n=(0.3, 0.0, 1.0), yaw=100.0, pole=(0.6, 1.0, 0.4))     # pala izquierda arriba y afuera (balance)
    LA_UP2 = dict(w=(0.16, -0.04, 0.19), n=(0.3, 0.0, 1.0), yaw=100.0, pole=(0.6, 1.0, 0.4))
    LA_DN = dict(w=VICT_DN_W, n=(0.2, 0.0, 1.0), yaw=100.0, pole=(0.6, 1.0, 0.2))     # la pala baja atras con el golpe
    LA_MID = dict(w=(0.11, -0.10, 0.02), n=(0.2, -0.2, 1.0), yaw=100.0, pole=(0.6, 1.0, 0.3))
    LA_CH = dict(w=VICT_CHEST_W, n=VICT_CHEST_N, yaw=100.0, pole=(1.0, 0.8, 0.0))        # pala izquierda en la cadera, en jarras (f26-27)
    LA_AWAY = dict(w=(0.18, -0.04, -0.13), n=VICT_CHEST_N, yaw=100.0, pole=(1.0, 0.8, 0.0))   # camino hacia la cadera (por fuera del chaleco)
    LA_REC = dict(w=(0.17, 0.03, -0.12), n=(0.2, 0.0, 1.0), yaw=100.0, pole=(0.6, 1.0, 0.2))    # recogida tras el golpe (por fuera del chaleco)
    ks = []
    ks.append((0, globals().get("IDLE_F0") or K13(), "smooth"))     # A13 fase 2: f0 = pose de `idle` f0 (el script de idle define IDLE_F0)
    ks.append((2, K13(off=(0, 0, -0.04), spine=(8, 0, 0), chest=(4, 0, 0), head=(-2, 0, 0), snout=1,
                      d=(-0.13, -0.09, -0.20), T=TIP0), "smooth"))
    ks.append((4, K13(off=(0, 0, 0.0), tz=0.012, tp=10, spine=(-2, 0, 0), chest=(-2, 0, 0), head=(-3, 0, 0),
                      d=(-0.12, -0.05, 0.04), T=(-0.34, -0.22, 0.28), Lik=LA_MID, Lw=0.7), "smooth"))
    ks.append((6, K13(off=(0, 0, 0.014), tz=0.03, tp=24, spine=(-5, 0, 0), chest=(-4, 0, 0), head=(-8, 0, 0), snout=-2,
                      d=(-0.08, -0.06, 0.20), T=(-0.40, -0.06, 0.47), Lik=LA_UP, Lw=1.0), "out"))     # A13 V1: vara en alto (84 grados), no lanza
    ks.append((7, K13(off=(0, 0, 0.0), tz=0.012, tp=10, spine=(4, 0, 0), chest=(2, 0, 0), head=(-2, 0, 0),
                      d=(-0.11, -0.12, 0.05), T=(-0.33, -0.40, 0.26), Lik=LA_MID, Lw=0.8), "in"))
    ks.append((8, K13(off=(0, 0, -0.012), spine=(9, 0, 0), chest=(5, 0, 0), head=(4, 0, 0), snout=3,
                      d=(-0.12, -0.15, -0.06), T=(-0.34, -0.44, 0.05), Lik=LA_DN, Lw=0.9), "in"))
    ks.append((9, K13(off=(0, 0, -0.02), spine=(12, 0, 0), chest=(6, 0, 0), head=(9, 0, 0), snout=6,
                      d=(-0.12, -0.17, -0.12), T=(-0.34, -0.46, -0.015), Lik=LA_DN, Lw=1.0), "in"))
    ks.append((11, K13(off=(0, 0, -0.008), spine=(5, 0, 0), chest=(3, 0, 0), head=(3, 0, 0), snout=2,
                       d=(-0.12, -0.13, -0.09), T=(-0.34, -0.46, -0.015), Lik=LA_REC, Lw=0.6), "out"))
    ks.append((13, K13(off=(0, 0, 0.0), spine=(1, 0, 0), chest=(0, 0, 0), head=(-1, 0, 0),
                       d=(-0.12, -0.10, -0.06), T=(-0.34, -0.46, -0.015), Lw=0.2), "smooth"))
    ks.append((14, K13(off=(0, 0, 0.004), tz=0.008, tp=6, spine=(-2, 0, 0), chest=(-1, 0, 0), head=(-3, 0, 0),
                       d=(-0.11, -0.06, 0.02), T=(-0.34, -0.30, 0.20), Lik=LA_MID, Lw=0.5), "smooth"))
    ks.append((16, K13(off=(0, 0, 0.02), tz=0.038, tp=28, spine=(-7, 0, 0), chest=(-5, 0, 0), head=(-10, 0, 0), snout=-3,
                       d=(-0.06, -0.06, 0.23), T=(-0.38, -0.07, 0.58), Lik=LA_UP2, Lw=1.0), "out"))     # A13 V1: carga 2 mas alta
    ks.append((17, K13(off=(0, 0, 0.0), tz=0.012, tp=10, spine=(5, 0, 0), chest=(3, 0, 0), head=(-2, 0, 0),
                       d=(-0.11, -0.13, 0.05), T=(-0.33, -0.44, 0.30), Lik=LA_MID, Lw=0.8), "in"))
    ks.append((18, K13(off=(0, 0, -0.04), spine=(17, 0, 0), chest=(8, 0, 0), head=(11, 0, 0), snout=8,
                       d=(-0.12, -0.18, -0.15), T=(-0.34, -0.52, -0.015), Lik=LA_DN, Lw=1.0), "in"))
    ks.append((20, K13(off=(0, 0, 0.012), spine=(0, 0, 0), chest=(-2, 0, 0), head=(-2, 0, 0), snout=1,
                       d=(-0.12, -0.12, -0.10), T=(-0.34, -0.52, -0.015), Lik=LA_REC, Lw=0.6), "back"))
    ks.append((22, K13(off=(0, 0, -0.006), spine=(-1, 0, 0), chest=(-3, 0, 0), head=(-3, 0, 0), snout=0,
                       d=(-0.12, -0.10, -0.10), T=(-0.34, -0.52, -0.015), Lik=LA_REC, Lw=0.6), "smooth"))
    ks.append((23, K13(off=(0, 0, 0.0), spine=(-2, 0, 0), chest=(-4, 0, 0), head=(-5, 0, 0),
                       d=(-0.12, -0.08, -0.12), T=(-0.345, -0.27, 0.08), Lik=LA_AWAY, Lw=1.0), "smooth"))
    ks.append((24, K13(off=(0, 0, 0.0), spine=(-3.5, 0, 0), chest=(-4.5, 0, 0), head=(-6, 0, 0),
                       d=D_OUT, T=TIP0, Lik=LA_AWAY, Lw=1.0), "smooth"))
    ks.append((26, K13(off=(0, 0, 0.004), spine=(-3.5, 0, 0), chest=(-5, 0, 0), head=(-6, 0, 0),
                       d=D_OUT, T=TIP0, Lik=LA_CH, Lw=1.0), "out"))
    ks.append((27, K13(off=(0, 0, 0.0), spine=(-3.5, 0, 0), chest=(-5, 0, 0), head=(-6, 0, 0),
                       d=D_OUT, T=TIP0, Lik=LA_CH, Lw=1.0), "smooth"))
    ks.append((29, K13(off=(0, 0, 0.004), spine=(-3.5, 0, 0), chest=(-5, 0, 0), head=(-6.5, 0, 0),
                       d=D_OUT, T=TIP0, Lik=LA_CH, Lw=1.0), "smooth"))
    ks.append((30, K13(off=(0, 0, 0.004), spine=(-4, 0, 0), chest=(-5.2, 0, 0), head=(-6.8, 0, 0),
                       d=D_OUT, T=TIP0, Lik=LA_AWAY, Lw=1.0), "smooth"))      # A13 V3: sale de la jarra por fuera del chaleco, aun con IK
    ks.append((31, K13(off=(0, 0, 0.004), spine=(-4.5, 0, 0), chest=(-5.5, 0, 0), head=(-7, 0, 0),
                       d=D_OUT, T=TIP0, Lik=LA_AWAY, Lw=0.0), "smooth"))
    ks.append((36, K13(off=(0, 0, 0.0), spine=(-4.5, 0, 0), chest=(-5.5, 0, 0), head=(-7, 0, 0),
                       d=D_OUT, T=TIP0, Lw=0.0), "smooth"))
    return ks


VICT_CHEST_W = (0.165, 0.0, -0.18)    # en jarras (la palmada al pecho cruzaba el torso: A13 la cambia por la pala en la cadera)
VICT_CHEST_N = (-0.8, 0.3, 0.0)
VICT_DN_W = (0.14, 0.08, -0.17)
D_OUT = (-0.14, -0.095, -0.172)       # agarre con la mano 1 cm hacia fuera: el pecho fuera empuja el chaleco contra la mano

# carcaj: giro local tras cada golpe (1-2 f despues; mas fuerte en el 2o) y tras el tope de la subida; banderitas 1 f mas tarde
VQ = {7: -1.5, 8: 0.0, 10: 5.0, 11: -2.5, 12: 1.2, 13: -0.4, 17: -2.0, 18: 0.0, 19: 6.0, 20: 9.0, 21: -4.5, 22: 2.2, 23: -1.0, 24: 0.4}


def victory_extra(st, f):
    # hocico: meneo suave f24-36 (periodo 12 f, 0 en f36), mas bigotes
    snout = st["snout"]; wh = 0.0
    if f >= 24:
        env = min(1.0, (f - 24) / 4.0) * (1.0 if f < 33 else (36 - f) / 3.0)
        snout += 4.5 * env * math.sin(2 * math.pi * (f - 24) / 12.0)
        wh = 3.0 * env * math.sin(2 * math.pi * (f - 25) / 12.0)
    st["snout"] = snout; st["whisker"] = wh
    q = VQ.get(f, 0.0)
    if f in (9, 10, 18) and f not in VQ:
        q = 0.0
    st["quiver"] = (q, 0.0)
    qf = VQ.get(f - 1, 0.0)
    st["flags"] = tuple((qf * m, 0.0) for m in FLAG_MUL)
    return st


def build_victory():
    return _build("victory", victory_keys(), victory_extra, n=36, marks=(("hit", 9), ("hit", 18)))


def _inside(bt, p):
    dirs = (Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1)), Vector((-1, 0, 0)), Vector((0, -1, 0)), Vector((0, 0, -1)))
    odd = 0
    for dr in dirs:
        q = p.copy(); n = 0
        for _ in range(8):
            hit, _n, _i, _d = bt.ray_cast(q, dr)
            if hit is None:
                break
            n += 1; q = hit + dr * 1e-5
        odd += n % 2
    return odd >= 4


def _torso_bvh():
    """BVH del torso del cuerpo (caras cuyos vertices pesan sobre todo a Hips/Spine/Chest) en la pose actual."""
    o = bpy.data.objects["tento_body"]
    names = {vg.index: vg.name for vg in o.vertex_groups}
    tors = set()
    for v in o.data.vertices:
        if v.groups:
            g = max(v.groups, key=lambda x: x.weight)
            if names.get(g.group) in ("Hips", "Spine", "Chest", "Neck", "Head"):
                tors.add(v.index)
    ev = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = ev.to_mesh()
    vs = [o.matrix_world @ v.co for v in me.vertices]
    ps = [tuple(p.vertices) for p in me.polygons if all(i in tors for i in p.vertices)]
    ev.to_mesh_clear()
    return BVHTree.FromPolygons(vs, ps)


def penetration(act="victory", frames=range(37)):
    """Por frame: (min hueco en cm, vertices dentro) de las garras L/R y los dedos R contra el torso, el chaleco, el carcaj y el casco;
    y puntos de los huesos del brazo (codo, muneca, mano) dentro del torso o del chaleco. Hueco negativo no aplica (solo distancia)."""
    arm = arm_obj(); arm.animation_data.action = bpy.data.actions[act]
    out = {}
    for f in frames:
        bpy.context.scene.frame_set(f)
        out[f] = pen_now()
    arm.animation_data.action = None; clear_pose(arm)
    return out


def pen_now():
    """Mismas medidas que `penetration` con la pose actual."""
    arm = arm_obj()
    if True:
        bt_t = _torso_bvh()
        tg = {"torso": bt_t}
        for n, key in (("tento_vest", "vest"), ("tento_quiver", "quiver"), ("tento_helmet", "helmet")):
            v, p, o = _wmesh(n); tg[key] = BVHTree.FromPolygons(v, p); o.to_mesh_clear()
        res = {}
        pts = []
        for bn in ("RightLowerArm", "RightHand", "LeftLowerArm", "LeftHand"):
            pb = arm.pose.bones[bn]
            for t in (0.0, 0.5, 1.0):
                pts.append(arm.matrix_world @ (pb.head * (1 - t) + pb.tail * t))
        for cn in ("tento_claws.L", "tento_claws.R", "tento_fingers.R"):
            cv, _, co = _wmesh(cn); co.to_mesh_clear()
            for key, bt in tg.items():
                dmin, ins = 1e9, 0
                for v in cv:
                    loc, nrm, idx, d = bt.find_nearest(v)
                    dmin = min(dmin, d)
                    if d < 0.03 and _inside(bt, v):
                        ins += 1
                res[cn[6:] + ">" + key] = (round(dmin * 100, 2), ins)
        res["bones>torso"] = sum(_inside(tg["torso"], p) for p in pts)
        res["bones>vest"] = sum(_inside(tg["vest"], p) for p in pts)
        return res


def gap_sub(act="victory", f0=22.0, f1=32.0, step=0.5):
    """A13 V3: por (sub)frame, (hueco min en cm de garra izq. a chaleco/torso, vertices dentro). Mide la accion ya horneada (interpolacion de Blender)."""
    arm = arm_obj(); arm.animation_data.action = bpy.data.actions[act]
    out = {}; f = f0
    while f <= f1 + 1e-6:
        bpy.context.scene.frame_set(int(f), subframe=f - int(f))
        r = pen_now()
        out[f] = (min(r["claws.L>vest"][0], r["claws.L>torso"][0]), r["claws.L>vest"][1] + r["claws.L>torso"][1])
        f += step
    arm.animation_data.action = None; clear_pose(arm)
    return out


def stick_angles(act="victory", frames=(6, 16)):
    """A13 V1: por frame (elevacion del eje de la vara sobre la horizontal en grados, inclinacion de la parte alta hacia delante en grados (- = atras), z de la punta de abajo, z de la mano)."""
    arm = arm_obj(); arm.animation_data.action = bpy.data.actions[act]
    out = {}
    for f in frames:
        bpy.context.scene.frame_set(f)
        tip, cap = stick_tip_cap(); d = cap - tip
        out[f] = (round(math.degrees(math.atan2(d.z, math.hypot(d.x, d.y))), 1), round(math.degrees(math.atan2(-d.y, d.z)), 1),
                  round(tip.z, 3), round((arm.matrix_world @ arm.pose.bones["RightHand"].head).z, 3))
    arm.animation_data.action = None; clear_pose(arm)
    return out


def show_v(f):
    arm = arm_obj(); arm.animation_data.action = None; clear_pose(arm)
    st = victory_extra(frame_state(victory_keys(), f), f)
    return pose_state(st)
