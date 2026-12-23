# T-630.6c14 p03: tercera tanda de b14_pack.py y creacion de s14_sheet.py (copia de s11 con perfiles puros ortograficos). Un solo uso.
B = "./art/source/3d/characters/_scripts/"; F = B + "T-630.6c14/b14_pack.py"
s = open(F, encoding="utf-8").read()
def R(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:70]); s = s.replace(a, b)
R("SUB = [k / 4 for k in range(-4, 5)]", "SUB = [k / 8 for k in range(-8, 9)]")
R("(ZB - .7, ZT + .9)", "(ZB - .7, ZT + .75)"); R("box(bm, (UX[0] - 1.0, XTL), yb", "box(bm, (UX[0] - .56, XTL), yb")
R("P, T = evm(o); c = sum((P[T[a_][0]] for a_, _ in ov), Vector()) / len(ov)", "P, T = evm(q); c = sum((sum((P[i] for i in T[b_]), Vector()) / 3 for _, b_ in ov), Vector()) / len(ov)")
open(F, "w", encoding="utf-8", newline="\n").write(s)
s = open(B + "T-630.6c11/s11_sheet.py", encoding="utf-8").read()
R("MUESTRAS = {", """VIEWS7['pp_l'] = lambda: (Vector((0, .008, .066)), (1, 0, 0), .30, 85)      # perfil puro ortografico: su izquierda
VIEWS7['pp_r'] = lambda: (Vector((0, .008, .066)), (-1, 0, 0), .30, 85)     # su derecha
VIEWS7['suj_hi'] = lambda: (Vector((-.0105, .013, .066)), (-1, .75, .35), .055, 85)
VIEWS7['suj_lo'] = lambda: (Vector((-.007, .014, .047)), (-.75, .8, -.35), .055, 85)
VIEWS7['suj'] = lambda: (Vector((-.007, .013, .058)), (-1, .55, .12), .085, 85)
VIEWS7['mochila_l'] = lambda: (Vector((.004, .010, .066)), (.8, .9, .3), .11, 85)
MUESTRAS = {""")
R("shoot(cam, f, tgt + d * dist, tgt, lens); files", "cam.data.type = 'ORTHO' if name.startswith('pp_') else 'PERSP'; cam.data.ortho_scale = .062 * max(1, H / W); shoot(cam, f, tgt + d * dist, tgt, lens); files")
open(B + "T-630.6c14/s14_sheet.py", "w", encoding="utf-8", newline="\n").write(s); print("ok")
