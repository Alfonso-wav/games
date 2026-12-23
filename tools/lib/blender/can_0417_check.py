"""can_0417_check.py - T-457 (Miriam): comprobador automatico de los criterios MEDIBLES del brief art/briefs/T-391-can_0417.md.
    python tools/lib/blender/can_0417_check.py <can_0417.blend|can_0417.glb> [--limits l.json] [--glb ruta.glb] [--strict] [--out informe.json]
    blender.exe -b <x.blend> --python tools/lib/blender/can_0417_check.py -- [mismos flags]      (tambien vale)
.blend: relanza `blender -b` (nunca el Blender con interfaz; var BLENDER = exe) solo para volcar el modelo; .glb: se lee en Python puro
(sin bpy). Una linea PASS/FAIL/SKIP por criterio; sale 0 si no hay FAIL, 1 si algo falla, 2 si no se pudo medir. SOLO LECTURA.
SKIP = no medible por geometria (pixel del albedo, dientes, abolladuras en el normal, ...) o falta el objeto opcional; `--strict` convierte SKIP en FAIL.
Reutiliza prop_check.py (evaluate/measure) para L1 y L10: no duplica sus medidas.
Criterios (ejes de Blender, Z arriba, metros):
 L1/*   prop_check con los limites de §3 (dims, tris, tex_res, origin base_center 0,01, prefijos, escala 1/rot 0, mapas, 1 material).
 L2     Ø del cuerpo 0,073-0,076: 2 x mediana del radio de los vertices en la franja z 0,02-0,09 (robusta a abolladuras/costura/solapa).
        Alto 0,113 +-0,002: solo si hay un objeto `can_0417_body` (o *_body); si no, SKIP (no se puede separar de tapa y asa).
 L4     solo si existe `can_0417_lid` (el brief no lo exige): centro en +Y y abierta 95-100 grados (+-3 de holgura por el pliegue); angulo del
        plano de la tapa (normal por PCA) medido desde cerrada, bisagra sobre X. Sin objeto -> SKIP.
 L5     Empty `can_0417_grip`: Z 0,170-0,178, <= 0,005 del eje en XY, hijo de un objeto can_0417*.
 L6     la base apoya plana: los vertices a <=0,5 mm del minimo cubren >= 0,06 m en X e Y (no hay punta ni anilla). Abolladuras -> SKIP.
 L11    el glb existe (game/assets/models/props/can_0417.glb o --glb), tiene una malla can_0417* y el nodo can_0417_grip.
 L3, L6 abolladuras, L7, L8, L9 no son geometricos: SKIP explicito."""
import json, math, os, struct, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
DEFAULT_GLB = os.path.join(ROOT, "game", "assets", "models", "props", "can_0417.glb")
BLENDER = os.environ.get("BLENDER", "C:/Program Files/Blender Foundation/Blender 5.3/blender.exe")
sys.path.insert(0, HERE)

# Limites del brief §3 (se pueden sustituir con --limits)
LIMITS = {"dims_min": [0.074, 0.074, 0.160], "dims_max": [0.090, 0.100, 0.195], "max_tris": 1200, "max_tex_res": 1024,
          "origin": "base_center", "origin_tol": 0.01, "name_prefixes": ["can_0417", "ms_can_0417"], "require_applied": True,
          "require_maps": ["base_color", "normal", "roughness"], "max_materials": 1}
GRIP_Z, GRIP_XY = (0.170, 0.178), 0.005
BODY_D, BODY_H, BODY_H_TOL = (0.073, 0.076), 0.113, 0.002
LID_ANGLE, LID_TOL = (95.0, 100.0), 3.0
SLICE = (0.02, 0.09)
FLAT_SPAN, FLAT_BAND = 0.06, 0.0005


# ---------------------------------------------------------------- modelo desde .blend (necesita bpy)
def model_from_blend():
    import bpy
    import prop_check
    rep = prop_check.measure()
    if rep is None:
        return None
    dg = bpy.context.evaluated_depsgraph_get()
    meshes, empties = [], []
    for o in bpy.data.objects:
        par = o.parent.name if o.parent else None
        if o.type == "MESH" and (o.visible_get(view_layer=bpy.context.view_layer) or (not o.hide_viewport and not o.hide_render)):
            eo = o.evaluated_get(dg)
            me = eo.to_mesh()
            vs = [[round(c, 6) for c in (eo.matrix_world @ v.co)] for v in me.vertices]
            eo.to_mesh_clear()
            meshes.append({"name": o.name, "parent": par, "verts": vs})
        elif o.type == "EMPTY":
            empties.append({"name": o.name, "parent": par, "pos": [round(c, 6) for c in o.matrix_world.translation]})
    return {"kind": "blend", "rep": rep, "meshes": meshes, "empties": empties}


