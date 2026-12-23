#!/usr/bin/env python3
"""libreta_append.py (T-488) - anade una entrada a libretas/<puesto>.md sin reescribir el fichero.

Uso:
  python tools/pipeline/libreta_append.py <puesto> <ID> "<texto>"   (texto '-' = stdin)
  python tools/pipeline/libreta_append.py --check <puesto>

Copia previa a tools/pipeline/_bak/libretas/<puesto>-<timestamp>.md (max 10 por puesto),
escribe en modo append (UTF-8, LF), verifica que el fichero nuevo empieza por el viejo y es
mas largo; si no, restaura la copia y sale con 1. --check avisa (codigo 1) si la libreta
es mas corta que la ultima copia (sobrescritura con Write).
La raiz se deduce de la ruta del script; LIBRETA_ROOT la sustituye (pruebas).
"""
import datetime
import os
import re
import shutil
import sys
from pathlib import Path

MAX_BAK = 10


def root():
    env = os.environ.get("LIBRETA_ROOT")
    return Path(env) if env else Path(__file__).resolve().parents[2]


def paths(puesto):
    r = root()
    return r / "libretas" / f"{puesto}.md", r / "tools" / "pipeline" / "_bak" / "libretas"


def backups(bak, puesto):
    return sorted(bak.glob(f"{puesto}-*.md"), key=lambda p: p.name)


def valid_puesto(puesto):
    return re.fullmatch(r"[a-z0-9][a-z0-9_-]*", puesto) is not None


def check(puesto):
    if not valid_puesto(puesto):
        print(f"ERROR: puesto invalido: {puesto!r}", file=sys.stderr)
        return 1
    lib, bak = paths(puesto)
    if not lib.is_file():
        print(f"ERROR: no existe {lib}", file=sys.stderr)
        return 1
    baks = backups(bak, puesto)
    if not baks:
        print("OK: sin copias con las que comparar")
        return 0
    last = baks[-1]
    old, new = last.stat().st_size, lib.stat().st_size
    if new < old:
        print(f"AVISO: {lib.name} ha encogido ({old} -> {new} bytes) respecto a {last}. "
              f"Posible sobrescritura con Write; recupera de la copia.")
        return 1
    print(f"OK: {lib.name} {new} bytes (copia {old})")
    return 0


def append(puesto, id_, texto):
    if not valid_puesto(puesto):
        print(f"ERROR: puesto invalido: {puesto!r}", file=sys.stderr)
        return 1
    lib, bak = paths(puesto)
    if not lib.is_file():
        print(f"ERROR: no existe {lib}; no se crea (revisa el nombre del puesto)", file=sys.stderr)
        return 1
    if not id_.strip() or not texto.strip():
        print("ERROR: ID y texto no pueden estar vacios", file=sys.stderr)
        return 1
    old = lib.read_bytes()
    bak.mkdir(parents=True, exist_ok=True)
    stamp = datetime.datetime.now().strftime("%Y%m%d-%H%M%S-%f")
    copy = bak / f"{puesto}-{stamp}.md"
    shutil.copyfile(lib, copy)
    for p in backups(bak, puesto)[:-MAX_BAK]:
        p.unlink()
    today = datetime.date.today().isoformat()
    texto = texto.replace("\r\n", "\n").replace("\r", "\n").strip("\n")
    entry = f"### {today} — {id_.strip()}\n{texto}\n"
    sep = b"" if not old or old.endswith(b"\n\n") else (b"\n" if old.endswith(b"\n") else b"\n\n")
    data = sep + entry.encode("utf-8")
    with open(lib, "ab") as f:
        f.write(data)
    new = lib.read_bytes()
    if not (len(new) > len(old) and new.startswith(old)):
        lib.write_bytes(old)
        print("ERROR: verificacion fallida; libreta restaurada desde la copia", file=sys.stderr)
        return 1
    print(f"OK: +{len(new) - len(old)} bytes en {lib} (copia {copy.name})")
    return 0


def main(argv):
    if len(argv) == 3 and argv[1] == "--check":
        return check(argv[2])
    if len(argv) == 4:
        texto = sys.stdin.buffer.read().decode("utf-8") if argv[3] == "-" else argv[3]
        return append(argv[1], argv[2], texto)
    print(__doc__, file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
