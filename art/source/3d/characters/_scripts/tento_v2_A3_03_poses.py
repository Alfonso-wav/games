# tento_v2_A3_03_poses.py - las 6 poses extremas de Tento v2 (T-021.A3). Blender 5.3. Yumiko Abad (animador).
# Requiere el rig (A3_01) y las ayudas (A3_02) en la escena:
#   exec(open(r"./art/source/3d/characters/_scripts/tento_v2_A3_03_poses.py", encoding="utf-8").read())
#   build_pose_actions()     # crea las acciones pose_<nombre> (1 clave en f1, fake user, marcadas como asset)
#   capture_poses()          # hojas de 3 vistas por pose + hoja de siluetas a camara de juego
#   deform_report()          # seccion de deltoides y cadera vs reposo por pose
# Convencion: izquierda = +X, el personaje mira a -Y. Rotaciones en grados, ejes del armature (ver A3_02).
import bpy, math, os
import numpy as np
from mathutils import Vector, Matrix, Euler

exec(open(r"./art/source/3d/characters/_scripts/tento_v2_A3_02_pose.py", encoding="utf-8").read())

STICK_GRIP0 = 0.155      # distancia punta -> origen del hueso `stick` (la mano agarra ahi en T-pose)
HIPS_Z = 0.32


def E(*ops):
    """Compone rotaciones sucesivas [('x'|'y'|'z', grados), ...] (la primera se aplica primero) -> (rx, ry, rz) XYZ en grados."""
    M = Matrix.Identity(3)
    for ax, d in ops:
        M = Matrix.Rotation(math.radians(d), 3, ax.upper()) @ M
    e = M.to_euler("XYZ")
    return tuple(math.degrees(a) for a in e)


SIDES = (("Left", 1), ("Right", -1))


def arm_down(sg, swing=0.0, elbow=0.0, out=0.0, down=70.0):
    """Brazo colgando. swing: + = adelante (grados). elbow: flexion del codo hacia delante. out: separacion lateral."""
    return {"upper": E(("y", sg * (down - out)), ("x", -swing)), "lower": E(("x", -elbow))}


def stick_rot(rx=0.0, ry=0.0, rz=0.0):
    return Euler([math.radians(a) for a in (rx, ry, rz)], "XYZ").to_matrix()


def ankles(dy=(0.0, 0.0), dz=(0.0, 0.0), spread=0.0, pitch=(0.0, 0.0)):
    return {"Left": (Vector((0.14 + spread, dy[0], 0.065 + dz[0])), pitch[0]),
            "Right": (Vector((-0.14 - spread, dy[1], 0.065 + dz[1])), pitch[1])}


