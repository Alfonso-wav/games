"""T-629.14c: texturas corregidas sobre la rotura (repack completo del glb crudo) y la boca (solo las dos imagenes del laton).
Madera de fractura: mas gris y seca. Laton: mas oscuro, viejo y calido.
Uso: python -I repack14c.py <raw_breach_dir> <dir_boca_actual> <dir_salida> <dir_texturas_out>
  raw_breach_dir: glb crudo de la rotura exportado por build_breach.py
  dir_boca_actual: carpeta con el glb de la boca ya repackeado (se parchean solo las imagenes del laton)
  dir_salida: recibe study_floor_breach.glb y garden_burrow_mouth.glb
El directorio padre de dir_texturas_out debe tener orig_breach y orig_mouth (PNG originales, como en T-629.16)."""
import sys
from pathlib import Path

sys.path.insert(0, r"./art/source/3d/environment/_scripts/T-629.16")
import numpy as np
import repack as R


def split_albedo(src, seed):
    """Madera de fractura gris y seca: poca saturacion, fibra clara casi gris."""
    rgb = R.load_rgb(src)
    lin = R.s2l(rgb)
    luma = (lin * np.array([0.2126, 0.7152, 0.0722], dtype=np.float32)).sum(-1, keepdims=True)
    base = np.array([0.090, 0.075, 0.057], dtype=np.float32)
    detail = luma / max(float(luma.mean()), 1e-4)
    lin2 = base * (detail ** 1.5)
    fibre = R.sstep(1.5, 2.8, detail)
    lin2 = lin2 + fibre * np.array([0.090, 0.077, 0.060], dtype=np.float32)
    streak = R.fft_noise(R.N, 2.4, seed, aniso=(0.25, 1.0))
    dirt = R.sstep(-0.3, 1.2, streak)
    lin2 = lin2 * (1 - 0.55 * dirt)[..., None] * np.array([0.98, 0.98, 0.96])
    return R.l2s(lin2)


def brass_set(n=256, seed=40):
    """Laton viejo oscuro y calido: menos amarillo palido, menos verdin."""
    big = R.fft_noise(n, 2.4, seed)
    mid = R.fft_noise(n, 1.4, seed + 1)
    fine = R.fft_noise(n, 0.5, seed + 2)
    rust = R.sstep(1.15, 1.9, R.fft_noise(n, 2.0, seed + 3) + 0.25 * mid)
    grime = R.sstep(-0.2, 1.2, R.fft_noise(n, 2.6, seed + 4, aniso=(1.0, 0.4)))
    base = np.array([0.46, 0.32, 0.15], dtype=np.float32)
    col = base * (1 + 0.14 * big[..., None] + 0.05 * fine[..., None])
    col = col * (1 - 0.65 * grime)[..., None] * np.array([1.0, 0.96, 0.88], dtype=np.float32)
    col = col * (1 - rust[..., None]) + rust[..., None] * np.array([0.30, 0.16, 0.08], dtype=np.float32)
    rough = np.clip(0.50 + 0.16 * big + 0.05 * fine + 0.28 * grime + 0.3 * rust, 0.3, 0.95)
    metal = np.clip(0.80 - 0.55 * rust - 0.25 * grime, 0.15, 1.0)
    mr = np.stack([np.zeros_like(rough), rough, metal], -1)
    return col, mr


R.split_albedo = split_albedo
R.brass_set = brass_set


def patch_images(src, dst, tex, names):
    js, binb = R.read_glb(src)
    views = js["bufferViews"]
    img_view = {im["bufferView"]: im["name"] for im in js["images"]}
    newbin = bytearray()
    done = []
    for i, bv in enumerate(views):
        off = bv.get("byteOffset", 0)
        data = binb[off:off + bv["byteLength"]]
        if i in img_view and img_view[i] in names:
            data = tex[img_view[i]]
            done.append(img_view[i])
        newbin += b"\0" * (-len(newbin) % 4)
        bv["byteOffset"] = len(newbin)
        bv["byteLength"] = len(data)
        newbin += data
    js["buffers"][0]["byteLength"] = len(newbin)
    R.write_glb(dst, js, bytes(newbin))
    return done


if __name__ == "__main__":
    rawd, mouthd, outd, texd = sys.argv[1:5]
    base = Path(texd).parent
    tex = R.build_textures(base / "orig_breach", base / "orig_mouth", texd)
    Path(outd).mkdir(parents=True, exist_ok=True)
    sz = R.repack(Path(rawd) / "study_floor_breach.glb", Path(outd) / "study_floor_breach.glb", tex)
    print("study_floor_breach", round(sz / 1048576, 2), "MB")
    done = patch_images(Path(mouthd) / "garden_burrow_mouth.glb", Path(outd) / "garden_burrow_mouth.glb", tex,
                        {"burrow_brass_albedo", "burrow_brass_mr", "breach_split_albedo"})
    print("garden_burrow_mouth parcheadas:", done, round((Path(outd) / "garden_burrow_mouth.glb").stat().st_size / 1048576, 2), "MB")
