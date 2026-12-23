import re
p="./art/source/3d/characters/_scripts/T-630.5j/e_common.py"
s=open(p,encoding="utf8").read()
s=s.replace("gate = smn(hcy + 0.3, hcy + 3.8, y)\n    zs","gate = smn(hcy - 1.0, hcy + 5.5, y)\n    zs")
s=s.replace("t = smn(hcy - 6.2, hcy - 0.8, y)\n    zl","t = smn(hcy - 8.0, hcy + 0.2, y)\n    zl")
s=s.replace("D = smn(zl - 0.7, zl + 3.0, z)\n    D = D * (t + (1 - t) * smn(93.3, 95.6, z))","D = smn(zl - 1.2, zl + 3.6, z)\n    D = D * (t + (1 - t) * smn(92.8, 96.2, z))")
s=s.replace("0.55 * (noise_mm(P, 20, 1.0) - 0.5) * 2\n    nape","0.40 * (noise_mm(P, 12, 1.0) - 0.5) * 2\n    nape")
open(p,"w",encoding="utf8").write(s)
print(s.count("hcy - 8.0"), s.count("hcy - 1.0, hcy + 5.5"), s.count("zl - 1.2"), s.count("noise_mm(P, 12, 1.0)"))
