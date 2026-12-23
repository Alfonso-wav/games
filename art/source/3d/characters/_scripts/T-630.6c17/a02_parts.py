# T-630.6c17 a02: inventario de las piezas de mochila, hebilla, manta, tubo y deposito. Solo lectura.
import sys, math
sys.path.insert(0, "./art/source/3d/characters/_scripts/T-630.6c10")
from c10lib import *
import bmesh
a = sys.argv[sys.argv.index('--') + 1:]; bpy.ops.wm.open_mainfile(filepath=a[0])
rig = ob('TinyHuman_body.rig'); rig.data.pose_position = 'REST'; bpy.context.view_layer.update()
print('[names]', sorted(o.name for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith(('c7_gas', 'c14', 'v4_heb', 'v4_hombr', 'v4_corr', 'v4_cint', 'v4_diag', 'c11', 'c12', 'c13', 'c10'))))
for n in ('c14_roll', 'c14_quiver', 'c14_straps', 'c14_pad', 'c14_frame', 'c14_clamp', 'c7_gasogeno_tubo', 'c7_gasogeno', 'c7_gasogeno_cal', 'c7_gasogeno_tapa', 'v4_hebilla'):
    if n not in bpy.data.objects: print('[X] falta', n); continue
    o = ob(n); me = o.data; bm = bmesh.new(); bm.from_mesh(me)
    P = [o.matrix_world @ v.co / MM for v in me.vertices]
    bd = sum(1 for e in bm.edges if e.is_boundary); nm = sum(1 for e in bm.edges if not e.is_manifold and not e.is_boundary)
    lo = Vector((min(p.x for p in P), min(p.y for p in P), min(p.z for p in P))); hi = Vector((max(p.x for p in P), max(p.y for p in P), max(p.z for p in P)))
    nq = sum(1 for f in bm.faces if len(f.verts) == 4)
    print('[O] %-20s v %d f %d quads %d bound %d nonman %d mods %s mats %s\n    bbox %s .. %s' % (n, len(me.vertices), len(me.polygons), nq, bd, nm, [m.type for m in o.modifiers], [m.name for m in me.materials], tuple(round(x, 2) for x in lo), tuple(round(x, 2) for x in hi)))
    # vertices "pico": distancia al promedio de vecinos relativa a la longitud media de arista
    bm.verts.ensure_lookup_table(); sp = []
    for v in bm.verts:
        if len(v.link_edges) < 3: continue
        av = sum((e.other_vert(v).co for e in v.link_edges), Vector()) / len(v.link_edges); L = sum(e.calc_length() for e in v.link_edges) / len(v.link_edges)
        sp.append(((v.co - av).length / max(L, 1e-9), v.index))
    sp.sort(reverse=True); print('    picos (dev/L, idx):', [(round(d, 2), i) for d, i in sp[:6]])
    bm.free()
o = ob('c7_gasogeno_tubo'); me = o.data
# estructura del tubo: anillos por z
import collections
bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table()
print('[T] valencias', collections.Counter(len(v.link_edges) for v in bm.verts))
