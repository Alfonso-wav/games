# tento_v2_A4_04_report.py - medidas de `walk` y lamina G3 (T-021.A4). Blender 5.3. Yumiko Abad (animador).
#   exec(open(r"./art/source/3d/characters/_scripts/tento_v2_A4_04_report.py", encoding="utf-8").read())
#   add_cycles("walk")        # modificador Cycles en cada fcurve: tangentes continuas en la costura del bucle
#   walk_report("walk")       # punta de vara, patinaje de pie, anchura/circulo, cadera, bucle f0 = fN
#   g3_sheet()                # lamina T-021.A3b_fix.png
import bpy, math, os
import numpy as np
from mathutils import Vector

exec(open(r"./art/source/3d/characters/_scripts/tento_v2_A4_03_walk.py", encoding="utf-8").read())


def add_cycles(name="walk"):
    act = bpy.data.actions[name]
    n = 0
    for fc in fcurves_of(act):
        for m in list(fc.modifiers):
            fc.modifiers.remove(m)
        fc.modifiers.new("CYCLES")
        fc.update()
        n += 1
    return n


def _eval_obj_coords(o, dg):
    ev = o.evaluated_get(dg); me = ev.to_mesh()
    c = np.array([(o.matrix_world @ v.co)[:] for v in me.vertices]); ev.to_mesh_clear()
    return c


def _foot_idx():
    body = bpy.data.objects["tento_body"]
    gi = {g.index: g.name for g in body.vertex_groups}
    res = {"Left": [], "Right": []}
    for v in body.data.vertices:
        for g in v.groups:
            if gi[g.group] in ("LeftFoot", "LeftToes") and g.weight > 0.5: res["Left"].append(v.index)
            if gi[g.group] in ("RightFoot", "RightToes") and g.weight > 0.5: res["Right"].append(v.index)
    return res


def walk_report(name="walk", pkey="walk_params"):
    arm = arm_obj(); act = bpy.data.actions[name]
    arm.animation_data.action = act
    p = bpy.context.scene[pkey]; N = int(p["N"]); S = p["S"]; sf = S / (N / 2)
    body = bpy.data.objects["tento_body"]
    fi = _foot_idx()
    allobjs = [o for o in bpy.data.objects if o.name.startswith("tento_")]
    rest = None
    out = {"tip_z": [], "lean_fwd": [], "lean_out": [], "hip_z": [], "width": [], "radius": [], "radius_noflag": [], "min_foot_z": []}
    track = {"Left": [], "Right": []}
    for f in range(N + 1):
        bpy.context.scene.frame_set(f)
        dg = bpy.context.evaluated_depsgraph_get()
        tip, head, cap = stick_ends()
        ax = (cap - tip).normalized()
        out["tip_z"].append(tip.z); out["lean_fwd"].append(math.degrees(math.atan2(-ax.y, ax.z))); out["lean_out"].append(math.degrees(math.atan2(ax.x, ax.z)))
        out["hip_z"].append(arm.pose.bones["LeftUpperLeg"].head.z)
        cos_all, cos_nf = [], []
        for o in allobjs:
            c = _eval_obj_coords(o, dg)
            cos_all.append(c)
            if not o.name.startswith("tento_flag") and o.name != "tento_quiver":
                cos_nf.append(c)
        ca = np.concatenate(cos_all); cn = np.concatenate(cos_nf)
        cb2 = np.concatenate([c for o, c in zip(allobjs, cos_all) if o.name in ("tento_body", "tento_vest", "tento_helmet", "tento_claws.L", "tento_claws.R")])
        out["width"].append(ca[:, 0].max() - ca[:, 0].min())
        out["width_body_arms"] = out.get("width_body_arms", []) + [cb2[:, 0].max() - cb2[:, 0].min()]
        out["radius_by"] = out.get("radius_by", []) + [{o.name: round(float(np.linalg.norm(c[:, :2], axis=1).max()), 3) for o, c in zip(allobjs, cos_all)}]
        out["radius"].append(np.linalg.norm(ca[:, :2], axis=1).max())
        out["radius_noflag"].append(np.linalg.norm(cn[:, :2], axis=1).max())
        cb = _eval_obj_coords(body, dg)
        for side in ("Left", "Right"):
            q = cb[fi[side]]
            track[side].append(q)
        out["min_foot_z"].append(min(cb[fi["Left"]][:, 2].min(), cb[fi["Right"]][:, 2].min()))
    # patinaje: vertice mas bajo de cada pie mientras toca (z < 4 mm): su y menos el avance del suelo (sf*t) debe ser constante
    slip = {}
    for side in ("Left", "Right"):
        pts = track[side]
        seq = []
        for f in range(N + 1):
            q = pts[f]; k = int(np.argmin(q[:, 2]))
            if q[k, 2] < 0.004:
                seq.append((f, k, q[k, 1] - sf * f))    # el suelo avanza +Y a sf por frame en una animacion en el sitio
            else:
                seq.append((f, None, None))
        # por vertice: deriva mientras es el mas bajo y toca
        drift = 0.0
        byk = {}
        run = 0; prev = -9
        for f, k, y in seq:
            if k is not None:
                if f - prev > 1:
                    run += 1            # otro apoyo: el suelo ya no es el mismo punto
                prev = f
                byk.setdefault((k, run), []).append(y)
        for k, ys in byk.items():
            if len(ys) > 1:
                drift = max(drift, max(ys) - min(ys))
        slip[side] = round(drift, 4)
    arm.animation_data.action = act
    rb = out.pop("radius_by")
    res = {k: (round(float(min(v)), 3), round(float(max(v)), 3)) for k, v in out.items()}
    res["radius_max_by_object"] = {k: max(d[k] for d in rb) for k in rb[0]}
    res["foot_slip_m"] = slip
    res["hip_bounce_pp_m"] = round(float(max(out["hip_z"]) - min(out["hip_z"])), 3)
    # bucle: valores de todas las fcurves en f0 y fN
    mx = 0.0
    for fc in fcurves_of(act):
        mx = max(mx, abs(fc.evaluate(0) - fc.evaluate(N)))
    res["loop_max_diff"] = round(mx, 6)
    return res


