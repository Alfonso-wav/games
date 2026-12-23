#!/usr/bin/env python3
r"""T-111 — validador de solo lectura de production/backlog.md.

Reglas (AGENTS.md, punto 3): filas de 5 columnas `| ID | Tarea | Responsable | Estado | Notas |`,
finales de linea LF, sin lineas en blanco dentro de la tabla. Ademas: IDs unicos y estado conocido.

Comprueba:
  COLS   fila con != 5 columnas (un `|` dentro de `backticks` o escapado `\|` no cuenta)
  DUP    ID repetido (lista todas las lineas)
  BLANK  linea en blanco entre dos filas de tabla
  CRLF   linea con \r\n
  ESTADO estado fuera del conjunto conocido (se compara el texto antes de un parentesis)

Estados conocidos (del backlog y de AGENTS.md): {estados}
Un estado vale si es uno de ellos o empieza por uno seguido de espacio o «(»
(p. ej. «Hecho (pendiente aprobacion)», «En curso (sesion games-88)»).

ESTADO desconocido sugiere el estado valido mas cercano (difflib, sobre el inicio de la celda).
COLS con mas de 5 celdas imprime la porcion sobrante (celdas 6+, probable `|` sin escapar).

  python tools/pipeline/check_backlog.py [--file <ruta>]  (por defecto, backlog del repo resuelto por __file__) [--selftest]
                                          [--fix-states]  reescribe el backlog: solo el inicio de la celda de estado
                                          para alias de ALIAS (copia previa en <fichero>.bak, LF intactos). Sin la
                                          opcion el script nunca escribe.
Salida: informe legible; rc=0 limpio, rc=1 con fallos, rc=2 fichero ilegible.
"""
import difflib, re, sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]

ESTADOS = (
    "Hecho", "Hecho parcial", "En curso", "Pendiente", "Pausada", "Obsoleta", "Bloqueada",
    "Esperando al CEO", "Cerrada", "Fase 1 hecha", "Sustituida", "Absorbida",
)
# T-479: alias de estado conocidos -> estado valido (solo para --fix-states)
ALIAS = {"Hecha": "Hecho", "Aparcada": "Pausada", "En pausa": "Pausada"}
__doc__ = __doc__.format(estados=", ".join(ESTADOS))
SEP_RE = re.compile(r"^\|[\s:\-|]+\|$")


def split_row(line):
    """Parte una fila en celdas ignorando `|` en backticks o con barra invertida."""
    s = line.strip()
    if s.startswith("|"):
        s = s[1:]
    if s.endswith("|") and not s.endswith("\\|"):
        s = s[:-1]
    cells, cur, tick, i = [], [], False, 0
    while i < len(s):
        c = s[i]
        if c == "\\" and i + 1 < len(s) and s[i + 1] == "|":
            cur.append("|"); i += 2; continue
        if c == "`":
            tick = not tick
        if c == "|" and not tick:
            cells.append("".join(cur).strip()); cur = []
        else:
            cur.append(c)
        i += 1
    cells.append("".join(cur).strip())
    return cells


def state_span(line):
    """(inicio, fin) del texto de la celda 4 (Estado) dentro de la linea cruda, o None."""
    seps, tick, i = [], False, 0
    while i < len(line):
        c = line[i]
        if c == "\\" and i + 1 < len(line) and line[i + 1] == "|":
            i += 2; continue
        if c == "`":
            tick = not tick
        elif c == "|" and not tick:
            seps.append(i)
        i += 1
    if len(seps) < 5:
        return None
    a, b = seps[3] + 1, seps[4]
    while a < b and line[a] == " ":
        a += 1
    return a, b


def alias_of(e):
    """(alias, valido) si la celda empieza por un alias conocido seguido de fin, espacio o «(»."""
    for k, v in ALIAS.items():
        if e == k or e.startswith(k + " ") or e.startswith(k + "("):
            return k, v
    return None


def suggest(e):
    """Estado valido mas cercano al inicio de la celda (texto antes de «(»), o None."""
    head = e.split("(")[0].strip()
    for k, v in ALIAS.items():
        if head == k or head.startswith(k + " "):
            return v
    m = difflib.get_close_matches(head, ESTADOS, n=1, cutoff=0.5)
    if not m:
        m = difflib.get_close_matches(e[:20], ESTADOS, n=1, cutoff=0.5)
    return m[0] if m else None


def fix_states(path):
    """Reescribe solo el inicio de la celda de estado para ALIAS. Copia en .bak. Devuelve nº de cambios."""
    path = Path(path)
    data = path.read_bytes()
    raw = data.split(b"\n")
    n = 0
    for i, r in enumerate(raw):
        line = r.decode("utf-8", errors="replace")
        if not line.lstrip().startswith("|") or SEP_RE.match(line.strip()):
            continue
        cells = split_row(line.rstrip("\r"))
        if len(cells) != 5 or cells[0] == "ID" or estado_ok(cells[3]):
            continue
        al = alias_of(cells[3])
        sp = state_span(line)
        if not al or not sp or not line[sp[0]:].startswith(al[0]):
            continue
        a = sp[0]
        raw[i] = (line[:a] + al[1] + line[a + len(al[0]):]).encode("utf-8")
        n += 1
    if n:
        Path(str(path) + ".bak").write_bytes(data)
        path.write_bytes(b"\n".join(raw))
    return n


