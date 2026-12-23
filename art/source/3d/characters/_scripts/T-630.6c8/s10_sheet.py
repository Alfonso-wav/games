# T-630.6c8 s10: hoja de contacto de la barrena, luz neutra (solo lectura del .blend; renders a TEMP).
import sys, os, math, shutil
sys.path.insert(0, './art/source/3d/characters/_scripts/T-630.6c1')
from rlib import *
import bpy, bmesh
import numpy as np
from mathutils import Vector

DRILL = CH + '/carburo_hand_drill.blend'
OUTP = PREV + '/T-630.6c8_drill_sheet.png'
TMPD = os.environ.get('TEMP', 'C:/tmp').replace('\\', '/') + '/c8_%d' % os.getpid(); os.makedirs(TMPD, exist_ok=True)
W = H = 600; COLS = 3


def neutral_scene(char=None):
    sc = bpy.context.scene
    setup_render(samples=40, rx=W, ry=H, gpu=True)
    w = bpy.data.worlds.new('wn'); sc.world = w; w.use_nodes = True
    bg = w.node_tree.nodes['Background']; bg.inputs[0].default_value = (0.42, 0.42, 0.42, 1); bg.inputs[1].default_value = 0.55
    cam = make_cam()
    d = bpy.data.lights.new('keyn', 'AREA'); d.size = .15; d.energy = 0.45 * math.pi * math.pi * .15 ** 2 * 1.25
    k = bpy.data.objects.new('keyn', d); sc.collection.objects.link(k)
    return cam, k


def render(cam, key, tgt, dirv, dist, lens, fn):
    tgt = Vector(tgt) * MM if not isinstance(tgt, float) else tgt
    dv = Vector(dirv).normalized(); side = dv.cross(Vector((0, 0, 1))).normalized()
    lp = tgt + (dv + side * -.7 + Vector((0, 0, .7))).normalized() * .15
    key.location = lp; key.rotation_euler = (tgt - lp).to_track_quat('-Z', 'Y').to_euler()
    f = TMPD + '/' + fn + '.png'; shoot(cam, f, tgt + dv * dist, tgt, lens); return f


files = []
bpy.ops.wm.open_mainfile(filepath=DRILL)
cam, key = neutral_scene()
sc = bpy.context.scene
arm2 = bpy.data.objects['carburo_drill_crank_arm2']
C = (0, -24, 2)
files.append(render(cam, key, C, (1, 0, .03), .183, 85, 'a_perfil_L'))
files.append(render(cam, key, C, (-1, 0, .03), .183, 85, 'b_perfil_R'))
files.append(render(cam, key, C, (.7, -.8, .5), .19, 85, 'c_tres_delante'))
files.append(render(cam, key, C, (-.6, .8, .5), .19, 85, 'd_tres_detras'))
files.append(render(cam, key, (0, -15, .5), (.55, -.75, -.12), .042, 85, 'e_engranes'))
arm2.animation_data.action = bpy.data.actions['drill_stored']; bpy.context.view_layer.update()
files.append(render(cam, key, (0, -12, 4), (.6, -.7, .6), .095, 85, 'f_plegada'))
arm2.animation_data.action = bpy.data.actions['drill_ready']; bpy.context.view_layer.update()
files.append(render(cam, key, (0, -12, 4), (.6, -.7, .6), .095, 85, 'g_lista'))
# silueta: 100 px de largo, piezas en negro
sil = TMPD + '/h_sil.png'
for o in sc.objects:
    if o.type == 'MESH':
        for i in range(len(o.data.materials)):
            m = bpy.data.materials.new('s%d' % i); m.use_nodes = True; m.node_tree.nodes['Principled BSDF'].inputs[0].default_value = (0.02, 0.02, 0.02, 1); o.data.materials[i] = m
sc.render.resolution_x = 100; sc.render.resolution_y = 100
w = sc.world; w.node_tree.nodes['Background'].inputs[0].default_value = (1, 1, 1, 1); w.node_tree.nodes['Background'].inputs[1].default_value = 1.0
key.hide_render = True
shoot(cam, sil, Vector(C) * MM + Vector((1, 0, .03)).normalized() * .095, Vector(C) * MM, 85); sc.render.resolution_x = W; sc.render.resolution_y = H
files.append(sil)

# escala junto al personaje
src = CH + '/tiny_human_v4_carburo.blend'; cp = TMPD + '/char.blend'; shutil.copyfile(src, cp)
bpy.ops.wm.open_mainfile(filepath=cp)
with bpy.data.libraries.load(DRILL, link=False) as (df, dt): dt.objects = df.objects
sc = bpy.context.scene
for o in dt.objects:
    if o is not None: sc.collection.objects.link(o)
roo = bpy.data.objects['carburo_hand_drill']
zmin = min((o.matrix_world @ Vector(c)).z for o in sc.objects if o.type == 'MESH' and not o.name.startswith('carburo') for c in o.bound_box)
roo.rotation_euler = (math.radians(70), 0, 0); roo.location = (.03, -.006, 0); bpy.context.view_layer.update()
zl = min((o.matrix_world @ Vector(c)).z for o in sc.objects if o.name.startswith('carburo') and o.type == 'MESH' for c in o.bound_box)
roo.location.z += zmin - zl
cam, key = neutral_scene()
files.append(render(cam, key, (.012, 0, .048 * 1000), (0, -1, .06), .30, 85, 'i_escala') if False else None)
tg = Vector((.012, 0, .048))
dv = Vector((0.15, -1, .06)).normalized(); side = dv.cross(Vector((0, 0, 1))).normalized(); lp = tg + (dv + side * -.7 + Vector((0, 0, .7))).normalized() * .15
key.location = lp; key.rotation_euler = (tg - lp).to_track_quat('-Z', 'Y').to_euler()
f = TMPD + '/i_escala.png'; shoot(cam, f, tg + dv * .30, tg, 85)
files = [x for x in files if x]; files.append(f)

R = (len(files) + COLS - 1) // COLS; canvas = np.zeros((H * R, W * COLS, 4), dtype=np.float32); canvas[..., 3] = 1; canvas[..., :3] = .42
for i, fl in enumerate(files):
    im = bpy.data.images.load(fl); wi, hi = im.size; px = np.array(im.pixels[:], dtype=np.float32).reshape(hi, wi, 4)
    r, c = divmod(i, COLS); y0 = (R - 1 - r) * H; x0 = c * W
    if wi != W: y0 += (H - hi) // 2; x0 += (W - wi) // 2
    canvas[y0:y0 + hi, x0:x0 + wi] = px
out = bpy.data.images.new('sheet', W * COLS, H * R, alpha=False); out.pixels = canvas.ravel().tolist(); out.filepath_raw = OUTP; out.file_format = 'PNG'; out.save()
print('[D] hoja', OUTP, W * COLS, H * R, 'zmin_char', zmin, 'zmin_drill', zl)
shutil.rmtree(TMPD, ignore_errors=True)
