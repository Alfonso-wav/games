"""T-273.2: clips chip_take (15 f) y chip_mount (18 f) de Orox v3, MANO IZQUIERDA (plan B: la derecha no llega a socket_belt_L).
Reentrante: borra y recrea las acciones. Uso: blender -b orox_v3.blend --python este.py  (guarda el .blend; hace copia previa aparte)."""
import math, json, bpy
from mathutils import Vector, Matrix, Quaternion

OUT = "./art/source/3d/_previews/T-273.2_chip_clips_check.json"
sc = bpy.context.scene
sc.render.fps, sc.render.fps_base = 30, 1.0
arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
pb = arm.pose.bones
dg = bpy.context.evaluated_depsgraph_get
for n in ("chip_take", "chip_mount"):
    if n in bpy.data.actions:
        bpy.data.actions.remove(bpy.data.actions[n])
arm.animation_data_create()
idle = bpy.data.actions.get("idle")

def reset():
    for b in pb:
        b.rotation_mode = "QUATERNION"
        b.location = (0, 0, 0); b.rotation_quaternion = (1, 0, 0, 0); b.scale = (1, 1, 1)
    bpy.context.view_layer.update()

def rest_head(name):
    return arm.matrix_world @ arm.data.bones[name].head_local

def xform(name, M):  # M en espacio armature
    b = pb[name]
    b.matrix = M @ b.matrix
    bpy.context.view_layer.update()

def rot_about(name, axis, deg, pivot):
    R = Matrix.Rotation(math.radians(deg), 4, axis)
    xform(name, Matrix.Translation(pivot) @ R @ Matrix.Translation(-pivot))

def tip(name="hand_L"):
    """punto de agarre = mitad de la mano (donde va el chip)"""
    b = pb[name]
    return arm.matrix_world @ ((b.head + b.tail) * 0.5)

reset()
REST_TIP = tip()
# IK de ayuda
tgt = bpy.data.objects.new("_ik_t", None); pole = bpy.data.objects.new("_ik_p", None)
bpy.context.scene.collection.objects.link(tgt); bpy.context.scene.collection.objects.link(pole)
pole.location = (0.45, 0.15, 0.70)
c = pb["forearm_L"].constraints.new("IK")
c.target = tgt; c.pole_target = pole; c.chain_count = 2; c.use_tail = True

def solve_arm(G):
    """IK sobre la muneca (cola del antebrazo) para que el punto de agarre (mitad de la mano) caiga en G"""
    sh = arm.matrix_world @ pb["shoulder_L"].tail
    dirh = (G - sh).normalized()
    for _ in range(4):
        tgt.location = G - dirh * 0.045
        bpy.context.view_layer.update()
        ev = arm.evaluated_get(dg())
        M = {n: ev.pose.bones[n].matrix.copy() for n in ("upper_arm_L", "forearm_L")}
        c.enabled = False
        for n in ("upper_arm_L", "forearm_L"):
            pb[n].matrix = M[n]
            bpy.context.view_layer.update()
        h = pb["hand_L"]
        dirh = (h.tail - h.head).normalized()
        c.enabled = True

# pole_angle: el que deja el codo mas cerca del reposo
rest_elbow = rest_head("forearm_L")
best = None
for k in range(-18, 19):
    c.pole_angle = math.radians(k * 10)
    tgt.location = rest_head("hand_L"); bpy.context.view_layer.update()
    ev = arm.evaluated_get(dg())
    d = (ev.pose.bones["forearm_L"].head - rest_elbow).length
    if best is None or d < best[0]:
        best = (d, c.pole_angle)
c.pole_angle = best[1]
print("pole_angle", math.degrees(best[1]), "dist codo", best[0])

def S(a, b, t):
    t = max(0.0, min(1.0, t)); t = t * t * (3 - 2 * t); return a + (b - a) * t

def curve(wp, f):  # wp: {frame: valor}; interpola con smoothstep
    ks = sorted(wp)
    if f <= ks[0]: return wp[ks[0]]
    if f >= ks[-1]: return wp[ks[-1]]
    for a, b in zip(ks, ks[1:]):
        if a <= f <= b:
            return S(wp[a], wp[b], (f - a) / (b - a))

V = Vector
HOOK = V((0.20, -0.33, 0.75))   # hook_chip_slot virtual: delante del cuerpo, 0,75 m de altura (alcance maximo del brazo)
sock_head = rest_head("socket_belt_L"); sock_tail = arm.matrix_world @ arm.data.bones["socket_belt_L"].tail_local
NORM = (sock_tail - sock_head).normalized()
PORT = sock_head.copy()

TAKE = {0: REST_TIP, 3: V((0.22, -0.22, 0.66)), 6: HOOK + V((0, 0.025, 0)), 7: HOOK + V((0, -0.015, 0)), 8: HOOK.copy(),
        9: HOOK + V((0, 0.0, -0.018)), 10: V((0.20, -0.25, 0.71)), 11: V((0.19, -0.14, 0.70)), 12: V((0.19, -0.16, 0.69)),
        13: V((0.17, -0.12, 0.63)), 14: V((0.15, -0.06, 0.585))}
def pos_track(wp, f):
    ks = sorted(wp)
    if f <= ks[0]: return wp[ks[0]].copy()
    if f >= ks[-1]: return wp[ks[-1]].copy()
    for a, b in zip(ks, ks[1:]):
        if a <= f <= b:
            return wp[a].lerp(wp[b], (lambda t: t * t * (3 - 2 * t))((f - a) / (b - a)))

