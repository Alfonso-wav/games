"""export_tento_v31.py - Tento v3.1 de juego -> game/assets/models/characters/tento_v31.glb (T-037.A10p, Miriam).
EJECUTADO en T-037.A10 con tento_v31_game_anim.blend (copia del rig): ver tento_v31_adapt.py (adaptaciones al rig modelado) y libretas/tech-artist.md.

Hace, en orden (Blender sin interfaz, no guarda el .blend):
  1. exec de la cojera v3b de Yumiko (tento_v3_A6_limp.py) y fija BODY_OBJ.
  2. check_v3_bones(): si falta un hueso, ABORTA y lista cuales (se devuelve a Bruno, no se renombra aqui).
  3. calibrate_v3() y limp_feasibility opcional; build_all(): crea idle_limp (108 f), walk_limp (20 f), walk_limp_slow (30 f).
  4. limp_report/limp_check de walk_limp y walk_limp_slow: si algun criterio falla, ABORTA (salvo --force).
  5. export_rig(): un slice por clip (L-023), solo armature + mallas hijas (sin pelo de particulas, sin suelo).
  6. verify_glb(): lee el JSON del glb (sin bpy) y comprueba clips, huesos, altura, escala y orientacion.

Uso:
  blender.exe -b art/source/3d/characters/tento_v31_game.blend --python tools/lib/blender/export_tento_v31.py -- [--fallback] [--no-v3b] [--force] [--out <glb>] [--body <objeto>]
  --real (T-037.A10c): rig con huesos de servicio REALES (tras tento_v31_props_merge.py): sin add_helpers / strip_helpers / configure(); usa real_setup()
    (HIP_Y) y la vara real (stick_ends del adapt). Ej.: blender.exe -b <rig_con_props>.blend --python export_tento_v31.py -- --real --export
    El runner de ejecucion sin glb esta en realc (scratchpad): exec limp + adapt, fijar arm_obj/BODY_OBJ y `import export_tento_v31 as EXP` (nunca `E`).
  python tools/lib/blender/export_tento_v31.py --verify game/assets/models/characters/tento_v31.glb     (solo comprueba un glb, sin Blender)
El resumen JSON sale por stdout tras la linea 'TENTO_V31_EXPORT'. Codigo de salida 0 = ok, 2 = fallo de huesos/criterios, 3 = fallo del glb.
"""
import json
import os
import struct
import sys

ROOT = "."
LIMP_SCRIPT = ROOT + "/art/source/3d/characters/_scripts/tento_v3_A6_limp.py"
OUT_GLB = ROOT + "/game/assets/models/characters/tento_v31.glb"
CLIPS = {"idle_limp": ("idle_limp", 0, 108), "walk_limp": ("walk_limp", 0, 20), "walk_limp_slow": ("walk_limp_slow", 0, 30)}
CLIP_LYING = ("cine_lying", 0, 60)
# T-077b: gestos A14 (los crea tento_v31_A14_gestures.py --a14); mismos frames que LENGTHS de ese script. Opcion --a14-clips.
CLIPS_A14 = {"probe": ("probe", 0, 12), "flag": ("flag", 0, 12), "victory": ("victory", 0, 36), "victory_loop": ("victory_loop", 0, 60),
             "defeat": ("defeat", 0, 15), "defeat_loop": ("defeat_loop", 0, 60)}
# T-037.A14nn: flag v5 (acciones `flag_v5` y `unflag`, las crea tento_v31_flag_v5.py via build_tento_v31 paso flag5). `flag` v4 sigue en CLIPS_A14. Opcion --flag5-clips.
CLIPS_FLAG5 = {"flag_v5": ("flag_v5", 0, 12), "unflag": ("unflag", 0, 15)}
PREV_DIR = ROOT + "/art/source/3d/_previews/tento_v31_limp"
LYING_DIR = ROOT + "/art/source/3d/_previews/tento_v31_lying"
LYING_SCRIPT = ROOT + "/art/source/3d/characters/_scripts/tento_lying_pose.py"
ADAPT = ROOT + "/tools/lib/blender/tento_v31_adapt.py"
BODY_OBJ_DEFAULT = "Tento_game"
MAST_BONES = ("mast_root", "mast_ext", "mast_flag")
# Huesos que MoleAnimatorTree / el clip necesitan (V3_BONE_NAMES de la cojera = nombres de v2, ya en mole_v2_rig).
REQUIRED_BONES = ["Hips", "Spine", "Chest", "Neck", "Head", "LeftUpperArm", "LeftLowerArm", "LeftHand", "RightUpperArm", "RightLowerArm", "RightHand",
                  "LeftUpperLeg", "LeftLowerLeg", "LeftFoot", "LeftToes", "RightUpperLeg", "RightLowerLeg", "RightFoot", "RightToes",
                  "snout"]                       # v3.1: sin stick/quiver/flag_* (la vara y el carcaj son props aparte; tento_v31_adapt los crea solo en memoria)
