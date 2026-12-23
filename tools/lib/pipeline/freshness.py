#!/usr/bin/env python
"""Comprobador de frescura del arte (T-024): compara fechas fuente vs exportado.

Uso: python tools/lib/pipeline/freshness.py   (desde la raiz del repo)
Salida 1 si hay algo DESFASADO. Solo fechas y rutas; no usa Blender, GIMP ni Godot.
Tambien compara design/data/** con game/data/** por CONTENIDO (T-033, L-011/L-062):
si difiere o falta la copia, imprime DATOS DESINCRONIZADOS y sale con 1.
T-035: tambien compara design/narrative/**/ui_text.json con game/data y avisa si la
cache .godot/imported de un glb es mas vieja que el glb (CACHÉ DE GODOT VIEJA, L-068; glb y png, via dest_files).
Correspondencias especiales: freshness_map.json (junto a este script).
`stale_tolerance_s` (json, T-083h): margen en s; fuente mas nueva por menos que eso = al dia. `--selftest` prueba la logica.
"""
import fnmatch
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
MAP_FILE = Path(__file__).with_name("freshness_map.json")
SKIP_PARTS = {"_previews", "libraries", "_scripts", "_generated"}
SKIP_SUFFIX = (".blend1",)


def sources(base, ext):
    for p in sorted((ROOT / base).rglob("*" + ext)):
        rel = p.relative_to(ROOT).as_posix()
        if SKIP_PARTS & set(p.relative_to(ROOT / base).parts) or rel.endswith(SKIP_SUFFIX):
            continue
        yield rel


def default_exports(rel):
    p = Path(rel)
    parts = p.parts  # art/source/<tipo>/<cat>/.../<n>.<ext>
    sub = Path(*parts[3:-1])
    n = p.stem
    if p.suffix == ".blend":
        return [f"game/assets/models/{sub.as_posix()}/{n}.glb"]
    if p.suffix == ".wav":
        return [f"game/assets/audio/{Path(*parts[2:-1]).as_posix()}/{n}.ogg"]
    if p.suffix == ".xcf":
        if parts[3] == "textures":
            return [f"game/assets/textures/{n}_albedo.png"]
        found = []
        for root in ("ui", "sprites"):
            found += [f.relative_to(ROOT).as_posix()
                      for f in (ROOT / "game/assets" / root).rglob(n + ".png")]
        return found or [f"game/assets/{parts[3]}/{n}.png"]
    return []


def _norm(path):
    """Contenido sin diferencias de fin de linea (CRLF == LF)."""
    return path.read_bytes().replace(bytes([13, 10]), bytes([10]))


def data_sync(design_dir="design/data", game_dir="game/data"):
    """Devuelve [(rel, motivo)] de ficheros de diseno cuya copia en game/data difiere o falta."""
    bad = []
    base = ROOT / design_dir
    for p in sorted(base.rglob("*")):
        if not p.is_file() or p.name == ".gitkeep":
            continue
        rel = p.relative_to(base)
        dst = ROOT / game_dir / rel
        if not dst.is_file():
            bad.append((f"{design_dir}/{rel.as_posix()}", "falta la copia en " + game_dir))
        elif _norm(p) != _norm(dst):
            bad.append((f"{design_dir}/{rel.as_posix()}", "contenido distinto en " + game_dir))
    return bad


def narrative_sync():
    """design/narrative/**/ui_text.json vs game/data/<mismo subdir>/ui_text.json (T-035)."""
    bad = []
    base = ROOT / "design/narrative"
    for p in sorted(base.rglob("ui_text.json")):
        rel = p.relative_to(base)
        dst = ROOT / "game/data" / rel
        src = "design/narrative/" + rel.as_posix()
        if not dst.is_file():
            bad.append((src, "falta la copia en game/data"))
        elif _norm(p) != _norm(dst):
            bad.append((src, "contenido distinto en game/data"))
    return bad


def _cache_paths(text):
    """Rutas res:// de la cache de un .import: dest_files y todos los path= / path.xxx=."""
    found = []
    m = re.search(r'^dest_files=\[(.*?)\]', text, re.M)
    if m:
        found += re.findall(r'"res://(.+?)"', m.group(1))
    found += re.findall(r'^path(?:\.[A-Za-z0-9_]+)?="res://(.+?)"', text, re.M)
    return list(dict.fromkeys(found))


