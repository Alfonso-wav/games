# T-630.5c: islas (componentes conectados) del hilo y del boton: bbox y numero de vertices. Solo lectura.
import bpy, bmesh, numpy as np
bpy.ops.wm.open_mainfile(filepath="C:/Users/usuario/humano_lab/t5c/stage2.blend")
for n in ('outfit_btnthread', 'outfit_button'):
    o = bpy.data.objects[n]; bm = bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table(); seen = set(); k = 0
    print(n)
    for v in bm.verts:
        if v.index in seen: continue
        st = [v]; comp = []; seen.add(v.index)
        while st:
            a = st.pop(); comp.append(a)
            for e in a.link_edges:
                b = e.other_vert(a)
                if b.index not in seen: seen.add(b.index); st.append(b)
        co = np.array([c.co[:] for c in comp]) / 0.001; k += 1
        print("  isla", k, "v", len(comp), "bbox", co.min(0).round(1).tolist(), co.max(0).round(1).tolist(), "centro", co.mean(0).round(1).tolist())
    bm.free()
