# T-630.6c12 a03: islas de la barrena (coordenadas locales mm) para localizar el fiador, el gatillo y la guarda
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
        lo = [round(min(p[i] for p in P), 1) for i in range(3)]; hi = [round(max(p[i] for p in P), 1) for i in range(3)]
        faces = len({f.index for c in comp for f in c.link_faces})
        if lo[1] < 0 and lo[2] < 0 or (hi[1] - lo[1]) < 12:
            print('[I] %s isla %d verts %d caras %d  min %s max %s' % (o.name, k, len(comp), faces, lo, hi))
        k += 1
    print('[I]', o.name, 'islas', k, 'parent', o.parent.name if o.parent else None, 'matrix_world T', [round(x * 1000, 2) for x in o.matrix_world.translation])
