# T-630.6c14 p05: cierra los resquicios de perfil que da m14 y acorta las hombreras (sumaban fondo por el pecho). Un solo uso.
F = "./art/source/3d/characters/_scripts/T-630.6c14/b14_pack.py"
s = open(F, encoding="utf-8").read()
def R(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:70]); s = s.replace(a, b)
R("FY = (CAP + 0.08, CAP + 1.08)", "FY = (CAP + E('FP', .02), CAP + 1.02)")
R("(ZB - .7, ZT + .75))", "(ZB - .7, ZT + E('UT', 1.5)))")
R("for p in N) + 0.12; g", "for p in N) + E('PB', .04); g")
R("(tz0 - .75, tz0 - .08))", "(tz0 - E('TRH', 2.35), tz0 - .08))")
R("mz = tz0 - .85 - RR_ * 1.03", "mz = tz0 - E('TRH', 2.35) - .1 - RR_ * 1.03")
R("CR = E('CR', 2.55)", "CR = E('CR', 2.65)")
R("for x in (cx0 + 3.2, cx1 - 3.2):\n    nb = len(bm.faces); box(bm, (x - .6, x + .6), (yb[1] + .04, cy_ - CR * .6), (ZT - .5, ZT + .5), ('+y',))",
  "for x, zl, sk, ky in ((cx0 + 3.2, E('GZ', 73.3), (), .5), (cx1 - 3.2, ZT - .5, ('+y',), .6)):   # la primera es una cartela que cierra el perfil\n    nb = len(bm.faces); box(bm, (x - .6, x + .6), (yb[1] + .02, cy_ - CR * ky), (zl, ZT + .5), sk)")
R("E('A1', 186)", "E('A1', 152)")
open(F, "w", encoding="utf-8", newline="\n").write(s); print("ok")
