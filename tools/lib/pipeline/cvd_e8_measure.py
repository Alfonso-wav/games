#!/usr/bin/env python
"""Medida del criterio E8 (T-244/T-247/T-251) sobre PNG con daltonismo simulado.

E8: ojos de Orox frente al glifo 4 en game_cam. Por vision (norm, deut, prot; --vienot anade
deut_v/prot_v de contraste) mide: area del ojo / area del glifo (<= 1/25), aspecto del ojo (0,8-1,25)
y del glifo (alto/ancho >= 1,5), nucleo L* >= 85 con anillo (4-10 px) >= 60 por debajo, y la pareja de
ojos (nucleos) frente al glifo (el tubo del 4 no debe dar ese salto).

Metodo: sRGB -> lineal, `lin @ M.T` (Machado 1,0 de cvd_check.py), recorte a [0,1], L* desde Y lineal
(sin recuantizar a 8 bits). Mascara de mancha L* >= 30 (halo incluido).

Dos pasos para no depender de Pillow+numpy en un solo Python: este fichero (Python con Pillow) vuelca
el PNG a .raw y se relanza con el Python de Blender `-I` (numpy) como `--worker`. Reentrante: no deja
estado, la salida JSON no lleva fechas ni rutas temporales.

Uso:
  python tools/lib/pipeline/cvd_e8_measure.py img.png --eye X,Y --glyph X,Y [--base sin_orox.png]
         [--crop x,y,w,h] [--eye-roi 30] [--glyph-roi 60] [--eye-dist PX --eye-tol PX] [--vienot] [--out f.json]
  python tools/lib/pipeline/cvd_e8_measure.py img.png --auto [--crop ...]   # lista nucleos L*>=85 (candidatos a ojo)
  python tools/lib/pipeline/cvd_e8_measure.py --series DIR [--frames 45|85] [--skip 0] [--fps 10] [--state idle | --expect-hz HZ]
         --eye X,Y --glyph X,Y --crop x,y,w,h [--base sin_orox.png] [--vienot] [--pulse-min 5 --pulse-min-cvd 4
         --pulse-max 10 --glyph-max 1 --ret-min 0.8 --core-floor 88 --halo-max 27 --halo-min 15]
         # pulso (T-258/T-269, T-254 §5, T-265); lee solo N PNG. f0 = breath_hz de --state en
         # game/data/orox/orox_eyes.json (idle por defecto); --expect-hz lo pisa. Si f0 < 0,3 pide 85 fotogramas
         # a 10 fps (2 periodos): --frames por defecto = 85 (si no, 45) y avisa si das menos.
         # Halo = ring_L_p90 (anillo 4-10 px); P1/P8/P9/P10 sobre el.
  python tools/lib/pipeline/cvd_e8_measure.py img.png --v350 --eye X,Y --glyph X,Y --glyph-join 4 [--base ...] [--eye-dist 35]
         # V350 (spec 3.5): nucleo>=77, nucleo-glifo>=5, anillo<=28, forma 0,80-1,25, escala<=0,15 con el area del
         # glifo a mascara 30 (--glyph-area-mask, 30 por defecto aqui; el ojo sigue a 65). No aplica en --series.
  python tools/lib/pipeline/cvd_e8_measure.py --selftest                    # imagen sintetica de T-247 §6
Coordenadas (x,y) relativas al recorte si hay --crop. --base = misma captura sin Orox: el ojo es la
diferencia (resuelve la fusion con el glifo); sin --base el ojo es la mancha con nucleo en --eye-roi.
Salida: JSON en stdout; codigo 1 si algun E8 falla (solo con --eye y --glyph). Python numpy: env CVD_PY.
"""
import argparse
import json
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
BLENDER_PY = os.environ.get("CVD_PY", "C:/Program Files/Blender Foundation/Blender 5.3/5.3/python/bin/python.exe")
VIENOT = {  # libDaltonLens, lineal
    "deut_v": [[0.29275, 0.70725, 0.0], [0.29275, 0.70725, 0.0], [-0.02234, 0.02234, 1.0]],
    "prot_v": [[0.11238, 0.88762, 0.0], [0.11238, 0.88762, 0.0], [0.00401, -0.00401, 1.0]],
}
LIM = {"area_ratio_max": 0.04, "eye_aspect": [0.8, 1.25], "glyph_aspect_min": 1.5,
       "core_min": 85.0, "drop_min": 60.0, "mask_L": 30.0}
# D-047 (T-350): criterios por el punto brillante, mascara L* 65
# Escala y forma (spec orox_v3_eyes.md 3.5): el numerador (ojo) usa mask_L 65; el denominador (area lit del glifo)
# usa glyph_area_mask 30 (L-304: un cociente de areas mide ambas con la mascara de su umbral; con 65 el glifo son
# solo sus LEDs, 49-75 px, y el cociente sale 0,76-1,16 en vez de ~0,07).
V350 = {"core_min": 77.0, "core_over_glyph": 5.0, "ring_max": 28.0, "mask_L": 65.0,
        "area_ratio_max": 0.15, "eye_aspect": [0.8, 1.25], "glyph_area_mask": 30.0}


# ------------------------------------------------------------------ worker (numpy)
np = None  # numpy se importa solo en el worker (el Python del driver puede no tenerlo)


def _init():
    global np
    import numpy
    np = numpy
    sys.path.insert(0, HERE)


def make_mats(vienot):
    import cvd_check
    mats = {"norm": None}
    for k in ("deut", "prot"):
        mats[k] = np.array(cvd_check.M[k])
    if vienot:
        for k, m in VIENOT.items():
            mats[k] = np.array(m)
    return mats


def load(path, w, h):
    a = np.frombuffer(open(path, "rb").read(), dtype=np.uint8).reshape(h, w, 3).astype(np.float64) / 255.0
    return np.where(a > 0.04045, ((a + 0.055) / 1.055) ** 2.4, a / 12.92)


def lstar(lin, m):
    v = lin if m is None else lin @ m.T
    v = np.clip(v, 0.0, 1.0)
    y = v @ np.array([0.2126, 0.7152, 0.0722])
    return np.where(y > 0.008856, 116.0 * np.cbrt(y) - 16.0, 903.3 * y)


