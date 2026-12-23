p = "./art/source/3d/characters/_scripts/T-630.5d/d2_straps.py"
s = open(p, encoding="utf8").read()
i = s.index("XSH = lambda"); j = s.index("\n", i)
s = s[:i] + "def XSH(xs, t):\n    u = min(1.0, max(0.0, (math.sin(t) - 0.80) / 0.20)); return (1 if xs > 0 else -1) * 3.2 * u * u * (3 - 2 * u)" + s[j:]
open(p, "w", encoding="utf8").write(s)
