import bpy, bmesh, math, numpy as np
from mathutils import Vector

SIDES = 5; STEPS = 5
PX = -0.62            # new stick axis x (hand rest frame); was -0.585
D = PX - (-0.585)
R_ARC = 0.041
ZS = [0.72 + (i - 1.5) * 0.034 for i in range(4)]

arm = bpy.data.objects['Armature']
body = bpy.data.objects['tento_body']
me = body.data
vg = body.vertex_groups['RightHand'].index

def tris(o):
    return sum(len(p.vertices) - 2 for p in o.data.polygons)

t0 = sum(tris(o) for o in bpy.data.objects if o.type == 'MESH' and o.name != 'A3ground')

# ---------- 1. palm: cut the paddle in front of ring x=-0.56 ----------
bm = bmesh.new(); bm.from_mesh(me)
dl = bm.verts.layers.deform.active
def inpaw(v):
    w = v[dl].get(vg, 0)
    return w > 0.5 and v.co.x < -0.58 and v.co.x > -0.70
dele = [v for v in bm.verts if inpaw(v)]
print('verts deleted', len(dele))
bmesh.ops.delete(bm, geom=dele, context='VERTS')
bm.verts.ensure_lookup_table(); bm.edges.ensure_lookup_table()
bnd = [e for e in bm.edges if e.is_boundary]
print('boundary edges', len(bnd), set(round(v.co.x, 3) for e in bnd for v in e.verts))
# ordered loop
loop = bnd
vs = list({v for e in loop for v in e.verts})
ctr = sum((v.co for v in vs), Vector()) / len(vs)
print('boundary ctr', tuple(round(c, 3) for c in ctr), 'n', len(vs))

def mk_ring(src_verts, x, sy, sz):
    nv = []
    for v in src_verts:
        n = bm.verts.new((x, ctr.y + (v.co.y - ctr.y) * sy, ctr.z + (v.co.z - ctr.z) * sz))
        n[dl][vg] = 1.0
        nv.append(n)
    return nv
vs.sort(key=lambda v: math.atan2(v.co.z - ctr.z, v.co.y - ctr.y))
ringC = mk_ring(vs, -0.592, 0.78, 0.86)
n = len(vs)
newf = []
for i in range(n):
    a, b = vs[i], vs[(i + 1) % n]
    c, d = ringC[(i + 1) % n], ringC[i]
    newf.append(bm.faces.new((a, b, c, d)))
newf.append(bm.faces.new(ringC[::-1]))
bm.faces.ensure_lookup_table()
axis = Vector((1, 0, 0))
for f in newf:
    f.normal_update()
    cen = f.calc_center_median()
    out = Vector((0, cen.y - ctr.y, cen.z - ctr.z))
    if len(f.verts) == 4:
        if f.normal.dot(out) < 0: f.normal_flip()
    else:
        if f.normal.x > 0: f.normal_flip()
    f.smooth = True; f.material_index = 2
bm.to_mesh(me); bm.free(); me.update()
t1 = sum(tris(o) for o in bpy.data.objects if o.type == 'MESH' and o.name != 'A3ground')
print('tris after palm', t1, 'was', t0)