def comps(mask, conn8, box=None):
    """Etiqueta componentes (lista de listas de (y,x)) dentro de box=(y0,y1,x0,x1)."""
    h, w = mask.shape
    y0, y1, x0, x1 = box or (0, h, 0, w)
    seen = np.zeros_like(mask, dtype=bool)
    nb = [(-1, 0), (1, 0), (0, -1), (0, 1)] + ([(-1, -1), (-1, 1), (1, -1), (1, 1)] if conn8 else [])
    out = []
    ys, xs = np.nonzero(mask[y0:y1, x0:x1])
    for sy, sx in zip(ys + y0, xs + x0):
        if seen[sy, sx]:
            continue
        seen[sy, sx] = True
        st, pts = [(sy, sx)], []
        while st:
            y, x = st.pop()
            pts.append((y, x))
            for dy, dx in nb:
                ny, nx = y + dy, x + dx
                if y0 <= ny < y1 and x0 <= nx < x1 and mask[ny, nx] and not seen[ny, nx]:
                    seen[ny, nx] = True
                    st.append((ny, nx))
        out.append(sorted(pts))
    return sorted(out, key=lambda c: (c[0][0], c[0][1]))


def boxof(cx, cy, r, h, w):
    return (max(0, int(cy - r)), min(h, int(cy + r) + 1), max(0, int(cx - r)), min(w, int(cx + r) + 1))


def shape(pts):
    a = np.array(pts, dtype=np.float64)
    ys, xs = a[:, 0], a[:, 1]
    bw, bh = xs.max() - xs.min() + 1, ys.max() - ys.min() + 1
    if len(a) > 2:
        ev = np.linalg.eigvalsh(np.cov(a.T))
        eig = float(np.sqrt(max(ev[1], 1e-12) / max(ev[0], 1e-12)))
    else:
        eig = 1.0
    return {"area": len(pts), "bbox_w": int(bw), "bbox_h": int(bh),
            "w_over_h": round(float(bw / bh), 3), "h_over_w": round(float(bh / bw), 3),
            "eig_ratio": round(eig, 3)}


def ring_stats(L, cx, cy):
    h, w = L.shape
    yy, xx = np.mgrid[0:h, 0:w]
    d = np.hypot(xx - cx, yy - cy)
    r = L[(d >= 4) & (d <= 10)]
    return float(np.median(r)), float(np.percentile(r, 90))


def core_ring(L, pts_core):
    a = np.array(pts_core, dtype=np.float64)
    cy, cx = a[:, 0].mean(), a[:, 1].mean()
    med, p90 = ring_stats(L, cx, cy)
    cm = float(np.median([L[y, x] for y, x in pts_core]))
    return {"centroid": [round(float(cx), 2), round(float(cy), 2)], "core_L": round(cm, 2),
            "ring_L_median": round(med, 2), "ring_L_p90": round(p90, 2),
            "drop_median": round(cm - med, 2), "drop_p90": round(cm - p90, 2)}


