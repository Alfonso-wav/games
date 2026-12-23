# T-630.5g paso 3: (1) aplana el extremo delantero de los tirantes contra el peto (solo mueve vertices), (2) corrige el hundimiento en pose,
# (3) reescala UV del atlas B (+0.72 %) para >= 25 px/mm, (4) guarda stage_g.blend y vuelca t6_tris.npz (mismo formato que 5d).  Blender -b.
import bpy, numpy as np, bmesh, json
from mathutils import Vector
from mathutils.bvhtree import BVHTree
M = 0.001; LAB = "C:/Users/usuario/humano_lab/t5g/"
bpy.ops.wm.open_mainfile(filepath="./art/source/3d/characters/tiny_human_v3d_clothes.blend")
sc = bpy.context.scene; rig = bpy.data.objects['TinyHuman_body.rig']; ad = rig.animation_data; body = bpy.data.objects['TinyHuman_body']
for a in bpy.data.actions: a.use_fake_user = True
def setact(nm): ad.action = bpy.data.actions[nm]; ad.action_slot = ad.action.slots[0]; sc.frame_set(1); bpy.context.view_layer.update()
def under():
    dg = bpy.context.evaluated_depsgraph_get(); bm = bmesh.new()
    for n in ('outfit_jersey', 'outfit_peto_front', 'outfit_peto_back'):
        o = bpy.data.objects[n]; eo = o.evaluated_get(dg); me = eo.to_mesh(); me.transform(eo.matrix_world); bm.from_mesh(me); eo.to_mesh_clear()
    b = BVHTree.FromBMesh(bm); bm.free(); return b
def rings(o):
    eo = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = eo.to_mesh(); mw = eo.matrix_world; P = np.array([(mw @ v.co)[:] for v in me.vertices]); eo.to_mesh_clear(); return P
def ring_normals(o, bvh, P):
    out = []
    for i in range(60):
        c = Vector(P[i*6:(i+1)*6].mean(0)); loc, nr, idx, d = bvh.find_nearest(c)
        if (c - loc).dot(nr) < 0: nr = -nr
        out.append(nr.copy())
    return out
def gaps(o, bvh):
    P = rings(o); g = []
    for i in range(60):
        best = 9
        for k in range(6):
            co = Vector(P[i*6+k]); loc, nr, idx, d = bvh.find_nearest(co); sd = (co - loc).dot(nr); sd = d if sd >= 0 else -d; best = min(best, sd)
        g.append(best / M)
    return np.array(g)
rig.data.pose_position = 'REST'; bpy.context.view_layer.update(); bvh = under()
for nm in ('outfit_strap_R', 'outfit_strap_L'):
    o = bpy.data.objects[nm]; P = rings(o); nrs = ring_normals(o, bvh, P); mwi = o.matrix_world.inverted().to_3x3()
    before = []; after = []
    for i in range(60):
        r = P[i*6:(i+1)*6]; nr = np.array(nrs[i][:]); p = (r - r.mean(0)) @ nr; th = (p.max() - p.min()) / M; back = p.min() / M; p = p / M
        tgt = 0.55 + 0.35 * np.clip((i - 2) / 4.0, 0, 1) if i < 3 else 0.9          # canto fino en la punta: 0,55 -> 0,9 mm
        tgt = 0.55 + 0.35 * np.clip(i / 5.0, 0, 1)
        k = np.clip((i - 11) / 6.0, 0, 1); k = k * k * (3 - 2 * k)                     # a partir del anillo 11 se mezcla con el original (hombro intacto)
        f = min(1.0, tgt / th) * (1 - k) + 1.0 * k; before.append(th)
        for kk in range(6):
            d = nr * (((p[kk] - back) * f - (p[kk] - back)) * M); o.data.vertices[i*6 + kk].co += mwi @ Vector(d)
        after.append(th * f)
    o.data.update(); print(nm, "grosor anillos 0..16 antes", np.round(before[:17], 2).tolist(), "despues", np.round(after[:17], 2).tolist())
bpy.context.view_layer.update()
# holgura en reposo y en acciones; correccion iterativa de hundimientos en pose (compresion de aristas, L-468)
def report(label):
    out = {}
    for nm in ('outfit_strap_R', 'outfit_strap_L'): g = gaps(bpy.data.objects[nm], under()); out[nm] = (round(g.max(), 2), round(g.min(), 2), int((g < 0).sum()), int((g > 0.6).sum()))
    print("TIRANTES", label, out)
def kabsch(A, B):
    A = A - A.mean(0); B = B - B.mean(0); U, S, Vt = np.linalg.svd(A.T @ B); d = np.sign(np.linalg.det(Vt.T @ U.T)); D = np.diag([1, 1, d]); return Vt.T @ D @ U.T
