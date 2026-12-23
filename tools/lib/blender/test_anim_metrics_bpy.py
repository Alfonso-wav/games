"""Prueba de equivalencia anim_metrics.py (bpy) frente a AnimMetrics (GDScript). T-021.E3.

Reentrante: cada ejecucion reconstruye todo desde cero (escena vacia, armature sintetico, acciones),
mide los mismos 6 casos sinteticos que game/tests/studio_lib/test_anim_metrics.gd y compara el JSON con el
que produce Godot en headless sobre una COPIA del proyecto (nunca toca game/).

    blender.exe -b --python tools/lib/blender/test_anim_metrics_bpy.py -- [--godot RUTA_EXE] [--godot-json fich.json]
                                                                          [--keep]
- Sin --godot-json lanza Godot: exe de --godot, de la variable GODOT o de WinGet (Godot_v*_win64_console.exe).
- Con --godot-json compara contra un volcado ya hecho (sin Godot).
Criterio: mismas claves y estructura; bool/str/None iguales; numeros con +-2 % (mas 1e-3 absoluto para
valores cercanos a cero, por el redondeo a 1e-4 de ambas versiones). Sale con codigo 0 si todo coincide.
"""
import glob
import json
import math
import os
import shutil
import subprocess
import sys
import tempfile

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, HERE)
import anim_metrics as am  # noqa: E402

RATE_HZ = 120.0
SPEED = 1.2
CYCLE = 2.0 / 3.0
DUTY = 0.6
ANKLE_Y = 0.08
LIFT = 0.12
HIP_Y = 0.5
WALK_CONFIG = {"feet": ["foot.L", "foot.R"], "hips": "hips", "loop_bones": ["hips", "foot.L", "foot.R"]}
MARKER = {"name": "impact", "bone": "stick", "offset": (0.0, 0.0, 0.9), "expected_s": 0.10}


# --- Marcha sintetica (misma formula que el GDScript) -------------------------------------------

def _foot(p, author, slip):
    stance = author * DUTY * CYCLE
    if p < DUTY:
        u = p / DUTY
        return stance * 0.5 - stance * u + slip * u, ANKLE_Y
    u = (p - DUTY) / (1.0 - DUTY)
    p0 = -stance * 0.5 + slip
    p1 = stance * 0.5
    m = -author * (1.0 - DUTY) * CYCLE
    u2, u3 = u * u, u * u * u
    f = (2 * u3 - 3 * u2 + 1) * p0 + (u3 - 2 * u2 + u) * m + (-2 * u3 + 3 * u2) * p1 + (u3 - u2) * m
    return f, ANKLE_Y + LIFT * math.sin(math.pi * u)


