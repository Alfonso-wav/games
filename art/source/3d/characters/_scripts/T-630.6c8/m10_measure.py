# T-630.6c8 m10: medicion sobre el .blend guardado y reabierto (solo lectura).
import sys, math
import bpy, bmesh
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
bpy.ops.wm.open_mainfile(filepath='./art/source/3d/characters/carburo_hand_drill.blend')
O = {o.name: o for o in bpy.data.objects if o.type == 'MESH'}
root = O['carburo_hand_drill']
bpy.context.view_layer.update()


def wverts(o): return [o.matrix_world @ v.co for v in o.data.vertices]


def bbox(vs): return (Vector((min(v.x for v in vs), min(v.y for v in vs), min(v.z for v in vs))), Vector((max(v.x for v in vs), max(v.y for v in vs), max(v.z for v in vs))))


tt = 0
for n, o in O.items():
    t = sum(len(p.vertices) - 2 for p in o.data.polygons); tt += t
    print('TRIS %-28s %5d' % (n, t))
print('TRIS TOTAL %d (tope 4500)' % tt)
allv = [v for o in O.values() for v in wverts(o)]
a, b = bbox(allv)
print('DIM total  x %.2f  y %.2f (largo)  z %.2f mm' % ((b.x - a.x) * 1000, (b.y - a.y) * 1000, (b.z - a.z) * 1000), ' punta y=%.2f culata y=%.2f' % (a.y * 1000, b.y * 1000))
# espiral: solo la espira (vertices fuera del eje, radio > 1.5 mm) para el diametro, y largo visible de punta a collar
sv = wverts(O['carburo_drill_spiral'])
rr = max(math.hypot(v.x, v.z) for v in sv) * 1000
ys = [v.y * 1000 for v in sv]
print('DIM espiral: diametro max %.2f mm; y de %.2f a %.2f' % (2 * rr, min(ys), max(ys)))
fl = [v for v in sv if v.y * 1000 < -26.3]
print('DIM espiral visible (punta a cara del collar -26.3): %.2f mm' % (( -26.3 - min(v.y for v in fl) * 1000)))
cv = wverts(O['carburo_drill_crown']); pv = wverts(O['carburo_drill_pinion'])
print('DIM corona diam %.2f mm (teorico 8)' % (2 * max(math.hypot(v.x - 0, v.y + 13e-3 * 1) for v in cv) * 1000 if False else 0), end='')
print('')
rc = max(math.hypot(v.x, v.y - (-0.013)) for v in cv) * 1000
print('DIM corona diametro exterior de dientes %.2f mm (brief 8)' % (2 * rc))
rp = max(math.hypot(v.x, v.z) for v in pv if v.y * 1000 > -18.4) * 1000
print('DIM pinon: diametro de dientes %.2f mm (brief 3; por cono cabeza)' % (2 * rp))
# tambor
dr = [v for v in allv if abs(v.x * 1000) < 7.1 and 3.3 < v.z * 1000 < 9.5 and abs(v.y * 1000 + 13) < 7.1 and (math.hypot(v.x, v.y + 0.013) * 1000 > 6)]
print('DIM tambor: radio max %.2f -> diam %.2f; alto %.2f mm' % (max(math.hypot(v.x, v.y + 0.013) for v in dr) * 1000, 2 * max(math.hypot(v.x, v.y + 0.013) for v in dr) * 1000, (max(v.z for v in dr) - min(v.z for v in dr)) * 1000))
cu = [v for v in allv if v.y * 1000 > -3.7 and math.hypot(v.x, v.z) * 1000 > 0]
cx = bbox(cu)
print('DIM culata: ancho %.2f mm  largo %.2f mm' % ((cx[1].x - cx[0].x) * 1000, (cx[1].y - cx[0].y) * 1000))
mv = wverts(O['carburo_drill_crank']) + wverts(O['carburo_drill_crank_arm2'])
mx = bbox(mv)
print('DIM manivela: radio desde eje %.2f mm (brief 9; brazo + codo)  x desde %.2f a %.2f' % ((max(abs(v.x) for v in mv)) * 1000, mx[0].x * 1000, mx[1].x * 1000))


