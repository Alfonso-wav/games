# T-630.6c15 acabado: mide suelas y llama; con LIFT=<mm> sube el cuerpo entero (hueso raiz en la accion use_pose) y la barrena; alarga la llama.
# blender -b --python s15_finish.py -- <entrada.blend> <salida.blend|-> [lift_mm]
import sys, math
a = sys.argv[sys.argv.index('--') + 1:]
import bpy
from mathutils import Vector
bpy.ops.wm.open_mainfile(filepath=a[0]); sc = bpy.context.scene; sc.frame_set(1)
rig = bpy.data.objects['TinyHuman_body.rig']
def ev(o):
    oe = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = oe.to_mesh(); P = [oe.matrix_world @ v.co for v in me.vertices]; oe.to_mesh_clear(); return P
def soles():
    P = ev(bpy.data.objects['outfit_soles']); return min(p.z for p in P) * 1000, min(p.z for p in P if p.x < 0) * 1000, min(p.z for p in P if p.x >= 0) * 1000
print('[F] rig loc mm', [round(v * 1000, 3) for v in rig.matrix_world.translation], 'huesos sin padre', [b.name for b in rig.data.bones if b.parent is None])
print('[F] suelas z min / izq(x<0) / der(x>=0) mm', [round(v, 3) for v in soles()])
for n in ('outfit_boots', 'outfit_soles'):
    P = ev(bpy.data.objects[n]); print('[F]', n, 'z min', round(min(p.z for p in P) * 1000, 3), 'z max', round(max(p.z for p in P) * 1000, 3))
print('[F] accion', rig.animation_data.action.name)
LIFT = float(a[2]) if len(a) > 2 else 0.0
if LIFT:
    root = [b for b in rig.data.bones if b.parent is None][0].name; pb = rig.pose.bones[root]
    wdel = Vector((0, 0, LIFT * 0.001)); loc = (rig.data.bones[root].matrix_local.to_3x3().inverted() @ (rig.matrix_world.to_3x3().inverted() @ wdel))
    pb.location = pb.location + loc; pb.keyframe_insert('location', frame=1, group=root)
    dr = bpy.data.objects['carburo_hand_drill']; dr.location.z += LIFT * 0.001
    bpy.context.view_layer.update(); print('[F] tras subir', LIFT, 'mm suelas', [round(v, 3) for v in soles()], 'barrena z', round(dr.location.z * 1000, 3))
# llama: estado actual
ll = bpy.data.objects['c7_lampara_llama']; rf = bpy.data.objects['c7_lampara_reflector']
Pl = ev(ll); Pr = ev(rf); cl = sum(Pl, Vector()) / len(Pl)
print('[F] llama centro mm', [round(v * 1000, 2) for v in cl], 'radio', round(max((p - cl).length for p in Pl) * 1000, 2), 'reflector y min mm', round(min(p.y for p in Pr) * 1000, 2), 'y llama min', round(min(p.y for p in Pl) * 1000, 2))
if a[1] != '-':
    bpy.ops.wm.save_as_mainfile(filepath=a[1]); print('[D] guardado', a[1])
