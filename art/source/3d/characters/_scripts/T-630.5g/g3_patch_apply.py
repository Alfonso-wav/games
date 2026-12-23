import re, sys
p = "./art/source/3d/characters/_scripts/T-630.5g/g3_straps_dump.py"; s = open(p, encoding="utf-8").read()
s = s.replace("th = p.max() - p.min(); back = p.min()", "th = (p.max() - p.min()) / M; back = p.min() / M; p = p / M")
s = s.replace("d = nr * ((p[kk] - back) * f - (p[kk] - back)); o.data.vertices[i*6 + kk].co += mwi @ Vector(d)", "d = nr * (((p[kk] - back) * f - (p[kk] - back)) * M); o.data.vertices[i*6 + kk].co += mwi @ Vector(d)")
# fix_pose con rotacion de piel por anillo (Kabsch rest->pose)
a = s.index("def fix_pose"); b = s.index("rig.data.pose_position = 'REST'; bpy.context.view_layer.update(); report(\"reposo tras aplanar\")")
new = '''def kabsch(A, B):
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
'''
s = s[:a] + new + s[b:]
s = s.replace("from scipy.spatial import cKDTree\n", "")
s = s.replace("kd = cKDTree(old['P'][sel].reshape(-1, 3)); ov = old['X'][sel].reshape(-1, 3); _, ix = kd.query(V); aux = ov[ix].astype(np.float32)",
 "oP = old['P'][sel].reshape(-1, 3); ov = old['X'][sel].reshape(-1, 3); ix = np.concatenate([np.argmin(((V[j:j+400, None, :] - oP[None, :, :])**2).sum(2), axis=1) for j in range(0, len(V), 400)]); aux = ov[ix].astype(np.float32)")
open(p, "w", encoding="utf-8").write(s)
