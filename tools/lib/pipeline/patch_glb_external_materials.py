"""Escribe en los .import de glb el uso de materiales externos (T-027, guia 6.3.7).

    python tools/lib/pipeline/patch_glb_external_materials.py <_report.json> <carpeta_materiales_res> [--project game]

_report.json lo genera extract_pbr_materials.gd: {"glbs": {"board/tile_open": ["pal_x", ...]}}.
Solo toca la linea `_subresources=` de cada .import; despues hay que reimportar en el editor.
"""
import argparse
import json
import os
import re


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("report")
    ap.add_argument("res_dir", help="p. ej. res://assets/materials/pbr")
    ap.add_argument("--project", default="game")
    a = ap.parse_args()
    rep = json.load(open(a.report, encoding="utf-8"))
    for glb, tokens in rep["glbs"].items():
        path = os.path.join(a.project, "assets", "models", glb + ".glb.import")
        txt = open(path, encoding="utf-8").read()
        mats = {t: {"use_external/enabled": True, "use_external/path": f"{a.res_dir}/{t}.tres"} for t in sorted(tokens)}
        value = json.dumps({"materials": mats})
        # `_subresources={}` en una linea, o `_subresources={` con el bloque en varias (animaciones del rig):
        # en el segundo caso se inserta "materials" al principio y se conserva el resto.
        def repl(m):
            if m.group(0).strip() == "_subresources={":
                return "_subresources=" + value[:-1] + ","
            return "_subresources=" + value
        new = re.sub(r"^_subresources=.*$", repl, txt, count=1, flags=re.M)
        open(path, "w", encoding="utf-8", newline="\n").write(new)
        print("patched", path, len(tokens))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
