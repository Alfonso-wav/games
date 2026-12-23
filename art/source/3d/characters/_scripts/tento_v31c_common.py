# tento_v31c_common.py (T-037.A11c / Bruno): helpers for the v3.1c props pass. exec() it from another script.
import bpy, sys, math, json, numpy as np
from mathutils import Vector, Euler
D = './art/source/3d/characters'
PV = './art/source/3d/_previews'
def merge(props_blend):
    a = sys.argv; sys.argv = [a[0], '--', 'Tento_rig', props_blend]
    exec(open(D + '/_scripts/tento_v31_props_merge.py', encoding='utf-8').read(), globals())
    sys.argv = a
    return bpy.data.objects['Tento_rig']
def setup_render(res=(900, 900)):
    sc = bpy.context.scene; sc.render.engine = 'BLENDER_WORKBENCH'
    for ob in bpy.data.objects:
        if ob.name == 'Tento_high': ob.hide_render = True; ob.hide_viewport = True
        for m in getattr(ob, 'modifiers', []):
            if m.type == 'PARTICLE_SYSTEM': m.show_viewport = False; m.show_render = False
    sh = sc.display.shading; sh.light = 'STUDIO'; sh.color_type = 'MATERIAL'; sh.show_cavity = True
    sc.view_settings.view_transform = 'Standard'; w = bpy.data.worlds.new('w'); sc.world = w; w.color = (0.55, 0.55, 0.58)
    cd = bpy.data.cameras.new('c'); cd.type = 'ORTHO'; co = bpy.data.objects.new('c', cd); sc.collection.objects.link(co); sc.camera = co
    sc.render.resolution_x, sc.render.resolution_y = res
    return co
def shot(co, path, loc, tgt, scale):
    sc = bpy.context.scene; co.data.ortho_scale = scale; co.location = loc; co.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = path; bpy.ops.render.render(write_still=True)
def pose(rig, P):
    pb = rig.pose.bones
    for b in pb: b.rotation_mode = 'XYZ'; b.rotation_euler = (0, 0, 0); b.location = (0, 0, 0)
    for n, e in P.items(): pb[n].rotation_euler = Euler([math.radians(a) for a in e])
    bpy.context.view_layer.update()
