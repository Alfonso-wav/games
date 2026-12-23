# T-630.6c14 p02: segunda tanda de correcciones de b14_pack.py. Un solo uso.
F = "./art/source/3d/characters/_scripts/T-630.6c14/b14_pack.py"
s = open(F, encoding="utf-8").read()
def R(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:70]); s = s.replace(a, b)
R("E('PZ0', 49.0)", "E('PZ0', 49.9)"); R("E('ZT', 79.6)", "E('ZT', 78.6)"); R("(ZB - .7, ZT + 1.0)", "(ZB - .7, ZT + .9)")
R("E('YL', -3.05)", "E('YL', -2.85)"); R("E('ZBO', 0)", "E('ZBO', -.4)"); R("+ d * (r + .15), d)", "+ d * (r + E('SO', .3)), d)")
# poda propia de la barrena: solo caras que la MISMA pieza rigida tapa siempre (vale tambien en la mano y con la manivela girando)
R("PR = NEW + [COR]", "SELF = [o for o in DR]; PR = SELF + NEW + [COR]")
R("    for o in PR:\n        oe = ", "    for o in PR:\n        BU = TR[o.name][0] if o in SELF else BT\n        if o in SELF and mode == 'REST': continue\n        oe = ")
R("BT.ray_cast(q + nn", "BU.ray_cast(q + nn")
open(F, "w", encoding="utf-8", newline="\n").write(s); print("ok")
