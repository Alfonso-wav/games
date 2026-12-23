#!/usr/bin/env python3
"""Prueba minima de libreta_append.py sobre un directorio temporal (nunca libretas reales).
python tools/pipeline/tests/test_libreta_append.py"""
import os
import subprocess
import sys
import tempfile
from pathlib import Path

S = str(Path(__file__).resolve().parents[1] / "libreta_append.py")


def run(root, *a, stdin=None):
    env = dict(os.environ, LIBRETA_ROOT=str(root))
    return subprocess.run([sys.executable, S, *a], env=env, input=stdin,
                          capture_output=True, text=True, encoding="utf-8")


with tempfile.TemporaryDirectory() as t:
    root = Path(t)
    (root / "libretas").mkdir()
    lib = root / "libretas" / "demo.md"
    base = "### 2026-01-01 — T-1\nviejo\n"
    lib.write_bytes(base.encode())
    r = run(root, "demo", "T-2", "nuevo ñ")
    assert r.returncode == 0, r.stderr
    new = lib.read_bytes()
    assert new.startswith(base.encode()) and b"\r" not in new and "T-2\nnuevo ñ\n".encode() in new
    r = run(root, "demo", "T-3", "-", stdin="por stdin")
    assert r.returncode == 0 and b"por stdin" in lib.read_bytes()
    r = run(root, "noexiste", "T-4", "x")
    assert r.returncode == 1 and not (root / "libretas" / "noexiste.md").exists()
    assert run(root, "--check", "demo").returncode == 0
    lib.write_text("### recortado\n", encoding="utf-8")  # simula Write
    r = run(root, "--check", "demo")
    assert r.returncode == 1 and "encogido" in r.stdout, r.stdout
    for i in range(12):
        lib.write_bytes(base.encode())
        run(root, "demo", f"T-{i}", "x")
    assert len(list((root / "tools/pipeline/_bak/libretas").glob("demo-*.md"))) == 10
print("OK: 5 pruebas pasadas")
