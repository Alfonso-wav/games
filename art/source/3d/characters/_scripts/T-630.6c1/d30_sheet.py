# T-630.6c1 d30: paneles de la hoja de contacto. blender -b --python d30_sheet.py -- <prefijo> [kmul]
# frente, espalda, tres cuartos en pose de uso (pose volcada de A_uso con d29), detalle de botas, cinturon, retrato izquierdo
import sys, os, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from rlib import *
a = sys.argv[sys.argv.index('--') + 1:]
PX = a[0]; K = float(a[1]) if len(a) > 1 else 0.6
bpy.ops.wm.open_mainfile(filepath="./art/source/3d/characters/tiny_human_v4_common.blend")
rig = bpy.data.objects['TinyHuman_body.rig']
for o in bpy.data.objects:
    if o.type == 'MESH' and o.name.startswith('stage'): o.hide_render = True
setup_render(96, 520, 620); stage_studio(K, True); cam = make_cam()
def look(name, tgt, d, dist, lens):
    shoot(cam, PX + name + ".png", Vector(tgt) + Vector(d).normalized() * dist, tgt, lens)
FB = (0.0, 0.0, 0.0435)
look('front', FB, (0.0, -1, 0.06), 0.36, 85)
look('back', FB, (0.0, 1, 0.06), 0.36, 85)
look('boots', (0.0, -0.002, 0.0075), (0.55, -1, 0.35), 0.085, 85)
look('belt', (0.0, -0.011, 0.0485), (0.12, -1, 0.1), 0.085, 85)
look('left', (0.0, 0.0, 0.0835), (1, -0.25, 0.04), 0.085, 85)
look('leftneck', (0.0008, -0.0008, 0.0845), (1, -0.45, 0.1), 0.05, 85)
# pose de uso
M = json.load(open("C:/tmp/c1/pose_uso.json"))
if rig.animation_data: rig.animation_data.action = None
rig.data.pose_position = 'POSE'
def depth(b):
    n = 0
    while b.parent: b = b.parent; n += 1
    return n
for pb in sorted(rig.pose.bones, key=lambda p: depth(p)):
    pb.matrix = Matrix(M[pb.name]); bpy.context.view_layer.update()
# vara ficticia solo para posar (no es del personaje): mismo agarre que la barrena de A_uso (G, inclinada 20 grados)
s20, c20 = math.sin(math.radians(20)), math.cos(math.radians(20))
G = Vector((-4.0, -16.0, 58.0)); ZL = Vector((0, -s20, c20))
bmr = bmesh.new(); tube(bmr, [G + ZL * -62, G + ZL * 14], 1.15, seg=12, cap=True)
new_obj('pose_vara_ficticia', bmr, mat('#4A4A48', 0.8, 0.0, name='pose_vara'), get_coll('C_pose'))
look('use', FB, (0.65, -1, 0.12), 0.36, 85)
look('use_torso', (0.0, -0.005, 0.062), (0.7, -1, 0.1), 0.15, 85)
print("[D] listo")
