"""build_tento_v31.py - T-077b (Miriam, tech-artist): cadena COMPLETA de exportacion de Tento v3.1 con un solo comando.

    python tools/lib/blender/build_tento_v31.py [--no-copy-to-game] [--from-step N] [--only-steps 1,2] [--work-dir <dir>] [--source-blend <blend>]
                                                 [--strict-a14] [--no-godot-tests] [--keep-going-a14-checks]

Pasos (Blender sin interfaz, siempre sobre COPIAS en %TEMP%/tento_v31_build/<fecha>/; los .blend de arte NO se tocan):
  01 copy       tento_v31_game_rig_c.blend -> 01_rig.blend
  02 props      tento_v31_props_merge.py con tento_v31c_props.blend (comprueba m.object.name == Tento_rig en cada malla)
  03 extra      tento_v31b_extra_merge.py (bigotes whisker_L/R + tierra)
  04 mast       tento_v31_mast_merge.py (Tento_mast + huesos mast_root/mast_ext/mast_flag)
  05 lying      limp v3e (va dentro de tento_v3_A6_limp.py, la carga el entorno) + cine_lying v3g (tento_lying_pose.py via A14 setup_env)
  06 a14        tento_v31_A14_gestures.py --a14 --save (6 gestos). Los A14_CHECK que FALLAN se listan como aviso (con --strict-a14 paran)
  07 flag5      tento_v31_flag_v5.py --flag5: clips NUEVOS `flag_v5` y `unflag` (el `flag` v4 queda intacto). T-037.A14nn
  08 skin       piel v31d en tento_skin / tento_skin.001 (texturas art/source/2d/textures/tento_v31d_*.png, solo lectura)
  09 export     export_tento_v31.py --real --export --cine-lying --a14-clips --flag5-clips --force + verify (12 clips, huesos, skins)
  09b flag_throw (opcional, T-399b) si FLAG_THROW_BLEND (art/source/3d/characters/tento_v31_flag_throw_base.blend, o --flag-throw-blend) tiene la
                accion `flag_throw`, se anade (append) a 08.blend y el export la incluye (+--flag-throw-clip). Sin la accion no cambia nada (glb de 12 clips).
  10 verify     export_tento_v31.py --verify <glb> --with-lying --with-a14 --with-flag5 (sin Blender)
  11 copy_game  copia el glb a game/assets/models/characters/tento_v31.glb (copia de seguridad del anterior; NO toca el .import
                salvo asegurar loop LINEAR de cine_lying, victory_loop y defeat_loop en _subresources). Con --no-copy-to-game se salta.
  12 godot      tools/godot/run_tests_headless.ps1 -Import, -Run -Cine defeat, -Run -Cine victory (se salta con --no-copy-to-game)
Para en el primer paso que falle (exit 1) con «BUILD_FAIL paso NN: motivo» y la ruta del log. Un log por paso en <work-dir>/logs/NN_nombre.log.
Resumen final: <work-dir>/summary.json. Variable BLENDER = ruta del exe (por defecto Blender 5.3 de Program Files).
Dentro de Blender el mismo fichero hace de script de paso: `--bstep props|extra|mast|lying|flag5|skin` (uso interno).
"""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time

ROOT = "."
CH = ROOT + "/art/source/3d/characters"
SD = CH + "/_scripts"
TEX = ROOT + "/art/source/2d/textures"
BLENDER = os.environ.get("BLENDER", "C:/Program Files/Blender Foundation/Blender 5.3/blender.exe")
GAME_GLB = ROOT + "/game/assets/models/characters/tento_v31.glb"
GAME_IMPORT = GAME_GLB + ".import"
GAME_TEX = ROOT + "/game/assets/textures/tento_v31"
SELF = os.path.abspath(__file__).replace("\\", "/")
RIG = "Tento_rig"
FLAG_THROW_BLEND = CH + "/tento_v31_flag_throw_base.blend"
LOOP_CLIPS = ("cine_lying", "victory_loop", "defeat_loop")
STEPS = ["copy", "props", "extra", "mast", "lying", "a14", "flag5", "skin", "export", "verify", "copy_game", "godot"]


# =============================================================================================================================
# DENTRO DE BLENDER (--bstep)
# =============================================================================================================================
def _args_after_dd():
    return sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []


def _fail(msg):
    print("BSTEP_FAIL", msg, flush=True)
    sys.exit(5)


