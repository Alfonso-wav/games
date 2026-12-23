# T-630.5a fase 0: inspeccion de tiny_human_v2.blend (solo lectura)
import bpy
from mathutils import Vector
M=0.001
bpy.ops.wm.open_mainfile(filepath="./art/source/3d/characters/tiny_human_v2.blend")
rig=bpy.data.objects['TinyHuman_body.rig']; ad=rig.animation_data
print("acciones",[a.name for a in bpy.data.actions],"activa",ad.action.name if ad.action else None,"huesos",len(rig.data.bones))
bpy.context.scene.frame_set(1)
for o in sorted(bpy.data.objects,key=lambda o:o.name):
    if o.type=='MESH':
        vs=[o.matrix_world@v.co for v in o.data.vertices]
        if not vs: continue
        mn=[min(v[i] for v in vs)/M for i in range(3)]; mx=[max(v[i] for v in vs)/M for i in range(3)]
        tr=sum(len(p.vertices)-2 for p in o.data.polygons)
        print(o.name,"tris",tr,"verts",len(vs),"parent",o.parent.name if o.parent else None,"mods",[m.type for m in o.modifiers],"bbox",[round(c,1) for c in mn],[round(c,1) for c in mx])
for n in ('head','jaw','neck_01','clavicle_r','upperarm_r','hand_l','hand_r','spine_05','spine_01','pelvis'):
    b=rig.pose.bones.get(n)
    if b: print(n,[round(c/M,1) for c in b.head],[round(c/M,1) for c in b.tail])
print([b.name for b in rig.data.bones if 'head' in b.name or 'jaw' in b.name or 'neck' in b.name or 'clav' in b.name or 'spine' in b.name])
