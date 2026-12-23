"""Hoja de contacto (T-163, D-021.3): N vistas en una sola imagen en rejilla + JSON con L* por panel.
Solo Pillow. Reutiliza `lab` de colorprobe.py y `godot_shoot.py` (subproceso) para las vistas de juego.

    python tools/lib/pipeline/contact_sheet.py <salida> "rotulo=a.png" "otro=b.png" \
        ["escenas=@escenario.gd"] [--cols 2] [--panel-w 640] [--res 1280x720]

Vistas:
  rotulo=ruta.png     PNG ya existente (no necesita Godot).
  rotulo=@esc.gd      ejecuta godot_shoot.py con ese escenario (ventana real, NO el editor; necesita Godot
                      instalado) y añade un panel por cada PNG que produzca (rotulo/nombre). Cerrar la
                      intro en el escenario antes de capturar (L-192).
Salida: <salida>.png (si <salida> no acaba en .png se añade) y <salida>.json:
  {"panels":[{"label","source","width","height","L_median","L_p10","L_p90"}], "grid":{...}}
L* = CIELAB del pixel (sRGB D65, igual que colorprobe.lab) sobre la imagen ORIGINAL a resolucion completa.
Percentiles por rango ordinal (valor en el indice floor(p*(n-1))). Codigo 0 ok, 1 error."""
import argparse
import json
import math
import os
import subprocess
import sys
import tempfile

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from colorprobe import lab  # noqa: E402

_L_CACHE = {}


def l_star(rgb):
    if rgb not in _L_CACHE:
        _L_CACHE[rgb] = lab(rgb)[0]
    return _L_CACHE[rgb]


def l_stats(im):
    """(mediana, p10, p90) de L* sobre todos los pixeles, via colores unicos con su cuenta."""
    im = im.convert("RGB")
    n = im.width * im.height
    colors = im.getcolors(maxcolors=n) or []
    pairs = sorted((l_star(rgb), c) for c, rgb in colors)

    def pct(p):
        target, acc = int(math.floor(p * (n - 1))), 0
        for v, c in pairs:
            acc += c
            if acc > target:
                return v
        return pairs[-1][0]
    return pct(0.5), pct(0.1), pct(0.9)


def shoot(scenario, res):
    out = tempfile.mkdtemp(prefix="contact_shots_")
    extra = ["--import"] if os.environ.get("CONTACT_SHEET_IMPORT") else []  # cache .godot vieja: reimporta la copia (T-478)
    r = subprocess.run([sys.executable, os.path.join(HERE, "godot_shoot.py"), scenario, out, "--res", res] + extra,
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    pngs = sorted(f for f in os.listdir(out) if f.lower().endswith(".png"))
    if r.returncode != 0 or not pngs:
        sys.exit(f"godot_shoot fallo (rc={r.returncode}) o sin PNG: {r.stdout[-500:]} {r.stderr[-500:]}")
    return [(os.path.splitext(f)[0], os.path.join(out, f)) for f in pngs]


def build(out, views, cols=2, panel_w=640, res="1280x720", bar=22, write_json=True):
    items = []  # (label, path)
    for v in views:
        if "=" not in v:
            sys.exit(f"vista sin 'rotulo=': {v}")
        label, src = v.split("=", 1)
        if src.startswith("@"):
            items += [(f"{label}/{n}", p) for n, p in shoot(os.path.abspath(src[1:]), res)]
        else:
            if not os.path.isfile(src):
                sys.exit(f"no existe: {src}")
            items.append((label, src))
    if not items:
        sys.exit("sin vistas")
    ims = [Image.open(p).convert("RGB") for _, p in items]
    ph = round(panel_w * ims[0].height / ims[0].width)
    cols = max(1, min(cols, len(items)))
    rows = -(-len(items) // cols)
    sheet = Image.new("RGB", (cols * panel_w, rows * (ph + bar)), (28, 28, 30))
    d = ImageDraw.Draw(sheet)
    panels = []
    for i, ((label, path), im) in enumerate(zip(items, ims)):
        med, p10, p90 = l_stats(im)
        x, y = (i % cols) * panel_w, (i // cols) * (ph + bar)
        sheet.paste(im.resize((panel_w, ph), Image.LANCZOS), (x, y + bar))
        d.text((x + 8, y + 5), f"{label}   L* {med:.1f} [{p10:.1f}-{p90:.1f}]", fill=(240, 240, 240))
        panels.append({"label": label, "source": path.replace("\\", "/"), "width": im.width, "height": im.height,
                       "L_median": round(med, 2), "L_p10": round(p10, 2), "L_p90": round(p90, 2)})
    base = out[:-4] if out.lower().endswith(".png") else out
    sheet.save(base + ".png")
    with open(base + ".json", "w", encoding="utf-8", newline="\n") as f:
        json.dump({"sheet": base.replace("\\", "/") + ".png", "grid": {"cols": cols, "rows": rows, "panel_w": panel_w,
                   "panel_h": ph}, "panels": panels}, f, indent=2, ensure_ascii=False)
        f.write("\n")
    return base, panels


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("out")
    ap.add_argument("views", nargs="+")
    ap.add_argument("--cols", type=int, default=2)
    ap.add_argument("--panel-w", type=int, default=640)
    ap.add_argument("--res", default="1280x720")
    a = ap.parse_args()
    base, panels = build(a.out, a.views, a.cols, a.panel_w, a.res)
    print(base + ".png", base + ".json")
    for p in panels:
        print(f"{p['label']}: L* med {p['L_median']} p10 {p['L_p10']} p90 {p['L_p90']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
