# T-630.6c1 d05: sondeo de la geometria comun (radios, hombro, cuello, suelas, vertex groups)
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from rlib import *
bpy.ops.wm.open_mainfile(filepath="./art/source/3d/characters/_scripts/T-630.6b2/_work_common.blend")
ob = lambda n: bpy.data.objects[n]
rig = ob('TinyHuman_body.rig')
bp = lambda n, t=False: (rig.matrix_world @ (rig.pose.bones[n].tail if t else rig.pose.bones[n].head)) / MM
for n in ('upperarm_r', 'upperarm_l', 'calf_l', 'thigh_l', 'foot_l', 'neck_01', 'head', 'spine', 'clavicle_r'):
    try: print("[H]", n, tuple(round(c, 1) for c in bp(n)), tuple(round(c, 1) for c in bp(n, True)))
    except Exception as e: print("[H] sin", n)
dg = bpy.context.evaluated_depsgraph_get()
for o in bpy.data.objects:
    if o.type != 'MESH': continue
    oe = o.evaluated_get(dg); me = oe.to_mesh(); me.calc_loop_triangles()
    ps = [oe.matrix_world @ v.co / MM for v in me.vertices]
    if ps:
        print("[O]", o.name, "tris", len(me.loop_triangles), "verts", len(ps), "bbox", tuple(round(min(p[i] for p in ps), 1) for i in range(3)), tuple(round(max(p[i] for p in ps), 1) for i in range(3)), "grp", len(o.vertex_groups), "mods", [m.type for m in o.modifiers])
    oe.to_mesh_clear()
Tc, _ = bvh_of([ob('v4_coraza'), ob('outfit_trousers')]); Tm, _ = bvh_of([ob('v4_mangas')]); Tb, _ = bvh_of([ob('TinyHuman_body')])
def rho(tree, th, z, c=(0.0, 0.3)):
    d = Vector((math.sin(th), -math.cos(th), 0)); c0 = Vector((c[0], c[1], z))
    dist, pt = ray(tree, c0 + d * 40, -d, 60)
    return None if dist is None else round(40 - dist, 1)
for z in (46, 50, 54, 58, 62, 66, 70, 74, 78, 80):
    print("[R] z", z, "cor", [rho(Tc, math.radians(a), z) for a in (-90, -60, -30, 0, 30, 60, 90, 180)], "man", [rho(Tm, math.radians(a), z) for a in (-90, -60, 60, 90)])
for z in (80, 82, 84, 86, 88, 90):
    print("[N] z", z, "body", [rho(Tb, math.radians(a), z, (0.3, 0.8)) for a in (0, 45, 90, 135, 180, 225, 270, 315)])
# suelas: contorno superior
so = ob('outfit_soles'); me = so.data
zs = [v.co.z / MM for v in me.vertices]; print("[S] suela z", round(min(zs), 2), round(max(zs), 2))
# cuello: caras del jersey original no disponibles; mide la coraza arriba
co = ob('v4_coraza'); zz = [(co.matrix_world @ v.co).z / MM for v in co.data.vertices]; print("[S] coraza z", round(min(zz), 2), round(max(zz), 2))
print("[S] grupos coraza", [g.name for g in co.vertex_groups][:60])
print("[S] mods coraza", [(m.type, m.name) for m in co.modifiers], "mods trousers", [(m.type, getattr(m, 'thickness', None)) for m in ob('outfit_trousers').modifiers])
print("[S] vertex groups trousers", len(ob('outfit_trousers').vertex_groups), "boots grupos", len(ob('outfit_boots').vertex_groups))
print("[S] colecciones", {c.name: [o.name for o in c.objects] for c in bpy.data.collections})
