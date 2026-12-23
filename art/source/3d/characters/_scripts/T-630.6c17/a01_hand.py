# T-630.6c17 a01: region de la mano en el cuerpo: vertices con peso de mano/dedos, tris, extension a lo largo del antebrazo. Solo lectura.
import sys, bpy
from mathutils import Vector
a = sys.argv[sys.argv.index('--') + 1:]; bpy.ops.wm.open_mainfile(filepath=a[0])
rig = bpy.data.objects['TinyHuman_body.rig']; b = bpy.data.objects['TinyHuman_body']; me = b.data
print('[W] matrix_world', [[round(x, 3) for x in r] for r in b.matrix_world])
names = {g.index: g.name for g in b.vertex_groups}
for side in ('l', 'r'):
    H = {n for n in names.values() if n.endswith('_' + side) and any(k in n for k in ('hand', 'thumb', 'index', 'middle', 'ring', 'pinky'))}
    LA = 'lowerarm_' + side
    hv = {}
    for v in me.vertices:
        w = sum(g.weight for g in v.groups if names[g.group] in H)
        if w > 0.5: hv[v.index] = w
    tris = sum(len(p.vertices) - 2 for p in me.polygons if all(i in hv for i in p.vertices))
    P = [me.vertices[i].co * 1000 for i in hv]
    ha = rig.data.bones['hand_' + side]; la = rig.data.bones[LA]
    ax = (la.tail_local - la.head_local).normalized()
    ts = sorted((p - la.head_local * 1000).dot(ax) for p in P)
    print('[H]', side, 'verts', len(hv), 'tris full-hand', tris, 'axial range mm (from elbow)', round(ts[0], 2), round(ts[-1], 2), 'wrist at', round((ha.head_local - la.head_local).dot(ax) * 1000, 2), 'forearm len', round(la.length * 1000, 2))
    # perfil de radio del antebrazo cerca de la muñeca: vertices con peso lowerarm > 0.5
    R = []
    for v in me.vertices:
        w = sum(g.weight for g in v.groups if names[g.group] == LA)
        if w > .5:
            q = v.co * 1000 - la.head_local * 1000; t = q.dot(ax); r = (q - ax * t).length; R.append((t, r))
    R.sort(); print('[F] antebrazo t..r (cada 8):', [(round(t, 1), round(r, 2)) for t, r in R[::max(1, len(R) // 14)]])
    # dedos presentes: vertices con peso por dedo
    for f in ('thumb', 'index', 'middle', 'ring', 'pinky'):
        n = sum(1 for v in me.vertices if sum(g.weight for g in v.groups if names[g.group].startswith(f) and names[g.group].endswith('_' + side)) > .5)
        print('[D]', side, f, n)