def fix_pose(minimum=0.08):
    rig.data.pose_position = 'REST'; bpy.context.view_layer.update(); res = {nm: rings(bpy.data.objects[nm]) for nm in ('outfit_strap_R', 'outfit_strap_L')}; disp = {nm: np.zeros((60, 3)) for nm in res}; worstv = 0.0
    rig.data.pose_position = 'POSE'
    for an in ('relaxed_pose', 'relaxed_pose_outfit'):
        setact(an); b = under()
        for nm in res:
            o = bpy.data.objects[nm]; Pp = rings(o); Pr = res[nm]
            for i in range(60):
                best = None
                for kk in range(6):
                    co = Vector(Pp[i*6+kk]); loc, nr, idx, d = b.find_nearest(co); sd = (co - loc).dot(nr); sd = d if sd >= 0 else -d
                    if best is None or sd < best[0]: best = (sd, nr.copy())
                need = minimum - best[0] / M
                if need > 0:
                    worstv = max(worstv, need); Rm = kabsch(Pr[i*6:(i+1)*6], Pp[i*6:(i+1)*6])   # R: rest->pose
                    v = Rm.T @ np.array((best[1] * need * M)[:])                                 # vector en espacio de reposo (mundo)
                    if np.linalg.norm(v) > np.linalg.norm(disp[nm][i]): disp[nm][i] = v
    for nm in res:
        d = disp[nm]; w = np.linalg.norm(d, axis=1)
        for _ in range(2):
            for c in range(3): d[:, c] = np.concatenate(([d[0, c]], np.maximum(d[1:-1, c] * (w[1:-1] > 0), 0) if False else (d[:-2, c] + 2 * d[1:-1, c] + d[2:, c]) / 4, [d[-1, c]]))
            w = np.linalg.norm(d, axis=1)
        o = bpy.data.objects[nm]; mwi = o.matrix_world.inverted().to_3x3(); n_ = 0
        for i in range(60):
            if w[i] < 1e-6: continue
            n_ += 1
            for kk in range(6): o.data.vertices[i*6 + kk].co += mwi @ Vector(d[i])
        o.data.update(); print("  fix_pose", nm, "anillos movidos", n_, "max mm", round(float(w.max() / M), 3))
    return worstv
rig.data.pose_position = 'REST'; bpy.context.view_layer.update(); report("reposo tras aplanar")
for it in range(4):
    m = fix_pose(); print("iter", it, "max falta", round(m, 3))
    if m < 0.01: break
rig.data.pose_position = 'REST'; bpy.context.view_layer.update(); report("reposo final")
rig.data.pose_position = 'POSE'
for an in ('relaxed_pose', 'relaxed_pose_outfit'): setact(an); report(an)
rig.data.pose_position = 'REST'; bpy.context.view_layer.update()
# UV del atlas B: escala uniforme 1,0072 (u de [0.0012,0.9932] a [0.0005,0.9996])
SB = 1.0072
for o in bpy.data.objects:
    if o.type == 'MESH' and any(m and m.name == 'v3_clothes_b' for m in o.data.materials):
        uv = o.data.uv_layers[0].data
        for l in uv: u, v = l.uv; l.uv = (0.0005 + (u - 0.0012) * SB, 0.0005 + (v - 0.0012) * SB)
        a = np.array([l.uv[:] for l in uv]); print("UV B", o.name, a.min(0).round(4).tolist(), a.max(0).round(4).tolist())
bpy.ops.wm.save_as_mainfile(filepath=LAB + "stage_g.blend")
# volcado
outs = sorted([o for o in bpy.data.objects if o.type == 'MESH' and (o.name.startswith('outfit_') or o.name.startswith('equip_'))], key=lambda o: o.name); names = [o.name for o in outs]
old = np.load("C:/Users/usuario/humano_lab/t5d/t5_tris.npz", allow_pickle=True); print("viejo", {k: old[k].shape for k in old.files}, list(old['names']))
amat = {'v3_clothes_a': 0, 'v3_clothes_b': 1, 'v3_clothes_c': 3}
Ps, Us, Ns, Xs, Is, As = [], [], [], [], [], []
for oi, o in enumerate(outs):
    me = o.data; me.calc_loop_triangles(); mw = o.matrix_world; mn = mw.to_3x3().inverted().transposed()
    V = np.array([(mw @ v.co)[:] for v in me.vertices]) / M; uv = np.array([l.uv[:] for l in me.uv_layers[0].data])
    cn = np.array([c.vector[:] for c in me.corner_normals]) @ np.array(mn).T; cn /= np.maximum(np.linalg.norm(cn, axis=1, keepdims=True), 1e-9)
    if 'aux' in me.attributes: aux = np.array([d.vector[:] for d in me.attributes['aux'].data], np.float32); src = 'attr'
    else: aux = None; src = 'kd'
    if aux is None:
        sel = old['I'] == (list(old['names']).index(o.name) if o.name in list(old['names']) else -1)
        if sel.any(): oP = old['P'][sel].reshape(-1, 3); ov = old['X'][sel].reshape(-1, 3); ix = np.concatenate([np.argmin(((V[j:j+400, None, :] - oP[None, :, :])**2).sum(2), axis=1) for j in range(0, len(V), 400)]); aux = ov[ix].astype(np.float32)
        else: aux = np.zeros((len(V), 3), np.float32); src = 'cero'
    mat = o.data.materials[0].name if o.data.materials else 'equip'; at = amat.get(mat, 2)
    for t in me.loop_triangles:
        Ps.append(V[list(t.vertices)]); Us.append(uv[list(t.loops)]); Ns.append(cn[list(t.loops)]); Xs.append(aux[list(t.vertices)]); Is.append(oi); As.append(at)
    print("dump", o.name, "tris", len(me.loop_triangles), "aux", src, "mat", mat, "atlas", at)
np.savez(LAB + "t6_tris.npz", P=np.array(Ps, np.float32), U=np.array(Us, np.float32), N=np.array(Ns, np.float32), X=np.array(Xs, np.float32), I=np.array(Is, np.int32), A=np.array(As, np.int32), names=np.array(names))
print("dump total", len(Ps))
