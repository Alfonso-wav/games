# Render rapido de comprobacion: vistas del humano a tamano real o diminuto. Reentrante.
# env: TH_BLEND (blend de entrada), TH_OUT (carpeta de salida), TH_VIEWS (lista separada por comas)
import bpy, os, math
from mathutils import Vector

blend = os.environ.get("TH_BLEND", "C:/Users/usuario/humano_lab/work/th_a.blend")
out = os.environ.get("TH_OUT", "C:/Users/usuario/humano_lab/work/r")
views = os.environ.get("TH_VIEWS", "front,q3,side").split(",")
res = int(os.environ.get("TH_RES", "700"))
os.makedirs(out, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=blend)
sc = bpy.context.scene
sc.render.engine = 'CYCLES'
sc.cycles.device = 'GPU'
try:
    pr = bpy.context.preferences.addons['cycles'].preferences
    pr.compute_device_type = 'OPTIX'
    pr.get_devices()
    for d in pr.devices: d.use = True
except Exception as e:
    print("gpu", e, flush=True)
sc.cycles.samples = 48
sc.cycles.use_denoising = True
sc.render.resolution_x = res; sc.render.resolution_y = int(res * 1.4)
sc.render.image_settings.file_format = 'PNG'

meshes = [o for o in sc.objects if o.type == 'MESH']
mn = Vector((1e9,)*3); mx = Vector((-1e9,)*3)
for o in meshes:
    for c in o.bound_box:
        w = o.matrix_world @ Vector(c)
        for i in range(3):
            mn[i] = min(mn[i], w[i]); mx[i] = max(mx[i], w[i])
H = mx.z - mn.z
ctr = Vector(((mn.x+mx.x)/2, (mn.y+mx.y)/2, (mn.z+mx.z)/2))
print("H", H, flush=True)

# mundo oscuro frio
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (0.012, 0.016, 0.026, 1)
w.node_tree.nodes["Background"].inputs[1].default_value = 1.0

def light(name, kind, loc, energy, color, size=0.3, target=None):
    d = bpy.data.lights.new(name, kind); d.energy = energy; d.color = color
    if kind == 'AREA': d.size = size
    o = bpy.data.objects.new(name, d); sc.collection.objects.link(o); o.location = loc
    if target is not None:
        o.rotation_euler = (target - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    return o

K = H / 1.75
# calida lateral (bombilla) + frio de relleno + contra
light("key", 'AREA', (ctr.x + 1.4*K, ctr.y - 1.2*K, ctr.z + 0.5*K), 230*K*K, (1.0, 0.745, 0.525), 0.6*K, ctr)
light("rim", 'AREA', (ctr.x - 1.5*K, ctr.y + 1.3*K, ctr.z + 0.6*K), 70*K*K, (0.56, 0.67, 0.84), 0.8*K, ctr)
light("fill", 'AREA', (ctr.x - 0.5*K, ctr.y - 2.2*K, ctr.z + 0.2*K), 30*K*K, (0.56, 0.67, 0.84), 1.2*K, ctr)

# suelo oscuro
bpy.ops.mesh.primitive_plane_add(size=20*K, location=(ctr.x, ctr.y, mn.z))
fl = bpy.context.object
m = bpy.data.materials.new("floor"); m.use_nodes = True
b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (0.03, 0.022, 0.016, 1); b.inputs["Roughness"].default_value = 0.8
fl.data.materials.append(m)

cam_d = bpy.data.cameras.new("c"); cam = bpy.data.objects.new("c", cam_d); sc.collection.objects.link(cam); sc.camera = cam
VIEWS = {
 "front": ((0, -1, 0), 1.0, 0.0),
 "q3": ((0.7, -0.7, 0), 1.0, 0.0),
 "side": ((1, 0, 0), 1.0, 0.0),
 "back": ((0, 1, 0), 1.0, 0.0),
 "back3": ((-0.7, 0.8, 0), 1.0, 0.0),
 "face": ((0.35, -1, 0), 0.0, 1.0),
 "face3": ((0.8, -0.7, 0), 0.0, 1.0),
}
for v in views:
    d, full, face = VIEWS[v]
    d = Vector(d).normalized()
    if face:
        tgt = Vector((ctr.x, ctr.y, mn.z + H * 0.925))
        cam_d.lens = 85; dist = 1.1 * K
    else:
        tgt = ctr
        cam_d.lens = 50; dist = H * 2.6 * 50 / 50 * 0.78 + 0.5*K
    cam.location = tgt + d * dist
    cam.rotation_euler = (tgt - cam.location).to_track_quat('-Z', 'Y').to_euler()
    cam_d.clip_start = 0.001 * K; cam_d.clip_end = 100
    sc.render.filepath = f"{out}/{v}.png"
    bpy.ops.render.render(write_still=True)
    print("rendered", v, flush=True)
