# T-630.6c20 a21: estructura de c17_guantes (lado izquierdo): islas por material, bordes abiertos, tamano de aristas, vertices de punta. Solo lectura.
import sys, bpy, bmesh
from mathutils import Vector
a = sys.argv[sys.argv.index('--') + 1:]; bpy.ops.wm.open_mainfile(filepath=a[0])
rig = bpy.data.objects['TinyHuman_body.rig']; gl = bpy.data.objects['c17_guantes']; me = gl.data
bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table(); bm.faces.ensure_lookup_table()
names = {g.index: g.name for g in gl.vertex_groups}
def dom(v):
    w = {}
    for g in me.vertices[v.index].groups: w[names[g.group]] = g.weight
    return max(w, key=w.get) if w else None
seen = set(); isl = []
for f in bm.faces:
    if f.index in seen: continue
    st = [f]; seen.add(f.index); cur = []
    while st:
        x = st.pop(); cur.append(x)
        for e in x.edges:
            for y in e.link_faces:
                if y.index not in seen and y.material_index == x.material_index: seen.add(y.index); st.append(y)
    isl.append(cur)
for k, cur in enumerate(isl):
    vs = {v for f in cur for v in f.verts}; c = sum((gl.matrix_world @ v.co for v in vs), Vector()) / len(vs)
    side = 'L' if c.x > 0 else 'R'; bnd = sum(1 for e in {e for f in cur for e in f.edges} if any(f.material_index != cur[0].material_index for f in e.link_faces) or len(e.link_faces) == 1)
    doms = {}
    for v in vs: doms[dom(v)] = doms.get(dom(v), 0) + 1
    print('[I] isla %d mat %d side %s caras %d verts %d borde %d dom %s' % (k, cur[0].material_index, side, len(cur), len(vs), bnd, sorted(doms.items(), key=lambda t: -t[1])[:3]))
print('[E] open edges', sum(1 for e in bm.edges if len(e.link_faces) == 1), 'loose verts', sum(1 for v in bm.verts if not v.link_edges), 'total faces', len(bm.faces))
Ls = sorted(e.calc_length() * 1000 for e in bm.edges); print('[E] long arista mm p10/50/90/max', round(Ls[len(Ls) // 10], 3), round(Ls[len(Ls) // 2], 3), round(Ls[len(Ls) * 9 // 10], 3), round(Ls[-1], 3))
# normales de punta: caras con angulo diedro > 50 grados
sharp = [e for e in bm.edges if len(e.link_faces) == 2 and e.calc_face_angle(0) > .87]
print('[E] aristas diedro >50 grados', len(sharp))
# dedos de la mano izquierda: vertices por grupo y radio
for f in ('thumb', 'index', 'middle', 'ring', 'pinky'):
    vs = [v for v in bm.verts if (dom(v) or '').startswith(f + '_') and dom(v).endswith('_l')]
    print('[F]', f, len(vs), 'grupos', sorted({dom(v) for v in vs}))
