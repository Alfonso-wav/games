"""T-243 Orox v3 cloth: re-tone albedo and roughness to the T-231 brief, keep the normal map bit-identical.

Run with the Blender Python (numpy only lives there, L-239):
    "C:/Program Files/Blender Foundation/Blender 5.3/5.3/python/bin/python.exe" -I _gen_orox_cloth_v3b.py [--albedo 28] [--rough 0.90]
Regenerate at the CEO's D-030 value 32:
    ... -I _gen_orox_cloth_v3b.py --albedo 32

Source of truth: the T-216 maps backed up in art/source/2d/textures/_orig/ (made once, never overwritten).
Every run reads _orig, so it can repeat without drift (reentry). Structure (weave, wear, fine noise) is kept;
only the tone changes:
  albedo: desaturate to --sat (brief <= 12 %), then exposure scale in linear light so the sRGB luma median (0.2126 R + 0.7152 G + 0.0722 B on sRGB values)
          equals --albedo; hue ratios kept. If p95 > --albedo-p95-max, the spread is compressed around the median.
  rough:  affine remap around the median (gain computed so p5 >= --rough-p5-min and p95 <= --rough-p95-max).
  normal: copied byte for byte from _orig.
Output: game/assets/textures/orox_v3_cloth_{albedo,rough,normal}.png, stats.json next to this script
(orox_v3_cloth_v3b_stats.json), plus sha256 and a reentry check (two builds in memory must hash the same).
"""
import argparse, hashlib, json, os, shutil, struct, sys, zlib
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
TEX = os.path.normpath(os.path.join(HERE, "..", "..", "..", "..", "game", "assets", "textures"))
ORIG = os.path.join(HERE, "_orig")
NAMES = ("albedo", "normal", "rough")


def fn(kind):
    return "orox_v3_cloth_%s.png" % kind


# ---------- minimal PNG io (8-bit gray / RGB, no interlace) ----------
def read_png(path):
    d = open(path, "rb").read()
    assert d[:8] == b"\x89PNG\r\n\x1a\n"
    pos, idat, w = 8, b"", None
    while pos < len(d):
        n, t = struct.unpack(">I4s", d[pos:pos + 8])
        c = d[pos + 8:pos + 8 + n]
        if t == b"IHDR":
            w, h, bd, ct, _, _, il = struct.unpack(">IIBBBBB", c)
            assert bd == 8 and ct in (0, 2) and il == 0, (bd, ct, il)
        elif t == b"IDAT":
            idat += c
        pos += 12 + n
    ch = 1 if ct == 0 else 3
    raw = zlib.decompress(idat)
    stride = w * ch
    out = np.zeros((h, stride), np.uint8)
    prev = np.zeros(stride, np.int32)
    p = 0
    for y in range(h):
        f = raw[p]
        line = np.frombuffer(raw, np.uint8, stride, p + 1).astype(np.int32)
        p += 1 + stride
        if f == 0:
            cur = line
        elif f == 1:
            cur = line.copy()
            for i in range(ch, stride):
                cur[i] = (cur[i] + cur[i - ch]) & 255
        elif f == 2:
            cur = (line + prev) & 255
        elif f == 3:
            cur = line.copy()
            for i in range(stride):
                a = cur[i - ch] if i >= ch else 0
                cur[i] = (cur[i] + ((a + prev[i]) >> 1)) & 255
        elif f == 4:
            cur = line.copy()
            for i in range(stride):
                a = cur[i - ch] if i >= ch else 0
                b = prev[i]
                c = prev[i - ch] if i >= ch else 0
                pa, pb, pc = abs(b - c), abs(a - c), abs(a + b - 2 * c)
                pr = a if (pa <= pb and pa <= pc) else (b if pb <= pc else c)
                cur[i] = (cur[i] + pr) & 255
        else:
            raise ValueError(f)
        out[y] = cur
        prev = cur
    return out.reshape(h, w) if ch == 1 else out.reshape(h, w, 3)


