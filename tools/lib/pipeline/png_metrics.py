#!/usr/bin/env python3
"""png_metrics.py (T-481) - metricas de solo lectura de un PNG.

Uso:
  python tools/lib/pipeline/png_metrics.py <png> [--rect x,y,w,h] [--gray-range a,b]
         [--above N] [--below N] [--compare <png2>] [--json]

Imprime tamano/modo/canales, alfa (fraccion alfa=0 y >0), luminancia 0-255
(min/max/media/p5/p95 sobre pixeles con alfa>0) y fraccion de pixeles con
luminancia en [a,b] / > N / < N (sobre pixeles con alfa>0). Todo dentro de
--rect si se da. --compare: IoU de la silueta alfa>0 entre ambos PNG (mismo
rect). Luminancia = Rec.709 sobre valores codificados (sin linealizar); 16 bit
se escala a 0-255. Usa numpy si esta; si no, solo Pillow. No escribe ficheros.
"""
import argparse
import json
import sys

from PIL import Image

try:
    import numpy as np
except ImportError:
    np = None

CHANNELS = {"1": 1, "L": 1, "P": 1, "LA": 2, "RGB": 3, "RGBA": 4, "I;16": 1, "I": 1, "F": 1, "CMYK": 4}


def flat(ch):
    """Valores de un canal 'L' como lista (sin getdata, obsoleto en Pillow 14)."""
    if hasattr(ch, "get_flattened_data"):
        return list(ch.get_flattened_data())
    return list(ch.getdata())


def load(path, rect):
    im = Image.open(path)
    im.load()
    info = {"file": path, "width": im.width, "height": im.height, "mode": im.mode,
            "channels": CHANNELS.get(im.mode, len(im.getbands()))}
    if rect:
        x, y, w, h = rect
        im = im.crop((x, y, x + w, y + h))
        info["rect"] = [x, y, w, h]
    mode = im.mode
    if mode in ("I;16", "I"):
        im = im.point(lambda v: v / 257.0) if mode == "I;16" else im
        im = im.convert("L")
        mode = "L"
    elif mode in ("P", "1"):
        im = im.convert("RGBA" if (mode == "P" and "transparency" in im.info) else "L")
        mode = im.mode
    elif mode in ("LA", "RGB", "RGBA", "L"):
        pass
    else:
        im = im.convert("RGBA")
        mode = "RGBA"
    if mode in ("LA", "RGBA"):
        a = flat(im.getchannel("A"))
    else:
        a = None
    if mode in ("L", "LA"):
        lum = flat(im.getchannel(0))
    else:
        r, g, b = (flat(im.getchannel(i)) for i in range(3))
        lum = [0.2126 * x + 0.7152 * y + 0.0722 * z for x, y, z in zip(r, g, b)]
    if np is not None:
        lum = np.asarray(lum, dtype=np.float64)
        a = None if a is None else np.asarray(a)
    return info, lum, a


def pct(sorted_vals, p):
    n = len(sorted_vals)
    k = (n - 1) * p / 100.0
    lo = int(k)
    hi = min(lo + 1, n - 1)
    return sorted_vals[lo] + (sorted_vals[hi] - sorted_vals[lo]) * (k - lo)


