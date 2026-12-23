import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
M=0.001
bpy.ops.wm.open_mainfile(filepath="./art/source/3d/characters/tiny_human_v2.blend")
rig=bpy.data.objects['TinyHuman_body.rig']; rig.data.pose_position='REST'; bpy.context.view_layer.update()
dg=bpy.context.evaluated_depsgraph_get()
def bv(n): return BVHTree.FromObject(bpy.data.objects[n],dg)
B={n:bv(n) for n in ('TinyHuman_body','outfit_jersey','outfit_strap_R','outfit_button','hair_cards')}
for x in (-3,-5,-7,-9,-11,-13):
    row=[]
    for y in (-3,0,3):
        r={}
        for n,b in B.items():
            h=b.ray_cast(Vector((x*M,y*M,0.14)),Vector((0,0,-1)),0.2)
            r[n[:9]]=round(h[0].z/M,1) if h[0] else None
        row.append((y,r))
    print("x",x,row)
ys=[v.co.y/M for n in ('outfit_jersey','outfit_trousers','outfit_peto_front','outfit_peto_back','outfit_strap_R','outfit_strap_L') for v in bpy.data.objects[n].data.vertices if abs(v.co.x)<9*M and 40*M<v.co.z<76*M]
print("DEPTH REST",min(ys),max(ys),max(ys)-min(ys))
bd=bpy.data.objects['TinyHuman_body']
yb=[v.co.y/M for v in bd.data.vertices if abs(v.co.x)<9*M and 40*M<v.co.z<76*M]; print("body y",min(yb),max(yb),max(yb)-min(yb))
yj=[v.co.y/M for v in bpy.data.objects['outfit_jersey'].data.vertices if abs(v.co.x)<9*M and 40*M<v.co.z<76*M]; print("jersey y",min(yj),max(yj))
for n in ('outfit_peto_front','outfit_peto_back'):
    yy=[v.co.y/M for v in bpy.data.objects[n].data.vertices if abs(v.co.x)<9*M and 40*M<v.co.z<76*M]; print(n,min(yy),max(yy))
for b in ('hand_l','lowerarm_l','lowerarm_r','hand_r','calf_l','calf_r','foot_l','foot_r','thigh_l'):
    bb=rig.data.bones[b]; print(b,[round(c/M,1) for c in bb.head_local],[round(c/M,1) for c in bb.tail_local])
