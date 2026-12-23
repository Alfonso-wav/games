# T-630.6c13 b13b: bastidor corregido (largueros a x=+-3.8, respaldo sin cara interior, desde z 52.6, holgura 0.25),
# barrena recolocada con la espiral inclinada hacia la espalda (psi -20) y tubo de gas doblado hasta 0 cruces.
# blender -b --python b13b_run.py -- <entrada.blend> <salida.blend>     (reentrante: b13a aborta si ya existe c13_frame)
import sys, os
D = "./art/source/3d/characters/_scripts/T-630.6c13/"
src = open(D + "b13a_frame.py", encoding="utf-8").read()
R = [("'C13_RX', '5.0'", "'C13_RX', '3.8'"), ("'C13_PADX', '6.2'", "'C13_PADX', '4.6'"),
     ("'49.0,81.0'", "'52.6,81.0'"), ("+ 0.05 for z in ZS", "+ 0.25 for z in ZS"), ("for dz in (-1.5, 0, 1.5)", "for dz in (-2.2, -1.1, 0, 1.1, 2.2)"),
     ("; bm.faces.new((I[i][j], I[i][j + 1], I[i + 1][j + 1], I[i + 1][j]))", ""),
     ("for sx in (-RX, RX):", "for sx in (-4.6, RX):"),
     ("bpy.ops.wm.save_as_mainfile(filepath=OUT); print('[B] guardado', OUT)", "pass")]
for a_, b_ in R:
    assert a_ in src, a_; src = src.replace(a_, b_)
exec(compile(src, "b13a_patched", "exec"), globals())
# ---------- barrena: psi -20, yax 22.0 ----------
ROLL, PSI, XC, YAX, ZC = [float(x) for x in os.environ.get('C13_PLACE', '180,-20,-8,22.0,69.08').split(',')]
R0 = Matrix(((1, 0, 0), (0, 0, 1), (0, -1, 0))); ps = math.radians(PSI); lean = Vector((-math.cos(ps), math.sin(ps), 0))
ax_ = Vector((0, 0, 1)).cross(lean).normalized(); Rt = Matrix.Rotation(math.radians(15), 3, ax_); RR = Rt @ R0 @ Matrix.Rotation(math.radians(ROLL), 3, 'Y')
M = RR.to_4x4(); M.translation = Vector((XC, YAX, ZC)) * MM - RR @ Vector((0, -24 * MM, 0))
sock = ob('barrena_socket'); sock.matrix_world = M; bpy.context.view_layer.update()
# ---------- respaldo: ventana donde apoya el brazo de la manivela plegada (caras a < 0.5 mm del brazo o cruzadas) ----------
arm = ob('carburo_drill_crank_arm2'); PA, TA = evm(arm); AT = BVHTree.FromPolygons(PA, TA)
oe = pad.evaluated_get(bpy.context.evaluated_depsgraph_get()); mpe = oe.to_mesh(); PV = [v.co / MM * 1.0 for v in mpe.vertices]; PV = [oe.matrix_world @ v.co / MM for v in mpe.vertices]
dead = []
for pl in mpe.polygons:
    vs = [PV[k] for k in pl.vertices]; cut = any(AT.find_nearest(v)[3] is not None and AT.find_nearest(v)[3] < 0.5 for v in vs)
    if not cut:
        for a_, b_ in zip(vs, vs[1:] + vs[:1]):
            d = b_ - a_; L = d.length
            if L > 1e-6 and AT.ray_cast(a_ + d / L * 1e-4, d / L, L - 2e-4)[0] is not None: cut = True
    if cut: dead.append(pl.index)
oe.to_mesh_clear(); print('[P] caras del respaldo quitadas junto al brazo', len(dead))
bmp = bmesh.new(); bmp.from_mesh(pad.data); bmp.faces.ensure_lookup_table(); bmesh.ops.delete(bmp, geom=[bmp.faces[i] for i in dead], context='FACES'); bmp.to_mesh(pad.data); bmp.free(); pad.data.update()
# ---------- tubo de gas: abombar en z 80..96 hasta 0 cruces con casco, cuerpo y ropa ----------
tubo = ob('c7_gasogeno_tubo'); P0 = evm(tubo)[0]; Wt = [wof(tubo, i) for i in range(len(tubo.data.vertices))]
NOT = ('c7_gasogeno_tubo', 'hair_cards_full', 'hair_cards', 'beard_strands', 'brow_strands')
OT = [o for o in bpy.data.objects if ismesh(o) and o.name not in NOT and not o.name.startswith(('c7_gasogeno', 'carburo_', 'c13_'))]
TOT = tree_of(OT)[0]
EO = []
for o in OT:
    oe = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = oe.to_mesh(); Pm = [oe.matrix_world @ v.co / MM for v in me.vertices]; EO += [(Pm[e.vertices[0]], Pm[e.vertices[1]]) for e in me.edges]; oe.to_mesh_clear()
def bump(z): return math.sin(math.pi * (z - 80) / 16) ** 2 if 80 < z < 96 else 0.0
def setpos(dx, dy):
    for i, v in enumerate(tubo.data.vertices):
        p = P0[i]; w = bump(p.z); v.co = Vector((p.x + dx * w, p.y + dy * w, p.z)) * MM
    unskin(tubo, Wt); bpy.context.view_layer.update()
def cross():
    P, Tr = evm(tubo); dg = bpy.context.evaluated_depsgraph_get(); oe = tubo.evaluated_get(dg); me = oe.to_mesh(); E = [(e.vertices[0], e.vertices[1]) for e in me.edges]; oe.to_mesh_clear()
    n = 0
    for i, j in E:
        d = P[j] - P[i]; L = d.length
        if L < 1e-6: continue
        if TOT.ray_cast(P[i] + d / L * 1e-4, d / L, L - 2e-4)[0] is not None: n += 1
    tt = BVHTree.FromPolygons(P, Tr)
    for p, q in EO:
        if not (min(x.x for x in P) - 1 < p.x < max(x.x for x in P) + 1 and min(x.z for x in P) - 1 < p.z < max(x.z for x in P) + 1): continue
        d = q - p; L = d.length
        if L < 1e-6: continue
        if tt.ray_cast(p + d / L * 1e-4, d / L, L - 2e-4)[0] is not None: n += 1
    return n
setpos(0, 0); base = cross(); print('[T] tubo cruces base', base)
best = (base, 0, 0)
cands = sorted([(abs(dx) + abs(dy), dx, dy) for dx in (-3, -2, -1, -0.5, 0, 0.5, 1, 2, 3) for dy in (-1, -0.5, 0, 0.5, 1, 2, 3, 4)])
for _, dx, dy in cands:
    if base == 0: break
    setpos(dx, dy); n = cross()
    if n < best[0]: best = (n, dx, dy)
    if n == 0: break
setpos(best[1], best[2]); print('[T] tubo elegido dx %.1f dy %.1f cruces %d' % (best[1], best[2], cross()))
tot = 0
for o in bpy.data.objects:
    if ismesh(o) and o.name not in ('hair_cards', 'beard_strands', 'brow_strands', 'hair_cards_full'): tot += tris(o)
print('[T] total sin pelo', tot)
for o in bpy.data.objects:
    if o.type == 'MESH': o.data.update()
bpy.ops.wm.save_as_mainfile(filepath=OUT); print('[B] guardado', OUT)
