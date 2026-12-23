# tento_v2_A4d_01_r5.py - T-021.A4d (Blender 5.3). Yumiko Abad (animador). R5: bote vertical de `run` (L-036).
#   exec(open(r"./art/source/3d/characters/_scripts/tento_v2_A4d_01_r5.py", encoding="utf-8").read())
#   m0 = measure()                       # medidas de la accion `run` actual (limites de la revision A4c)
#   apply_r5(up=0.03, dn=0.015)          # reconstruye `run` con R5 (hips Z: +up en f4/f9, -dn en f1/f6, suavizado entre claves); NO guarda
#   m1 = measure(); finish()             # finish: quita accion/pose y guarda el .blend (L-016)
# VALOR FINAL APLICADO: apply_r5(0.0185, 0.002) (lin 0, pw 1). Pedido +0.03/-0.015 -> el salto de espinilla pasaba de 60 grados (67.3) y el dobladillo de 3 cm (3.06);
#   +0.02/-0.01 daba 61.8 grados (espinilla, f2->f3); el maximo con salto <= 60 es +0.0185 / -0.002 (59.7 grados, f3->f4). Medidas en el informe T-021.A4d.
# R5: solo se suma a la traslacion Z de `Hips`; `root` intacto; periodo de 5 f, asi f0 = f10. Valor final aplicado: ver RUN_R5.
exec(open(r"./art/source/3d/characters/_scripts/tento_v2_A4c_02_build.py", encoding="utf-8").read())

RUN_R5 = dict(up=0.03, dn=0.015, lin=0.0, pw=1.0)      # lin: mezcla 0..1 lineal (1) / suavizada (0); pw > 1: la subida de f1 a f4 llega mas tarde


def _ss(u):
    u = min(1.0, max(0.0, u))
    return (1 - RUN_R5["lin"]) * u * u * (3 - 2 * u) + RUN_R5["lin"] * u


def r5_bump(t, up=None, dn=None):
    """Extra de altura de cadera (m): -dn en t=1 (y 6), +up en t=4 (y 9), suavizado (pendiente 0 en las claves), periodo 5 f."""
    up = RUN_R5["up"] if up is None else up
    dn = RUN_R5["dn"] if dn is None else dn
    tm = t % 5.0
    if 1.0 <= tm <= 4.0:
        return -dn + (up + dn) * _ss(((tm - 1.0) / 3.0) ** RUN_R5["pw"])
    if tm > 4.0:
        return up + (-dn - up) * _ss((tm - 4.0) / 2.0)
    return up + (-dn - up) * _ss((tm + 1.0) / 2.0)          # tm en [0, 1): de f4 (+up) a f6 (-dn), cruzando la costura


_orig_hips_z = run_hips_z


def run_hips_z(t, P):
    return _orig_hips_z(t, P) + r5_bump(t)


def jump_table(name="run", top=6):
    """Mayores giros entre claves consecutivas: (grados, hueso, 'fA->fB')."""
    act = bpy.data.actions[name]; rows = []
    for b, d in _quat_curves(act).items():
        n = len(d[0].keyframe_points)
        qs = [Quaternion([d[i].keyframe_points[k].co[1] for i in range(4)]) for k in range(n)]
        for k in range(1, n):
            ang = math.degrees(2 * math.acos(min(1.0, abs(qs[k - 1].dot(qs[k])))))
            rows.append((round(ang, 1), b, "f%d->f%d" % (int(d[0].keyframe_points[k - 1].co[0]), int(d[0].keyframe_points[k].co[0]))))
    rows.sort(reverse=True)
    return rows[:top]


def measure(name="run"):
    arm = arm_obj(); arm.animation_data.action = bpy.data.actions[name]
    rep = walk_report(name, "run_params")
    hem = hem_action(name)
    cl = action_claw_clearance(name)
    helm = bpy.data.objects["tento_helmet"]; hz, hipz = [], []
    for f in range(11):
        bpy.context.scene.frame_set(f)
        dg = bpy.context.evaluated_depsgraph_get()
        hz.append(round(float(_eval_obj_coords(helm, dg)[:, 2].mean()), 4))
        hipz.append(round(arm.pose.bones["Hips"].head.z, 4))
    return {"tip_z": rep["tip_z"], "lean_fwd": rep["lean_fwd"], "width": rep["width"], "width_body_arms": rep["width_body_arms"], "radius_noflag": rep["radius_noflag"],
            "slip": rep["foot_slip_m"], "min_foot_z": rep["min_foot_z"], "loop_diff": rep["loop_max_diff"],
            "hem_max_cm": max(hem.values()), "hem_by_f": hem, "claw_min": min(min(v.values()) for v in cl.values()),
            "jumps": jump_table(name), "keyjumps": key_jumps(name), "helmet_z": hz, "hips_z": hipz}


def apply_r5(up=0.03, dn=0.015, lin=0.0, pw=1.0):
    RUN_R5.update(up=up, dn=dn, lin=lin, pw=pw)
    r = dict(bpy.context.scene["run_params"])
    build_run(tune=False, A=r["A"], d0=r["d0"], F=r["F"], m0f=r["m0f"], lift=0.075)
    out = {"run_fix": fix_quat("run"), "run_jumps": key_jumps("run")}
    bpy.context.scene["run_r5"] = {"up": up, "dn": dn, "lin": lin, "pw": pw}
    return out


def finish():
    arm_obj().animation_data.action = None; clear_pose()
    bpy.ops.wm.save_mainfile()
    return bpy.data.filepath