def g3_sheet(size=300):
    """Lamina G3: fila 1 dobladillo antes (A3, recorte) / despues (3/4 trasero de stride_max y squat), fila 2 agarre idle,
    filas 3-4 walk (4 frames) a camara de juego y de lado."""
    arm = arm_obj(); ensure_world_light(); ground_plane()
    VIEWS["sideL"] = ((3.4, 0, 0.9), (0, 0, 0.65), 50)
    VIEWS["sideR"] = ((-3.4, 0, 0.9), (0, 0, 0.65), 50)
    VIEWS["backR"] = ((-2.5, 2.9, 1.9), (0, 0, 0.75), 50)
    rows = []
    # fila 1: antes (recorte de las capturas A3) + despues
    before = load_img(PREV + "/T-021.A3_closeups_c.png")[300:600, 600:900, :]          # stride_max 3/4 trasero, antes
    arm.animation_data.action = bpy.data.actions["pose_stride_max"]; bpy.context.scene.frame_set(1)
    cam = ensure_cam(); aim(cam, (1.0, 1.2, 0.6), (0, 0, 0.4), lens=50); setup_render(size, size, 12)
    render_to(PREV + "/_tmp/g3_a.png", cam); a = load_img(PREV + "/_tmp/g3_a.png")
    arm.animation_data.action = bpy.data.actions["pose_squat"]; bpy.context.scene.frame_set(1)
    aim(cam, (1.1, 1.1, 0.5), (0, 0, 0.35), lens=50); render_to(PREV + "/_tmp/g3_b.png", cam); b = load_img(PREV + "/_tmp/g3_b.png")
    arm.animation_data.action = bpy.data.actions["pose_idle_grip"]; bpy.context.scene.frame_set(1)
    tiles2 = []
    for v in ("front", "sideR", "game", "backR"):
        pth = PREV + "/_tmp/g3_idle_%s.png" % v; _shoot(v, pth, size); tiles2.append(load_img(pth))
    sz = before.shape[0]
    row1 = np.concatenate([before, a, load_img(PREV + "/_tmp/g3_b.png"), a * 0 + 1], axis=1)
    rows.append(row1[:, :3 * sz])
    rows[0] = np.concatenate([rows[0], np.ones((sz, size, 4), np.float32)], axis=1)
    rows.append(np.concatenate(tiles2, axis=1))
    arm.animation_data.action = bpy.data.actions["walk"]
    N = int(bpy.context.scene["walk_params"]["N"])
    fr = [0, 2, N // 4 + 1, N // 2 - 2]
    for v in ("game", "sideL"):
        row = []
        for f in fr:
            bpy.context.scene.frame_set(f)
            pth = PREV + "/_tmp/g3_w_%s_%d.png" % (v, f); _shoot(v, pth, size); im = load_img(pth)
            draw_text(im, "f%d" % f, 4, 4, scale=3)
            row.append(im)
        rows.append(np.concatenate(row, axis=1))
    sheet = np.concatenate(rows, axis=0)
    dst = PREV + "/T-021.A3b_fix.png"
    save_img(sheet, dst)
    arm.animation_data.action = None; clear_pose(arm)
    return dst
