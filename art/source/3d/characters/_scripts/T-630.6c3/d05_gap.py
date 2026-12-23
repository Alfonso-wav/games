# T-630.6c3 d05: por que queda piel en la zona trasera del cuello: que prenda la "cubre" segun el rayo por la normal. REST, mm.
import sys
sys.path.insert(0, "./art/source/3d/characters/_scripts/T-630.6c1")
from rlib import *
a = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.open_mainfile(filepath=a[0])
rig = bpy.data.objects['TinyHuman_body.rig']; rig.data.pose_position = 'REST'; bpy.context.view_layer.update()
ob = lambda n: bpy.data.objects[n]
body = ob('TinyHuman_body')
names = ['v4_coraza', 'v4_mangas', 'v4_hombrera', 'outfit_trousers', 'v4_yugo', 'v4_rodete']
TT = {n: bvh_of([ob(n)])[0] for n in names}
me = body.data
cnt = 0
for v in me.vertices:
    p = v.co / MM
    if not (74 <= p.z <= 82) or not (1.0 <= p.x <= 7.0) or p.y < 0.5: continue
    n = v.normal.normalized(); res = {}
    for k, T in TT.items():
        d, _ = ray(T, p + n * 0.05, n, 6.0); res[k] = None if d is None else round(d, 2)
    if cnt < 25: print("[G]", [round(c, 1) for c in p], [round(c, 2) for c in n], res)
    cnt += 1
print("[G] n", cnt)