HEIGHT_RANGE = (0.55, 1.60)              # m; Tento v3.1 mide 1,375 m (hocico a la altura de la cabeza, encorvado) - el rango v2 (1,10) ya no vale
EXCLUDE_NAME_PARTS = ("ground", "floor", "suelo", "hair", "fur", "pelo", "strand")   # curvas/guias de pelo: el pelo lo pinta dy_fur_shell en Godot


def _argv():
    a = sys.argv
    return a[a.index("--") + 1:] if "--" in a else []


def verify_glb(path, expect_clips=tuple(CLIPS), required_bones=tuple(REQUIRED_BONES), height_range=HEIGHT_RANGE, expect_materials=("tento_props_extra",), static_ok=(), expect_mast=None):
    """Lee el glb sin Blender. Devuelve dict con problemas en 'errors' (lista vacia = ok)."""
    with open(path, "rb") as fh:
        magic, ver, _ = struct.unpack("<4sII", fh.read(12))
        clen, ctype = struct.unpack("<I4s", fh.read(8))
        js = json.loads(fh.read(clen).decode("utf-8"))
    errors = []
    if magic != b"glTF":
        errors.append("no es un glb")
    anims = {a.get("name"): a for a in js.get("animations", [])}
    for c in expect_clips:
        if c not in anims:
            errors.append("falta el clip " + c)
    extra = sorted(set(anims) - set(expect_clips))
    if extra:
        errors.append("clips de mas (L-023, un slice por clip): %s" % extra)
    nodes = js.get("nodes", [])
    names = {n.get("name") for n in nodes}
    missing = [b for b in required_bones if b not in names]
    if missing:
        errors.append("faltan huesos: %s" % missing)
    # T-037.A14ii: mastil (malla Tento_mast + huesos mast_root/ext/flag). expect_mast=True lo exige; None = auto (si hay una parte, deben estar todas)
    mast_parts = {"Tento_mast": any(n.get("name") == "Tento_mast" and "mesh" in n for n in nodes), **{b: b in names for b in MAST_BONES}}
    if expect_mast or (expect_mast is None and any(mast_parts.values())):
        miss_m = [k for k, v in mast_parts.items() if not v]
        if miss_m:
            errors.append("mastil incompleto, faltan: %s" % miss_m)
    skins = js.get("skins", [])
    if len(skins) != 1:
        errors.append("se esperaba 1 skin, hay %d" % len(skins))
    # T-037.A10f: todos los meshes del personaje van skineados al MISMO esqueleto (un modificador Armature a un rig viejo deja la pieza quieta) y no hay mallas ajenas
    meshes = js.get("meshes", [])
    mesh_nodes = [n for n in nodes if "mesh" in n]
    stray = [n.get("name") for n in mesh_nodes if not str(n.get("name", "")).startswith("Tento_")]
    if stray:
        errors.append("nodos de malla fuera del personaje: %s" % stray)
    static = [n.get("name") for n in mesh_nodes if "skin" not in n and n.get("name") not in static_ok]
    if static:
        errors.append("mallas SIN skin (se quedan quietas en pose): %s" % static)
    if len({n.get("skin") for n in mesh_nodes if "skin" in n}) > 1:
        errors.append("las mallas usan skins distintos (esqueletos distintos)")
    for n in mesh_nodes:
        if "skin" in n and "JOINTS_0" not in meshes[n["mesh"]]["primitives"][0]["attributes"]:
            errors.append("malla con skin pero sin JOINTS_0: " + str(n.get("name")))
    # altura y escala: caja de los POSITION de las mallas (espacio local; las mallas llevan escala 1 si se aplicaron transformaciones)
    lo, hi = [1e9] * 3, [-1e9] * 3
    mast_mesh_ids = {n["mesh"] for n in mesh_nodes if n.get("name") == "Tento_mast"}   # el mastil (desplegado en reposo de malla) no cuenta para la altura del personaje
    for mi, m in enumerate(js.get("meshes", [])):
        if mi in mast_mesh_ids:
            continue
        for p in m.get("primitives", []):
            acc = js["accessors"][p["attributes"]["POSITION"]]
            if "min" in acc:
                lo = [min(a, b) for a, b in zip(lo, acc["min"])]
                hi = [max(a, b) for a, b in zip(hi, acc["max"])]
    size = [round(h - l, 3) for l, h in zip(lo, hi)]
    if size[1] < height_range[0] or size[1] > height_range[1]:
        errors.append("altura Y %.3f m fuera de %s: escala/orientacion mal (Y debe ser arriba)" % (size[1], height_range))
    scaled = [n["name"] for n in nodes if "scale" in n and any(abs(s - 1.0) > 1e-4 for s in n["scale"]) and n.get("name") in required_bones]
    if scaled:
        errors.append("huesos con escala distinta de 1: %s" % scaled)
    mats = [m.get("name") for m in js.get("materials", [])]
    for mn in expect_materials:
        if mn not in mats:
            errors.append("falta el material " + mn)
    tris = 0
    for m in js.get("meshes", []):
        for p in m.get("primitives", []):
            if "indices" in p and p.get("mode", 4) == 4:
                tris += js["accessors"][p["indices"]]["count"] // 3
    tracks = {c: len(a.get("channels", [])) for c, a in anims.items()}
    return {"glb": path, "bytes": os.path.getsize(path), "clips": sorted(anims), "channels": tracks, "size_xyz_m": size,
            "bones_in_glb": len([n for n in nodes if n.get("name") in required_bones]), "images": len(js.get("images", [])), "tris": tris,
            "clip_seconds": {c: round(max((js["accessors"][s_["input"]].get("max", [0])[0] for s_ in a.get("samplers", [])), default=0.0), 3) for c, a in anims.items()},
            "materials": mats, "errors": errors}


