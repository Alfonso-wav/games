s = open('b10_common.py', encoding='utf-8').read()
s = s.replace("wrap_plate(bm, T_LEG, cf, zc, 13.0, 12.0, 0.25, 2.0, nu=8, nv=5)", "wrap_plate(bm, T_LEG, cf, zc, 13.0, 12.0, 0.25, 2.0, nu=12, nv=8)")
s = s.replace("wrap_plate(bt, T_LEG, cf, zc + j * 4.4, 3.0, 10.0, 2.2, 0.9, nu=6, nv=1)", "wrap_plate(bt, T_LEG, cf, zc + j * 4.4, 3.0, 10.0, 2.2, 0.9, nu=10, nv=1)")
s = s.replace("new_obj('v4_rodilleras', bm, Mx['rubber'], C_COM, smooth=False)", "new_obj('v4_rodilleras', bm, Mx['rubber'], C_COM)")
s = s.replace("new_obj('v4_rodilleras_tacos', bt, Mx['rubber_wear'], C_COM, smooth=False)", "new_obj('v4_rodilleras_tacos', bt, Mx['rubber_wear'], C_COM)")
# hombrera: normal mezclada con vertical, apoyada en el hombro
s = s.replace("n = Vector(nrm_h).normalized()\nfr = frame_from(n, (0, -1, 0))\nbm = bmesh.new()\nbox(bm, hit + n * 1.0, (14, 11, 1.5), fr)",
              "n = (Vector(nrm_h).normalized() + Vector((-0.25, 0, 1.2))).normalized()\nfr = frame_from(n, (0, -1, 0))\nbm = bmesh.new()\nbox(bm, hit + n * 0.5 - Vector((0, 0, 0.0)), (14, 11, 1.5), fr)")
s = s.replace("(-9.0, 0.5, 115)", "(-10.2, 0.8, 115)")
open('b10_common.py', 'w', encoding='utf-8').write(s)
