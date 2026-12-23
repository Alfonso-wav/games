#!/usr/bin/env python3
"""T-628.4e/4g: refresco de un solo comando del paseo de Tento en el laboratorio (solo LEE game/).

Copia lo que difiera (escenas, scripts, JSON, audio, .glb, materiales, shaders y todo lo que esos
ficheros citan con res://) a rtx_lab/project (motor NVIDIA, path tracing) y rtx_lab/walk_ref (motor
normal, solo audio y pose) e IMPORTA en los dos con su propio motor. Despues se puede grabar.
Repetible: copia solo si el contenido cambia (escribe a .tmp_sync y renombra), el import de Godot es
incremental, nunca borra nada y nunca escribe en game/. Un .glb que otro agente esta guardando
(cabecera glTF con longitud distinta del fichero) se espera unos segundos; si sigue a medias, se
avisa y sale con codigo 2 sin tocar la copia buena del laboratorio.
Uso: python tools/rtx/sync_walk.py [--check] [--no-import] [--lab C:/Users/usuario/rtx_lab]
Salida: 0 bien, 1 --check con diferencias, 2 glb a medias, 3 fallo de import/falta algo.
"""
import argparse, filecmp, glob, os, re, shutil, struct, subprocess, sys, time

GAME = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "game"))
HERE = os.path.dirname(os.path.abspath(__file__))
NORMAL_ENGINE = ("C:/Users/usuario/AppData/Local/Microsoft/WinGet/Packages/"
                 "GodotEngine.GodotEngine_Microsoft.Winget.Source_8wekyb3d8bbwe/Godot_v4.8-stable_win64_console.exe")

# Raices (patrones relativos a game/). De ellas se sigue todo lo que citen con res://.
ROOTS = [
    "scripts/cinematics/*.gd",
    "data/cinematics/*.json",
    "scenes/cinematics/*.tscn",
    "default_bus_layout.tres",
]
# Red de seguridad: cosas que se cargan por nombre construido o por patron (Tento, pasos, ambientes).
EXTRA = [
    "assets/models/characters/tento_v31.glb",
    "assets/models/characters/fins_test/tento_fins_head_skin_v31.glb",
    "assets/models/characters/tento_v31_*.png",
    "assets/textures/tento_v31/*.png",
    "materials/characters/tento_fur.tres",
    "materials/characters/tento_fur_cards.tres",
    "materials/tento_v2_dark/tento_fur_fins.tres",
    "shaders/characters/dy_fur_*",
    "assets/models/buildings/*.glb",
    "assets/models/rooms/*.glb",
    "assets/audio/sfx/footstep_bad_*.ogg", "assets/audio/sfx/footstep_good_*.ogg",
    "assets/audio/sfx/footstep_drag_*.ogg", "assets/audio/sfx/cane_strike_0*.ogg",
    "assets/audio/sfx/cane_strike_soft_*.ogg",
    "assets/audio/sfx/house_*.ogg", "assets/audio/sfx/room_ambience.ogg",
    "assets/audio/sfx/probe_tap.ogg", "assets/audio/sfx/hinge_rust.ogg",
    "assets/audio/sfx/neon_flicker.ogg", "assets/audio/sfx/relay_click.ogg",
]
TEXT_EXT = (".gd", ".tscn", ".tres", ".json", ".gdshader", ".gdshaderinc")
REF_PROJECT = """config_version=5

[application]
config/name="walk_ref"
run/main_scene="res://scenes/cinematics/house_walk.tscn"

[audio]
buses/default_bus_layout="res://default_bus_layout.tres"

[display]
window/size/viewport_width=1920
window/size/viewport_height=1080

[rendering]
renderer/rendering_method="forward_plus"
"""
RES_RE = re.compile(r'res://[^"\'\s)\]},;]+')
TOKEN_RE = re.compile(r"[A-Za-z0-9_]{4,}")


def rel(f):
    return os.path.relpath(f, GAME).replace("\\", "/")


def glob_files(patterns):
    out = []
    for p in patterns:
        for f in sorted(glob.glob(os.path.join(GAME, p))):
            if os.path.isfile(f) and not f.endswith((".import", ".uid", ".tmp_sync")) and not os.path.basename(f).startswith("_"):
                out.append(rel(f))
    return out


def closure():
    """Raices + extras + todo lo que citan por res:// (recursivo en ficheros de texto) + sfx nombrados."""
    seen = set()
    todo = glob_files(ROOTS) + glob_files(EXTRA)
    sfx = {os.path.splitext(os.path.basename(f))[0]: rel(f)
           for f in glob.glob(os.path.join(GAME, "assets/audio/sfx/*.ogg"))}
    while todo:
        r = todo.pop()
        if r in seen:
            continue
        seen.add(r)
        if not r.endswith(TEXT_EXT):
            continue
        try:
            text = open(os.path.join(GAME, r), encoding="utf-8", errors="replace").read()
        except OSError:
            continue
        for m in RES_RE.findall(text):
            p = m[len("res://"):]
            if os.path.isfile(os.path.join(GAME, p)) and p not in seen:
                todo.append(p)
        if r.startswith(("scripts/cinematics/", "data/cinematics/")):
            for tok in TOKEN_RE.findall(text):
                if tok in sfx and sfx[tok] not in seen:
                    todo.append(sfx[tok])
    return sorted(seen)


