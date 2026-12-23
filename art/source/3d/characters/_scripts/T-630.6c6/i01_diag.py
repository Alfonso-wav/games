# T-630.6c6 i01: bordes de la coraza (anillos), canto bajo contra cinturon por angulo, islas de cinturon/diagonal/grapas, talon de la mano izquierda.
# blender -b --python i01_diag.py -- <blend>
import sys, math
sys.path.insert(0, "./art/source/3d/characters/_scripts/T-630.6c1")
from rlib import *
a = sys.argv[sys.argv.index('--') + 1:]; bpy.ops.wm.open_mainfile(filepath=a[0]); ob = lambda n: bpy.data.objects[n]; rig = ob('TinyHuman_body.rig')
def pose(p): rig.data.pose_position = p; bpy.context.view_layer.update()
def world(o):   # sin solidify: puntos de la malla base posada
    md = [m for m in o.modifiers if m.type == 'SOLIDIFY']; old = [m.show_viewport for m in md]
    for m in md: m.show_viewport = False
    bpy.context.view_layer.update(); oe = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = oe.to_mesh(); P = [oe.matrix_world @ v.co / MM for v in me.vertices]; oe.to_mesh_clear()
    for m, x in zip(md, old): m.show_viewport = x
    bpy.context.view_layer.update(); return P
def loops(o):
    bm = bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table(); E = {e for e in bm.edges if e.is_boundary}; LL = []
    while E:
        e = E.pop(); L = [e.verts[0], e.verts[1]]
        while True:
            x = next((x for x in L[-1].link_edges if x in E), None)
            if x is None: break
            E.discard(x); L.append(x.other_vert(L[-1]))
        LL.append([v.index for v in L]);
    return LL
f1 = lambda p: '(%.1f %.1f %.1f)' % tuple(p)
cz = ob('v4_coraza'); print('[C] solidify', [(m.thickness / MM, m.offset, m.use_rim) for m in cz.modifiers if m.type == 'SOLIDIFY'], 'mats', [m.name for m in cz.data.materials], 'verts', len(cz.data.vertices), 'polys', len(cz.data.polygons))
CL = loops(cz); PR = {}
for pz in ('REST', 'POSE'):
    pose(pz); PR[pz] = world(cz)
for L in CL:
    cl = L[0] == L[-1]; P = [PR['REST'][i] for i in L]; print('[C] lazo', len(L), 'cerrado', cl, 'caja', f1([min(p[k] for p in P) for k in range(3)]), f1([max(p[k] for p in P) for k in range(3)]))
    if min(p.z for p in P) > 55 and len(L) > 12: print('[C]   REST', ' '.join(f1(p) for p in P[::1])); print('[C]   POSE', ' '.join(f1(PR['POSE'][i]) for i in L[::1]))
for pz in ('REST', 'POSE'):
    pose(pz); TB, _ = bvh_of([ob('v4_cinturon')]); TT, _ = bvh_of([ob('outfit_trousers')]); TC, _ = bvh_of([cz]); print('[K]', pz, 'ang: canto coraza z/r | cinturon canto alto z, r int, r ext a z=50 | pantalon z alto')
    Pc = PR[pz]; low = [L for L in CL if min(PR['REST'][i].z for i in L) < 50]; BW = world(ob('v4_cinturon')); TW = world(ob('outfit_trousers'))
    ang = lambda p: math.degrees(math.atan2(p.x, -(p.y - .3))) % 360; dst = lambda A, B: abs((A - B + 180) % 360 - 180)
    for t in range(0, 360, 15):
        c = [Pc[i] for L in low for i in L if dst(ang(Pc[i]), t) < 9]; b = [p for p in BW if dst(ang(p), t) < 9]; tr = [p for p in TW if dst(ang(p), t) < 9]
        rr = lambda p: math.hypot(p.x, p.y - .3); bt = max(b, key=lambda p: p.z) if b else None
        print('[K] %3d' % t, 'coraza', [(round(p.z, 1), round(rr(p), 1)) for p in c][:4], 'cint', (round(min(p.z for p in b), 1), round(max(p.z for p in b), 1), 'r %.1f-%.1f' % (min(map(rr, b)), max(map(rr, b)))) if b else None, 'pant', (round(max(p.z for p in tr), 1), round(max(rr(p) for p in tr if p.z > max(q.z for q in tr) - 2), 1)) if tr else None)
pose('REST'); D = world(ob('v4_diagonal')); print('[D] diagonal REST', ' '.join(f1(sum((D[i * 4 + k] for k in range(4)), Vector()) / 4) for i in range(28)))
Y = world(ob('v4_yugo')); LY = loops(ob('v4_yugo'))
for L in LY: print('[Y] lazo yugo', len(L), ' '.join(f1(Y[i]) for i in L))
g = ob('v4_grapas'); print('[G] grapas', ' '.join(f1(p) for p in world(g)[:16])); print('[G] parche mats', [m.name for m in ob('v4_parche').data.materials], 'centro', f1(sum(world(ob('v4_parche')), Vector()) / 49))
