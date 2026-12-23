"""import_tento_assets.py - T-431 (Miriam, tech-artist): importacion de un comando de los assets de Tento en camino.
    python tools/lib/pipeline/import_tento_assets.py can|flag_throw|all [--check-only] [--strict-origin] [--out informe.json]
                                                     [--blend <.blend>] [--glb <.glb>] [--limits <json>] [--no-godot-tests]
  can          art/source/3d/props/can_0417.blend -> game/assets/models/props/can_0417.glb (escala 1,0 = 1 ud/m, pivote en el CENTRO DE LA BASE).
               1) prop_check.py (escala/rotacion aplicadas, origen base_center, Principled con base_color/normal/roughness desde imagen,
                  hasta 20 000 tris, texturas <= 2048; --limits pone otros limites). Un fallo cualquiera aborta salvo el origen, que solo AVISA
                  (T-427 vio -0,026/-0,016 m en can_peach_syrup); con --strict-origin tambien aborta.
               2) export_glb_batch.py (abrir y exportar en llamadas separadas, L-021), sin guardar el .blend.
  flag_throw   art/source/3d/characters/tento_v31_flag_throw_base.blend (accion `flag_throw`, 16 f, marcadores grab f3 / release f7).
               1) tento_v31_check_flag_throw.py (C1-C5)  2) lee los pose markers de la accion y exige grab=3, release=7 (relativos al inicio)
               3) build_tento_v31.py: cadena completa (Blender -b sobre copias): añade el clip al glb y lo copia a
                  game/assets/models/characters/tento_v31.glb. El glTF NO lleva los pose markers: van al informe y en juego salen de
                  board.json mole.flag_throw_marks (grab 3, release 7). Por defecto pasa --no-godot-tests (no abre Godot); --no-godot-tests se
                  acepta por compatibilidad. --check-only valida sin construir ni copiar.
Codigos de salida: 0 todo bien | 1 validacion fallida | 2 herramienta/Blender no disponible o error al exportar | 3 falta el .blend (no rompe: mensaje claro).
`all` ejecuta ambos y sale con el peor codigo. Solo Blender sin interfaz (var BLENDER = exe); nunca toca el Blender abierto ni los .blend de arte."""
import json, os, re, subprocess, sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")).replace("\\", "/")
BLENDER = os.environ.get("BLENDER", "C:/Program Files/Blender Foundation/Blender 5.3/blender.exe")
LIB = ROOT + "/tools/lib/blender"
CAN_BLEND = ROOT + "/art/source/3d/props/can_0417.blend"
CAN_GLB = ROOT + "/game/assets/models/props/can_0417.glb"
FT_BLEND = ROOT + "/art/source/3d/characters/tento_v31_flag_throw_base.blend"
CAN_LIMITS = {"max_tris": 20000, "max_tex_res": 2048, "origin": "base_center", "origin_tol": 0.01, "require_applied": True,
              "require_maps": ["base_color", "normal", "roughness"], "require_textures": True}
MARKS = {"grab": 3, "release": 7}
MARK_SCRIPT = r'''
import bpy, json, sys
p = sys.argv[sys.argv.index("--") + 1]
try:
    with bpy.data.libraries.load(p, link=False) as (df, dt):
        have = "flag_throw" in df.actions
        if have: dt.actions = ["flag_throw"]
    if not have:
        print("MARKS_JSON " + json.dumps({"present": False}))
    else:
        a = bpy.data.actions["flag_throw"]; f0 = int(round(a.frame_range[0]))
        print("MARKS_JSON " + json.dumps({"present": True, "frame_range": list(a.frame_range), "frames": int(round(a.frame_range[1] - a.frame_range[0])) + 1,
              "markers": {m.name: int(m.frame) - f0 for m in a.pose_markers}, "markers_absolute": {m.name: int(m.frame) for m in a.pose_markers}}))
except Exception as e:
    print("MARKS_JSON " + json.dumps({"present": False, "error": repr(e)}))
'''


