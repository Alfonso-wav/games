#!/usr/bin/env python3
"""check_data_copies.py (T-311) - detecta copias de datos desincronizadas.

Recorre game/data/**/*.json y busca su origen en design/ por nombre de fichero.
Solo lectura: no modifica nada. Solo biblioteca estandar.

Regla de emparejamiento (origen de cada copia game/data/<sub>/<nombre>.json):
  1. Candidatos = todos los design/**/<nombre>.json (mismo nombre de fichero).
  2. Si hay varios, se quedan los que estan en una carpeta llamada <sub>
     (la subcarpeta de la copia en el juego), p. ej. design/data/orox/chips.json
     o design/narrative/minesweeper3d/ui_text.json.
  3. Si queda exactamente 1 -> es el origen. Si 0 candidatos -> SIN ORIGEN.
     Si quedan 2 o mas -> ORIGEN AMBIGUO (se listan; no se compara).
  Una copia sin subcarpeta (game/data/x.json) usa solo el paso 1.

Comparacion: byte a byte. Si difieren se listan las claves de primer nivel
distintas (y meta.version de cada lado).

Codigo de salida: 1 si hay algun fichero DISTINTO, 0 si no, 2 si falta game/data.
Uso: python tools/lib/pipeline/check_data_copies.py [--root R] [--game game/data] [--design design]
  --root R    raiz con game/data y design (por defecto la del repo).
  --quiet     solo distintos, sin origen y ambiguos + resumen (para cerrar lotes).
  --selftest  crea un temporal con 4 casos (identico, distinto, sin origen,
              ambiguo), comprueba clasificacion y rc, y lo borra. rc 0 si cuadra.
"""
import argparse
import json
import shutil
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]


def load(p):
    try:
        return json.loads(p.read_bytes().decode("utf-8-sig"))
    except Exception as e:  # noqa: BLE001
        return e


def version(d):
    if isinstance(d, dict) and isinstance(d.get("meta"), dict):
        return d["meta"].get("version", "?")
    return "?"


def diff_keys(a, b):
    if not (isinstance(a, dict) and isinstance(b, dict)):
        return None
    keys = sorted(set(a) | set(b))
    out = []
    for k in keys:
        if k not in a:
            out.append(f"{k} (solo en design)")
        elif k not in b:
            out.append(f"{k} (solo en game)")
        elif a[k] != b[k]:
            out.append(k)
    return out


def classify(game, design):
    by_name = {}
    for p in design.rglob("*.json"):
        by_name.setdefault(p.name, []).append(p)

    same, diff, noorig, amb = [], [], [], []
    for g in sorted(game.rglob("*.json")):
        rel = g.relative_to(game.parent.parent).as_posix() if game.parent.parent in g.parents else g.as_posix()
        sub = g.parent.name if g.parent != game else None
        cands = by_name.get(g.name, [])
        if len(cands) > 1 and sub:
            cands = [c for c in cands if c.parent.name == sub] or []
        if not cands:
            noorig.append(rel)
            continue
        if len(cands) > 1:
            amb.append((rel, [c.relative_to(design.parent).as_posix() for c in cands]))
            continue
        o = cands[0]
        orel = o.relative_to(design.parent).as_posix()
        if g.read_bytes() == o.read_bytes():
            same.append((rel, orel))
            continue
        dg, do = load(g), load(o)
        keys = diff_keys(do, dg)
        diff.append((rel, orel, keys, version(do), version(dg)))
    return same, diff, noorig, amb


def report(game, same, diff, noorig, amb, quiet):
    if not quiet:
        print(f"== Copias de datos: {len(same)+len(diff)+len(noorig)+len(amb)} ficheros en {game.as_posix()} ==")
        print(f"\nIDENTICOS ({len(same)})")
        for g, o in same:
            print(f"  OK   {g}  =  {o}")
        print(f"\nDISTINTOS ({len(diff)})")
    for g, o, keys, vo, vg in diff:
        print(f"  DIFF {g}  !=  {o}")
        print(f"       meta.version: design={vo}  game={vg}")
        if keys is None:
            print("       claves: no comparables (JSON no es objeto o no se pudo leer)")
        elif not keys:
            print("       claves de 1er nivel iguales: difiere formato/espacios/orden")
        else:
            print("       claves de 1er nivel que difieren: " + ", ".join(keys))
    if not quiet:
        print(f"\nSIN ORIGEN ({len(noorig)})")
    for g in noorig:
        print(f"  ???  {g}")
    if not quiet:
        print(f"\nORIGEN AMBIGUO ({len(amb)})")
    for g, cs in amb:
        print(f"  AMB  {g}: " + " | ".join(cs))
    print(("" if quiet else "\n") + f"Resumen: {len(same)} identicos, {len(diff)} distintos, {len(noorig)} sin origen, {len(amb)} ambiguos")
    return 1 if diff else 0


def selftest():
    tmp = Path(tempfile.mkdtemp(prefix="cdc_selftest_"))
    try:
        def w(rel, txt):
            f = tmp / rel
            f.parent.mkdir(parents=True, exist_ok=True)
            f.write_text(txt, encoding="utf-8", newline="\n")
        w("design/data/s/same.json", '{"a": 1}\n')
        w("game/data/s/same.json", '{"a": 1}\n')
        w("design/data/s/diff.json", '{"a": 1, "meta": {"version": 1}}\n')
        w("game/data/s/diff.json", '{"a": 2, "meta": {"version": 2}}\n')
        w("game/data/s/orphan.json", '{}\n')
        w("design/data/s/amb.json", '{"x": 1}\n')
        w("design/narrative/s/amb.json", '{"x": 2}\n')
        w("game/data/s/amb.json", '{"x": 1}\n')
        game, design = tmp / "game" / "data", tmp / "design"
        same, diff, noorig, amb = classify(game, design)
        checks = [
            ("identico", [g for g, _ in same] == ["game/data/s/same.json"]),
            ("distinto", [d[0] for d in diff] == ["game/data/s/diff.json"] and diff[0][2] == ["a", "meta"]),
            ("sin origen", noorig == ["game/data/s/orphan.json"]),
            ("ambiguo", [a[0] for a in amb] == ["game/data/s/amb.json"] and len(amb[0][1]) == 2),
        ]
        rc_diff = report(game, same, diff, noorig, amb, True)
        checks.append(("rc 1 con distintos", rc_diff == 1))
        (game / "s" / "diff.json").write_bytes((design / "data" / "s" / "diff.json").read_bytes())
        s2, d2, n2, a2 = classify(game, design)
        checks.append(("rc 0 sin distintos", report(game, s2, d2, n2, a2, True) == 0 and len(s2) == 2))
        bad = [n for n, ok in checks if not ok]
        for n, ok in checks:
            print(f"selftest {'OK  ' if ok else 'FALLA'} {n}")
        return 1 if bad else 0
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root", default=str(ROOT))
    ap.add_argument("--game")
    ap.add_argument("--design")
    ap.add_argument("--quiet", action="store_true")
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    if a.selftest:
        return selftest()
    root = Path(a.root)
    game = Path(a.game) if a.game else root / "game" / "data"
    design = Path(a.design) if a.design else root / "design"
    if not game.is_dir():
        print(f"No existe {game}")
        return 2
    return report(game, *classify(game, design), a.quiet)


if __name__ == "__main__":
    sys.exit(main())
