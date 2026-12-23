# tento_v31c_check.py: blender -b tento_v31_game_rig_c.blend --python this -- <out_prefix>   (merges tento_v31c_props.blend in memory, not saved)
exec(open('./art/source/3d/characters/_scripts/tento_v31c_common.py').read())
from mathutils import bvhtree
pre = sys.argv[sys.argv.index('--') + 1]
rig = merge(D + '/tento_v31c_props.blend'); co = setup_render(); pb = rig.pose.bones
rig.hide_render = True
for o in bpy.data.objects:
    if o.name in ('Tento_whiskers', 'Tento_soil_clods'): o.hide_render = True
WALK = {
 'F1': {'LeftUpperLeg': (-25, 0, 0), 'LeftLowerLeg': (8, 0, 0), 'LeftFoot': (-15, 0, 0), 'RightUpperLeg': (20, 0, 0), 'RightLowerLeg': (25, 0, 0), 'RightFoot': (30, 0, 0), 'RightToes': (15, 0, 0), 'Hips': (0, 0, 5), 'LeftUpperArm': (15, 0, 0), 'RightUpperArm': (-15, 0, 0)},
 'F2': {'LeftUpperLeg': (0, 0, 0), 'LeftLowerLeg': (5, 0, 0), 'RightUpperLeg': (-12, 0, 0), 'RightLowerLeg': (60, 0, 0), 'RightFoot': (20, 0, 0), 'RightToes': (10, 0, 0)},
 'F3': {'RightUpperLeg': (-25, 0, 0), 'RightLowerLeg': (8, 0, 0), 'RightFoot': (-15, 0, 0), 'LeftUpperLeg': (20, 0, 0), 'LeftLowerLeg': (25, 0, 0), 'LeftFoot': (30, 0, 0), 'LeftToes': (15, 0, 0), 'Hips': (0, 0, -5), 'LeftUpperArm': (-15, 0, 0), 'RightUpperArm': (15, 0, 0)},
 'F4': {'RightUpperLeg': (0, 0, 0), 'RightLowerLeg': (5, 0, 0), 'LeftUpperLeg': (-12, 0, 0), 'LeftLowerLeg': (60, 0, 0), 'LeftFoot': (20, 0, 0), 'LeftToes': (10, 0, 0)}}
dg = bpy.context.evaluated_depsgraph_get()
def evp(name):
    e = bpy.data.objects[name].evaluated_get(dg); m = e.to_mesh(); P = np.empty(len(m.vertices) * 3, np.float32); m.vertices.foreach_get('co', P); fa = [tuple(p.vertices) for p in m.polygons]; e.to_mesh_clear(); return P.reshape(-1, 3).astype(float), fa
def check(tag):
    dg.update(); bp, bf = evp('Tento_game'); tr = [(f[0], f[i], f[i + 1]) for f in bf for i in range(1, len(f) - 1)]
    bvh = bvhtree.BVHTree.FromPolygons([Vector(p) for p in bp], tr)
    for nm in ('Tento_splint', 'Tento_claws_foot', 'Tento_stick'):
        sp, _ = evp(nm); ins = 0; dmax = 0; dfar = 0
        for p in sp:
            loc, nor, idx, d = bvh.find_nearest(Vector(p))
            if loc is None: continue
            side = (Vector(p) - loc).dot(nor)
            if nm == 'Tento_splint' and side < -0.0005: ins += 1; dmax = max(dmax, -side)
        extra = ''
        if nm == 'Tento_claws_foot':
            tp, _ = evp('Tento_toes'); extra = ' | max over claw verts of dist to nearest toe vert %.1f mm' % (max(np.linalg.norm(tp - p, axis=1).min() for p in sp) * 1000)
        print('CHK %s %s verts %d inside body %d maxdepth %.1f mm%s' % (tag, nm, len(sp), ins, dmax * 1000, extra))
pose(rig, {}); check('rest')
# stick-to-hand distance at rest and in F1
def hand_gap(tag):
    sp, _ = evp('Tento_stick'); hp, _ = evp('Tento_claws_hand'); right = hp[hp[:, 0] < 0]; best = min(np.linalg.norm(right - p, axis=1).min() for p in sp[::3]); print('CHK %s stick<->right claws min dist %.1f mm' % (tag, best * 1000))
hand_gap('rest')
VS = (('side', (4, 0.03, 0.3), (0, 0.03, 0.3), 1.0), ('front', (0.15, -4, 0.3), (0.15, 0, 0.3), 1.0))
if 'walk' in pre or True:
    for k, P_ in WALK.items():
        pose(rig, P_); check(k)
        if k == 'F1': hand_gap(k)
        shot(co, '%s_walk_%s_side.png' % (pre, k), (4, 0.03, 0.62), (0, 0.03, 0.62), 1.7)
        shot(co, '%s_walk_%s_front.png' % (pre, k), (0, -4, 0.62), (0, 0, 0.62), 1.7)
pose(rig, {})
shot(co, pre + '_rest_legF.png', (0.2, -3, 0.2), (0.2, 0, 0.2), 0.6)
shot(co, pre + '_rest_legS.png', (3, 0.03, 0.2), (0, 0.03, 0.2), 0.6)
shot(co, pre + '_rest_legQ.png', (2.2, -2.2, 0.35), (0.2, 0, 0.2), 0.7)
shot(co, pre + '_rest_hand.png', (-3, -3, 0.62), (-0.45, -0.15, 0.62), 0.55)
shot(co, pre + '_rest_quiv.png', (2, 2, 0.95), (0, 0.45, 0.95), 1.1)
