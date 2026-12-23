#!/usr/bin/env python3
"""T-586: analizador del CSV de tools/godot/frame_recorder.gd (T-581) para QA.

Uso:
  python tools/pipeline/analyze_frames.py <csv> [--json] [--slow 0.65] [--fast 1.25] [--tol 5]
         [--dt-factor 2.0] [--settle 0.25] [--eps 0.05] [--max-accel90 S] [--max-brake S]
         [--max-accel90-slow S] [--max-accel90-fast S] [--max-brake-slow S] [--max-brake-fast S]
         [--max-brake-dist-slow M] [--max-brake-dist-fast M] [--allow-gaps]
  python tools/pipeline/analyze_frames.py --make-synthetic <salida.csv> [--gap]
         [--accel-slow A] [--accel-fast A] [--decel-slow A] [--decel-fast A]   (m/s2; def. 20/20/30/30)

Columnas: time_s,frame,pos_x,pos_y,pos_z,vel_x,vel_y,vel_z,speed_h,gear,fast,phase,fps

Mide:
  - velocidad horizontal estable por marcha (mediana de speed_h tras --settle s de asentamiento) contra
    la spec V.3 [v2.0.6] (slow 0.65, fast 1.25 m/s), tolerancia --tol % -> PASA/FALLA por marcha;
    marcha sin datos = SIN_DATOS (no falla);
  - por tramo de movimiento (parado -> parado): tiempo hasta el 90 % de su velocidad de crucero y
    tiempo/distancia de frenazo hasta parar (speed_h <= --eps). Si se dan --max-accel90 / --max-brake
    (s) compara y marca FALLA; los flags -slow/-fast (T-590, V.3 [v2.0.8]) se aplican solo a los tramos de
    su marcha (la del pico de velocidad del tramo) y, si faltan, cae al generico. --max-brake-dist-slow/fast
    (m) limita la distancia de frenazo. Sin ningun umbral aplicable el tramo solo informa;
  - integridad: saltos de frame (frame no consecutivo), frames repetidos o hacia atras, dt anomalos
    (dt > dt-factor x mediana o <= 0). Cualquier hallazgo = FALLA salvo --allow-gaps;
  - tiempo por phase (suma de dt);
  - fps: se ignora si vale 1 en todas las filas (headless).
Codigo de salida: 0 PASA, 1 FALLA, 2 error de entrada. Solo biblioteca estandar.
"""
import argparse
import csv
import json
import math
import statistics
import sys

COLS = ["time_s", "frame", "pos_x", "pos_y", "pos_z", "vel_x", "vel_y", "vel_z",
        "speed_h", "gear", "fast", "phase", "fps"]


def load(path):
    rows = []
    with open(path, newline="", encoding="utf-8") as f:
        rd = csv.DictReader(f)
        miss = [c for c in COLS if c not in (rd.fieldnames or [])]
        if miss:
            raise ValueError("faltan columnas: " + ",".join(miss))
        for r in rd:
            try:
                rows.append({
                    "t": float(r["time_s"]), "frame": int(r["frame"]),
                    "x": float(r["pos_x"]), "z": float(r["pos_z"]),
                    "v": float(r["speed_h"]), "gear": r["gear"].strip(),
                    "phase": r["phase"].strip(), "fps": float(r["fps"]),
                })
            except ValueError as e:
                raise ValueError("fila %d ilegible: %s" % (len(rows) + 2, e))
    if len(rows) < 2:
        raise ValueError("menos de 2 filas")
    return rows


def integrity(rows, dt_factor):
    dts = [rows[i + 1]["t"] - rows[i]["t"] for i in range(len(rows) - 1)]
    med = statistics.median(d for d in dts if d > 0) if any(d > 0 for d in dts) else 0.0
    gaps, back, odt = [], [], []
    for i in range(len(rows) - 1):
        df = rows[i + 1]["frame"] - rows[i]["frame"]
        if df > 1:
            gaps.append({"row": i + 2, "frame_from": rows[i]["frame"], "frame_to": rows[i + 1]["frame"],
                         "missing": df - 1, "time_s": round(rows[i]["t"], 4)})
        elif df <= 0:
            back.append({"row": i + 2, "frame": rows[i + 1]["frame"], "time_s": round(rows[i]["t"], 4)})
        d = dts[i]
        if d <= 0 or (med > 0 and d > dt_factor * med):
            odt.append({"row": i + 2, "dt": round(d, 5), "time_s": round(rows[i]["t"], 4)})
    return {"rows": len(rows), "duration_s": round(rows[-1]["t"] - rows[0]["t"], 4),
            "dt_median_s": round(med, 5), "dt_max_s": round(max(dts), 5),
            "frame_gaps": gaps, "frame_regressions": back, "dt_anomalies": odt,
            "ok": not (gaps or back or odt)}, dts, med


