p = "./art/source/3d/characters/_scripts/T-630.5d/d2_straps.py"
s = open(p, encoding="utf8").read()
s = s.replace("        r = outer(yc, zc, t, xs)\n", "        r = outer(yc, zc, t, xs + XSH(xs, t))\n")
s = s.replace("hl = outer(yc, zc, t, xs - HW); hr = outer(yc, zc, t, xs + HW); hm = outer(yc, zc, t, xs)", "xx = xs + XSH(xs, t); hl = outer(yc, zc, t, xx - HW); hr = outer(yc, zc, t, xx + HW); hm = outer(yc, zc, t, xx)")
s = s.replace("def build(", "XSH = lambda xs, t: (1 if xs > 0 else -1) * 2.4 * max(0.0, math.sin(t)) ** 2\ndef build(", 1)
s = s.replace("('outfit_strap_R', -11.7, math.radians(152), math.radians(30)), ('outfit_strap_L', 11.5, math.radians(152), math.radians(30))", "('outfit_strap_R', -8.6, math.radians(203), math.radians(-23)), ('outfit_strap_L', 8.6, math.radians(203), math.radians(-23))")
s = s.replace("len(ok) > 500", "len(ok) > 560")
open(p, "w", encoding="utf8").write(s)
