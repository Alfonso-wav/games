# T-630.6c4 h05: medidas desde el .blend guardado (y el c3 original para comparar): triangulos, pesos, distancias firmadas, hombrera, suela, torno.
# blender -b --python h05_measure.py -- <nuevo.blend> <c3.blend>
import sys
sys.path.insert(0, "./art/source/3d/characters/_scripts/T-630.6c1")
from rlib import *
a = sys.argv[sys.argv.index('--') + 1:]
def load(path, pose):
    bpy.ops.wm.open_mainfile(filepath=path); bpy.data.objects['TinyHuman_body.rig'].data.pose_position = pose; bpy.context.view_layer.update()
def ev(n):
    o = bpy.data.objects[n]; dg = bpy.context.evaluated_depsgraph_get(); oe = o.evaluated_get(dg); me = oe.to_mesh()
    P = [(oe.matrix_world @ v.co) / MM for v in me.vertices]; oe.to_mesh_clear(); return P
def tris(o):
    dg = bpy.context.evaluated_depsgraph_get(); oe = o.evaluated_get(dg); me = oe.to_mesh(); me.calc_loop_triangles(); n = len(me.loop_triangles); oe.to_mesh_clear(); return n
def count(tag):
    ms = [o for o in bpy.data.objects if o.type == 'MESH' and not o.name.startswith('stage') and o.name != 'hair_cards']
    tot = sum(tris(o) for o in ms); cl = sum(tris(o) for o in ms if any(c.name == 'ropa_comun' for c in o.users_collection))
    wn = sum(tris(o) for o in ms if o.name.startswith('equip_winch'))
    print("[C]", tag, "total sin pelo", tot, "ropa_comun", cl, "torno", wn, flush=True)
    print("[C]", tag, {o.name: tris(o) for o in ms if o.name.startswith(('v4_yugo', 'v4_rodete', 'v4_ataduras', 'v4_correa', 'equip_'))}, flush=True)
load(a[1], 'POSE'); count('c3')
load(a[0], 'POSE'); count('c4')
nw = 0
for o in bpy.data.objects:
    if o.type == 'MESH' and not o.name.startswith('stage') and o.name != 'hair_cards' and o.vertex_groups:
        k = sum(1 for v in o.data.vertices if not any(o.vertex_groups[g.group].weight_or_zero if False else g.weight > 0 for g in v.groups))
        if k: print("[W] sin peso", o.name, k); nw += k
print("[W] vertices sin peso total", nw, "objetos sin grupos:", [o.name for o in bpy.data.objects if o.type == 'MESH' and not o.vertex_groups and not o.name.startswith('stage') and o.name != 'hair_cards'][:12], flush=True)
def signed(T, p):
    r = T.find_nearest(p)
    if r[0] is None: return 99.0
    return (1.0 if (p - r[0]).dot(r[1]) >= 0 else -1.0) * r[3] / MM
PAIRS = {'v4_cinturon': ['v4_coraza', 'outfit_trousers'], 'v4_diagonal': ['v4_coraza'], 'v4_hebilla': ['v4_cinturon'], 'v4_parche': ['v4_coraza'], 'v4_grapas': ['v4_parche'],
         'v4_hombrera': ['v4_mangas', 'TinyHuman_body'], 'v4_ataduras_mangas': ['v4_mangas'], 'v4_correa_torno': ['v4_cinturon', 'equip_winch']}
for pose in ('REST', 'POSE'):
    load(a[0], pose); dg = bpy.context.evaluated_depsgraph_get()
    for n, tg in PAIRS.items():
        trees = [BVHTree.FromObject(bpy.data.objects[t], dg) for t in tg]
        d = sorted(min((signed(T_, p * MM) for T_ in trees), key=abs) for p in ev(n))
        print("[D]", pose, n.ljust(20), "min", round(d[0], 2), "p10", round(d[len(d) // 10], 2), "med", round(d[len(d) // 2], 2), "p90", round(d[int(len(d) * .9)], 2), "max", round(d[-1], 2), flush=True)
    S = ev('outfit_soles'); print("[F]", pose, "suela min z", round(min(p.z for p in S), 2), "izq", round(min(p.z for p in S if p.x > 0), 2), "der", round(min(p.z for p in S if p.x < 0), 2), flush=True)
# grosor de hombrera: vertices de la cara superior (los mas alejados de la manga) a la superficie de manga/cuerpo, en REST
load(a[0], 'REST'); dg = bpy.context.evaluated_depsgraph_get()
trees = [BVHTree.FromObject(bpy.data.objects[t], dg) for t in ('v4_mangas', 'TinyHuman_body')]
h = ev('v4_hombrera'); d = sorted(min(abs(signed(T_, p * MM)) for T_ in trees) for p in h)
print("[H] hombrera distancia vertices a manga/cuerpo: min", round(d[0], 2), "med", round(d[len(d) // 2], 2), "p90", round(d[int(len(d) * .9)], 2), "max", round(d[-1], 2), "n", len(d))
bb = lambda P: ([round(min(p[i] for p in P), 2) for i in range(3)], [round(max(p[i] for p in P), 2) for i in range(3)])
print("[H] hombrera bbox", bb(h), flush=True)
print("[R] rodete alto", round(max(p.z for p in ev('v4_rodete')) - min(p.z for p in ev('v4_rodete')), 2), "yugo bbox", bb(ev('v4_yugo')), "correa bbox", bb(ev('v4_correa_torno')), "torno bbox", bb(ev('equip_winch')))
