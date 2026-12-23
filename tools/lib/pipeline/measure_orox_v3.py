"""T-209.5d: medidas de Orox v3 sobre las capturas de shots/t2095d_orox_measure.gd (solo lectura).
Uso: python tools/lib/pipeline/measure_orox_v3.py <carpeta r720> <carpeta supersampleada 16:9>
Mide M4/M5 (brillo del traje), M6 (sigma L* en 48x48), moire (residuo frente a 2x supersampling y pico FFT),
luz EyeContact on/off (decorado y cara) y la mediana del traje. Mascaras por material unshaded (mask_*.png)."""
import json, sys, os
import numpy as np
from PIL import Image

def lstar(img):
    a = np.asarray(img.convert("RGB")).astype(np.float64) / 255.0
    lin = np.where(a <= 0.04045, a / 12.92, ((a + 0.055) / 1.055) ** 2.4)
    y = lin @ np.array([0.2126, 0.7152, 0.0722])
    return np.where(y > 216 / 24389, 116 * np.cbrt(y) - 16, y * 24389 / 27)

def load(d, n): return Image.open(os.path.join(d, n + ".png"))

def masks(mask_img):
    a = np.asarray(mask_img.convert("RGB")).astype(np.float64) / 255.0
    # mascara tonemapped: cuerpo magenta (~223,100,204), ojos verde (~G alto, R/B bajos)
    body = (a[..., 0] > .7) & (a[..., 2] > .65) & (a[..., 1] < .55) & (a[..., 1] > .2)
    eye = (a[..., 1] > .7) & (a[..., 0] < .6) & (a[..., 2] < .6)
    return body, eye

def shift_min(m, r, op):
    out = m.copy()
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            s = np.roll(np.roll(m, dy, 0), dx, 1)
            out = (out & s) if op == "erode" else (out | s)
    return out