def measure_frame(img, base, meta, mats):
    """Mide un fotograma (lineal HxWx3, base opcional) en cada vision de `mats`. Devuelve {vision: dict}.
    Es la logica unica de E8: el modo de una imagen y --series la llaman igual."""
    h, w = meta["h"], meta["w"]
    LIMl = dict(LIM)
    if meta.get("core_min") is not None:
        LIMl["core_min"] = float(meta["core_min"])  # solo para diagnostico (T-244.3): el veredicto oficial usa 85
    if meta.get("mask_L") is not None:
        LIMl["mask_L"] = float(meta["mask_L"])  # T-350: mascara del ojo/glifo (D-047: 65, el punto brillante sin la cara)
    ms = LIMl["mask_L"]
    out = {}
    for name, m in mats.items():
        L = lstar(img, m)
        Lb = lstar(base, m) if base is not None else None
        if meta["auto"]:
            cores = comps(L >= LIMl["core_min"], True)
            out[name] = {"cores": [{"area": len(c), "centroid": [round(float(np.mean([p[1] for p in c])), 2),
                                                                 round(float(np.mean([p[0] for p in c])), 2)]} for c in cores]}
            continue
        v = {}
        # ---- glifo
        gx, gy = meta["glyph"]
        gL = Lb if Lb is not None else L
        gbox = boxof(gx, gy, meta["glyph_roi"], h, w)
        gm = gL >= ms
        gj = int(meta.get("glyph_join") or 0)
        if gj > 0:
            # Glifo de LEDs sueltos (T-114e): une cubos separados por <= gj px; el area sigue siendo solo pixeles encendidos.
            gd = gm.copy()
            for dy in range(-gj, gj + 1):
                for dx in range(-gj, gj + 1):
                    gd |= np.roll(np.roll(gm, dy, 0), dx, 1)
            gc = [[p for p in c if gm[p]] for c in comps(gd, False, gbox) if (int(gy), int(gx)) in set(c)]
        else:
            gc = [c for c in comps(gm, False, gbox) if (int(gy), int(gx)) in set(c)]
        gam = meta.get("glyph_area_mask")
        ac = None
        if gam is not None:
            # Denominador de la escala: area lit del glifo con su propia mascara (30), mismo glifo (semilla) y mismo join.
            ga = gL >= float(gam)
            if gj > 0:
                gd = ga.copy()
                for dy in range(-gj, gj + 1):
                    for dx in range(-gj, gj + 1):
                        gd |= np.roll(np.roll(ga, dy, 0), dx, 1)
                ac = [[p for p in c if ga[p]] for c in comps(gd, False, gbox) if (int(gy), int(gx)) in set(c)]
            else:
                ac = [c for c in comps(ga, False, gbox) if (int(gy), int(gx)) in set(c)]
            if not gc and ac:
                gc = ac  # glifo mas tenue que la mascara del ojo (p.ej. atravesado, L* max < 65): se mide con la 30
        if not gc:
            v["error"] = "sin mancha de glifo en la semilla"
            out[name] = v
            continue
        gpts = gc[0]
        v["glyph"] = shape(gpts)
        if gam is not None:
            v["glyph"]["area_mask%d" % int(gam)] = len(ac[0]) if ac else 0
        v["glyph"]["L_median"] = round(float(np.median([gL[y, x] for y, x in gpts])), 2)
        # punto mas brillante del glifo (L* suavizado 3x3) -> debe NO dar el salto nucleo/anillo
        k = np.ones(3) / 3.0
        sm = np.apply_along_axis(lambda r: np.convolve(r, k, "same"), 1, gL)
        sm = np.apply_along_axis(lambda r: np.convolve(r, k, "same"), 0, sm)
        by, bx = max(gpts, key=lambda p: (round(float(sm[p[0], p[1]]), 6), -p[0], -p[1]))
        med, p90 = ring_stats(gL, bx, by)
        v["glyph"]["brightest"] = {"xy": [int(bx), int(by)], "L": round(float(gL[by, bx]), 2),
                                   "ring_L_median": round(med, 2), "drop_median": round(float(gL[by, bx]) - med, 2)}
        # ---- ojo(s)
        ex, ey = meta["eye"]
        ebox = boxof(ex, ey, meta["eye_roi"], h, w)
        em = L >= ms
        if Lb is not None:
            em = em & ((L - Lb) >= 5.0)
        core_m = (L >= LIMl["core_min"]) & em
        cores = comps(core_m, True, ebox)
        eye_v = {"n_cores": len(cores), "eyes": []}
        if cores:
            ccs = comps(em, False, ebox)
            allcore = {p for c in cores for p in c}
            blobs = [c for c in ccs if allcore.intersection(c)]
            epts = sorted({p for c in blobs for p in c})
            gset = set(gpts)
            eye_v["fused_with_glyph"] = bool(gset.intersection(epts)) and Lb is None
            cen = [np.mean(np.array(c), axis=0) for c in cores]
            lab = {}
            for p in epts:
                lab.setdefault(int(np.argmin([(p[0] - c[0]) ** 2 + (p[1] - c[1]) ** 2 for c in cen])), []).append(p)
            for i, c in enumerate(cores):
                e = shape(lab.get(i, c))
                e.update(core_ring(L, c))
                e["area_ratio_vs_glyph"] = round(e["area"] / v["glyph"]["area"], 5)
                if gam is not None and v["glyph"]["area_mask%d" % int(gam)] > 0:
                    e["area_ratio_vs_glyph_mask%d" % int(gam)] = round(e["area"] / v["glyph"]["area_mask%d" % int(gam)], 5)
                eye_v["eyes"].append(e)
            if len(cen) >= 2:
                dd = [float(np.hypot(cen[i][0] - cen[j][0], cen[i][1] - cen[j][1]))
                      for i in range(len(cen)) for j in range(i + 1, len(cen))]
                eye_v["pair_distance_px"] = round(dd[0], 2)
            if meta.get("eye_dist") is not None and len(cen) >= 2:
                eye_v["pair_distance_ok"] = abs(eye_v["pair_distance_px"] - meta["eye_dist"]) <= meta["eye_tol"]
        v["eye"] = eye_v
        # ---- veredicto
        g = v["glyph"]
        chk = {}
        if meta.get("v350"):
            # D-047 (T-350): se mide por el punto brillante. Sin caida ni proporcion h/w del glifo.
            if eye_v["eyes"]:
                es = eye_v["eyes"]
                chk["E8_nucleo"] = all(e["core_L"] >= V350["core_min"] for e in es)
                chk["E8_nucleo_vs_glifo"] = all(e["core_L"] - g["brightest"]["L"] >= V350["core_over_glyph"] for e in es)
                chk["E8_anillo"] = all(e["ring_L_median"] <= V350["ring_max"] for e in es)
                chk["E8_forma_ojo"] = all(V350["eye_aspect"][0] <= e["w_over_h"] <= V350["eye_aspect"][1]
                                          and e["eig_ratio"] <= V350["eye_aspect"][1] for e in es)
                rk = "area_ratio_vs_glyph_mask%d" % int(gam) if gam is not None else None
                if rk and all(rk in e for e in es):
                    chk["E8_escala"] = all(e[rk] <= V350["area_ratio_max"] for e in es)
                else:
                    chk["aviso_escala"] = "sin area de glifo con mascara 30 (--glyph-area-mask)"
                if "pair_distance_ok" in eye_v:
                    chk["E8_pareja"] = eye_v["pair_distance_ok"] and len(cores) == 2
            else:
                chk["E8_nucleo"] = False
                chk["aviso"] = "sin nucleo en la ROI del ojo"
            v["checks"] = chk
            out[name] = v
            continue
        if eye_v["eyes"]:
            es = eye_v["eyes"]
            chk["E8_escala"] = all(e["area_ratio_vs_glyph"] <= LIMl["area_ratio_max"] for e in es)
            chk["E8_forma_ojo"] = all(LIMl["eye_aspect"][0] <= e["w_over_h"] <= LIMl["eye_aspect"][1]
                                      and e["eig_ratio"] <= LIMl["eye_aspect"][1] for e in es)
            chk["E8_nucleo_anillo"] = all(e["core_L"] >= LIMl["core_min"] and e["drop_median"] >= LIMl["drop_min"] for e in es)
            if "pair_distance_ok" in eye_v:
                chk["E8_pareja"] = eye_v["pair_distance_ok"] and len(cores) == 2
            if eye_v.get("fused_with_glyph"):
                chk["aviso_fusion"] = "ojo y glifo fusionados con L*>=30: usar --base"
        else:
            chk["E8_nucleo_anillo"] = False
            chk["aviso"] = "sin nucleo L*>=85 en la ROI del ojo"
        chk["E8_forma_glifo"] = g["h_over_w"] >= LIMl["glyph_aspect_min"]
        chk["E8_glifo_sin_salto"] = g["brightest"]["drop_median"] < LIMl["drop_min"]
        v["checks"] = chk
        out[name] = v
    return out


def worker(meta):
    _init()
    mats = make_mats(meta["vienot"])
    img = load(meta["img"], meta["w"], meta["h"])
    base = load(meta["base"], meta["w"], meta["h"]) if meta.get("base") else None
    return {"image_size": [meta["w"], meta["h"]], "limits": (dict(V350, mask_L_glyph_area=V350["glyph_area_mask"])
                                                              if meta.get("v350") else LIM),
            "visions": measure_frame(img, base, meta, mats)}