def glb_ok(path):
    """Un .glb completo tiene en su cabecera (bytes 8-12) la longitud total del fichero."""
    with open(path, "rb") as f:
        head = f.read(12)
    if len(head) < 12 or head[:4] != b"glTF":
        return False
    return struct.unpack("<I", head[8:12])[0] == os.path.getsize(path)


def wait_glbs(rels, tries=6, pause=5):
    bad = []
    for _ in range(tries):
        bad = [r for r in rels if r.endswith(".glb") and not glb_ok(os.path.join(GAME, r))]
        if not bad:
            return []
        time.sleep(pause)
    return bad


def copy(src, dst, check):
    if os.path.exists(dst) and filecmp.cmp(src, dst, shallow=False):
        return False
    if not check:
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        tmp = dst + ".tmp_sync"
        shutil.copyfile(src, tmp)
        os.replace(tmp, dst)
    return True


def sync(dest, rels, check):
    changed = []
    for r in rels:
        src = os.path.join(GAME, r)
        if copy(src, os.path.join(dest, r), check):
            changed.append(r)
        # .import: solo si falta (lo regenera el motor de cada proyecto; no se pisa)
        if os.path.exists(src + ".import"):
            d = os.path.join(dest, r + ".import")
            if not os.path.exists(d) and not check:
                shutil.copyfile(src + ".import", d)
    return changed


def do_import(engine, project, log):
    t0 = time.time()
    with open(log, "w") as lf:
        try:
            rc = subprocess.run([engine, "--headless", "--path", project, "--import"],
                                stdout=lf, stderr=subprocess.STDOUT, timeout=400).returncode
        except subprocess.TimeoutExpired:
            print("IMPORT_TIMEOUT " + project)
            return False
    text = open(log, errors="replace").read()
    errs = [l for l in text.splitlines() if re.search(r"ERROR|SCRIPT ERROR|Parse Error", l)
            and not re.search(r"is_cmdline_mode|singleton|leaked|Unreferenced|still in use at exit|Pages in use", l)]
    print("IMPORT %s rc=%d %.0fs errores=%d" % (os.path.basename(project), rc, time.time() - t0, len(errs)))
    for l in errs[:8]:
        print("   " + l.strip()[:200])
    return rc == 0 and not errs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--no-import", action="store_true")
    ap.add_argument("--lab", default="C:/Users/usuario/rtx_lab")
    a = ap.parse_args()
    rels = closure()
    if not any(r.startswith("scripts/cinematics/") for r in rels) or not any("tento_v31.glb" in r for r in rels):
        print("SYNC_FAIL: no encuentro el paseo en " + GAME)
        sys.exit(3)
    bad = wait_glbs(rels)
    if bad:
        print("SYNC_GLB_A_MEDIAS (otro agente lo esta guardando; vuelve a lanzar): " + ", ".join(bad))
        sys.exit(2)
    pt = os.path.join(a.lab, "project")
    ref = os.path.join(a.lab, "walk_ref")
    total = []
    total += ["pt:" + r for r in sync(pt, rels, a.check)]
    total += ["ref:" + r for r in sync(ref, rels, a.check)]
    # el director no se bifurca: tools/rtx/walk_pt.{gd,tscn} es lo unico propio del laboratorio (solo en project)
    for fn in ("walk_pt.gd", "walk_pt.tscn"):
        own = os.path.join(HERE, fn)
        if os.path.exists(own) and copy(own, os.path.join(pt, fn), a.check):
            total.append("pt:" + fn)
    if not a.check:
        os.makedirs(ref, exist_ok=True)
        p = os.path.join(ref, "project.godot")
        if not os.path.exists(p):
            open(p, "w", newline="\n").write(REF_PROJECT)
    for t in total:
        print(("DIFF " if a.check else "COPIADO ") + t)
    print("SYNC_FICHEROS %d vigilados, %d %s" % (len(rels), len(total), "distintos" if a.check else "copiados"))
    if a.check:
        sys.exit(1 if total else 0)
    ok = True
    if not a.no_import:
        pt_engine = os.path.join(a.lab, "bin", "godot.windows.editor.x86_64.console.exe")
        ok = do_import(pt_engine, pt, os.path.join(a.lab, "sync_import_pt.log"))
        ok = do_import(NORMAL_ENGINE, ref, os.path.join(a.lab, "sync_import_ref.log")) and ok
    print("SYNC_OK" if ok else "SYNC_FALLO_IMPORT")
    sys.exit(0 if ok else 3)


if __name__ == "__main__":
    main()
