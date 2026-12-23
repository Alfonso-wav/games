# Sondeo del cuerpo en reposo: secciones y feet. Solo lectura.
import bpy, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
b=bpy.data.objects['TinyHuman_body']; print("mw", b.matrix_world.to_translation(), b.matrix_world.to_scale())
arm=bpy.data.objects['TinyHuman_body.rig']; print("pose_position", arm.data.pose_position)
me=b.data; me.calc_loop_triangles()
V=[tuple(v.co*1000) for v in me.vertices]; T=[tuple(t.vertices) for t in me.loop_triangles]
bv=BVHTree.FromPolygons(V,T)
def sec(z,yc=1.0,n=24):
    pts=[]
    for i in range(n):
        a=6.2832*i/n; d=Vector((np.sin(a),-np.cos(a),0))
        r=bv.ray_cast(Vector((0,yc,z)),d,40)
        pts.append(r[3] if r[0] else -1)
    return pts
for z in (46,50,55,60,65,70,74,78,80):
    s=sec(z); print(z,"front %.1f left %.1f back %.1f right %.1f"%(s[0],s[6],s[12],s[18]))
za=np.array(V)
print("foot L verts y range", za[(za[:,2]<7)&(za[:,0]>0)][:,1].min(), za[(za[:,2]<7)&(za[:,0]>0)][:,1].max())
print("min z", za[:,2].min())
# hand L vertices bbox
h=za[(za[:,0]>20)]; print("hand L bbox", h.min(0), h.max(0), len(h))
# fingers present? count verts near x>26,y<-14
print("neck width z84:", [ round(x,1) for x in sec(84.2, -1.0,8)])