def _check_modifiers(bpy, expect_objects=()):
    """Toda malla con modificador de armadura debe apuntar al objeto RIG de la escena (A10f: apuntaba a Tento_rig.001 y salia sin skin)."""
    rig = bpy.data.objects.get(RIG)
    if rig is None or rig.type != "ARMATURE":
        _fail("no existe el armature '%s' (hay: %s)" % (RIG, [o.name for o in bpy.data.objects if o.type == "ARMATURE"]))
    bad = []
    for o in bpy.data.objects:
        if o.type != "MESH":
            continue
        for m in o.modifiers:
            if m.type == "ARMATURE" and (m.object is None or m.object.name != RIG):
                bad.append((o.name, m.object.name if m.object else None))
    if bad:
        _fail("modificadores de armadura que no apuntan a %s: %s" % (RIG, bad))
    miss = [n for n in expect_objects if n not in bpy.data.objects]
    if miss:
        _fail("faltan objetos tras la fusion: %s" % miss)
    nomod = [o.name for o in bpy.data.objects if o.type == "MESH" and o.name in expect_objects and not any(m.type == "ARMATURE" for m in o.modifiers)]
    if nomod:
        _fail("mallas sin modificador de armadura: %s" % nomod)
    print("BSTEP modifiers OK (todos -> %s)" % RIG, flush=True)
    return rig


def _run_merge(script, extra_args):
    """Ejecuta un script de fusion (que lee sys.argv tras '--') con sus argumentos."""
    saved = list(sys.argv)
    sys.argv = ["blender", "--"] + extra_args
    try:
        exec(compile(open(script, encoding="utf-8").read(), script, "exec"), {"__name__": "__merge__", "__file__": script})
    finally:
        sys.argv = saved


def _bstep(name, a):
    import bpy
    out = a[a.index("--out") + 1] if "--out" in a else None
    if name == "props":
        _run_merge(SD + "/tento_v31_props_merge.py", [RIG, CH + "/tento_v31c_props.blend", out])
        meta = json.load(open(SD + "/tento_v31_props_objects.json", encoding="utf-8"))
        _check_modifiers(bpy, meta["objects"])
        # el merge ya guardo antes de comprobar: si la comprobacion falla, el paso falla y el fichero no se usa
    elif name == "extra":
        _run_merge(SD + "/tento_v31b_extra_merge.py", [RIG, "", out])
        _check_modifiers(bpy, ("Tento_whiskers", "Tento_soil_clods"))
        rig = bpy.data.objects[RIG]
        miss = [b for b in ("whisker_L", "whisker_R") if rig.data.bones.get(b) is None]
        if miss:
            _fail("faltan huesos %s" % miss)
        vg = [g.name for g in bpy.data.objects["Tento_whiskers"].vertex_groups]
        if "whisker_L" not in vg or "whisker_R" not in vg:
            _fail("Tento_whiskers sin grupos whisker_L/R: %s" % vg)
        print("BSTEP extra OK bones", len(rig.data.bones), flush=True)
    elif name == "mast":
        _run_merge(SD + "/tento_v31_mast_merge.py", [RIG, "", out])
        _check_modifiers(bpy, ("Tento_mast",))
        rig = bpy.data.objects[RIG]
        miss = [b for b in ("mast_root", "mast_ext", "mast_flag") if rig.data.bones.get(b) is None]
        if miss:
            _fail("faltan huesos del mastil %s" % miss)
        print("BSTEP mast OK bones", len(rig.data.bones), flush=True)
    elif name == "lying":
        # lighten (sin hebras ni Tento_high) + limp v3e + cine_lying v3g (via el entorno de A14: exec A6_limp, adapt, calibrate, real_setup)
        for o in list(bpy.data.objects):
            if o.type == "MESH":
                for m in list(o.modifiers):
                    if m.type == "PARTICLE_SYSTEM":
                        o.modifiers.remove(m)
        hi = bpy.data.objects.get("Tento_high")
        if hi:
            bpy.data.objects.remove(hi, do_unlink=True)
        sys.argv = [x for x in sys.argv if x != "--a14"]
        g = {"__name__": "__a14env__", "__file__": SD + "/tento_v31_A14_gestures.py"}
        exec(compile(open(SD + "/tento_v31_A14_gestures.py", encoding="utf-8").read(), SD + "/tento_v31_A14_gestures.py", "exec"), g)
        env = g["setup_env"]()
        if env.get("check_v3_bones"):
            _fail("faltan huesos v3: %s" % env["check_v3_bones"])
        g["_ensure_lying"]()
        req, optn = g["ly_check_bones"]()
        print("LYING huesos: obligatorios que faltan=%s opcionales=%s" % (req, optn), flush=True)
        if req:
            _fail("faltan huesos obligatorios del tumbado: %s" % req)
        print("LYING fit", g["ly_fit"](), flush=True)
        print("LYING build", g["build_cine_lying"](), flush=True)
        rep = g["lying_report"]()
        print("LYING report", json.dumps(rep, default=str), flush=True)
        bad = [k for k, v in (rep.get("ok") or {}).items() if not v]
        if bad:
            print("LYING AVISO criterios del tumbado que fallan:", bad, flush=True)
        if "cine_lying" not in bpy.data.actions:
            _fail("no se creo la accion cine_lying")
        bpy.ops.wm.save_as_mainfile(filepath=out)
    elif name == "flag5":
        _flag5(bpy, out)
    elif name == "skin":
        _skin(bpy, out)
    elif name == "flag_throw":
        _flag_throw(bpy, a[a.index("--src") + 1], out)
    else:
        _fail("paso interno desconocido: " + name)
    print("BSTEP_OK", name, flush=True)


