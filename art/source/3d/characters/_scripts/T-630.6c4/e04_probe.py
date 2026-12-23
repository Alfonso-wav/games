# T-630.6c4 e04: sondas de torno, pies, hombrera y piel que asoma. Desde el .blend guardado.
# blender -b --python e04_probe.py -- <blend>
import sys
sys.path.insert(0, "./art/source/3d/characters/_scripts/T-630.6c1")
from rlib import *
a = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.open_mainfile(filepath=a[0])
ob = lambda n: bpy.data.objects[n]
rig = ob('TinyHuman_body.rig')
def ev_pts(o):
    dg = bpy.context.evaluated_depsgraph_get(); oe = o.evaluated_get(dg); me = oe.to_mesh()
    P = [(oe.matrix_world @ v.co) / MM for v in me.vertices]; oe.to_mesh_clear(); return P
def bb(P): return [round(min(p[i] for p in P), 2) for i in range(3)], [round(max(p[i] for p in P), 2) for i in range(3)]
m = ob('equip_winch').material_slots[0].material
for n in m.node_tree.nodes:
    if n.type == 'VALTORGB': print("[N] ramp", [(round(e.position, 3), [round(x, 3) for x in e.color]) for e in n.color_ramp.elements])
b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); print("[N] rough", b.inputs['Roughness'].default_value, "metal", b.inputs['Metallic'].default_value)
for pose in ('REST', 'POSE'):
    rig.data.pose_position = pose; bpy.context.view_layer.update()
    print("[F]", pose, "suelas L(x>0)", bb([p for p in ev_pts(ob('outfit_soles')) if p.x > 0]), "R", bb([p for p in ev_pts(ob('outfit_soles')) if p.x < 0]))
    print("[F]", pose, "botas L", bb([p for p in ev_pts(ob('outfit_boots')) if p.x > 0])[0], "R", bb([p for p in ev_pts(ob('outfit_boots')) if p.x < 0])[0], "body min z", bb(ev_pts(ob('TinyHuman_body')))[0][2])
    print("[F]", pose, "rig root loc", [round(x / MM, 2) for x in rig.pose.bones['root'].head] if 'root' in rig.pose.bones else None)
    print("[W]", pose, "winch", bb(ev_pts(ob('equip_winch'))), "thread", bb(ev_pts(ob('equip_thread'))), "cinturon", bb(ev_pts(ob('v4_cinturon'))))
rig.data.pose_position = 'REST'; bpy.context.view_layer.update()
# winch: grupo de pesos y hueso
print("[W] vg winch", [g.name for g in ob('equip_winch').vertex_groups], "thread", [g.name for g in ob('equip_thread').vertex_groups], "cinturon", [g.name for g in ob('v4_cinturon').vertex_groups])
th = ob('equip_thread'); sides = {}
for p in th.data.polygons: sides[len(p.vertices)] = sides.get(len(p.vertices), 0) + 1
print("[T] hilo poligonos por lados", sides)
# hombrera: grosor real por rayo hacia dentro
h = ob('v4_hombrera'); T, _ = bvh_of([h]); dg = bpy.context.evaluated_depsgraph_get(); oe = h.evaluated_get(dg); me = oe.to_mesh(); ds = []
for p in me.polygons:
    c = (oe.matrix_world @ p.center) / MM; n = (oe.matrix_world.to_3x3() @ p.normal).normalized()
    d, _ = ray(T, c - n * 0.02, -n, 6)
    if d is not None: ds.append(d + 0.02)
ds.sort(); print("[H] hombrera grosor rayo (n=%d de %d caras)" % (len(ds), len(me.polygons)), [round(ds[int(len(ds) * q)], 2) for q in (0.0, 0.1, 0.5, 0.9, 0.99)] if ds else None, "bbox", bb(ev_pts(h)))
# piel que asoma: vertices del cuerpo fuera del manga/pantalon (rayo radial al eje del hueso, cuenta cruces)
def crossings(tree, o, d, maxd=30):
    n = 0; p = Vector(o)
    for _ in range(8):
        r = tree.ray_cast(p * MM, d, maxd * MM)
        if r[0] is None: break
        n += 1; p = r[0] / MM + d * 0.001
    return n
body = ob('TinyHuman_body'); oeb = body.evaluated_get(dg); meb = oeb.to_mesh()
for nm, bn, zr in (('v4_mangas', ('upperarm_l', 'lowerarm_l'), None), ('v4_mangas', ('upperarm_r', 'lowerarm_r'), None)):
    T, _ = bvh_of([ob(nm)]); out = []
    for bone in bn:
        hd = rig.matrix_world @ rig.pose.bones[bone].head / MM; tl = rig.matrix_world @ rig.pose.bones[bone].tail / MM; ax = (tl - hd).normalized()
        for v in meb.vertices:
            p = v.co / MM; t = (p - hd).dot(ax)
            if not (0.5 < t < (tl - hd).length - 0.5): continue
            q = hd + ax * t; r = p - q
            if r.length > 7 or r.length < 0.3: continue
            if crossings(T, p, r.normalized()) == 0: out.append((round(p.x, 2), round(p.y, 2), round(p.z, 2), round(r.length, 2)))
    print("[K] piel fuera de manga", bn, len(out), out[:12])
print("[M] mangas materiales", [s.material.name for s in ob('v4_mangas').material_slots], "pantalon nodos", [(n.type, n.name) for n in ob('outfit_trousers').material_slots[0].material.node_tree.nodes][:12])