# ------------------------------------------------------------------ series (T-258)
SER = {"pulse_min": 5.0, "pulse_min_cvd": 4.0, "pulse_max": 10.0, "glyph_max": 1.0, "ret_min": 0.8,
       "core_floor": 88.0, "separation_min": 3.0, "f_tol_hz": 0.03, "f_max_hz": 3.0, "r2_warn": 0.9,
       "control_tol": 0.5, "halo_max": 27.0, "halo_min": 15.0, "frames_slow": 85, "frames_fast": 45,
       "slow_hz": 0.3}
EPS = 1e-9  # los limites son inclusivos; 4-1 o 0,28-0,25 no deben fallar por coma flotante


def series_checks(th, f0, pmin, a_halo, a_glyph, f_fit, core_min, halo_max, halo_min, drop_min, e8_all):
    """Checks P1,P3-P10 de una vision (funcion pura; halo = ring_L_p90). Selftest la prueba en los limites."""
    return {"P1_halo_amplitud": pmin - EPS <= a_halo <= th["pulse_max"] + EPS,
            "P3_glifo_quieto": a_glyph <= th["glyph_max"] + EPS,
            "P4_separacion": a_halo - a_glyph >= th["separation_min"] - EPS,
            "P5_frecuencia": abs(f_fit - f0) <= th["f_tol_hz"] + EPS and f_fit <= th["f_max_hz"] + EPS,
            "P6_nucleo_suelo": core_min >= th["core_floor"] - EPS,
            "P7_E8_siempre": bool(e8_all) and drop_min >= LIM["drop_min"] - EPS,
            "P8_halo_vs_nucleo": halo_max <= core_min - LIM["drop_min"] + EPS,
            "P9_tope_mascara": halo_max <= th["halo_max"] + EPS,
            "P10_suelo_visible": halo_min >= th["halo_min"] - EPS}


def sine_fit(y, t, f):
    """Minimos cuadrados y = a sin + b cos + c a f conocida. -> (A_fit, R2, fase_rad)."""
    X = np.stack([np.sin(2 * np.pi * f * t), np.cos(2 * np.pi * f * t), np.ones_like(t)], axis=1)
    coef, *_ = np.linalg.lstsq(X, y, rcond=None)
    res = y - X @ coef
    var = float(np.sum((y - y.mean()) ** 2))
    r2 = 1.0 - float(np.sum(res ** 2)) / var if var > 1e-12 else 0.0
    return float(np.hypot(coef[0], coef[1])), r2, float(np.arctan2(coef[1], coef[0]))


def eye_mean(eyes, key):
    return float(np.mean([e[key] for e in eyes]))


def worker_series(meta):
    _init()
    mats = make_mats(meta["vienot"])
    base = load(meta["base"], meta["w"], meta["h"]) if meta.get("base") else None
    n, fps, f0 = len(meta["frames"]), meta["fps"], meta["expect_hz"]
    th = dict(SER)
    th.update({k: v for k, v in meta.get("thr", {}).items() if v is not None})
    S = {m: {"core_L": [], "ring_L_median": [], "ring_L_p90": [], "glyph_L": [], "drop": [], "e8_ok": []} for m in mats}
    bad = {}
    for i, raw in enumerate(meta["frames"]):
        r = measure_frame(load(raw, meta["w"], meta["h"]), base, meta, mats)
        for name in mats:
            v = r[name]
            if "error" in v or not v["eye"]["eyes"]:
                bad.setdefault(name, i)
                continue
            es = v["eye"]["eyes"]
            s = S[name]
            s["core_L"].append(eye_mean(es, "core_L"))
            s["ring_L_median"].append(eye_mean(es, "ring_L_median"))
            s["ring_L_p90"].append(eye_mean(es, "ring_L_p90"))
            s["drop"].append(min(e["drop_median"] for e in es))
            s["glyph_L"].append(v["glyph"]["brightest"]["L"])
            s["e8_ok"].append(all(x for x in v["checks"].values() if isinstance(x, bool)))
    t = np.arange(n) / fps
    res = {"series": {"frames": n, "fps": fps, "expect_hz": f0}, "limits": LIM, "thresholds": th, "visions": {}}
    amp = {}
    for name in mats:
        s = S[name]
        if name in bad:
            res["visions"][name] = {"error": "fotograma %d sin ojo o sin glifo" % bad[name],
                                    "checks": {"P0_medida_completa": False}}
            continue
        v = {"series": {}, "stats": {}, "warnings": []}
        for key in ("core_L", "ring_L_median", "ring_L_p90", "glyph_L"):
            v["series"][key] = [round(x, 2) for x in s[key]]
        for key, lab in (("core_L", "core"), ("ring_L_p90", "halo"), ("glyph_L", "glyph")):
            y = np.array(s[key])
            a_pp = float(np.percentile(y, 95) - np.percentile(y, 5))
            a_fit, r2, ph = sine_fit(y, t, f0)
            grid = np.arange(max(5, round((f0 - 0.15) * 100)), round((f0 + 0.15) * 100) + 1) / 100.0
            f_fit = float(grid[int(np.argmax([sine_fit(y, t, f)[0] for f in grid]))])
            v["stats"][lab] = {"A_pp": round(a_pp, 3), "A_fit": round(a_fit, 3), "R2": round(r2, 3),
                               "phase_rad": round(ph, 3), "f_fit": round(f_fit, 2)}
            if lab == "halo" and r2 < th["r2_warn"]:
                v["warnings"].append("R2 %.2f < %.2f: forma no senoidal, revisar a mano" % (r2, th["r2_warn"]))
        amp[name] = v["stats"]["halo"]["A_pp"]
        v["worst"] = {"core_min": round(min(s["core_L"]), 2), "halo_max": round(max(s["ring_L_p90"]), 2), "halo_min": round(min(s["ring_L_p90"]), 2),
                      "drop_min": round(min(s["drop"]), 2)}
        res["visions"][name] = v
        v["_core"] = s["core_L"]
        v["_e8"] = s["e8_ok"]
    for name, v in res["visions"].items():
        if "error" in v:
            continue
        halo, glyph = v["stats"]["halo"], v["stats"]["glyph"]
        pmin = th["pulse_min"] if name == "norm" else th["pulse_min_cvd"]
        c = series_checks(th, f0, pmin, halo["A_pp"], glyph["A_pp"], halo["f_fit"], v["worst"]["core_min"],
                          v["worst"]["halo_max"], v["worst"]["halo_min"], v["worst"]["drop_min"], v["_e8"])
        if name != "norm" and "norm" in amp and amp["norm"] > 1e-9:
            v["stats"]["halo"]["retention_vs_norm"] = round(amp[name] / amp["norm"], 3)
            c["P2_retencion"] = amp[name] / amp["norm"] >= th["ret_min"]
        elif name != "norm":
            c["P2_retencion"] = False
        v["checks"] = c
    # control: el nucleo (blanco) es igual en norm/deut/prot -> si no, error de M o linealizacion
    ctrl = [v["_core"] for k, v in res["visions"].items() if k in ("norm", "deut", "prot") and "_core" in v]
    if len(ctrl) == 3:
        d = max(float(np.max(np.abs(np.array(a) - np.array(b)))) for a in ctrl for b in ctrl)
        res["control_core_cvd"] = {"max_diff": round(d, 3), "ok": d <= th["control_tol"]}
    else:
        res["control_core_cvd"] = {"max_diff": None, "ok": False}
    for v in res["visions"].values():
        v.pop("_core", None)
        v.pop("_e8", None)
    return res


