# T-630.6c15 solver de mano: el de T-630.6c12 (s12_solve.py) con contacto de PALMA, falanges y limites duros de muneca.
# Se aplica por parches de texto sobre s12_solve.py (cada parche se comprueba), asi el resto del solver es identico.
# blender -b --python s15_solve.py -- <uso.blend> <l|r> <salida.json> [semillas] [gens]
import sys
SRC = "./art/source/3d/characters/_scripts/T-630.6c12/s12_solve.py"
t = open(SRC, encoding='utf-8').read()
def patch(old, new):
    global t
    assert t.count(old) == 1, old[:60]
    t = t.replace(old, new)
# 1. la correa nueva no es obstaculo del torso
patch("'carburo', 'chip', 'wall')", "'carburo', 'chip', 'wall', 'c12_correa', 'c15_correa')")
# 2. cara palmar de la mano: lado hacia el que se cierran los dedos (+Z local del hueso mano) y mitad palmar del conjunto
patch("print('[S] verts mano'", """Rh_inv = S.R['hand' + sfx].inverted()
zloc = np.array([(Rh_inv @ Vector(p)).z for p in V0]); pal = sets['palm']
sets['palmar'] = pal[zloc[pal] > np.median(zloc[pal])]
print('[S] verts mano'""")
# 3. coste de la mano derecha: palma = cara palmar
patch("ids = sets['palm']; m = float(sd[ids].min()); c += 20.0 * max(m - 0.25, 0) ** 2; rep['sd_palm'] = m",
      """ids = sets['palmar']; m = float(sd[ids].min()); c += 150.0 * max(m - 0.2, 0) ** 2; rep['sd_palm'] = m
        for f in ('middle', 'ring', 'pinky'):
            m2 = float(sd[sets[f + '2']].min()) if len(sets[f + '2']) else 0.0; c += 30.0 * max(m2 - 0.3, 0) ** 2; rep['sd2_' + f] = m2""")
# 4. coste de la mano izquierda: palma al asa y falanges 2 de indice, corazon y pulgar en contacto
patch("        pa = {}\n", """        ids = sets['palmar']; m = float(sd[ids].min()); c += 150.0 * max(m - 0.2, 0) ** 2; rep['sd_palma'] = m
        for f in ('thumb', 'index', 'middle'):
            m2 = float(sd[sets[f + '2']].min()) if len(sets[f + '2']) else 0.0; c += 40.0 * max(m2 - 0.3, 0) ** 2; rep['sd2_' + f] = m2
        pa = {}
""")
# 5. limites de muneca duros (flexion 30, desviacion 17) y preferencia por la posicion neutra
patch("for v, lo, hi in ((rx, -50, 60), (rz, -28, 28), (ry, -45, 45)): c += (max(lo - v, 0, v - hi) / 8) ** 2",
      "for v, lo, hi in ((rx, -30, 30), (rz, -17, 17), (ry, -45, 45)): c += 3.0 * (max(lo - v, 0, v - hi) / 4) ** 2\n    c += 0.0008 * (rx ** 2 + rz ** 2)")
exec(compile(t, SRC, 'exec'))