def say(msg):
    print(msg, flush=True)


def missing(label, path):
    say("FALTA_BLEND %s: no existe %s. El artista aun no lo ha entregado; nada que importar." % (label, path))
    return {"ok": False, "code": 3, "error": "falta el .blend", "blend": path}


def have_blender():
    if os.path.isfile(BLENDER):
        return True
    say("HERRAMIENTA: no encuentro Blender en %s (variable BLENDER)" % BLENDER)
    return False


def import_can(o):
    blend, glb = o["blend"] or CAN_BLEND, o["glb"] or CAN_GLB
    if not os.path.isfile(blend):
        return missing("can", blend)
    if not have_blender():
        return {"ok": False, "code": 2, "error": "sin Blender"}
    lim = os.path.join(os.path.dirname(os.path.abspath(o["out"] or "x")) if o["out"] else os.environ.get("TEMP", "."), "import_can_limits.json")
    limits = o["limits"]
    if not limits:
        json.dump(CAN_LIMITS, open(lim, "w")); limits = lim
    rep = os.path.splitext(o["out"])[0] + "-prop_check.json" if o["out"] else os.path.join(os.environ.get("TEMP", "."), "import_can-prop_check.json")
    r = subprocess.run([sys.executable, LIB + "/prop_check.py", blend, "--limits", limits, "--out", rep], capture_output=True, text=True)
    say(r.stdout.strip())
    if not os.path.isfile(rep):
        say("HERRAMIENTA: prop_check no produjo informe (codigo %d) %s" % (r.returncode, r.stderr[-400:]))
        return {"ok": False, "code": 2, "error": "prop_check sin informe"}
    pc = json.load(open(rep, encoding="utf-8"))
    crit = pc["criterios"]
    fails = [k for k, v in crit.items() if not v["pass"]]
    warns = []
    if "origin" in fails and not o["strict_origin"]:
        fails.remove("origin")
        warns.append("ORIGEN: el pivote NO esta en el centro de la base: %s. El glb sale con ese offset; pidele a Paco que lo corrija (Origin to base center)."
                     % crit["origin"]["detail"])
        say("AVISO " + warns[-1])
    res = {"ok": not fails, "code": 0 if not fails else 1, "blend": blend, "glb": glb, "prop_check": rep, "warnings": warns, "fallos": fails,
           "dims_m": pc["dims_m"], "tris": pc["tris"], "origin": pc["origin"]["offset_from_base_center"]}
    if fails:
        say("IMPORT_FAIL can: criterios fallidos %s (no exporto)" % fails)
        return res
    if o["check_only"]:
        say("CHECK_OK can (sin exportar, --check-only)")
        return res
    before = os.path.getmtime(glb) if os.path.isfile(glb) else 0
    src_root, rel = os.path.dirname(os.path.dirname(os.path.abspath(blend))), os.path.basename(os.path.dirname(os.path.abspath(blend)))
    name = os.path.splitext(os.path.basename(blend))[0]
    dst_root = os.path.dirname(os.path.dirname(os.path.abspath(glb)))
    dst_rel = os.path.basename(os.path.dirname(os.path.abspath(glb))) + "/" + os.path.splitext(os.path.basename(glb))[0]
    b = subprocess.run([sys.executable, LIB + "/export_glb_batch.py", src_root, dst_root, "%s/%s:%s" % (rel, name, dst_rel)], capture_output=True, text=True)
    say(b.stdout.strip()[-600:])
    if not os.path.isfile(glb) or os.path.getmtime(glb) <= before:
        say("IMPORT_FAIL can: el glb no se ha generado (%s). %s" % (glb, b.stderr[-300:]))
        res.update(ok=False, code=2, error="export sin glb")
        return res
    res["glb_bytes"] = os.path.getsize(glb)
    say("IMPORT_OK can -> %s (%d bytes). Falta reimportar en Godot (lo hace el gameplay-programmer / tech-artist con el editor, no este script)." % (glb, res["glb_bytes"]))
    return res