# ------------------------------------------------------------------ driver (Pillow)
def run(png, base, crop, opts):
    from PIL import Image
    with tempfile.TemporaryDirectory() as td:
        meta = dict(opts)
        for key, p in (("img", png), ("base", base)):
            if not p:
                continue
            im = Image.open(p).convert("RGB")
            if crop:
                x, y, cw, ch = crop
                im = im.crop((x, y, x + cw, y + ch))
            raw = os.path.join(td, key + ".raw")
            open(raw, "wb").write(im.tobytes())
            meta[key] = raw
            meta["w"], meta["h"] = im.size
        return call_worker(td, meta)


def call_worker(td, meta):
    mp = os.path.join(td, "meta.json")
    json.dump(meta, open(mp, "w"))
    r = subprocess.run([BLENDER_PY, "-I", os.path.abspath(__file__), "--worker", mp],
                       capture_output=True, text=True)
    if r.returncode != 0:
        sys.stderr.write(r.stderr)
        raise SystemExit("worker fallo (Python numpy: " + BLENDER_PY + ")")
    return json.loads(r.stdout)


def run_series(series_dir, frames, skip, fps, crop, base, opts):
    """Lee SOLO los `frames` PNG pedidos (orden por nombre, tras `skip`). Aborta si hay menos."""
    from PIL import Image
    files = sorted(f for f in os.listdir(series_dir) if f.lower().endswith(".png"))[skip:skip + frames]
    if len(files) < frames:
        raise SystemExit("faltan fotogramas: %d pedidos, %d disponibles tras --skip %d" % (frames, len(files), skip))
    with tempfile.TemporaryDirectory() as td:
        meta = dict(opts)
        meta.update({"fps": fps, "frames": []})

        def dump(path, key):
            im = Image.open(path).convert("RGB")
            if crop:
                x, y, cw, ch = crop
                im = im.crop((x, y, x + cw, y + ch))
            raw = os.path.join(td, key + ".raw")
            open(raw, "wb").write(im.tobytes())
            if "w" in meta and (meta["w"], meta["h"]) != im.size:
                raise SystemExit("tamano distinto en " + key)
            meta["w"], meta["h"] = im.size
            return raw
        for i, f in enumerate(files):
            meta["frames"].append(dump(os.path.join(series_dir, f), "f%04d" % i))
        if base:
            meta["base"] = dump(base, "base")
        return call_worker(td, meta)


EYES_JSON = os.path.normpath(os.path.join(HERE, "..", "..", "..", "game", "data", "orox", "orox_eyes.json"))


def resolve_f0(state, expect_hz):
    """f0 de P5: --expect-hz manda; si no, breath_hz del estado en orox_eyes.json."""
    if expect_hz is not None:
        return expect_hz
    st = json.load(open(EYES_JSON, encoding="utf-8"))["states"]
    if state not in st:
        raise SystemExit("estado desconocido %r; hay: %s" % (state, ", ".join(sorted(st))))
    return float(st[state]["breath_hz"])


def resolve_frames(f0, frames):
    """f0 < 0,3 Hz pide 85 fotogramas a 10 fps (>= 2 periodos, T-265). -> (frames, avisos)."""
    slow = f0 < SER["slow_hz"]
    if frames is None:
        return (SER["frames_slow"] if slow else SER["frames_fast"]), []
    if slow and frames < SER["frames_slow"]:
        return frames, ["f0 %.3f Hz < %.1f: %d fotogramas a 10 fps son %.1f periodos; se piden %d (2 periodos), "
                        "el ajuste de frecuencia no es fiable" % (f0, SER["slow_hz"], frames, frames / 10.0 * f0,
                                                                   SER["frames_slow"])]
    return frames, []


