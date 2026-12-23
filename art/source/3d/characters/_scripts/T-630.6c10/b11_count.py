# T-630.6c10 b11: solo lectura. Triangulos por objeto y total, con y sin objetos ocultos.
import sys
sys.path.insert(0, "./art/source/3d/characters/_scripts/T-630.6c10")
from c10lib import *
a = sys.argv[sys.argv.index('--') + 1:]; bpy.ops.wm.open_mainfile(filepath=a[0])
dg = bpy.context.evaluated_depsgraph_get(); rows = []
for o in bpy.data.objects:
    if o.type != 'MESH': continue
    oe = o.evaluated_get(dg); me = oe.to_mesh(); me.calc_loop_triangles(); rows.append((len(me.loop_triangles), o.name, o.hide_viewport, o.hide_render, [m.name for m in o.modifiers])); oe.to_mesh_clear()
rows.sort(reverse=True); tot = 0
for t, n, hv, hr, md in rows[:14]: print('[C] %5d %-30s hide_vp %s hide_r %s mods %s' % (t, n, hv, hr, md))
print('[C] total sin hair_cards_full', sum(r[0] for r in rows if r[1] != 'hair_cards_full'), 'todos', sum(r[0] for r in rows), 'objetos', len(rows))
print('[C] carburo_', sum(r[0] for r in rows if r[1].startswith('carburo_')))