def gear_stable(rows, gear, target, tol_pct, settle, eps):
    """Mediana de speed_h en la meseta de la marcha: filas de esa marcha con v >= 0.8*target,
    sin los primeros `settle` s de cada racha continua."""
    vals, runs = [], 0
    run_start = None
    prev = None
    for r in rows:
        ok = r["gear"] == gear and r["v"] >= 0.8 * target
        if ok:
            if prev is None or not prev:
                run_start = r["t"]
                runs += 1
            if r["t"] - run_start >= settle:
                vals.append(r["v"])
        prev = ok
    out = {"target_mps": target, "tol_pct": tol_pct}
    if len(vals) < 5:
        out.update(status="SIN_DATOS", samples=len(vals))
        return out
    med = statistics.median(vals)
    err = (med - target) / target * 100.0
    out.update(status="PASA" if abs(err) <= tol_pct else "FALLA", samples=len(vals), runs=runs,
               median_mps=round(med, 4), mean_mps=round(statistics.fmean(vals), 4),
               min_mps=round(min(vals), 4), max_mps=round(max(vals), 4),
               stdev_mps=round(statistics.pstdev(vals), 5), error_pct=round(err, 2))
    return out


def segments(rows, eps, dts, med):
    """Tramos parado -> movimiento -> parado. Cada uno con aceleracion al 90 % y frenazo."""
    segs, i, n = [], 0, len(rows)
    while i < n:
        if rows[i]["v"] > eps and (i == 0 or rows[i - 1]["v"] <= eps):
            s = i
            e = s
            while e < n and rows[e]["v"] > eps:
                e += 1
            ended = e < n  # llega a parar dentro del CSV
            seg = rows[s:e]
            vs = sorted(r["v"] for r in seg)
            cruise = vs[min(len(vs) - 1, int(0.95 * len(vs)))]
            if cruise >= 0.2:
                t0 = rows[s - 1]["t"] if s > 0 else rows[s]["t"]  # ultima fila parada
                k = next((j for j in range(s, e) if rows[j]["v"] >= 0.9 * cruise), None)
                gear = max(seg, key=lambda r: r["v"])["gear"]
                d = {"start_time_s": round(t0, 4), "gear": gear, "cruise_mps": round(cruise, 4),
                     "accel90_s": round(rows[k]["t"] - t0, 4) if k is not None else None}
                if ended:
                    last_fast = max(j for j in range(s, e) if rows[j]["v"] >= 0.9 * cruise)
                    dist = sum(math.hypot(rows[j + 1]["x"] - rows[j]["x"], rows[j + 1]["z"] - rows[j]["z"])
                               for j in range(last_fast, e))
                    d.update(brake_s=round(rows[e]["t"] - rows[last_fast]["t"], 4),
                             brake_dist_m=round(dist, 4))
                else:
                    d.update(brake_s=None, brake_dist_m=None, note="no llega a parar en el CSV")
                segs.append(d)
            i = e
        else:
            i += 1
    return segs


def phases(rows, dts, med):
    acc = {}
    for i, r in enumerate(rows):
        d = dts[i] if i < len(dts) else med
        if d <= 0:
            d = med
        acc[r["phase"]] = acc.get(r["phase"], 0.0) + d
    tot = sum(acc.values()) or 1.0
    return {k: {"time_s": round(v, 4), "pct": round(v / tot * 100, 1)} for k, v in acc.items()}


EPS_T = 1e-6  # tolerancia de redondeo al comparar con el umbral (los valores se redondean a 4 decimales)


def _thr(a, name, gear):
    """Umbral por marcha (max_<name>_slow/fast) con caida al generico max_<name>."""
    v = getattr(a, name + "_" + gear, None) if gear else None
    return v if v is not None else getattr(a, name)


