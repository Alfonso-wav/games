"""batch_run.py (T-466) - ejecuta un script Python-Fu en gimp-console (GIMP 3, sin interfaz).

Proceso aparte: no toca el GIMP vivo ni el MCP. Siempre con --quit y tiempo limite (L-164).
Uso:  python tools/lib/gimp/batch_run.py script.py [--timeout 300] [--args a b ...]
El script corre con exec() dentro de python-fu-eval: `Gimp`, `Gegl`, `Gio` ya importados;
recibe `ARGS` (lista de str). Debe terminar con salida normal; imprime lo que quiera con print.
Devuelve rc 0 ok, 1 error de GIMP/script, 124 timeout, 2 no hay gimp-console.
"""
import argparse, glob, os, subprocess, sys, time

def find_gimp():
    c = [os.environ.get("GIMP_CONSOLE", "")]
    for base in (os.environ.get("LOCALAPPDATA", ""), os.environ.get("ProgramFiles", "")):
        c += sorted(glob.glob(os.path.join(base, "Programs", "GIMP 3", "bin", "gimp-console-3.*.exe")), reverse=True)
        c += sorted(glob.glob(os.path.join(base, "GIMP 3", "bin", "gimp-console-3.*.exe")), reverse=True)
    return next((p for p in c if p and os.path.isfile(p)), None)

def run(script, args=(), timeout=300):
    exe = find_gimp()
    if not exe:
        return 2, "gimp-console no encontrado (define GIMP_CONSOLE)"
    code = ("import sys\nfrom gi.repository import Gio\nARGS=%r\n"
            "exec(compile(open(%r,encoding='utf-8').read(),%r,'exec'))" % (list(args), os.path.abspath(script), os.path.abspath(script)))
    cmd = [exe, "-i", "--no-data", "--no-fonts", "--quit", "--batch-interpreter", "python-fu-eval", "-b", code]
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout, encoding="utf-8", errors="replace")
    except subprocess.TimeoutExpired:
        return 124, "timeout %ss" % timeout
    out = (p.stdout + p.stderr).strip()
    bad = any(k in out for k in ("Traceback", "Error", "error:"))
    return (1 if p.returncode or bad else 0), out

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("script"); ap.add_argument("--timeout", type=int, default=300)
    ap.add_argument("--args", nargs="*", default=[])
    a = ap.parse_args()
    t = time.time(); rc, out = run(a.script, a.args, a.timeout)
    print(out); print("rc=%d  %.1fs" % (rc, time.time() - t)); sys.exit(rc)
