# T-630.6c7 m10: mediciones sobre el .blend GUARDADO (reabierto). REST y POSE.
# blender -b --python m10_measure.py -- <carburo.blend>
import sys, math, colorsys
sys.path.insert(0, "./art/source/3d/characters/_scripts/T-630.6c1")
from rlib import *
import numpy as np
from mathutils.bvhtree import BVHTree
a = sys.argv[sys.argv.index('--') + 1:]; bpy.ops.wm.open_mainfile(filepath=a[0])
ob = lambda n: bpy.data.objects[n]; rig = ob('TinyHuman_body.rig')
def pose(p): rig.data.pose_position = p; bpy.context.view_layer.update()
def ismesh(o): return o.type == 'MESH' and not (o.users_collection and o.users_collection[0].name.startswith('_cabeza')) and not o.hide_render
def ev(o):
    oe = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = oe.to_mesh(); me.calc_loop_triangles()
    P = [oe.matrix_world @ v.co / MM for v in me.vertices]; T = [(t.vertices[0], t.vertices[1], t.vertices[2]) for t in me.loop_triangles]
    MI = [me.polygons[t.polygon_index].material_index for t in me.loop_triangles]; mats = [s.material for s in oe.material_slots]; oe.to_mesh_clear(); return P, T, MI, mats
def tree_of(names):
    V = []; Tr = []
    for n in names:
        P, T, _, _ = ev(ob(n)); b = len(V); V += P; Tr += [(x + b, y + b, z + b) for x, y, z in T]
    return BVHTree.FromPolygons(V, Tr), V
MESHES = [o for o in bpy.data.objects if ismesh(o)]
EQ = [o.name for o in MESHES if o.name.startswith('c7_')]
CL = lambda n: n.startswith(('v4_coraza', 'v4_rodete', 'v4_hombrera', 'v4_yugo', 'v4_cinturon', 'v4_diagonal', 'v4_parche', 'v4_grapas', 'v4_correa'))
GR = lambda n: ('casco+lampara' if n.startswith(('c7_casco', 'c7_lampara', 'c7_banda', 'c7_barbuquejo')) else 'gasogeno+tubo' if n.startswith('c7_gasogeno') else 'cartuchos' if n.startswith('c7_cartuchos') else None)
for pz in ('REST', 'POSE'):
    pose(pz); print('=== %s ===' % pz)
    g = {}; tot = 0; hair = 0; blk = {'cuerpo': 0}
    for o in MESHES:
        P, T, _, _ = ev(o); t = len(T)
        if o.name in ('hair_cards', 'beard_strands', 'brow_strands'): hair += t; continue
        tot += t; k = GR(o.name)
        if k: g[k] = g.get(k, 0) + t
    geo = sum(len(ev(o)[1]) for o in MESHES if o.name.startswith(('v4_geofono', 'v4_cartucho', 'equip_geo')))
    print('[N] triangulos sin pelo', tot, '| casco+lampara(+banda,barbuquejo)', g.get('casco+lampara'), '| gasogeno+tubo', g.get('gasogeno+tubo'), '| cartuchos', g.get('cartuchos'), '| pelo', hair)
    allz = [p.z for o in MESHES for p in ev(o)[0]]; print('[H] altura con casco (max z - suela min z): %.2f mm (max %.2f min %.2f)' % (max(allz) - min(allz), max(allz), min(allz)))
    ref = [p.z for p in ev(ob('c7_lampara_reflector'))[0]]; print('[H] reflector z minimo %.2f mm' % min(ref))
    def bb(names):
        P = [p for n in names for p in ev(ob(n))[0]]; return [round(max(p[i] for p in P) - min(p[i] for p in P), 2) for i in range(3)], [round(min(p[i] for p in P), 2) for i in range(3)]
    print('[D] casco (rosca+vidrio+cupula) caja xyz', bb(['c7_casco_rosca', 'c7_casco_vidrio', 'c7_casco_cupula']))
    print('[D] reflector', bb(['c7_lampara_reflector']), 'rueda', bb(['c7_lampara_rueda']), 'llama', bb(['c7_lampara_llama']))
    print('[D] gasogeno', bb(['c7_gasogeno']), 'con cal+valvula', bb(['c7_gasogeno', 'c7_gasogeno_cal', 'c7_gasogeno_valvula']), 'valvula', bb(['c7_gasogeno_valvula']))
    print('[D] cartuchos vidrio', bb(['c7_cartuchos_vidrio']))
    # cumplimiento: distancia a cuerpo/ropa y penetracion
    cloth_names = [o.name for o in MESHES if CL(o.name)] + ['TinyHuman_body']
    body_t, _ = tree_of(cloth_names)
    hair_names = ['v4_coraza']; head_t, _ = tree_of(['TinyHuman_body'])
    for n in EQ:
        if n in ('c7_lampara_llama',): continue
        P = ev(ob(n))[0]; inside = 0; dmin = 1e9; dpen = 0.0
        for p in P:
            loc, nor, idx, dist = body_t.find_nearest(p)
            if loc is None: continue
            dmin = min(dmin, dist); cnt = 0
            for dr in ((1, 0, 0), (0, 1, 0), (0, 0, 1)):
                h = body_t.ray_cast(p, Vector(dr), 400.0); c = 0; q = p.copy()
                while h[0] is not None and c < 20: c += 1; q = h[0] + Vector(dr) * 1e-4; h = body_t.ray_cast(q, Vector(dr), 400.0)
                cnt += c % 2
            if cnt >= 2: inside += 1; dpen = max(dpen, dist)
        print('[P] %-26s verts %4d  dentro: %3d (penetracion max %.2f mm) distancia minima: %.2f mm' % (n, len(P), inside, dpen, dmin))