def p_off(d, lift=0.0): return PORT + NORM * d + V((0, 0, lift))
MOUNT = {0: TAKE[14], 5: p_off(0.13, 0.02), 6: p_off(0.09), 7: p_off(0.055), 8: p_off(0.03), 9: p_off(0.012), 10: p_off(0.004),
         11: p_off(-0.005), 12: p_off(0.0), 13: p_off(0.0025), 14: p_off(0.07, 0.01), 15: p_off(0.11, 0.0), 16: p_off(0.06, -0.01), 17: REST_TIP}

# parametros de torso/cabeza/hombro por clip
TK_HEADTILT = {0: 0, 3: -14, 8: -13, 11: -6, 13: 8, 14: 9}      # grados sobre X (neg = arriba)
TK_HEADBACK = {0: 0, 3: 0.025, 6: 0.028, 8: 0.02, 11: 0.0, 14: 0.0}  # retroceso en +Y (m)
TK_TORSO = {0: 0, 8: 0, 14: 4}
MT_TORSO = {0: 4, 5: 12, 11: 13, 12: 12.5, 14: 8, 17: 0}
MT_HEAD_YAW = {0: 0, 5: 9, 12: 10, 17: 0}
MT_HEADTILT = {0: 9, 5: 9, 12: 10, 17: 0}
MT_SHDROP = {0: 0, 10: 0, 11: 0.01, 12: 0.004, 14: 0, 17: 0}

def pose_frame(wp, f, torso, hback, htilt, hyaw, shdrop):
    reset()
    if torso(f):
        for n, w in (("spine", 0.5), ("chest", 0.5)):
            rot_about(n, "Z", torso(f) * w, rest_head(n))
    if htilt(f):
        rot_about("head", "X", htilt(f), rest_head("head"))
    if hyaw(f):
        rot_about("head", "Z", hyaw(f), rest_head("head"))
    if hback(f):
        xform("head", Matrix.Translation(V((0, hback(f), 0))))
    if shdrop(f):
        xform("shoulder_L", Matrix.Translation(V((0, 0, -shdrop(f)))))
    g = pos_track(wp, f)
    if (g - REST_TIP).length > 1e-6:   # pose base exacta sin IK (rotaciones identidad)
        solve_arm(g)
    return {b.name: (b.location.copy(), b.rotation_quaternion.copy()) for b in pb}

def build(name, wp, nframes, **kw):
    act = bpy.data.actions.new(name); arm.animation_data.action = act
    info = {}
    for f in range(nframes):
        st = pose_frame(wp, f, **kw)
        for b in pb:
            b.keyframe_insert("rotation_quaternion", frame=f, group=b.name)
            b.keyframe_insert("location", frame=f, group=b.name)
        info[f] = {"tip": tuple(round(x, 4) for x in tip()), "elbow": tuple(round(x, 3) for x in (arm.matrix_world @ pb["forearm_L"].head))}
        info[f]["_q"] = {k: v[1][:] for k, v in st.items()}
    for fc in act.fcurves if hasattr(act, "fcurves") else []:
        for kp in fc.keyframe_points: kp.interpolation = "LINEAR"
    act.use_fake_user = True
    act.use_frame_range = True; act.frame_start, act.frame_end = 0, nframes - 1
    return act, info

# pose del final de take = inicio de mount (cabeza/torso coherentes)
take_act, ti = build("chip_take", TAKE, 15,
    torso=lambda f: curve(TK_TORSO, f), hback=lambda f: curve(TK_HEADBACK, f), htilt=lambda f: curve(TK_HEADTILT, f),
    hyaw=lambda f: 0, shdrop=lambda f: 0)
mount_act, mi = build("chip_mount", MOUNT, 18,
    torso=lambda f: curve(MT_TORSO, f), hback=lambda f: 0, htilt=lambda f: curve(MT_HEADTILT, f),
    hyaw=lambda f: curve(MT_HEAD_YAW, f), shdrop=lambda f: curve(MT_SHDROP, f))

# limpieza
pb["forearm_L"].constraints.remove(c)
bpy.data.objects.remove(tgt); bpy.data.objects.remove(pole)
reset()
arm.animation_data.action = idle

# interpolacion lineal (Blender 5: capas/slots)
def lin(act):
    try:
        for layer in act.layers:
            for strip in layer.strips:
                for cb in strip.channelbags:
                    for fc in cb.fcurves:
                        for kp in fc.keyframe_points: kp.interpolation = "LINEAR"
    except Exception as e:
        print("lin", e)
lin(take_act); lin(mount_act)

d = lambda a, b: (V(a) - V(b)).length
res = {
 "pole_deg": math.degrees(best[1]),
 "take_f6_wrist_to_slot": d(ti[6]["tip"], HOOK), "take_f8_to_slot": d(ti[8]["tip"], HOOK),
 "take_retreat_f8_f12": d(ti[12]["tip"], ti[8]["tip"]),
 "take_f14_to_belt": d(ti[14]["tip"], PORT),
 "mount_f0_vs_take_f14": d(mi[0]["tip"], ti[14]["tip"]),
 "mount_f12_to_port": d(mi[12]["tip"], PORT), "mount_f13_to_port": d(mi[13]["tip"], PORT),
 "mount_f17_vs_rest": d(mi[17]["tip"], REST_TIP),
 "tips_take": {f: ti[f]["tip"] for f in ti}, "tips_mount": {f: mi[f]["tip"] for f in mi},
 "elbows_take": {f: ti[f]["elbow"] for f in ti}, "elbows_mount": {f: mi[f]["elbow"] for f in mi},
 "port": tuple(PORT), "norm": tuple(NORM), "rest_tip": tuple(REST_TIP),
}
json.dump(res, open(OUT, "w"), indent=1)
print(json.dumps({k: v for k, v in res.items() if not k.startswith(("tips", "elbows"))}, indent=1))
if "--save" in __import__("sys").argv or True:
    bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath, copy=False)
    print("saved", bpy.data.filepath)
