# Tento v3.1c game mesh (T-037.A8j/A9) - 04 arm: Carla chose B (pala x~0.40, forearm 28 deg). Torso/legs/head of Tento_game stay as they were (same vertices, same UV).
# Arm topology is kept and warped along the new axis (old topology = good UV already), then reprojected on the new high mesh. blender -b --python this
import bpy, bmesh, math, shutil, os, time
import numpy as np
from mathutils import Vector, Matrix
t0 = time.time()
D = r'.\art\source\3d\characters'
OLD = D + r'\tento_v31_game.blend'; BAK = D + r'\tento_v31_game_pre_A8j.blend'; NEW_HI = D + r'\tento_v3_concept_v31c.blend'
if not os.path.exists(BAK): shutil.copy(OLD, BAK)
def geo(name):
    ns = {'Vector': Vector, 'Matrix': Matrix, 'math': math, '__builtins__': __builtins__}
    import numpy; ns['np'] = numpy
    exec(open(D + '/_scripts/' + name, encoding='utf-8').read(), ns); return ns
go = geo('tento_v31_B1_geo.py'); gn = geo('tento_v31c_geo.py')
bpy.ops.wm.open_mainfile(filepath=NEW_HI)
hi = bpy.data.objects['Tento_body']
for ob in list(bpy.data.objects):
    if ob is not hi: bpy.data.objects.remove(ob, do_unlink=True)
hi.name = 'Tento_high'; hi.data.name = 'Tento_high'
for m in list(hi.modifiers): hi.modifiers.remove(m)
with bpy.data.libraries.load(BAK, link=False) as (src, dst): dst.objects = ['Tento_game']
lo = dst.objects[0]; bpy.context.scene.collection.objects.link(lo)
ml = lo.data; nv = len(ml.vertices)
P0 = np.empty(nv * 3, np.float32); ml.vertices.foreach_get('co', P0); P0 = P0.reshape(-1, 3).astype(np.float64)
dep = bpy.context.evaluated_depsgraph_get()
def smooth(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def seg_dist(P, A, B):
    AB = B - A; L2 = AB.dot(AB); t = np.clip(((P - A) @ AB) / L2, 0, 1); C = A + t[:, None] * AB; return np.linalg.norm(P - C, axis=1), t
P1 = P0.copy(); W = np.zeros(nv)
for s in (1, -1):
    co, yo, zo = go['SPD'][s]; cn, yn, zn = gn['SPD'][s]
    co = Vector(co); cn = Vector(cn); yv = Vector(yo).normalized()
    Qo = [Vector(go['ARM_PTS'][s][0]), Vector(go['ARM_PTS'][s][1]), co - yv * 0.045, co, co + yv * 0.22]
    Qn = [Vector(gn['ARM_PTS'][s][0]), Vector(gn['ARM_PTS'][s][1]), cn - yv * 0.045, cn, cn + yv * 0.22]
    Dn = [np.array(b - a) for a, b in zip(Qo, Qn)]
    Qa = [np.array(q) for q in Qo]
    side = (P0[:, 0] * s > 0.12)
    best = np.full(nv, 9.0); disp = np.zeros((nv, 3)); fall = np.zeros(nv)
    cum = [0.0]
    for i in range(4): cum.append(cum[-1] + np.linalg.norm(Qa[i + 1] - Qa[i]))
    for i in range(4):
        d, t = seg_dist(P0, Qa[i], Qa[i + 1])
        u = cum[i] + t * (cum[i + 1] - cum[i]); dd = (1 - t)[:, None] * Dn[i] + t[:, None] * Dn[i + 1]
        if i == 0: dd = dd * 0 + 0   # shoulder segment inside the torso: no displacement
        # root ramp: from the old emergence point (u at Q1) outwards
        ramp = smooth(cum[1] - 0.05, cum[1] + 0.05, u)
        if i >= 1: dd = dd * ramp[:, None]
        sel = d < best
        best = np.where(sel, d, best); disp[sel] = dd[sel]
        rin = np.where(u < cum[3], 0.115, 0.15); rout = rin + 0.05
        fall = np.where(sel, 1 - smooth(rin, rout, d), fall)
    w = fall * side * (np.linalg.norm(disp, axis=1) > 1e-9)
    P1 += disp * w[:, None]; W = np.maximum(W, w)
print('WARP moved verts', int((W > 1e-3).sum()), 'of', nv, 'max disp %.3f' % np.abs(P1 - P0).max())
ml.vertices.foreach_set('co', P1.ravel()); ml.update()
vg = lo.vertex_groups.new(name='_arm_w')
for i in np.nonzero(W > 1e-3)[0]: vg.add([int(i)], float(W[i]), 'REPLACE')
sw = lo.modifiers.new('sw', 'SHRINKWRAP'); sw.target = hi; sw.wrap_method = 'NEAREST_SURFACEPOINT'; sw.wrap_mode = 'ON_SURFACE'; sw.vertex_group = '_arm_w'
bpy.context.view_layer.objects.active = lo; lo.select_set(True)
bpy.ops.object.modifier_apply(modifier='sw'); lo.vertex_groups.remove(lo.vertex_groups['_arm_w'])
P2 = np.empty(nv * 3, np.float32); lo.data.vertices.foreach_get('co', P2); P2 = P2.reshape(-1, 3)
print('SHRINK moved verts max %.4f' % np.abs(P2 - P1).max(), 'non-arm verts changed (W<=1e-3): %.6f' % np.abs((P2 - P0)[W <= 1e-3]).max())
# quality: triangle area ratio new/old on the arm zone (texel density change, UV untouched)
def areas(P):
    ar = []
    for p in ml.polygons:
        v = [P[i] for i in p.vertices]; a = 0.0
        for k in range(1, len(v) - 1): a += 0.5 * np.linalg.norm(np.cross(v[k] - v[0], v[k + 1] - v[0]))
        ar.append(a)
    return np.array(ar)
Ao = areas(P0); An = areas(P2.astype(np.float64)); arm = np.array([W[list(p.vertices)].max() > 1e-3 for p in ml.polygons])
r = An[arm] / Ao[arm]; print('AREA ratio new/old arm faces n=%d median %.2f p5 %.2f p95 %.2f min %.2f max %.2f' % (arm.sum(), np.median(r), np.percentile(r, 5), np.percentile(r, 95), r.min(), r.max()))
a = ml.attributes.new('arm_zone', 'FLOAT', 'POINT'); a.data.foreach_set('value', W.astype(np.float32))
bpy.ops.object.shade_smooth(); hi.hide_set(True)
bpy.ops.wm.save_as_mainfile(filepath=OLD); print('done', round(time.time() - t0, 1))
