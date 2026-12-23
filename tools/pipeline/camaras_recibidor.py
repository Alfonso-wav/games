"""T-629.9a: hoja comparativa de camaras del recibidor (aproximacion en Blender, no captura del juego).

Uso (Blender sin interfaz, no ocupa el carril del Blender abierto):
  "C:/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b --python tools/pipeline/camaras_recibidor.py -- <salida_dir>
Luego, con Python normal (necesita Pillow):
  python tools/pipeline/camaras_recibidor.py <salida_dir> <hoja.png>

Que hace (modo Blender): carga house_exterior.glb + house_interior.glb, los mueve (+2,49; -0,6; -3,90 en ejes Godot),
pone el tablero 7x3 (losa 0,95 m), 3 losas abiertas con numeros inclinados 60 grados, Tento a 1,40 m, y renderiza
fixed_high, dollhouse (hoy) y dollhouse sin pared sur (recortada solo en memoria). Camaras leidas de house_hall.json
(FOV vertical). Ocultado = el de house_hall.gd (prefijos + 'ceil'); lo oculto conserva sombra (visible_camera=False).
Escribe stats.json con losas visibles por vista (rayos a 5 puntos por losa) y objetos que cruzan la camara.
Ejes: Blender = (x, -z, y) respecto a Godot.
"""
import sys, os, json, math

ROOT = "."
HIDE_PREFIXES = ["tower_", "bedroom_", "corridor_", "blanket", "slate", "dial", "cloth", "study_ceil", "recib_ceil"]
OFFSET = (2.49, 3.9, -0.6)  # Godot (2.49,-0.6,-3.9) -> Blender
MINES = [(1, 2), (1, 3), (1, 5), (2, 0)]
CLEARED = [(0, 1), (0, 2), (0, 3)]
W, H = 7, 3


def g2b(x, y, z):
    return (x, -z, y)


