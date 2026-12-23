# T-626.1: hoja de contacto de Tento con tarjetas, luz oscura y lateral. blender.exe -b <blend> --python tento_T626_sheet.py -- <outdir>
import bpy, sys, math
from mathutils import Vector
out = sys.argv[sys.argv.index("--") + 1]
sc = bpy.context.scene
try: sc.render.engine = "BLENDER_EEVEE"
except Exception: pass
sc.render.resolution_x = 640; sc.render.resolution_y = 640; sc.render.film_transparent = False
try: sc.eevee.taa_render_samples = 24
except Exception: pass
w = bpy.data.worlds.new("t626w"); w.use_nodes = True
bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND"); bg.inputs[0].default_value = (0.012, 0.014, 0.02, 1); bg.inputs[1].default_value = 1.0
sc.world = w
for o in list(bpy.data.objects):
    if o.type == "LIGHT" or o.name.startswith("A3ground"): o.hide_render = True
def light(name, kind, loc, energy, color, rot=None, size=1.0):
    d = bpy.data.lights.new(name, kind); d.energy = energy; d.color = color
    if kind == "SUN": d.angle = 0.1
    else: d.shadow_soft_size = size
    o = bpy.data.objects.new(name, d); sc.collection.objects.link(o); o.location = loc
    if rot: o.rotation_euler = rot
    return o
body = bpy.data.objects["Tento_game"]
ctr = Vector((0, 0, 0.55))
light("t626key", "SUN", (3, 0, 1), 4.5, (1.0, 0.72, 0.5), (math.radians(80), 0, math.radians(90)))   # lateral calida, rasante
light("t626rim", "SUN", (-3, 2, 2), 1.6, (0.45, 0.55, 0.9), (math.radians(60), 0, math.radians(-135)))
cam = bpy.data.objects.new("t626cam", bpy.data.cameras.new("t626cam")); sc.collection.objects.link(cam); sc.camera = cam
def shot(path, eye, target, lens=50):
    cam.data.lens = lens; cam.location = eye
    cam.rotation_euler = (Vector(target) - Vector(eye)).to_track_quat("-Z", "Y").to_euler()
    sc.render.filepath = path; bpy.ops.render.render(write_still=True)
cards = bpy.data.objects.get("Tento_fur_cards")
head = None
arm = bpy.data.objects["Tento_rig"]
hb = arm.pose.bones.get("Head"); hp = arm.matrix_world @ hb.head if hb else Vector((0, -0.4, 0.7))
for nm, eye, tg, lens in (("a_34", (-1.25, -1.6, 1.05), (0, 0, 0.5), 50), ("b_side", (-2.0, 0, 0.7), (0, 0, 0.5), 50), ("c_back", (0.7, 2.0, 1.0), (0, 0, 0.5), 50),
                          ("d_head", (hp.x - 0.9, hp.y - 1.0, hp.z + 0.35), tuple(hp), 55), ("e_back_cards", (0.8, 1.6, 1.2), (0, 0.2, 0.75), 55)):
    shot("%s/%s.png" % (out, nm), eye, tg, lens)
if cards: cards.hide_render = True
shot("%s/f_back_nocards.png" % out, (0.8, 1.6, 1.2), (0, 0.2, 0.75), 55)
print("T626 sheet ok", out)