def make_poses():
    P = {}
    # 1. brazo arriba (victory / vara en alto): los dos brazos casi verticales, pecho fuera
    d = {}
    for sd, sg in SIDES:
        d[sd + "Shoulder"] = E(("y", -sg * 12))
        d[sd + "UpperArm"] = E(("y", -sg * 76))
        d[sd + "LowerArm"] = E(("z", -sg * 8))
    d["Chest"] = E(("x", -6)); d["Spine"] = E(("x", -3)); d["Head"] = E(("x", -8))
    P["arm_up"] = dict(deltas=d, offsets={"Hips": (0, 0.0, 0.0)}, legs=ankles(spread=0.01),
                       stick=(stick_rot(0, 0, 0), 0.40))
    # 2. brazo adelante (probe a dos manos): los dos brazos al frente, algo caidos, vara hacia delante y abajo
    d = {}
    for sd, sg in SIDES:
        d[sd + "Shoulder"] = E(("z", -sg * 10))
        d[sd + "UpperArm"] = E(("z", -sg * 84), ("x", 12))
        d[sd + "LowerArm"] = E(("z", -sg * 30))
    d["Spine"] = E(("x", 4)); d["Chest"] = E(("x", 5)); d["Head"] = E(("x", -4))
    P["arm_forward"] = dict(deltas=d, offsets={"Hips": (0, -0.005, -0.012)},
                            legs=ankles(dy=(0.03, -0.03), spread=0.02), stick=(stick_rot(108, 0, 0), 0.30))
    # 3. balanceo de run: brazos a +-40 grados con codo doblado, hombros a la contra de la cadera (10 grados)
    d = {}
    ar = {"Left": arm_down(1, swing=-40, elbow=55, out=-12), "Right": arm_down(-1, swing=40, elbow=75, out=-12)}
    for sd, sg in SIDES:
        d[sd + "UpperArm"] = ar[sd]["upper"]; d[sd + "LowerArm"] = ar[sd]["lower"]
    d["Hips"] = E(("z", -9)); d["Spine"] = E(("z", 8)); d["Head"] = E(("z", -10), ("x", -6))
    d["Chest"] = E(("x", 8), ("z", 10))
    P["run_swing"] = dict(deltas=d, offsets={"Hips": (0, -0.01, -0.02)},
                          legs=ankles(dy=(-0.07, 0.07), dz=(0.01, 0.045), pitch=(-10, 25)),
                          stick=(stick_rot(-108, 0, 0), 0.30))
    # 4. sentadilla: muslo ~60 grados, tronco adelantado, brazos adelante abajo (cubre la caida de culo de defeat)
    d = {}
    for sd, sg in SIDES:
        a = arm_down(sg, swing=30, elbow=25, out=-2)
        d[sd + "UpperArm"] = a["upper"]; d[sd + "LowerArm"] = a["lower"]
    d["Hips"] = E(("x", 14)); d["Spine"] = E(("x", 8)); d["Chest"] = E(("x", 12)); d["Head"] = E(("x", -24)); d["Neck"] = E(("x", -6))
    P["squat"] = dict(deltas=d, offsets={"Hips": (0, 0.05, -0.105)},
                      legs={"Left": (Vector((0.15, -0.045, 0.065)), 5), "Right": (Vector((-0.15, -0.045, 0.065)), 5)},
                      stick=(stick_rot(165, 0, 0), "ground"))
    # 5. zancada maxima de run: pierna izquierda delante, derecha atras empujando, brazos a la contra
    d = {}
    ar = {"Left": arm_down(1, swing=-32, elbow=60, out=-10), "Right": arm_down(-1, swing=36, elbow=80, out=-10)}
    for sd, sg in SIDES:
        d[sd + "UpperArm"] = ar[sd]["upper"]; d[sd + "LowerArm"] = ar[sd]["lower"]
    d["Hips"] = E(("z", -7)); d["Chest"] = E(("x", 12), ("z", 8)); d["Spine"] = E(("x", 6), ("z", 4)); d["Head"] = E(("x", -14), ("z", -8))
    P["stride_max"] = dict(deltas=d, offsets={"Hips": (0, -0.01, -0.055)},
                           legs={"Left": (Vector((0.13, -0.165, 0.105)), -18), "Right": (Vector((-0.13, 0.15, 0.125)), 42)},
                           stick=(stick_rot(-108, 0, 0), 0.30))
    # 6. giro de torso +-25 grados (aqui +25: hombros a la izquierda del personaje hacia atras), cadera y pies quietos
    d = {}
    ar = {"Left": arm_down(1, swing=6, elbow=14, out=0), "Right": arm_down(-1, swing=6, elbow=14, out=0)}
    for sd, sg in SIDES:
        d[sd + "UpperArm"] = ar[sd]["upper"]; d[sd + "LowerArm"] = ar[sd]["lower"]
    d["Spine"] = E(("z", 12)); d["Chest"] = E(("z", 13)); d["Neck"] = E(("z", -6)); d["Head"] = E(("z", -14))
    P["torso_twist"] = dict(deltas=d, offsets={"Hips": (0, 0, -0.01)}, legs=ankles(), stick=(stick_rot(176, 0, 0), "ground"))
    return P


