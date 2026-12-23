# T-630.6c12 a02: geometria de las manos del rig base (reposo): huesos, ejes locales, modos de rotacion, vertices por grupo
import bpy, sys
from mathutils import Vector
rig = bpy.data.objects['TinyHuman_body.rig']
body = bpy.data.objects['TinyHuman_body']
print('[A] accion', rig.animation_data.action.name if rig.animation_data and rig.animation_data.action else None, 'pos', rig.data.pose_position)
rig.data.pose_position = 'REST'
bpy.context.view_layer.update()
mw = rig.matrix_world
print('[A] rig world', [round(x, 4) for x in mw.translation], 'scale', mw.to_scale())
for side in ('l', 'r'):
    for n in ['clavicle', 'upperarm', 'lowerarm', 'hand'] + [f + '_0%d' % i for f in ('thumb', 'index', 'middle', 'ring', 'pinky') for i in (1, 2, 3)]:
        b = rig.data.bones.get(n + '_' + side) if '_0' not in n else rig.data.bones.get(n + '_' + side)
        if b is None:
            print('[A] falta', n, side); continue
        h = mw @ b.head_local; t = mw @ b.tail_local
        M = mw.to_3x3() @ b.matrix_local.to_3x3()
        ax = [tuple(round(v, 2) for v in M.col[i]) for i in range(3)]
        pb = rig.pose.bones[b.name]
        print('[A] %-12s h %s t %s L %.2f x%s y%s z%s %s' % (b.name, tuple(round(v * 1000, 2) for v in h), tuple(round(v * 1000, 2) for v in t), (t - h).length * 1000, ax[0], ax[1], ax[2], pb.rotation_mode))
# vertices ponderados por huesos de dedos
vg = {g.index: g.name for g in body.vertex_groups}
cnt = {}
for v in body.data.vertices:
    best = None; bw = 0
    for g in v.groups:
        if g.weight > bw: bw = g.weight; best = vg[g.group]
    if best: cnt[best] = cnt.get(best, 0) + 1
print('[A] vertices por hueso dominante', {k: v for k, v in cnt.items() if 'hand' in k or '_0' in k})
# huesos extra / constraints
print('[A] constraints', [(pb.name, [c.type for c in pb.constraints]) for pb in rig.pose.bones if pb.constraints])
# alturas de la malla de mano: bbox de verts dominados por hand_l/dedos
P = body.matrix_world
for side in ('l',):
    vs = []
    for v in body.data.vertices:
        for g in v.groups:
            if g.weight > 0.5 and (vg[g.group].endswith('_' + side) and ('_0' in vg[g.group] or 'hand' in vg[g.group])): vs.append(P @ v.co)
    if vs:
        print('[A] bbox mano', side, [round(min(p[i] for p in vs) * 1000, 2) for i in range(3)], [round(max(p[i] for p in vs) * 1000, 2) for i in range(3)], len(vs))
