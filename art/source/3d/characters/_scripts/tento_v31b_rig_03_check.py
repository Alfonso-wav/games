# Tento v3.1b rig (T-037.A9b): checks + previews. blender -b tento_v31_game_rig_b.blend --python this -- <out_prefix>
# Merges the b props in memory (not saved), measures legs/hips/feet/height/min z and renders rest + pose.
import bpy, sys, math, numpy as np
from mathutils import Vector, Euler
D = './art/source/3d/characters'
pre = sys.argv[sys.argv.index('--') + 1]
sys.argv = [sys.argv[0], '--', 'Tento_rig', D + '/tento_v31b_props.blend']
exec(open(D + '/_scripts/tento_v31_props_merge.py', encoding='utf-8').read())
rig = bpy.data.objects['Tento_rig']; pb = rig.pose.bones
bpy.context.view_layer.update()
def leg(s):
    h, k, a = pb[s + 'UpperLeg'].head.copy(), pb[s + 'LowerLeg'].head.copy(), pb[s + 'Foot'].head.copy(); return h, k, a, (k - h).length, (a - k).length
LL, LR = leg('Left'), leg('Right')
print('CHK leg L thigh %.4f shin %.4f total %.4f | R thigh %.4f shin %.4f total %.4f | diff %.2f mm' % (LL[3], LL[4], LL[3] + LL[4], LR[3], LR[4], LR[3] + LR[4], 1000 * abs(LL[3] + LL[4] - LR[3] - LR[4])))
print('CHK hips L', tuple(round(x, 4) for x in LL[0]), 'R', tuple(round(x, 4) for x in LR[0]), 'ankle L', tuple(round(x, 4) for x in LL[2]), 'R', tuple(round(x, 4) for x in LR[2]))
for s in ('Left', 'Right'):
    h, k, a = pb[s + 'UpperLeg'].head, pb[s + 'LowerLeg'].head, pb[s + 'Foot'].head
    t, sh = (k - h).normalized(), (a - k).normalized(); print('CHK %s knee flexion %.1f deg, chord tilt from vertical %.1f deg' % (s, math.degrees(t.angle(sh)), math.degrees((a - h).normalized().angle(Vector((0, 0, -1))))))
    f = pb[s + 'Foot'].tail - pb[s + 'Foot'].head; fl = Vector((f.x, f.y, 0)); print('CHK %s foot bone slope %.1f deg (ankle->ball), turn-out %.1f deg' % (s, math.degrees(math.atan2(-f.z, fl.length)), math.degrees(math.atan2(abs(f.x), -f.y))))
dg = bpy.context.evaluated_depsgraph_get(); zmin = 1e9; zmax = -1e9; per = {}
for ob in bpy.data.objects:
    if ob.type != 'MESH' or ob.name == 'Tento_high': continue
    e = ob.evaluated_get(dg); me = e.to_mesh(); P = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', P); P = P.reshape(-1, 3); e.to_mesh_clear()
    if len(P): per[ob.name] = (P[:, 2].min(), P[:, 2].max())
for k, v in per.items(): print('CHK obj %-18s zmin %+.4f zmax %.4f' % (k, v[0], v[1]))
print('CHK body height (Tento_game zmax) %.4f ; lowest of everything %+.4f' % (per['Tento_game'][1], min(v[0] for v in per.values())))
# claws near the floor: foot claws and toes
for n in ('Tento_claws_foot', 'Tento_toes'):
    if n in per: print('CHK', n, 'clearance over floor mm', round(per[n][0] * 1000, 1))
# ---- render
sc = bpy.context.scene; sc.render.engine = 'BLENDER_WORKBENCH'
for ob in bpy.data.objects:
    if ob.name == 'Tento_high': ob.hide_render = True
for ob in bpy.data.objects:
    for m in getattr(ob, 'modifiers', []):
        if m.type == 'PARTICLE_SYSTEM': m.show_viewport = False; m.show_render = False
sh = sc.display.shading; sh.light = 'STUDIO'; sh.color_type = 'SINGLE'; sh.single_color = (0.62, 0.6, 0.6)
sc.view_settings.view_transform = 'Standard'; w = bpy.data.worlds.new('w'); sc.world = w; w.color = (0.92, 0.92, 0.95)
cd = bpy.data.cameras.new('c'); cd.type = 'ORTHO'; cd.ortho_scale = 1.7; co = bpy.data.objects.new('c', cd); sc.collection.objects.link(co); sc.camera = co
sc.render.resolution_x, sc.render.resolution_y = 800, 800
rig.show_in_front = True; rig.data.display_type = 'STICK'
def render(tag, views):
    for name, loc, tgt in views:
        co.location = loc; co.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
        sc.render.filepath = '%s_%s_%s.png' % (pre, tag, name); bpy.ops.render.render(write_still=True)
VW = (('front', (0, -4, 0.62), (0, 0, 0.62)), ('side', (4, 0, 0.62), (0, 0, 0.62)), ('back', (0, 4, 0.62), (0, 0, 0.62)), ('q34', (2.8, -2.8, 0.9), (0, 0, 0.62)))
render('rest', VW)
POSE = {'LeftUpperLeg': (-30, 0, 0), 'LeftLowerLeg': (45, 0, 0), 'RightUpperLeg': (25, 0, 0), 'RightLowerLeg': (-35, 0, 0), 'LeftFoot': (-15, 0, 0), 'RightFoot': (10, 0, 0), 'LeftToes': (20, 0, 0),
        'Hips': (0, 0, 8), 'Spine': (6, 0, 0), 'Head': (0, 0, 20), 'LeftUpperArm': (0, 0, 15), 'RightUpperArm': (-20, 0, 0)}
for n, e in POSE.items(): pb[n].rotation_mode = 'XYZ'; pb[n].rotation_euler = Euler([math.radians(a) for a in e])
bpy.context.view_layer.update(); render('pose', VW[:2] + VW[3:])
