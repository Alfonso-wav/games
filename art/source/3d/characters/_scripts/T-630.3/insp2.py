import bpy
arm=bpy.data.objects['TinyHuman_body.rig']
bpy.context.view_layer.update()
for n in ['Root','pelvis','spine_03','head','neck_01','hand_l','hand_r','lowerarm_l','lowerarm_r','upperarm_l','upperarm_r','calf_l','calf_r','foot_l','foot_r','thigh_l','thigh_r','ball_l']:
    pb=arm.pose.bones[n]
    print(n,[round(x*1000,1) for x in pb.head],[round(x*1000,1) for x in pb.tail], [round(x,1) for x in [__import__('math').degrees(a) for a in pb.matrix.to_euler()]])
dg=bpy.context.evaluated_depsgraph_get()
ob=bpy.data.objects['TinyHuman_body'].evaluated_get(dg)
m=ob.to_mesh()
import mathutils
zs=[v.co.z for v in m.vertices]; ys=[v.co.y for v in m.vertices]; xs=[v.co.x for v in m.vertices]
print("posed bbox mm",min(xs)*1000,max(xs)*1000,min(ys)*1000,max(ys)*1000,min(zs)*1000,max(zs)*1000)
print(len(bpy.data.objects['TinyHuman_body'].data.uv_layers), [a.name for a in bpy.data.objects['TinyHuman_body'].data.attributes][:10])
print([vg.name for vg in bpy.data.objects['TinyHuman_body'].vertex_groups][:60])
for mt in bpy.data.materials: print("MAT",mt.name)
