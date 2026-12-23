# T-630.5i: diagnostico del cuadrado negro del cabestrante (equip_winch). Solo lectura.
import bpy, bmesh, numpy as np
bpy.ops.wm.open_mainfile(filepath="./art/source/3d/characters/tiny_human_v3d_clothes2.blend")
o = bpy.data.objects['equip_winch']; me = o.data; mw = o.matrix_world
bm = bmesh.new(); bm.from_mesh(me); bm.edges.ensure_lookup_table(); bm.faces.ensure_lookup_table()
bd = [e for e in bm.edges if e.is_boundary]; nm = [e for e in bm.edges if not e.is_manifold and not e.is_boundary]
print("verts", len(bm.verts), "faces", len(bm.faces), "boundary", len(bd), "nonmanifold", len(nm))
for e in bd[:40]:
    c = (mw @ ((e.verts[0].co + e.verts[1].co) / 2)) * 1000; print("  borde", np.round(c[:], 2).tolist(), "len mm", round(e.calc_length() * 1000, 2))
# caras con normal hacia dentro (volumen firmado por trozo conexo)
import mathutils
seen = set(); k = 0
for f0 in bm.faces:
    if f0.index in seen: continue
    st = [f0]; comp = []; seen.add(f0.index)
    while st:
        f = st.pop(); comp.append(f)
        for e in f.edges:
            for g in e.link_faces:
                if g.index not in seen: seen.add(g.index); st.append(g)
    vol = sum(f.calc_center_median().dot(f.normal) * f.calc_area() / 3 for f in comp)
    bb = np.array([(mw @ v.co)[:] for f in comp for v in f.verts]) * 1000
    print("trozo", k, "caras", len(comp), "volumen mm3", round(vol * 1e9, 3), "bbox", bb.min(0).round(2).tolist(), bb.max(0).round(2).tolist()); k += 1
# UV: caras en zona atlas
uv = me.uv_layers[0].data
ar = []
for p in me.polygons:
    us = np.array([uv[l].uv[:] for l in p.loop_indices]); ar.append((p.index, us.mean(0).round(3).tolist(), round(float(np.ptp(us[:, 0]) * np.ptp(us[:, 1])), 5)))
big = sorted(ar, key=lambda t: -t[2])[:6]; print("caras UV mayores", big)
im = bpy.data.images['tiny_human_v3_equip_albedo.png'] if 'tiny_human_v3_equip_albedo.png' in bpy.data.images else None
print([i.name for i in bpy.data.images])