def selftest():
    """Imagen sintetica T-247 §6 y contraste con cvd_check.simulate. Devuelve 0 si todo cuadra."""
    from PIL import Image, ImageDraw
    sys.path.insert(0, HERE)
    import cvd_check
    ok = True
    with tempfile.TemporaryDirectory() as td:
        def make(path, eye, glyph):
            im = Image.new("RGB", (200, 100), "#050505")
            d = ImageDraw.Draw(im)
            if glyph:
                d.rectangle([120, 30, 139, 69], fill="#6B2DFF")  # 20x40
            if eye:
                d.ellipse([50 - 6, 50 - 6, 50 + 6, 50 + 6], fill="#2A78FF")
                d.ellipse([50 - 2, 50 - 2, 50 + 2, 50 + 2], fill="#FFFFFF")
            im.save(path)
        a, b = os.path.join(td, "a.png"), os.path.join(td, "b.png")
        make(a, True, True)
        make(b, False, True)
        for label, base in (("sin_base", None), ("con_base", b)):
            r = run(a, base, None, {"eye": [50, 50], "glyph": [130, 50], "eye_roi": 20, "glyph_roi": 40,
                                    "glyph_aspect": None, "eye_dist": None, "eye_tol": 0, "vienot": False, "auto": False})
            for vis in ("norm", "deut", "prot"):
                v = r["visions"][vis]
                e, g = v["eye"]["eyes"][0], v["glyph"]
                want = cvd_check.simulate("#6B2DFF", vis)[0]
                tests = {
                    "glifo L* vs cvd_check": abs(g["L_median"] - want) <= 0.5,
                    "aspecto glifo 2,0": abs(g["h_over_w"] - 2.0) < 0.01,
                    "area glifo 800": g["area"] == 800,
                    "aspecto ojo ~1": 0.9 <= e["w_over_h"] <= 1.1,
                    "ratio ojo/glifo 0,14-0,17 (falla; Pillow dibuja r=6,5: 129 px, no 113)": 0.12 <= e["area_ratio_vs_glyph"] <= 0.17
                    and v["checks"]["E8_escala"] is False,
                    "nucleo L* ~100": e["core_L"] >= 99,
                }
                for k, t in tests.items():
                    ok &= t
                    print(("OK   " if t else "FALLA"), label, vis, k)
                print("     ", label, vis, "glifo L*", g["L_median"], "cvd_check", round(want, 2),
                      "ojo area", e["area"], "ratio", e["area_ratio_vs_glyph"])
    for hexc, vis in (("#6B2DFF", "deut"), ("#1A6EFF", "deut")):
        print("cvd_check", hexc, vis, "L*", round(cvd_check.simulate(hexc, vis)[0], 2))
    ok &= selftest_series()
    return 0 if ok else 1


def selftest_series():
    """T-258: series sinteticas. Pulso valido pasa; halo constante falla P1; glifo movil falla P3;
    dos tiradas = mismo JSON (reentrada). Tolerancias a mano (L-247): rangos, no cuentas exactas."""
    import math
    from PIL import Image, ImageDraw
    n, fps, f0 = 45, 10.0, 1.0 / 3.0
    opts = {"eye": [50, 50], "glyph": [130, 50], "eye_roi": 20, "glyph_roi": 40, "eye_dist": None, "eye_tol": 0,
            "vienot": False, "auto": False, "expect_hz": f0}

    def make_series(d, halo_k, glyph_k, n=n, r=10):
        for i in range(n):
            t = i / fps
            k, gk = halo_k(t), glyph_k(t)
            im = Image.new("RGB", (200, 100), "#050505")
            dr = ImageDraw.Draw(im)
            dr.rectangle([120, 30, 139, 69], fill=tuple(int(round(c * gk)) for c in (0x6B, 0x2D, 0xFF)))
            dr.ellipse([50 - r, 50 - r, 50 + r, 50 + r], fill=tuple(int(round(c * k)) for c in (0x2A, 0x78, 0xFF)))  # halo
            dr.ellipse([48, 48, 52, 52], fill="#FFFFFF")
            im.save(os.path.join(d, "f%04d.png" % i))
    sin = lambda t: math.sin(2 * math.pi * f0 * t)
    cases = {
        # T-269: halo en L* ~18-24 (p90), dentro de P9/P10 en las tres visiones (prot sube ~2,5 L*)
        "pulso valido": (lambda t: 0.40 + 0.055 * sin(t), lambda t: 1.0),
        "halo constante": (lambda t: 0.40, lambda t: 1.0),
        "glifo se mueve": (lambda t: 0.40 + 0.055 * sin(t), lambda t: 0.88 + 0.12 * sin(t)),
    }
    ok = True
    out = {}
    with tempfile.TemporaryDirectory() as td:
        for name, (hk, gk) in cases.items():
            d = os.path.join(td, name.replace(" ", "_"))
            os.mkdir(d)
            make_series(d, hk, gk)
            r1 = run_series(d, n, 0, fps, None, None, opts)
            r2 = run_series(d, n, 0, fps, None, None, opts)
            out[name] = r1
            ok &= (json.dumps(r1, sort_keys=True) == json.dumps(r2, sort_keys=True))
            print(("OK   " if r1 == r2 else "FALLA"), "series", name, "reentrada: mismo JSON")
        # lee solo los N pedidos: 60 PNG, pide 45 con skip 5 -> 45 y no falla
        v = out["pulso valido"]["visions"]
        for vis in ("norm", "deut", "prot"):
            c = v[vis]["checks"]
            st = v[vis]["stats"]
            tests = {"todos los P pasan": all(c.values()),
                     "A_halo en rango 4-10 (p90)": 4.0 <= st["halo"]["A_pp"] <= 10.0,
                     "A_glifo 0": st["glyph"]["A_pp"] <= 0.01,
                     "f_fit ~0,33": abs(st["halo"]["f_fit"] - f0) <= 0.03,
                     "R2 >= 0,9": st["halo"]["R2"] >= 0.9}
            for k, t in tests.items():
                ok &= t
                print(("OK   " if t else "FALLA"), "series pulso valido", vis, k)
            print("     ", vis, "A_halo", st["halo"]["A_pp"], "A_fit", st["halo"]["A_fit"], "worst", v[vis]["worst"])
        t = out["pulso valido"]["control_core_cvd"]["ok"]
        ok &= t
        print(("OK   " if t else "FALLA"), "series control nucleo igual en norm/deut/prot")
        for name, key, vis_list in (("halo constante", "P1_halo_amplitud", ("norm", "deut", "prot")),
                                    ("glifo se mueve", "P3_glifo_quieto", ("norm", "deut", "prot"))):
            for vis in vis_list:
                t = out[name]["visions"][vis]["checks"][key] is False
                ok &= t
                print(("OK   " if t else "FALLA"), "series", name, vis, key, "debe fallar")
        ok &= selftest_t269(td, make_series, sin, opts, fps)
        # N pedidos de una carpeta con mas PNG
        d = os.path.join(td, "pulso_valido")
        extra = Image.open(os.path.join(d, "f0000.png"))
        for j in range(n, n + 5):
            extra.save(os.path.join(d, "f%04d.png" % j))
        r3 = run_series(d, n, 0, fps, None, None, opts)
        t = json.dumps(r3, sort_keys=True) == json.dumps(out["pulso valido"], sort_keys=True)
        ok &= t
        print(("OK   " if t else "FALLA"), "series lee solo N pedidos (ignora PNG extra)")
        try:
            run_series(d, n + 10, 0, fps, None, None, opts)
            t = False
        except SystemExit:
            t = True
        ok &= t
        print(("OK   " if t else "FALLA"), "series aborta si faltan fotogramas")
    return ok


