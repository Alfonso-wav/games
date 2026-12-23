# T-630.5g: inspeccion de tirantes y pantalon en v3d_clothes (solo lectura, reposo).
import bpy, numpy as np
M = 0.001
bpy.ops.wm.open_mainfile(filepath="./art/source/3d/characters/tiny_human_v3d_clothes.blend")
rig = bpy.data.objects['TinyHuman_body.rig']; rig.data.pose_position = 'REST'; bpy.context.view_layer.update()
for nm in ('outfit_strap_R',):
    o = bpy.data.objects[nm]; co = np.array([v.co[:] for v in o.data.vertices]) / M; ax = np.array([d.vector[:] for d in o.data.attributes['aux'].data])
    N = len(co) // 6; print(nm, "anillos", N, "verts", len(co), "mats", [m.name for m in o.data.materials], "uv", [u.name for u in o.data.uv_layers])
    for i in range(N):
        r = co[i*6:(i+1)*6]; c = r.mean(0); ext = r.max(0) - r.min(0)
        print(i, "c", c.round(2).tolist(), "ext", ext.round(2).tolist(), "aux0", ax[i*6:(i+1)*6, 0].round(2).tolist()[:3], "aux1", ax[i*6, 1].round(2), "aux2", ax[i*6, 2].round(2))
tr = bpy.data.objects['outfit_trousers']; co = np.array([v.co[:] for v in tr.data.vertices]) / M
print("pantalon verts", len(co), "tris", sum(len(p.vertices)-2 for p in tr.data.polygons))
for z in (4, 8, 12, 16, 20, 24, 28, 32, 36, 40, 44, 48):
    for sd in (1, -1):
        m = (np.abs(co[:, 2] - z) < 0.6) & (co[:, 0] * sd > 0)
        if m.sum() > 3: c = co[m]; print("z", z, "lado", sd, "n", m.sum(), "cx %.2f cy %.2f rx %.2f ry %.2f" % (c[:, 0].mean(), c[:, 1].mean(), (c[:, 0].max()-c[:, 0].min())/2, (c[:, 1].max()-c[:, 1].min())/2))
for n in ('outfit_trousers', 'outfit_boots', 'outfit_soles', 'outfit_lacing', 'outfit_jersey'):
    o = bpy.data.objects[n]; u = np.array([l.uv[:] for l in o.data.uv_layers[0].data]); print(n, "uv", u.min(0).round(4).tolist(), u.max(0).round(4).tolist(), "mat", [m.name for m in o.data.materials])
