# T-630.6c20 d20: prueba de deformacion con las 4 poses. Solo lectura (no guarda).
# Por malla con skin: estiramiento de aristas (evaluada en pose / evaluada en reposo) y 'rezago' (vertices con un hueso dominante >0.9 que no
# siguen el movimiento rigido de ese hueso: residuo en mm). Por pieza hija de hueso: desplazamiento en mm.
# blender -b --python d20_test.py -- <v8.blend>
import sys, os, bpy, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import p20_poses as P
bpy.ops.wm.open_mainfile(filepath=sys.argv[sys.argv.index('--') + 1])
rig = bpy.data.objects['TinyHuman_body.rig']
skinned = [o for o in bpy.data.objects if o.type == 'MESH' and not o.hide_render and any(m.type == 'ARMATURE' and m.object == rig for m in o.modifiers)]
parented = [o for o in bpy.data.objects if o.type == 'MESH' and not o.hide_render and o.parent == rig and o.parent_type == 'BONE'] + \
           [o for o in bpy.data.objects if o.type == 'MESH' and not o.hide_render and o.parent and o.parent.parent == rig and o.parent.parent_type == 'BONE'] + \
           [o for o in bpy.data.objects if o.type == 'MESH' and not o.hide_render and o.parent and o.parent.parent_type == 'BONE' and o.parent.parent == rig]
free = [o for o in bpy.data.objects if o.type == 'MESH' and not o.hide_render and o not in skinned and o not in parented]
print('[T] skin', len(skinned), 'hijas de hueso', len({o.name for o in parented}), 'sueltas sin skin', [o.name for o in free][:12])
def evalco(o):
    dg = bpy.context.evaluated_depsgraph_get(); eo = o.evaluated_get(dg); me = eo.to_mesh(); n = len(me.vertices); a = np.empty(n * 3, dtype=np.float32); me.vertices.foreach_get('co', a)
    a = a.reshape(n, 3); mw = np.array(eo.matrix_world); r = a @ mw[:3, :3].T + mw[:3, 3]
    ed = np.empty(len(me.edges) * 2, dtype=np.int32); me.edges.foreach_get('vertices', ed); eo.to_mesh_clear(); return r, ed.reshape(-1, 2)
def setpose(name):
    if name == 'REST': P.neutral(rig); rig.data.pose_position = 'REST'; bpy.context.view_layer.update()
    else: P.apply(rig, name)
setpose('REST')
rest = {o.name: evalco(o) for o in skinned}
restpar = {o.name: o.matrix_world.translation.copy() for o in set(parented)}
# hueso dominante por vertice (mallas originales)
bones = {b.name for b in rig.data.bones}
dom = {}
for o in skinned:
    names = {g.index: g.name for g in o.vertex_groups}; n = len(o.data.vertices); d = np.full(n, '', dtype=object); w = np.zeros(n)
    for v in o.data.vertices:
        for g in v.groups:
            if names[g.group] in bones and g.weight > w[v.index]: w[v.index] = g.weight; d[v.index] = names[g.group]
    dom[o.name] = (d, w)
for pn in P.POSES:
    setpose(pn); T = {}
    for b in rig.data.bones:
        pb = rig.pose.bones[b.name]; T[b.name] = np.array(rig.matrix_world @ pb.matrix @ b.matrix_local.inverted() @ rig.matrix_world.inverted())
    print('[T] ==== pose', pn)
    rows = []
    for o in skinned:
        r0, ed = rest[o.name]; r1, ed1 = evalco(o)
        if len(r0) != len(r1): print('[T] salto (n verts cambia)', o.name); continue
        l0 = np.linalg.norm(r0[ed[:, 0]] - r0[ed[:, 1]], axis=1); l1 = np.linalg.norm(r1[ed[:, 0]] - r1[ed[:, 1]], axis=1); ok = l0 > 1e-5; ratio = l1[ok] / l0[ok]
        d, w = dom[o.name]; res = np.zeros(len(r0)); mov = np.zeros(len(r0)); sel = w > .9
        for bn in set(d[sel]):
            idx = np.where(sel & (d == bn))[0]; M = T[bn]; rig_pos = r0[idx] @ M[:3, :3].T + M[:3, 3]; res[idx] = np.linalg.norm(rig_pos - r1[idx], axis=1) * 1000; mov[idx] = np.linalg.norm(rig_pos - r0[idx], axis=1) * 1000
        lag = np.where(mov > 3)[0]; lagp = np.percentile(res[lag], 95) if len(lag) else 0
        rows.append((o.name, float(ratio.max()) if len(ratio) else 1, float(ratio.min()) if len(ratio) else 1, float(np.percentile(ratio, 99.9)) if len(ratio) else 1, float(res[lag].max()) if len(lag) else 0, float(lagp), len(lag)))
    print('[T] peor estiramiento (max arista x) :', [(r[0], round(r[1], 2)) for r in sorted(rows, key=lambda r: -r[1])[:6]])
    print('[T] peor compresion (min arista x)   :', [(r[0], round(r[2], 2)) for r in sorted(rows, key=lambda r: r[2])[:4]])
    print('[T] rezago rigido mm (max / p95), solo >0.9 de un hueso y que se mueve >3 mm:', [(r[0], round(r[4], 2), round(r[5], 2), r[6]) for r in sorted(rows, key=lambda r: -r[4])[:6]])
    mv = sorted(((o.name, (o.matrix_world.translation - restpar[o.name]).length * 1000) for o in set(parented)), key=lambda t: -t[1])
    print('[T] hijas de hueso: desplazamiento mm', [(n, round(v, 1)) for n, v in mv[:6]], '| minimo', [(n, round(v, 1)) for n, v in mv[-3:]])
    print('[T] sueltas sin skin (deben quedarse): desplazamiento 0 por definicion; piezas:', len(free))