# ---------------------------------------------------------------- modelo desde .glb (Python puro)
def _mat_mul(a, b):  # 4x4 column-major como glTF
    return [sum(a[k * 4 + r] * b[c * 4 + k] for k in range(4)) for c in range(4) for r in range(4)]


def _node_matrix(n):
    if "matrix" in n:
        return list(n["matrix"])
    t, q, s = n.get("translation", [0, 0, 0]), n.get("rotation", [0, 0, 0, 1]), n.get("scale", [1, 1, 1])
    x, y, z, w = q
    r = [1 - 2 * (y * y + z * z), 2 * (x * y + z * w), 2 * (x * z - y * w), 0,
         2 * (x * y - z * w), 1 - 2 * (x * x + z * z), 2 * (y * z + x * w), 0,
         2 * (x * z + y * w), 2 * (y * z - x * w), 1 - 2 * (x * x + y * y), 0, 0, 0, 0, 1]
    for c in range(3):
        for k in range(3):
            r[c * 4 + k] *= s[c]
    r[12], r[13], r[14] = t
    return r


def _xf(m, p):
    return [m[0] * p[0] + m[4] * p[1] + m[8] * p[2] + m[12], m[1] * p[0] + m[5] * p[1] + m[9] * p[2] + m[13],
            m[2] * p[0] + m[6] * p[1] + m[10] * p[2] + m[14]]


def _g2b(p):  # glTF (Y arriba) -> Blender (Z arriba)
    return [round(p[0], 6), round(-p[2], 6), round(p[1], 6)]


def read_glb(path):
    with open(path, "rb") as f:
        data = f.read()
    if data[:4] != b"glTF":
        raise ValueError("no es un glb")
    off, js, binc = 12, None, b""
    while off < len(data):
        ln, ty = struct.unpack("<I4s", data[off:off + 8])
        chunk = data[off + 8:off + 8 + ln]
        if ty == b"JSON":
            js = json.loads(chunk)
        elif ty == b"BIN\x00":
            binc = chunk
        off += 8 + ln
    return js, binc


def _accessor(js, binc, idx):
    a = js["accessors"][idx]
    bv = js["bufferViews"][a["bufferView"]]
    base = bv.get("byteOffset", 0) + a.get("byteOffset", 0)
    ncomp = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}[a["type"]]
    fmt, size = {5126: ("f", 4), 5125: ("I", 4), 5123: ("H", 2), 5121: ("B", 1)}[a["componentType"]]
    stride = bv.get("byteStride") or size * ncomp
    return [struct.unpack_from("<" + fmt * ncomp, binc, base + i * stride) for i in range(a["count"])]


def _png_size(js, binc, im):
    if "bufferView" in im:
        bv = js["bufferViews"][im["bufferView"]]
        o = bv.get("byteOffset", 0)
        if binc[o + 1:o + 4] == b"PNG":
            return list(struct.unpack(">II", binc[o + 16:o + 24]))
    return [0, 0]


