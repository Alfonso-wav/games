"""anim_strips.py - tiras de revision de animacion (T-077, Miriam).

Blender sin interfaz, un glb o un blend, un clip, una lista de frames y vistas.
Una PNG por vista: tira horizontal con un cuadro por frame. Cada cuadro lleva
rotulado el frame y la FECHA y hora del render (stamp de Blender).

  blender -b --python tools/lib/blender/anim_strips.py -- \
      --src game/assets/models/characters/tento_v31.glb --clip walk_limp \
      --frames 0,1,6,8,14,17,19,20 --views lateral --out art/source/3d/_previews/x/tira.png

Vistas: lateral (a ras de suelo, ortografica), q34 (3/4), q34m (3/4 a camara media), low (baja 3/4, tumbado), top (cenital),
sil (silueta negra sobre blanco a 4 m, desde atras y arriba).
Con varias vistas la salida lleva sufijo: tira_<vista>.png; con una, la ruta tal cual.
Antes de importar fija fps=30; oculta del render Cube, Icosphere, Light y Camera
por defecto (y luces/camaras importadas). Eevee, luz plana (mundo + sol suave), fondo oscuro.
Desde Python (dentro de Blender): exec(open(...).read()); make_strips(src, clip, frames, views, out)
"""
import bpy, math, os, sys, datetime
from mathutils import Vector

DEFAULT_OBJS = ("Cube", "Icosphere", "Light", "Camera")
DARK = (0.10, 0.11, 0.13, 1)


def _fw_side(arm, hips, fw_bones):
    a, b = fw_bones
    pb = arm.pose.bones
    if a in pb and b in pb:
        fw = (arm.matrix_world @ pb[b].head) - (arm.matrix_world @ pb[a].head)
        fw.z = 0
        if fw.length > .05:
            fw.normalize()
            return fw
    return Vector((0, 1, 0))


