# T-630.5b: mide cara en REST: perfil sagital, nariz (largo, desviacion), orejas (L/R), cresta, barbilla. Uso: -- <blend>
import bpy, sys, numpy as np, math
a = sys.argv[sys.argv.index("--") + 1:]
bpy.ops.wm.open_mainfile(filepath=a[0])
rig = bpy.data.objects['TinyHuman_body.rig']; rig.data.pose_position = 'REST'; bpy.context.view_layer.update()
body = bpy.data.objects['TinyHuman_body']; me = body.data
V = np.array([v.co[:] for v in me.vertices]) * 1e3
def vg(name):
    w = np.zeros(len(V)); gi = body.vertex_groups[name].index
    for v in me.vertices:
        for g in v.groups:
            if g.group == gi: w[v.index] = g.weight
    return w
ears = vg("ears"); nose = np.zeros(len(V))
head = V[:, 2] > 84
print("crown z", V[head, 2].max().round(2), "alto cuerpo", V[:, 2].max().round(2), "min", V[:, 2].min().round(2))
# perfil sagital: y minimo (cara) en |x|<0.35
for z in np.arange(84.0, 99.01, 0.5):
    m = (np.abs(V[:, 0]) < 0.4) & (np.abs(V[:, 2] - z) < 0.25) & (V[:, 1] < 0)
    if m.any():
        i = np.argmin(V[m, 1]); print("z %.1f ymin %.2f (x %.2f) nose_w %.2f" % (z, V[m, 1][i], V[m, 0][i], nose[m][i]))

for side, sg in (("R(-X)", -1), ("L(+X)", 1)):
    m = (ears > 0.3) & (V[:, 0] * sg > 0)
    e = V[m]; print("OREJA", side, "n", m.sum(), "alto z", (e[:, 2].max() - e[:, 2].min()).round(2), "ancho y", (e[:, 1].max() - e[:, 1].min()).round(2), "saliente x", (np.abs(e[:, 0]).max() - np.abs(e[:, 0]).min()).round(2), "z", e[:, 2].min().round(2), e[:, 2].max().round(2), "x max", np.abs(e[:, 0]).max().round(2))
# cabeza sin pelo: ancho y fondo
h = V[(V[:, 2] > 86) & (V[:, 2] < 97)]; print("ancho cabeza (x)", (h[:, 0].max() - h[:, 0].min()).round(2), "(sin orejas aprox) fondo y", (h[:, 1].max() - h[:, 1].min()).round(2))
