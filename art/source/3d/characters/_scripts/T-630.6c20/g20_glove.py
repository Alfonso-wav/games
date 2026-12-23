# T-630.6c20 g20: guante de cuero (c17_guantes, mat 0): suaviza espinas y grietas en la union dedo-palma y redondea las puntas con Taubin
# (lambda/mu) en reposo. Solo mueve vertices; no toca pesos, caras, parches (mat 1/2) ni los vertices de borde abierto (puno).
# Medida antes y despues: distancia de cada vertice a la media de sus vecinos (espina) en mm. Reentrante (cada pasada suaviza mas, pero converge).
# blender -b --python g20_glove.py -- <v8.blend> [dry]
import sys, bpy, bmesh
from mathutils import Vector
a = sys.argv[sys.argv.index('--') + 1:]; SRC = a[0]; DRY = len(a) > 1 and a[1] == 'dry'
bpy.ops.wm.open_mainfile(filepath=SRC)
rig = bpy.data.objects['TinyHuman_body.rig']; gl = bpy.data.objects['c17_guantes']; me = gl.data
names = {g.index: g.name for g in gl.vertex_groups}
bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table(); bm.faces.ensure_lookup_table()
def dom(v):
    w = {}
    for g in me.vertices[v.index].groups: w[names[g.group]] = g.weight
    return max(w, key=w.get) if w else ''
leather = {v.index for f in bm.faces if f.material_index == 0 for v in f.verts}
bound = {v.index for v in bm.verts if any(len(e.link_faces) == 1 for e in v.link_edges)}
FING = ('thumb_', 'index_', 'middle_', 'ring_', 'pinky_')
D = {v.index: dom(v) for v in bm.verts}
# region: vertices de dedos (cualquier falange) y de palma/mano que tocan un dedo (hasta 2 aristas), mas las puntas
fin = {i for i in leather if D[i].startswith(FING)}
reg = set(fin)
fr = set(fin)
for _ in range(2):
    nx = set()
    for i in fr:
        for e in bm.verts[i].link_edges:
            o = e.other_vert(bm.verts[i]).index
            if o in leather and o not in reg: nx.add(o)
    reg |= nx; fr = nx
reg -= bound
tips = {i for i in fin if D[i].split('_')[1] == '03'}
print('[G] leather', len(leather), 'borde', len(bound), 'dedos', len(fin), 'region', len(reg), 'puntas', len(tips))
def spike(i):
    v = bm.verts[i]; nb = [e.other_vert(v).co for e in v.link_edges]
    return (v.co - sum(nb, Vector()) / len(nb)).length * 1000 if nb else 0
def stats(tag):
    s = sorted(spike(i) for i in reg); print('[G] espina mm %s p50 %.3f p90 %.3f p99 %.3f max %.3f' % (tag, s[len(s) // 2], s[len(s) * 9 // 10], s[len(s) * 99 // 100], s[-1]))
stats('antes')
def bbox(tag):
    xs = [bm.verts[i].co for i in fin]; print('[G] dedos bbox mm', tag, [round((max(c[k] for c in xs) - min(c[k] for c in xs)) * 1000, 2) for k in range(3)])
bbox('antes')
def smooth(idx, fac, iters):
    for _ in range(iters):
        new = {}
        for i in idx:
            v = bm.verts[i]; nb = [e.other_vert(v).co for e in v.link_edges]
            if nb: new[i] = v.co + (sum(nb, Vector()) / len(nb) - v.co) * fac
        for i, c in new.items(): bm.verts[i].co = c
# Taubin: lambda>0 luego mu<0 (conserva volumen); mas pasadas en puntas
for k in range(6):
    smooth(reg, .5, 1); smooth(reg, -.53, 1)
for k in range(5):
    smooth(tips, .5, 1); smooth(tips, -.53, 1)
stats('despues'); bbox('despues')
# segunda pasada (intento 2): puntas mas redondas y sombreado suave en el cuero del guante (antes plano -> facetas)
for k in range(6):
    smooth(tips, .5, 1); smooth(tips, -.53, 1)
for f in bm.faces: f.smooth = True
stats('final'); bbox('final')
if not DRY:
    bm.to_mesh(me); me.update(); bpy.ops.wm.save_mainfile(); print('[DONE] guardado', SRC)
else:
    print('[DRY] sin guardar')
