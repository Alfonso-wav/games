import numpy as np
A = np.load('C:/Users/usuario/humano_lab/t5f/cl3.npz', allow_pickle=True); B = np.load('C:/Users/usuario/humano_lab/t5f/h2.npz', allow_pickle=True)
dco = np.linalg.norm(A['co'] - B['co'], axis=1) * 1000
print("body verts", len(dco), "max diff mm", dco.max().round(4), "n>0.01mm", (dco > 0.01).sum(), "n>0.1mm", (dco > 0.1).sum())
# donde estan las diferencias
idx = np.where(dco > 0.01)[0]
if len(idx): print("z range mm of diff verts", (B['co'][idx, 2].min() * 1000).round(1), (B['co'][idx, 2].max() * 1000).round(1), "x", (B['co'][idx, 0].min() * 1000).round(1), (B['co'][idx, 0].max() * 1000).round(1))
print("topologia igual", np.array_equal(A['polys'], B['polys']), "vgnames igual", np.array_equal(A['vgnames'], B['vgnames']))
print("pesos max diff", np.abs(A['vg'] - B['vg']).max())
for an in ('relaxed_pose', 'relaxed_pose_outfit'):
    print(an, "pose max diff", np.abs(A['pose_' + an] - B['pose_' + an]).max(), "fcurves igual", [tuple(x) for x in A['fc_' + an]] == [tuple(x) for x in B['fc_' + an]], "rango", A['range_' + an], B['range_' + an])
