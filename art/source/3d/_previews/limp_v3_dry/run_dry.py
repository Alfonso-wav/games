import traceback, json
SC = r"./art/source/3d/characters/_scripts/tento_v3_A6_limp.py"
exec(open(SC, encoding="utf-8").read())
OUT = "./art/source/3d/_previews/limp_v3_dry"
PREV = OUT
def step(n, fn):
    try:
        r = fn(); print("STEP OK", n, str(r)[:1500]); return r
    except Exception:
        print("STEP FAIL", n); traceback.print_exc(); return None
step("check", check_v3_bones)
step("calib", calibrate_v3)
step("feas", lambda: limp_feasibility(extra=V3B["walk_limp"]))
r = step("build_all_fb", lambda: build_all(fallback=True, v3b=True))
P = LP(**{**FIT["walk_limp"], **FALLBACK["walk_limp"], **V3B["walk_limp"]})
N = P.N
name = "walk_limp"
rep = step("report", lambda: limp_report(name, N, 0.0 if False else 0.01, limp_windows(P)))
flex = step("flex", lambda: knee_flex_report(name, N))
r3 = step("v3b", lambda: limp_v3b_report(name, P))
if rep and flex:
    step("check2", lambda: limp_check(rep, flex, P, r3))
step("valid", lambda: limp_validation(name, OUT + "/limp_tryptic.png", silhouette_path=OUT + "/limp_sil.png", trail_path=OUT + "/limp_trail.png"))