def apply_pose(name, keyframe=None, P=None):
    arm = arm_obj()
    P = P or make_poses()
    p = P[name]
    clear_pose(arm)
    # baseline: brazos colgando salvo que la pose los defina
    deltas = {}
    for sd, sg in SIDES:
        a = arm_down(sg, swing=4, elbow=8, out=-4)
        deltas[sd + "UpperArm"] = a["upper"]; deltas[sd + "LowerArm"] = a["lower"]
    deltas.update(p["deltas"])
    offsets = dict(p.get("offsets", {}))
    # vara: orientacion absoluta + deslizar la mano a `grip` metros de la punta
    R, grip = p["stick"]
    stick_bone = arm.data.bones["stick"]
    Rr = stick_bone.matrix_local.to_3x3()
    axis = R @ Vector((0, 0, 1))
    if grip == "ground":     # la punta (extremo +Z de la malla) a 3 cm del suelo
        offsets["stick"] = (0, 0, 0)
        pose_deltas(arm, deltas, offsets, None, None)
        hz = arm.pose.bones["RightHand"].head.z + 0.0
        h0 = arm.pose.bones["stick"].head.copy()
        grip = 1.5 - (h0.z - 0.03) / (-axis.z)
    offsets["stick"] = tuple(-axis * (grip - STICK_GRIP0))
    pose_deltas(arm, deltas, offsets, None, None)
    absolute, info = {}, {}
    for side, (ankle, fdeg) in p["legs"].items():
        H = arm.pose.bones[side + "UpperLeg"].head.copy()
        ab, K, A = leg_absolute(arm, side, H, Vector(ankle), fdeg)
        absolute.update(ab); info[side] = (H, K, A)
    absolute["stick"] = R @ Rr
    pose_deltas(arm, deltas, offsets, keyframe, None, absolute)
    bpy.context.view_layer.update()
    return info


POSE_ORDER = ["arm_up", "arm_forward", "run_swing", "squat", "stride_max", "torso_twist"]


def build_pose_actions():
    arm = arm_obj()
    if arm.animation_data is None:
        arm.animation_data_create()
    P = make_poses()
    for n in POSE_ORDER:
        an = "pose_" + n
        old = bpy.data.actions.get(an)
        if old:
            bpy.data.actions.remove(old)
        act = bpy.data.actions.new(an)
        act.use_fake_user = True
        arm.animation_data.action = act
        apply_pose(n, keyframe=1, P=P)
        try:
            act.asset_mark()
        except Exception:
            pass
    arm.animation_data.action = None
    clear_pose(arm)
    return [a.name for a in bpy.data.actions]


def load_pose(name):
    """Aplica una accion pose_<n> guardada (sin recalcular) y la deja aplicada."""
    arm = arm_obj()
    arm.animation_data.action = bpy.data.actions["pose_" + name]
    bpy.context.scene.frame_set(1)
    bpy.context.view_layer.update()


# --- captura -----------------------------------------------------------------------------------------------
VIEWS = {
    "front": ((0, -3.6, 1.15), (0, 0, 0.78), 50),
    "back34": ((2.5, 2.9, 1.9), (0, 0, 0.75), 50),
    # camara de juego: 45 grados de elevacion, 10 m, desde atras; focal larga para que Tento ocupe el cuadro
    "game": ((0, 10 * math.cos(math.radians(45)), 10 * math.sin(math.radians(45))), (0, 0, 0.7), 120),
}


def _shoot(view, path, size=360):
    cam = ensure_cam()
    loc, tgt, lens = VIEWS[view]
    aim(cam, loc, tgt, lens=lens)
    setup_render(size, size, 12)
    render_to(path, cam)


