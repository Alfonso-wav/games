"""T-629.16 repack de los tres glb del tunel: texturas 512 JPEG re-tonadas + factores de material.
No toca geometria, nodos ni pivotes (solo images/textures/materials y el BIN de imagenes).
Uso: python -I repack.py <dir_origen_glb> <dir_destino_glb> <dir_texturas_out>
"""
import io
import json
import struct
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageFile
ImageFile.MAXBLOCK = 1 << 24

N = 512


def s2l(c):
    c = np.asarray(c, dtype=np.float32)
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def l2s(c):
    c = np.clip(c, 0, 1)
    return np.where(c <= 0.0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - 0.055)


def fft_noise(n, beta, seed, aniso=(1.0, 1.0)):
    """Ruido teselable de media 0 y desviacion 1; beta alto = mas suave."""
    rng = np.random.default_rng(seed)
    f = np.fft.fft2(rng.standard_normal((n, n)))
    fy = np.fft.fftfreq(n)[:, None] * aniso[0]
    fx = np.fft.fftfreq(n)[None, :] * aniso[1]
    r = np.sqrt(fx * fx + fy * fy)
    r[0, 0] = 1.0
    f = f / (r ** (beta / 2))
    f[0, 0] = 0
    v = np.real(np.fft.ifft2(f))
    return ((v - v.mean()) / v.std()).astype(np.float32)


