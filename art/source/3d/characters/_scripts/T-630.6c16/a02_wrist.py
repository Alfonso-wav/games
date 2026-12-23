# T-630.6c16 a02: piel de muñeca/mano y boca del puño, en mundo y en local de la barrena. Solo lectura.
import bpy, sys, numpy as np
from mathutils import Vector
a = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.open_mainfile(filepath=a[0]); bpy.context.scene.frame_set(1); dg = bpy.context.evaluated_depsgraph_get()
rig = bpy.data.objects['TinyHuman_body.rig']; body = bpy.data.objects['TinyHuman_body']; root = bpy.data.objects['carburo_hand_drill']; inv = root.matrix_world.inverted()
for n in ('TinyHuman_body', 'v4_mangas', 'v4_ataduras_mangas', 'c14_straps'):
    o = bpy.data.objects[n]; print('[M]', n, 'mw t', [round(x * 1000, 2) for x in o.matrix_world.translation], 'esc', o.matrix_world.to_scale()[:], [(m.type, m.object.name if getattr(m, 'object', None) else None, m.show_render) for m in o.modifiers], 'sk', bool(o.data.shape_keys), 'vg', [g.name for g in o.vertex_groups][:30] if n != 'TinyHuman_body' else '')
def W(o):
    oe = o.evaluated_get(dg); me = oe.to_mesh(); P = np.array([(oe.matrix_world @ v.co)[:] for v in me.vertices]) * 1000; oe.to_mesh_clear(); return P
P = W(body); vg = {g.index: g.name for g in body.vertex_groups}
bones = {b.name for b in rig.data.bones}
wt = [{vg[g.group]: g.weight for g in v.groups if vg[g.group] in bones} for v in body.data.vertices]
loc = lambda p: [round(x, 2) for x in (inv @ (Vector(p) * 0.001)) * 1000]
r = lambda p: [round(float(x), 2) for x in p]
for s in 'lr':
    fing = tuple(f + '_0' for f in ('index', 'middle', 'ring', 'pinky', 'thumb'))
    H = np.array([sum(w for k, w in d.items() if (k == 'hand_' + s or (k.startswith(fing) and k.endswith('_' + s)))) for d in wt])
    LA = np.array([d.get('lowerarm_' + s, 0) for d in wt])
    band = (H > .35) & (H < .65) & (LA > .2); print('[P]', s, 'piel muñeca n', band.sum(), 'c', r(P[band].mean(0)), 'local', loc(P[band].mean(0)), 'radio', r(np.linalg.norm(P[band] - P[band].mean(0), axis=1)[:12]))
    onlyh = np.array([d.get('hand_' + s, 0) > .8 for d in wt]); print('    palma c', r(P[onlyh].mean(0)), 'local', loc(P[onlyh].mean(0)), 'n mano', (H > .5).sum(), 'tris mano', sum(1 for p in body.data.polygons if all(H[i] > .5 for i in p.vertices)), 'polys', 'mat', set(p.material_index for p in body.data.polygons if all(H[i] > .5 for i in p.vertices)))
    for f in fing:
        q = np.array([max(d.get(f + str(i) + '_' + s, 0) for i in (3,)) > .5 for d in wt]); print('    ', f, 'punta', r(P[q].mean(0)), 'local', loc(P[q].mean(0)))
    pb = rig.pose.bones; print('    codo', r((rig.matrix_world @ pb['lowerarm_' + s].head) * 1000), 'muñeca hueso', r((rig.matrix_world @ pb['hand_' + s].head) * 1000), 'reposo muñeca', r(rig.data.bones['hand_' + s].head_local * 1000), 'local', loc((rig.matrix_world @ pb['hand_' + s].head) * 1000))
    # puño
    for n in ('v4_ataduras_mangas', 'v4_mangas'):
        o = bpy.data.objects[n]; Q = W(o); g = {x.index: x.name for x in o.vertex_groups}
        sel = np.array([max(v.groups, key=lambda q: q.weight).group for v in o.data.vertices]); names = [g[i] for i in sel]
        m = np.array([x.endswith('_' + s) and x.startswith(('lowerarm', 'hand')) for x in names])
        ax = np.array(((rig.matrix_world @ pb['hand_' + s].head) - (rig.matrix_world @ pb['lowerarm_' + s].head)).normalized()[:]); h = np.array((rig.matrix_world @ pb['hand_' + s].head)[:]) * 1000
        t = (Q[m] - h) @ ax
        for lo in np.arange(-6, 3.0, .5):
            b = (t >= lo) & (t < lo + .5)
            if b.sum() > 3:
                q = Q[m][b]; c = q.mean(0); rr = np.linalg.norm((q - c) - np.outer((q - c) @ ax, ax), axis=1); print('    ', n, 't %.1f' % lo, 'n', b.sum(), 'c', r(c), 'r %.2f/%.2f' % (rr.min(), rr.max()))
me = bpy.data.objects['c14_straps']
print('[C]', [round(x, 3) for x in root.matrix_world.to_scale()])