def stats(lum, a, args):
    n = len(lum)
    out = {"pixels": n}
    if a is not None:
        if np is not None:
            z = int((a == 0).sum())
            mask = a > 0
            vis = lum[mask]
        else:
            z = sum(1 for v in a if v == 0)
            vis = [l for l, v in zip(lum, a) if v > 0]
        out["alpha_zero_frac"] = z / n
        out["alpha_gt0_frac"] = (n - z) / n
    else:
        vis = lum
        out["alpha_zero_frac"] = None
        out["alpha_gt0_frac"] = None
    m = len(vis)
    out["visible_pixels"] = m
    if m == 0:
        return out
    if np is not None:
        out["lum"] = {"min": float(vis.min()), "max": float(vis.max()), "mean": float(vis.mean()),
                      "p5": float(np.percentile(vis, 5)), "p95": float(np.percentile(vis, 95))}
        cnt = lambda f: float(f(vis).sum()) / m
        rng = lambda lo, hi: cnt(lambda v: (v >= lo) & (v <= hi))
        gt = lambda t: cnt(lambda v: v > t)
        lt = lambda t: cnt(lambda v: v < t)
    else:
        s = sorted(vis)
        out["lum"] = {"min": s[0], "max": s[-1], "mean": sum(s) / m, "p5": pct(s, 5), "p95": pct(s, 95)}
        rng = lambda lo, hi: sum(1 for v in s if lo <= v <= hi) / m
        gt = lambda t: sum(1 for v in s if v > t) / m
        lt = lambda t: sum(1 for v in s if v < t) / m
    if args.gray_range:
        lo, hi = args.gray_range
        out["frac_in_range"] = {"range": [lo, hi], "frac": rng(lo, hi)}
    if args.above is not None:
        out["frac_above"] = {"threshold": args.above, "frac": gt(args.above)}
    if args.below is not None:
        out["frac_below"] = {"threshold": args.below, "frac": lt(args.below)}
    return out


def silhouette(a, lum):
    if a is None:
        return [True] * len(lum) if np is None else np.ones(len(lum), dtype=bool)
    return (a > 0) if np is not None else [v > 0 for v in a]


def iou(sa, sb):
    if len(sa) != len(sb):
        return None
    if np is not None:
        u = int((sa | sb).sum())
        return float((sa & sb).sum()) / u if u else 1.0
    u = sum(1 for x, y in zip(sa, sb) if x or y)
    i = sum(1 for x, y in zip(sa, sb) if x and y)
    return i / u if u else 1.0


def pair(s):
    def f(txt, n):
        p = [float(t) for t in txt.split(",")]
        if len(p) != n:
            raise argparse.ArgumentTypeError("se esperan %d valores separados por comas" % n)
        return p
    return f


def main():
    ap = argparse.ArgumentParser(description="Metricas de un PNG (solo lectura).")
    ap.add_argument("png")
    ap.add_argument("--rect", type=lambda t: [int(v) for v in t.split(",")])
    ap.add_argument("--gray-range", type=lambda t: [float(v) for v in t.split(",")])
    ap.add_argument("--above", type=float)
    ap.add_argument("--below", type=float)
    ap.add_argument("--compare")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    if args.rect and len(args.rect) != 4:
        ap.error("--rect x,y,w,h")
    if args.gray_range and len(args.gray_range) != 2:
        ap.error("--gray-range a,b")

    info, lum, a = load(args.png, args.rect)
    res = dict(info)
    res.update(stats(lum, a, args))
    if args.compare:
        info2, lum2, a2 = load(args.compare, args.rect)
        v = iou(silhouette(a, lum), silhouette(a2, lum2))
        res["compare"] = {"file": args.compare, "size": [info2["width"], info2["height"]],
                          "alpha_iou": v,
                          "note": None if v is not None else "tamanos distintos"}
    if args.json:
        print(json.dumps(res, indent=2))
        return 0
    print("%s: %dx%d modo %s, %d canal(es)%s" % (
        info["file"], info["width"], info["height"], info["mode"], info["channels"],
        " rect=%s" % info["rect"] if "rect" in info else ""))
    if res["alpha_zero_frac"] is None:
        print("alfa: sin canal alfa")
    else:
        print("alfa: =0 %.4f  >0 %.4f" % (res["alpha_zero_frac"], res["alpha_gt0_frac"]))
    if "lum" in res:
        l = res["lum"]
        print("lum (alfa>0, %d px): min %.1f max %.1f media %.2f p5 %.1f p95 %.1f" % (
            res["visible_pixels"], l["min"], l["max"], l["mean"], l["p5"], l["p95"]))
        for k, lbl in (("frac_in_range", "en rango"), ("frac_above", ">"), ("frac_below", "<")):
            if k in res:
                d = res[k]
                print("frac %s %s: %.4f" % (lbl, d.get("range", d.get("threshold")), d["frac"]))
    else:
        print("sin pixeles con alfa>0")
    if "compare" in res:
        c = res["compare"]
        print("compare %s: IoU alfa %s" % (c["file"], "%.4f" % c["alpha_iou"] if c["alpha_iou"] is not None else c["note"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