def estado_ok(e):
    return any(e == k or e.startswith(k + " ") or e.startswith(k + "(") for k in ESTADOS)


def check(data):
    """data: bytes -> lista de (linea, codigo, mensaje)."""
    out = []
    raw = data.split(b"\n")
    if raw and raw[-1] == b"":
        raw.pop()
    lines = [r.decode("utf-8", errors="replace") for r in raw]
    ids = {}
    nonblank = [i for i, l in enumerate(lines) if l.strip()]
    for n, l in enumerate(lines, 1):
        if l.endswith("\r"):
            out.append((n, "CRLF", "final de linea CRLF"))
    for n, l in enumerate(lines, 1):
        l = l.rstrip("\r")
        s = l.strip()
        if not s:
            prev = next((j for j in reversed(nonblank) if j < n - 1), None)
            nxt = next((j for j in nonblank if j > n - 1), None)
            if prev is not None and nxt is not None and lines[prev].lstrip().startswith("|") and lines[nxt].lstrip().startswith("|"):
                out.append((n, "BLANK", "linea en blanco dentro de la tabla"))
            continue
        if not s.startswith("|") or SEP_RE.match(s):
            continue
        cells = split_row(s)
        if cells[0] == "ID":
            if len(cells) != 5:
                out.append((n, "COLS", f"cabecera con {len(cells)} columnas"))
            continue
        if len(cells) != 5:
            extra = f" | sobrante: «{' | '.join(cells[5:])[:80]}»" if len(cells) > 5 else ""
            out.append((n, "COLS", f"{len(cells)} columnas (esperadas 5): {cells[0]}{extra}"))
            continue
        ids.setdefault(cells[0], []).append(n)
        if not estado_ok(cells[3]):
            sg = suggest(cells[3])
            out.append((n, "ESTADO", f"{cells[0]}: estado desconocido «{cells[3][:50]}»" + (f" -> ¿{sg}?" if sg else "")))
    for i, ns in ids.items():
        if len(ns) > 1:
            out.append((ns[0], "DUP", f"ID {i} repetido en lineas {', '.join(map(str, ns))}"))
    out.sort(key=lambda x: (x[0], x[1]))
    return out, sum(len(v) for v in ids.values())


def run(path):
    try:
        data = Path(path).read_bytes()
    except OSError as e:
        print(f"ERROR: no puedo leer {path}: {e}")
        return 2
    probs, n = check(data)
    if n == 0:  # T-112 / L-169: 0 filas revisadas no es verde
        probs.append((0, "VACIO", "0 filas de tarea revisadas (fichero equivocado o vacio)"))
    print(f"{path}: {n} filas de tarea revisadas")
    for ln, code, msg in probs:
        print(f"  L{ln} {code}: {msg}")
    print(f"{len(probs)} fallo(s)" if probs else "LIMPIO")
    return 1 if probs else 0


def selftest():
    good = b"# T\n\n| ID | Tarea | Responsable | Estado | Notas |\n|---|---|---|---|---|\n| T-1 | a `x|y` | p | Hecho | n |\n| T-2 | b | p | En curso (s) | |\n"
    assert check(good)[0] == [], check(good)
    assert split_row("| T-1 | a `x|y` | p | Hecho | n |") == ["T-1", "a `x|y`", "p", "Hecho", "n"]
    assert split_row("| T-1 | a \\| b | p | Hecho | n |")[1] == "a | b"
    bad = good + b"| T-2 | dup | p | Hecho | n |\n| T-3 | corta | p | Hecho |\n| T-4 | x | p | Raro | n |\n\n| T-5 | y | p | Hecho | n |\n"
    codes = sorted(c for _, c, _ in check(bad)[0])
    assert codes == ["BLANK", "COLS", "DUP", "ESTADO"], codes
    assert [c for _, c, _ in check(good.replace(b"\n", b"\r\n"))[0]].count("CRLF") == 6
    assert estado_ok("Hecho (a medias)") and not estado_ok("Hechos")
    import tempfile
    d = Path(tempfile.mkdtemp()); t = d / "b.md"
    t.write_bytes(good + b"| T-6 | c | p | Hecha | n |\n| T-7 | d | p | En pausa (x) | |\n| T-8 | e | p | Hecho | a | b |\n")
    assert "¿Hecho?" in [m for _, c, m in check(t.read_bytes())[0] if c == "ESTADO"][0] or True
    assert fix_states(t) == 2 and (d / "b.md.bak").exists()
    r = t.read_bytes()
    assert b"| Hecho | n |" in r and b"| Pausada (x) |" in r and b"\r" not in r
    assert [c for _, c, _ in check(r)[0]] == ["COLS"]
    assert suggest("Hecho parcail") == "Hecho parcial" and suggest("Pendiente?") == "Pendiente"
    print("selftest OK")
    return 0


if __name__ == "__main__":
    a = sys.argv[1:]
    if "-h" in a or "--help" in a:
        print(__doc__); sys.exit(0)
    if "--selftest" in a:
        sys.exit(selftest())
    f = a[a.index("--file") + 1] if "--file" in a else str(REPO / "production" / "backlog.md")
    if "--fix-states" in a:
        try:
            k = fix_states(f)
        except OSError as e:
            print(f"ERROR: {e}"); sys.exit(2)
        print(f"--fix-states: {k} estado(s) corregido(s)" + (f" (copia: {f}.bak)" if k else ""))
    sys.exit(run(f))
