"""prop_check.py - T-427 (Miriam): validador reutilizable de props 3D. SOLO LECTURA (nunca guarda el .blend).
    python tools/lib/blender/prop_check.py <prop.blend> [--limits limites.json] [--out informe.json]
    blender.exe -b <prop.blend> --python tools/lib/blender/prop_check.py -- [--limits l.json] [--out o.json]
Doble entrada: sin bpy relanza `blender -b` (var BLENDER = exe). Escribe un JSON (medidas, tris, materiales, texturas,
origen, transformaciones, `criterios` pasa/falla) y sale 0 si todo pasa, 1 si algo falla, 2 si no se pudo medir.
Ejes de Blender (Z arriba); en Godot Y = Z de Blender. Solo cuentan los objetos MESH visibles (con modificadores evaluados).
Limites (JSON, todas las claves opcionales; sin clave no se comprueba ese criterio):
  dims_min / dims_max   [x,y,z] m (bbox mundo, X ancho, Y fondo, Z alto)
  max_tris              triangulos totales
  max_tex_res           lado mayor de textura en px
  origin                "base_center" (centro XY de la base, Z=base) | "base_corner" | "center" (centro del bbox) | "world0" (solo bbox sobre z>=0)
  origin_tol            m (por defecto 0.01)
  name_prefixes         [prefijos]: objetos y materiales deben empezar por alguno
  require_applied       true: escala 1 y rotacion 0 en todas las mallas (def. false)
  require_maps          ["base_color","normal","roughness"]: canales que el Principled debe tener (valor o textura segun 'tex'):
  require_textures      true: esos canales deben venir de imagen (def. false = basta el Principled)
  max_materials         numero maximo de materiales
Criterios del informe: dims, tris, tex_res, origin, prefixes, applied, principled, maps, materials_count."""
import json, os, subprocess, sys

DEFAULT_TOL = 0.01


def _args(argv):
    a = argv[argv.index("--") + 1:] if "--" in argv else argv[1:]
    blend, limits, out, i = None, None, None, 0
    while i < len(a):
        if a[i] == "--limits": limits = a[i + 1]; i += 2
        elif a[i] == "--out": out = a[i + 1]; i += 2
        elif blend is None and a[i].lower().endswith(".blend"): blend = a[i]; i += 1
        else: i += 1
    return blend, limits, out


def _linked_image(sock, depth=0):
    """Imagen que alimenta un socket (a traves de NormalMap/ColorRamp/etc.), o None."""
    if not sock.is_linked or depth > 4:
        return None
    n = sock.links[0].from_node
    if n.type == "TEX_IMAGE":
        return n.image
    for s in n.inputs:
        im = _linked_image(s, depth + 1)
        if im:
            return im
    return None


def measure():
    import bpy
    from mathutils import Vector
    dg = bpy.context.evaluated_depsgraph_get()
    objs = [o for o in bpy.data.objects if o.type == "MESH" and o.visible_get(view_layer=bpy.context.view_layer) or (o.type == "MESH" and not o.hide_viewport and not o.hide_render)]
    lo, hi = Vector((1e9,) * 3), Vector((-1e9,) * 3)
    tris, per, mats, unapplied = 0, [], {}, []
    for o in objs:
        eo = o.evaluated_get(dg)
        me = eo.to_mesh()
        t = sum(len(p.vertices) - 2 for p in me.polygons)
        tris += t
        for v in me.vertices:
            w = eo.matrix_world @ v.co
            lo = Vector(map(min, lo, w)); hi = Vector(map(max, hi, w))
        eo.to_mesh_clear()
        s, r = o.matrix_world.to_scale(), o.matrix_world.to_euler()
        ok = all(abs(x - 1) < 1e-4 for x in s) and all(abs(x) < 1e-4 for x in r)
        if not ok:
            unapplied.append(o.name)
        per.append({"name": o.name, "tris": t, "scale": [round(x, 4) for x in s],
                    "rotation_deg": [round(__import__("math").degrees(x), 3) for x in r], "applied": ok})
        for sl in o.material_slots:
            if sl.material:
                mats[sl.material.name] = sl.material
    if not objs:
        return None
    dims = hi - lo
    center = (lo + hi) / 2
    # origen del mundo (0,0,0) respecto a la base: offset desde el centro de la base y desde la esquina min
    base_center = Vector((center.x, center.y, lo.z))
    origin = {"bbox_min": [round(x, 4) for x in lo], "bbox_max": [round(x, 4) for x in hi],
              "offset_from_base_center": [round(x, 4) for x in (Vector((0, 0, 0)) - base_center)],
              "offset_from_base_corner": [round(x, 4) for x in (Vector((0, 0, 0)) - lo)],
              "offset_from_center": [round(x, 4) for x in (Vector((0, 0, 0)) - center)]}
    mrep, textures = [], {}
    for name, m in mats.items():
        pb = next((n for n in (m.node_tree.nodes if m.use_nodes and m.node_tree else []) if n.type == "BSDF_PRINCIPLED"), None)
        e = {"name": name, "principled": pb is not None}
        if pb:
            for key, sk in (("base_color", "Base Color"), ("normal", "Normal"), ("roughness", "Roughness")):
                s = pb.inputs[sk]
                im = _linked_image(s)
                e[key] = {"linked": s.is_linked, "image": im.name if im else None}
                if not s.is_linked and key != "normal":
                    d = s.default_value
                    e[key]["value"] = [round(x, 4) for x in d] if hasattr(d, "__len__") else round(d, 4)
                if im:
                    textures[im.name] = {"size": list(im.size), "colorspace": im.colorspace_settings.name,
                                         "path": bpy.path.abspath(im.filepath) if im.filepath else "(empaquetada/generada)"}
        mrep.append(e)
    return {"blend": bpy.data.filepath, "objects": per, "object_count": len(objs),
            "dims_m": {"x": round(dims.x, 4), "y": round(dims.y, 4), "z": round(dims.z, 4)},
            "tris": tris, "origin": origin, "unapplied": unapplied, "materials": mrep, "textures": textures}