# ---------- pesos y tubo ----------
pose('POSE'); BONES = {b.name for b in rig.data.bones if b.use_deform}
for n in ('v4_geofono_tubo', 'v4_hebilla', 'c7_gasogeno_tubo'):
    o = ob(n); lows = [i for i, v in enumerate(o.data.vertices) if sum(q.weight for q in v.groups if o.vertex_groups[q.group].name in BONES) < 0.99]
    nd = {o.vertex_groups[q.group].name for v in o.data.vertices for q in v.groups if o.vertex_groups[q.group].name not in BONES}
    print('[W]', n, 'vertices', len(o.data.vertices), 'con suma deform < 0.99:', len(lows), 'grupos no deform:', sorted(nd))
# estiramiento del tubo con la cabeza girada +-25
tb = ob('c7_gasogeno_tubo'); ring = lambda P, r: sum((P[r * 8 + k] for k in range(8)), Vector()) / 8
ib = next(r for r in range(len(tb.data.vertices) // 8) if all(sum(q.weight for q in tb.data.vertices[r * 8 + k].groups if tb.vertex_groups[q.group].name == 'head') > .99 for k in range(8)))
pb = rig.pose.bones['head']; pb.rotation_mode = 'XYZ'; base = pb.rotation_euler.copy()
for yaw in (0, 25, -25, 40):
    pb.rotation_euler = (base.x, base.y + math.radians(yaw), base.z); bpy.context.view_layer.update(); P = ev(tb)[0]
    cen = [ring(P, r) for r in range(ib + 1)]; L = sum((cen[i + 1] - cen[i]).length for i in range(ib)); ch = (cen[ib] - cen[0]).length
    if yaw == 0: L0 = L
    print('[T] giro de cabeza %+3d: cuerda valvula-nuca %.2f mm, longitud de zona (sin deformar) %.2f mm, holgura restante %.2f mm' % (yaw, ch, L0, L0 - ch))
pb.rotation_euler = base; bpy.context.view_layer.update()
# casco contra rodete con la cabeza girada
rod_t, _ = tree_of([o.name for o in MESHES if o.name.startswith('v4_rodete')]); hp = []
for n in ('c7_casco_rosca', 'c7_casco_forro', 'c7_casco_vidrio', 'c7_casco_cupula', 'c7_banda_nuca', 'c7_barbuquejo'): hp.append(n)
for yaw, tilt in ((0, 0), (25, 0), (-25, 0), (0, 15), (0, -15)):
    pb.rotation_euler = (base.x + math.radians(tilt), base.y + math.radians(yaw), base.z); bpy.context.view_layer.update(); dm = 1e9
    for n in hp[:4]:
        for p in ev(ob(n))[0]:
            loc, nor, idx, dist = rod_t.find_nearest(p); dm = min(dm, dist if loc is not None else 1e9)
    print('[R] casco-rodete giro %+d inclinacion %+d: distancia minima %.2f mm' % (yaw, tilt, dm))
pb.rotation_euler = base; bpy.context.view_layer.update()
# ---------- visibilidad de cejas, ojos, nariz, quemadura ----------
eq_t, _ = tree_of(EQ); P, T, _, _ = ev(ob('TinyHuman_body')); hd = [p for p in P if p.z > 88]
brow = ev(ob('brow_strands'))[0]; nose = min(hd, key=lambda p: p.y); eyes = [p for n in ('eye_l', 'eye_r', 'eyes', 'TinyHuman_eye_l', 'TinyHuman_eye_r') if n in bpy.data.objects for p in ev(ob(n))[0]]
eye_c = [Vector((sum(p.x for p in eyes if p.x * s > 0) / max(1, len([p for p in eyes if p.x * s > 0])), min(p.y for p in eyes), sum(p.z for p in eyes) / max(1, len(eyes)))) for s in (-1, 1)] if eyes else []
def vis(pts, cams):
    bad = 0; tot = 0
    for c in cams:
        for p in pts:
            d = p - c; l = d.length; h = eq_t.ray_cast(c, d / l, l - 0.05); tot += 1; bad += h[0] is not None
    return bad, tot
for nm, cams in (('de frente', [Vector((0, -200, 94))]), ('+-20 grados', [Vector((-68, -188, 96)), Vector((68, -188, 96))])):
    print('[V] %s: cejas tapadas %s | nariz tapada %s | ojos tapados %s' % (nm, vis(brow[::4], cams), vis([nose], cams), vis(eye_c, cams) if eye_c else 'sin objeto de ojo'))
cheek = [p for p in hd if p.x > 0.8 and 87.5 < p.z < 93.5 and p.y < -3.0]
print('[V] mejilla izquierda (zona de la quemadura), muestras %d: tapadas de frente %s, a 20 grados %s' % (len(cheek), vis(cheek[::3], [Vector((0, -200, 92))]), vis(cheek[::3], [Vector((68, -188, 92))])))
# ---------- porcentaje de metal y laton visibles ----------
pose('POSE'); V = []; Tr = []; CLS = []
def cls(m):
    if m is None: return 'otro'
    b = next((n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None) if m.use_nodes else None
    if 'laton' in m.name or 'roce' in m.name: return 'laton'
    return 'metal' if b and b.inputs['Metallic'].default_value >= 0.5 else 'otro'
for o in MESHES:
    P, T, MI, mats = ev(o); base = len(V); V += P; Tr += [(x + base, y + base, z + base) for x, y, z in T]; CLS += [cls(mats[i]) if i < len(mats) else 'otro' for i in MI]
tr = BVHTree.FromPolygons(V, Tr); res = {'metal': 0, 'laton': 0, 'otro': 0}; px = 0.2
for dname, dr, ax in (('frente', (0, 1, 0), 'x'), ('detras', (0, -1, 0), 'x'), ('izq', (-1, 0, 0), 'y'), ('der', (1, 0, 0), 'y')):
    cnt = {'metal': 0, 'laton': 0, 'otro': 0}; dr = Vector(dr)
    for h_ in np.arange(0, 107, px):
        for w_ in np.arange(-32, 32, px) if ax == 'x' else np.arange(-30, 30, px):
            o = Vector((w_, -300, h_)) if dname == 'frente' else Vector((w_, 300, h_)) if dname == 'detras' else Vector((300, w_, h_)) if dname == 'izq' else Vector((-300, w_, h_))
            h = tr.ray_cast(o, dr, 700)
            if h[0] is not None: cnt[CLS[h[2]]] += 1
    s = sum(cnt.values()); print('[M] vista %-7s metal %.1f %%  laton %.1f %%  otro %.1f %%' % (dname, 100 * cnt['metal'] / s, 100 * cnt['laton'] / s, 100 * cnt['otro'] / s))
    for k in cnt: res[k] += cnt[k]
s = sum(res.values()); print('[M] MEDIA 4 vistas: metal %.1f %%  laton %.1f %%' % (100 * res['metal'] / s, 100 * res['laton'] / s))
# ---------- colores de los materiales nuevos ----------
def srgb(x): return round((12.92 * x if x <= .0031308 else 1.055 * x ** (1 / 2.4) - .055) * 255)
for m in bpy.data.materials:
    if m.name.startswith('c7_') and m.use_nodes:
        b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); c = [srgb(x) for x in b.inputs['Base Color'].default_value[:3]]
        hh, ss, vv = colorsys.rgb_to_hsv(*[x / 255 for x in c]); print('[C] %-22s #%02X%02X%02X  rugosidad %.2f metal %.2f  saturacion %.0f %%' % (m.name, *c, b.inputs['Roughness'].default_value, b.inputs['Metallic'].default_value, ss * 100))
