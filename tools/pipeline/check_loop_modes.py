#!/usr/bin/env python3
"""T-085 — avisa de clips de bucle sin loop_mode 1/2 en los .glb.import.

Recorre game/assets/**/*.glb.import, lee los nombres de clip del JSON del glb
(sin dependencias) y comprueba que los que parecen bucle (idle*, walk*, run*,
*_loop, *_limp*) tengan loop_mode 1 (lineal) o 2 (ping-pong), ya sea en
`"<clip>": {"settings/loop_mode"}` o en un slice con ese nombre dentro de
`_subresources.animations`. Salida 1 si hay avisos.
Se ignoran los clips `*_test` (T-166) y los aditivos/one-shots (`*_add`, `*_call`, `*_break`).

  python tools/pipeline/check_loop_modes.py [--root game/assets] [--selftest]
"""
import fnmatch, json, re, struct, sys
from pathlib import Path

LOOP_PATTERNS = ("idle*", "walk*", "run*", "*_loop", "*_limp*")
# Aditivos y one-shots que casan por prefijo pero no son bucle.
# T-166: clips de prueba (`walk_test`, `eye_test` de orox_block.glb) no son de juego: sufijo `_test`.
# Solo SUFIJO: `walk_test_2` o `test_walk` siguen exigiendo bucle (un clip real no debe llamarse *_test).
IGNORE_PATTERNS = ("*_add", "*_call", "*_break", "*_test")
# T-098: bucle automatico real del importador de Godot (resource_importer_scene.cpp):
# tras quitar digitos, espacios y "_" finales, el nombre acaba en _loop/-loop/_cycle/-cycle,
# o contiene $loop/$cycle (sin mayusculas). Prefijo o token en medio NO valen.
AUTO_SUFFIXES = ("_loop", "-loop", "_cycle", "-cycle")
AUTO_TOKENS = ("$loop", "$cycle")
REPO = Path(__file__).resolve().parents[2]
BLOCK_RE = re.compile(r'^"([^"]+)": \{\s*$')


def is_loop_name(name):
    n = name.lower()
    if any(fnmatch.fnmatch(n, p) for p in IGNORE_PATTERNS):
        return False
    return any(fnmatch.fnmatch(n, p) for p in LOOP_PATTERNS)


def auto_loop(name):
    """-> (es_bucle_auto, nombre_limpio). El importador quita el token del nombre."""
    low = name.lower()
    for t in AUTO_TOKENS:
        i = low.find(t)
        if i >= 0:
            return True, name[:i] + name[i + len(t):]
    stripped = low.rstrip("0123456789 _")
    for t in AUTO_SUFFIXES:
        if stripped.endswith(t):
            return True, name[:len(stripped) - len(t)]
    return False, name


def glb_clips(path):
    with open(path, "rb") as f:
        head = f.read(20)
        if len(head) < 20 or head[:4] != b"glTF":
            raise ValueError("no es glb")
        clen, ctype = struct.unpack("<II", head[12:20])
        data = json.loads(f.read(clen).decode("utf-8"))
    return [a.get("name", "") for a in data.get("animations", [])]


def import_modes(text):
    """-> {clip: loop_mode} de _subresources.animations (settings o slice con nombre)."""
    modes, in_anim, cur = {}, False, None
    slice_names, slice_loops = {}, {}
    for line in text.splitlines():
        s = line.strip().rstrip(",")
        if not in_anim:
            if s == '"animations": {':
                in_anim = True
            continue
        if line.startswith("}"):  # cierra el dict animations
            if cur is None:
                break
            cur = None
            continue
        m = BLOCK_RE.match(line)
        if m:
            cur = m.group(1)
            slice_names, slice_loops = {}, {}
            continue
        if cur is None:
            continue
        m = re.match(r'"settings/loop_mode": (\d+)', s)
        if m:
            modes[cur] = max(modes.get(cur, 0), int(m.group(1)))
            continue
        m = re.match(r'"slice_(\d+)/name": "(.*)"', s)
        if m and m.group(2):
            nm = m.group(2)
            modes.setdefault(nm, 0)
            slice_names[m.group(1)] = nm
            if m.group(1) in slice_loops:
                modes[nm] = max(modes[nm], slice_loops[m.group(1)])
            continue
        m = re.match(r'"slice_(\d+)/loop_mode": (\d+)', s)
        if m:
            v = int(m.group(2))
            slice_loops[m.group(1)] = v
            nm = slice_names.get(m.group(1))
            if nm:
                modes[nm] = max(modes[nm], v)
    return modes


