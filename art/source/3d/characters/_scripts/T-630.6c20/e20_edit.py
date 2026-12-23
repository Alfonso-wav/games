import re, sys
p = 't20_bake.py'; s = open(p, encoding='utf-8').read(); n0 = len(s)
def rep(a, b):
    global s
    assert s.count(a) == 1, (a[:50], s.count(a)); s = s.replace(a, b)
# 1. caña de la bota: cuero gastado (no goma gris azulada)
rep("    base = np.where((oid == oname.index('outfit_trousers'))[..., None], np.array([.155, .125, .078], np.float32), base) if 'outfit_trousers' in oname else base\n",
    "    base = np.where((oid == oname.index('outfit_trousers'))[..., None], np.array([.155, .125, .078], np.float32), base) if 'outfit_trousers' in oname else base\n"
    "    # c20: la cana es cuero gastado oscuro, no goma gris\n"
    "    if 'v4_cana_botas' in oname:\n"
    "        shaft = oid == oname.index('v4_cana_botas'); kind = np.where(shaft, 2, kind); cb = props('c2_cuero'); base = np.where(shaft[..., None], np.array(cb[0], np.float32) * np.array([.50, .46, .42], np.float32), base); rough = np.where(shaft, cb[1], rough)\n")
# 2. barro: sin puntitos cuadrados, mas oscuro, con grietas de secado y mas relieve
rep("    dots = ss(.60, .78, fbm3(.9, 44, 1)) * ss(.05, .45, amt); mud = np.maximum(mud, dots * .55)\n", "    mud = mud * (.80 + .20 * ss(.2, .8, fbm3(1.8, 44, 2)))   # c20: fuera los puntitos\n")
rep("soilc = SOILd + (SOILl - SOILd) * np.clip(dry_, 0, 1)[..., None]\n    alb = alb * (1 - mud[..., None]) + soilc * mud[..., None]; rough = rough * (1 - mud) + .95 * mud; h += mud * ((fbm3(1.0, 46, 2) - .5) * 2.2 + 1.0)\n",
    "soilc = SOILdB + (SOILlB - SOILdB) * np.clip(dry_, 0, 1)[..., None]\n"
    "    ckm = (1 - ss(0, .05, np.abs(fbm3(1.7, 49, 2) - .5))) * ss(.35, .75, dry_) * mud; clm = (1 - ss(0, .04, np.abs(fbm3(.8, 50, 2) - .5))) * mud * .6\n"
    "    soilc = soilc * (1 - .55 * np.clip(ckm + clm, 0, 1))[..., None] * (.82 + .36 * fbm3(.6, 48, 2))[..., None]\n"
    "    alb = alb * (1 - mud[..., None]) + soilc * mud[..., None]; rough = rough * (1 - mud) + .95 * mud; h += mud * ((fbm3(1.0, 46, 2) - .5) * 4.5 + (fbm3(.5, 47, 2) - .5) * 3.0 + 1.6 - 3.5 * np.clip(ckm + clm, 0, 1))\n")
rep("SOILd = np.array([.15, .098, .055], np.float32); SOILl = np.array([.31, .215, .125], np.float32)",
    "SOILd = np.array([.15, .098, .055], np.float32); SOILl = np.array([.31, .215, .125], np.float32); SOILdB = np.array([.085, .060, .036], np.float32); SOILlB = np.array([.19, .135, .082], np.float32)")
rep("amt = np.maximum(amt, np.where(onk, rubk * .92, 0))", "amt = np.maximum(amt, np.where(onk, rubk * .75, 0))")
# 3. pátina: menos, mas apagada, solo en rincones
rep("PATINA = np.array([.10, .27, .20], np.float32)", "PATINA = np.array([.075, .150, .115], np.float32)")
rep("pt = ss(.62, .92, rec * 1.0 + (f3 - .5) * .5) * isb * (kind != 7) * (1 - wear * .9) * .9", "pt = ss(.80, .97, rec * 1.0 + (f3 - .5) * .45) * ss(.55, .85, 1 - ao) * isb * (kind != 7) * (1 - wear * .9) * .6")
# 4. óxido del depósito: bordes, juntas y base
rep("    drip = ss(.58, .76, fs)", "    if 'c7_gasogeno' in oname:\n        gid = oname.index('c7_gasogeno'); gp = D[gid]['P'][:, 2]; gz0, gz1 = float(gp.min()), float(gp.max()); zt = np.clip((P[..., 2] - gz0) / max(gz1 - gz0, 1e-3), 0, 1)\n        rmt = ss(.40, .74, rec * .7 + (f2 - .5) * .7 + (1 - ss(0, .30, zt)) * .55 + edge * .5 + (f1 - .5) * .3) * (kind == 1) * (oid == gid); rm = np.maximum(rm, rmt)\n    drip = ss(.58, .76, fs)")
open(p, 'w', encoding='utf-8').write(s); print('ok', n0, len(s))