# ---------- engranaje: 4 posiciones ----------
def tree_of(o, M=None):
    me = o.data; bmx = bmesh.new(); bmx.from_mesh(me)
    bmesh.ops.triangulate(bmx, faces=bmx.faces)
    mw = M if M is not None else o.matrix_world
    vs = [mw @ v.co for v in bmx.verts]; fs = [[v.index for v in f.verts] for f in bmx.faces]
    t = BVHTree.FromPolygons(vs, fs, epsilon=0.0); bmx.free(); return t, vs, fs


def rotm(o, axis_local, ang):
    R = Matrix.Rotation(ang, 4, axis_local); return o.matrix_world @ R


crown, pinion = O['carburo_drill_crown'], O['carburo_drill_pinion']
Nc, Np = 16, 6; period = 360.0 / Nc
res = {}
for sgn in (1, -1):
    rows = []
    for k in range(4):
        th = math.radians(k * period / 4.0)
        tc, vc, _ = tree_of(crown, rotm(crown, 'Z', th))
        tp, vp, _ = tree_of(pinion, rotm(pinion, 'Y', sgn * th * Nc / Np))
        ov = len(tc.overlap(tp))
        dmin = min((tc.find_nearest(v)[3] for v in vp if tc.find_nearest(v)[3] is not None), default=9)
        dmin2 = min((tp.find_nearest(v)[3] for v in vc if tp.find_nearest(v)[3] is not None), default=9)
        rows.append((k * period / 4.0, ov, min(dmin, dmin2) * 1000))
    res[sgn] = rows
for sgn, rows in res.items():
    print('ENGRANE signo %+d: ' % sgn + ' | '.join('corona %.2f grados: cruces %d, dist min vertice-malla %.3f mm' % r for r in rows))
# distancia de seccion: profundidad de penetracion por muestreo de vertices dentro del otro (rayos)
best = min(res, key=lambda s: sum(r[1] for r in res[s]))
print('ENGRANE signo elegido', best)
pen = []
for k in range(4):
    th = math.radians(k * period / 4.0)
    tc, vc, fc = tree_of(crown, rotm(crown, 'Z', th)); tp, vp, fp = tree_of(pinion, rotm(pinion, 'Y', best * th * Nc / Np))
    mxp = 0.0
    for tr, vs, other in ((tp, vc, tp), (tc, vp, tc)):
        for v in vs:
            # dentro si un rayo en 3 direcciones cruza un numero impar de caras
            votes = 0
            for d in (Vector((1, 0.01, 0.02)), Vector((0.01, 1, 0.03)), Vector((0.02, 0.01, 1))):
                n = 0; o = v.copy(); dd = d.normalized()
                for _ in range(40):
                    h = other.ray_cast(o + dd * 1e-7, dd)
                    if h[0] is None: break
                    n += 1; o = h[0]
                votes += n % 2
            if votes >= 2:
                nn = other.find_nearest(v)[3]; mxp = max(mxp, nn * 1000)
    pen.append(mxp)
print('ENGRANE penetracion max por posicion (mm, 0 = ningun vertice dentro):', [round(p, 3) for p in pen])

# ---------- pivotes: giro de 90 grados no mueve la pieza ----------
AX = {'carburo_drill_spiral': 'Y', 'carburo_drill_crown': 'Z', 'carburo_drill_pinion': 'Y', 'carburo_drill_crank': 'Z', 'carburo_drill_fiador': 'X', 'carburo_drill_crank_arm2': 'Z'}
for n, ax in AX.items():
    o = O[n]; vs0 = wverts(o); c0 = sum(vs0, Vector()) / len(vs0)
    a0, b0 = bbox(vs0); bc0 = (a0 + b0) / 2
    M2 = rotm(o, ax, math.pi / 2); vs1 = [M2 @ v.co for v in o.data.vertices]
    a1, b1 = bbox(vs1); bc1 = (a1 + b1) / 2
    ax_i = 'XYZ'.index(ax); pos = o.matrix_world.translation
    rad = Vector(bc0 - pos); rad[ax_i] = 0
    print('PIVOTE %-26s eje %s: centro bbox se mueve %.3f mm al girar 90 (distancia del centro al eje %.3f mm)' % (n, ax, (bc1 - bc0).length * 1000, rad.length * 1000))