def check(clips, modes):
    """-> lista de (clip, estado) para clips de bucle sin loop 1/2."""
    out = []
    for c in clips:
        if not is_loop_name(c):
            continue
        auto, clean = auto_loop(c)
        v = modes.get(clean)
        if v is None and auto:
            continue  # bucle automatico de Godot por nombre
        if v not in (1, 2):
            out.append((c, "sin entrada en .import" if v is None else f"loop_mode={v}"))
    return out


def run(root):
    warns, n = 0, 0
    for imp in sorted(Path(root).rglob("*.glb.import")):
        glb = imp.with_suffix("")
        if not glb.exists():
            continue
        try:
            clips = glb_clips(glb)
        except Exception as e:
            print(f"? {glb.as_posix()}: {e}")
            continue
        n += 1
        bad = check(clips, import_modes(imp.read_text(encoding="utf-8", errors="replace")))
        for c, why in bad:
            print(f"AVISO {glb.as_posix()}: clip '{c}' sin bucle ({why})")
        warns += len(bad)
    print(f"{n} glb revisados, {warns} aviso(s)")
    if n == 0:  # T-112 / L-169: 0 glb revisados no es verde
        print(f"ERROR: 0 glb revisados en {root} (raiz mal resuelta o sin .glb.import)")
        return 1
    return 1 if warns else 0


def selftest():
    assert is_loop_name("walk_limp") and is_loop_name("defeat_loop") and not is_loop_name("cine_lying") and not is_loop_name("idle_sniff_add")
    assert check(["Idle_Loop"], {}) == []
    # T-166: *_test se ignora; idle/walk/run reales siguen exigiendo bucle
    assert check(["walk_test", "eye_test", "idle_test"], {}) == []
    assert check(["idle", "walk", "run"], {}) == [(c, "sin entrada en .import") for c in ("idle", "walk", "run")]
    assert check(["walk_test_2"], {}) == [("walk_test_2", "sin entrada en .import")]
    # T-098: casos reales del importador
    for ok in ("Idle_Loop", "walk-loop", "run_CYCLE", "walk_loop2", "walk_loop _1", "walk$loop", "x$Cycle_slow"):
        assert auto_loop(ok)[0], ok
    for no in ("loop_walk", "walk_loop_slow", "walk_looped", "walk"):
        assert not auto_loop(no)[0], no
    assert auto_loop("Idle_Loop") == (True, "Idle")
    assert check(["walk_loop_slow"], {}) == [("walk_loop_slow", "sin entrada en .import")]
    assert check(["loop_walk"], {}) == []  # no casa LOOP_PATTERNS; solo prefijo, no es bucle por nombre
    assert check(["walk_loop"], {}) == []
    assert check(["walk_loop"], {"walk": 0}) == [("walk_loop", "loop_mode=0")]  # clave limpia manda
    assert check(["walk_loop"], {"walk": 1}) == []
    t = '''_subresources={
"animations": {
"cine_lying": {
"settings/loop_mode": 1,
"slice_1/name": "",
"slice_1/loop_mode": 0
},
"idle": {
"settings/loop_mode": 0,
"slice_1/name": "idle",
"slice_1/loop_mode": 1
},
"walk": {
"settings/loop_mode": 0
}
}
}'''
    m = import_modes(t)
    assert m == {"cine_lying": 1, "idle": 1, "walk": 0}, m
    assert check(["idle", "walk", "walk_limp", "cine_lying"], m) == [
        ("walk", "loop_mode=0"), ("walk_limp", "sin entrada en .import")]
    print("selftest OK")
    return 0


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        sys.exit(selftest())
    # T-112: raiz por __file__ (no depende del cwd); --root relativo se resuelve contra el cwd.
    root = sys.argv[sys.argv.index("--root") + 1] if "--root" in sys.argv else str(REPO / "game" / "assets")
    sys.exit(run(root))