def _flag5(bpy, out):
    """T-037.A14nn: corre tento_v31_flag_v5.py (crea las acciones `flag` y `unflag`) conservando el `flag` v4: lo aparta, y luego
    renombra la nueva `flag` -> `flag_v5` y devuelve el v4 a `flag`. Las marcas (collar/banner/plant/release, grab/stow) viven como pose_markers
    en el .blend; el glTF no las lleva (igual que impact/plant de A14: en juego salen de board.json / marker_table)."""
    acts = bpy.data.actions
    old = acts.get("flag")
    if old is None:
        _fail("no hay accion flag v4 en la entrada (el paso a14 no corrio)")
    old.name = "flag__v4keep"
    old.use_fake_user = True
    sv = list(sys.argv)
    sys.argv = ["blender", "--", "--flag5"]
    script = SD + "/tento_v31_flag_v5.py"
    try:
        exec(compile(open(script, encoding="utf-8").read(), script, "exec"), {"__name__": "__flag5__", "__file__": script})
    except SystemExit as ex:
        _fail("flag_v5 termino con codigo %s (ver FLAG5_STOP/EXCEPCION en el log)" % ex.code)
    finally:
        sys.argv = sv
    new = acts.get("flag")
    if new is None or new is old or acts.get("unflag") is None:
        _fail("flag_v5 no creo las acciones flag/unflag")
    new.name = "flag_v5"
    new.use_fake_user = True
    old.name = "flag"
    acts["unflag"].use_fake_user = True
    exp = {"flag_v5": {"collar": 2, "banner": 3, "plant": 4, "release": 5}, "unflag": {"grab": 3, "stow": 13}}
    for cn, want in exp.items():
        got = {m.name: int(m.frame) for m in acts[cn].pose_markers}
        if got != want:
            _fail("marcas de %s: %s != %s" % (cn, got, want))
    chk = json.load(open(ROOT + "/art/source/3d/_previews/gestos_v31/flag_v5_checks.json", encoding="utf-8"))
    if not chk.get("ok"):
        _fail("flag_v5_checks.json ok=false")
    print("FLAG5 acciones: %s; marcas ok; v4 conservado (%d f)" % ([a.name for a in acts if "flag" in a.name or a.name == "unflag"], int(old.frame_range[1])), flush=True)
    bpy.ops.wm.save_as_mainfile(filepath=out)


def _flag_throw(bpy, src, out):
    """T-399b: trae la accion `flag_throw` del .blend base (append, sin tocarlo) al blend del build. Sin accion: no guarda y avisa FLAG_THROW_ABSENT."""
    with bpy.data.libraries.load(src, link=False) as (df, dt):
        have = "flag_throw" in df.actions
        if have:
            dt.actions = ["flag_throw"]
    if not have:
        print("FLAG_THROW_ABSENT", flush=True)
        return
    act = bpy.data.actions["flag_throw"]
    act.use_fake_user = True
    print("FLAG_THROW_PRESENT frames", list(act.frame_range), "markers", {m.name: int(m.frame) for m in act.pose_markers}, flush=True)
    bpy.ops.wm.save_as_mainfile(filepath=out)


