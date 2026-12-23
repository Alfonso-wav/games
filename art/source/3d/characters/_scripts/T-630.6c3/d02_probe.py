# T-630.6c3 d02: sondas de geometria en REST (mm): botas, suelas, pantalon al tobillo, canas.
import sys
sys.path.insert(0, "./art/source/3d/characters/_scripts/T-630.6c1")
from rlib import *
bpy.ops.wm.open_mainfile(filepath="./art/source/3d/characters/tiny_human_v4_common.blend")
rig = bpy.data.objects['TinyHuman_body.rig']; rig.data.pose_position = 'REST'; bpy.context.view_layer.update()
def ev(n):
    o = bpy.data.objects[n]; dg = bpy.context.evaluated_depsgraph_get(); oe = o.evaluated_get(dg); me = oe.to_mesh()
    P = [(oe.matrix_world @ v.co) / MM for v in me.vertices]; oe.to_mesh_clear(); return P
def bb(P):
    return [tuple(round(f(p[i] for p in P), 2) for i in range(3)) for f in (min, max)]
for n in ('outfit_boots', 'outfit_soles', 'v4_cana_botas', 'outfit_trousers'):
    P = ev(n); print("[P]", n, "all", bb(P)); print("[P]", n, "x>0", bb([p for p in P if p.x > 0]))
for n in ('outfit_boots', 'outfit_soles'):
    o = bpy.data.objects[n]; print("[P]", n, "mat", [s.material.name for s in o.material_slots], "matrix", o.matrix_world.translation[:], "vg", [g.name for g in o.vertex_groups][:10])
S = [p for p in ev('outfit_soles') if p.x > 0]
zs = sorted(set(round(p.z, 2) for p in S)); print("[P] sole z levels", zs)
B = [p for p in ev('outfit_boots') if p.x > 0]
zs = sorted(set(round(p.z, 1) for p in B)); print("[P] boot z levels", zs[:40])
# perfil de la bota: por z, extension y
for z0 in range(0, 26, 1):
    Q = [p for p in B if z0 <= p.z < z0 + 1]
    if Q: print("[Z]", z0, "n", len(Q), "x", round(min(p.x for p in Q), 1), round(max(p.x for p in Q), 1), "y", round(min(p.y for p in Q), 1), round(max(p.y for p in Q), 1))
# pantalon por z (pierna izq)
T = [p for p in ev('outfit_trousers') if p.x > 0 and p.z < 30]
for z0 in range(0, 30, 2):
    Q = [p for p in T if z0 <= p.z < z0 + 2]
    if Q: print("[T]", z0, "n", len(Q), "x", round(min(p.x for p in Q), 1), round(max(p.x for p in Q), 1), "y", round(min(p.y for p in Q), 1), round(max(p.y for p in Q), 1))
C = [p for p in ev('v4_cana_botas') if p.x > 0]
for z0 in range(8, 24, 2):
    Q = [p for p in C if z0 <= p.z < z0 + 2]
    if Q: print("[C]", z0, "n", len(Q), "x", round(min(p.x for p in Q), 1), round(max(p.x for p in Q), 1), "y", round(min(p.y for p in Q), 1), round(max(p.y for p in Q), 1))
for b in ('foot_l', 'toe_l', 'calf_l'):
    pb = rig.pose.bones.get(b)
    if pb: print("[B]", b, [round(x, 2) for x in (rig.matrix_world @ pb.head) / MM], [round(x, 2) for x in (rig.matrix_world @ pb.tail) / MM])