def png_bytes(arr):
    arr = np.ascontiguousarray(arr)
    h, w = arr.shape[:2]
    ct = 0 if arr.ndim == 2 else 2
    raw = b"".join(b"\x00" + arr[i].tobytes() for i in range(h))

    def chunk(t, dat):
        c = struct.pack(">I", len(dat)) + t + dat
        return c + struct.pack(">I", zlib.crc32(t + dat) & 0xFFFFFFFF)

    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, ct, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))


# ---------- color ----------
def srgb2lin(c):
    c = np.asarray(c, np.float64)
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def lin2srgb(c):
    c = np.clip(np.asarray(c, np.float64), 0.0, 1.0)
    return np.where(c <= 0.0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - 0.055)


W = np.array([0.2126, 0.7152, 0.0722])


def luma255(rgb8):
    return (rgb8.astype(np.float64) @ W)


def pct(a):
    p = np.percentile(a, [5, 50, 95])
    return [round(float(x), 4) for x in p]


def sat_med(rgb):
    rgb = rgb.astype(np.float64)
    return float(np.median((rgb.max(-1) - rgb.min(-1)) / np.maximum(rgb.max(-1), 1.0)))


def build_albedo(src, target, p95_max, sat_target):
    src = src.astype(np.float64)
    s0 = sat_med(src)
    sg = min(1.0, sat_target / s0) if s0 > 0 else 1.0     # pull channels toward luma (brief: saturation <= 12 %, 4-8 % wanted)
    lum0 = (src @ W)[..., None]
    src = np.clip(lum0 + (src - lum0) * sg, 0, 255)
    lin = srgb2lin(src / 255.0)
    lo, hi = 0.05, 2.0
    for _ in range(60):                                   # bisection on the float luma median (8-bit atoms stall it)
        k = 0.5 * (lo + hi)
        out = lin2srgb(lin * k) * 255.0
        if np.median(out @ W) > target:
            hi = k
        else:
            lo = k
    sc = lin2srgb(lin * k) * 255.0
    g = 1.0
    l = sc @ W
    med, p95 = np.median(l), np.percentile(l, 95)
    if p95 > p95_max:                                     # compress spread around the median, keep the median
        g = (p95_max - med) / (p95 - med)
        sc = sc + (1 - g) * (med - l)[..., None]          # per-pixel shift along luma, hue ratios ~ kept
    return np.clip(np.round(sc), 0, 255).astype(np.uint8), dict(exposure_k=round(float(k), 5), spread_gain=round(float(g), 5), desat_gain=round(sg, 5), src_sat_median=round(s0, 4))