def analyze(rows, a):
    integ, dts, med = integrity(rows, a.dt_factor)
    gears = {g: gear_stable(rows, g, tgt, a.tol, a.settle, a.eps)
             for g, tgt in (("slow", a.slow), ("fast", a.fast))}
    segs = segments(rows, a.eps, dts, med)
    for s in segs:
        s["status"] = "INFO"
        bad = []
        g = s["gear"] if s["gear"] in ("slow", "fast") else None
        lim_a = _thr(a, "max_accel90", g)
        lim_b = _thr(a, "max_brake", g)
        lim_d = getattr(a, "max_brake_dist_" + g, None) if g else None
        s["limits"] = {"accel90_s": lim_a, "brake_s": lim_b, "brake_dist_m": lim_d}
        if lim_a is not None and s["accel90_s"] is not None and s["accel90_s"] > lim_a + EPS_T:
            bad.append("accel90")
        if lim_b is not None and s.get("brake_s") is not None and s["brake_s"] > lim_b + EPS_T:
            bad.append("brake")
        if lim_d is not None and s.get("brake_dist_m") is not None and s["brake_dist_m"] > lim_d + EPS_T:
            bad.append("brake_dist")
        if bad:
            s["status"], s["failed"] = "FALLA", bad
        elif lim_a is not None or lim_b is not None or lim_d is not None:
            s["status"] = "PASA"
    fps_vals = [r["fps"] for r in rows]
    fps = {"ignored": all(v == 1 for v in fps_vals)}
    if not fps["ignored"]:
        fps.update(mean=round(statistics.fmean(fps_vals), 1), min=min(fps_vals))
    fails = [g for g, d in gears.items() if d["status"] == "FALLA"]
    fails += [("tramo@%.2fs" % s["start_time_s"]) for s in segs if s["status"] == "FALLA"]
    if not integ["ok"] and not a.allow_gaps:
        fails.append("integridad")
    return {"verdict": "FALLA" if fails else "PASA", "failed": fails, "gears": gears,
            "integrity": integ, "segments": segs, "phases": phases(rows, dts, med), "fps": fps}


def report(res):
    p = print
    p("VEREDICTO: %s%s" % (res["verdict"], "  (" + ", ".join(res["failed"]) + ")" if res["failed"] else ""))
    p("\n== Marchas (velocidad horizontal estable) ==")
    for g, d in res["gears"].items():
        if d["status"] == "SIN_DATOS":
            p("  %-4s SIN_DATOS (%d muestras estables)  objetivo %.2f m/s" % (g, d["samples"], d["target_mps"]))
        else:
            p("  %-4s %-5s mediana %.3f m/s  objetivo %.2f +-%g%%  error %+.2f%%  (n=%d, min %.3f, max %.3f, sd %.4f)"
              % (g, d["status"], d["median_mps"], d["target_mps"], d["tol_pct"], d["error_pct"],
                 d["samples"], d["min_mps"], d["max_mps"], d["stdev_mps"]))
    p("\n== Aceleracion y frenazo por tramo ==")
    if not res["segments"]:
        p("  (ningun tramo parado->movimiento)")
    for s in res["segments"]:
        b = ("frenazo %.3f s, %.4f m" % (s["brake_s"], s["brake_dist_m"])) if s.get("brake_s") is not None \
            else "frenazo: " + s.get("note", "n/d")
        a90 = "%.3f s" % s["accel90_s"] if s["accel90_s"] is not None else "n/d"
        p("  t=%.2fs %-4s crucero %.3f m/s  90%% en %s  %s  [%s]" % (
            s["start_time_s"], s["gear"], s["cruise_mps"], a90, b, s["status"]))
    i = res["integrity"]
    p("\n== Integridad ==  %s" % ("OK" if i["ok"] else "HALLAZGOS"))
    p("  filas %d, duracion %.3f s, dt mediana %.5f s, dt max %.5f s" % (
        i["rows"], i["duration_s"], i["dt_median_s"], i["dt_max_s"]))
    for g in i["frame_gaps"]:
        p("  HUECO fila %d: frame %d -> %d (faltan %d) en t=%.3f" % (
            g["row"], g["frame_from"], g["frame_to"], g["missing"], g["time_s"]))
    for g in i["frame_regressions"]:
        p("  FRAME REPETIDO/ATRAS fila %d (frame %d) en t=%.3f" % (g["row"], g["frame"], g["time_s"]))
    for g in i["dt_anomalies"]:
        p("  DT ANOMALO fila %d: %.5f s en t=%.3f" % (g["row"], g["dt"], g["time_s"]))
    p("\n== Tiempo por phase ==")
    for k, v in res["phases"].items():
        p("  %-12s %8.3f s  %5.1f%%" % (k, v["time_s"], v["pct"]))
    f = res["fps"]
    p("\nfps: " + ("ignorado (todo 1, headless)" if f["ignored"] else "media %.1f, min %g" % (f["mean"], f["min"])))


