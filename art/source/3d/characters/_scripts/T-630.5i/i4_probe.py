import bpy, bmesh, numpy as np
bpy.ops.wm.open_mainfile(filepath="./art/source/3d/characters/tiny_human_v3d_clothes2.blend")
for nm in ('outfit_jersey', 'outfit_trousers'):
    o = bpy.data.objects[nm]; me = o.data; mw = o.matrix_world; P = np.array([(mw @ v.co)[:] for v in me.vertices]) * 1000
    bm = bmesh.new(); bm.from_mesh(me); bd = [v.index for v in bm.verts if any(e.is_boundary for e in v.link_edges)]
    print(nm, "verts", len(P), "frontera", len(bd), "matrix identidad", np.allclose(np.array(mw), np.eye(4)), "ngons", sum(1 for f in bm.faces if len(f.verts) != 4), "tris", sum(1 for f in bm.faces if len(f.verts) == 3))
    print(" frontera z/x rangos", np.round(P[bd].min(0), 1).tolist(), np.round(P[bd].max(0), 1).tolist())
    if nm == 'outfit_jersey':
        for z0 in range(50, 100, 5):
            s = P[(P[:, 2] >= z0) & (P[:, 2] < z0 + 5)]; print("  z", z0, "n", len(s), "x", round(s[:, 0].min(), 1), round(s[:, 0].max(), 1))
        sel = [i for i in bd if P[i, 0] > 8]; print(" frontera x>8:", np.round(P[sel][:12], 1).tolist())
    # aristas: longitud media y min
    L = np.array([e.calc_length() for e in bm.edges]) * 1000; print(" aristas mm media", L.mean().round(3), "min", L.min().round(3), "max", L.max().round(3))