def model_from_glb(path):
    js, binc = read_glb(path)
    nodes = js.get("nodes", [])
    parent = {}
    for i, n in enumerate(nodes):
        for c in n.get("children", []):
            parent[c] = i
    world = {}

    def wm(i):
        if i not in world:
            m = _node_matrix(nodes[i])
            world[i] = _mat_mul(wm(parent[i]), m) if i in parent else m
        return world[i]
    meshes, empties, mats_used, tris = [], [], {}, 0
    for i, n in enumerate(nodes):
        pn = nodes[parent[i]].get("name") if i in parent else None
        if "mesh" not in n:
            empties.append({"name": n.get("name", ""), "parent": pn, "pos": _g2b(_xf(wm(i), [0, 0, 0]))})
            continue
        vs = []
        for pr in js["meshes"][n["mesh"]]["primitives"]:
            vs += [_g2b(_xf(wm(i), p)) for p in _accessor(js, binc, pr["attributes"]["POSITION"])]
            tris += (js["accessors"][pr["indices"]]["count"] if "indices" in pr else js["accessors"][pr["attributes"]["POSITION"]]["count"]) // 3
            if "material" in pr:
                mats_used[pr["material"]] = True
        meshes.append({"name": n.get("name", ""), "parent": pn, "verts": vs})
    # reporte tipo prop_check
    allv = [v for m in meshes for v in m["verts"]]
    if not allv:
        return None
    lo, hi = [min(v[k] for v in allv) for k in range(3)], [max(v[k] for v in allv) for k in range(3)]
    ctr = [(lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2]
    rnd = lambda l: [round(x, 4) for x in l]
    mrep, textures = [], {}
    for mi in mats_used:
        m = js["materials"][mi]
        pbr = m.get("pbrMetallicRoughness", {})
        e = {"name": m.get("name", "mat%d" % mi), "principled": True}
        for key, tex in (("base_color", pbr.get("baseColorTexture")), ("normal", m.get("normalTexture")), ("roughness", pbr.get("metallicRoughnessTexture"))):
            im = None
            if tex is not None:
                src = js["textures"][tex["index"]].get("source")
                if src is not None:
                    im = js["images"][src]
                    nm = im.get("name", "img%d" % src)
                    textures[nm] = {"size": _png_size(js, binc, im), "colorspace": "?", "path": "(glb)"}
            e[key] = {"linked": tex is not None, "image": im.get("name", "img") if im else None}
        mrep.append(e)
    rep = {"blend": path, "objects": [{"name": m["name"], "applied": True} for m in meshes], "object_count": len(meshes),
           "dims_m": {"x": round(hi[0] - lo[0], 4), "y": round(hi[1] - lo[1], 4), "z": round(hi[2] - lo[2], 4)}, "tris": tris,
           "origin": {"bbox_min": rnd(lo), "bbox_max": rnd(hi),
                      "offset_from_base_center": rnd([-ctr[0], -ctr[1], -lo[2]]), "offset_from_base_corner": rnd([-lo[0], -lo[1], -lo[2]]),
                      "offset_from_center": rnd([-(lo[k] + hi[k]) / 2 for k in range(3)])},
           "unapplied": [], "materials": mrep, "textures": textures}
    return {"kind": "glb", "rep": rep, "meshes": meshes, "empties": empties}


# ---------------------------------------------------------------- geometria
def _median(l):
    l = sorted(l)
    return l[len(l) // 2] if len(l) % 2 else (l[len(l) // 2 - 1] + l[len(l) // 2]) / 2


def plane_normal(pts):
    """Normal del plano de mejor ajuste (autovector menor de la covarianza, iteracion de potencias sobre tI - C)."""
    n = len(pts)
    c = [sum(p[k] for p in pts) / n for k in range(3)]
    C = [[sum((p[i] - c[i]) * (p[j] - c[j]) for p in pts) / n for j in range(3)] for i in range(3)]
    t = C[0][0] + C[1][1] + C[2][2]
    M = [[(t if i == j else 0) - C[i][j] for j in range(3)] for i in range(3)]
    v = [0.31, 0.52, 0.79]
    for _ in range(300):
        w = [sum(M[i][j] * v[j] for j in range(3)) for i in range(3)]
        s = math.sqrt(sum(x * x for x in w)) or 1
        v = [x / s for x in w]
    return v, c


def lid_angle_deg(verts):
    """Angulo de apertura (0 = cerrada, mira a -Y desde la bisagra; 90 = vertical; >90 = hacia atras) con bisagra en X."""
    (nx, ny, nz), _ = plane_normal(verts)
    dy, dz = nz, -ny  # n x X
    if dz < 0:
        dy, dz = -dy, -dz
    return math.degrees(math.atan2(dz, -dy))


# ---------------------------------------------------------------- criterios
def evaluate(model, glb_path, limits, strict=False):
    import prop_check
    R = []

    def put(cid, status, msg):
        R.append((cid, status, msg))
    rep, meshes, empties = model["rep"], model["meshes"], model["empties"]
    for k, v in prop_check.evaluate(rep, limits).items():
        put("L1/" + k, "PASS" if v["pass"] else "FAIL", v["detail"])
    if model["kind"] == "glb" and not rep["textures"]:
        put("L10/texturas", "SKIP", "el glb no lleva imagenes embebidas legibles (PNG)")
    elif model["kind"] == "glb" and any(t["size"] == [0, 0] for t in rep["textures"].values()):
        put("L10/texturas", "SKIP", "alguna imagen del glb no es PNG: tamano no leido")

    lid = next((m for m in meshes if m["name"] == "can_0417_lid" or m["name"].endswith("_lid")), None)
    body = next((m for m in meshes if m["name"] == "can_0417_body" or m["name"].endswith("_body")), None)
    # L2 diametro
    src = (body["verts"] if body else [v for m in meshes if m is not lid for v in m["verts"]])
    ring = [math.hypot(v[0], v[1]) for v in src if SLICE[0] <= v[2] <= SLICE[1]]
    if len(ring) < 8:
        put("L2/diametro", "SKIP", "pocos vertices (%d) en la franja z %s: no se mide" % (len(ring), SLICE))
    else:
        d = 2 * _median(ring)
        put("L2/diametro", "PASS" if BODY_D[0] <= d <= BODY_D[1] else "FAIL", "diametro %.4f m, rango %s (franja z %s, %d vertices)" % (d, BODY_D, SLICE, len(ring)))
    if body:
        zs = [v[2] for v in body["verts"]]
        h = max(zs) - min(zs)
        put("L2/alto", "PASS" if abs(h - BODY_H) <= BODY_H_TOL else "FAIL", "alto del objeto %s = %.4f m, objetivo %.3f +-%.3f" % (body["name"], h, BODY_H, BODY_H_TOL))
    else:
        put("L2/alto", "SKIP", "sin objeto can_0417_body: alto del cuerpo no separable de tapa y asa")
    # L3
    put("L3", "SKIP", "dientes del filo y ausencia de anilla: revision visual")
    # L4 tapa
    if lid:
        cy = sum(v[1] for v in lid["verts"]) / len(lid["verts"])
        put("L4/bisagra+Y", "PASS" if cy > 0.03 else "FAIL", "centro de la tapa en y = %.4f (debe ser > 0,03: detras)" % cy)
        a = lid_angle_deg(lid["verts"])
        put("L4/angulo", "PASS" if LID_ANGLE[0] - LID_TOL <= a <= LID_ANGLE[1] + LID_TOL else "FAIL",
            "apertura %.1f grados, rango %s +-%s" % (a, LID_ANGLE, LID_TOL))
    else:
        put("L4", "SKIP", "sin objeto can_0417_lid (el brief no lo exige): bisagra y angulo no medibles aparte")
    # L5 grip
    grip = next((e for e in empties if e["name"] == "can_0417_grip"), None)
    if not grip:
        put("L5/grip", "FAIL", "no existe el Empty can_0417_grip")
    else:
        x, y, z = grip["pos"]
        put("L5/grip_z", "PASS" if GRIP_Z[0] <= z <= GRIP_Z[1] else "FAIL", "Z = %.4f, rango %s" % (z, GRIP_Z))
        put("L5/grip_xy", "PASS" if math.hypot(x, y) <= GRIP_XY else "FAIL", "distancia al eje = %.4f, max %s" % (math.hypot(x, y), GRIP_XY))
        put("L5/grip_hijo", "PASS" if (grip["parent"] or "").startswith("can_0417") else "FAIL", "padre = %s (debe ser can_0417*)" % grip["parent"])
    # L6 base plana
    allv = [v for m in meshes for v in m["verts"]]
    zmin = min(v[2] for v in allv)
    base = [v for v in allv if v[2] <= zmin + FLAT_BAND]
    sx, sy = max(v[0] for v in base) - min(v[0] for v in base), max(v[1] for v in base) - min(v[1] for v in base)
    put("L6/base_plana", "PASS" if sx >= FLAT_SPAN and sy >= FLAT_SPAN else "FAIL",
        "apoyo a z=%.4f: %d vertices, extension %.3f x %.3f (min %s)" % (zmin, len(base), sx, sy, FLAT_SPAN))
    put("L6/abolladuras", "SKIP", "van al normal, no en geometria: revision visual")
    for k, t in (("L7", "oxido: mascara del atlas"), ("L8", "roughness del atlas"), ("L9", "pixel del albedo y 0417 en -Y")):
        put(k, "SKIP", t + " (no geometrico)")
    # L11 glb
    if model["kind"] == "glb":
        gm = model
    elif os.path.isfile(glb_path):
        try:
            gm = model_from_glb(glb_path)
        except Exception as ex:
            gm = None
            put("L11/glb_legible", "FAIL", "%s: %s" % (glb_path, ex))
    else:
        gm = None
        put("L11/glb_existe", "FAIL", "no existe %s" % glb_path)
    if gm:
        put("L11/glb_existe", "PASS", glb_path if model["kind"] == "blend" else model["rep"]["blend"])
        names = [m["name"] for m in gm["meshes"]]
        put("L11/glb_malla", "PASS" if any(n.startswith("can_0417") for n in names) else "FAIL", "mallas: %s" % names)
        put("L11/glb_grip", "PASS" if any(e["name"] == "can_0417_grip" for e in gm["empties"]) else "FAIL", "nodos: %s" % [e["name"] for e in gm["empties"]])
    if strict:
        R = [(c, "FAIL" if s == "SKIP" else s, m + (" [strict]" if s == "SKIP" else "")) for c, s, m in R]
    return R


# ---------------------------------------------------------------- CLI
def parse(argv):
    a = argv[argv.index("--") + 1:] if "--" in argv else argv[1:]
    o = {"input": None, "limits": None, "glb": DEFAULT_GLB, "out": None, "strict": False, "dump": None}
    i = 0
    while i < len(a):
        if a[i] in ("--limits", "--glb", "--out", "--dump") and i + 1 < len(a):
            o[a[i][2:]] = a[i + 1]; i += 2
        elif a[i] == "--strict":
            o["strict"] = True; i += 1
        elif o["input"] is None and a[i].lower().endswith((".blend", ".glb")):
            o["input"] = a[i]; i += 1
        else:
            i += 1
    return o


def report(model, o):
    limits = json.load(open(o["limits"], encoding="utf-8")) if o["limits"] else LIMITS
    R = evaluate(model, o["glb"], limits, o["strict"])
    for c, s, m in R:
        print("%s %s: %s" % (s, c, m))
    fails = [c for c, s, _ in R if s == "FAIL"]
    ok = not fails
    print("RESULTADO: %s (%d PASS, %d FAIL, %d SKIP)" % ("PASS" if ok else "FAIL", sum(s == "PASS" for _, s, _ in R), len(fails), sum(s == "SKIP" for _, s, _ in R)))
    if o["out"]:
        os.makedirs(os.path.dirname(os.path.abspath(o["out"])), exist_ok=True)
        json.dump({"input": o["input"], "pass": ok, "criterios": [{"id": c, "estado": s, "detalle": m} for c, s, m in R]},
                  open(o["out"], "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    return 0 if ok else 1


def main(argv):
    o = parse(argv)
    try:
        import bpy  # noqa
        in_blender = True
    except ImportError:
        in_blender = False
    if in_blender:
        model = model_from_blend()
        if o["dump"]:  # modo worker: volcar y salir
            json.dump(model, open(o["dump"], "w"))
            return 0
        o["input"] = o["input"] or bpy.data.filepath
        if model is None:
            print("FAIL: sin mallas"); return 2
        return report(model, o)
    if not o["input"] or not os.path.isfile(o["input"]):
        print("FAIL: falta el fichero .blend/.glb (%s)" % o["input"]); return 2
    if o["input"].lower().endswith(".glb"):
        model = model_from_glb(o["input"])
    else:
        dump = os.path.join(tempfile.mkdtemp(prefix="can_0417_check_"), "model.json")
        r = subprocess.run([BLENDER, "-b", o["input"], "--python", os.path.abspath(__file__), "--", "--dump", dump], capture_output=True, text=True)
        if not os.path.isfile(dump):
            print("FAIL: Blender no pudo volcar el modelo\n" + (r.stderr or r.stdout)[-1200:]); return 2
        model = json.load(open(dump))
        model["rep"]["blend"] = o["input"]
    if model is None:
        print("FAIL: sin mallas"); return 2
    print("can_0417_check %s" % os.path.basename(o["input"]))
    return report(model, o)


if __name__ == "__main__":
    sys.exit(main(sys.argv))
