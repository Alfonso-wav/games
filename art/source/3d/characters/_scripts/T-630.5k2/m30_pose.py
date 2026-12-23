# T-630.5k2 m30: Action idle_pose nueva (peso en una pierna, pies a la anchura de caderas, codos 150-160, brazos cerca del cuerpo,
# hombros caidos hacia delante, mano derecha relajada con dedos curvados). Entrada C:/tmp5k2/p2.blend, salida C:/tmp5k2/p3.blend
# Ejes: +X = su izquierda, -Y = delante, Z arriba.
import bpy, sys, math
from mathutils import Vector, Matrix, Quaternion
bpy.ops.wm.open_mainfile(filepath="C:/tmp5k2/p2.blend")
sc = bpy.context.scene; D = bpy.data.objects; M = 0.001
rig = D['TinyHuman_body.rig']; ad = rig.animation_data; P = rig.pose.bones
rig.data.pose_position = 'POSE'
ad.action = None
for b in P:
    b.rotation_mode = 'QUATERNION'; b.rotation_quaternion = (1, 0, 0, 0); b.location = (0, 0, 0); b.scale = (1, 1, 1)
bpy.context.view_layer.update()
rest_dir = {b.name: (b.tail - b.head).normalized() for b in P}
def rot_about(name, R3):
    b = P[name]; h = b.head.copy()
    b.matrix = Matrix.Translation(h) @ R3.to_4x4() @ Matrix.Translation(-h) @ b.matrix; bpy.context.view_layer.update()
def rot_axis(name, axis, deg): rot_about(name, Matrix.Rotation(math.radians(deg), 3, axis))
def aim(name, target):
    b = P[name]; cur = (b.tail - b.head).normalized()
    rot_about(name, cur.rotation_difference(Vector(target).normalized()).to_matrix())
# tronco: peso en la pierna derecha (-X), cadera derecha arriba, carga: espalda algo encorvada hacia delante
rot_axis('pelvis', 'Y', 3.0); rot_axis('pelvis', 'Z', -3.0)
for n, ax_, dg in (('spine_01', 'X', 3.0), ('spine_02', 'X', 3.5), ('spine_03', 'X', 3.5), ('spine_01', 'Y', -2.0), ('spine_02', 'Y', -1.5), ('spine_03', 'Z', 3.0)):
    rot_axis(n, ax_, dg)
# hombros caidos y echados hacia delante por la carga
rot_axis('clavicle_l', 'Y', 7.0); rot_axis('clavicle_r', 'Y', -7.0)
rot_axis('clavicle_l', 'X', -6.0); rot_axis('clavicle_r', 'X', -6.0)
rot_axis('neck_01', 'X', 3.0); rot_axis('neck_01', 'Z', 6.0)
rot_axis('head', 'X', 1.0); rot_axis('head', 'Z', 9.0); rot_axis('head', 'Y', 4.0)
# brazos cerca del cuerpo, codos 150-160
aim('upperarm_l', (0.13, -0.05, -0.99)); aim('upperarm_r', (-0.12, -0.03, -0.99))
aim('lowerarm_l', (0.03, -0.42, -0.91)); aim('lowerarm_r', (-0.05, -0.45, -0.89))
for n in ('hand_l', 'hand_r'):
    cur = (P[n].tail - P[n].head).normalized(); aim(n, (cur + Vector((0, 0, -0.10))).normalized())
# dedos: curva suave creciente hacia el menique (eje X local, signo como en relaxed_pose_outfit)
CURL = {'index': (9, 13, 9), 'middle': (14, 19, 13), 'ring': (19, 25, 16), 'pinky': (24, 30, 18), 'thumb': (7, 9, 7)}
for side in ('l', 'r'):
    for f, (a1, a2, a3) in CURL.items():
        for k, dg in zip(('01', '02', '03'), (a1, a2, a3)):
            nm = "%s_%s_%s" % (f, k, side)
            if nm in P: P[nm].rotation_quaternion = Quaternion((1, 0, 0), math.radians(dg))
bpy.context.view_layer.update()
# piernas: pies bajo las caderas (abduccion de reposo corregida), derecha porta el peso, izquierda adelantada y suelta
rot_axis('thigh_r', 'Y', -5.7); rot_axis('thigh_r', 'X', -3.0); rot_axis('calf_r', 'X', 6.0)
rot_axis('thigh_l', 'Y', 4.4); rot_axis('thigh_l', 'X', -8.0); rot_axis('calf_l', 'X', 13.0)
for n in ('foot_l', 'foot_r', 'ball_l', 'ball_r'): aim(n, rest_dir[n])
# suelo
body = D['TinyHuman_body']
def zmin_body():
    dg = bpy.context.evaluated_depsgraph_get(); eo = body.evaluated_get(dg); me = eo.to_mesh()
    z = min((eo.matrix_world @ v.co).z for v in me.vertices); eo.to_mesh_clear(); return z
zp = zmin_body(); rig.data.pose_position = 'REST'; bpy.context.view_layer.update(); zr = zmin_body(); rig.data.pose_position = 'POSE'; bpy.context.view_layer.update()
dz = zr - zp
rb = P['Root']; rb.location = rb.bone.matrix_local.to_3x3().inverted() @ Vector((0, 0, dz)); bpy.context.view_layer.update()
print("[K] Root dz %.2f mm" % (dz/M))
def ang(a_, b_, c_):
    u = (P[a_].head - P[b_].head).normalized(); v = (P[c_].head - P[b_].head).normalized(); return math.degrees(u.angle(v))
print("[K] codo L %.0f R %.0f | rodilla L %.0f R %.0f" % (ang('upperarm_l', 'lowerarm_l', 'hand_l'), ang('upperarm_r', 'lowerarm_r', 'hand_r'), ang('thigh_l', 'calf_l', 'foot_l'), ang('thigh_r', 'calf_r', 'foot_r')))
for n in ('thigh_l', 'thigh_r', 'foot_l', 'foot_r', 'ball_l', 'ball_r', 'hand_l', 'hand_r', 'lowerarm_l', 'lowerarm_r'):
    print("[K]", n, tuple(round(c/M, 1) for c in P[n].head))
# Action idle_pose (frames 1 y 2)
if 'idle_pose' in bpy.data.actions: bpy.data.actions.remove(bpy.data.actions['idle_pose'])
act = bpy.data.actions.new('idle_pose'); act.use_fake_user = True; ad.action = act
for fr in (1, 2):
    for b in P: b.keyframe_insert('rotation_quaternion', frame=fr); b.keyframe_insert('location', frame=fr)
ad.action_slot = act.slots[0]
print("[K] idle_pose fcurves", len(act.layers[0].strips[0].channelbags[0].fcurves), "frames", tuple(act.frame_range))
print("[K] acciones", [x.name for x in bpy.data.actions])
bpy.ops.wm.save_as_mainfile(filepath="C:/tmp5k2/p3.blend")