def _verdicts(g, v3b, fallback):
    out = {}
    for name in ("walk_limp", "walk_limp_slow"):
        P = g["LP"](**{**g["FIT"][name], **(g["FALLBACK"][name] if fallback else {}), **(g["V3B"][name] if v3b else {})})
        P.clear_tab = None
        if P.circ_x > 0.0 or P.hike > 0.0:
            g["solve_clear"](P)
        rep = g["limp_report"](name, P.N, 0.0, g["limp_windows"](P))
        flex = g["knee_flex_report"](name, P.N)
        r3b = g["limp_v3b_report"](name, P) if v3b else None
        chk = g["limp_check"](rep, flex, P, r3b)
        out[name] = {"report": rep, "flex_left": [round(x) for x in flex["Left"]], "flex_right": [round(x) for x in flex["Right"]], "check": chk, "failed": [k for k, v in chk.items() if not v], "P": P}
    return out


def _fix_rig(g, body):
    """Las librerias v2 buscan el armature 'Armature' y el cuerpo 'Tento_game': tras CADA exec de una libreria (el tumbado las recarga) se vuelven a fijar."""
    import bpy
    g["arm_obj"] = lambda: bpy.data.objects[g["ARM"]]
    g["BODY_OBJ"] = body


def frame_log(g, name, P):
    """Log por frame (plan v3d 11.7): cuerda cadera-tobillo de cada pierna, altura de Hips y suelo de cada pie, mas lo que guarde la escena del clip."""
    import bpy
    arm = g["arm_obj"](); pb = arm.pose.bones
    arm.animation_data.action = bpy.data.actions[name]
    rows = []
    for f in range(P.N + 1):
        bpy.context.scene.frame_set(f)
        row = {"f": f, "hips_z": round(pb["Hips"].head.z, 3)}
        for sd in ("Left", "Right"):
            row["chord_" + sd[0]] = round((pb[sd + "UpperLeg"].head - pb[sd + "Foot"].head).length, 3)
            row["ankle_z_" + sd[0]] = round(pb[sd + "Foot"].head.z, 3)
        rows.append(row)
    d = bpy.context.scene.get("limp_" + name)
    print("FRAMELOG", name, json.dumps({"rows": rows, "scene": {k: (list(d[k]) if hasattr(d[k], "__len__") and not isinstance(d[k], str) else d[k]) for k in d.keys()} if d else None}, default=str))


