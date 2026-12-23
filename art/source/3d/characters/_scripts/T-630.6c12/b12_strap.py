# T-630.6c12 correa de cuero: de la presilla del asa lateral al antebrazo izquierdo (anillo + cinta), pesada 100% a lowerarm_l.
# blender -b --python b12_strap.py -- <entrada.blend> <salida.blend>
import sys, math
sys.path.insert(0, "./art/source/3d/characters/_scripts/T-630.6c12")
a = sys.argv[sys.argv.index('--') + 1:]
IN, OUT = a[0], a[1]
import bpy, bmesh
bpy.ops.wm.open_mainfile(filepath=IN)
bpy.context.scene.frame_set(1); bpy.context.view_layer.update()
from p12lib import *
from mathutils.bvhtree import BVHTree
S = Skel(); c = {}
Pl = S.pose('lowerarm_l', c); K = Pl @ S.R['lowerarm_l'].inverted(); Ki = K.inverted()
H = S.head('lowerarm_l', c); T = S.tail('lowerarm_l', c); ax = (T - H).normalized()
# presilla de la barrena (vertices locales x 8.3..8.9, y -10.6..-7.8)
dr = bpy.data.objects['carburo_hand_drill']; P, _ = evm(dr)
pts = [Vector(p) - OFF for p in P]
Mi = dr.matrix_world.inverted(); loc = [Mi @ ((p + OFF) * 0.001) for p in pts]
sel = [p for p, l in zip(pts, loc) if 8.3 <= l.x * 1000 <= 8.9 and -10.6 <= l.y * 1000 <= -7.8]
print('[T] verts presilla', len(sel))
tie = sum(sel, Vector()) / len(sel)
# radio de la manga a t=0.55
mang = [o for o in bpy.data.objects if o.name in ('v4_mangas', 'v4_ataduras_mangas', 'TinyHuman_body')]
V = []; Tr = []
for o in mang:
    Pm, Tm = evm(o); b = len(V); V += [p - OFF for p in Pm]; Tr += [(t[0] + b, t[1] + b, t[2] + b) for t in Tm]
BV = BVHTree.FromPolygons(V, Tr)
TP = 0.72; ctr = H.lerp(T, TP)
e1 = ax.cross(Vector((0, 0, 1))).normalized(); e2 = ax.cross(e1).normalized()
rs = []
for k in range(16):
    ang = 2 * math.pi * k / 16; d = e1 * math.cos(ang) + e2 * math.sin(ang)
    h = BV.ray_cast(ctr + d * 3.0, -d, 3.0)
    if h[0] is not None: rs.append(((ctr + d * 3.0) - h[0]).length)
rs.sort(); rad = 3.0 - rs[len(rs) // 2] if rs else 2.0; print('[T] radios', [round(3.0 - r, 2) for r in rs])
print('[T] radio manga (min) %.2f' % rad, 'ctr', [round(x, 2) for x in ctr])
R_ = rad + 0.12; WID = 1.4; TH = 0.34
bm = bmesh.new()
def ring_section(pos, wdir, ndir):
    return [bm.verts.new(Ki @ (pos + wdir * (WID / 2) * sx + ndir * (TH / 2) * sn)) for sx, sn in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
def bridge(A, B_, close=True):
    for i in range(4):
        j = (i + 1) % 4
        try: bm.faces.new((A[i], A[j], B_[j], B_[i]))
        except ValueError: pass
# anillo
N = 28; rows = []
for k in range(N):
    ang = 2 * math.pi * k / N; d = e1 * math.cos(ang) + e2 * math.sin(ang)
    rows.append(ring_section(ctr + d * (R_ + TH / 2), ax, d))
for k in range(N): bridge(rows[k], rows[(k + 1) % N])
# punto del anillo mas cercano a la presilla
dt = tie - ctr; dt = dt - ax * dt.dot(ax); dt.normalize()
att = ctr + dt * (R_ + TH / 2)
# cinta de la presilla al anillo: Bezier cuadratica con un poco de caida
mid = (tie + att) / 2 + Vector((0, 0, -0.5)); NS = 14; prev = None
dy = dr.matrix_world.to_3x3() @ Vector((0, 1, 0)); dy.normalize()
for k in range(NS + 1):
    t = k / NS; p = (1 - t) ** 2 * tie + 2 * (1 - t) * t * mid + t * t * att
    tg = (2 * (1 - t) * (mid - tie) + 2 * t * (att - mid)).normalized()
    w = (dy * (1 - t) + ax * t); w = (w - tg * w.dot(tg)).normalized(); n = tg.cross(w).normalized()
    cur = ring_section(p, w, n)
    if prev: bridge(prev, cur)
    prev = cur
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
me = bpy.data.meshes.new('c12_correa_asa'); bm.to_mesh(me); bm.free()
for v in me.vertices: v.co = v.co * 0.001
for p in me.polygons: p.use_smooth = True
o = bpy.data.objects.new('c12_correa_asa', me); bpy.context.scene.collection.objects.link(o)
ref = bpy.data.objects['v4_cinturon']; o.parent = None; o.matrix_world = rig.matrix_world.copy()
vgp = o.vertex_groups.new(name='lowerarm_l'); vgp.add(list(range(len(me.vertices))), 1.0, 'REPLACE')
md = o.modifiers.new('Armature', 'ARMATURE'); md.object = rig
if ref.data.materials: me.materials.append(ref.data.materials[0])
bpy.context.view_layer.update()
# comprobacion: los vertices evaluados deben caer en la presilla y en el anillo
dg = bpy.context.evaluated_depsgraph_get(); eo = o.evaluated_get(dg); em = eo.to_mesh()
Pe = [eo.matrix_world @ v.co for v in em.vertices]
print('[T] extremo cinta a presilla %.3f mm' % min((p * 1000 - OFF - tie).length for p in Pe), 'tris', len(me.polygons) * 2)
eo.to_mesh_clear()
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print('[D] guardado', OUT)
