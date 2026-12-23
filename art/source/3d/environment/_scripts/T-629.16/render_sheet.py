"""T-629.16 renders de la hoja de contacto. blender -b --python render_sheet.py -- <mode> <outdir> <res> <glb_dir> <ref_dir>
mode: breach | mouth | closed. Importa el glb FINAL (texturas de juego) y lo ilumina como el juego:
lampara ambar + luna fria, o solo la luz del casco (lamp_point) para las vistas oscuras.
Suelo de referencia con las texturas REALES de la casa (oak/walnut reducidos, rugosidad medida)."""
import sys
import bpy
import bmesh
from mathutils import Vector

mode, outdir, RES, glbdir, refdir = sys.argv[sys.argv.index("--") + 1:][:5]
RES = int(RES)
HX, HY, T = 0.175, 0.125, 0.035


def lin(h):
    h = h.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c]


sc = bpy.context.scene
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o)
sc.render.engine = "CYCLES"
sc.cycles.samples = 64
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

glb = {"mouth": "garden_burrow_mouth", "breach": "study_floor_breach", "closed": "study_floor_breach_closed"}[mode]
bpy.ops.import_scene.gltf(filepath=f"{glbdir}/{glb}.glb")


def add_light(kind, name, loc, energy, color, size=0.3, pointat=None):
    d = bpy.data.lights.new(name, kind)
    d.energy = energy
    d.color = lin(color)[:3]
    if kind == "AREA":
        d.size = size
    else:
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


def box(name, size, loc, color, rough=0.7, mat=None):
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
    if mat is None:
        mat = bpy.data.materials.new(name)
        mat.use_nodes = True
        p = mat.node_tree.nodes["Principled BSDF"]
        p.inputs["Base Color"].default_value = (*lin(color), 1)
        p.inputs["Roughness"].default_value = rough
    o.data.materials.append(mat)
    return o


def human(loc):
    box("h_legs", (0.030, 0.016, 0.040), (loc[0], loc[1], loc[2] + 0.020), "#4A3C30")
    box("h_torso", (0.034, 0.018, 0.034), (loc[0], loc[1], loc[2] + 0.057), "#6A5236")
    box("h_head", (0.020, 0.020, 0.020), (loc[0], loc[1], loc[2] + 0.084), "#9B7B64")
    box("h_helmet", (0.024, 0.024, 0.008), (loc[0], loc[1], loc[2] + 0.095), "#B09658", 0.4)


def house_mat(name, img, rough):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    p = nt.nodes["Principled BSDF"]
    t = nt.nodes.new("ShaderNodeTexImage")
    t.image = bpy.data.images.load(f"{refdir}/{img}")
    nt.links.new(t.outputs["Color"], p.inputs["Base Color"])
    p.inputs["Roughness"].default_value = rough
    return m


def floor(cut_hole):
    oak = house_mat("house_oak", "_ref_oak_albedo.png", 0.649)
    wal = house_mat("house_walnut", "_ref_walnut_albedo.png", 0.524)
    pass
    n = 0
    for k in range(-5, 6):
        y0 = -0.169 + 0.199 * k
        y1 = y0 + 0.190
        mat = wal if k % 2 == 0 else oak
        out = []
        if cut_hole and y1 > -HY and y0 < HY:
            if y0 < -HY:
                out.append((-0.9, 0.9, y0, -HY))
            if y1 > HY:
                out.append((-0.9, 0.9, HY, y1))
            lo, hi = max(y0, -HY), min(y1, HY)
            out += [(-0.9, -HX, lo, hi), (HX, 0.9, lo, hi)]
        else:
            out.append((-0.9, 0.9, y0, y1))
        for (xa, xb, ya, yb) in out:
            if xb - xa <= 0 or yb - ya <= 0:
                continue
            o = box("fl%d" % n, (xb - xa, yb - ya, T), ((xa + xb) / 2, (ya + yb) / 2, -T / 2), "#444444", mat=mat)
            n += 1
            uv = o.data.uv_layers.new(name="wood")
            for pl in o.data.polygons:
                for li in pl.loop_indices:
                    co = o.data.vertices[o.data.loops[li].vertex_index].co
                    uv.data[li].uv = ((co.x + o.location.x) * 4, (co.y + o.location.y) * 4)


if mode == "mouth":
    lamp = (0.0, 0.16, 0.03)
    human((0.22, -0.22, -0.012))
    views = {"close": ((0.02, -0.24, 0.07), (0.0, 0.02, 0.05), 35, False), "dark": ((0.02, -0.24, 0.07), (0.0, 0.02, 0.05), 35, True)}
elif mode == "breach":
    floor(True)
    lamp = (0.02, -0.02, -0.14)
    human((0.22, -0.17, 0.0))
    views = {"close": ((0.03, -0.30, 0.13), (0.0, 0.01, 0.0), 35, False),
             "juego": ((0.0, -0.56, 0.13), (0.09, -0.04, 0.0), 32, False),
             "dark": ((0.03, -0.22, 0.10), (0.0, 0.01, -0.02), 35, True)}
else:
    floor(True)
    lamp = (0.02, -0.02, -0.14)
    views = {"vs_suelo": ((0.04, -0.36, 0.20), (0.0, -0.02, 0.0), 35, False)}

luna = add_light("AREA", "luna", (0.7, -0.8, 1.0) if mode == "mouth" else (-0.5, 0.6, 0.7), 260 if mode == "mouth" else 90, "#9FB8E0", 1.0, pointat=(0, 0, 0.03))
if mode == "mouth":
    estudio = add_light("AREA", "relleno", (-0.8, -0.5, 0.35), 40, "#FFBE86", 0.8, pointat=(0, 0, 0.05))
else:
    estudio = add_light("AREA", "lampara_estudio", (0.55, -0.55, 0.28), 38, "#FFD2A0", 0.5, pointat=(0, 0, 0.0))
casco = add_light("POINT", "casco", lamp, 0.0, "#FFB86B", 0.012)

for name, (loc, tgt, lens, dark) in views.items():
    luna.data.energy = 0.0 if dark else (260 if mode == "mouth" else 90)
    estudio.data.energy = 0.0 if dark else (40 if mode == "mouth" else 38)
    casco.data.energy = 4.0 if dark else 0.08
    bg.inputs[1].default_value = 0.0 if dark else 0.9
    sc.view_settings.exposure = 1.0 if dark else 0.4
    sc.camera = add_cam("cam_" + name, loc, tgt, lens)
    sc.render.filepath = f"{outdir}/{mode}_{name}.png"
    bpy.ops.render.render(write_still=True)
    print("RENDERED", sc.render.filepath)
