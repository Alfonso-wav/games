p = "./art/source/3d/characters/_scripts/T-630.5d/d2_straps.py"
s = open(p, encoding="utf8").read()
i = s.index("        if not (hl and hr and hm)"); j = s.index("\n", i)
s = s[:i] + """        if not hm: raise Exception("sin superficie central %s %d" % (name, i))
        if not hl: hl = (hm[0] + V(-HW, 0, 0), hm[1]); NF[0] += 1
        if not hr: hr = (hm[0] + V(HW, 0, 0), hm[1]); NF[0] += 1""" + s[j:]
s = s.replace("XSH = lambda", "NF = [0]\nXSH = lambda", 1)
s = s.replace('print(name, "largo mm"', 'print("laterales sin acierto", NF[0]); print(name, "largo mm"', 1)
open(p, "w", encoding="utf8").write(s)
