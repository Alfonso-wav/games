# T-630.5l: vuelca huesos (rest) y pesos del cuerpo de dos blends y compara. Uso: blender -b --python l1_dump.py -- a.blend b.blend
import bpy, sys, json
out = []
for P in sys.argv[sys.argv.index("--")+1:]:
    bpy.ops.wm.open_mainfile(filepath=P)
    rig = bpy.data.objects['TinyHuman_body.rig']; body = bpy.data.objects['TinyHuman_body']
    bones = {b.name: (tuple(b.head_local), tuple(b.tail_local), b.roll if hasattr(b,'roll') else 0) for b in rig.data.bones}
    mw = {}
    vg = {g.index: g.name for g in body.vertex_groups}
    W = {}
    for v in body.data.vertices:
        W[v.index] = {vg[g.group]: round(g.weight, 4) for g in v.groups}
    out.append((bones, len(body.data.vertices), W, tuple(rig.matrix_world.translation), tuple(rig.scale)))
(b1, n1, w1, t1, s1), (b2, n2, w2, t2, s2) = out
print("[D] huesos", len(b1), len(b2), "mismos nombres", set(b1) == set(b2), "rig loc", t1, t2, "scale", s1, s2)
md = max(max(abs(a - b) for a, b in zip(b1[k][0] + b1[k][1], b2[k][0] + b2[k][1])) for k in b1 if k in b2)
print("[D] max diff huesos rest (m)", md)
print("[D] verts cuerpo", n1, n2)
if n1 == n2:
    nd = 0; mx = 0.0
    for i in range(n1):
        ks = set(w1[i]) | set(w2[i]); d = max((abs(w1[i].get(k, 0) - w2[i].get(k, 0)) for k in ks), default=0)
        if d > 1e-3: nd += 1
        mx = max(mx, d)
    print("[D] vertices con pesos distintos", nd, "max dif peso", mx)
