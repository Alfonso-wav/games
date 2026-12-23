# T-630.5b: parche de d8_slash.py: el tajo se extiende 50 px mas hacia abajo-izquierda y la ventana de trabajo es mayor.
p = "d8_slash.py"; s = open(p, encoding="utf-8").read()
s = s.replace("Y0 - 20", "Y0 - PAD").replace("Y1 + 20", "Y1 + PAD").replace("X0 - 20", "X0 - PAD").replace("X1 + 20", "X1 + PAD")
s = s.replace("(X1 - X0 + 40) * 3, (Y1 - Y0 + 40) * 3", "(X1 - X0 + 2 * PAD) * 3, (Y1 - Y0 + 2 * PAD) * 3")
s = s.replace("X0, X1, Y0, Y1 = 1930, 2130, 2740, 2900 ", "PAD = 70; X0, X1, Y0, Y1 = 1930, 2130, 2740, 2900 ")
s = s.replace("b = p0 + t * (s.max() + 4)", "b = p0 + t * (s.max() + 52)")
s = s.replace("(7.0 - dd) / 2.5", "(8.0 - dd) / 2.5")
open(p, "w", encoding="utf-8").write(s); print("ok")
