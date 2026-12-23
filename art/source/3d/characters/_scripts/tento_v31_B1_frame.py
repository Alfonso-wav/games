# C02 framing solver (A8i): blender -b file --python this -- <target_h 0.48> <target_cx 0.333> <target_cy 0.52>
# keeps the C02 camera direction and fov (50 deg vertical); slides the camera so the evaluated body+props bbox fills target_h of the frame height, centred at (cx, cy) NDC (y up).
import bpy, sys, math, numpy as np
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
import os; BODY = bool(os.environ.get('BODY')); a = sys.argv[sys.argv.index('--')+1:]; TH, TX, TY = float(a[0]), float(a[1]), float(a[2])
sc = bpy.context.scene; sc.render.resolution_x, sc.render.resolution_y = 1920, 1080
pivot = Vector((0, -0.10, 1.15)); back = 2.9; pitch = math.radians(22)
cam0 = Vector((pivot.x - 0.35, pivot.y + back*math.cos(pitch), pivot.z + back*math.sin(pitch))); look0 = Vector((-0.35, -0.20, 1.05))
cd = bpy.data.cameras.new('c'); cd.sensor_fit = 'VERTICAL'; cd.lens_unit = 'FOV'; cd.angle = math.radians(50)
co = bpy.data.objects.new('c', cd); sc.collection.objects.link(co); sc.camera = co
rot = (look0 - cam0).to_track_quat('-Z', 'Y'); co.rotation_euler = rot.to_euler()
fwd, right, up = rot @ Vector((0, 0, -1)), rot @ Vector((1, 0, 0)), rot @ Vector((0, 1, 0))
dg = bpy.context.evaluated_depsgraph_get(); P = []
for ob in bpy.data.objects:
    if ob.type != 'MESH' or ob.name in ('floor', 'haze') or (BODY and ob.name != 'Tento_body'): continue
    e = ob.evaluated_get(dg); me = e.to_mesh(); P += [ob.matrix_world @ v.co for v in me.vertices]; e.to_mesh_clear()
cam = cam0.copy()
W = sc.render.resolution_x / sc.render.resolution_y
for it in range(0 if os.environ.get('OLD') else 30):
    co.location = cam; bpy.context.view_layer.update()
    N = [world_to_camera_view(sc, co, p) for p in P]
    xs = [n.x for n in N]; ys = [n.y for n in N]
    h = max(ys) - min(ys); cx = (max(xs) + min(xs)) / 2; cy = (max(ys) + min(ys)) / 2
    depth = sum(n.z for n in N) / len(N)
    hh = 2 * depth * math.tan(math.radians(25)); ww = hh * W
    cam += fwd * (depth - depth * h / TH) + right * (cx - TX) * ww + up * (cy - TY) * hh
if os.environ.get('OLD'):
    co.location = cam; bpy.context.view_layer.update(); N = [world_to_camera_view(sc, co, p) for p in P]; xs = [n.x for n in N]; ys = [n.y for n in N]; h = max(ys)-min(ys); cx = (max(xs)+min(xs))/2; cy = (max(ys)+min(ys))/2; depth = 0
print('FRAME h %.3f cx %.3f cy %.3f  x[%.3f..%.3f] y[%.3f..%.3f]  depth %.3f' % (h, cx, cy, min(xs), max(xs), min(ys), max(ys), depth))
print('FRAME camloc (%.4f, %.4f, %.4f) look (%.4f, %.4f, %.4f) focus %.3f' % (*cam, *(look0 + (cam - cam0)), depth))
