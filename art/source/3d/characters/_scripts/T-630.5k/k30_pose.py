# T-630.5k fase 3: Action idle_pose (reposo natural: peso en la pierna derecha, hombros caidos, brazos pegados con codos doblados).
# Uso: -- <blend (clothes4, se sobreescribe)>
# Ejes del armature: X lateral (+X = su izquierda), Y atras (-Y = delante), Z arriba.
import bpy, sys, math
from mathutils import Vector, Matrix, Quaternion
a = sys.argv[sys.argv.index("--")+1:]
bpy.ops.wm.open_mainfile(filepath=a[0])
sc = bpy.context.scene; D = bpy.data.objects; M = 0.001
rig = D['TinyHuman_body.rig']; ad = rig.animation_data
P = rig.pose.bones
def setact(an):
    ad.action = bpy.data.actions[an]; ad.action_slot = ad.action.slots[0]; sc.frame_set(1); bpy.context.view_layer.update()
rig.data.pose_position = 'POSE'
# 1) falanges: copiar de relaxed_pose_outfit (cuaterniones locales de dedos)
setact('relaxed_pose_outfit')
FING = ('thumb', 'index', 'middle', 'ring', 'pinky')
fq = {b.name: b.rotation_quaternion.copy() for b in P if any(k in b.name for k in FING)}
print("[K] huesos de dedos copiados:", len(fq))
# 2) a reposo
ad.action = None
for b in P:
    b.rotation_mode = 'QUATERNION'; b.rotation_quaternion = (1, 0, 0, 0); b.location = (0, 0, 0); b.scale = (1, 1, 1)
bpy.context.view_layer.update()
rest_dir = {b.name: (b.tail - b.head).normalized() for b in P}
rest_head = {b.name: b.head.copy() for b in P}
def rot_about(name, R3):
    """rota el hueso (y su descendencia) en espacio armature alrededor de su cabeza"""
    b = P[name]; h = b.head.copy()
    T = Matrix.Translation(h) @ R3.to_4x4() @ Matrix.Translation(-h)
    b.matrix = T @ b.matrix; bpy.context.view_layer.update()
def rot_axis(name, axis, deg):
    rot_about(name, Matrix.Rotation(math.radians(deg), 3, axis))
def aim(name, target):
    b = P[name]; cur = (b.tail - b.head).normalized()
    rot_about(name, cur.rotation_difference(Vector(target).normalized()).to_matrix())
# --- tronco: peso sobre la pierna derecha (-X): cadera derecha arriba, tronco compensa, ligera joroba de cansancio
rot_axis('pelvis', 'Y', 3.0); rot_axis('pelvis', 'Z', -3.0)
for n, ax_, dg in (('spine_01', 'X', 3.0), ('spine_02', 'X', 3.5), ('spine_03', 'X', 3.0), ('spine_01', 'Y', -2.0), ('spine_02', 'Y', -1.5), ('spine_03', 'Z', 3.0)):
    rot_axis(n, ax_, dg)
# hombros caidos
rot_axis('clavicle_l', 'Y', 6.0); rot_axis('clavicle_r', 'Y', -6.0)
rot_axis('clavicle_l', 'X', -3.0); rot_axis('clavicle_r', 'X', -3.0)   # algo adelantados
# cabeza: adelantada, girada 15 grados a su izquierda y ladeada 4
rot_axis('neck_01', 'X', 9.0); rot_axis('neck_01', 'Z', 6.0)
rot_axis('head', 'X', 5.0); rot_axis('head', 'Z', 9.0); rot_axis('head', 'Y', 4.0)
# --- brazos: pegados al cuerpo, codos doblados. Direcciones en armature.
winch = D['equip_winch']; wc = sum((winch.matrix_world @ v.co for v in winch.data.vertices), Vector())/len(winch.data.vertices)
print("[K] torno centro mm", tuple(round(c/M, 1) for c in wc))
aim('upperarm_l', (0.20, -0.05, -0.97)); aim('upperarm_r', (-0.18, -0.02, -0.98))
# mano izquierda hacia el torno (lo mas que permita un codo natural), derecha a la cintura delante
wc = wc + Vector((-0.002, -0.003, 0.004))
el = P['lowerarm_l'].head.copy(); tl = (wc - el).normalized()
tl.x = max(tl.x, -0.45)
aim('lowerarm_l', tl)
aim('lowerarm_r', (-0.12, -0.60, -0.79))
# muñecas relajadas: ligeramente caidas respecto al antebrazo
for n in ('hand_l', 'hand_r'):
    cur = (P[n].tail - P[n].head).normalized(); aim(n, (cur + Vector((0, 0, -0.30))).normalized())
