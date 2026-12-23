exec(open("./art/source/3d/characters/_scripts/T-630.5d/d2_straps.py", encoding="utf8").read().split("# ---- pesos")[0])
for xs in (-7.8, -9.0, -10.5):
    miss = []; prev = None
    for a in np.arange(203, -23, -1.0):
        r = outer(-1.5, 68.0, math.radians(a), xs)
        if r is None: miss.append(int(a))
    print("DBG", xs, "miss", miss)
for a in range(150, 125, -3):
    r = outer(-1.5, 68.0, math.radians(a), -9.2); print("DBG", a, None if r is None else (round(r[0].y, 2), round(r[0].z, 2)))