def capture_poses(names=None, size=360):
    os.makedirs(PREV, exist_ok=True)
    ensure_world_light(); ground_plane()
    names = names or POSE_ORDER
    tmp = PREV + "/_tmp"
    os.makedirs(tmp, exist_ok=True)
    out = []
    for i, n in enumerate(POSE_ORDER, 1):
        if n not in names:
            continue
        load_pose(n)
        panels = []
        for v in ("front", "back34", "game"):
            p = "%s/%s_%s.png" % (tmp, n, v)
            _shoot(v, p, size)
            panels.append(load_img(p)[:, :, :])
        sheet = np.concatenate(panels, axis=1)
        draw_text(sheet, "%d" % i, 4, 4, scale=4)
        dst = "%s/T-021.A3_pose_%d_%s.png" % (PREV, i, n)
        save_img(sheet, dst)
        out.append(dst)
    arm_obj().animation_data.action = None
    clear_pose()
    return out


def capture_silhouettes(size=300):
    """Hoja con las 6 poses en negro sobre blanco a camara de juego (workbench plano) y de frente."""
    s = bpy.context.scene
    old = (s.render.engine, s.display.shading.light, s.display.shading.color_type, s.display.shading.single_color)
    s.render.engine = "BLENDER_WORKBENCH"
    s.display.shading.light = "FLAT"; s.display.shading.color_type = "SINGLE"; s.display.shading.single_color = (0, 0, 0)
    w = s.world
    oldc = tuple(w.node_tree.nodes[[n.type for n in w.node_tree.nodes].index("BACKGROUND")].inputs[0].default_value) if w and w.use_nodes else None
    s.view_settings.view_transform = "Standard"
    gp = bpy.data.objects["A3ground"]; gp.hide_render = True
    rows = []
    try:
        for v in ("game", "front"):
            row = []
            for n in POSE_ORDER:
                load_pose(n)
                cam = ensure_cam(); loc, tgt, lens = VIEWS[v]; aim(cam, loc, tgt, lens=lens)
                s.render.resolution_x = s.render.resolution_y = size
                s.render.film_transparent = True
                p = "%s/_tmp/sil_%s_%s.png" % (PREV, n, v)
                render_to(p, cam)
                a = load_img(p)
                alpha = a[:, :, 3:4]
                row.append(np.concatenate([1 - alpha, 1 - alpha, 1 - alpha, np.ones_like(alpha)], axis=2))
            rows.append(np.concatenate(row, axis=1))
        sheet = np.concatenate(rows, axis=0)
        dst = PREV + "/T-021.A3_silhouettes.png"
        save_img(sheet, dst)
    finally:
        s.render.engine, s.display.shading.light, s.display.shading.color_type = old[0], old[1], old[2]
        s.display.shading.single_color = old[3]
        s.render.film_transparent = False
        gp.hide_render = False
        arm_obj().animation_data.action = None
        clear_pose()
    return dst


# --- deformacion: seccion de deltoides y cadera --------------------------------------------------------------
def _hull_area(pts2):
    pts = sorted(set(map(tuple, np.round(pts2, 6))))
    if len(pts) < 3:
        return 0.0
    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo, up = [], []
    for p in pts:
        while len(lo) >= 2 and cross(lo[-2], lo[-1], p) <= 0:
            lo.pop()
        lo.append(p)
    for p in reversed(pts):
        while len(up) >= 2 and cross(up[-2], up[-1], p) <= 0:
            up.pop()
        up.append(p)
    h = lo[:-1] + up[:-1]
    return abs(sum(h[i][0] * h[(i + 1) % len(h)][1] - h[(i + 1) % len(h)][0] * h[i][1] for i in range(len(h)))) / 2


def _eval_coords(obj):
    dg = bpy.context.evaluated_depsgraph_get()
    ev = obj.evaluated_get(dg)
    me = ev.to_mesh()
    co = np.array([v.co[:] for v in me.vertices])
    ev.to_mesh_clear()
    return co


def _section(co, idx, axis):
    pts = co[idx]
    a = Vector(axis).normalized()
    u = a.cross(Vector((1, 0, 0)) if abs(a.x) < 0.9 else Vector((0, 1, 0))).normalized()
    v = a.cross(u)
    P2 = np.stack([pts @ np.array(u), pts @ np.array(v)], axis=1)
    return _hull_area(P2)


