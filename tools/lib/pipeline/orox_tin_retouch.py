"""Retoque del albedo de la hojalata de un modulo de Orox (T-298): menos oxido, sin tono azulado.

    python tools/lib/pipeline/orox_tin_retouch.py pawn_hook [--project game] [--keep 0.55] [--blur 5]

Parte SIEMPRE del PNG original del glb (reentrante: se puede repetir sin acumular retoques; L-263 mide la media tras guardar).
1) Mascara de oxido m = (R-B) normalizado. Se desenfoca (--blur px) para quitar el rayado vertical y se recorta a los
   nucleos (--keep = fraccion de cobertura que se conserva); fuera de los nucleos el pixel pasa a hojalata gris calida.
2) Tono azul: B se limita a 0,95 x media(R,G) en lo que no es oxido (hojalata sucia, no acero azul).
Escribe game/assets/textures/orox_modules/<id>_albedo.png (mantiene el .import). Solo Pillow.
"""
import argparse, io, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from PIL import Image, ImageChops, ImageFilter, ImageStat

def tin_albedo(src_png, keep=0.55, blur=5.0):
    im = Image.open(io.BytesIO(src_png)).convert("RGB")
    r, g, b = im.split()
    # mascara de oxido: R-B de 13 a 64 -> 0..255
    m = ImageChops.subtract(r, b).point(lambda v: max(0, min(255, int((v - 13) * 255 / 51))))
    mb = m.filter(ImageFilter.GaussianBlur(blur))
    # recorte a nucleos: umbral que sube al bajar --keep, y cobertura final escalada por --keep
    thr = int(255 * (1 - keep) * 0.6)
    mn = mb.point(lambda v: max(0, min(255, int((v - thr) * 255 / max(1, 255 - thr) * min(1.0, keep + 0.25) * 0.8))))
    lum = im.convert("L")
    gray = Image.merge("RGB", (lum.point(lambda v: min(255, int(v * 1.32))),
                               lum.point(lambda v: min(255, int(v * 1.26))),
                               lum.point(lambda v: min(255, int(v * 1.14)))))
    cap = ImageChops.add(r, g, scale=2).point(lambda v: int(v * 0.86))
    fixed = Image.merge("RGB", (r.point(lambda v: min(255, int(v * 1.06))), ImageChops.darker(g, r.point(lambda v: min(255, int(v * 0.97)))), ImageChops.darker(b, cap)))
    tinpix = Image.composite(gray, fixed, m)
    return Image.composite(im, tinpix, mn)

if __name__ == "__main__":
    import import_orox_module as io_mod
    ap = argparse.ArgumentParser(); ap.add_argument("id"); ap.add_argument("--project", default="game")
    ap.add_argument("--keep", type=float, default=0.25); ap.add_argument("--blur", type=float, default=5.0)
    a = ap.parse_args()
    glb = f"{a.project}/assets/models/characters/orox_modules/{a.id}.glb"
    d, j, b0 = io_mod.read_glb(glb)
    png = None
    for im in j["images"]:
        if im.get("name", "").endswith("_albedo"):
            bv = j["bufferViews"][im["bufferView"]]; o = b0 + bv.get("byteOffset", 0); png = d[o:o + bv["byteLength"]]
    src = Image.open(io.BytesIO(png)).convert('RGB')
    out = tin_albedo(png, a.keep, a.blur)
    p = f"{a.project}/assets/textures/orox_modules/{a.id}_albedo.png"
    out.save(p)
    f = lambda x: [round(v, 1) for v in ImageStat.Stat(x).mean]
    print(f"antes RGB={f(src)}  despues (PNG guardado)={f(Image.open(p).convert('RGB'))}")
    print("OK")
