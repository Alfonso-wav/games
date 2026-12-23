p="./art/source/3d/characters/_scripts/T-630.5j/j_hair.py"
s=open(p,encoding="utf8").read()
old="lift=LIFTM * (rs.uniform(0.15, 0.35) if var != 7 else rs.uniform(0.20, 0.45)), lift0=LIFT0))"
new="lift=LIFTM * (rs.uniform(0.15, 0.35) if var != 7 else rs.uniform(0.20, 0.45)) * (1 + WB * math.exp(-((math.hypot(x - whorl[0], y - whorl[1])) / WR) ** 2)), lift0=LIFT0 + WL0 * math.exp(-((math.hypot(x - whorl[0], y - whorl[1])) / WR) ** 2)))"
assert old in s
s=s.replace(old,new)
s=s.replace('ATLAS = os.environ.get("J_ATLAS", "0") == "1"','ATLAS = os.environ.get("J_ATLAS", "0") == "1"; WB = float(os.environ.get("J_WB", "0")); WR = float(os.environ.get("J_WR", "3.5")); WL0 = float(os.environ.get("J_WL0", "0"))',1)
open(p,"w",encoding="utf8").write(s); print("ok")
