# T-630.6c12 a04: donde esta la presilla de la correa en la barrena (vertices locales cerca del asa)
import sys
sys.path.insert(0, "./art/source/3d/characters/_scripts/T-630.6c12")
import bpy, bmesh
from mathutils import Vector
bpy.ops.wm.open_mainfile(filepath="./art/source/3d/characters/carburo_hand_drill.blend")
for o in bpy.data.objects:
    if o.type != 'MESH': continue
    me = o.data; bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table()
    seen = set(); k = 0
    for v in bm.verts:
        if v.index in seen: continue
        st = [v]; seen.add(v.index); comp = []
        while st:
            a = st.pop(); comp.append(a)
            for e in a.link_edges:
                b = e.other_vert(a)
                if b.index not in seen: seen.add(b.index); st.append(b)
        P = [o.matrix_world @ c.co * 1000 for c in comp]
        lo = [round(min(p[i] for p in P), 2) for i in range(3)]; hi = [round(max(p[i] for p in P), 2) for i in range(3)]
        if lo[0] > 6.5 and hi[1] < -5 and lo[1] > -22:
            print('[I] %s isla %d verts %d min %s max %s' % (o.name, k, len(comp), lo, hi))
        k += 1
    print('[I]', o.name, 'matrix_world', [round(x, 3) for x in o.matrix_world.translation], 'scale', [round(x, 3) for x in o.matrix_world.to_scale()])
