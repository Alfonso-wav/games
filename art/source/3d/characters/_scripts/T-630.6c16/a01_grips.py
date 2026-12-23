# T-630.6c16 a01: piezas sueltas (islas) de la barrena en coordenadas locales, manguitos y muñecas. Solo lectura.
import bpy, sys
from mathutils import Vector
a = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.open_mainfile(filepath=a[0]); bpy.context.scene.frame_set(1); dg = bpy.context.evaluated_depsgraph_get()
def islands(me):
    p = list(range(len(me.vertices)))
    def f(i):
        while p[i] != i: p[i] = p[p[i]]; i = p[i]
        return i
    for e in me.edges: p[f(e.vertices[0])] = f(e.vertices[1])
    G = {}
    for i in range(len(p)): G.setdefault(f(i), []).append(i)
    return list(G.values())
def rep(n, inv=None, mn=0):
    o = bpy.data.objects[n].evaluated_get(dg); me = o.to_mesh(); M = o.matrix_world
    for g in islands(me):
        if len(g) < mn: continue
        W = [M @ me.vertices[i].co for i in g]; L = [(inv @ w) * 1000 for w in W] if inv else W; W = [w * 1000 for w in W]
        fm = set(p.material_index for p in me.polygons if p.vertices[0] in set(g))
        s = lambda P: ' '.join('%.1f/%.1f' % (min(p[i] for p in P), max(p[i] for p in P)) for i in range(3))
        c = sum(W, Vector()) / len(W); print('  [%s] n%d L %s | W %s c %s mat %s' % (n, len(g), s(L), s(W), [round(v, 1) for v in c], fm))
    o.to_mesh_clear()
root = bpy.data.objects['carburo_hand_drill']; inv = root.matrix_world.inverted()
print('[D] ejes barrena en mundo x', root.matrix_world.col[0][:3], 'y', root.matrix_world.col[1][:3], 'z', root.matrix_world.col[2][:3], 't', root.matrix_world.translation * 1000)
rep('carburo_hand_drill', inv); rep('carburo_drill_fiador', inv)
rep('v4_ataduras_mangas'); rep('v4_mangas'); rep('c14_straps'); rep('c15_correa_asa')
body = bpy.data.objects['TinyHuman_body']; print('[G]', [g.name for g in body.vertex_groups])
print('[M]', [(m.name, [round(x, 3) for x in next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs['Base Color'].default_value[:3]]) for m in bpy.data.materials if m.use_nodes and m.name.startswith(('c2_', 'v4_', 'drill', 'v5_')) and any(n.type == 'BSDF_PRINCIPLED' for n in m.node_tree.nodes)])