def blender_main(out):
    import bpy, bmesh
    from mathutils import Vector, Matrix
    cfg = json.load(open(ROOT + "/game/data/minesweeper3d/levels/house_hall.json", encoding="utf-8"))
    views = cfg["camera"]["fixed_views"]
    glyph = cfg["glyph_3d"]
    os.makedirs(out, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene

    def imp(path):
        before = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=ROOT + "/game/assets/models/" + path)
        return [o for o in bpy.data.objects if o not in before]

    house = imp("buildings/house_exterior.glb") + imp("rooms/house_interior.glb")
    for o in house:
        if o.parent is None:
            o.location = Vector(o.location) + Vector(OFFSET)
    bpy.context.view_layer.update()
    door = [o for o in house if o.name.lower().startswith("door_main")]

    def matches(o):
        low = o.name.lower()
        return any(low.startswith(p) or ("_" + p) in low for p in HIDE_PREFIXES) or "ceil" in low

    def descend(o, acc):
        acc.add(o)
        for c in o.children:
            descend(c, acc)

    hide_above = set()
    for o in house:
        if matches(o):
            descend(o, hide_above)
    hide_door = set()
    for d in door:
        descend(d, hide_door)

    # tablero
    def cell_b(col, row):
        return (col + 0.5, row + 0.5, 0.0)

    props = []
    for row in range(H):
        for col in range(W):
            kind = "tile_open" if (row, col) in CLEARED else "tile_covered"
            objs = imp("board/%s.glb" % kind)
            for o in objs:
                if o.parent is None:
                    o.scale = (0.5, 0.5, 0.5)  # losa de 1,9 m -> 0,95 m
                    o.location = cell_b(col, row)
                    o.name = "TILE_%s_%d_%d" % (kind, row, col)
            props += objs
    # numeros
    def n_of(row, col):
        return sum(1 for (r, c) in MINES if abs(r - row) <= 1 and abs(c - col) <= 1)
    emis = bpy.data.materials.new("glyph")
    emis.use_nodes = True
    bsdf = next(n for n in emis.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = (1.0, 0.75, 0.3, 1)
    for k in ("Emission Color",):
        if k in bsdf.inputs:
            bsdf.inputs[k].default_value = (1.0, 0.6, 0.2, 1)
    if "Emission Strength" in bsdf.inputs:
        bsdf.inputs["Emission Strength"].default_value = 3.0
    tilt = glyph["fixed_tilt_deg"]
    for (row, col) in CLEARED:
        cu = bpy.data.curves.new("g%d%d" % (row, col), "FONT")
        cu.body = str(n_of(row, col))
        cu.size = glyph["height_m"] * 1.4
        cu.extrude = glyph["depth_m"] / 2
        cu.align_x = "CENTER"
        cu.align_y = "CENTER"
        ob = bpy.data.objects.new("GLYPH_%d_%d" % (row, col), cu)
        sc.collection.objects.link(ob)
        ob.data.materials.append(emis)
        x, y, _ = cell_b(col, row)
        ob.location = (x, y, glyph["base_y_m"])
        ob.rotation_euler = (math.radians(90 - tilt), 0, 0)  # cara hacia el sur, inclinada hacia arriba
        props.append(ob)
    # Tento
    tento = imp("characters/mole_v2_block.glb")
    tr = [o for o in tento if o.parent is None]
    mn = Vector((1e9, 1e9, 1e9)); mx = Vector((-1e9, -1e9, -1e9))
    for o in tento:
        if o.type == "MESH":
            for c in o.bound_box:
                w = o.matrix_world @ Vector(c)
                mn = Vector(map(min, mn, w)); mx = Vector(map(max, mx, w))
    s = 1.40 / (mx.z - mn.z) if (mx.z - mn.z) > 0 else 1
    cx, cy, _ = cell_b(2, 0)
    for o in tr:
        o.scale = (s, s, s)
        o.rotation_euler = (0, 0, math.pi)  # mira al norte
        o.location = (cx, cy, 0)
    bpy.context.view_layer.update()
    mn2 = min((o.matrix_world @ Vector(c)).z for o in tento if o.type == "MESH" for c in o.bound_box)
    for o in tr:
        o.location.z -= mn2
    props += tento
    prop_set = set(props)

    # luz: calida dentro, fria fuera
    def light(name, kind, loc, col, energy, size=None):
        ld = bpy.data.lights.new(name, kind)
        ld.color = col
        ld.energy = energy
        if size and kind == "POINT":
            ld.shadow_soft_size = size
        lo = bpy.data.objects.new(name, ld)
        lo.location = loc
        sc.collection.objects.link(lo)
        return lo
    light("lamp_hall", "POINT", g2b(3.5, 2.6, -1.5), (1.0, 0.72, 0.42), 900, 0.3)
    light("lamp_hall2", "POINT", g2b(1.3, 2.2, 0.0), (1.0, 0.72, 0.42), 300, 0.2)
    sun = light("moon", "SUN", (0, 0, 10), (0.55, 0.65, 0.95), 1.2)
    sun.rotation_euler = (math.radians(55), 0, math.radians(200))
    wd = bpy.data.worlds.new("w"); wd.use_nodes = True
    bg = next(n for n in wd.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs["Color"].default_value = (0.02, 0.03, 0.06, 1)
    bg.inputs["Strength"].default_value = 0.6
    sc.world = wd

    sc.render.resolution_x, sc.render.resolution_y = 1280, 720
    for eng in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT", "BLENDER_WORKBENCH"):
        try:
            sc.render.engine = eng
            break
        except TypeError:
            continue
    print("MOTOR", sc.render.engine)
    try:
        sc.eevee.taa_render_samples = 24
    except Exception:
        pass

    cam_d = bpy.data.cameras.new("cam")
    cam_d.sensor_fit = "VERTICAL"
    cam_d.clip_start = 0.05
    cam_d.clip_end = 200
    cam = bpy.data.objects.new("cam", cam_d)
    sc.collection.objects.link(cam)
    sc.camera = cam

    def set_cam(v):
        p = Vector(g2b(v["position_m"]["x"], v["position_m"]["y"], v["position_m"]["z"]))
        t = Vector(g2b(v["target_m"]["x"], v["target_m"]["y"], v["target_m"]["z"]))
        cam.location = p
        cam.rotation_euler = (t - p).to_track_quat("-Z", "Y").to_euler()
        cam_d.sensor_height = 24.0
        cam_d.angle_y = math.radians(v["fov_deg"]) if hasattr(cam_d, "angle_y") else cam_d.angle
        cam_d.angle = math.radians(v["fov_deg"])
        bpy.context.view_layer.update()
        return p, t

    def apply_hide(hidden):
        for o in bpy.data.objects:
            if o.type in ("MESH", "CURVE", "FONT", "EMPTY"):
                o.visible_camera = o not in hidden
                o.hide_render = False
        # el hide_render de las puertas si: la hoja no se ve y tampoco da sombra util
        for o in hide_door:
            o.hide_render = True

    def tile_vis(cam_p):
        """Rayos a 5 puntos por losa. Un golpe de un objeto oculto se atraviesa; de la casa visible, bloquea."""
        dg = bpy.context.evaluated_depsgraph_get()
        hidden_now = {o for o in bpy.data.objects if not o.visible_camera or o.hide_render}
        res = {}
        blockers = {}
        for row in range(H):
            for col in range(W):
                cx, cy, _ = cell_b(col, row)
                pts = [(cx, cy), (cx - .3, cy - .3), (cx + .3, cy - .3), (cx - .3, cy + .3), (cx + .3, cy + .3)]
                ok = 0
                for (px, py) in pts:
                    tgt = Vector((px, py, 0.03))
                    o0 = cam_p.copy()
                    blocked = None
                    for _ in range(30):
                        d = tgt - o0
                        dist = d.length
                        if dist < 1e-3:
                            break
                        hit, loc, nrm, idx, obj, mat = sc.ray_cast(dg, o0, d.normalized(), distance=dist - 0.03)
                        if not hit:
                            break
                        if obj in hidden_now or obj.original in hidden_now:
                            o0 = loc + d.normalized() * 0.002
                            continue
                        blocked = obj.name
                        break
                    if blocked is None:
                        ok += 1
                    else:
                        blockers[blocked] = blockers.get(blocked, 0) + 1
                res["%d_%d" % (row, col)] = ok
        return res, blockers

    def cam_clip(cam_p, tgt):
        """Objetos visibles de la casa que la camara atraviesa en sus primeros 0,6 m hacia el objetivo."""
        dg = bpy.context.evaluated_depsgraph_get()
        hidden_now = {o for o in bpy.data.objects if not o.visible_camera or o.hide_render}
        d = (tgt - cam_p).normalized()
        found = {}
        o0 = cam_p.copy()
        for _ in range(30):
            hit, loc, nrm, idx, obj, mat = sc.ray_cast(dg, o0, d, distance=0.6)
            if not hit:
                break
            if obj in hidden_now:
                o0 = loc + d * 0.002
                continue
            found[obj.name] = round((loc - cam_p).length, 3)
            o0 = loc + d * 0.002
        return found

    def first_visible_hits(cam_p, tgt, n=6):
        """Primeros objetos visibles que corta el rayo camara->centro del tablero (lo que se interpone)."""
        dg = bpy.context.evaluated_depsgraph_get()
        hidden_now = {o for o in bpy.data.objects if not o.visible_camera or o.hide_render}
        d = (tgt - cam_p)
        dist = d.length
        d.normalize()
        o0 = cam_p.copy()
        out = []
        for _ in range(60):
            hit, loc, nrm, idx, obj, mat = sc.ray_cast(dg, o0, d, distance=dist)
            if not hit:
                break
            if obj not in hidden_now and obj not in prop_set and not obj.name.startswith(("TILE", "GLYPH")):
                out.append((obj.name, round((loc - cam_p).length, 2)))
            o0 = loc + d * 0.002
            if len(out) >= n:
                break
        return out

    stats = {}
    plan = [("fixed_high", views["fixed_high"], False), ("dollhouse_hoy", views["dollhouse"], False),
            ("dollhouse_sin_sur", views["dollhouse"], True)]
    cut_done = False
    for name, v, cut in plan:
        if cut and not cut_done:
            # recorte SOLO en memoria: caras cuyo centro cae en la pared sur del recibidor
            n_del = 0
            touched = {}
            for o in house:
                if o.type != "MESH":
                    continue
                me = o.data
                mw = o.matrix_world
                bm = bmesh.new()
                bm.from_mesh(me)
                dele = []
                for f in bm.faces:
                    c = mw @ f.calc_center_median()
                    if -0.62 <= c.y <= 0.05 and -0.45 <= c.x <= 7.6 and -0.8 <= c.z <= 3.3:
                        dele.append(f)
                if dele:
                    touched[o.name] = len(dele)
                    n_del += len(dele)
                    bmesh.ops.delete(bm, geom=dele, context="FACES")
                    bm.to_mesh(me)
                    me.update()
                bm.free()
            stats["pared_sur_caras_borradas"] = n_del
            stats["pared_sur_mallas"] = touched
            cut_done = True
        hid = hide_above | hide_door
        apply_hide(hid)
        p, t = set_cam(v)
        bpy.context.view_layer.update()
        vis, blockers = tile_vis(p)
        n_full = sum(1 for k in vis if vis[k] == 5)
        n_any = sum(1 for k in vis if vis[k] > 0)
        stats[name] = {"cam_pos_blender": [round(x, 2) for x in p], "losas_completas": n_full, "losas_algo": n_any,
                       "losas_5pts": vis, "bloqueadores": blockers,
                       "cruza_camara": cam_clip(p, t), "interpuestos": first_visible_hits(p, t)}
        sc.render.filepath = out + "/%s.png" % name
        bpy.ops.render.render(write_still=True)
        print("VISTA", name, n_full, n_any)
    json.dump(stats, open(out + "/stats.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)


def compose(out, sheet):
    from PIL import Image, ImageDraw, ImageFont
    st = json.load(open(out + "/stats.json", encoding="utf-8"))
    names = [("fixed_high", "Fija alta (fixed_high): 21 losas"), ("dollhouse_hoy", "Casa de munecas HOY (pared sur puesta)"),
             ("dollhouse_sin_sur", "Casa de munecas sin pared sur (como tras T-629.10)")]
    try:
        f1 = ImageFont.truetype("arial.ttf", 34); f2 = ImageFont.truetype("arial.ttf", 26)
    except Exception:
        f1 = f2 = ImageFont.load_default()
    w, h = 1280, 720
    pad = 40
    img = Image.new("RGB", (w * 2, h * 2 + 3 * pad + 70), (18, 18, 22))
    d = ImageDraw.Draw(img)
    for i, (k, lab) in enumerate(names):
        x = (i % 2) * w
        y = (i // 2) * (h + pad) + pad
        img.paste(Image.open(out + "/%s.png" % k).convert("RGB"), (x, y))
        s = st[k]
        d.text((x + 12, y - 36), lab.replace("munecas", "munecas"), fill=(240, 220, 170), font=f1)
        d.text((x + 12, y + h - 36), "losas totalmente visibles: %d/21 - con algo visible: %d/21" % (s["losas_completas"], s["losas_algo"]),
               fill=(255, 255, 255), font=f2)
    x = w
    y = h + 2 * pad
    d.text((x + 20, y + 10), "Leyenda: losas abiertas con numero = 3; cubiertas = 18.", fill=(220, 220, 220), font=f2)
    d.text((x + 20, y + 50), "Tento a 1,40 m en una losa abierta. Camaras del JSON (FOV vertical).", fill=(220, 220, 220), font=f2)
    notas = ["Hoy la pared sur NO se oculta (nadie asigna camera_hide_south): tapa 21/21 losas.",
             "Sin pared sur quedan estorbos: fachada este (clap.x), farol del porche, cadena de hierro,",
             "y paredes de plantas altas sin ocultar (masa negra). Bloqueadores: " + ", ".join(
                 "%s x%d" % kv for kv in sorted(st["dollhouse_sin_sur"]["bloqueadores"].items(), key=lambda a: -a[1])[:4]),
             "Camara sin atravesar nada en las 3 vistas (0,6 m desde la camara)."]
    for i, t in enumerate(notas):
        d.text((x + 20, y + 100 + i * 36), t, fill=(200, 200, 200), font=f2)
    d.text((20, h * 2 + 3 * pad + 18), "Aproximacion en Blender, no captura del juego", fill=(255, 200, 120), font=f1)
    img.save(sheet)


if __name__ == "__main__":
    try:
        import bpy  # noqa
        a = sys.argv[sys.argv.index("--") + 1:]
        blender_main(a[0])
    except ImportError:
        compose(sys.argv[1], sys.argv[2])
