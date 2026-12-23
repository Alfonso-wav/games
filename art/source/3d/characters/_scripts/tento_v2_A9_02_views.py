# tento_v2_A9_02_views.py - capturas de entrega de T-021.A9 (modelo de detalle con rig). Blender 5.3. Yumiko Abad (animador).
#   exec(open(r"./art/source/3d/characters/_scripts/tento_v2_A9_02_views.py", encoding="utf-8").read())
#   poses_a9()        # PREV/T-021.A9_pose_<n>_<nombre>.png : frente, 3/4 trasero, camara de juego, chaleco 3/4 trasero izquierdo y derecho
#   walk_run_a9()     # PREV/T-021.A9_walk.png, T-021.A9_run.png : tiras (juego, 3/4 trasero, perfil) con numero de frame y FOOTSTEP
#   hem_sheet_a9()    # PREV/T-021.A9_hem_idle_walk_run.png : primeros planos 3/4 trasero del chaleco en idle, walk y run (frames peores)
#   cleanup_tmp()     # borra PREV/_tmp
import bpy, os
import numpy as np

exec(open(r"./art/source/3d/characters/_scripts/tento_v2_A9_01_hem.py", encoding="utf-8").read())

VIEWS["hemL"] = ((1.0, 1.2, 0.6), (0, 0, 0.4), 50)
VIEWS["hemR"] = ((-1.0, 1.2, 0.6), (0, 0, 0.4), 50)
VIEWS["sideL"] = ((3.4, 0, 0.9), (0, 0, 0.65), 50)
IDLE = "idle_grip"


def _frame_of(act):
    return 0


def poses_a9(size=300):
    _setup()
    out = []
    for i, n in enumerate(POSE_ORDER, 1):
        load_pose(n)
        panels = []
        for v in ("front", "back34", "game", "hemL", "hemR"):
            p = "%s/a9_%s_%s.png" % (TMP, n, v)
            _shoot(v, p, size)
            panels.append(load_img(p))
        sheet = np.concatenate(panels, axis=1)
        draw_text(sheet, "%d" % i, 4, 4, scale=4)
        dst = "%s/T-021.A9_pose_%d_%s.png" % (PREV, i, n)
        save_img(sheet, dst)
        out.append(dst)
    arm_obj().animation_data.action = None
    clear_pose()
    return out


def walk_run_a9(size=210, rsize=200):
    _setup()
    rows = []
    for v in ("game", "back34"):
        for fr in (range(0, 9), range(9, 18)):
            rows.append(np.concatenate([tile("walk", f, v, size, mark=(f in (0, 9))) for f in fr], axis=1))
    w = PREV + "/T-021.A9_walk.png"
    save_img(np.concatenate(rows, axis=0), w)
    rows = []
    for v in ("game", "back34", "sideL"):
        rows.append(np.concatenate([tile("run", f, v, rsize, mark=(f in (0, 5))) for f in range(10)], axis=1))
    r = PREV + "/T-021.A9_run.png"
    save_img(np.concatenate(rows, axis=0), r)
    arm_obj().animation_data.action = None
    clear_pose()
    return w, r


def hem_sheet_a9(size=240, walk_f=(0, 4, 7, 12, 16), run_f=(1, 3, 5, 7, 8)):
    """Fila 1 vista izquierda-trasera y fila 2 derecha-trasera. Columnas: idle, walk (frames), run (frames)."""
    _setup()
    cols = [(IDLE, 0)] + [("walk", f) for f in walk_f] + [("run", f) for f in run_f]
    rows = []
    for v in ("hemL", "hemR"):
        rows.append(np.concatenate([tile(a, f, v, size, label=("idle" if a == IDLE else "%s%d" % (a[0], f))) if False else tile(a, f, v, size, label=("i" if a == IDLE else ("f%d" % f))) for a, f in cols], axis=1))
    dst = PREV + "/T-021.A9_hem_idle_walk_run.png"
    save_img(np.concatenate(rows, axis=0), dst)
    arm_obj().animation_data.action = None
    clear_pose()
    return dst


def cleanup_tmp():
    import shutil
    if os.path.isdir(TMP):
        shutil.rmtree(TMP)
