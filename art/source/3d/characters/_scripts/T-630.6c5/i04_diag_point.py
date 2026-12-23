# T-630.6c5 i04: donde esta y contra que malla choca cada vertice hundido de la diagonal, y si se ve (rayo libre hacia alguna de 26 direcciones).
# blender -b --python i04_diag_point.py -- <blend>
import sys
sys.path.insert(0, "./art/source/3d/characters/_scripts/T-630.6c1")
from rlib import *
a = sys.argv[sys.argv.index('--') + 1:]; bpy.ops.wm.open_mainfile(filepath=a[0]); rig = bpy.data.objects['TinyHuman_body.rig']
for pz in ('REST', 'POSE'):
    rig.data.pose_position = pz; bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); sc = bpy.context.scene
    oe = bpy.data.objects['v4_diagonal'].evaluated_get(dg); me = oe.data; P = [oe.matrix_world @ v.co for v in me.vertices]
    for n in ('v4_coraza', 'v4_mangas', 'TinyHuman_body', 'outfit_trousers', 'v5_fuelle_axila', 'v5_sisa_der', 'v4_yugo', 'v4_hombrera'):
        T, _ = bvh_of([bpy.data.objects[n]]); L = []
        for i, p in enumerate(P):
            loc, nn, _i, d = T.find_nearest(p)
            if loc and (p - loc).dot(nn) < -.3 * MM and d < 6 * MM: L.append((round(-d / MM, 2), i, tuple(round(c / MM, 1) for c in p)))
        L.sort(); print("[V]", pz, 'dentro de', n, len(L), L[:4])
    # penetracion VISIBLE: caras de otra prenda que asoman por delante de la cara exterior de la correa
    vis = 0; ex = []
    for f in me.polygons:
        c = oe.matrix_world @ f.center; nn = (oe.matrix_world.to_3x3() @ f.normal).normalized()
        if nn.dot(Vector((c.x, c.y, 0))) <= 0: continue
        ok, loc, _n, _i, ob, _m = sc.ray_cast(dg, c + nn * 3e-5, nn, distance=.0012)
        if ok and ob.name != 'v4_diagonal': vis += 1; ex.append((ob.name, round((loc - c).length / MM, 2), tuple(round(x / MM, 1) for x in c)))
    print("[V]", pz, "caras exteriores tapadas a menos de 1,2 mm", vis, ex[:8])
