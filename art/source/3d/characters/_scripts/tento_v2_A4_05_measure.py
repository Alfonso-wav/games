# tento_v2_A4_05_measure.py - medidas de fase 2 de T-021.A4 (garras, casco, pala izquierda, dobladillo). Blender 5.3. Yumiko Abad.
#   exec(open(r"./art/source/3d/characters/_scripts/tento_v2_A4_05_measure.py", encoding="utf-8").read())
#   claw_clearance()                       # separacion de garras al cuerpo+chaleco en la pose cargada (m, <0 = atraviesa)
#   action_claw_clearance("walk")          # lo mismo en todos los frames de una accion
#   walk_metrics("walk")                   # casco lateral p-p, cadera, balanceo, pala izquierda visible por frame
#   hem_action("walk")                     # cruce chaleco-cuerpo por frame (cm)
import bpy, math
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

exec(open(r"./art/source/3d/characters/_scripts/tento_v2_A4_04_report.py", encoding="utf-8").read())

GAME_LOC = Vector((0, 10 * math.cos(math.radians(45)), 10 * math.sin(math.radians(45))))
GAME_TGT = Vector((0, 0, 0.7))


def _bvh(obj, dg):
    ev = obj.evaluated_get(dg); me = ev.to_mesh(); mw = ev.matrix_world
    t = BVHTree.FromPolygons([mw @ v.co for v in me.vertices], [tuple(p.vertices) for p in me.polygons])
    ev.to_mesh_clear()
    return t


def _paw_tmp(side):
    """Copia temporal de las caras de la pata (peso de `<side>Hand` >= 0,5) algo inflada, para pintarla aparte en la mascara."""
    import bmesh
    body = bpy.data.objects["tento_body"]
    o = body.copy(); o.data = body.data.copy(); o.name = "paw%s_tmp" % side
    bpy.context.scene.collection.objects.link(o)
    gi = {g.name: g.index for g in o.vertex_groups}
    gidx = gi[side_name(side) + "Hand"]
    bm = bmesh.new(); bm.from_mesh(o.data)
    dl = bm.verts.layers.deform.verify()
    def w(v):
        return v[dl].get(gidx, 0.0)
    bm.faces.ensure_lookup_table()
    drop = [f for f in bm.faces if not all(w(v) >= 0.5 for v in f.verts)]
    bmesh.ops.delete(bm, geom=drop, context="FACES")
    bm.normal_update()
    for v in bm.verts:
        v.co += v.normal * 0.002
    bm.to_mesh(o.data); bm.free()
    return o


def side_name(s):
    return "Left" if s == "L" else "Right"


def visible_claw_area(side="L", size=384, cam_view=None, save=None):
    """Area (cm2, a la profundidad del objetivo) de la pala `side` (pata + garras) NO tapada, a camara de juego (render plano
    con Workbench). Devuelve (area_cm2, px)."""
    sc = bpy.context.scene
    paw = _paw_tmp(side)
    objs = [o for o in bpy.data.objects if o.name.startswith("tento_")] + [paw]
    old = {o.name: tuple(o.color) for o in objs}
    old_eng = sc.render.engine
    for o in objs:
        o.color = (1, 0, 1, 1) if o is paw or o.name == "tento_claws." + side else (0, 0, 0, 1)
    sc.render.engine = "BLENDER_WORKBENCH"
    sh = sc.display.shading
    old_sh = (sh.light, sh.color_type, sh.show_shadows if hasattr(sh, "show_shadows") else None)
    sh.light = "FLAT"; sh.color_type = "OBJECT"
    cam = ensure_cam(); aim(cam, tuple(GAME_LOC), tuple(GAME_TGT), lens=120)
    sc.render.resolution_x = sc.render.resolution_y = size; sc.render.resolution_percentage = 100
    sc.render.film_transparent = False
    sc.camera = cam
    path = PREV + "/_tmp/vis.png"
    sc.render.filepath = path; sc.render.image_settings.file_format = "PNG"
    bpy.ops.render.render(write_still=True)
    im = load_img(path)
    mask = (im[..., 0] > 0.5) & (im[..., 2] > 0.5) & (im[..., 1] < 0.35)
    if save:
        save_img(im, save)
    me = paw.data
    bpy.data.objects.remove(paw, do_unlink=True); bpy.data.meshes.remove(me)
    for o in objs[:-1]:
        o.color = old[o.name]
    sh.light, sh.color_type = old_sh[0], old_sh[1]
    sc.render.engine = old_eng
    m_per_px = (GAME_TGT - GAME_LOC).length * 36.0 / (120.0 * size)
    return float(mask.sum() * (m_per_px * 100) ** 2), int(mask.sum())


