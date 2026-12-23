# T-630.6c13 b13a: quita c11_strap_up y c11_hook_lo y construye el bastidor de espalda:
#   c13_pad (cuero, 3 paneles que siguen la espalda, cortados en las bandas de las correas del deposito)
#   c13_frame (acero: 2 largueros cuadrados que pasan por encima de las correas + 3 travesanos)
# blender -b --python b13a_frame.py -- <entrada.blend> <salida.blend>     Reentrante: aborta si ya existe c13_frame.
import sys, math, os
sys.path.insert(0, "./art/source/3d/characters/_scripts/T-630.6c10")
from c10lib import *
import bmesh
a = sys.argv[sys.argv.index('--') + 1:]; SRC, OUT = a[0], a[1]
RX = float(os.environ.get('C13_RX', '5.0')); PADX = float(os.environ.get('C13_PADX', '6.2')); PT = float(os.environ.get('C13_PT', '0.6'))
bpy.ops.wm.open_mainfile(filepath=SRC)
assert 'c13_frame' not in bpy.data.objects, 'ya construido'
rig = ob('TinyHuman_body.rig'); BONES = {b.name for b in rig.data.bones if b.use_deform}
rig.data.pose_position = 'POSE'; bpy.context.view_layer.update()
MB = {b.name: rig.matrix_world @ rig.pose.bones[b.name].matrix @ b.matrix_local.inverted() @ rig.matrix_world.inverted() for b in rig.data.bones if b.use_deform}
def unskin(o, W):
    cache = {}
    for i, v in enumerate(o.data.vertices):
        w = W[i] if isinstance(W, list) else W; key = tuple(sorted(w.items()))
        if key not in cache:
            M = Matrix(((0, 0, 0, 0),) * 4)
            for k, x in w.items(): M = M + MB[k] * x
            cache[key] = M.inverted()
        v.co = cache[key] @ v.co
def setw(o, W):
    for i in range(len(o.data.vertices)):
        w = W[i] if isinstance(W, list) else W
        for k, x in w.items():
            if x > 1e-4: (o.vertex_groups.get(k) or o.vertex_groups.new(name=k)).add([i], x, 'REPLACE')
def wof(o, i=0): return {o.vertex_groups[g.group].name: g.weight for g in o.data.vertices[i].groups if o.vertex_groups[g.group].name in BONES}
def tris(o):
    oe = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = oe.to_mesh(); me.calc_loop_triangles(); t = len(me.loop_triangles); oe.to_mesh_clear(); return t
MT = lambda n: bpy.data.materials[n]; COLL = bpy.data.collections['equipo_carburo']
GW = wof(ob('c7_gasogeno')); s_ = sum(GW.values()); GW = {k: x / s_ for k, x in GW.items()}
def addobj(name, bm, mt, W):
    bm.normal_update(); me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for v in me.vertices: v.co = v.co * MM
    me.materials.append(mt)
    for p in me.polygons: p.use_smooth = False
    o = bpy.data.objects.new(name, me); COLL.objects.link(o); unskin(o, W); setw(o, W); m = o.modifiers.new('Armature', 'ARMATURE'); m.object = rig; return o
# ---------- 0) quitar los soportes de c11 ----------
for n in ('c11_strap_up', 'c11_hook_lo'):
    o = ob(n); me = o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(me)
bpy.context.view_layer.update()
meshes = [o for o in bpy.data.objects if ismesh(o)]
BKT = tree_of([o for o in meshes if o.name.startswith(('v4_coraza', 'v4_cinturon', 'v4_diagonal', 'v4_rodete', 'v4_yugo', 'v4_hombrera', 'TinyHuman_body', 'v4_mangas', 'v4_ataduras', 'v4_parche', 'v4_grapas', 'v4_correa'))])[0]
STT = tree_of([ob('c7_gasogeno_correas')])[0]
def top(T, x, z):
    h = T.ray_cast(Vector((x, 40, z)), Vector((0, -1, 0)), 80); return h[0].y if h[0] is not None else None
# bandas de las correas del deposito (z) en la espalda
P, _ = evm(ob('c7_gasogeno_correas')); zs = [p.z for p in P if abs(p.x) < 9]
BLO = (min(z for z in zs if z < 64), max(z for z in zs if z < 64)); BHI = (min(z for z in zs if z > 64), max(z for z in zs if z > 64))
print('[B] bandas de correas z', [round(v, 2) for v in BLO], [round(v, 2) for v in BHI])
Z0, Z1 = float(os.environ.get('C13_Z', '49.0,81.0').split(',')[0]), float(os.environ.get('C13_Z', '49.0,81.0').split(',')[1]); BM = 0.5
PANELS = [(Z0, BLO[0] - BM), (BLO[1] + BM, BHI[0] - BM), (BHI[1] + BM, Z1)]
# ---------- 1) respaldo de cuero: 3 paneles ----------
bm = bmesh.new(); XS = [-PADX + i * 2 * PADX / 4 for i in range(5)]
for (za, zb) in PANELS:
    nz = max(1, int(round((zb - za) / 4.5))); ZS = [za + i * (zb - za) / nz for i in range(nz + 1)]
    inner = [[max(top(BKT, x + dx, z + dz) for dx in (-1.6, -0.8, 0, 0.8, 1.6) for dz in (-1.5, 0, 1.5)) + 0.05 for z in ZS] for x in XS]
    O = [[bm.verts.new((XS[i], inner[i][j] + PT, ZS[j])) for j in range(len(ZS))] for i in range(len(XS))]
    I = [[bm.verts.new((XS[i], inner[i][j], ZS[j])) for j in range(len(ZS))] for i in range(len(XS))]
    for i in range(len(XS) - 1):
        for j in range(len(ZS) - 1):
            bm.faces.new((O[i][j], O[i + 1][j], O[i + 1][j + 1], O[i][j + 1])); bm.faces.new((I[i][j], I[i][j + 1], I[i + 1][j + 1], I[i + 1][j]))
    for i in range(len(XS) - 1):
        bm.faces.new((O[i][0], I[i][0], I[i + 1][0], O[i + 1][0])); bm.faces.new((O[i][-1], O[i + 1][-1], I[i + 1][-1], I[i][-1]))
    for j in range(len(ZS) - 1):
        bm.faces.new((O[0][j], O[0][j + 1], I[0][j + 1], I[0][j])); bm.faces.new((O[-1][j], I[-1][j], I[-1][j + 1], O[-1][j + 1]))
bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
pad = addobj('c13_pad', bm, MT('c2_cuero'), GW); bpy.context.view_layer.update()
PDT = tree_of([pad])[0]
def S(x, z, hw=0.5, win=1.0):
    best = -99
    for dx in (-hw, 0, hw):
        for k in range(-2, 3):
            zz = z + win * k / 2
            for T in (BKT, STT, PDT):
                y = top(T, x + dx, zz)
                if y is not None: best = max(best, y + (0.04 if T is not BKT else 0.06))
    return best
# ---------- 2) largueros y travesanos de acero ----------
bm = bmesh.new()
def sweep(path, hx, hn):    # path: lista de Vector (centro); seccion rectangular hx (en x) por hn (en la normal yz)
    rings = []
    for i, p in enumerate(path):
        d = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]); d = Vector((0, d.y, d.z)).normalized() if d.length > 1e-6 else Vector((0, 0, 1)) if True else d
        n = Vector((0, d.z, -d.y)) if abs(d.z) >= abs(d.y) else Vector((0, d.z, -d.y)); n.normalize()
        rings.append([bm.verts.new(p + Vector((sx * hx, 0, 0)) + n * (sn * hn)) for sx, sn in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    for r in range(len(rings) - 1):
        for k in range(4): bm.faces.new((rings[r][k], rings[r][(k + 1) % 4], rings[r + 1][(k + 1) % 4], rings[r + 1][k]))
    bm.faces.new(rings[0][::-1]); bm.faces.new(rings[-1])
MIDZ, TOPZ, LOWZ = float(os.environ.get('C13_BARS', '49.8,64.3,79.3').split(',')[0]), float(os.environ.get('C13_BARS', '49.8,64.3,79.3').split(',')[1]), float(os.environ.get('C13_BARS', '49.8,64.3,79.3').split(',')[2])
RZ = sorted(set([Z0, BLO[0] - 1.8, BLO[0] - 0.4, BLO[1] + 0.4, BLO[1] + 1.8, TOPZ, BHI[0] - 1.8, BHI[0] - 0.4, BHI[1] + 0.4, BHI[1] + 1.8, Z1]))
HR = 0.5
for sx in (-RX, RX):
    path = [Vector((sx, S(sx, z, hw=HR, win=1.4) + HR + 0.02, z)) for z in RZ]
    sweep(path, HR, HR)
for zc in (MIDZ, TOPZ, LOWZ):
    path = [Vector((x, S(x, zc, hw=0.0, win=0.6) + 0.35 + 0.02, zc)) for x in (-RX - 0.5, -2.5, 0.0, 2.5, RX + 0.5)]
    # travesano acostado: seccion alta en z
    for i, p in enumerate(path): pass
    rings = [[bm.verts.new(p + Vector((0, sy * 0.35, sz * 0.5))) for sy, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for p in path]
    for r in range(len(rings) - 1):
        for k in range(4): bm.faces.new((rings[r][k], rings[r][(k + 1) % 4], rings[r + 1][(k + 1) % 4], rings[r + 1][k]))
    bm.faces.new(rings[0][::-1]); bm.faces.new(rings[-1])
bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
fr = addobj('c13_frame', bm, MT('c2_acero'), GW); bpy.context.view_layer.update()
tot = 0
for o in bpy.data.objects:
    if ismesh(o) and o.name not in ('hair_cards', 'beard_strands', 'brow_strands', 'hair_cards_full'): tot += tris(o)
print('[T] total sin pelo', tot, 'pad', tris(pad), 'frame', tris(fr))
for o in (pad, fr):
    P, _ = evm(o); print('[B]', o.name, 'x %.1f..%.1f y %.1f..%.1f z %.1f..%.1f' % (min(p.x for p in P), max(p.x for p in P), min(p.y for p in P), max(p.y for p in P), min(p.z for p in P), max(p.z for p in P)))
for o in bpy.data.objects:
    if o.type == 'MESH': o.data.update()
bpy.ops.wm.save_as_mainfile(filepath=OUT); print('[B] guardado', OUT)