def import_cache_stale(exts=(".glb", ".png")):
    """Asset (glb/png) mas nuevo que su cache en game/.godot/imported, o sin cache (T-035, L-068).
    Lee cada <asset>.import y mira dest_files / path=. Hay que reimportar desde el editor."""
    bad = []
    for imp in sorted((ROOT / "game").rglob("*.import")):
        asset = imp.with_suffix("")  # quita .import
        if asset.suffix.lower() not in exts or ".godot" in imp.relative_to(ROOT / "game").parts:
            continue
        if not asset.is_file():
            continue
        text = imp.read_text(encoding="utf-8", errors="replace")
        if re.search(r'^valid=false', text, re.M) or re.search(r'^importer="keep"', text, re.M):
            continue
        rel = asset.relative_to(ROOT).as_posix()
        caches = _cache_paths(text)
        if not caches:
            continue
        t = asset.stat().st_mtime
        for c in caches:
            f = ROOT / "game" / c
            if not f.is_file():
                bad.append((rel, "sin cache en " + c))
                break
            if f.stat().st_mtime < t:
                bad.append((rel, "cache mas vieja que el asset: " + c))
                break
    return bad


def is_ignored(rel, ignore):
    """Ignorado por ruta exacta o por patron glob (p. ej. art/source/**/*_wip.xcf)."""
    if rel in ignore:
        return True
    return any(any(ch in k for ch in "*?[") and fnmatch.fnmatchcase(rel, k) for k in ignore)


def stale_outputs(src_mtime, outs_mtimes, tol=0):
    """Salidas (nombre, mtime) mas viejas que la fuente por MAS de tol segundos (T-083h)."""
    return [o for o, m in outs_mtimes if m < src_mtime - tol]


def selftest():
    assert stale_outputs(100, [("a", 90)], 0) == ["a"]
    assert stale_outputs(100, [("a", 90)], 120) == []
    assert stale_outputs(300, [("a", 90), ("b", 290)], 120) == ["a"]
    assert stale_outputs(100, [("a", 100)], 0) == []
    print("selftest OK")
    return 0


def main():
    cfg = json.loads(MAP_FILE.read_text(encoding="utf-8")) if MAP_FILE.exists() else {}
    mapping, ignore = cfg.get("map", {}), cfg.get("ignore", {})
    tol = float(cfg.get("stale_tolerance_s", 0))
    rows = []  # (estado, fuente, detalle)
    srcs = list(sources("art/source/3d", ".blend")) + list(sources("art/source/2d", ".xcf")) \
        + list(sources("audio/source", ".wav"))
    for rel in srcs:
        if is_ignored(rel, ignore):
            continue
        outs = mapping.get(rel) or default_exports(rel)
        missing = [o for o in outs if not (ROOT / o).exists()]
        if not outs or missing:
            rows.append(("sin exportar", rel, ", ".join(missing or ["(sin destino)"])))
            continue
        t = (ROOT / rel).stat().st_mtime
        old = stale_outputs(t, [(o, (ROOT / o).stat().st_mtime) for o in outs], tol)
        if old:
            rows.append(("DESFASADO (fuente más nueva)", rel, ", ".join(old)))
        else:
            rows.append(("al día", rel, ""))
    order = ["DESFASADO (fuente más nueva)", "sin exportar", "al día"]
    stale = 0
    for st in order:
        sel = [r for r in rows if r[0] == st]
        if st == "DESFASADO (fuente más nueva)":
            stale = len(sel)
        print(f"== {st}: {len(sel)}")
        if st == "al día":
            continue  # solo el recuento, para ser breve
        for _, rel, det in sel:
            print(f"   {rel}  ->  {det}")
    desync = data_sync() + narrative_sync()
    if desync:
        print(f"== DATOS DESINCRONIZADOS: {len(desync)}")
        for rel, why in desync:
            print(f"   {rel}  ->  {why}")
    else:
        print("== datos de diseño sincronizados")
    cache = import_cache_stale()
    if cache:
        print(f"== CACHÉ DE GODOT VIEJA: reimportar desde el editor ({len(cache)})")
        for rel, why in cache:
            print(f"   {rel}  ->  {why}")
    else:
        print("== caché de importación al día")
    return 1 if (stale or desync or cache) else 0


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    sys.exit(selftest() if "--selftest" in sys.argv else main())
