# T-630.6c15 a01: aristas de la malla del cuerpo (y mangas) estiradas respecto al reposo, en la pose de uso. Solo lectura.
# blender -b --python a01_stretch.py -- <blend> [objeto ...]
import sys
sys.path.insert(0, "./art/source/3d/characters/_scripts/T-630.6c12")
a = sys.argv[sys.argv.index('--') + 1:]
import bpy
import numpy as np
bpy.ops.wm.open_mainfile(filepath=a[0])
bpy.context.scene.frame_set(1)
rig = bpy.data.objects['TinyHuman_body.rig']
names = a[1:] or ['TinyHuman_body']
def ev(o):
    oe = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = oe.to_mesh(); P = np.array([list(oe.matrix_world @ v.co) for v in me.vertices]) * 1000; oe.to_mesh_clear(); return P
for n in names:
    o = bpy.data.objects[n]
    rig.data.pose_position = 'REST'; bpy.context.view_layer.update(); P0 = ev(o)
    rig.data.pose_position = 'POSE'; bpy.context.view_layer.update(); P1 = ev(o)
    vg = {g.index: g.name for g in o.vertex_groups}
    E = np.array([[e.vertices[0], e.vertices[1]] for e in o.data.edges])
    l0 = np.linalg.norm(P0[E[:, 0]] - P0[E[:, 1]], axis=1); l1 = np.linalg.norm(P1[E[:, 0]] - P1[E[:, 1]], axis=1)
    r = l1 / np.maximum(l0, 1e-4)
    HB = ('hand_', 'thumb', 'index', 'middle', 'ring', 'pinky')
    hw = np.array([sum(g.weight for g in v.groups if vg[g.group].startswith(HB)) for v in o.data.vertices])
    side = np.array([sum(g.weight for g in v.groups if vg[g.group].endswith('_r')) for v in o.data.vertices])
    if __import__('os').environ.get('HAND'):
        for sd_, nm in ((side > 0.5, 'R'), (side <= 0.5, 'L')):
            m = (hw[E[:, 0]] >= 0.3) & (hw[E[:, 1]] >= 0.3) & sd_[E[:, 0]]
            rr = r[m]; print('[H] mano', nm, 'aristas', int(m.sum()), 'ratio>1.5', int((rr > 1.5).sum()), '>2.5', int((rr > 2.5).sum()), 'max', round(float(rr.max()), 2), 'largo max mm', round(float(l1[m].max()), 2))
            idx = np.where(m)[0]
            for k in idx[np.argsort(-r[idx])[:4]]: print('    ratio %.2f %.2f->%.2f mm p1 %s' % (r[k], l0[k], l1[k], [round(float(x), 1) for x in P1[E[k][0]]]))
        continue
    print('[E]', n, 'aristas', len(E), 'ratio>1.6:', int((r > 1.6).sum()), '>2.5:', int((r > 2.5).sum()), 'max', round(float(r.max()), 2), 'long>1.5mm', int((l1 > 1.5).sum()))
    for k in np.argsort(-r)[:8]:
        v0, v1 = E[k]; g0 = sorted(((vv.weight, vg[vv.group]) for vv in o.data.vertices[v0].groups), reverse=True)[:2]; g1 = sorted(((vv.weight, vg[vv.group]) for vv in o.data.vertices[v1].groups), reverse=True)[:2]
        print('   ratio %.2f largo %.2f->%.2f mm  p0 %s p1 %s  %s | %s' % (r[k], l0[k], l1[k], [round(float(x), 1) for x in P1[v0]], [round(float(x), 1) for x in P1[v1]], [(round(w, 2), g) for w, g in g0], [(round(w, 2), g) for w, g in g1]))