def selftest_t269(td, make_series, sin, opts, fps):
    """T-269 (umbrales de T-265): halo p90 r=6, halo L* 28 (P9), f0 0,25 con 85 fotogramas, limites de cada check."""
    import math
    ok = True

    def say(t, msg):
        print(("OK   " if t else "FALLA"), msg)
        return t
    # --- halo r=6: la mediana del anillo no lo ve, el p90 si
    d = os.path.join(td, "r6")
    os.mkdir(d)
    make_series(d, lambda t: 0.40 + 0.055 * sin(t), lambda t: 1.0, r=6)
    r = run_series(d, 45, 0, fps, None, None, opts)
    for vis in ("norm", "deut", "prot"):
        v = r["visions"][vis]
        med = v["series"]["ring_L_median"]
        t = v["checks"]["P1_halo_amplitud"] and (max(med) - min(med)) < 1.0
        ok &= say(t, "T-269 halo r=6 %s: P1 pasa por p90 (A %.2f) y la mediana no ve el halo (dif %.2f)"
                  % (vis, v["stats"]["halo"]["A_pp"], max(med) - min(med)))
    # --- halo con pico L* 28: P9 falla
    d = os.path.join(td, "l28")
    os.mkdir(d)
    make_series(d, lambda t: 0.50 + 0.03 * sin(t), lambda t: 1.0)
    r = run_series(d, 45, 0, fps, None, None, opts)
    v = r["visions"]["norm"]
    t = 27.4 <= v["worst"]["halo_max"] <= 29.0 and v["checks"]["P9_tope_mascara"] is False
    ok &= say(t, "T-269 halo L* ~28 (halo_max %.2f): P9 falla" % v["worst"]["halo_max"])
    # --- f0 = 0,25 (idle del JSON) con 85 fotogramas
    f_idle = resolve_f0("idle", None)
    ok &= say(f_idle == 0.25 and resolve_f0("walk", None) == 0.30 and resolve_f0("idle", 0.4) == 0.4,
              "T-269 --state: idle 0,25, walk 0,30, --expect-hz pisa")
    fr, w = resolve_frames(f_idle, None)
    fr2, w2 = resolve_frames(f_idle, 45)
    fr3, w3 = resolve_frames(1 / 3.0, None)
    ok &= say(fr == 85 and not w and fr2 == 45 and len(w2) == 1 and fr3 == 45 and not w3,
              "T-269 f0<0,3: 85 fotogramas por defecto y aviso si pides menos")
    d = os.path.join(td, "idle85")
    os.mkdir(d)
    s25 = lambda t: math.sin(2 * math.pi * 0.25 * t)
    make_series(d, lambda t: 0.40 + 0.055 * s25(t), lambda t: 1.0, n=85)
    o = dict(opts)
    o["expect_hz"] = f_idle
    r = run_series(d, 85, 0, fps, None, None, o)
    for vis in ("norm", "deut", "prot"):
        v = r["visions"][vis]
        t = all(v["checks"].values()) and abs(v["stats"]["halo"]["f_fit"] - 0.25) <= 0.03
        ok &= say(t, "T-269 f0 0,25 x 85 fotogramas %s: todos los P pasan (f_fit %.2f)" % (vis, v["stats"]["halo"]["f_fit"]))
    # --- limites de cada check que cambia (funcion pura) y cruce P1/P3/P4
    th = dict(SER)
    base = dict(th=th, f0=0.25, pmin=4.0, a_halo=6.0, a_glyph=0.0, f_fit=0.25, core_min=100.0,
                halo_max=25.0, halo_min=18.0, drop_min=70.0, e8_all=True)

    def chk(**kw):
        a = dict(base)
        a.update(kw)
        return series_checks(**a)
    cases = [
        ("P1 cvd 4,0 pasa", dict(a_halo=4.0, a_glyph=1.0), "P1_halo_amplitud", True),
        ("P1 cvd 3,99 falla", dict(a_halo=3.99), "P1_halo_amplitud", False),
        ("P1 norm 5,0 pasa", dict(a_halo=5.0, pmin=5.0), "P1_halo_amplitud", True),
        ("P1 10,0 pasa", dict(a_halo=10.0), "P1_halo_amplitud", True),
        ("P1 10,01 falla", dict(a_halo=10.01), "P1_halo_amplitud", False),
        ("P3 1,0 pasa", dict(a_glyph=1.0), "P3_glifo_quieto", True),
        ("P3 1,01 falla", dict(a_glyph=1.01), "P3_glifo_quieto", False),
        ("P4 cruce A=4,0 g=1,0 (3,0) pasa", dict(a_halo=4.0, a_glyph=1.0), "P4_separacion", True),
        ("P4 cruce A=5,0 g=1,0 (4,0) pasa", dict(a_halo=5.0, a_glyph=1.0, pmin=5.0), "P4_separacion", True),
        ("P4 2,9 falla (A=3,9 g=1,0)", dict(a_halo=3.9, a_glyph=1.0), "P4_separacion", False),
        ("P5 f0 +0,03 pasa", dict(f_fit=0.28), "P5_frecuencia", True),
        ("P5 f0 -0,03 pasa", dict(f_fit=0.22), "P5_frecuencia", True),
        ("P5 f0 +0,04 falla", dict(f_fit=0.29), "P5_frecuencia", False),
        ("P5 walk 0,30 contra f0 0,333 ya no es el criterio (f0 0,30 pasa)", dict(f0=0.30, f_fit=0.30), "P5_frecuencia", True),
        ("P8 halo 28 con nucleo 88 pasa", dict(core_min=88.0, halo_max=28.0), "P8_halo_vs_nucleo", True),
        ("P8 halo 28,1 con nucleo 88 falla", dict(core_min=88.0, halo_max=28.1), "P8_halo_vs_nucleo", False),
        ("P9 27,0 pasa", dict(halo_max=27.0), "P9_tope_mascara", True),
        ("P9 27,01 falla", dict(halo_max=27.01), "P9_tope_mascara", False),
        ("P9 28 falla", dict(halo_max=28.0), "P9_tope_mascara", False),
        ("P10 15,0 pasa", dict(halo_min=15.0), "P10_suelo_visible", True),
        ("P10 14,99 falla", dict(halo_min=14.99), "P10_suelo_visible", False),
    ]
    for label, kw, key, want in cases:
        ok &= say(chk(**kw)[key] is want, "T-269 limite " + label)
    return ok


