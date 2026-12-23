# tento_v2_A4c_02_build.py - T-021.A4c: reconstruye `walk` (W1) y `run` (R1, R2) con el arreglo de IK y genera lamina R4 y GIF.
#   exec(open(r"./art/source/3d/characters/_scripts/tento_v2_A4c_02_build.py", encoding="utf-8").read())
#   rebuild_all()        # walk + run, continuidad de cuaternion, saltos entre claves; guarda el .blend
#   compare_sheet_r4()   # T-021.A4_walk_vs_run.png: walk f1,f5 / run f1,f3 / run f4,f9 (vuelo) en game, back34 y sideL
#   clip_gif("run")      # T-021.A4_run_game.gif
# Valores finales: WALK_TUNE hip_dx 0.014 (W1); RUN_TUNE roll 2.5, hip_dx 0.012 (R2); R1 hold 0.25, lift_extra 0.05, back 0.04; run lift 0.075.
exec(open(r"./art/source/3d/characters/_scripts/tento_v2_A4c_01_fix.py", encoding="utf-8").read())

R1.update(hold=0.25, lift_extra=0.05, back=0.04)
WALK_TUNE["hip_dx"] = 0.014
RUN_TUNE.update(roll=2.5, hip_dx=0.012)


def rebuild_all(save=True):
    sc = bpy.context.scene
    p = dict(sc["walk_params"]); r = dict(sc["run_params"])
    build_walk(N=int(p["N"]), S=p["S"], name="walk", tune=False, AF=(p["A"], p["F"])); add_cycles("walk")
    out = {"walk_fix": fix_quat("walk"), "walk_jumps": key_jumps("walk")}
    build_run(tune=False, A=r["A"], d0=r["d0"], F=r["F"], m0f=r["m0f"], lift=0.075)
    out.update(run_fix=fix_quat("run"), run_jumps=key_jumps("run"))
    arm_obj().animation_data.action = None; clear_pose()
    if save:
        bpy.ops.wm.save_mainfile()
    return out


def compare_sheet_r4(size=260):
    _setup()
    spec = (("walk", (1, 5)), ("run", (1, 3)), ("run", (4, 9)))
    rows = []
    for act, frames in spec:
        row = []
        for v in ("game", "back34", "sideL"):
            for f in frames:
                row.append(tile(act, f, v, size))
        rows.append(np.concatenate(row, axis=1))
    dst = PREV + "/T-021.A4_walk_vs_run.png"
    save_img(np.concatenate(rows, axis=0), dst)
    arm_obj().animation_data.action = None; clear_pose()
    return dst
