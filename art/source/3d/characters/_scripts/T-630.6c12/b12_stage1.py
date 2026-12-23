# T-630.6c12 etapa 1: abre la base, quita la barrena guardada, carga la entera (drill_ready), coloca torso/piernas/cabeza y la barrena.
# blender -b --python b12_stage1.py -- <salida.blend>
import sys, os
sys.path.insert(0, "./art/source/3d/characters/_scripts/T-630.6c12")
a = sys.argv[sys.argv.index('--') + 1:]
OUT = a[0]
import bpy
bpy.ops.wm.open_mainfile(filepath="./art/source/3d/characters/tiny_human_v4_carburo.blend")
from p12lib import *
print('[B] huesos', [b.name for b in rig.data.bones if not any(k in b.name for k in ('_0', 'twist'))])

# 1. quitar la barrena guardada
old = [o for o in bpy.data.objects if o.name == 'carburo_hand_drill' or o.name.startswith('carburo_drill_')]
print('[B] quito', len(old), 'objetos de la barrena guardada')
for o in old: bpy.data.objects.remove(o, do_unlink=True)
# 2. cargar la barrena entera
root, new = load_drill()
for o in new:
    if o is not root and o.parent is None: o.parent = root; o.matrix_parent_inverse = Matrix.Identity(4)
print('[B] barrena', len(new), 'piezas, raiz', root.name, 'padre', root.parent)
root.parent = None
for o in new:
    if o.animation_data and o.animation_data.action: print('[B] anim', o.name, o.animation_data.action.name)
# drill_ready en el brazo de la manivela
cr = bpy.data.objects.get('carburo_drill_crank_arm2')
if cr:
    cr.animation_data_create(); act = bpy.data.actions.get('drill_ready'); cr.animation_data.action = act
    try:
        if hasattr(act, 'slots') and len(act.slots): cr.animation_data.action_slot = act.slots[0]
    except Exception as e: print('[W]', e)
    bpy.context.scene.frame_set(1)

PAR = dict(pelvis_dz=-2.4, pelvis_dy=-3.0, tw=(-9, -6, -5), lean=(3, 4, 3), neck=(8, 16), yaw_head=14, foot_l=(0, -7.0), foot_r=(-0.5, 4.5), yaw_foot=(-10, -25),
           psi=10, pitch=20, butt_off=(1.2, -3.4, -3.2))
for kv in a[1:]:
    k, v = kv.split('='); PAR[k] = eval(v)
S = Skel()
rest = {n: S.B[n].copy() for n in S.B}
# base: pose en reposo (todos los B = identidad) salvo lo que fijemos; para dedos mas adelante
for n in S.B: S.B[n] = Matrix.Identity(4)
# torso
S.shift('pelvis', (0, PAR['pelvis_dy'], PAR['pelvis_dz']))
for n, t, l in zip(('pelvis', 'spine_01', 'spine_02'), PAR['tw'], PAR['lean']):
    S.turn(n, RZ(t) @ RX(l))
S.turn('neck_01', RX(PAR['neck'][0]) @ RZ(PAR['yaw_head'] * .4))
S.turn('head', RX(PAR['neck'][1]) @ RZ(PAR['yaw_head'] * .6))
# piernas
def foot_target(side, off):
    c = {}; Sk = Skel.__new__(Skel)
    return Vector((S.R['foot_' + side].translation.x + off[0], S.R['foot_' + side].translation.y + off[1], S.R['foot_' + side].translation.z))
for side, off, yaw in (('l', PAR['foot_l'], PAR['yaw_foot'][0]), ('r', PAR['foot_r'], PAR['yaw_foot'][1])):
    T = foot_target(side, off)
    E, ok = two_bone(S, 'thigh_' + side, 'calf_' + side, T, (0, -1, 0.35))
    S.set_rot('foot_' + side, RZ(yaw if side == 'l' else -yaw * -1) @ S.R['foot_' + side].to_3x3())
    print('[B] pierna', side, 'rodilla', [round(x, 2) for x in E], 'alcanza', ok)
# barrena
c = {}
shR = S.head('upperarm_r', c); shL = S.head('upperarm_l', c)
butt = shR + Vector(PAR['butt_off']) + OFF * 0
R, loc = drill_place(root, butt + OFF, PAR['psi'], PAR['pitch'], 0.0)   # barrena en mundo (mm): armature + OFF
asa = to_world_local(R, loc, (8.6, -14.5, -2.55)) - OFF; grip = to_world_local(R, loc, (0, 0.8, 0)) - OFF
punta = to_world_local(R, loc, (0, -55, 0)) - OFF
for nm, p, s in (('asa', asa, shL), ('grip', grip, shR)):
    print('[B] %s' % nm, [round(x, 2) for x in p], 'alcance desde hombro', round((p - s).length, 2))
print('[B] hombros', [round(x, 2) for x in shL], [round(x, 2) for x in shR], 'punta', [round(x, 2) for x in punta])
print('[B] cabeza', [round(x, 2) for x in S.head('head', c)], 'mira a punta: dir', [round(x, 2) for x in (punta - S.head('head', c)).normalized()])
for n in ('foot_l', 'foot_r', 'ball_l', 'ball_r'):
    print('[B]', n, [round(x, 2) for x in S.head(n, {})])
apply_pose(S, 'use_pose')
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print('[D] guardado', OUT)
