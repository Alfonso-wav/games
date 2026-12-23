# T-079i (Bruno): hand sawtooth fix. The light patch with saw-tooth edge came from the per-vertex masks (hand/palm/bare) rasterised
# over the quad grid (iso-line of a 0/1 vertex ramp = zigzag one quad wide). Fix: Laplacian-smooth those point attributes around the hands.
# Geometry, UV, weights, normals untouched. blender -b tento_v31_game_rig_c.blend --python this  (then saves the .blend)
import bpy, numpy as np, hashlib
ob = bpy.data.objects['Tento_game']; me = ob.data; n = len(me.vertices)
P = np.empty(n * 3, np.float32); me.vertices.foreach_get('co', P); P = P.reshape(-1, 3)
def sig():
    h = hashlib.md5(P.tobytes())
    for v in me.vertices: h.update(repr([(g.group, round(g.weight, 6)) for g in v.groups]).encode())
    uv = np.empty(len(me.loops) * 2, np.float32); me.uv_layers.active.data.foreach_get('uv', uv); h.update(uv.tobytes()); return h.hexdigest()
s0 = sig()
ed = np.empty(len(me.edges) * 2, np.int32); me.edges.foreach_get('vertices', ed); ed = ed.reshape(-1, 2)
deg = np.bincount(ed.ravel(), minlength=n).astype(np.float64)
def smooth(a, it, lam=0.6, region=None):
    a = a.copy()
    for _ in range(it):
        s = np.zeros(n); np.add.at(s, ed[:, 0], a[ed[:, 1]]); np.add.at(s, ed[:, 1], a[ed[:, 0]])
        b = a * (1 - lam) + lam * s / np.maximum(deg, 1)
        a = b if region is None else np.where(region, b, a)
    return a
def get(nm): a = np.zeros(n, np.float32); me.attributes[nm].data.foreach_get('value', a); return a.astype(np.float64)
hv = np.maximum(get('hand'), get('palm')) > 0.01
# region = verts within 0.12 m of any hand/palm-masked vertex
H = P[hv]; d = np.array([np.sqrt(((H - p) ** 2).sum(1)).min() for p in P]); reg = d < 0.12
print('hand masked verts', int(hv.sum()), 'region verts', int(reg.sum()))
for nm, it in (('hand', 10), ('palm', 10), ('bare', 8)):
    a = get(nm); b = smooth(a, it, 0.6, reg)
    print(nm, 'before mean %.3f max |d| %.3f' % (a[reg].mean(), np.abs(b - a).max()))
    me.attributes[nm].data.foreach_set('value', b.astype(np.float32))
me.update(); s1 = sig(); print('SIG same (positions, weights, uv):', s0 == s1)
# weights report: deform bones only
arm = [o for o in bpy.data.objects if o.type == 'ARMATURE'][0]; db = {b.name for b in arm.data.bones if b.use_deform}
gi = {g.index: g.name for g in ob.vertex_groups}
cnt = np.zeros(n, int); ws = np.zeros(n)
for v in me.vertices:
    for g in v.groups:
        if gi[g.group] in db and g.weight > 0: cnt[v.index] += 1; ws[v.index] += g.weight
print('deform groups', len(db), 'max influences', cnt.max(), 'verts >4', int((cnt > 4).sum()), 'wsum min/max %.4f %.4f' % (ws[cnt > 0].min(), ws.max()), 'verts w/o weight', int((cnt == 0).sum()))
bpy.ops.wm.save_mainfile()
print('SAVED')
