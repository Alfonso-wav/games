"""Renders de prueba T-629.14: blender -b file.blend --python render_views.py -- <mode> <outdir> [res]
mode: mouth | breach. Luz de noche fria (#8FAAD6) + ambar de interior (#FFBE86)."""
import sys
import math
import bpy
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
mode, outdir = argv[0], argv[1]
RES = int(argv[2]) if len(argv) > 2 else 640


def lin(h):
    h = h.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c]


sc = bpy.context.scene
sc.render.engine = "CYCLES"
sc.cycles.samples = 40
sc.cycles.use_denoising = True
sc.cycles.device = "CPU"
sc.render.resolution_x = RES
sc.render.resolution_y = int(RES * 0.75)
sc.render.image_settings.file_format = "PNG"
sc.view_settings.view_transform = "Filmic" if "Filmic" in [i.identifier for i in bpy.types.ColorManagedViewSettings.bl_rna.properties["view_transform"].enum_items] else "Standard"
sc.view_settings.exposure = 0.0
w = bpy.data.worlds.new("w")
sc.world = w
w.use_nodes = True
bg = w.node_tree.nodes["Background"]
bg.inputs[0].default_value = (*lin("#0B1220"), 1)
bg.inputs[1].default_value = 0.6


def add_light(kind, name, loc, energy, color, size=0.3, rot=None, pointat=None):
    d = bpy.data.lights.new(name, kind)
    d.energy = energy
    d.color = lin(color)[:3]
    if kind == "AREA":
        d.size = size
    if kind == "POINT":
        d.shadow_soft_size = size
    o = bpy.data.objects.new(name, d)
    sc.collection.objects.link(o)
    o.location = loc
    if pointat is not None:
        o.rotation_euler = (Vector(pointat) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    return o


def add_cam(name, loc, target, lens=32):
    c = bpy.data.cameras.new(name)
    c.lens = lens
    c.clip_start = 0.005
    o = bpy.data.objects.new(name, c)
    sc.collection.objects.link(o)
    o.location = loc
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    return o


def box(name, size, loc, color, rough=0.7):
    me = bpy.data.meshes.new(name)
    import bmesh
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co.x *= size[0]
        v.co.y *= size[1]
        v.co.z *= size[2]
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    sc.collection.objects.link(o)
    o.location = loc
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = (*lin(color), 1)
    p.inputs["Roughness"].default_value = rough
    o.data.materials.append(m)
    return o


def human(loc, yaw=0.0):
    """Figura simple de 0,10 m: cuerpo, cabeza y casco."""
    parts = []
    parts.append(box("h_legs", (0.030, 0.016, 0.040), (loc[0], loc[1], loc[2] + 0.020), "#2A2420"))
    parts.append(box("h_torso", (0.034, 0.018, 0.034), (loc[0], loc[1], loc[2] + 0.057), "#3A2E22"))
    parts.append(box("h_head", (0.020, 0.020, 0.020), (loc[0], loc[1], loc[2] + 0.084), "#6B5444"))
    parts.append(box("h_helmet", (0.024, 0.024, 0.008), (loc[0], loc[1], loc[2] + 0.095), "#8A7448", 0.4))
    return parts


if mode == "mouth":
    add_light("AREA", "luna", (0.6, -0.9, 1.4), 200, "#8FAAD6", 1.2, pointat=(0, 0, 0.05))
    add_light("POINT", "casco_ambar", (0.0, 0.16, 0.03), 0.05, "#FFBE86", 0.02)
    add_light("POINT", "farol_lejano", (-0.9, -0.9, 0.5), 3.0, "#FFBE86", 0.05)
    # figura de escala delante (0,10 m) y bloque de la suela de Tento (0,25 x 0,09 x 0,03)
    human((0.20, -0.20, -0.02))
    box("suela_tento", (0.25, 0.10, 0.03), (-0.26, -0.30, 0.0), "#1C1714", 0.9)
    views = {
        "close": ((0.00, -0.26, 0.065), (0.0, 0.0, 0.055), 35),
        "alta": ((0.22, -0.46, 0.20), (0.0, 0.05, 0.04), 35),
        "escala": ((0.05, -0.62, 0.11), (-0.03, -0.05, 0.05), 32),
    }
else:
    add_light("AREA", "luna", (0.5, -0.8, 1.5), 90, "#8FAAD6", 1.2, pointat=(0, 0, 0))
    add_light("POINT", "casco_ambar", (0.02, -0.02, -0.14), 0.05, "#FFBE86", 0.02)
    add_light("POINT", "lampara_estudio", (0.9, -0.6, 0.7), 4.0, "#FFBE86", 0.06)
    human((0.30, -0.28, 0.0))
    box("suela_tento", (0.25, 0.10, 0.03), (-0.45, -0.30, 0.015), "#1C1714", 0.9)
    views = {
        "close": ((0.0, -0.30, 0.07), (0.0, 0.0, 0.0), 35),
        "alta": ((0.20, -0.45, 0.24), (0.0, 0.02, -0.02), 35),
        "escala": ((0.05, -0.62, 0.12), (-0.03, -0.05, 0.02), 32),
    }

for name, (loc, tgt, lens) in views.items():
    cam = add_cam("cam_" + name, loc, tgt, lens)
    sc.camera = cam
    sc.render.filepath = f"{outdir}/{mode}_{name}.png"
    bpy.ops.render.render(write_still=True)
    print("RENDERED", sc.render.filepath)