def _skin(bpy, out):
    """Piel v31d: Image sRGB (albedo) + ORM no-color -> Separate Color (G rugosidad, R -> grupo 'glTF Material Output' Occlusion) + Normal Map."""
    files = {k: "%s/tento_v31d_%s.png" % (TEX, k) for k in ("albedo", "orm", "normal")}
    for k, f in files.items():
        if not os.path.isfile(f):
            _fail("falta la textura %s" % f)

    def img(k, cs):
        i = bpy.data.images.load(files[k], check_existing=False)
        i.colorspace_settings.name = cs
        return i
    al, orm, nm = img("albedo", "sRGB"), img("orm", "Non-Color"), img("normal", "Non-Color")
    n_done = 0
    for mn in ("tento_skin", "tento_skin.001"):
        m = bpy.data.materials.get(mn)
        if not m:
            continue
        nt = m.node_tree
        nt.nodes.clear()
        o = nt.nodes.new("ShaderNodeOutputMaterial")
        b = nt.nodes.new("ShaderNodeBsdfPrincipled")
        nt.links.new(b.outputs["BSDF"], o.inputs["Surface"])

        def tex(i):
            t = nt.nodes.new("ShaderNodeTexImage")
            t.image = i
            t.interpolation = "Linear"
            return t
        ta, to, tn = tex(al), tex(orm), tex(nm)
        nt.links.new(ta.outputs["Color"], b.inputs["Base Color"])
        sp = nt.nodes.new("ShaderNodeSeparateColor")
        nt.links.new(to.outputs["Color"], sp.inputs["Color"])
        nt.links.new(sp.outputs["Green"], b.inputs["Roughness"])
        gr = bpy.data.node_groups.get("glTF Material Output")
        if gr is None:
            gr = bpy.data.node_groups.new("glTF Material Output", "ShaderNodeTree")
            gr.interface.new_socket("Occlusion", in_out="INPUT", socket_type="NodeSocketFloat")
        go = nt.nodes.new("ShaderNodeGroup")
        go.node_tree = gr
        go.label = "glTF Material Output"
        nt.links.new(sp.outputs["Red"], go.inputs["Occlusion"])
        nmn = nt.nodes.new("ShaderNodeNormalMap")
        nt.links.new(tn.outputs["Color"], nmn.inputs["Color"])
        nt.links.new(nmn.outputs["Normal"], b.inputs["Normal"])
        b.inputs["Metallic"].default_value = 0.0
        print("SKIN ok", mn, "users", m.users, flush=True)
        n_done += 1
    if n_done == 0:
        _fail("no hay materiales tento_skin / tento_skin.001")
    bpy.ops.wm.save_as_mainfile(filepath=out)


# =============================================================================================================================
# ORQUESTADOR (Python del sistema)
# =============================================================================================================================
class StepFail(Exception):
    pass


def _norm(p):
    return str(p).replace("\\", "/")


def run_blender(blend, args, log, label, ok_codes=(0,)):
    """blender -b <blend> --python <args...>; vuelca todo al log del paso; devuelve (rc, texto)."""
    cmd = [BLENDER, "-b", blend] + args
    t0 = time.time()
    with open(log, "w", encoding="utf-8", errors="replace") as f:
        f.write("CMD " + " ".join('"%s"' % c if " " in c else c for c in cmd) + "\n")
        f.flush()
        rc = subprocess.call(cmd, stdout=f, stderr=subprocess.STDOUT)
    txt = open(log, encoding="utf-8", errors="replace").read()
    print("      blender rc=%s %.0fs" % (rc, time.time() - t0))
    tb = "Traceback (most recent call last)" in txt
    bf = re.findall(r"^BSTEP_FAIL (.*)$", txt, re.M)
    if bf:
        raise StepFail("%s: %s" % (label, bf[-1]))
    if rc not in ok_codes:
        tail = [l for l in txt.splitlines() if l.strip()][-6:]
        raise StepFail("%s: blender salio con codigo %s%s. Ultimas lineas: %s" % (label, rc, " (traceback)" if tb else "", " | ".join(tail)[:600]))
    if tb and rc == 0:
        # un traceback con rc 0 (p.ej. excepcion capturada por un script): solo aviso, el resto de comprobaciones deciden
        print("      AVISO: hay un Traceback en el log (rc 0)")
    return rc, txt


