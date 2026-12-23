# T-630.6c17 a00: inventario de la mano en el cuerpo base (grupos, tris por hueso dominante, materiales). Solo lectura.
import sys, bpy, bmesh
from mathutils import Vector
a = sys.argv[sys.argv.index('--') + 1:]; bpy.ops.wm.open_mainfile(filepath=a[0])
rig = bpy.data.objects['TinyHuman_body.rig']; b = bpy.data.objects['TinyHuman_body']
print('[R] pose_position', rig.data.pose_position, 'bones', len(rig.data.bones))
print('[G]', [g.name for g in b.vertex_groups if any(k in g.name for k in ('hand', 'thumb', 'index', 'middle', 'ring', 'pinky', 'lowerarm'))])
print('[M]', [m.name for m in b.data.materials])
me = b.data; names = {g.index: g.name for g in b.vertex_groups}
def dom(v):
    return max(v.groups, key=lambda g: g.weight) if v.groups else None
cnt = {}
for p in me.polygons:
    ds = [dom(me.vertices[i]) for i in p.vertices]
    n = names[ds[0].group] if ds[0] else '?'
    cnt[n] = cnt.get(n, 0) + len(p.vertices) - 2
for k in sorted(cnt):
    if any(s in k for s in ('hand', 'thumb', 'index', 'middle', 'ring', 'pinky', 'lowerarm')): print('[T]', k, cnt[k])
for bn in rig.data.bones:
    if any(s in bn.name for s in ('hand', 'lowerarm', 'thumb', 'index', 'middle', 'ring', 'pinky')):
        print('[B]', bn.name, 'par', bn.parent.name if bn.parent else None, 'head', [round(x * 1000, 2) for x in bn.head_local], 'tail', [round(x * 1000, 2) for x in bn.tail_local])
for o in bpy.data.objects:
    if o.type == 'MESH' and o.name.startswith(('v4_ataduras', 'v4_mangas')):
        print('[O]', o.name, [m.name for m in o.data.materials])
print('[O] eyes tris', [(o.name, len(o.data.polygons)) for o in bpy.data.objects if o.name.startswith('eye')])
