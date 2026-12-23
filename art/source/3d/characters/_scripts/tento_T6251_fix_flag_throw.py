"""T-625.1 (Paco): arregla el latigazo del baston en la accion `flag_throw` (RightUpperArm/LowerArm/Hand).
Causa: un key espiga en f6 (RightUpperArm gira 144 y 125 grados entre keys vecinos que solo distan 24 grados entre si)
+ cuaterniones q/-q + barridos largos. Aqui: muestrea cada hueso por frame, continuidad de hemisferio, quita espigas
(slerp de los vecinos), limita el paso angular por frame (relajacion suave, anclas f0/f7 release/f15) y re-keyea a Bezier
auto-clamped en TODOS los frames. Duracion (16 f), marcadores grab f3 / release f7 y la bandera no se tocan.
Reentrante: sobre un clip ya arreglado no cambia nada (sin espigas, pasos <= limite, mismo re-keyeo).
Uso: blender -b <base.blend> --python este.py -- [--save] [--report ruta.json]
Sin --save no guarda (solo mide). Copia de seguridad: el llamador (o --save la crea *_pre_T6251.blend si no existe)."""
import bpy, math, sys, json, shutil, os
from mathutils import Quaternion, Vector

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
BONES = ("RightUpperArm", "RightLowerArm", "RightHand")
LIMIT = {"RightUpperArm": 30.0, "RightLowerArm": 30.0, "RightHand": 34.0}   # grados/frame a 30 fps (zona de alcance f0-f3: x1,5)
REACH_FRAMES = 4
REACH_MULT = 1.3
ANCHORS = (0, 7, 15)   # reposo, release (bandera sale en f7) y reposo final
NF = 16


def fcs(a):
    out = []
    for l in a.layers:
        for s in l.strips:
            for cb in s.channelbags:
                out += list(cb.fcurves)
    return out


def ang(a, b):
    return math.degrees(abs(a.dot(b)) >= 1 and 0 or 2 * math.acos(min(1.0, abs(a.dot(b)))))


def sample(fc4, f):
    q = Quaternion([fc4[i].evaluate(f) for i in range(4)])
    q.normalize()
    return q


def steps(Q):
    return [ang(Q[i], Q[i + 1]) for i in range(len(Q) - 1)]


def process(Q, limit, log):
    n = len(Q)
    Q = [q.copy() for q in Q]
    for i in range(1, n):   # hemisferio continuo
        if Q[i - 1].dot(Q[i]) < 0:
            Q[i].negate()
    for j in range(1, n - 1):   # espigas
        if ang(Q[j - 1], Q[j]) > 90 and ang(Q[j], Q[j + 1]) > 90 and ang(Q[j - 1], Q[j + 1]) < 60:
            log.append(f"espiga f{j}: {ang(Q[j-1],Q[j]):.0f}/{ang(Q[j],Q[j+1]):.0f} deg, vecinos a {ang(Q[j-1],Q[j+1]):.0f} -> slerp")
            Q[j] = Q[j - 1].slerp(Q[j + 1], 0.5)
    for it in range(4000):   # limite de paso (relajacion hacia el punto medio)
        worst = 0.0
        for j in range(1, n - 1):
            if j in ANCHORS:
                continue
            sp = ang(Q[j - 1], Q[j]); sn = ang(Q[j], Q[j + 1])
            lp = limit * (REACH_MULT if j - 1 < REACH_FRAMES else 1.0); ln = limit * (REACH_MULT if j < REACH_FRAMES else 1.0)
            ex = max(sp - lp, sn - ln)
            worst = max(worst, ex)
            if ex > 0.2:
                Q[j] = Q[j].slerp(Q[j - 1].slerp(Q[j + 1], 0.5), 0.3)
        if worst <= 0.2:
            break
    log.append(f"relajacion {it} iter, exceso final {worst:.2f} deg")
    for i in range(1, n):
        if Q[i - 1].dot(Q[i]) < 0:
            Q[i].negate()
    return Q


