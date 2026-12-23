# UV del jersey por zonas + dibuja el layout sobre el atlas. Uso: -- <blend> <out.png>
import bpy, sys, bmesh
a = sys.argv[sys.argv.index("--")+1:]
bpy.ops.wm.open_mainfile(filepath=a[0])
o = bpy.data.objects['outfit_jersey']
me = o.data
print("uv layers", [u.name for u in me.uv_layers], "mats", [m.name for m in me.materials])
uv = me.uv_layers.active.data
import mathutils
def zone(c):
    x, y, z = c[0]*1000, c[1]*1000, c[2]*1000
    if z > 80: return 'neck'
    if abs(x) > 24 and z < 66: return 'cuff'
    if abs(x) > 18: return 'sleeve'
    return 'torso'
bb = {}
for p in me.polygons:
    c = p.center
    z = zone(c)
    for li in p.loop_indices:
        u, v = uv[li].uv
        b = bb.setdefault(z, [9, 9, -9, -9]); b[0] = min(b[0], u); b[1] = min(b[1], v); b[2] = max(b[2], u); b[3] = max(b[3], v)
for k, v in bb.items(): print(k, [round(t, 3) for t in v])
# layout png
import json
json.dump([[zone(p.center), [list(uv[li].uv) for li in p.loop_indices]] for p in me.polygons], open(a[1]+".json","w"))
sys.exit(0)
from PIL import Image, ImageDraw
S = 1024
im = Image.new('RGB', (S, S), (20, 20, 20)); dr = ImageDraw.Draw(im)
col = {'neck': (255, 80, 80), 'cuff': (80, 255, 80), 'sleeve': (80, 160, 255), 'torso': (200, 200, 90)}
for p in me.polygons:
    z = zone(p.center)
    pts = [(uv[li].uv[0]*S, (1-uv[li].uv[1])*S) for li in p.loop_indices]
    dr.polygon(pts, outline=col[z])
im.save(a[1])
