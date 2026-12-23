# T-630.5b: inspeccion de peto, tirantes y boton de v3b en reposo (solo lectura): islas por objeto, bbox en mm, bordes abiertos, materiales.
import bpy, bmesh, numpy as np
bpy.ops.wm.open_mainfile(filepath="C:/Users/usuario/humano_lab/t5b/stageB.blend" if False else "./art/source/3d/characters/tiny_human_v3b.blend")
rig = bpy.data.objects['TinyHuman_body.rig']; rig.data.pose_position = 'REST'; bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get()
def islands(me):
    bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table(); seen = set(); out = []
    for v in bm.verts:
        if v.index in seen: continue
        st = [v]; seen.add(v.index); comp = []
        while st:
            a = st.pop(); comp.append(a)
            for e in a.link_edges:
                b = e.other_vert(a)
                if b.index not in seen: seen.add(b.index); st.append(b)
        out.append(comp)
    res = []
    for comp in out:
        P = np.array([c.co[:] for c in comp]) * 1e3; res.append((len(comp), P.min(0).round(1).tolist(), P.max(0).round(1).tolist()))
    bm.free(); return res
for n in ('outfit_peto_front', 'outfit_peto_back', 'outfit_strap_L', 'outfit_strap_R', 'outfit_button', 'outfit_btnthread', 'outfit_peto_ties'):
    o = bpy.data.objects[n]; eo = o.evaluated_get(dg); me = eo.to_mesh(); P = np.array([v.co[:] for v in me.vertices]) * 1e3
    bad = sum(1 for e in me.edges if sum(1 for p in me.polygons if e.index in [x for x in []]) == 0) if False else 0
    bm = bmesh.new(); bm.from_mesh(me); nb = sum(1 for e in bm.edges if e.is_boundary); bm.free()
    print(n, "verts", len(me.vertices), "polys", len(me.polygons), "bbox", P.min(0).round(1).tolist(), P.max(0).round(1).tolist(), "bordes abiertos", nb, "mats", [m.name for m in o.data.materials], "islas", islands(o.data)[:6])
    eo.to_mesh_clear()
