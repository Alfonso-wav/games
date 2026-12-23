import traceback
exec(open(r"./art/source/3d/characters/_scripts/tento_v3_A6_limp.py", encoding="utf-8").read())
PREV = "./art/source/3d/_previews/limp_v3_dry"
def step(n, fn):
    try: print("OK", n, str(fn())[:300])
    except Exception: print("FAIL", n); traceback.print_exc()
step("all_default", lambda: build_all())
step("all_v3a", lambda: build_all(v3b=False))
step("all_fb_v3a", lambda: build_all(fallback=True, v3b=False))
build_all(fallback=True)
Ps = LP(**{**FIT["walk_limp_slow"], **FALLBACK["walk_limp_slow"], **V3B["walk_limp_slow"]})
step("rep_slow", lambda: limp_report("walk_limp_slow", Ps.N, 0.0, limp_windows(Ps)))
step("flex_slow", lambda: len(knee_flex_report("walk_limp_slow", Ps.N)["Left"]))
step("v3b_slow", lambda: limp_v3b_report("walk_limp_slow", Ps))
step("valid_slow", lambda: limp_validation("walk_limp_slow", PREV+"/limp_slow_tryptic.png"))
step("strip_idle", lambda: limp_strip("idle_limp", (0,30), PREV+"/limp_idle.png"))