def build_rough(src, p50_t, p5_min, p95_max):
    r = src.astype(np.float64) / 255.0
    p5, p50, p95 = np.percentile(r, [5, 50, 95])
    gain = min((p50_t - p5_min) / (p50 - p5), (p95_max - p50_t) / (p95 - p50))
    out = p50_t + (r - p50) * gain
    out8 = np.clip(np.round(out * 255.0), np.ceil(p5_min * 255.0), np.floor(0.95 * 255.0)).astype(np.uint8)
    return out8, dict(gain=round(float(gain), 4), src_p5_p50_p95=[round(float(x), 4) for x in (p5, p50, p95)])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--albedo", type=float, default=28.0, help="target sRGB luma median (28 default; D-030 may pick 32)")
    ap.add_argument("--albedo-p95-max", type=float, default=None, help="default: albedo + 6")
    ap.add_argument("--sat", type=float, default=0.08, help="target median saturation (max-min)/max; brief <= 0.12")
    ap.add_argument("--rough", type=float, default=0.90)
    ap.add_argument("--rough-p5-min", type=float, default=0.855)
    ap.add_argument("--rough-p95-max", type=float, default=0.945)
    ap.add_argument("--out", default=TEX)
    ap.add_argument("--stats", default=os.path.join(HERE, "orox_v3_cloth_v3b_stats.json"))
    a = ap.parse_args()
    p95_max = a.albedo_p95_max if a.albedo_p95_max is not None else a.albedo + 6.0

    if not os.path.isdir(ORIG):
        os.makedirs(ORIG)
        for k in NAMES:
            shutil.copy2(os.path.join(TEX, fn(k)), os.path.join(ORIG, fn(k)))
    src = {k: read_png(os.path.join(ORIG, fn(k))) for k in NAMES}

    runs = []
    for _ in range(2):                                    # reentry check
        alb, ai = build_albedo(src["albedo"], a.albedo, p95_max, a.sat)
        rgh, ri = build_rough(src["rough"], a.rough, a.rough_p5_min, a.rough_p95_max)
        files = {fn("albedo"): png_bytes(alb), fn("rough"): png_bytes(rgh),
                 fn("normal"): open(os.path.join(ORIG, fn("normal")), "rb").read()}
        runs.append(({k: hashlib.sha256(v).hexdigest() for k, v in files.items()}, files, alb, rgh, ai, ri))
    same = runs[0][0] == runs[1][0]
    _, files, alb, rgh, ai, ri = runs[0]

    for name, data in files.items():
        with open(os.path.join(a.out, name), "wb") as f:
            f.write(data)

    o_alb, o_rgh = src["albedo"], src["rough"]
    # re-read what was written, so the numbers are the ones in the file
    chk_alb = read_png(os.path.join(a.out, fn("albedo")))
    chk_rgh = read_png(os.path.join(a.out, fn("rough")))
    chk_nrm = read_png(os.path.join(a.out, fn("normal")))
    st = {
        "task": "T-243", "author": "Paco (artista-3d)",
        "params": {"albedo_p50_target": a.albedo, "albedo_p95_max": p95_max, "sat_target": a.sat, "rough_p50_target": a.rough,
                   "rough_p5_min": a.rough_p5_min, "rough_p95_max": a.rough_p95_max},
        "albedo_sRGB_luma_p5_p50_p95": pct(luma255(chk_alb)),
        "albedo_sRGB_R_p5_p50_p95": pct(chk_alb[..., 0]),
        "albedo_sRGB_G_p5_p50_p95": pct(chk_alb[..., 1]),
        "albedo_sRGB_B_p5_p50_p95": pct(chk_alb[..., 2]),
        "albedo_sRGB_mean_RGB": [round(float(chk_alb[..., i].mean()), 3) for i in range(3)],
        "albedo_sRGB_max": int(chk_alb.max()),
        "albedo_saturation_p50_pct": round(float(np.median((chk_alb.max(-1).astype(float) - chk_alb.min(-1)) / np.maximum(chk_alb.max(-1), 1)) * 100), 2),
        "rough_p5_p50_p95": pct(chk_rgh.astype(np.float64) / 255.0),
        "rough_min_max": [round(float(chk_rgh.min()) / 255, 4), round(float(chk_rgh.max()) / 255, 4)],
        "orig_albedo_sRGB_luma_p5_p50_p95": pct(luma255(o_alb)),
        "orig_albedo_sRGB_R_p5_p50_p95": pct(o_alb[..., 0]),
        "orig_rough_p5_p50_p95": pct(o_rgh.astype(np.float64) / 255.0),
        "albedo_build": ai, "rough_build": ri,
        "normal_identical_to_orig": bool(np.array_equal(chk_nrm, src["normal"])),
        "sha256": runs[0][0],
        "reentry_identical_in_memory": same,
        "size_px": list(chk_alb.shape[:2]),
    }
    with open(a.stats, "w", encoding="utf-8", newline="\n") as f:
        json.dump(st, f, indent=2, sort_keys=True)
        f.write("\n")
    print(json.dumps(st, indent=2, sort_keys=True))
    if not same or not st["normal_identical_to_orig"]:
        sys.exit(1)


if __name__ == "__main__":
    main()
