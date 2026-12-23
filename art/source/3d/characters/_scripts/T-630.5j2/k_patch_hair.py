# genera k_hair.py desde j_hair.py: elevacion por perfil a lo largo del mechon, tope de distancia al craneo y 3 segmentos
s = open("j_hair.py", encoding="utf8").read()
def rep(old, new):
    global s
    assert s.count(old) == 1, (old, s.count(old)); s = s.replace(old, new)
rep('LIFTM = float(os.environ.get("J_LIFTM", "1"))', 'CAP = float(os.environ.get("K_CAP", "0.45")); PROF = [float(x) for x in os.environ.get("K_PROF", "0.10,1.0,1.0,0.55").split(",")]; NSEG = int(os.environ.get("K_NSEG", "3")); CAPLO = float(os.environ.get("K_CAPLO", "0.75"))\nLIFTM = float(os.environ.get("J_LIFTM", "1"))')
rep('pos = loc + N * (it["lift0"] + it["lift"] * tk ** 1.3) * mm;', 'pos = loc + N * (it["cap"] * float(np.interp(tk, np.linspace(0, 1, len(PROF)), PROF))) * mm;')
rep('pts = [(pos.copy(), N.copy(), flow.normalized())]', 'pts = [(pos.copy(), N.copy(), flow.normalized())]; pts[0] = (pos + N * (it["cap"] * PROF[0]) * mm, N.copy(), flow.normalized())')
rep('tr_h = build_cards("hair_cards", items, 2)', 'rc = np.random.default_rng(SEED + 7)\nfor it in items: it["cap"] = CAP * rc.uniform(CAPLO, 1.0)\ntr_h = build_cards("hair_cards", items, NSEG)')
rep('bpy.ops.wm.save_as_mainfile(filepath=OUT); log("OK")', 'bpy.data.objects["hair_cards"].visible_shadow = (os.environ.get("K_NOSHADOW", "1") != "1")\nbpy.ops.wm.save_as_mainfile(filepath=OUT); log("OK")')
# raices menos oscuras (las manchas negras de la coronilla eran raices oscuras de tarjetas apiladas, no sombra ni piel)
s = s.replace("(0.74 + 0.26 * np.clip(yy * 3, 0, 1)", "(float(os.environ.get('K_ROOTK', '0.88')) + (1 - float(os.environ.get('K_ROOTK', '0.88'))) * np.clip(yy * 3, 0, 1)")
rep("TONES = [0.84, 1.00, 1.16, 0.92, 1.06, 0.80, 1.22]", "TONES = [0.92, 1.00, 1.14, 0.96, 1.06, 0.90, 1.20]")
open("k_hair.py", "w", encoding="utf8").write(s); print("ok")