_TORSO_POLYS = {}


def _torso_bvh(dg):
    """BVH del cuerpo SIN las caras de los brazos (el arranque de la garra va metido en su propia pata a proposito) + chaleco."""
    body = bpy.data.objects["tento_body"]
    if "p" not in _TORSO_POLYS:
        gi = {g.index: g.name for g in body.vertex_groups}
        armv = set()
        for v in body.data.vertices:
            w = sum(g.weight for g in v.groups if "Arm" in gi[g.group] or "Hand" in gi[g.group])
            if w > 0.25:
                armv.add(v.index)
        _TORSO_POLYS["p"] = armv
    armv = _TORSO_POLYS["p"]
    ev = body.evaluated_get(dg); me = ev.to_mesh(); mw = ev.matrix_world
    keep = [p for p in me.polygons if not any(i in armv for i in p.vertices)]
    t = BVHTree.FromPolygons([mw @ v.co for v in me.vertices], [tuple(p.vertices) for p in keep])
    ev.to_mesh_clear()
    return t


def claw_clearance(sides=("R", "L")):
    """Distancia con signo de los vertices de las garras al torso (sin brazos) y al chaleco: min por lado (m). <0 atraviesa.
    El signo solo vale cerca (<3 cm): el chaleco es una malla abierta y lejos da signos falsos."""
    dg = bpy.context.evaluated_depsgraph_get()
    trees = [_torso_bvh(dg), _bvh(bpy.data.objects["tento_vest"], dg)]
    res = {}
    for s in sides:
        o = bpy.data.objects["tento_claws." + s]
        ev = o.evaluated_get(dg); me = ev.to_mesh(); mw = ev.matrix_world
        worst = 9.0
        for v in me.vertices:
            co = mw @ v.co
            for t in trees:
                loc, nrm, idx, dist = t.find_nearest(co)
                if loc is None:
                    continue
                sd = dist if ((co - loc).dot(nrm) >= 0 or dist > 0.03) else -dist
                worst = min(worst, sd)
        ev.to_mesh_clear()
        res[s] = round(worst, 4)
    return res


def action_claw_clearance(name):
    arm = arm_obj(); act = bpy.data.actions[name]; arm.animation_data.action = act
    f0, f1 = int(act.frame_range[0]), int(act.frame_range[1])
    out = {}
    for f in range(f0, f1 + (0 if f1 > f0 and name != "pose_idle_grip" else 1)):
        bpy.context.scene.frame_set(f)
        out[f] = claw_clearance()
    return out


def _cam_basis():
    fw = (GAME_TGT - GAME_LOC).normalized()
    right = fw.cross(Vector((0, 0, 1))).normalized()
    up = right.cross(fw)
    D = (GAME_TGT - GAME_LOC).length
    return fw, right, up, D


def _proj(co):
    """Coordenadas de pantalla (xm, ym) en metros a la profundidad del objetivo; xm > 0 = derecha de pantalla (-X mundo)."""
    fw, right, up, D = _cam_basis()
    d = co - np.array(GAME_LOC)
    zc = d @ np.array(fw)
    return (d @ np.array(right)) * D / zc, (d @ np.array(up)) * D / zc