def make_synthetic(out, gap, acc=None, dec=None):
    """60 fps: parado 0.5 s, slow 0.65 (acel 6.5 m/s2) 2 s, frenazo 30 m/s2, fast 1.25 2 s, frenazo."""
    acc = dict({"slow": 20.0, "fast": 20.0}, **(acc or {}))
    dec = dict({"slow": 30.0, "fast": 30.0}, **(dec or {}))
    dt = 1 / 60
    rows, t, frame, x, v = [], 0.0, 100, 0.0, 0.0
    plan = [("rest", 0.5, 0.0, "slow"), ("run", 2.0, 0.65, "slow"), ("rest", 0.4, 0.0, "slow"),
            ("run", 2.0, 1.25, "fast"), ("rest", 0.4, 0.0, "fast")]
    for _, dur, tgt, gear in plan:
        for _ in range(int(dur / dt)):
            a = acc[gear] if tgt > v else dec[gear]
            v = min(tgt, v + a * dt) if tgt > v else max(tgt, v - a * dt)
            x += v * dt
            rows.append((t, frame, x, v, gear, 1 if gear == "fast" else 0, "PLAYING"))
            t += dt
            frame += 1
            if gap and len(rows) == 150:
                frame += 4  # 4 frames perdidos
            if gap and len(rows) == 300:
                t += 0.12  # dt anomalo
    with open(out, "w", newline="", encoding="utf-8") as f:
        f.write(",".join(COLS) + "\n")
        for (t, fr, x, v, g, fa, ph) in rows:
            f.write("%.4f,%d,%.4f,0.0000,0.0000,%.4f,0.0000,0.0000,%.4f,%s,%d,%s,1\n" % (
                t, fr, x, v, v, g, fa, ph))
    print("sintetico: %d filas -> %s" % (len(rows), out))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("csv", nargs="?")
    ap.add_argument("--json", action="store_true", help="salida JSON en vez de texto")
    ap.add_argument("--slow", type=float, default=0.65, help="m/s objetivo slow (V.3 v2.0.6)")
    ap.add_argument("--fast", type=float, default=1.25, help="m/s objetivo fast (V.3 v2.0.6)")
    ap.add_argument("--tol", type=float, default=5.0, help="tolerancia %% (5)")
    ap.add_argument("--dt-factor", type=float, default=2.0, help="dt anomalo si > factor x mediana (2)")
    ap.add_argument("--settle", type=float, default=0.25, help="s a ignorar al inicio de cada meseta")
    ap.add_argument("--eps", type=float, default=0.05, help="m/s bajo el cual se considera parado")
    ap.add_argument("--max-accel90", type=float, default=None, help="s maximos hasta el 90%% (opcional)")
    ap.add_argument("--max-brake", type=float, default=None, help="s maximos de frenazo (opcional)")
    for g in ("slow", "fast"):
        ap.add_argument("--max-accel90-" + g, type=float, default=None, help="s max hasta el 90%% en " + g)
        ap.add_argument("--max-brake-" + g, type=float, default=None, help="s max de frenazo en " + g)
        ap.add_argument("--max-brake-dist-" + g, type=float, default=None, help="m max de frenazo en " + g)
        ap.add_argument("--accel-" + g, type=float, default=None, help="con --make-synthetic: m/s2 de arranque")
        ap.add_argument("--decel-" + g, type=float, default=None, help="con --make-synthetic: m/s2 de frenazo")
    ap.add_argument("--allow-gaps", action="store_true", help="huecos/dt anomalos no hacen FALLA")
    ap.add_argument("--make-synthetic", metavar="OUT", help="genera un CSV de prueba y sale")
    ap.add_argument("--gap", action="store_true", help="con --make-synthetic: mete huecos y un dt anomalo")
    a = ap.parse_args()
    if a.make_synthetic:
        make_synthetic(a.make_synthetic, a.gap,
                       {g: getattr(a, "accel_" + g) for g in ("slow", "fast") if getattr(a, "accel_" + g)},
                       {g: getattr(a, "decel_" + g) for g in ("slow", "fast") if getattr(a, "decel_" + g)})
        return 0
    if not a.csv:
        ap.error("falta el CSV")
    try:
        rows = load(a.csv)
    except (OSError, ValueError) as e:
        print("ERROR: %s" % e, file=sys.stderr)
        return 2
    res = analyze(rows, a)
    if a.json:
        print(json.dumps(res, indent=2, ensure_ascii=False))
    else:
        report(res)
    return 0 if res["verdict"] == "PASA" else 1


if __name__ == "__main__":
    sys.exit(main())