def main():
    a = sys.argv[1:]
    opt = lambda k, d=None: a[a.index(k) + 1] if k in a and a.index(k) + 1 < len(a) else d
    no_copy = "--no-copy-to-game" in a
    strict_a14 = "--strict-a14" in a
    src = _norm(opt("--source-blend", CH + "/tento_v31_game_rig_c.blend"))
    stamp = time.strftime("%Y%m%d_%H%M%S")
    work = _norm(opt("--work-dir", os.path.join(tempfile.gettempdir(), "tento_v31_build", stamp)))
    os.makedirs(work + "/logs", exist_ok=True)
    ft_src = _norm(opt("--flag-throw-blend", FLAG_THROW_BLEND))
    first = int(opt("--from-step", 1))
    only = {int(x) for x in opt("--only-steps", "").split(",") if x}
    if not os.path.isfile(BLENDER):
        print("BUILD_FAIL no encuentro Blender en %s (variable BLENDER)" % BLENDER)
        return 1
    summary = {"work_dir": work, "source": src, "no_copy_to_game": no_copy, "steps": {}, "warnings": []}
    P = lambda n: "%s/%02d.blend" % (work, n)          # salida de cada paso
    glb = work + "/tento_v31.glb"
    print("BUILD tento_v31 -> %s%s\n  trabajo: %s" % (GAME_GLB if not no_copy else "(sin copiar al juego)", "", work))

    def step(num, name, fn):
        if num < first or (only and num not in only):
            return
        log = "%s/logs/%02d_%s.log" % (work, num, name)
        print("[%02d/%d] %s ..." % (num, len(STEPS), name))
        t0 = time.time()
        try:
            res = fn(log)
        except StepFail as ex:
            summary["steps"][name] = {"ok": False, "error": str(ex), "log": log}
            json.dump(summary, open(work + "/summary.json", "w"), indent=1)
            print("BUILD_FAIL paso %02d (%s): %s\n  log: %s" % (num, name, ex, log))
            return False
        except Exception as ex:                          # fallo de la propia herramienta
            summary["steps"][name] = {"ok": False, "error": repr(ex), "log": log}
            json.dump(summary, open(work + "/summary.json", "w"), indent=1)
            print("BUILD_FAIL paso %02d (%s): error de la herramienta: %r\n  log: %s" % (num, name, ex, log))
            return False
        summary["steps"][name] = {"ok": True, "secs": round(time.time() - t0, 1), "log": log, **(res or {})}
        print("      OK (%.0fs)" % (time.time() - t0))
        return True

    # ---- 01 copy
    def s_copy(log):
        if not os.path.isfile(src):
            raise StepFail("no existe el .blend fuente %s" % src)
        shutil.copy2(src, P(1))
        open(log, "w").write("copiado %s -> %s (%d bytes)\n" % (src, P(1), os.path.getsize(P(1))))
        return {"bytes": os.path.getsize(P(1))}

    # ---- 02..04, 06: pasos internos
    def internal(num_in, num_out, name):
        def fn(log):
            if not os.path.isfile(P(num_in)):
                raise StepFail("falta la entrada %s (paso anterior)" % P(num_in))
            run_blender(P(num_in), ["--python", SELF, "--", "--bstep", name, "--out", P(num_out)], log, name)
            if not os.path.isfile(P(num_out)) or os.path.getmtime(P(num_out)) < os.path.getmtime(log) - 3600:
                raise StepFail("el paso %s no guardo %s" % (name, P(num_out)))
            return {"out": P(num_out)}
        return fn

    # ---- 05 a14 (guarda sobre la copia: la copio antes)
    def s_a14(log):
        shutil.copy2(P(5), P(6))
        rc, txt = run_blender(P(6), ["--python", SD + "/tento_v31_A14_gestures.py", "--", "--a14", "--save"], log, "a14", ok_codes=(0,))
        if "A14_SUMMARY" not in txt:
            raise StepFail("a14: no hay A14_SUMMARY en el log (el script no termino)")
        if "A14_STOP" in txt:
            raise StepFail("a14: A14_STOP (el alcance de la vara no cierra); ver lineas A14_NEED/A14_SOLVE en el log")
        sm = json.loads(re.findall(r"^A14_SUMMARY (.*)$", txt, re.M)[-1])
        built = [c for c, v in sm.get("clips", {}).items() if v.get("built")]
        if len(built) != 6:
            raise StepFail("a14: se construyeron %d clips de 6: %s" % (len(built), built))
        fails = re.findall(r"^A14_CHECK (\S+) (\S+) FALLA (.*)$", txt, re.M)
        res = {"clips": built, "checks_fallan": ["%s/%s=%s" % f for f in fails]}
        if fails:
            msg = "%d criterios A14 fallan: %s" % (len(fails), ", ".join("%s/%s" % (f[0], f[1]) for f in fails))
            if strict_a14:
                raise StepFail("a14: " + msg)
            summary["warnings"].append(msg)
            print("      AVISO " + msg)
        return res

    # ---- 09 export
    def s_export(log):
        use_ft = False
        if ft_src and os.path.isfile(ft_src):               # opcional: anade flag_throw a 08.blend si el .blend base la tiene
            _, t = run_blender(P(8), ["--python", SELF, "--", "--bstep", "flag_throw", "--src", ft_src, "--out", P(8)], log + ".flag_throw.log", "flag_throw")
            use_ft = "FLAG_THROW_PRESENT" in t
            summary["flag_throw"] = use_ft
        args = ["--python", ROOT + "/tools/lib/blender/export_tento_v31.py", "--", "--real", "--export", "--cine-lying", "--a14-clips", "--flag5-clips"] + (["--flag-throw-clip"] if use_ft else []) + ["--force", "--out", glb]
        rc, txt = run_blender(P(8), args, log, "export", ok_codes=(0, 2, 3))
        m = re.findall(r"^TENTO_V31_EXPORT (.*)$", txt, re.M)
        if not m:
            raise StepFail("export: no hay TENTO_V31_EXPORT en el log")
        js = json.loads(m[-1])
        if "error" in js:
            raise StepFail("export: %s %s" % (js["error"], js.get("missing", "")))
        if rc != 0 or not os.path.isfile(glb):
            errs = (js.get("verify") or {}).get("errors")
            raise StepFail("export: rc=%s errores del glb: %s" % (rc, errs))
        failed = {k: v for k, v in (js.get("failed_checks") or {}).items() if v}
        if failed:
            summary["warnings"].append("criterios de cojera que fallan (export --force): %s" % failed)
            print("      AVISO criterios de cojera: %s" % failed)
        return {"glb": glb, "bytes": os.path.getsize(glb), "actions": (js.get("export") or {}).get("actions"), "lying_ok": (js.get("lying") or {}).get("ok")}

    # ---- 08 verify
    def s_verify(log):
        cmd = [sys.executable, "-I", ROOT + "/tools/lib/blender/export_tento_v31.py", "--verify", glb, "--with-lying", "--with-a14", "--with-flag5", "--with-mast"] + (["--with-flag-throw"] if summary.get("flag_throw") else [])
        r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
        open(log, "w", encoding="utf-8").write(r.stdout + r.stderr)
        if r.returncode != 0:
            raise StepFail("verify: errores en el glb (rc %s): %s" % (r.returncode, r.stdout[-500:].replace("\n", " ")))
        v = json.loads(r.stdout)
        return {"clips": v["clips"], "bones_in_glb": v["bones_in_glb"], "tris": v["tris"], "materials": v["materials"]}

    # ---- 09 copy_game
    def s_copy_game(log):
        if no_copy:
            open(log, "w").write("omitido: --no-copy-to-game\n")
            return {"skipped": True}
        if not os.path.isfile(glb):
            raise StepFail("no hay %s" % glb)
        lines = []
        if os.path.isfile(GAME_GLB):
            bak = "%s/tento_v31_game_before.glb" % work
            shutil.copy2(GAME_GLB, bak)
            lines.append("copia de seguridad del glb del juego: " + bak)
            if os.path.isfile(GAME_IMPORT):
                shutil.copy2(GAME_IMPORT, work + "/tento_v31.glb.import.before")
        shutil.copy2(glb, GAME_GLB)
        lines.append("copiado %s -> %s" % (glb, GAME_GLB))
        os.makedirs(GAME_TEX, exist_ok=True)
        for k in ("albedo", "orm", "normal", "tip"):   # texturas sueltas v31d: que nunca queden viejas
            src_t = "%s/tento_v31d_%s.png" % (TEX, k)
            if os.path.isfile(src_t):
                shutil.copy2(src_t, "%s/tento_v31d_%s.png" % (GAME_TEX, k))
                lines.append("textura %s -> %s" % (src_t, GAME_TEX))
            else:
                summary["warnings"].append("falta textura " + src_t)
        added = ensure_import_loops(GAME_IMPORT, lines)
        open(log, "w", encoding="utf-8").write("\n".join(lines) + "\n")
        return {"import_loops_added": added}

    # ---- 10 godot
    def s_godot(log):
        if no_copy or "--no-godot-tests" in a:
            open(log, "w").write("omitido (%s)\n" % ("--no-copy-to-game: el juego no cambio" if no_copy else "--no-godot-tests"))
            return {"skipped": True}
        ps1 = ROOT + "/tools/godot/run_tests_headless.ps1"
        out = []
        for extra in (["-Import"], ["-Run", "-Cine", "defeat"], ["-Run", "-Cine", "victory"]):
            for intento in range(3):                      # robocopy (9) = otra instancia espeja la misma copia temporal a la vez: reintentar
                r = subprocess.run(["powershell", "-NoProfile", "-File", ps1] + extra, capture_output=True, text=True, encoding="utf-8", errors="replace")
                if not (r.returncode == 3 and "TOOL_FAIL robocopy" in r.stdout):
                    break
                out.append("(reintento %d: %s)" % (intento + 1, r.stdout.strip()[-80:]))
                time.sleep(8)
            out.append("=== %s rc=%s\n%s%s" % (" ".join(extra), r.returncode, r.stdout, r.stderr))
            open(log, "w", encoding="utf-8").write("\n".join(out))
            if r.returncode != 0:
                raise StepFail("godot %s: rc %s (ver log)" % (" ".join(extra), r.returncode))
        return {"ok": True}

    plan = [(1, "copy", s_copy), (2, "props", internal(1, 2, "props")), (3, "extra", internal(2, 3, "extra")), (4, "mast", internal(3, 4, "mast")),
            (5, "lying", internal(4, 5, "lying")), (6, "a14", s_a14), (7, "flag5", internal(6, 7, "flag5")), (8, "skin", internal(7, 8, "skin")), (9, "export", s_export),
            (10, "verify", s_verify), (11, "copy_game", s_copy_game), (12, "godot", s_godot)]
    for num, name, fn in plan:
        if step(num, name, fn) is False:
            return 1
    json.dump(summary, open(work + "/summary.json", "w"), indent=1, default=str)
    print("BUILD_OK  glb: %s%s\n  avisos: %s\n  resumen: %s/summary.json" % (glb, "" if no_copy else " (copiado al juego)", summary["warnings"] or "ninguno", work))
    return 0


