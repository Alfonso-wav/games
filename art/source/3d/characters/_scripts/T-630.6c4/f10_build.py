# T-630.6c4 f10: reconstruccion limpia de esclavina, bufanda y ataduras de la ropa comun del humano excavador.
# blender -b --python f10_build.py -- <pasos: yugo,rodete,cuffs,mats> <salida.blend> <origen.blend>
import sys, math, json
sys.path.insert(0, "./art/source/3d/characters/_scripts/T-630.6c1")
from rlib import *
from mathutils.kdtree import KDTree
a = sys.argv[sys.argv.index('--') + 1:]
STEPS = a[0].split(','); OUT = a[1]; SRC = a[2]
bpy.ops.wm.open_mainfile(filepath=SRC)
ob = lambda n: bpy.data.objects[n]
rig = ob('TinyHuman_body.rig'); rig.data.pose_position = 'REST'; bpy.context.view_layer.update()
C_COM = bpy.data.collections['ropa_comun']
MT = lambda n: bpy.data.materials[n]
body, coraza, mangas, rodete = ob('TinyHuman_body'), ob('v4_coraza'), ob('v4_mangas'), ob('v4_rodete')
LEATHER, WOOL = MT('c2_cuero'), MT('c2_lana')
CX, CY = 0.3, 0.8

def ev_pts(o):
    dg = bpy.context.evaluated_depsgraph_get(); oe = o.evaluated_get(dg); me = oe.to_mesh()
    P = [(oe.matrix_world @ v.co) / MM for v in me.vertices]; oe.to_mesh_clear(); return P
def eval_tris(o):
    oe = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = oe.to_mesh(); me.calc_loop_triangles(); t = len(me.loop_triangles); oe.to_mesh_clear(); return t
def skin(o, srcs):
    ent = [(s, v) for s in srcs for v in s.data.vertices]
    tree = KDTree(len(ent))
    for i, (s, v) in enumerate(ent): tree.insert(s.matrix_world @ v.co, i)
    tree.balance(); vg = {}
    for v in o.data.vertices:
        acc = {}; tot = 0.0   # pesos IDW de los 6 vertices mas cercanos: la prenda se deforma como la tela de debajo, sin dientes en pose
        for _, i, dd in tree.find_n(o.matrix_world @ v.co, 6):
            s, sv = ent[i]; w8 = 1.0 / (dd + 0.0003) ** 2; tot += w8
            for g in sv.groups: acc[s.vertex_groups[g.group].name] = acc.get(s.vertex_groups[g.group].name, 0.0) + g.weight * w8
        for nm, w in acc.items():
            if nm not in vg: vg[nm] = o.vertex_groups.new(name=nm)
            vg[nm].add([v.index], w / tot, 'REPLACE')
    for m in list(o.modifiers):
        if m.type == 'ARMATURE': o.modifiers.remove(m)
    m = o.modifiers.new('Armature', 'ARMATURE'); m.object = rig
    if len(o.modifiers) > 1: o.modifiers.move(len(o.modifiers) - 1, 0)
def csmooth(a_, passes=3):
    n = len(a_)
    for _ in range(passes): a_ = [(a_[k - 1] + 2 * a_[k] + a_[(k + 1) % n]) / 4 for k in range(n)]
    return a_
def lsmooth(a_, passes=3):
    n = len(a_)
    for _ in range(passes): a_ = [a_[0]] + [(a_[k - 1] + 2 * a_[k] + a_[k + 1]) / 4 for k in range(1, n - 1)] + [a_[-1]]
    return a_
def bpos(name, tail=False):
    pb = rig.pose.bones[name]; return (rig.matrix_world @ (pb.tail if tail else pb.head)) / MM
def remove_obj(n): bpy.data.objects.remove(ob(n), do_unlink=True)
def strip(bm, A, B, closed=True, flip=False):
    n = len(A)
    for k in range(n if closed else n - 1):
        k2 = (k + 1) % n
        bm.faces.new((A[k], A[k2], B[k2], B[k]) if not flip else (A[k], B[k], B[k2], A[k2]))
def sstep(x):
    x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)