for n, q in fq.items(): P[n].rotation_quaternion = q
bpy.context.view_layer.update()
# --- piernas: peso en la derecha (casi recta), izquierda adelantada y flexionada
rot_axis('thigh_r', 'X', -4.0); rot_axis('calf_r', 'X', 8.0)
rot_axis('thigh_l', 'X', -10.0); rot_axis('thigh_l', 'Z', -3.0); rot_axis('calf_l', 'X', 16.0)
for n in ('foot_l', 'foot_r'): aim(n, rest_dir[n])
for n in ('ball_l', 'ball_r'): aim(n, rest_dir[n])
# apoyo en el suelo: bajar/subir Root para que el punto mas bajo de los pies este en z=0
body = D['TinyHuman_body']
dg = bpy.context.evaluated_depsgraph_get(); eo = body.evaluated_get(dg); me = eo.to_mesh()
zmin_pose = min((eo.matrix_world @ v.co).z for v in me.vertices); eo.to_mesh_clear()
rig.data.pose_position = 'REST'; bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); eo = body.evaluated_get(dg); me = eo.to_mesh()
zmin_rest = min((eo.matrix_world @ v.co).z for v in me.vertices); eo.to_mesh_clear(); rig.data.pose_position = 'POSE'; bpy.context.view_layer.update()
dz = zmin_rest - zmin_pose
print("[K] suelo: zmin reposo %.2f pose %.2f mm -> desplazo Root %.2f mm" % (zmin_rest/M, zmin_pose/M, dz/M))
rb = P['Root']; rb.location = rb.bone.matrix_local.to_3x3().inverted() @ Vector((0, 0, dz)); bpy.context.view_layer.update()
# angulos de control
def ang(a_, b_, c_):
    u = (P[a_].head - P[b_].head).normalized(); v = (P[c_].head - P[b_].head).normalized(); return math.degrees(u.angle(v))
print("[K] codo L %.0f R %.0f grados | rodilla L %.0f R %.0f (180=recta)" % (ang('upperarm_l', 'lowerarm_l', 'hand_l'), ang('upperarm_r', 'lowerarm_r', 'hand_r'), ang('thigh_l', 'calf_l', 'foot_l'), ang('thigh_r', 'calf_r', 'foot_r')))
for n in ('hand_l', 'hand_r'): print("[K]", n, "posicion mm", tuple(round(c/M, 1) for c in P[n].head))
print("[K] hombros z (clav L/R tail) mm", round(P['clavicle_l'].tail.z/M, 2), round(P['clavicle_r'].tail.z/M, 2), "| cadera L/R", round(P['thigh_l'].head.z/M, 2), round(P['thigh_r'].head.z/M, 2))
# 3) guardar como Action nueva idle_pose (frames 1 y 2)
if 'idle_pose' in bpy.data.actions: bpy.data.actions.remove(bpy.data.actions['idle_pose'])
act = bpy.data.actions.new('idle_pose'); act.use_fake_user = True
ad.action = act
for fr in (1, 2):
    for b in P:
        b.keyframe_insert('rotation_quaternion', frame=fr); b.keyframe_insert('location', frame=fr)
try: ad.action_slot = act.slots[0]
except Exception as e: print("slot", e)
fc = act.layers[0].strips[0].channelbags[0].fcurves
print("[K] idle_pose fcurves", len(fc), "frames", act.frame_range[:])
for b in P: b.rotation_mode = 'QUATERNION'
setact('relaxed_pose_outfit')
print("[K] acciones", [x.name for x in bpy.data.actions])
bpy.ops.wm.save_as_mainfile(filepath=a[0], copy=False)
print("guardado")