def ensure_import_loops(path, log_lines=None):
    """Asegura en `_subresources/animations` del .import un bloque con settings/loop_mode=1 (LINEAR) para cada clip de LOOP_CLIPS.
    Clona el bloque de cine_lying (que ya existe) cambiando el nombre. No toca nada mas. Devuelve la lista de clips anadidos."""
    if not os.path.isfile(path):
        if log_lines is not None:
            log_lines.append(".import no existe: Godot lo creara al importar (loops en codigo: LOOPED_CLIPS)")
        return []
    s = open(path, encoding="utf-8", newline="").read()
    nl = "\r\n" if "\r\n" in s else "\n"
    m = re.search(r'^"cine_lying": \{\r?\n(?:.*\r?\n)*?\},?\r?$', s, re.M)
    added = []
    if m is None:
        if log_lines is not None:
            log_lines.append("AVISO: el .import no tiene bloque cine_lying que clonar; no anado loops")
        return added
    block = m.group(0).rstrip().rstrip(",")
    clones = []
    for clip in LOOP_CLIPS[1:]:
        if re.search(r'^"%s": \{' % clip, s, re.M):
            continue
        clones.append(block.replace('"cine_lying"', '"%s"' % clip, 1))
        added.append(clip)
    if clones:
        s = s.replace(m.group(0), block + "," + nl + ("," + nl).join(clones), 1)
    if added:
        open(path, "w", encoding="utf-8", newline="").write(s)
    if log_lines is not None:
        log_lines.append(".import: loop LINEAR anadido a %s" % (added or "nada (ya estaban)"))
    return added


if __name__ == "__main__":
    if "--bstep" in sys.argv:
        _bstep(sys.argv[sys.argv.index("--bstep") + 1], _args_after_dd())
    else:
        sys.exit(main())