def sstep(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def load_rgb(p, n=N):
    im = Image.open(p).convert("RGB")
    if im.size != (n, n):
        im = im.resize((n, n), Image.LANCZOS)
    return np.asarray(im, dtype=np.float32) / 255.0


def jpg(arr, q, sub=0):
    b = io.BytesIO()
    Image.fromarray((np.clip(arr, 0, 1) * 255 + 0.5).astype(np.uint8)).save(b, "JPEG", quality=q, subsampling=sub, optimize=True)
    return b.getvalue()


def normal_from_height(h, k):
    gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * 0.5 * k
    gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * 0.5 * k
    return gx, gy


def pack_normal(nx, ny):
    nz = np.sqrt(np.clip(1 - nx * nx - ny * ny, 0.0, 1))
    l = np.sqrt(nx * nx + ny * ny + nz * nz)
    return np.stack([nx / l * 0.5 + 0.5, ny / l * 0.5 + 0.5, nz / l * 0.5 + 0.5], -1)


def wood_albedo(src, mult, seed):
    lin = s2l(load_rgb(src))
    lin = lin * np.array(mult, dtype=np.float32)
    # variacion de tono entre tablas/vetas: baja frecuencia anisotropa a lo largo de la veta
    lf = fft_noise(N, 2.2, seed, aniso=(1.0, 0.18))
    lin = lin * (1 + 0.17 * lf)[..., None]
    # un poco de mugre y desgaste: manchas oscuras raras
    dirt = sstep(0.8, 1.8, fft_noise(N, 2.6, seed + 7))
    lin = lin * (1 - 0.35 * dirt)[..., None]
    return l2s(lin)


def split_albedo(src, seed):
    """Madera de fractura: mas apagada y seca; fibra clara solo en el pico de luma (borde)."""
    rgb = load_rgb(src)
    lin = s2l(rgb)
    luma = (lin * np.array([0.2126, 0.7152, 0.0722], dtype=np.float32)).sum(-1, keepdims=True)
    # base gris pardo seco
    base = np.array([0.105, 0.080, 0.052], dtype=np.float32)
    detail = luma / max(float(luma.mean()), 1e-4)  # estructura de fibra original
    lin2 = base * (detail ** 1.5)
    fibre = sstep(1.5, 2.8, detail)  # solo las astillas mas claras conservan fibra clara
    lin2 = lin2 + fibre * np.array([0.10, 0.075, 0.045], dtype=np.float32)
    streak = fft_noise(N, 2.4, seed, aniso=(0.25, 1.0))
    dirt = sstep(-0.3, 1.2, streak)
    lin2 = lin2 * (1 - 0.55 * dirt)[..., None] * np.array([1.0, 0.97, 0.9])
    return l2s(lin2)


def soil_set(src_alb, src_n, src_r, seed):
    alb = s2l(load_rgb(src_alb))
    clump = fft_noise(N, 2.8, seed)
    mid = fft_noise(N, 1.8, seed + 1)
    fine = fft_noise(N, 0.6, seed + 2)
    dry = sstep(0.3, 1.4, clump + 0.35 * mid)
    wet = sstep(0.2, 1.3, -clump - 0.3 * mid)
    lin = alb * (1 + 0.25 * mid)[..., None]
    lin = lin * (1 - 0.45 * wet)[..., None]
    lin = lin * (1 + 0.5 * fine * 0.5)[..., None]
    lin = lin + dry[..., None] * np.array([0.050, 0.034, 0.021], dtype=np.float32)
    albedo = l2s(lin)
    # rugosidad: humedo brilla (0.5), seco mate (0.95); grano fino
    r = 0.72 + 0.28 * dry - 0.24 * wet + 0.04 * fine
    r = np.clip(r, 0.4, 1.0)
    rough = np.stack([np.zeros_like(r), r, np.zeros_like(r)], -1)
    # normal: la original reforzada + grano y terrones nuevos
    n0 = load_rgb(src_n) * 2 - 1
    h = 0.5 * fine + 0.9 * clump + 0.5 * mid
    gx, gy = normal_from_height(h, 0.9)
    nx = n0[..., 0] * 1.5 - gx
    ny = n0[..., 1] * 1.5 - gy
    return albedo, pack_normal(nx, ny), rough


def brass_set(n=256, seed=40):
    big = fft_noise(n, 2.4, seed)
    mid = fft_noise(n, 1.4, seed + 1)
    fine = fft_noise(n, 0.5, seed + 2)
    rust = sstep(0.9, 1.7, fft_noise(n, 2.0, seed + 3) + 0.25 * mid)
    grime = sstep(-0.2, 1.2, fft_noise(n, 2.6, seed + 4, aniso=(1.0, 0.4)))
    base = np.array([0.64, 0.49, 0.25], dtype=np.float32)  # latón viejo, calido
    col = base * (1 + 0.14 * big[..., None] + 0.05 * fine[..., None])
    col = col * (1 - 0.6 * grime)[..., None] * 1.0
    col = col * (1 - rust[..., None]) + rust[..., None] * np.array([0.42, 0.20, 0.09], dtype=np.float32)
    rough = np.clip(0.42 + 0.16 * big + 0.05 * fine + 0.30 * grime + 0.3 * rust, 0.25, 0.95)
    metal = np.clip(0.92 - 0.55 * rust - 0.25 * grime, 0.15, 1.0)
    mr = np.stack([np.zeros_like(rough), rough, metal], -1)
    return col, mr


# ---------------------------------------------------------------- glb
def read_glb(p):
    d = Path(p).read_bytes()
    cl = struct.unpack("<I", d[12:16])[0]
    js = json.loads(d[20:20 + cl])
    o = 20 + cl
    bl = struct.unpack("<I", d[o:o + 4])[0]
    return js, d[o + 8:o + 8 + bl]


def write_glb(p, js, binb):
    j = json.dumps(js, separators=(",", ":")).encode()
    j += b" " * (-len(j) % 4)
    binb = binb + b"\0" * (-len(binb) % 4)
    total = 12 + 8 + len(j) + 8 + len(binb)
    Path(p).write_bytes(struct.pack("<III", 0x46546C67, 2, total) + struct.pack("<II", len(j), 0x4E4F534A) + j
                        + struct.pack("<II", len(binb), 0x004E4942) + binb)


def build_textures(orig_breach, orig_mouth, outdir):
    out = {}
    B, M = Path(orig_breach), Path(orig_mouth)
    out["breach_wood_normal"] = jpg(load_rgb(B / "00_breach_wood_normal.png") if False else _renorm(B / "00_breach_wood_normal.png"), 90)
    out["breach_wood_walnut_albedo"] = jpg(wood_albedo(B / "01_breach_wood_walnut_albedo.png", (1.48, 1.40, 1.58), 11), 88)
    out["breach_wood_oak_albedo"] = jpg(wood_albedo(B / "06_breach_wood_oak_albedo.png", (2.0, 1.78, 1.45), 12), 88)
    out["breach_wood_rough"] = jpg(load_rgb(B / "02_breach_wood_rough.png"), 90)
    out["breach_split_albedo"] = jpg(split_albedo(B / "04_breach_split_albedo.png", 21), 88)
    sn = _renorm(B / "03_breach_split_normal.png")
    out["breach_split_normal"] = jpg(sn, 90)
    r = 0.80 + 0.12 * fft_noise(N, 1.6, 22) * 0.5 + 0.04 * fft_noise(N, 0.5, 23)
    out["breach_split_rough"] = jpg(np.stack([np.zeros_like(r), np.clip(r, 0.6, 1), np.zeros_like(r)], -1), 90)
    a, nrm, ro = soil_set(B / "08_burrow_soil_albedo.png", B / "07_burrow_soil_normal.png", B / "09_burrow_soil_rough.png", 31)
    out["burrow_soil_albedo"] = jpg(a, 88)
    out["burrow_soil_normal"] = jpg(nrm, 90)
    out["burrow_soil_rough"] = jpg(ro, 90)
    bc, bmr = brass_set()
    out["burrow_brass_albedo"] = jpg(l2s(bc) if False else bc, 90)
    out["burrow_brass_mr"] = jpg(bmr, 90)
    od = Path(outdir)
    od.mkdir(parents=True, exist_ok=True)
    for k, v in out.items():
        (od / (k + ".jpg")).write_bytes(v)
    return out


def _renorm(p):
    n = load_rgb(p) * 2 - 1
    l = np.sqrt((n * n).sum(-1, keepdims=True))
    return (n / np.maximum(l, 1e-6)) * 0.5 + 0.5


def repack(src, dst, tex):
    js, binb = read_glb(src)
    views = js["bufferViews"]
    img_view = {im["bufferView"]: i for i, im in enumerate(js["images"])}
    newbin = bytearray()
    for i, bv in enumerate(views):
        off = bv.get("byteOffset", 0)
        data = binb[off:off + bv["byteLength"]]
        if i in img_view:
            nm = js["images"][img_view[i]]["name"]
            data = tex[nm]
        newbin += b"\0" * (-len(newbin) % 4)
        bv["byteOffset"] = len(newbin)
        bv["byteLength"] = len(data)
        newbin += data
    for im in js["images"]:
        im["mimeType"] = "image/jpeg"
    mats = {m["name"]: m for m in js["materials"]}

    def add_image(name, bytes_):
        newbin.extend(b"\0" * (-len(newbin) % 4))
        views.append({"buffer": 0, "byteOffset": len(newbin), "byteLength": len(bytes_)})
        newbin.extend(bytes_)
        js["images"].append({"name": name, "mimeType": "image/jpeg", "bufferView": len(views) - 1})
        js["textures"].append({"source": len(js["images"]) - 1, **({"sampler": 0} if js.get("samplers") else {})})
        return len(js["textures"]) - 1

    if "breach_wood_walnut" in mats:
        mats["breach_wood_walnut"]["pbrMetallicRoughness"]["roughnessFactor"] = 0.81  # ORM G de la nogal de la casa 0.524 / 0.645
    if "breach_wood_oak" in mats:
        mats["breach_wood_oak"]["pbrMetallicRoughness"]["roughnessFactor"] = 1.0
    if "breach_nail_rust" in mats:
        p = mats["breach_nail_rust"]["pbrMetallicRoughness"]
        p["metallicFactor"] = 0.35
        p["roughnessFactor"] = 0.8
    if "burrow_brass" in mats:
        t1 = add_image("burrow_brass_albedo", tex["burrow_brass_albedo"])
        t2 = add_image("burrow_brass_mr", tex["burrow_brass_mr"])
        p = mats["burrow_brass"]["pbrMetallicRoughness"]
        p["baseColorFactor"] = [1, 1, 1, 1]
        p["baseColorTexture"] = {"index": t1}
        p["metallicRoughnessTexture"] = {"index": t2}
        p["metallicFactor"] = 1.0
        p["roughnessFactor"] = 1.0
    js["buffers"][0]["byteLength"] = len(newbin)
    write_glb(dst, js, bytes(newbin))
    return Path(dst).stat().st_size


if __name__ == "__main__":
    srcd, dstd, texd = sys.argv[1:4]
    base = Path(texd).parent
    tex = build_textures(base / "orig_breach", base / "orig_mouth", texd)
    Path(dstd).mkdir(parents=True, exist_ok=True)
    for nm in ("garden_burrow_mouth", "study_floor_breach", "study_floor_breach_closed"):
        sz = repack(Path(srcd) / (nm + ".glb"), Path(dstd) / (nm + ".glb"), tex)
        print(nm, round(sz / 1048576, 2), "MB")