def main():
    if "--worker" in sys.argv:
        meta = json.load(open(sys.argv[sys.argv.index("--worker") + 1]))
        print(json.dumps(worker_series(meta) if "frames" in meta else worker(meta), sort_keys=True, indent=1))
        return 0
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("png", nargs="?")
    ap.add_argument("--base")
    ap.add_argument("--eye")
    ap.add_argument("--glyph")
    ap.add_argument("--crop")
    ap.add_argument("--eye-roi", type=int, default=30)
    ap.add_argument("--glyph-roi", type=int, default=60)
    ap.add_argument("--glyph-join", type=int, default=0, help="px: une los cubos LED del glifo (T-244.3)")
    ap.add_argument("--core-min", type=float, help="diagnostico: pisa el umbral L* del nucleo (oficial 85)")
    ap.add_argument("--mask-L", type=float, dest="mask_L", help="pisa la mascara L* del ojo/glifo (oficial 30)")
    ap.add_argument("--v350", action="store_true", help="D-047: nucleo>=77, nucleo-glifo>=5, anillo<=28, mascara 65, sin caida ni h/w")
    ap.add_argument("--glyph-area-mask", type=float, dest="glyph_area_mask",
                    help="L* del area lit del glifo en el denominador de la escala (spec 3.5: 30; por defecto 30 con --v350)")
    ap.add_argument("--eye-dist", type=float)
    ap.add_argument("--eye-tol", type=float, default=3.0)
    ap.add_argument("--vienot", action="store_true")
    ap.add_argument("--auto", action="store_true")
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--series", help="carpeta con PNG ordenables por nombre (modo pulso)")
    ap.add_argument("--frames", type=int)
    ap.add_argument("--state", default="idle", help="estado de orox_eyes.json cuyo breath_hz es f0 (idle)")
    ap.add_argument("--skip", type=int, default=0)
    ap.add_argument("--fps", type=float, default=10.0)
    ap.add_argument("--expect-hz", type=float, help="pisa el breath_hz del --state")
    ap.add_argument("--pulse-min", type=float)
    ap.add_argument("--pulse-min-cvd", type=float)
    ap.add_argument("--pulse-max", type=float)
    ap.add_argument("--glyph-max", type=float)
    ap.add_argument("--ret-min", type=float)
    ap.add_argument("--core-floor", type=float)
    ap.add_argument("--halo-max", type=float)
    ap.add_argument("--halo-min", type=float)
    ap.add_argument("--out")
    a = ap.parse_args()
    if a.selftest:
        return selftest()
    if a.series:
        if not (a.eye and a.glyph and a.crop):
            ap.error("--series exige --eye, --glyph y --crop")
        pair = lambda s: [int(float(t)) for t in s.split(",")]
        f0 = resolve_f0(a.state, a.expect_hz)
        frames, warns = resolve_frames(f0, a.frames)
        for w in warns:
            sys.stderr.write("AVISO: " + w + "\n")
        opts = {"eye": pair(a.eye), "glyph": pair(a.glyph), "eye_roi": a.eye_roi, "glyph_roi": a.glyph_roi,
                "glyph_join": a.glyph_join, "core_min": a.core_min, "eye_dist": a.eye_dist, "eye_tol": a.eye_tol, "vienot": a.vienot, "auto": False,
                "expect_hz": f0,
                "thr": {"pulse_min": a.pulse_min, "pulse_min_cvd": a.pulse_min_cvd, "pulse_max": a.pulse_max,
                        "glyph_max": a.glyph_max, "ret_min": a.ret_min, "core_floor": a.core_floor,
                        "halo_max": a.halo_max, "halo_min": a.halo_min}}
        res = run_series(a.series, frames, a.skip, a.fps, pair(a.crop), a.base, opts)
        res["warnings"] = warns
        txt = json.dumps(res, sort_keys=True, indent=1)
        if a.out:
            open(a.out, "w", encoding="utf-8", newline="\n").write(txt + "\n")
        print(txt)
        bad = (not res["control_core_cvd"]["ok"]) or any(
            x is False for v in res["visions"].values() for x in v["checks"].values())
        return 1 if bad else 0
    if not a.png or (not a.auto and not (a.eye and a.glyph)):
        ap.error("hace falta png y (--eye y --glyph) o --auto")
    pair = lambda s: [int(float(t)) for t in s.split(",")]
    if a.v350:
        a.mask_L = a.mask_L if a.mask_L is not None else V350["mask_L"]
        a.core_min = a.core_min if a.core_min is not None else V350["core_min"]
        a.glyph_area_mask = a.glyph_area_mask if a.glyph_area_mask is not None else V350["glyph_area_mask"]
    opts = {"eye": pair(a.eye) if a.eye else None, "glyph": pair(a.glyph) if a.glyph else None,
            "eye_roi": a.eye_roi, "glyph_roi": a.glyph_roi, "glyph_join": a.glyph_join, "core_min": a.core_min, "eye_dist": a.eye_dist, "eye_tol": a.eye_tol,
            "mask_L": a.mask_L, "glyph_area_mask": a.glyph_area_mask, "v350": a.v350, "vienot": a.vienot, "auto": a.auto}
    res = run(a.png, a.base, pair(a.crop) if a.crop else None, opts)
    txt = json.dumps(res, sort_keys=True, indent=1)
    if a.out:
        open(a.out, "w", encoding="utf-8", newline="\n").write(txt + "\n")
    print(txt)
    bad = any(v.get("checks") and any(x is False for x in v["checks"].values()) for v in res["visions"].values())
    return 1 if (bad and not a.auto) else 0


if __name__ == "__main__":
    sys.exit(main())