def import_flag_throw(o):
    blend = o["blend"] or FT_BLEND
    if not os.path.isfile(blend):
        return missing("flag_throw", blend)
    if not have_blender():
        return {"ok": False, "code": 2, "error": "sin Blender"}
    c = subprocess.run([sys.executable, LIB + "/tento_v31_check_flag_throw.py", blend], capture_output=True, text=True)
    say(c.stdout.strip())
    scr = os.path.join(os.environ.get("TEMP", "."), "import_marks.py")
    open(scr, "w").write(MARK_SCRIPT)
    m = subprocess.run([BLENDER, "-b", "--factory-startup", "--python", scr, "--", blend], capture_output=True, text=True)
    mm = re.search(r"MARKS_JSON (.*)", m.stdout)
    marks = json.loads(mm.group(1)) if mm else {"present": False, "error": "sin salida de Blender"}
    res = {"ok": True, "code": 0, "blend": blend, "marks": marks, "check_flag_throw_rc": c.returncode, "warnings": []}
    fails = []
    if c.returncode != 0:
        fails.append("tento_v31_check_flag_throw (C1-C5)")
    if not marks.get("present"):
        fails.append("accion flag_throw ausente %s" % marks.get("error", ""))
    else:
        got = marks["markers"]
        for k, f in MARKS.items():
            if got.get(k) != f:
                fails.append("marcador %s = %s, debe ser f%d (relativo al inicio del clip)" % (k, got.get(k), f))
        say("marcadores (relativos): %s, %d f" % (got, marks["frames"]))
    if fails:
        say("IMPORT_FAIL flag_throw: " + "; ".join(fails))
        res.update(ok=False, code=1, fallos=fails)
        return res
    if o["check_only"]:
        say("CHECK_OK flag_throw (sin construir, --check-only)")
        return res
    cmd = [sys.executable, LIB + "/build_tento_v31.py", "--flag-throw-blend", blend] + (["--no-godot-tests"])
    b = subprocess.run(cmd, capture_output=True, text=True)
    tail = b.stdout.strip().splitlines()[-8:]
    say("\n".join(tail))
    if b.returncode != 0:
        say("IMPORT_FAIL flag_throw: build_tento_v31 salio con %d (ver su log)" % b.returncode)
        res.update(ok=False, code=2, error="build fallo")
        return res
    res["build_tail"] = tail
    say("IMPORT_OK flag_throw -> game/assets/models/characters/tento_v31.glb. Marcas en juego: board.json mole.flag_throw_marks grab 3 / release 7 (el glTF no las lleva).")
    return res


def main():
    a = sys.argv[1:]
    if not a or a[0] not in ("can", "flag_throw", "all"):
        print(__doc__); return 1
    opt = lambda k: a[a.index(k) + 1] if k in a and a.index(k) + 1 < len(a) else None
    o = {"blend": opt("--blend"), "glb": opt("--glb"), "limits": opt("--limits"), "out": opt("--out"),
         "check_only": "--check-only" in a, "strict_origin": "--strict-origin" in a}
    if a[0] == "all" and (o["blend"] or o["glb"]):
        say("--blend/--glb solo valen con can o flag_throw, no con all"); return 1
    report, worst = {}, 0
    for k, fn in (("can", import_can), ("flag_throw", import_flag_throw)):
        if a[0] in (k, "all"):
            say("== %s ==" % k)
            report[k] = fn(o)
            worst = max(worst, report[k]["code"])
    if o["out"]:
        os.makedirs(os.path.dirname(os.path.abspath(o["out"])), exist_ok=True)
        json.dump({"tarea": "T-431", "resultado": report}, open(o["out"], "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    return worst


if __name__ == "__main__":
    sys.exit(main())