def deform_report():
    arm = arm_obj(); body = bpy.data.objects["tento_body"]
    arm.animation_data.action = None
    clear_pose(arm); bpy.context.view_layer.update()
    rest = _eval_coords(body)
    # secciones: (nombre, hueso, signo de eje, a lo largo del hueso desde la cabeza)
    secs = []
    for sd, sg in SIDES:
        for nm, bone, t0, t1 in (("deltoid_" + sd, sd + "UpperArm", 0.01, 0.045), ("hip_" + sd, sd + "UpperLeg", 0.01, 0.05),
                                  ("elbow_" + sd, sd + "LowerArm", 0.0, 0.03), ("knee_" + sd, sd + "LowerLeg", 0.0, 0.03)):
            b = arm.data.bones[bone]
            h = b.head_local.copy(); ax = (b.tail_local - b.head_local).normalized()
            t = (rest - np.array(h)) @ np.array(ax)
            rad = np.linalg.norm((rest - np.array(h)) - np.outer(t, np.array(ax)), axis=1)
            idx = np.where((t >= t0) & (t <= t1) & (rad < 0.16))[0]
            secs.append((nm, bone, ax, idx, _section(rest, idx, ax)))
    res = {}
    for n in POSE_ORDER:
        load_pose(n)
        co = _eval_coords(body)
        r = {}
        for nm, bone, ax, idx, a0 in secs:
            pb = arm.pose.bones[bone]
            b = arm.data.bones[bone]
            axp = (pb.tail - pb.head).normalized()
            r[nm] = round(_section(co, idx, axp) / a0, 2) if a0 > 0 else None
        res[n] = r
    arm.animation_data.action = None
    clear_pose(arm)
    return res


# vistas de cerca para revisar hombros y cadera: (pose, camara, objetivo, focal)
CLOSE = [
    ("arm_up", (0.0, -1.7, 1.0), (0, 0, 0.85), 50),
    ("arm_up", (0.0, 1.7, 1.0), (0, 0, 0.85), 50),
    ("arm_forward", (1.5, -1.0, 1.0), (0, 0, 0.75), 50),
    ("run_swing", (0.0, -1.7, 0.95), (0, 0, 0.8), 50),
    ("run_swing", (1.7, 0.0, 0.9), (0, 0, 0.7), 50),
    ("squat", (1.5, 0.0, 0.5), (0, 0, 0.35), 50),
    ("squat", (1.1, 1.1, 0.5), (0, 0, 0.35), 50),
    ("stride_max", (1.5, 0.0, 0.5), (0, 0, 0.35), 50),
    ("torso_twist", (0.0, -1.7, 0.95), (0, 0, 0.8), 50),
    ("torso_twist", (0.0, 1.7, 0.95), (0, 0, 0.8), 50),
    ("stride_max", (0.0, -1.5, 0.5), (0, 0, 0.35), 50),
    ("stride_max", (1.0, 1.2, 0.6), (0, 0, 0.4), 50),
]


def closeup_sheet(sel=None, cols=4, size=300, name="T-021.A3_closeups.png"):
    ensure_world_light(); ground_plane()
    items = [c for i, c in enumerate(CLOSE) if sel is None or i in sel]
    tiles = []
    for pose, loc, tgt, lens in items:
        load_pose(pose)
        cam = ensure_cam(); aim(cam, loc, tgt, lens=lens)
        setup_render(size, size, 12)
        pth = PREV + "/_tmp/close.png"
        render_to(pth, cam)
        tiles.append(load_img(pth))
    while len(tiles) % cols:
        tiles.append(np.ones_like(tiles[0]))
    rows = [np.concatenate(tiles[i:i + cols], axis=1) for i in range(0, len(tiles), cols)]
    sheet = np.concatenate(rows, axis=0)
    dst = PREV + "/" + name
    save_img(sheet, dst)
    arm_obj().animation_data.action = None
    clear_pose()
    return dst
