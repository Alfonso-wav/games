p = "./art/source/3d/characters/_scripts/T-630.5d/d5_textures.py"
s = open(p, encoding="utf-8").read()
old = "tst = np.exp(-(((ey - 4.0) % 0.0001 + 0) * 0)) * 0\n"
new = "tst = np.exp(-((ey - 3.6) / 0.13)**2) * (ey < 10) * (((x + y) / 0.8) % 1 < 0.6); cc = cc * (1 - tst[..., None]) + hexc('8A7F6C')[None, None, :] * tst[..., None]\n"
assert old in s; s = s.replace(old, new); open(p, "w", encoding="utf-8").write(s)
