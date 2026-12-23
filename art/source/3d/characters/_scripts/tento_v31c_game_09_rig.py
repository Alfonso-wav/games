# Tento v3.1c (T-037.A9 fase 2) - 09 rig: armature with the v2 bone names (V3_BONES in tento_v3_A6_limp.py), automatic weights + touch-up (shoulders, hips, snout), toes rigid. Saves tento_v31_game_rig.blend.
# blender -b tento_v31_game.blend --python this
import bpy, math, time
import numpy as np
from mathutils import Vector, Matrix
D = './art/source/3d/characters'
t0 = time.time()
ns = {'Vector': Vector, 'Matrix': Matrix, 'math': math, 'np': np, '__builtins__': __builtins__}
exec(open(D + '/_scripts/tento_v31c_geo.py', encoding='utf-8').read(), ns)
lo = bpy.data.objects['Tento_game']; toes = bpy.data.objects['Tento_toes']; hi = bpy.data.objects['Tento_high']
V = Vector
# ---- bone table: name -> (head, tail, parent, connect)
sp = ns['SPD']; ap = ns['ARM_PTS']; FOOT = ns['FOOT']
def arm(s):
    c, yd, zn = sp[s]; c = V(c); y = V(yd).normalized(); S, O = V(ap[s][0]), V(ap[s][1]); E = c - y * 0.045
    return S, O, E, c + y * 0.14
B = {}
B['Hips'] = ((0, 0.075, 0.48), (0, 0.09, 0.64), None)
B['Spine'] = ((0, 0.09, 0.64), (-0.02, 0.05, 0.86), 'Hips')
B['Chest'] = ((-0.02, 0.05, 0.86), (-0.05, -0.01, 1.05), 'Spine')
B['Neck'] = ((-0.05, -0.01, 1.05), (-0.03, -0.06, 1.11), 'Chest')
B['Head'] = ((-0.03, -0.06, 1.11), (0.0, -0.30, 1.09), 'Neck')
B['snout'] = ((0.0, -0.30, 1.09), (0.0, -0.80, 1.017), 'Head')
for s, side in ((1, 'Left'), (-1, 'Right')):
    S, O, E, H = arm(s)
    B[side + 'UpperArm'] = (S, O, 'Chest'); B[side + 'LowerArm'] = (O, E, side + 'UpperArm'); B[side + 'Hand'] = (E, H, side + 'LowerArm')
HIP = {1: V(ns['HIP_L']), -1: V(ns['HIP_R'])}; KNEE = {1: V(ns['KNEE_L']), -1: V(ns['KNEE_R'])}; ANK = {1: V(ns['ANK_L']), -1: V(ns['ANK_R'])}
for s, side in ((1, 'Left'), (-1, 'Right')):
    A, f = FOOT[s]; f = V(f); tp = ns['toe_tips'](s); tb = sum((b for b, t in tp), V()) / 5; tt = sum((t for b, t in tp), V()) / 5
    B[side + 'UpperLeg'] = (HIP[s], KNEE[s], 'Hips'); B[side + 'LowerLeg'] = (KNEE[s], ANK[s], side + 'UpperLeg')
    B[side + 'Foot'] = (ANK[s], tb, side + 'LowerLeg'); B[side + 'Toes'] = (tb, tt, side + 'Foot')
ad = bpy.data.armatures.new('Tento_rig'); arm_ob = bpy.data.objects.new('Tento_rig', ad); bpy.context.scene.collection.objects.link(arm_ob)
bpy.context.view_layer.objects.active = arm_ob; arm_ob.select_set(True); bpy.ops.object.mode_set(mode='EDIT')
for n, (h, t, p) in B.items():
    eb = ad.edit_bones.new(n); eb.head = V(h); eb.tail = V(t); eb.roll = 0.0
for n, (h, t, p) in B.items():
    if p:
        eb = ad.edit_bones[n]; eb.parent = ad.edit_bones[p]; eb.use_connect = (V(h) - V(B[p][1])).length < 1e-4
bpy.ops.object.mode_set(mode='OBJECT'); ad.display_type = 'OCTAHEDRAL'
bones = list(B.keys()); print('RIG bones', len(bones))
# ---- weights
for ob in (lo,):
    for m in list(ob.modifiers):
        pass
bpy.ops.object.select_all(action='DESELECT'); lo.select_set(True); arm_ob.select_set(True); bpy.context.view_layer.objects.active = arm_ob
for g in [g for g in lo.vertex_groups if g.name in bones]: lo.vertex_groups.remove(g)
bpy.ops.object.parent_set(type='ARMATURE_AUTO')
nv = len(lo.data.vertices); idx = {n: lo.vertex_groups[n].index for n in bones if n in lo.vertex_groups}
Wm = np.zeros((nv, len(bones)), np.float64)
for v in lo.data.vertices:
    for g in v.groups:
        for j, n in enumerate(bones):
            if idx.get(n) == g.group: Wm[v.index, j] = g.weight
