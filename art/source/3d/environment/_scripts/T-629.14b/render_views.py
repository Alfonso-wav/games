"""Renders de prueba T-629.14b: blender -b file.blend --python render_views.py -- <mode> <outdir> [res]
mode: mouth | breach | closed. Suelo provisional de tablones (35 mm) solo para el render; no se exporta.
Luz mas fuerte que en T-629.14: lampara ambar rasante + luna fria de relleno, AgX."""
import sys
import math
import random
import bpy
import bmesh
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
mode, outdir = argv[0], argv[1]
RES = int(argv[2]) if len(argv) > 2 else 960
HX, HY, T = 0.175, 0.125, 0.035


def lin(h):
    h = h.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c]


sc = bpy.context.scene
sc.render.engine = "CYCLES"
sc.cycles.samples = 56
sc.cycles.use_denoising = True
sc.cycles.device = "CPU"
sc.render.resolution_x = RES
sc.render.resolution_y = int(RES * 0.75)
sc.render.image_settings.file_format = "PNG"
sc.view_settings.view_transform = "AgX"
sc.view_settings.exposure = 0.4
w = bpy.data.worlds.new("w")
sc.world = w
w.use_nodes = True
bg = w.node_tree.nodes["Background"]
bg.inputs[0].default_value = (*lin("#2B3A55"), 1)
bg.inputs[1].default_value = 0.9


def add_light(kind, name, loc, energy, color, size=0.3, pointat=None):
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


def human(loc):
    box("h_legs", (0.030, 0.016, 0.040), (loc[0], loc[1], loc[2] + 0.020), "#4A3C30")
    box("h_torso", (0.034, 0.018, 0.034), (loc[0], loc[1], loc[2] + 0.057), "#6A5236")
    box("h_head", (0.020, 0.020, 0.020), (loc[0], loc[1], loc[2] + 0.084), "#9B7B64")
    box("h_helmet", (0.024, 0.024, 0.008), (loc[0], loc[1], loc[2] + 0.095), "#B09658", 0.4)


def find_mat(key):
    for m in bpy.data.materials:
        if key in m.name.lower():
            return m
    return None


def provisional_floor(cut_hole):
    """Tablones de 35 mm (top en z=0), alternando roble y nogal, juntas oscuras de 9 mm; con la abertura cortada."""
    oak, wal = find_mat("oak"), find_mat("walnut")
    dark = bpy.data.materials.new("floor_gap")
    dark.use_nodes = True
    dark.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.004, 0.003, 0.002, 1)
    rects = []
    for k in range(-5, 6):
        y0 = -0.169 + 0.199 * k
        y1 = y0 + 0.190
        mat = wal if k % 2 == 0 else oak
        full = [(-0.9, 0.9, y0, y1)]
        out = []
        for (xa, xb, ya, yb) in full:
            if cut_hole and yb > -HY and ya < HY:
                if ya < -HY:
                    out.append((xa, xb, ya, -HY))
                if yb > HY:
                    out.append((xa, xb, HY, yb))
                lo, hi = max(ya, -HY), min(yb, HY)
                out.append((xa, -HX, lo, hi))
                out.append((HX, xb, lo, hi))
            else:
                out.append((xa, xb, ya, yb))
        for r in out:
            rects.append((r, mat))
    gap = box("floor_under", (1.9, 2.4, 0.01), (0, 0, -T - 0.005), "#050403", 0.9)
    for i, ((xa, xb, ya, yb), mat) in enumerate(rects):
        sx, sy = xb - xa, yb - ya
        if sx <= 0 or sy <= 0:
            continue
        o = box("fl%d" % i, (sx, sy, T), ((xa + xb) / 2, (ya + yb) / 2, -T / 2), "#444444", 0.6)
        o.data.materials.clear()
        o.data.materials.append(mat)
        # UV: u = x (veta), v = y
        uv = o.data.uv_layers.new(name="wood")
        for p in o.data.polygons:
            for li in p.loop_indices:
                co = o.data.vertices[o.data.loops[li].vertex_index].co
                uv.data[li].uv = ((co.x + o.location.x) * 4, (co.y + o.location.y) * 4)


if mode == "mouth":
    add_light("AREA", "luna", (0.7, -0.8, 1.0), 260, "#9FB8E0", 1.4, pointat=(0, 0.05, 0.05))
    add_light("AREA", "relleno_calido", (-0.8, -0.5, 0.35), 40, "#FFBE86", 0.8, pointat=(0, 0, 0.05))
    add_light("POINT", "casco_ambar", (0.0, 0.16, 0.03), 0.08, "#FFBE86", 0.02)
    human((0.22, -0.22, -0.012))
    box("suela_tento", (0.25, 0.10, 0.03), (-0.30, -0.32, 0.0), "#1C1714", 0.9)
    views = {
        "close": ((0.02, -0.24, 0.07), (0.0, 0.02, 0.05), 35),
        "alta": ((0.20, -0.42, 0.28), (0.0, 0.06, 0.03), 35),
    }
else:
    provisional_floor(True)
    add_light("AREA", "lampara_estudio", (0.55, -0.55, 0.28), 38, "#FFD2A0", 0.5, pointat=(0, 0, 0.0))
    add_light("AREA", "luna", (-0.5, 0.6, 0.7), 90, "#9FB8E0", 0.9, pointat=(0, 0, 0.0))
    add_light("POINT", "casco_ambar", (0.02, -0.02, -0.14), 0.08, "#FFBE86", 0.02)
    if mode == "breach":
        human((0.22, -0.17, 0.0))
        views = {
            "close": ((0.03, -0.30, 0.13), (0.0, 0.01, 0.0), 35),
            "alta": ((0.12, -0.36, 0.27), (0.0, 0.01, 0.0), 35),
            "escala": ((0.0, -0.56, 0.13), (0.09, -0.04, 0.0), 32),
        }
    else:
        views = {
            "close": ((0.04, -0.34, 0.20), (0.0, 0.0, 0.0), 35),
        }

for name, (loc, tgt, lens) in views.items():
    cam = add_cam("cam_" + name, loc, tgt, lens)
    sc.camera = cam
    sc.render.filepath = f"{outdir}/{mode}_{name}.png"
    bpy.ops.render.render(write_still=True)
    print("RENDERED", sc.render.filepath)
