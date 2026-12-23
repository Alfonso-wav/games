# T-630.6c2 d03: sondeo de solo lectura 3 (suela por niveles, pies, coraza delante/detras, grupos del cuerpo, modificadores)
import sys, os, math, collections
sys.path.insert(0, "./art/source/3d/characters/_scripts/T-630.6c1")
from rlib import *
bpy.ops.wm.open_mainfile(filepath=CH + "/tiny_human_v4_common.blend")
ob = lambda n: bpy.data.objects[n]
rig = ob('TinyHuman_body.rig'); rig.data.pose_position = 'REST'; bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get()
def ev(o):
    oe = o.evaluated_get(dg); me = oe.to_mesh(); P = [(oe.matrix_world @ v.co) / MM for v in me.vertices]; oe.to_mesh_clear(); return P
S = [p for p in ev(ob('outfit_soles')) if p.x > 0]
lv = collections.defaultdict(list)
for p in S: lv[round(p.z, 1)].append(p)
for z in sorted(lv):
    ps = lv[z]; print("[S] suela z", z, "n", len(ps), "x", round(min(p.x for p in ps), 1), round(max(p.x for p in ps), 1), "y", round(min(p.y for p in ps), 1), round(max(p.y for p in ps), 1))
B = [p for p in ev(ob('TinyHuman_body')) if p.x > 0 and p.z < 6]
lv = collections.defaultdict(int)
for p in B: lv[round(p.z, 1)] += 1
print("[S] pie cuerpo z<6 niveles", sorted(lv.items())[:14])
B = [p for p in ev(ob('outfit_boots')) if p.x > 0 and p.z < 3]
print("[S] bota z<3", sorted(set(round(p.z, 2) for p in B))[:8])
C = ev(ob('v4_coraza'))
for nm, f in (('delante', lambda p: abs(p.x) < 4 and p.y < 0), ('detras', lambda p: abs(p.x) < 4 and p.y > 0), ('izq', lambda p: p.x > 14), ('todo', lambda p: True)):
    q = [p.z for p in C if f(p)]
    if q: print("[C] coraza", nm, round(min(q), 2), round(max(q), 2), "alto", round(max(q) - min(q), 2))
body = ob('TinyHuman_body')
print("[G] grupos cuerpo", [g.name for g in body.vertex_groups])
for n in ('outfit_trousers', 'v4_coraza', 'v4_mangas', 'v4_rodete', 'outfit_soles', 'eye_L', 'eye_L_lid', 'TinyHuman_body'):
    print("[M]", n, [(m.type, m.name) for m in ob(n).modifiers], "vg", len(ob(n).vertex_groups))
print("[M] eyes", [o.name for o in bpy.data.objects if o.name.startswith('eye')])