P = np.empty(nv * 3, np.float32); lo.data.vertices.foreach_get('co', P); P = P.reshape(-1, 3).astype(np.float64)
empty = Wm.sum(1) < 1e-6; print('RIG auto-weights: verts without weight', int(empty.sum()))
def seg_d(P, h, t):
    h = np.array(h); t = np.array(t); ab = t - h; u = np.clip(((P - h) @ ab) / (ab @ ab), 0, 1); return np.linalg.norm(P - (h + u[:, None] * ab), axis=1)
bi = {n: j for j, n in enumerate(bones)}
Dm = np.stack([seg_d(P, B[n][0], B[n][1]) for n in bones], 1)
if empty.any():
    for i in np.nonzero(empty)[0]: Wm[i, np.argmin(Dm[i])] = 1.0
# ---- touch-up: Laplacian smoothing of the weights in the shoulder / hip zones, explicit snout blend, arm tube follows the forearm
nbr = [[] for _ in range(nv)]
for e in lo.data.edges: a, b = e.vertices; nbr[a].append(b); nbr[b].append(a)
def zone_smooth(mask, it, k):
    global Wm
    for _ in range(it):
        N = np.array([Wm[nbr[i]].mean(0) if nbr[i] else Wm[i] for i in range(nv)]); Wm = np.where(mask[:, None], (1 - k) * Wm + k * N, Wm)
zs = np.zeros(nv, bool)
for s in (1, -1): zs |= np.linalg.norm(P - np.array(ap[s][0]), axis=1) < 0.26
zh = np.zeros(nv, bool)
for s in (1, -1): zh |= np.linalg.norm(P - np.array(HIP[s]), axis=1) < 0.26
zone_smooth(zs, 16, 0.6); zone_smooth(zh, 10, 0.6)
# snout: head region y < -0.12 above z 0.92 -> Head/snout/Neck blend by y
hd = (P[:, 1] < -0.10) & (P[:, 2] > 0.93)
t = np.clip((-P[:, 1] - 0.22) / 0.22, 0, 1); t = t * t * (3 - 2 * t)
for i in np.nonzero(hd)[0]:
    keep = Wm[i, bi['Neck']] * (P[i, 1] > -0.16)
    Wm[i] = 0; Wm[i, bi['Snout' if 'Snout' in bi else 'snout']] = t[i]; Wm[i, bi['Head']] = 1 - t[i]
zone_smooth(hd & (P[:, 1] > -0.40) & (P[:, 1] < -0.15), 3, 0.5)
# limit to 4 influences + normalise
for i in range(nv):
    r = Wm[i]; 
    if (r > 0).sum() > 4: r[np.argsort(r)[:-4]] = 0
    Wm[i] = r / r.sum()
for n in bones:
    g = lo.vertex_groups.get(n) or lo.vertex_groups.new(name=n); g.add(list(range(nv)), 0.0, 'REPLACE')
for j, n in enumerate(bones):
    g = lo.vertex_groups[n]
    for i in np.nonzero(Wm[:, j] > 1e-4)[0]: g.add([int(i)], float(Wm[i, j]), 'REPLACE')
for m in list(lo.modifiers):
    if m.type == 'ARMATURE': bpy.ops.object.modifier_move_to_index({'object': lo}, modifier=m.name, index=0) if False else None
bpy.context.view_layer.objects.active = lo
while lo.modifiers[0].type != 'ARMATURE':
    with bpy.context.temp_override(object=lo, active_object=lo): bpy.ops.object.modifier_move_up(modifier=[m for m in lo.modifiers if m.type == 'ARMATURE'][0].name)
# ---- toes rigid
tp_ = np.empty(len(toes.data.vertices) * 3, np.float32); toes.data.vertices.foreach_get('co', tp_); tp_ = tp_.reshape(-1, 3)
for n in ('LeftToes', 'RightToes'): toes.vertex_groups.new(name=n)
for i, p in enumerate(tp_): toes.vertex_groups['LeftToes' if p[0] > 0 else 'RightToes'].add([i], 1.0, 'REPLACE')
toes.parent = arm_ob; toes.matrix_parent_inverse = arm_ob.matrix_world.inverted()
md = toes.modifiers.new('Armature', 'ARMATURE'); md.object = arm_ob
hi.hide_set(True)
print('RIG order', [m.type for m in lo.modifiers], 'time', round(time.time() - t0, 1))
bpy.ops.wm.save_as_mainfile(filepath=D + '/tento_v31_game_rig.blend')