def orient_out(o, cfun):
    """Voltea todas las normales si la media apunta hacia dentro (cfun(p) = centro de referencia)."""
    me = o.data; s = 0.0
    for p in me.polygons:
        c = p.center / MM; s += p.normal.dot((c - cfun(c)).normalized())
    if s < 0:
        bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.reverse_faces(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    print("[O] orientacion", o.name, "media", round(s / max(len(me.polygons), 1), 3), "volteada" if s < 0 else "ok", flush=True)

# =====================================================================================
# 1) ESCLAVINA: loft esferico desde el centro del torso, una sola pieza con labio de canto
# =====================================================================================
ZM_SCARF = None
def step_yugo():
    global ZM_SCARF
    P = ev_pts(rodete); ZM_SCARF = (min(p.z for p in P) + max(p.z for p in P)) / 2; ZIN = ZM_SCARF - 1.45
    print("[Y] bufanda vieja z", round(min(p.z for p in P), 2), round(max(p.z for p in P), 2), "ZIN", round(ZIN, 2), flush=True)
    dg = bpy.context.evaluated_depsgraph_get()
    trees = {n: BVHTree.FromObject(ob(n), dg) for n in ('TinyHuman_body', 'v4_coraza', 'v4_mangas')}
    C = Vector((CX, CY, 71.0)); ZMAX = 85.5; ZIN_CAPE = 84.0
    def outer(th, ph):
        d = Vector((math.sin(ph) * math.sin(th), -math.sin(ph) * math.cos(th), math.cos(ph))); best = None
        for n, T in trees.items():
            o = C.copy()
            for _ in range(6):
                r = T.ray_cast(o * MM, d, 0.06)
                if r[0] is None: break
                hp = r[0] / MM
                if hp.z <= ZMAX:
                    dist = (hp - C).length
                    if best is None or dist > best[0]: best = (dist, n, hp.z)
                o = hp + d * 0.001
        return best
    NT = 32; MAIN = 8
    LIP = [(1.3, 0.8), (2.6, 0.45), (3.3, 0.12)]
    ph_in, ph_rim = [], []
    for k in range(NT):
        th = 2 * math.pi * k / NT; pin = None; pend = None; run = 0
        for x in range(16, 161):
            ph = math.radians(x * 0.5); b = outer(th, ph)
            if pin is None:
                if b and b[2] <= ZIN_CAPE: pin = ph
                continue
            if b and b[1] != 'TinyHuman_body': run += 1
            else: run = 0
            if run >= 2: pend = ph - math.radians(0.5); break
        if pin is None: pin = math.radians(20)
        if pend is None: pend = math.radians(75)
        ph_in.append(pin); ph_rim.append(pend)
    ph_in = csmooth(ph_in, 2); ph_rim = [r + math.radians(5.0) for r in csmooth(ph_rim, 2)]
    print("[Y] phi_in", [round(math.degrees(x)) for x in ph_in], flush=True)
    print("[Y] phi_rim", [round(math.degrees(x)) for x in ph_rim], flush=True)
    # anillos: (funcion de phi por columna, espesor)
    rings = []
    for j in range(MAIN): rings.append((lambda k, j=j: ph_in[k] + (ph_rim[k] - ph_in[k]) * j / (MAIN - 1), 0.85 if j == 0 else 0.9))
    for off, t in LIP: rings.append((lambda k, off=off: ph_rim[k] + math.radians(off), t))
    NR = len(rings); Rraw = [[None] * NT for _ in range(NR)]
    for j, (pf, t) in enumerate(rings):
        for k in range(NT):
            b = outer(2 * math.pi * k / NT, pf(k)); Rraw[j][k] = b[0] if b else None
    for k in range(NT):   # huecos: copia del vecino mas cercano en el mismo meridiano
        col = [Rraw[j][k] for j in range(NR)]; ok = [j for j in range(NR) if col[j] is not None]
        for j in range(NR):
            if Rraw[j][k] is None: Rraw[j][k] = col[min(ok, key=lambda q: abs(q - j))] if ok else 17.0
    Rs = [csmooth(Rraw[j], 2) for j in range(NR)]
    for k in range(NT):
        col = lsmooth([Rs[j][k] for j in range(NR)], 1)
        for j in range(NR): Rs[j][k] = col[j]
    bm = bmesh.new(); V = []
    for j, (pf, t) in enumerate(rings):
        row = []
        for k in range(NT):
            th = 2 * math.pi * k / NT; ph = pf(k)
            d = Vector((math.sin(ph) * math.sin(th), -math.sin(ph) * math.cos(th), math.cos(ph)))
            R = max(Rs[j][k], Rraw[j][k] + 0.12) + t
            row.append(bm.verts.new(C + d * R))
        V.append(row)
    for j in range(NR - 1): strip(bm, V[j], V[j + 1], True, flip=True)
    old = ob('v4_yugo')
    o = new_obj('v4_yugo_new', bm, LEATHER, C_COM, True, False)
    orient_out(o, lambda c: Vector((CX, CY, 71.0)))
    skin(o, [body, coraza, mangas]); remove_obj('v4_yugo'); o.name = 'v4_yugo'
    print("[Y] tris", eval_tris(o), flush=True)

# =====================================================================================
# 2) BUFANDA: un solo rollo de lana en helice de dos vueltas, con pliegues modelados
# =====================================================================================
def step_rodete():
    global ZM_SCARF
    P = ev_pts(rodete); ZM = (min(p.z for p in P) + max(p.z for p in P)) / 2 if ZM_SCARF is None else ZM_SCARF
    dg = bpy.context.evaluated_depsgraph_get(); Tbs = [BVHTree.FromObject(body, dg)]
    if 'yugo' in STEPS: Tbs.append(BVHTree.FromObject(ob('v4_yugo'), dg))   # la bufanda se apoya sobre la esclavina, no se hunde en ella
    def rb(th, z):
        d = Vector((math.sin(th), -math.cos(th), 0)); o0 = Vector((CX, CY, z)) * MM
        r = Tbs[0].ray_cast(o0, d, 0.03); neck = r[3] / MM if r[0] is not None else 5.5   # pared del cuello (primer impacto)
        best = neck
        if len(Tbs) > 1:   # sobre la esclavina, sin separarse mas de 2,5 mm del cuello
            o_ = o0.copy(); far = 0.0
            for _ in range(4):
                r = Tbs[1].ray_cast(o_, d, 0.03)
                if r[0] is None: break
                far = max(far, (r[0] / MM - Vector((CX, CY, z))).dot(d)); o_ = r[0] + d * 0.000001
            best = min(max(neck, far + 0.15), neck + 2.5)
        return best
    RR = 1.55; N = 56; T = 4 * math.pi + 0.7; a0 = 1.2; SEG = 8
    ts = [T * i / (N - 1) for i in range(N)]; ths = [a0 + t for t in ts]
    lv = [sstep((t - (2 * math.pi - 0.9)) / 1.8) for t in ts]
    zc = [ZM + 1.45 * (2 * l - 1) + 0.18 * math.sin(3 * t + 1.0) for l, t in zip(lv, ts)]
    rc = lsmooth([rb(th, z) for th, z in zip(ths, zc)], 4)
    bm = bmesh.new(); rings = []; cen = []
    for i in range(N):
        t = ts[i]; th = ths[i]; tp = min(1.0, t / 0.7, (T - t) / 0.7); sc = 0.4 + 0.6 * sstep(tp)
        fa = 1 + 0.09 * math.sin(5 * t + 0.7) + 0.05 * math.sin(11 * t + 2.0); fb = 1.04 + 0.07 * math.sin(6 * t + 2.1) + 0.05 * math.sin(9 * t)
        rho = rc[i] + 0.8 * RR * sc + 0.35 * math.sin(math.pi * lv[i])
        dv = Vector((math.sin(th), -math.cos(th), 0)); c = Vector((CX, CY, zc[i])) + dv * rho; cen.append(c)
        rings.append([bm.verts.new(c + dv * math.cos(2 * math.pi * j / SEG) * RR * sc * fa + Vector((0, 0, 1)) * math.sin(2 * math.pi * j / SEG) * RR * sc * fb) for j in range(SEG)])
    for i in range(N - 1): strip(bm, rings[i], rings[i + 1], True, flip=True)
    for ri, nb in ((0, 1), (-1, -2)):
        Rg = rings[ri]; cc = sum((v.co for v in Rg), Vector()) / SEG; tg = (cen[ri] - cen[nb]).normalized()
        tip = bm.verts.new(cc + tg * 0.7)
        for j in range(SEG):
            j2 = (j + 1) % SEG; bm.faces.new((tip, Rg[j], Rg[j2]) if ri == 0 else (tip, Rg[j2], Rg[j]))
    zs = [v.co.z for v in bm.verts]; h = max(zs) - min(zs); zm = (max(zs) + min(zs)) / 2
    for v in bm.verts: v.co.z = zm + (v.co.z - zm) * 6.0 / h
    o = new_obj('v4_rodete_new', bm, WOOL, rodete.users_collection[0], True, False)
    orient_out(o, lambda c: min(cen, key=lambda q: (q - c).length))
    skin(o, [rodete, body]); remove_obj('v4_rodete'); o.name = 'v4_rodete'
    print("[R] tris", eval_tris(o), "alto", round(max(p.z for p in ev_pts(o)) - min(p.z for p in ev_pts(o)), 2), "z", round(min(p.z for p in ev_pts(o)), 2), round(max(p.z for p in ev_pts(o)), 2), flush=True)

# =====================================================================================
# 3) ATADURAS: banda de tela con correa de cuero oscura, sin dientes
# =====================================================================================
def step_cuffs():
    old = ob('v4_ataduras_mangas'); coll = old.users_collection[0]
    T_SLV, _ = bvh_of([mangas]); bm = bmesh.new(); M_SL = mangas.material_slots[0].material
    PROF = [(-1.7, -0.05), (-1.05, 0.5), (-0.45, 0.8), (0.45, 0.8), (1.05, 0.5), (1.7, -0.05)]
    n = 14; r0 = 12.0; CUFFC = []
    for s in ('l', 'r'):
        for bn, t in (('upperarm_' + s, 0.9), ('lowerarm_' + s, 0.88)):
            h, tl = bpos(bn), bpos(bn, True); c = h + (tl - h) * t; axis, dirs = circ_dirs(tl - h, n); rr = []; last = 4.0; CUFFC.append(c)
            for dv in dirs:
                dist, _ = ray(T_SLV, c + dv * r0, -dv, r0 + 20); last = (r0 - dist) if dist is not None else last; rr.append(last)
            rr = csmooth([max(rr[k - 1], rr[k], rr[(k + 1) % n]) for k in range(n)], 3); rings = []   # dilatada y suavizada: la atadura nunca se hunde en la manga
            rr = [x + 0.22 for x in rr]
            for k in range(n):
                rings.append([bm.verts.new(c + dirs[k] * (rr[k] + hh) + axis * aa) for aa, hh in PROF])
            for k in range(n):
                A = rings[k]; B = rings[(k + 1) % n]
                for j in range(len(PROF) - 1):
                    f = bm.faces.new((A[j], A[j + 1], B[j + 1], B[j])); f.material_index = 1 if j == 2 else 0
    o = new_obj('v4_atad_new', bm, M_SL, coll, True, False); o.data.materials.append(LEATHER)
    for p in o.data.polygons: p.use_smooth = True
    skin(o, [mangas]); remove_obj('v4_ataduras_mangas'); o.name = 'v4_ataduras_mangas'
    # orientacion respecto al eje de cada brazo: comprobamos con el centro del primer anillo
    orient_out(o, lambda c: min(CUFFC, key=lambda q: (q - c).length))
    print("[C] tris", eval_tris(o), flush=True)

# =====================================================================================
# 4) MATERIALES: manga #3A3D3A, hilo #8A7F6C, laton mate
# =====================================================================================
def step_mats():
    b = next(n for n in MT('v4_tela_paraguas').node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value = hexc('#3A3D3A'); MT('v4_tela_paraguas').diffuse_color = hexc('#3A3D3A')
    b = next(n for n in MT('v4_lino').node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value = hexc('#8A7F6C'); b.inputs['Roughness'].default_value = 0.92
    m = MT('c3_laton_torno'); b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); b.inputs['Metallic'].default_value = 0.3; b.inputs['Roughness'].default_value = 0.72
    t = ob('outfit_trousers').material_slots[0].material
    for n in t.node_tree.nodes:
        if n.type == 'MIX_RGB': n.inputs[2].default_value = hexc('#675E4C')   # la tela de pliegue casi del mismo tono: no se lee como tela clara
        if n.type == 'BSDF_PRINCIPLED': print("[T] pantalon base", [round(x, 3) for x in n.inputs['Base Color'].default_value[:3]], "linked", n.inputs['Base Color'].is_linked)
        if n.type == 'MIX_RGB': print("[T] mix", n.blend_type, [round(x, 3) for x in n.inputs[1].default_value[:3]], [round(x, 3) for x in n.inputs[2].default_value[:3]], "fac linked", n.inputs[0].is_linked)
        if n.type == 'ATTRIBUTE': print("[T] attr", n.attribute_name)
    for l in t.node_tree.links: print("[T] link", l.from_node.name, l.from_socket.name, "->", l.to_node.name, l.to_socket.name)

for s in STEPS:
    {'yugo': step_yugo, 'rodete': step_rodete, 'cuffs': step_cuffs, 'mats': step_mats}[s]()
rig.data.pose_position = 'POSE'; bpy.context.view_layer.update()
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print("[OK] guardado", OUT)
