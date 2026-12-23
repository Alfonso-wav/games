# T-630.6c5 i02: medidas para reconstruir: bordes de la coraza, hilo, rampa de laton, apoyo de la bufanda, radios de manga.
# blender -b --python i02_probe.py -- <blend>
import sys
sys.path.insert(0, "./art/source/3d/characters/_scripts/T-630.6c1")
from rlib import *
a = sys.argv[sys.argv.index('--') + 1:]; bpy.ops.wm.open_mainfile(filepath=a[0])
ob = lambda n: bpy.data.objects[n]; rig = ob('TinyHuman_body.rig'); rig.data.pose_position = 'REST'; bpy.context.view_layer.update()
r1 = lambda v: tuple(round(x, 1) for x in v)
def l2h(c): return '#' + ''.join('%02X' % max(0, min(255, round(255 * (x * 12.92 if x <= .0031308 else 1.055 * x ** (1 / 2.4) - .055)))) for x in c[:3])
def loops(o):
    bm = bmesh.new(); bm.from_mesh(o.data); E = {e for e in bm.edges if e.is_boundary}; out = []
    while E:
        e = E.pop(); L = [e.verts[0], e.verts[1]]
        while True:
            n = next((x for x in L[-1].link_edges if x in E), None)
            if n is None: break
            E.discard(n); L.append(n.other_vert(L[-1]))
        out.append([o.matrix_world @ v.co / MM for v in L])
    bm.free(); return out
for n in ('v4_coraza', 'v4_yugo'):
    for L in loops(ob(n)):
        print("[L]", n, len(L), "cerrado", (L[0] - L[-1]).length < 1e-4, r1([min(p[i] for p in L) for i in range(3)]), r1([max(p[i] for p in L) for i in range(3)]))
        if n == 'v4_coraza': print("[L]    ", [r1(p) for p in L[::3]])
o = ob('equip_thread'); P = [o.matrix_world @ v.co / MM for v in o.data.vertices]; print("[T] hilo verts", len(P));
seg = 1
for i in range(0, len(P), max(1, len(P) // 70)): print(r1(P[i]), end=' ')
print(); print("[T] ultimos", [r1(p) for p in P[-40:]])
print("[T] grupos", [g.name for g in o.vertex_groups], "padre", o.parent and o.parent.name)
for nm in ('c3_laton_torno', 'c2_laton', 'c2_membrana', 'v4_goma', 'c2_lona'):
    for nd in bpy.data.materials[nm].node_tree.nodes:
        if nd.type == 'VALTORGB': print("[C]", nm, [(round(e.position, 3), l2h(e.color)) for e in nd.color_ramp.elements], [l.from_node.name + '.' + l.from_socket.name for l in nd.inputs[0].links])
        elif nd.type not in ('OUTPUT_MATERIAL',): print("[C]", nm, nd.type, nd.name, [(i.name, round(i.default_value, 3)) for i in nd.inputs if i.type == 'VALUE' and i.name in ('Scale', 'Detail', 'Fac', 'Factor', 'Strength', 'Metallic', 'Roughness')])
body = ob('TinyHuman_body'); Tb, _ = bvh_of([body]); Ty, _ = bvh_of([ob('v4_yugo')]); Tm, _ = bvh_of([ob('v4_mangas')]); Tc, _ = bvh_of([ob('v4_coraza')])
C = Vector((.3, .8, 0))
for k in range(0, 360, 30):
    th = math.radians(k); d = Vector((math.sin(th), -math.cos(th), 0)); row = []
    for z in (82, 83, 84, 85, 86, 87, 88): x, _ = ray(Tb, C + Vector((0, 0, z)), d, 30); row.append(round(x, 1) if x else None)
    sup = []
    for rho in (5, 6, 7, 8, 9, 10, 11, 12, 13):
        o_ = C + d * rho; z = []
        for T in (Tb, Ty):
            x, _ = ray(T, Vector((o_.x, o_.y, 87.2)), (0, 0, -1), 14); z.append(round(87.2 - x, 1) if x is not None else None)
        sup.append(tuple(z))
    print("[N] th", k, "cuello r(z82..88)", row, "apoyo z (cuerpo,yugo) rho5..13", sup)
hd = [v for v in body.data.vertices if (body.matrix_world @ v.co).z / MM > 85 and (body.matrix_world @ v.co).y / MM < -5]; print("[H] menton zmin", round(min((body.matrix_world @ v.co).z for v in hd) / MM, 1))
for s in 'lr':
    h, e, w = [rig.matrix_world @ x / MM for x in (rig.pose.bones['upperarm_' + s].head, rig.pose.bones['upperarm_' + s].tail, rig.pose.bones['lowerarm_' + s].tail)]
    for A, B, nm in ((h, e, 'sup'), (e, w, 'ante')):
        for t in (-.4, -.2, 0, .2, .4, .6, .8, 1.0):
            if nm == 'ante' and t < 0: continue
            c = A + (B - A) * t; ax, D = circ_dirs(B - A, 12); f = lambda T, m: [round(x, 1) if x is not None else None for x in [ray(T, c, d, m)[0] for d in D]]
            print("[S]", s, nm, t, r1(c), "cuerpo", f(Tb, 20), "manga", f(Tm, 20), "coraza", f(Tc, 20) if t < .5 and nm == 'sup' else '')
    g = {}
    for v in body.data.vertices:
        p = body.matrix_world @ v.co / MM
        if (p - (e + (w - e) * .85)).length < 4:
            for q in v.groups: g[body.vertex_groups[q.group].name] = g.get(body.vertex_groups[q.group].name, 0) + q.weight
    print("[W] pesos muneca", s, {k: round(v, 1) for k, v in g.items()})
print("[P] padres", {o.name: (o.parent.name if o.parent else None, [m.type for m in o.modifiers]) for o in bpy.data.objects if o.name.startswith('v4_')})
