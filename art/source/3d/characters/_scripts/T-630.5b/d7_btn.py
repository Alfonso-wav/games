# T-630.5b: anatomia del boton v3b: perfil polar de la cara y el canto, aristas marcadas, normales, UV.
import bpy, bmesh, numpy as np
bpy.ops.wm.open_mainfile(filepath="./art/source/3d/characters/tiny_human_v3b.blend")
o = bpy.data.objects['outfit_button']; me = o.data
print("smooth polys", sum(p.use_smooth for p in me.polygons), "de", len(me.polygons), "sharp edges", sum(e.use_edge_sharp for e in me.edges), "uvs", [u.name for u in me.uv_layers], "attrs", [a.name for a in me.attributes])
V = np.array([v.co[:] for v in me.vertices]) * 1e3; c = V.mean(0); u, s, vt = np.linalg.svd(V - c); a1, a2, ax = vt
d = (V - c) @ ax; x = (V - c) @ a1; y = (V - c) @ a2; r = np.hypot(x, y); th = np.degrees(np.arctan2(y, x))
print("d range", d.min().round(2), d.max().round(2), "r range", r.min().round(2), r.max().round(2))
# anillos por d
for lo, hi in ((-1.3, -0.9), (-0.9, -0.4), (-0.4, 0.4), (0.4, 0.9), (0.9, 1.3)):
    m = (d >= lo) & (d < hi); print("d[%.1f,%.1f] n=%d r %.2f..%.2f" % (lo, hi, m.sum(), r[m].min() if m.any() else 0, r[m].max() if m.any() else 0))
# perfil del canto: para sectores de 15 grados el r maximo
mx = [(int(t), round(float(r[(th >= t) & (th < t + 15)].max()), 2)) for t in range(-180, 180, 15) if ((th >= t) & (th < t + 15)).any()]
print("r max por sector", mx)
# agujeros: vertices con r<2.5 cerca de la cara
print("verts r<3:", int((r < 3).sum()), "tipos de poligonos", {n: sum(1 for p in me.polygons if len(p.vertices) == n) for n in (3, 4, 5, 6, 7, 8)})
hole = [(round(float(x[i]), 2), round(float(y[i]), 2), round(float(d[i]), 2)) for i in range(len(V)) if r[i] < 3.2 and d[i] > 0.3]
print("cara central", hole[:40])
T = bpy.data.objects['outfit_btnthread']; Tp = np.array([v.co[:] for v in T.data.vertices]) * 1e3; tl = (Tp - c)
print("hilo en eje local x,y,d min", np.c_[tl @ a1, tl @ a2, tl @ ax].min(0).round(2), "max", np.c_[tl @ a1, tl @ a2, tl @ ax].max(0).round(2))
print("ejes", a1.round(3), a2.round(3), ax.round(3))
