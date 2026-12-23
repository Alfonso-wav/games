# T-630.6c20 p20: las 4 poses de prueba de deformacion (en memoria, nunca se guardan). Rotaciones en ejes de MUNDO sobre la cabeza del hueso.
# P_brazo = brazo izquierdo arriba | P_codo = codo derecho a 90 grados | P_zancada = zancada con rodilla doblada | P_punos = punos cerrados + cabeza girada
import math, bpy
from mathutils import Vector, Matrix
X = Vector((1, 0, 0)); Y = Vector((0, 1, 0)); Z = Vector((0, 0, 1))
def rotw(rig, bn, axis, deg):
    pb = rig.pose.bones[bn]; M = pb.matrix.copy(); h = M.translation.copy(); R = Matrix.Rotation(math.radians(deg), 4, axis)
    pb.matrix = Matrix.Translation(h) @ R @ Matrix.Translation(-h) @ M; bpy.context.view_layer.update()
def bdir(rig, bn):
    pb = rig.pose.bones[bn]; return (pb.tail - pb.head).normalized()
def bend_toward(rig, bn, deg, target):
    d = bdir(rig, bn); ax = d.cross(target)
    if ax.length < 1e-6: return
    rotw(rig, bn, ax.normalized(), deg)
def neutral(rig):
    if rig.animation_data: rig.animation_data.action = None
    for pb in rig.pose.bones:
        pb.location = (0, 0, 0); pb.rotation_quaternion = (1, 0, 0, 0); pb.rotation_euler = (0, 0, 0); pb.scale = (1, 1, 1)
    rig.data.pose_position = 'POSE'; bpy.context.view_layer.update()
def apply(rig, name):
    neutral(rig)
    if name == 'P_brazo':
        rotw(rig, 'clavicle_l', Y, -12); rotw(rig, 'upperarm_l', Y, -140)
    elif name == 'P_codo':
        rotw(rig, 'upperarm_r', X, -40)
        pb = rig.pose.bones['lowerarm_r']; z0 = pb.tail.z; rotw(rig, 'lowerarm_r', bdir(rig, 'upperarm_r').cross(bdir(rig, 'lowerarm_r')).normalized(), 90)
        if rig.pose.bones['lowerarm_r'].tail.z < z0:   # signo contrario: debe subir el antebrazo
            rotw(rig, 'lowerarm_r', bdir(rig, 'upperarm_r').cross(bdir(rig, 'lowerarm_r')).normalized(), -180)
    elif name == 'P_zancada':
        rotw(rig, 'thigh_l', X, -35); rotw(rig, 'calf_l', X, 70); rotw(rig, 'foot_l', X, -25)
        rotw(rig, 'thigh_r', X, 20); rotw(rig, 'calf_r', X, 10)
    elif name == 'P_punos':
        for s, tx in (('l', -1), ('r', 1)):
            tgt = Vector((tx, 0, 0))
            for f in ('index', 'middle', 'ring', 'pinky'):
                for k, ang in (('01', 70), ('02', 80), ('03', 60)): bend_toward(rig, '%s_%s_%s' % (f, k, s), ang, tgt)
            for k, ang in (('01', 30), ('02', 40), ('03', 30)): bend_toward(rig, 'thumb_%s_%s' % (k, s), ang, Vector((0, 0, 1)) if False else tgt)
        rotw(rig, 'neck_01', Z, 15); rotw(rig, 'head', Z, 50)
    elif name != 'P_ninguna': raise KeyError(name)
    bpy.context.view_layer.update()
POSES = ('P_brazo', 'P_codo', 'P_zancada', 'P_punos')