def build_armature():
    """root, hips(hijo de root, reposo z=0.5), foot.L, foot.R (hijos de root), stick (hijo de hips, x=0.2).
    Huesos sin giro de reposo: cabeza = posicion, cola = cabeza + 0.1 en Y, roll 0."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scn = bpy.context.scene
    scn.render.fps, scn.render.fps_base = int(RATE_HZ), 1.0
    arm_data = bpy.data.armatures.new("sintetico")
    arm = bpy.data.objects.new("sintetico", arm_data)
    scn.collection.objects.link(arm)
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode="EDIT")
    heads = {"root": (0, 0, 0), "hips": (0, 0, HIP_Y), "foot.L": (0, 0, 0), "foot.R": (0, 0, 0),
             "stick": (0.2, 0, HIP_Y)}
    parents = {"hips": "root", "foot.L": "root", "foot.R": "root", "stick": "hips"}
    for n, h in heads.items():
        eb = arm_data.edit_bones.new(n)
        eb.head = h
        eb.tail = (h[0], h[1] + 0.1, h[2])
        eb.roll = 0.0
    for n, p in parents.items():
        arm_data.edit_bones[n].parent = arm_data.edit_bones[p]
    bpy.ops.object.mode_set(mode="OBJECT")
    for pb in arm.pose.bones:
        pb.rotation_mode = "QUATERNION"
    return arm


def _quat(axis, ang):
    s = math.sin(ang * 0.5)
    return (math.cos(ang * 0.5), axis[0] * s, axis[1] * s, axis[2] * s)


def key_walk(arm, name, duration_s, opts):
    """Una clave por frame (a 120 fps), interpolacion lineal. Mapa Godot->Blender: (x,y,z)->(x,-z,y)."""
    bpy.context.preferences.edit.keyframe_new_interpolation_type = "LINEAR"
    act = bpy.data.actions.new(name)
    arm.animation_data_create().action = act
    author = opts.get("author_speed", SPEED)
    pbs = arm.pose.bones
    for frame in range(int(round(duration_s * RATE_HZ)) + 1):
        t = frame / RATE_HZ
        phase = (t / CYCLE) % 1.0
        fl = _foot(phase, author, opts.get("slip_m", 0.0))
        fr = _foot((phase + 0.5) % 1.0, author, 0.0)
        pbs["foot.L"].location = (-0.1, fl[0], fl[1])
        pbs["foot.R"].location = (0.1, fr[0], fr[1])
        pbs["hips"].location = (0.0, 0.0, opts.get("hip_amp_m", 0.02) * math.cos(math.tau * 2.0 * t / CYCLE))
        yaw = 5.0 * math.sin(math.tau * t / CYCLE) + opts.get("hip_drift_deg", 0.0) * t / CYCLE
        pbs["hips"].rotation_quaternion = _quat((0, 0, 1), math.radians(yaw))
        peak = opts.get("stick_peak_s", -1.0)
        if peak >= 0.0:
            swing = math.radians(90.0) / (1.0 + math.exp(-(t - peak) / 0.02))
            pbs["stick"].rotation_quaternion = _quat((1, 0, 0), swing)
        for n in ("foot.L", "foot.R", "hips"):
            pbs[n].keyframe_insert("location", frame=frame)
        pbs["hips"].keyframe_insert("rotation_quaternion", frame=frame)
        if peak >= 0.0:
            pbs["stick"].keyframe_insert("rotation_quaternion", frame=frame)
    return act


def measure(case, config):
    """Reconstruye todo y mide un caso (reentrante)."""
    arm = build_armature()
    act = key_walk(arm, case["name"], case["duration_s"], case["opts"])
    m = am.AnimMetrics(["root", "hips", "foot.L", "foot.R", "stick"], RATE_HZ)
    m.sample_action(arm, act, root_velocity=(0.0, case["root_speed"], 0.0))
    return m.analyze(config)


CASES = [
    ("walk", {"opts": {}, "duration_s": CYCLE * 2.5, "root_speed": SPEED}, WALK_CONFIG),
    ("slip", {"opts": {"slip_m": 0.05}, "duration_s": CYCLE * 2.5, "root_speed": SPEED}, WALK_CONFIG),
    ("speed", {"opts": {}, "duration_s": CYCLE * 2.5, "root_speed": SPEED * 1.1}, WALK_CONFIG),
    ("flat_hips", {"opts": {"hip_amp_m": 0.0}, "duration_s": CYCLE * 2.5, "root_speed": SPEED}, WALK_CONFIG),
    ("drift", {"opts": {"hip_drift_deg": 2.0}, "duration_s": CYCLE, "root_speed": SPEED}, WALK_CONFIG),
    ("marker", {"opts": {"stick_peak_s": 0.10}, "duration_s": 0.5, "root_speed": 0.0}, {"markers": [MARKER]}),
]


# --- Godot headless -----------------------------------------------------------------------------

def find_godot(explicit=""):
    if explicit and os.path.exists(explicit):
        return explicit
    if os.environ.get("GODOT") and os.path.exists(os.environ["GODOT"]):
        return os.environ["GODOT"]
    pat = os.path.join(os.environ.get("LOCALAPPDATA", ""), "Microsoft", "WinGet", "Packages",
                       "GodotEngine.GodotEngine_*", "Godot_v*_win64_console.exe")
    found = sorted(glob.glob(pat))
    return found[-1] if found else ""


def run_godot(exe, out_json):
    """Copia game/ a %TEMP%, anade el script de referencia y lo ejecuta en headless."""
    copy = os.path.join(tempfile.gettempdir(), "dy_godot_anim_metrics")
    if os.path.isdir(copy):
        shutil.rmtree(copy, ignore_errors=True)
    shutil.copytree(os.path.join(REPO, "game"), copy,
                    ignore=shutil.ignore_patterns(".godot", "*.import", "tests", "captures"))
    shutil.copy(os.path.join(HERE, "anim_metrics_reference.gd"), os.path.join(copy, "anim_metrics_reference.gd"))
    r = subprocess.run([exe, "--headless", "--path", copy, "-s", "res://anim_metrics_reference.gd", "--", out_json],
                       capture_output=True, text=True, timeout=240)
    print("[godot]", (r.stdout or "").strip().splitlines()[-1:] or r.stdout, r.stderr.strip()[:500])
    return r.returncode == 0 and os.path.exists(out_json)


# --- Comparacion --------------------------------------------------------------------------------

def compare(a, b, path, errs, rel=0.02, abs_eps=1e-3):
    """a = bpy, b = Godot. Acumula diferencias en errs."""
    if isinstance(a, dict) and isinstance(b, dict):
        if set(a) != set(b):
            errs.append(f"{path}: claves distintas bpy-solo={sorted(set(a) - set(b))} godot-solo={sorted(set(b) - set(a))}")
        for k in a:
            if k in b and not (path == "" and k == "engine"):
                compare(a[k], b[k], f"{path}/{k}", errs, rel, abs_eps)
    elif isinstance(a, list) and isinstance(b, list):
        if len(a) != len(b):
            errs.append(f"{path}: longitud {len(a)} != {len(b)}")
        for i, (x, y) in enumerate(zip(a, b)):
            compare(x, y, f"{path}[{i}]", errs, rel, abs_eps)
    elif isinstance(a, bool) or isinstance(b, bool) or a is None or b is None or isinstance(a, str):
        if a != b:
            errs.append(f"{path}: {a!r} != {b!r}")
    else:
        if abs(a - b) > max(abs_eps, rel * max(abs(a), abs(b))):
            errs.append(f"{path}: {a} != {b}")


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    opt = lambda k: argv[argv.index(k) + 1] if k in argv and argv.index(k) + 1 < len(argv) else ""
    out_dir = tempfile.gettempdir()
    bpy_res = {}
    for name, case, config in CASES:
        case = dict(case, name=name)
        bpy_res[name] = measure(case, config)
    with open(os.path.join(out_dir, "anim_metrics_bpy.json"), "w", encoding="utf-8") as f:
        json.dump(bpy_res, f, indent="\t")

    gd_json = opt("--godot-json")
    if not gd_json:
        exe = find_godot(opt("--godot"))
        if not exe:
            print("FALLO: no encuentro Godot (--godot RUTA, variable GODOT o WinGet)")
            sys.exit(2)
        gd_json = os.path.join(out_dir, "anim_metrics_godot.json")
        if os.path.exists(gd_json):
            os.remove(gd_json)
        if not run_godot(exe, gd_json):
            print("FALLO: Godot headless no produjo el JSON")
            sys.exit(2)
    with open(gd_json, "r", encoding="utf-8") as f:
        gd_res = json.load(f)

    total = 0
    for name, _, _ in CASES:
        errs = []
        compare(bpy_res[name], gd_res[name], "", errs)
        total += len(errs)
        a = bpy_res[name]
        resumen = {k: a[k].get("pass") for k in a if isinstance(a[k], dict) and "pass" in a[k]}
        print(f"[{name}] {'OK' if not errs else 'DIFERENCIAS'} pass={a['pass']} {resumen}")
        for e in errs:
            print("   ", e)
    print("RESULTADO:", "EQUIVALENTE (+-2 %)" if total == 0 else f"{total} diferencias")
    sys.exit(0 if total == 0 else 1)


main()
