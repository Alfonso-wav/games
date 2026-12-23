# T-630.6c15 correa de cuero del asa: la de T-630.6c12 (b12_strap.py) reconstruida para la mano y el antebrazo nuevos.
# Borra la correa anterior (c12_correa_asa) y crea c15_correa_asa: mas ancha y mas gruesa para que se lea como correa.
# blender -b --python s15_strap.py -- <entrada.blend> <salida.blend>
import sys
SRC = "./art/source/3d/characters/_scripts/T-630.6c12/b12_strap.py"
t = open(SRC, encoding='utf-8').read()
def patch(old, new):
    global t
    assert t.count(old) == 1, old[:60]
    t = t.replace(old, new)
patch("bpy.ops.wm.open_mainfile(filepath=IN)\n", """bpy.ops.wm.open_mainfile(filepath=IN)
for _n in ('c12_' + 'correa_asa', 'c15_' + 'correa_asa'):
    _o = bpy.data.objects.get(_n)
    if _o:
        _m = _o.data; bpy.data.objects.remove(_o, do_unlink=True); bpy.data.meshes.remove(_m)
""")
patch("R_ = rad + 0.12; WID = 1.4; TH = 0.34", "rad = max(rad, 2.95); R_ = rad + 0.10; WID = 1.9; TH = 0.42   # el radio medido da valores erraticos (mano y torso en la malla de rayos): suelo a 2.95 mm")
t = t.replace("'c12_correa_asa'", "'c15_correa_asa'").replace("# T-630.6c12", "# T-630.6c15")
exec(compile(t, SRC, 'exec'))
