# T-630.5b: parche de b6 (tarjetas con puntas escalonadas y mas huecos) y b8 (menos mugre en la cabeza, cuerdas de la quemadura mas suaves).
import re
p = "b6_head.py"; s = open(p, encoding="utf-8").read()
s = s.replace("VARS = [variant(11, 11, 0.05, 0.80, 1.0, 0.030, 0.85), variant(12, 9, 0.10, 0.72, 1.0, 0.040, 0.95), variant(13, 12, 0.38, 0.78, 1.0, 0.030, 0.85), variant(14, 4, 0.12, 0.55, 0.95, 0.050, 0.70)]",
              "VARS = [variant(11, 11, 0.05, 0.42, 1.0, 0.040, 0.55), variant(12, 9, 0.10, 0.38, 1.0, 0.050, 0.62), variant(13, 12, 0.38, 0.42, 1.0, 0.040, 0.55), variant(14, 5, 0.12, 0.30, 0.95, 0.060, 0.50)]")
s = s.replace("W = rs.uniform(0.40, 0.62); L = min(L, rs.uniform(1.2, 1.8))", "W = rs.uniform(0.30, 0.46); L = min(L, rs.uniform(1.2, 1.8)); var = 3 if rs.random() < 0.7 else var")
s = s.replace("var=1 if rs.random() < 0.8 else 3, flip", "var=3 if rs.random() < 0.85 else 1, flip")
s = s.replace("W=rs.uniform(0.26, 0.36), var=1", "W=rs.uniform(0.26, 0.36), var=1")
open(p, "w", encoding="utf-8").write(s)
p = "b8_skin.py"; s = open(p, encoding="utf-8").read()
s = s.replace("dirtreg = np.clip(0.25 + 0.9", "dirtreg = np.clip(0.08 + 0.9")
s = s.replace("h += burn * (0.10 * cord", "h += burn * (0.05 * cord")
open(p, "w", encoding="utf-8").write(s)
print("ok")