def make_strips(src, clip, frames, views=("lateral",), out="strip.png", hips_bone="Hips",
                fw_bones=("LeftFoot", "LeftToes"), cell=420, font=18, ortho=2.4):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.fps = 30                       # antes de importar
    src = os.path.abspath(src)
    if src.lower().endswith((".glb", ".gltf")):
        bpy.ops.import_scene.gltf(filepath=src)
    else:
        bpy.ops.wm.open_mainfile(filepath=src)
        sc = bpy.context.scene
        sc.render.fps = 30
    for n in DEFAULT_OBJS:                   # objetos por defecto: fuera del render
        if n in bpy.data.objects:
            bpy.data.objects[n].hide_render = True
    sc.render.engine = 'BLENDER_EEVEE'
    arms = [o for o in bpy.data.objects if o.type == 'ARMATURE']
    arm = arms[0] if arms else None
    act = bpy.data.actions.get(clip)
    if arm is None or act is None:
        raise RuntimeError("sin armature o clip %r. Clips: %s" % (clip, [a.name for a in bpy.data.actions]))
    if arm.animation_data is None:
        arm.animation_data_create()
    arm.animation_data.action = act
    if hasattr(act, "slots") and act.slots:
        arm.animation_data.action_slot = act.slots[0]
    f0 = int(act.frame_range[0])
    # mundo oscuro + luz plana
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
    bg = w.node_tree.nodes["Background"]; bg.inputs[0].default_value = DARK; bg.inputs[1].default_value = 1.0
    sc.view_settings.view_transform = 'Standard'
    sc.render.image_settings.file_format = 'PNG'
    sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN'))
    sun.data.energy = 2.5; sun.data.angle = math.radians(40)
    sun.rotation_euler = (math.radians(60), 0, math.radians(30)); sc.collection.objects.link(sun)
    bpy.ops.mesh.primitive_plane_add(size=30); gr = bpy.context.object; gr.name = "ground"
    m = bpy.data.materials.new("g"); m.use_nodes = True
    m.node_tree.nodes["Principled BSDF"].inputs[0].default_value = (0.3, 0.3, 0.32, 1)
    gr.data.materials.append(m)
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam
    sil = bpy.data.materials.new("sil"); sil.use_nodes = True; nt = sil.node_tree; nt.nodes.clear()
    em = nt.nodes.new("ShaderNodeEmission"); em.inputs[0].default_value = (0, 0, 0, 1)
    no = nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(em.outputs[0], no.inputs[0])
    # rotulo: frame + fecha/hora
    r = sc.render
    r.use_stamp = True
    for k in ("use_stamp_frame", "use_stamp_time", "use_stamp_render_time", "use_stamp_camera", "use_stamp_lens",
              "use_stamp_scene", "use_stamp_filename", "use_stamp_marker", "use_stamp_memory", "use_stamp_hostname",
              "use_stamp_sequencer_strip", "use_stamp_timecode", "use_stamp_frame_range"):
        if hasattr(r, k): setattr(r, k, False)
    r.use_stamp_date = True; r.use_stamp_time = True; r.use_stamp_note = True
    r.stamp_font_size = font; r.use_stamp_labels = False
    r.stamp_foreground = (1, 1, 1, 1); r.stamp_background = (0, 0, 0, 0.7)
    r.resolution_x = cell; r.resolution_y = cell; r.resolution_percentage = 100
    def go(f):
        sc.frame_set(f0 + f); bpy.context.view_layer.update()
    go(frames[0])
    fw = _fw_side(arm, hips_bone, fw_bones)
    side = Vector((-fw.y, fw.x, 0))
    def hips():
        pb = arm.pose.bones
        p = arm.matrix_world @ (pb[hips_bone].head if hips_bone in pb else Vector((0, 0, 0)))
        return Vector((p.x, p.y, 0))
    def setcam(loc, tgt, orth=None, lens=50, shift=0.0):
        cam.location = loc
        cam.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
        c = cam.data
        if orth: c.type = 'ORTHO'; c.ortho_scale = orth; c.shift_y = shift
        else: c.type = 'PERSP'; c.lens = lens; c.shift_y = 0
    def cam_for(v, c):
        if v == "lateral": setcam(c + side * 5.0 + Vector((0, 0, 0.4)), c + Vector((0, 0, 0.4)), orth=ortho, shift=0.2)
        elif v == "q34": setcam(c + side * 2.8 + fw * -2.0 + Vector((0, 0, 2.5)), c + Vector((0, 0, 0.65)))
        elif v == "q34m": setcam(c + side * 1.6 + fw * -1.3 + Vector((0, 0, 1.3)), c + Vector((0, 0, 0.6)), lens=45)   # T-037.A10j: 3/4 a camara media (~2,2 m)
        elif v == "low": setcam(c + side * 1.5 + fw * -1.5 + Vector((0, 0, 0.35)), c + Vector((0, 0, 0.12)), lens=40)   # T-037.A10j: camara baja 3/4 para el tumbado
        elif v == "top": setcam(c + Vector((0, 0.05, 4.0)), c + Vector((0, 0, 0.3)))
        elif v == "sil": setcam(c - fw * (4 * math.cos(math.radians(45))) + Vector((0, 0, 4 * math.sin(math.radians(45)) + 0.95)), c + Vector((0, 0, 0.95)))  # 4 m, 45 grados, centrado en el torso
        else: raise ValueError("vista desconocida " + v)
    tmp = os.path.join(bpy.app.tempdir or os.environ.get("TEMP", "."), "anim_strips_cell.png")
    outs = []
    for v in views:
        issil = v == "sil"
        bpy.context.view_layer.material_override = sil if issil else None
        bg.inputs[0].default_value = (1, 1, 1, 1) if issil else DARK
        gr.hide_render = issil
        r.stamp_foreground = (0, 0, 0, 1) if issil else (1, 1, 1, 1)
        r.stamp_background = (1, 1, 1, 0.7) if issil else (0, 0, 0, 0.7)
        cells = []
        for f in frames:
            go(f); cam_for(v, hips())
            r.stamp_note_text = "%s  frame %d" % (clip, f)
            r.filepath = tmp; bpy.ops.render.render(write_still=True)
            img = bpy.data.images.load(tmp, check_existing=False); img.reload()
            cells.append((list(img.pixels[:]), img.size[0], img.size[1])); bpy.data.images.remove(img)
        n = len(cells); W = sum(c[1] for c in cells); H = cells[0][2]
        buf = [0.0] * (W * H * 4); x0 = 0
        for px, w_, h_ in cells:
            for y in range(h_):
                a = y * w_ * 4; b = (y * W + x0) * 4
                buf[b:b + w_ * 4] = px[a:a + w_ * 4]
            x0 += w_
        o = out if len(views) == 1 else os.path.splitext(out)[0] + "_" + v + os.path.splitext(out)[1]
        os.makedirs(os.path.dirname(os.path.abspath(o)), exist_ok=True)
        im = bpy.data.images.new("strip", W, H, alpha=True); im.pixels[:] = buf
        im.filepath_raw = o; im.file_format = 'PNG'; im.save(); bpy.data.images.remove(im)
        outs.append(o); print("STRIP", o, W, H)
    bpy.context.view_layer.material_override = None
    return outs


if __name__ == "__main__" or "--src" in sys.argv:
    import argparse
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    p = argparse.ArgumentParser()
    p.add_argument("--src", required=True); p.add_argument("--clip", required=True)
    p.add_argument("--frames", required=True, help="0,1,6,8")
    p.add_argument("--views", default="lateral"); p.add_argument("--out", required=True)
    p.add_argument("--hips", default="Hips"); p.add_argument("--cell", type=int, default=420)
    a = p.parse_args(argv)
    make_strips(a.src, a.clip, [int(x) for x in a.frames.split(",")], a.views.split(","), a.out, a.hips, cell=a.cell)
