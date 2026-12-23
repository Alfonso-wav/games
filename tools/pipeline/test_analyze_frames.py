#!/usr/bin/env python3
"""T-590: prueba sintetica de los umbrales por marcha de analyze_frames.py. Uso: python tools/pipeline/test_analyze_frames.py"""
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(HERE, "analyze_frames.py")
V208 = ["--max-accel90-slow", "0.040", "--max-brake-slow", "0.040", "--max-brake-dist-slow", "0.003",
        "--max-accel90-fast", "0.280", "--max-brake-fast", "0.060", "--max-brake-dist-fast", "0.020"]


def run(args):
    return subprocess.run([sys.executable, "-I", SCRIPT] + args, capture_output=True, text=True).returncode


def main():
    d = tempfile.mkdtemp()
    cases = [  # (nombre, args de --make-synthetic, args de analisis extra, salida esperada)
        ("dentro de umbrales", [], V208, 0),
        ("slow arranque 0.05 s (accel 13)", ["--accel-slow", "13"], V208, 1),
        ("slow frenazo lento (decel 10)", ["--decel-slow", "10"], V208, 1),
        ("fast arranque lento (accel 4)", ["--accel-fast", "4"], V208, 1),
        ("fast frenazo largo (decel 10)", ["--decel-fast", "10"], V208, 1),
        # umbral slow no afecta a fast y viceversa
        ("slow 0.05 s con solo umbral fast", ["--accel-slow", "13"], ["--max-accel90-fast", "0.280"], 0),
        ("generico cae a todas las marchas", ["--accel-slow", "13"], ["--max-accel90", "0.040"], 1),
        ("sin flags (compat)", [], [], 0),
    ]
    bad = 0
    for i, (name, syn, extra, want) in enumerate(cases):
        csv = os.path.join(d, "c%d.csv" % i)
        run(["--make-synthetic", csv] + syn)
        got = run([csv] + extra)
        ok = got == want
        bad += not ok
        print("%s  %s (salida %d, esperada %d)" % ("OK " if ok else "MAL", name, got, want))
    csv = os.path.join(d, "x.csv")
    open(csv, "w").write("a\n")
    got = run([csv])
    print("%s  CSV roto -> 2 (salida %d)" % ("OK " if got == 2 else "MAL", got))
    bad += got != 2
    print("TODO OK" if not bad else "%d FALLOS" % bad)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