def window(body, cy_frac, w=48):
    ys, xs = np.where(body)
    y0, y1 = ys.min(), ys.max(); cx = int(np.median(xs))
    cy = int(y0 + cy_frac * (y1 - y0))
    best = None
    for dy in range(0, 60, 2):
        for sgn in (1, -1):
            yy = cy + sgn * dy
            for dx in range(0, 40, 2):
                for sx in (1, -1):
                    xx = cx + sx * dx
                    sl = body[yy - w // 2: yy + w // 2, xx - w // 2: xx + w // 2]
                    if sl.shape == (w, w) and sl.mean() >= 0.95:
                        return yy, xx, float(sl.mean())
    return cy, cx, 0.0

def ds2(L):  # referencia supersampleada (p. ej. 1840x1035 = 1,44x): promedio por area a 1280x720
    return np.asarray(Image.fromarray(L.astype(np.float32), mode="F").resize((1280, 720), Image.BOX)).astype(np.float64)

def fft_peak(patch):
    p = patch - patch.mean()
    p = p * np.outer(np.hanning(p.shape[0]), np.hanning(p.shape[1]))
    s = np.abs(np.fft.fftshift(np.fft.fft2(p))) ** 2
    n = p.shape[0]; c = n // 2
    yy, xx = np.indices(s.shape); r = np.hypot(yy - c, xx - c)
    band = (r >= n * 0.12) & (r <= n * 0.5)
    v = s[band]
    return float(v.max() / np.median(v))

def main(d7, d14):
    R = {}
    on, off, base = (lstar(load(d7, n)) for n in ("on_d32", "off_d32", "base_d32"))
    body, eye = masks(load(d7, "mask_d32"))
    eyed = shift_min(eye, 14, "dilate")
    face_zone = None
    ys, xs = np.where(body); y0, y1, x0, x1 = ys.min(), ys.max(), xs.min(), xs.max()
    R["bbox_body_px"] = [int(x0), int(y0), int(x1), int(y1)]
    R["altura_traje_px_720"] = int(y1 - y0 + 1)
    tr = shift_min(body, 1, "erode") & ~eyed
    for nm, L, m in (("frente", on, tr),):
        v = L[m]
        R["M4_" + nm] = {"max": float(v.max()), "p99_9": float(np.percentile(v, 99.9)), "p50": float(np.median(v)), "frac_gt30": float((v > 30).mean()), "px": int(v.size)}
    bb, be = masks(load(d7, "back_mask_d32")); backL = lstar(load(d7, "back_on_d32"))
    trb = shift_min(bb, 1, "erode") & ~shift_min(be, 14, "dilate")
    v = backL[trb]
    R["M4_espalda"] = {"max": float(v.max()), "p99_9": float(np.percentile(v, 99.9)), "p50": float(np.median(v)), "frac_gt30": float((v > 30).mean()), "px": int(v.size)}
    # M6
    crops = {}
    for nm, L, m, frac in (("espalda", backL, bb, 0.48), ("pliegues_cintura", on, body, 0.60)):
        yy, xx, cov = window(shift_min(m, 1, "erode"), frac)
        p = L[yy - 24:yy + 24, xx - 24:xx + 24]
        crops[nm] = {"centro": [int(xx), int(yy)], "cobertura": cov, "sigma_L": float(p.std()), "media_L": float(p.mean())}
    R["M6"] = crops
    # luz on/off
    dL = np.abs(on - off)
    nobody = ~shift_min(body | eyed, 6, "dilate")
    nobody[:60, :] = False; nobody[640:, :] = False  # sin HUD
    R["luz_decorado"] = {"dL_max": float(dL[nobody].max()), "dL_p99_9": float(np.percentile(dL[nobody], 99.9)), "dL_mediana_global": float(np.abs(np.median(on[nobody]) - np.median(off[nobody])))}
    face = np.zeros_like(body)
    # cara = cabeza: tercio superior del bbox del traje, sin ojos
    hy1 = int(y0 + 0.30 * (y1 - y0))
    face[y0:hy1, :] = True; face &= body & ~eye
    R["luz_cara"] = {"dL_mediana": float(np.median(on[face]) - np.median(off[face])), "dL_media": float(on[face].mean() - off[face].mean()), "dL_max_px": float(dL[face].max()), "L_on": float(np.median(on[face])), "L_off": float(np.median(off[face]))}
    face_eyes_band = shift_min(eye, 20, "dilate") & body & ~eyed
    R["luz_cuenca_banda"] = {"dL_mediana": float(np.median(on[face_eyes_band]) - np.median(off[face_eyes_band])), "L_on": float(np.median(on[face_eyes_band])), "L_off": float(np.median(off[face_eyes_band])), "px": int(face_eyes_band.sum())}
    # moire: residuo del 720 nativo frente al 1440 reducido, sobre el traje
    mo = {}
    for nm, a7, a14, m in (("frente_d32", "on_d32", "on_d32", tr), ("espalda_d32", "back_on_d32", "back_on_d32", trb)):
        n7 = lstar(load(d7, a7)); n14 = ds2(lstar(load(d14, a14)))
        mm = shift_min(m, 3, "erode")
        res = (n7 - n14)[mm]
        yy, xx, cov = window(mm, 0.5)
        mo[nm] = {"residuo_rms_dL": float(np.sqrt((res ** 2).mean())), "residuo_sesgo": float(res.mean()), "sigma_native": float(n7[mm].std()), "sigma_ref2x": float(n14[mm].std()), "fft_peak_native": fft_peak(n7[yy - 24:yy + 24, xx - 24:xx + 24]), "fft_peak_ref": fft_peak(n14[yy - 24:yy + 24, xx - 24:xx + 24]), "px": int(mm.sum())}
    for nm in ("on_d45", "close_on"):
        n7 = lstar(load(d7, nm)); n14 = ds2(lstar(load(d14, nm)))
        c = (slice(260, 460), slice(540, 740)) if nm == "close_on" else (slice(*[int(y0), int(y1)]), slice(int(x0), int(x1)))
        res = (n7 - n14)[c]
        mo[nm] = {"residuo_rms_dL": float(np.sqrt((res ** 2).mean())), "sigma_native": float(n7[c].std()), "sigma_ref2x": float(n14[c].std()), "fft_peak_native": fft_peak(n7[c][:min(n7[c].shape[0], n7[c].shape[1])//2*2, :][:96, :96]), "fft_peak_ref": fft_peak(n14[c][:96, :96])}
    R["moire"] = mo
    print(json.dumps(R, indent=1))

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
