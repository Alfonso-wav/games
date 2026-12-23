p = "./art/source/3d/characters/_scripts/T-630.5d/d5_textures.py"
s = open(p, encoding="utf-8").read()
old = "sel = np.where(D['A'] == atl)[0]; "
new = "sel = np.where(D['A'] == atl)[0]; sel = sel[np.array(['button' not in str(names[i]) for i in D['I'][sel]], bool)]; "
assert old in s; open(p, "w", encoding="utf-8").write(s.replace(old, new, 1))