def evaluate(rep, L):
    c = {}

    def put(k, ok, msg):
        c[k] = {"pass": bool(ok), "detail": msg}
    d = [rep["dims_m"][k] for k in "xyz"]
    if "dims_min" in L or "dims_max" in L:
        mn, mx = L.get("dims_min", [0, 0, 0]), L.get("dims_max", [1e9] * 3)
        put("dims", all(mn[i] <= d[i] <= mx[i] for i in range(3)), "medido %s, min %s, max %s" % (d, mn, mx))
    if "max_tris" in L:
        put("tris", rep["tris"] <= L["max_tris"], "%d de max %d" % (rep["tris"], L["max_tris"]))
    if "max_tex_res" in L:
        big = max([max(t["size"]) for t in rep["textures"].values()] or [0])
        put("tex_res", big <= L["max_tex_res"], "lado mayor %d de max %d (%d texturas)" % (big, L["max_tex_res"], len(rep["textures"])))
    if "origin" in L:
        tol, o = L.get("origin_tol", DEFAULT_TOL), rep["origin"]
        mode = L["origin"]
        if mode == "world0":
            ok, msg = o["bbox_min"][2] >= -tol, "bbox z min %s" % o["bbox_min"][2]
        else:
            off = o[{"base_center": "offset_from_base_center", "base_corner": "offset_from_base_corner", "center": "offset_from_center"}[mode]]
            ok, msg = all(abs(x) <= tol for x in off), "origen respecto a %s = %s (tol %s)" % (mode, off, tol)
        put("origin", ok, msg)
    if "name_prefixes" in L:
        pf = tuple(L["name_prefixes"])
        bad = [o["name"] for o in rep["objects"] if not o["name"].startswith(pf)] + \
              [m["name"] for m in rep["materials"] if not m["name"].startswith(pf)]
        put("prefixes", not bad, "fuera de prefijo: %s" % bad if bad else "ok")
    if L.get("require_applied"):
        put("applied", not rep["unapplied"], "sin aplicar: %s" % rep["unapplied"] if rep["unapplied"] else "ok")
    if "require_maps" in L or L.get("require_principled"):
        put("principled", bool(rep["materials"]) and all(m["principled"] for m in rep["materials"]),
            "%d materiales, Principled: %s" % (len(rep["materials"]), [m["name"] for m in rep["materials"] if m["principled"]]))
    if "require_maps" in L:
        tex = L.get("require_textures", False)
        miss = []
        for m in rep["materials"]:
            for k in L["require_maps"]:
                e = m.get(k, {})
                if not (e.get("image") if tex else (e.get("linked") or k != "normal")):
                    miss.append("%s.%s" % (m["name"], k))
        put("maps", not miss, "faltan %s" % miss if miss else "ok")
    if "max_materials" in L:
        put("materials_count", len(rep["materials"]) <= L["max_materials"], "%d de max %d" % (len(rep["materials"]), L["max_materials"]))
    return c


def run(blend, limits, out):
    import bpy
    if blend and os.path.abspath(blend) != os.path.abspath(bpy.data.filepath or ""):
        bpy.ops.wm.open_mainfile(filepath=blend)
    L = json.load(open(limits, encoding="utf-8")) if limits else {}
    rep = measure()
    if rep is None:
        print("FAIL: sin mallas"); return 2
    rep["limits"] = L
    rep["criterios"] = evaluate(rep, L)
    rep["pass"] = all(v["pass"] for v in rep["criterios"].values())
    if out:
        os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
        json.dump(rep, open(out, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    d = rep["dims_m"]
    print("prop_check %s: %.3f x %.3f x %.3f m, %d tris, %d mats, %d tex" % (os.path.basename(rep["blend"]), d["x"], d["y"], d["z"], rep["tris"], len(rep["materials"]), len(rep["textures"])))
    for k, v in rep["criterios"].items():
        print("%s %s: %s" % ("PASS" if v["pass"] else "FAIL", k, v["detail"]))
    print("RESULTADO:", "PASS" if rep["pass"] else "FAIL")
    return 0 if rep["pass"] else 1


if __name__ == "__main__":
    try:
        import bpy  # noqa
        code = run(*_args(sys.argv))
        sys.exit(code)
    except ImportError:
        blend, limits, out = _args(sys.argv)
        exe = os.environ.get("BLENDER", "C:/Program Files/Blender Foundation/Blender 5.3/blender.exe")
        cmd = [exe, "-b", blend, "--python", os.path.abspath(__file__), "--"] + (["--limits", limits] if limits else []) + (["--out", out] if out else [])
        r = subprocess.run(cmd, capture_output=True, text=True)
        print("\n".join(l for l in r.stdout.splitlines() if l.startswith(("PASS", "FAIL", "prop_check", "RESULTADO"))))
        if r.returncode and "RESULTADO" not in r.stdout:
            print(r.stderr[-1500:])
        sys.exit(r.returncode)