def left_claw_protrusion(dg=None):
    """Cuanto asoma la pala izquierda por la izquierda de la silueta del resto del personaje, a camara de juego (m)."""
    dg = dg or bpy.context.evaluated_depsgraph_get()
    cl = _eval_obj_coords(bpy.data.objects["tento_claws.L"], dg)
    cx, cy = _proj(cl)
    ox, oy = [], []
    for o in bpy.data.objects:
        if o.name.startswith("tento_") and o.name != "tento_claws.L":
            c = _eval_obj_coords(o, dg); x, y = _proj(c); ox.append(x); oy.append(y)
    ox = np.concatenate(ox); oy = np.concatenate(oy)
    band = (oy > cy.min() - 0.03) & (oy < cy.max() + 0.03)
    left_others = ox[band].min() if band.any() else ox.min()
    return float(left_others - cx.min())


def walk_metrics(name="walk", pkey="walk_params"):
    arm = arm_obj(); act = bpy.data.actions[name]; arm.animation_data.action = act
    N = int(bpy.context.scene[pkey]["N"])
    helm = bpy.data.objects["tento_helmet"]
    hx, hz, hipx, hipz, prot, roll = [], [], [], [], [], []
    for f in range(N):
        bpy.context.scene.frame_set(f)
        dg = bpy.context.evaluated_depsgraph_get()
        c = _eval_obj_coords(helm, dg)
        hx.append(float(c[:, 0].mean())); hz.append(float(c[:, 2].mean()))
        hp = arm.pose.bones["Hips"].head
        hipx.append(hp.x); hipz.append(hp.z)
        q = arm.pose.bones["Hips"].matrix.to_euler("XYZ")
        roll.append(math.degrees(q.y))
        prot.append(left_claw_protrusion(dg))
    return {"helmet_x_pp": round(max(hx) - min(hx), 4), "helmet_z_pp": round(max(hz) - min(hz), 4),
            "hip_x_pp": round(max(hipx) - min(hipx), 4), "hip_z_pp": round(max(hipz) - min(hipz), 4),
            "hips_roll_deg_pp": round(max(roll) - min(roll), 2),
            "helmet_x_by_frame": [round(v, 4) for v in hx],
            "left_claw_protrusion_cm": [round(v * 100, 1) for v in prot]}


VIS_MIN_CM2 = 60.0    # pala izquierda (pata + garras) "visible" = >=60 cm2 sin tapar a camara de juego. Calibrado con la revision de Carla
#                       sobre A4 v1: f0 y f2 (152 y 142 cm2) los ve; f5 (47 cm2) dice "casi nada".


def try_walk(name="walk_try", vis=True, **tune):
    """Construye una variante de walk con WALK_TUNE ajustado y devuelve sus medidas de C2/C3."""
    WALK_TUNE.update(tune)
    p = dict(bpy.context.scene["walk_params"])
    build_walk(N=int(p["N"]), S=p["S"], name=name, tune=False, AF=(p["A"], p["F"]))
    m = walk_metrics(name)
    out = {k: m[k] for k in ("helmet_x_pp", "hip_x_pp", "hip_z_pp", "hips_roll_deg_pp")}
    if vis:
        v = []
        for f in range(int(p["N"])):
            bpy.context.scene.frame_set(f); v.append(round(visible_claw_area("L")[0], 1))
        out["vis_cm2"] = v
        out["n_visible"] = sum(1 for a in v if a >= VIS_MIN_CM2)
    return out


def hem_action(name, frames=None):
    """Profundidad maxima (cm) con que el cuerpo cruza el chaleco, por frame."""
    arm = arm_obj(); act = bpy.data.actions[name]; arm.animation_data.action = act
    body = bpy.data.objects["tento_body"]; vest = bpy.data.objects["tento_vest"]
    f1 = int(act.frame_range[1])
    out = {}
    for f in (frames if frames is not None else range(f1)):
        bpy.context.scene.frame_set(f)
        dg = bpy.context.evaluated_depsgraph_get()
        bvh = _bvh(body, dg)
        ev = vest.evaluated_get(dg); mv = ev.to_mesh()
        depth = 0.0
        for v in mv.vertices:
            loc, nrm, idx, dist = bvh.find_nearest(v.co)
            if loc is not None and (v.co - loc).dot(nrm) < 0:
                depth = max(depth, dist)
        ev.to_mesh_clear()
        out[f] = round(depth * 100, 2)
    return out
