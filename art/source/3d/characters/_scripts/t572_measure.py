"""T-572 (Paco): mide defeat y defeat_loop en el blend base. Sin interfaz."""
import bpy, math, sys
sys.path.insert(0, "./art/source/3d/characters/_scripts")
from t572_lib import *
from mathutils import Vector
o = arm()
print("M meshes", [m.name for m in meshes()])
print("M bones", [b.name for b in o.pose.bones if any(k in b.name.lower() for k in ("neck","head","hips","stick","quiver","flag","whisk","mast"))])
def twist(q, axis=1):
    v = [q.x, q.y, q.z][axis]
    a = math.degrees(2*math.atan2(v, q.w)); 
    return (a+180)%360-180
def hips_z(): return wpos("Hips","head").z
def meshmin(names):
    return min(minz(n) for n in names)

def head_stick_dist():
    # distancia mano (mas cercana) a la cola/cabeza del palo
    hand = [wpos(n,"tail") for n in ("RightHand","LeftHand") if n in o.pose.bones]
    sh, st = wpos("stick","head"), wpos("stick","tail")
    return min(min((h-sh).length,(h-st).length) for h in hand) if hand else -1
print("M hand bones", [b.name for b in o.pose.bones if "hand" in b.name.lower()])
for act, fr in (("defeat", range(0,16)), ("defeat_loop", (0,1,15,30,45,58,59,60))):
    set_action(act); print("M ==", act, bpy.data.actions[act].frame_range[:])
    for f in fr:
        bpy.context.scene.frame_set(f); bpy.context.view_layer.update()
        pb = o.pose.bones
        tn, th = twist(pb["Neck"].rotation_quaternion), twist(pb["Head"].rotation_quaternion)
        print("M f%02d hips %.3f neckTw %.1f headTw %.1f whiskz %.3f quiverz %.3f gamez %.3f stickz %.3f stickd %.3f" % (
          f, hips_z(), tn, th, minz("Tento_whiskers"), minz("Tento_quiver"), minz("Tento_game"), minz("Tento_stick"), head_stick_dist()))
# cierre bucle
set_action("defeat"); bpy.context.scene.frame_set(14); bpy.context.view_layer.update()
a = {b.name:(b.matrix.to_quaternion(), b.head.copy()) for b in o.pose.bones}
set_action("defeat_loop"); bpy.context.scene.frame_set(0); bpy.context.view_layer.update()
mx_ang=0; mx_pos=0; wa=wp=""
for b in o.pose.bones:
    q0,h0=a[b.name]; q1=b.matrix.to_quaternion(); ang=math.degrees(q0.rotation_difference(q1).angle)
    d=(b.head-h0).length
    if ang>mx_ang: mx_ang,wa=ang,b.name
    if d>mx_pos: mx_pos,wp=d,b.name
print("M loop f0 vs defeat f14 max ang %.3f (%s) max pos %.4f m (%s)" % (mx_ang,wa,mx_pos,wp))
set_action("defeat_loop"); bpy.context.scene.frame_set(59); bpy.context.view_layer.update()
b59={b.name:(b.matrix.to_quaternion(), b.head.copy()) for b in o.pose.bones}
bpy.context.scene.frame_set(0); bpy.context.view_layer.update()
mp=max((b.head-b59[b.name][1]).length for b in o.pose.bones)
print("M loop f59 vs f0 max pos %.4f m" % mp)
print("M actions", [(a.name, tuple(a.frame_range)) for a in bpy.data.actions])
