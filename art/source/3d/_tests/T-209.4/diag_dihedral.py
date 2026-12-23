"""Diedros altos de Orox_body en la cara (|x|<0.3, 1.0<z<1.30, y frontal). Uso: -- [blend]"""
import bpy, bmesh, sys, numpy as np, math
a = sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
bpy.ops.wm.open_mainfile(filepath=a[0] if a else "./art/source/3d/characters/orox_v3.blend")
ob = bpy.data.objects["Orox_body"]
bm = bmesh.new(); bm.from_mesh(ob.data); bm.edges.ensure_lookup_table()
rows = []
for e in bm.edges:
    if len(e.link_faces) != 2: continue
    m = (e.verts[0].co + e.verts[1].co) / 2
    if not (1.0 < m.z < 1.30 and abs(m.x) < .3 and m.y < -0.2): continue
    ang = math.degrees(e.calc_face_angle(0))
    if math.hypot(abs(m.x)-0.075, m.z-1.165) < 0.075: continue
    rows.append((ang, m.x, m.z, m.y))
rows.sort(reverse=True)
print("N", len(rows), "p50 %.1f p95 %.1f p99 %.1f max %.1f" % tuple(np.percentile([r[0] for r in rows], [50, 95, 99, 100])))
print("EDGES>8deg", sum(1 for r in rows if r[0] > 8))
for r in rows[:25]: print("D %.1f x=%.3f z=%.3f y=%.3f" % r)
