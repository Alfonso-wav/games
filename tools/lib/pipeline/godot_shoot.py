"""Capturas de juego sin el editor (T-023): copia el proyecto Godot, lanza godot_shot_runner.gd
con una resolucion exacta y deja los PNG en la carpeta de salida. Ver tools/lib/INDEX.md.

    python tools/lib/pipeline/godot_shoot.py <escenario.gd> <carpeta_salida> [--res 1280x720] [--project game]
"""
import argparse
import glob
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
RUNNER = os.path.join(HERE, "godot_shot_runner.gd")


def find_godot() -> str:
    pattern = os.path.expandvars(
        r"%LOCALAPPDATA%\Microsoft\WinGet\Packages\GodotEngine.GodotEngine_*\Godot_v*_win64.exe")
    found = [p for p in glob.glob(pattern) if "console" not in p.lower()]
    if not found:
        sys.exit("no encuentro el ejecutable de Godot")
    return found[0]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("scenario")
    ap.add_argument("out_dir")
    ap.add_argument("--res", default="1280x720")
    ap.add_argument("--project", default="game")
    ap.add_argument("--timeout", type=int, default=240)
    ap.add_argument("--import", dest="do_import", action="store_true",
                    help="reimporta la copia (cache de class_name al dia) antes de capturar; T-244.3")
    a = ap.parse_args()
    scenario = os.path.abspath(a.scenario)
    out_dir = os.path.abspath(a.out_dir)
    tmp = tempfile.mkdtemp(prefix="godot_shoot_")
    copy = os.path.join(tmp, "p")
    shutil.copytree(a.project, copy, ignore=shutil.ignore_patterns("captures", "out"))
    if a.do_import:
        subprocess.run([find_godot(), "--headless", "--path", copy, "--import"],
                       capture_output=True, text=True, timeout=600)
    cmd = [find_godot(), "--path", copy, "--resolution", a.res, "--windowed",
           "-s", RUNNER, "--", scenario, out_dir]
    print(" ".join(cmd))
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8",
                           errors="replace", timeout=a.timeout)
        print(r.stdout[-3000:])
        if r.stderr.strip():
            print("STDERR:", r.stderr[-3000:])
        return r.returncode
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(main())
