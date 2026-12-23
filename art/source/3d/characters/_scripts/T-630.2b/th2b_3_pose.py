# T-630.2b fase 3: pose de la Action relaxed_pose: mano derecha en la cintura, brazo izquierdo relajado. Esqueleto neutro intacto.
import bpy, math, sys
from mathutils import Vector, Matrix, Quaternion
sys.path.insert(0, "./art/source/3d/characters/_scripts/T-630.2b")
from th_common import WORK
def log(*a): print("[F3]", *a, flush=True)
bpy.ops.wm.open_mainfile(filepath=WORK + "/th2_2.blend")
sc = bpy.context.scene
arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE'); body = bpy.data.objects["TinyHuman_body"]
bpy.context.view_layer.objects.active = arm; bpy.ops.object.mode_set(mode='POSE'); pb = arm.pose.bones
act = arm.animation_data.action; sc.frame_set(1); bpy.context.view_layer.update()
mm = 1e-3
log("huesos de mano", [b.name for b in arm.data.bones if ("hand" in b.name or "index" in b.name or "thumb" in b.name or "middle" in b.name or "ring" in b.name or "pinky" in b.name) and b.name.endswith("_l")])
def aim(name, target_dir):
    p = pb[name]; h = p.head.copy(); cur = (p.tail - p.head).normalized(); tg = Vector(target_dir).normalized()
    R = cur.rotation_difference(tg).to_matrix().to_4x4()
    p.matrix = Matrix.Translation(h) @ R @ Matrix.Translation(-h) @ p.matrix; bpy.context.view_layer.update()
def twist(name, deg):
    p = pb[name]; h = p.head.copy(); ax = (p.tail - p.head).normalized()
    p.matrix = Matrix.Translation(h) @ Matrix.Rotation(math.radians(deg), 4, ax) @ Matrix.Translation(-h) @ p.matrix; bpy.context.view_layer.update()
# brazo derecho (suyo): mano en la cintura. IK analitico de dos huesos con el codo hacia fuera y atras
S = pb["upperarm_r"].head.copy(); a = (pb["lowerarm_r"].head - pb["upperarm_r"].head).length; b = (pb["lowerarm_r"].tail - pb["lowerarm_r"].head).length
T = Vector((-10.5 * mm, -7.5 * mm, 57.5 * mm)); d = (T - S).length; u = (T - S).normalized()
xa = (d * d + a * a - b * b) / (2 * d); hh = math.sqrt(max(a * a - xa * xa, 1e-12))
pole = Vector((-1.0, 0.45, 0.0)); pole = (pole - u * pole.dot(u)).normalized()
E = S + u * xa + pole * hh
aim("upperarm_r", E - S); aim("lowerarm_r", T - pb["lowerarm_r"].head)
log("mano derecha objetivo (mm)", [round(c / mm, 1) for c in T], "codo", [round(c / mm, 1) for c in E], "hueso hand_r cabeza", [round(c / mm, 1) for c in pb["hand_r"].head])
# brazo izquierdo: colgando junto al cuerpo, algo adelantado y con el codo ligeramente flexionado
aim("upperarm_l", Vector((0.34, -0.03, -0.94)))
aim("lowerarm_l", Vector((0.06, -0.34, -0.94)))
twist("lowerarm_l", -12)
# dedos relajados: curva suave en los huesos de dedos de las dos manos (eje local X)
for p in pb:
    n = p.name
    if any(k in n for k in ("index", "middle", "ring", "pinky", "thumb")) and "_" in n:
        idx = n.split("_")[1] if n.split("_")[1].isdigit() else None
        bend = {"01": 14, "02": 18, "03": 14}.get(idx, 14)
        if "thumb" in n: bend *= 0.6
        p.rotation_mode = 'QUATERNION'; p.rotation_quaternion = Quaternion((1, 0, 0), math.radians(bend)) @ p.rotation_quaternion
bpy.context.view_layer.update()
# se guarda en la Action relaxed_pose (mismos fotogramas 1 y 2)
for p in pb:
    for fr in (1, 2):
        p.keyframe_insert("location", frame=fr); p.keyframe_insert("rotation_quaternion", frame=fr)
bpy.ops.object.mode_set(mode='OBJECT'); sc.frame_set(1)
dg = bpy.context.evaluated_depsgraph_get(); bo = body.evaluated_get(dg)
ps = [bo.matrix_world @ v.co for v in bo.data.vertices]
log("cuerpo posado z (mm)", round(min(p.z for p in ps) / mm, 2), round(max(p.z for p in ps) / mm, 2), "x", round(min(p.x for p in ps) / mm, 1), round(max(p.x for p in ps) / mm, 1))
bpy.ops.wm.save_as_mainfile(filepath=WORK + "/th2_3.blend")
log("OK")