def main(argv):
    import bpy                                                      # noqa: solo dentro de Blender
    import functools
    out = OUT_GLB
    body = BODY_OBJ_DEFAULT
    fallback, v3b, force = "--fallback" in argv, "--no-v3b" not in argv, "--force" in argv
    do_valid, do_lying, do_export = "--validate" in argv, "--lying" in argv, "--export" in argv
    real = "--real" in argv
    if "--cine-lying" in argv:                                      # alias: tumbado + clip cine_lying en el glb
        do_lying = True; argv = argv + ["--with-lying"]
    if "--out" in argv:
        out = argv[argv.index("--out") + 1]
    if "--body" in argv:
        body = argv[argv.index("--body") + 1]
    g = globals()
    g["print"] = functools.partial(print, flush=True)
    exec(open(LIMP_SCRIPT, encoding="utf-8").read(), g)             # trae arm_obj, build_all, limp_report, ... al espacio global
    g["BODY_OBJ"] = body
    exec(open(ADAPT, encoding="utf-8").read(), g)                   # rig v3.1: ARM, helpers, IK generico, patas igualadas
    if real:
        _fix_rig(g, body)
    print("MESHES:", [o.name for o in bpy.data.objects if o.type == "MESH"])
    g["lighten_scene"]()
    bpy.context.scene.render.fps = 30; bpy.context.scene.render.fps_base = 1.0   # el diseno de la cojera asume 30 fps (speed_mps_at_30fps); el tumbado lo fijaba, sin el quedaba a 24
    if not real:
        g["add_helpers"]()
    miss = g["check_v3_bones"]()
    miss += [b for b in REQUIRED_BONES if b not in g["arm_obj"]().pose.bones and b not in miss]
    if miss:
        print("TENTO_V31_EXPORT", json.dumps({"error": "faltan huesos (devolver a Bruno, no renombrar aqui)", "missing": miss}))
        return 2
    if real:
        summary = {"calibrate_raw_v3": g["calibrate_v3"](), "real_setup": g["real_setup"]()}
    else:
        summary = {"calibrate_raw_v3": g["calibrate_v3"](), "configure": g["configure"]()}
    print("CAL", summary)
    v = _verdicts(g, v3b, fallback) if False else None
    if real:                                                        # v3d: v3c_pick escribe sg/sb/b0/drop_max en FIT antes de build_all
        summary["pick"] = {c: {k: v for k, v in g["v3c_pick"](c).items() if k != "table"} for c in ("walk_limp", "walk_limp_slow")}
        print("PICK", json.dumps(summary["pick"], default=str))
    summary["build"] = g["build_all"](fallback=fallback, v3b=v3b)
    verdicts = _verdicts(g, v3b, fallback)
    summary["limp"] = {n: {k: x for k, x in d.items() if k != "P"} for n, d in verdicts.items()}
    summary["failed_checks"] = {n: d["failed"] for n, d in verdicts.items()}
    print("LIMP", json.dumps(summary["limp"], default=str))
    if real:
        for n in ("walk_limp", "walk_limp_slow"):
            frame_log(g, n, verdicts[n]["P"])
    print("FAILED", summary["failed_checks"])
    import bpy as _b
    steps = {}
    for n, fr in (("walk_limp", 20), ("walk_limp_slow", 30)):
        d = _b.context.scene["limp_" + n]
        steps[n] = {"frames": fr, "cycle_m": round(2 * float(d["S"]), 3), "speed_mps_at_30fps": round(2 * float(d["S"]) * 30.0 / fr, 3), "S_half": round(float(d["S"]), 3)}
    summary["steps"] = steps
    print("STEPS", steps)
    if do_valid:
        os.makedirs(PREV_DIR, exist_ok=True)
        g["PREV"] = PREV_DIR
        res = {}
        for name, tag in (("walk_limp", "walk"), ("walk_limp_slow", "slow")):
            res[name] = g["limp_validation"](name, PREV_DIR + "/limp_%s_triptico.png" % tag, silhouette_path=PREV_DIR + "/limp_%s_silueta4m.png" % tag,
                                              trail_path=PREV_DIR + "/limp_%s_estela.png" % tag)
        res["idle"] = g["limp_strip"]("idle_limp", (0, 30, 54, 80), PREV_DIR + "/limp_idle.png")
        print("VALID", json.dumps(res, default=str))
    clips = dict(CLIPS)
    if do_lying:
        _arm0 = g["ARM"]
        _ro = bpy.data.objects.get(_arm0) if real else None
        if _ro is not None:                                         # el script del tumbado busca el armature 'Armature' al cargarse (A10d)
            _ro.name = "Armature"
        try:
            exec(open(LYING_SCRIPT, encoding="utf-8").read(), g)
        finally:
            if _ro is not None:
                _ro.name = _arm0
        exec(open(ADAPT, encoding="utf-8").read(), g)               # el script de Yumiko vuelve a cargar las librerias v2: se reaplican las adaptaciones (idempotente)
        g["BODY_OBJ"] = body
        if real:
            _fix_rig(g, body)
            print("LYING minz_by (reposo):", g["_ly_minz_by"]())
            g["real_setup"]()
        else:
            g["configure"]()
        g["PREV"] = LYING_DIR
        print("LYING bones:", g["ly_check_bones"]())
        print("LYING fit:", g["ly_fit"]())
        print("LYING build:", g["build_cine_lying"]())
        rep = g["lying_report"]()
        print("LYING report:", rep)
        print("LYING strips:", g["lying_strips"](LYING_DIR))
        summary["lying"] = rep
        if "--with-lying" in argv:
            clips["cine_lying"] = CLIP_LYING
    if "--a14-clips" in argv:                                       # gestos A14: deben existir como acciones en el .blend (si no, error claro)
        absent = [n for n, v in CLIPS_A14.items() if v[0] not in bpy.data.actions]
        if absent:
            print("TENTO_V31_EXPORT", json.dumps({"error": "faltan acciones A14 en el .blend (correr tento_v31_A14_gestures.py --a14 --save antes)", "missing": absent}))
            return 2
        clips.update(CLIPS_A14)
    if "--flag5-clips" in argv:
        absent = [n for n, v in CLIPS_FLAG5.items() if v[0] not in bpy.data.actions]
        if absent:
            print("TENTO_V31_EXPORT", json.dumps({"error": "faltan acciones flag v5 en el .blend (paso flag5 del build)", "missing": absent}))
            return 2
        clips.update(CLIPS_FLAG5)
    if "--flag-throw-clip" in argv and "flag_throw" in bpy.data.actions:   # T-399b: opcional; sin la accion no cambia nada. Rango = frame_range de la accion (36 f en T-394)
        clips["flag_throw"] = ("flag_throw", 0, int(round(bpy.data.actions["flag_throw"].frame_range[1])))
        print("FLAG_THROW incluido", clips["flag_throw"])
    if any(summary["failed_checks"].values()) and not force and do_export:
        print("TENTO_V31_EXPORT", json.dumps(summary, default=str))
        return 2
    if do_export:
        if not real:
            g["strip_helpers"]()
        exec(open(ROOT + "/tools/lib/blender/export_rig_glb.py", encoding="utf-8").read(), g)
        summary["export"] = g["export_rig"](out, clips, exclude_names=("A3ground",), exclude_name_parts=EXCLUDE_NAME_PARTS, only_types=("ARMATURE", "MESH"))
        summary["verify"] = verify_glb(out, expect_clips=tuple(clips), expect_materials=("tento_props_extra",) if real else ())
        print("TENTO_V31_EXPORT", json.dumps(summary, default=str))
        return 3 if summary["verify"]["errors"] else 0
    return 0


if __name__ == "__main__":
    if "--verify" in sys.argv:
        r = verify_glb(sys.argv[sys.argv.index("--verify") + 1], expect_clips=tuple(CLIPS) + (("cine_lying",) if "--with-lying" in sys.argv else ()) + (tuple(CLIPS_A14) if "--with-a14" in sys.argv else ()) + (tuple(CLIPS_FLAG5) if "--with-flag5" in sys.argv else ()) + (("flag_throw",) if "--with-flag-throw" in sys.argv else ()), expect_mast=True if "--with-mast" in sys.argv else None)
        print(json.dumps(r, indent=1))
        sys.exit(3 if r["errors"] else 0)
    try:
        import bpy                                                  # noqa
    except ImportError:
        sys.exit("Ejecutar con blender.exe -b <rig>.blend --python este_fichero -- [opciones] o con --verify <glb>")
    code = main(_argv())
    sys.exit(code)