def rekey(fc4, Q):
    for i in range(4):
        fc = fc4[i]
        fc.keyframe_points.clear()
        fc.keyframe_points.add(len(Q))
        for f, kp in enumerate(fc.keyframe_points):
            kp.co = (float(f), Q[f][i])
            kp.interpolation = "BEZIER"
            kp.handle_left_type = kp.handle_right_type = "AUTO_CLAMPED"
        fc.update()


def tip_track(rig, act, sub=2):
    """Punta del baston (vertice de Tento_stick mas lejos de la mano en reposo) a sub muestras por frame (sub=2 -> 60 fps)."""
    sc = bpy.context.scene
    ob = bpy.data.objects["Tento_stick"]
    rig.animation_data.action = act; rig.animation_data.action_slot = act.slots[0]
    sc.frame_set(0); bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    me = ob.evaluated_get(dg).to_mesh()
    hand = rig.matrix_world @ rig.pose.bones["RightHand"].head
    idx = max(range(len(me.vertices)), key=lambda i: ((ob.matrix_world @ me.vertices[i].co) - hand).length)
    pts = []
    for k in range(0, (NF - 1) * sub + 1):
        sc.frame_set(k // sub, subframe=(k % sub) / sub); bpy.context.view_layer.update()
        dg = bpy.context.evaluated_depsgraph_get()
        e = ob.evaluated_get(dg); me = e.to_mesh()
        pts.append(e.matrix_world @ me.vertices[idx].co.copy()); e.to_mesh_clear()
    jumps = [(pts[i + 1] - pts[i]).length for i in range(len(pts) - 1)]
    return jumps, pts


def main():
    rig = bpy.data.objects["Tento_rig"]
    act = bpy.data.actions["flag_throw"]
    F = fcs(act)
    rep = {"bones": {}}
    j0, _ = tip_track(rig, act, 2)
    rep["tip_jump_max_before_m_at60fps"] = round(max(j0), 4)
    rep["tip_jump_argmax_before_frame"] = j0.index(max(j0)) / 2.0
    for bn in BONES:
        fc4 = sorted([f for f in F if f.data_path == f'pose.bones["{bn}"].rotation_quaternion'], key=lambda f: f.array_index)
        Q0 = [sample(fc4, f) for f in range(NF)]
        s0 = steps(Q0)
        log = []
        Q1 = process(Q0, LIMIT[bn], log)
        s1 = steps(Q1)
        rekey(fc4, Q1)
        rep["bones"][bn] = {"steps_before": [round(x) for x in s0], "steps_after": [round(x) for x in s1], "log": log,
                            "max_before": round(max(s0)), "max_after": round(max(s1), 1)}
        print("BONE", bn, json.dumps(rep["bones"][bn]))
    j1, pts = tip_track(rig, act, 2)
    rep["tip_jump_max_after_m_at60fps"] = round(max(j1), 4)
    rep["tip_jump_argmax_after_frame"] = j1.index(max(j1)) / 2.0
    rep["tip_jumps_after_60fps"] = [round(x, 3) for x in j1]
    rep["markers"] = [(m.name, m.frame) for m in act.pose_markers]
    rep["frame_range"] = list(act.frame_range)
    print("TIP before max", rep["tip_jump_max_before_m_at60fps"], "after max", rep["tip_jump_max_after_m_at60fps"])
    print("MARKERS", rep["markers"], "RANGE", rep["frame_range"])
    if "--report" in ARGS:
        json.dump(rep, open(ARGS[ARGS.index("--report") + 1], "w"), indent=1)
    if "--save" in ARGS:
        src = bpy.data.filepath
        bak = src.replace(".blend", "_pre_T6251.blend")
        if not os.path.exists(bak):
            shutil.copy(src, bak)
        bpy.ops.wm.save_mainfile()
        print("SAVED", src, "backup", bak)


main()
