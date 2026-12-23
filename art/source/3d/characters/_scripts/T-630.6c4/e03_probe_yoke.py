# T-630.6c4 e03: mapa de capas vistas desde un centro C (esfericas) en REST, para disenar la esclavina.
# blender -b --python e03_probe_yoke.py -- <blend>
import sys
sys.path.insert(0, "./art/source/3d/characters/_scripts/T-630.6c1")
from rlib import *
a = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.open_mainfile(filepath=a[0])
rig = bpy.data.objects['TinyHuman_body.rig']; rig.data.pose_position = 'REST'; bpy.context.view_layer.update()
ob = lambda n: bpy.data.objects[n]
names = ['TinyHuman_body', 'v4_coraza', 'v4_mangas', 'v4_hombrera', 'v4_diagonal', 'v4_geofono', 'v4_geofono_tubo', 'outfit_trousers', 'v4_cinturon']
trees = {n: BVHTree.FromObject(ob(n), bpy.context.evaluated_depsgraph_get()) for n in names}
C = Vector((0.3, 0.8, 71.0))
def hits(d):
    out = []
    for n, T in trees.items():
        o = C.copy()
        while True:
            r = T.ray_cast(o * MM, d, 0.05)
            if r[0] is None: break
            out.append((r[3] / MM + (o - C).length, n)); o = r[0] / MM + d * 0.001
    return sorted(out)
for th in range(0, 360, 30):
    t = math.radians(th); row = []
    for ph in range(10, 100, 10):
        p = math.radians(ph); d = Vector((math.sin(p) * math.sin(t), -math.sin(p) * math.cos(t), math.cos(p)))   # th=0: frente (-Y)
        h = hits(d); row.append("%d:%s" % (ph, ",".join("%s@%.1f" % (n[:6] if n != 'TinyHuman_body' else 'BODY', r) for r, n in h)))
    print("[H] th", th, " | ".join(row))
# perfil del cuello (z, radio medio) para saber el agujero
bd = ob('TinyHuman_body'); me = bd.data
for z0 in range(78, 90, 1):
    Q = [v.co / MM for v in me.vertices if z0 <= v.co.z / MM < z0 + 1 and abs(v.co.x / MM) < 9 and abs(v.co.y / MM - 0.8) < 9]
    if Q: print("[Z] z", z0, "x", round(min(q.x for q in Q), 1), round(max(q.x for q in Q), 1), "y", round(min(q.y for q in Q), 1), round(max(q.y for q in Q), 1))
