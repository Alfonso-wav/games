# T-630.5b fase ropa: tirantes continuos (extremos pegados a la superficie real del peto, UV de cuero lisas, sin bloques),
# boton nuevo de torno (borde redondo, cara en plato, cuatro huecos ciegos, desgaste horneado) y material del boton con textura.
# Entrada: humano_lab/t5b/stageB.blend (cabeza nueva + ropa de v3b). Salida: stageC.blend. Reentrante (parte siempre de stageB).
import bpy, bmesh, math, numpy as np
from mathutils import Vector, kdtree
from mathutils.bvhtree import BVHTree
M = 0.001; V = lambda *a: Vector(a)
TEX = "./art/source/2d/textures/"
def log(*a): print("[D]", *a, flush=True)
bpy.ops.wm.open_mainfile(filepath="C:/Users/usuario/humano_lab/t5b/stageB.blend")
rig = bpy.data.objects['TinyHuman_body.rig']; rig.data.pose_position = 'REST'; bpy.context.view_layer.update()
O = lambda n: bpy.data.objects[n]; dg = bpy.context.evaluated_depsgraph_get()
SURF = [BVHTree.FromObject(O(n), dg) for n in ('outfit_jersey', 'outfit_peto_front', 'outfit_peto_back')]
BF = BVHTree.FromObject(O('outfit_peto_front'), dg); BB = BVHTree.FromObject(O('outfit_peto_back'), dg)
def top(x, y):
    best = None
    for b in SURF:
        h = b.ray_cast(V(x * M, y * M, 0.14), V(0, 0, -1), 0.2)
        if h[0] is not None and (best is None or h[0].z > best[0].z): best = (Vector(h[0]), Vector(h[1]))
    if best is None: return None
    n = best[1]; n = -n if n.z < 0 else n; return best[0] / M, n
def tabrow(x, z, front, off):
    """y del peto en (x,z) y desplazamiento hacia fuera."""
    if front:
        h = BF.ray_cast(V(x * M, -0.02, z * M), V(0, 1, 0), 0.05)
        return (h[0].y / M - off) if h[0] is not None else None
    h = BB.ray_cast(V(x * M, 0.02, z * M), V(0, -1, 0), 0.05)
    return (h[0].y / M + off) if h[0] is not None else None
# ---------- UV de peto_front: isla donde se mapea el cuero liso ----------
pf = O('outfit_peto_front'); uvl = pf.data.uv_layers[0].data; U = np.array([l.uv[:] for l in uvl]); lo, hi = U.min(0), U.max(0)
log("UV peto_front", lo.round(3).tolist(), hi.round(3).tolist(), "extension", (hi - lo).round(3).tolist())
K = 0.0078                                                         # UV por mm (como la ropa: 25 px/mm sobre 3072)
def newpos(xs, hw, th=0.5):
    out = {}
    for pn, sg in (('outfit_peto_front', -1), ('outfit_peto_back', 1)):
        vs = [v.co / M for v in O(pn).data.vertices if abs(v.co.x / M - xs) < hw + 1.0 and v.co.z / M > 66]
        zt = max(v.z for v in vs); ed = [v.y for v in vs if v.z > zt - 1.2]; out[sg] = (zt, min(ed) if sg < 0 else max(ed))
    (ztf, yfa), (ztb, yba) = out[-1], out[1]; cols = (-hw, 0.0, hw); rows = []
    for z in (ztf - 6.0, ztf - 4.0, ztf - 2.0):
        rows.append([V(xs + dx, (tabrow(xs + dx, z, True, 0.34) or (yfa - 0.45)), z) for dx in cols])
    rows.append([V(xs + dx, yfa - 0.45, ztf + 0.3) for dx in cols])
    ys = np.arange(yfa + 0.25, yba - 0.25 + 1e-6, 0.55); zz = np.full((len(ys), 3), np.nan)
    for i, y in enumerate(ys):
        for j, dx in enumerate(cols):
            r = top(xs + dx, float(y))
            if r and r[0].z > min(ztf, ztb) - 3.0: zz[i, j] = r[0].z + 0.55 * r[1].z
    for j in range(3):
        ok = ~np.isnan(zz[:, j]); xp = np.concatenate(([yfa], ys[ok], [yba])); fp = np.concatenate(([ztf + 0.8], zz[ok, j], [ztb + 0.8]))
        zz[:, j] = np.interp(ys, xp, fp)
    for _ in range(6):
        for j in range(3): zz[1:-1, j] = (zz[:-2, j] + 2 * zz[1:-1, j] + zz[2:, j]) / 4
    for i, y in enumerate(ys): rows.append([V(xs + dx, float(y), zz[i, j]) for j, dx in enumerate(cols)])
    rows.append([V(xs + dx, yba + 0.45, ztb + 0.3) for dx in cols])
    for z in (ztb - 2.0, ztb - 4.0, ztb - 6.0):
        rows.append([V(xs + dx, (tabrow(xs + dx, z, False, 0.34) or (yba + 0.45)), z) for dx in cols])
    bm = bmesh.new(); vs_ = [[bm.verts.new(p * M) for p in r] for r in rows]
    for i in range(len(rows) - 1):
        for j in range(2): bm.faces.new((vs_[i][j], vs_[i][j + 1], vs_[i + 1][j + 1], vs_[i + 1][j]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); mid = [f for f in bm.faces if abs(f.calc_center_median().y) < 3]
    if sum(f.normal.z for f in mid) < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
    bmesh.ops.solidify(bm, geom=bm.faces[:], thickness=th * M); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.verts.ensure_lookup_table(); co = np.array([v.co[:] for v in bm.verts]); bm.free()
    center = np.array([[r[1].x, r[1].y, r[1].z] for r in rows])
    return co, center
def set_uv(o, co, center, u0, v0, swap):
    s = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(center, axis=0), axis=1))]; P = co / M; uv = np.zeros((len(P), 2))
    for i, p in enumerate(P):
        best = (1e9, 0.0)
        for k in range(len(center) - 1):
            a, b = center[k], center[k + 1]; ab = b - a; t = np.clip(np.dot(p - a, ab) / np.dot(ab, ab), 0, 1); d = np.linalg.norm(p - (a + t * ab))
            if d < best[0]: best = (d, s[k] + t * (s[k + 1] - s[k]))
        uv[i] = (p[0] - center[0, 0], best[1])
    uvm = np.stack([uv[:, 0], uv[:, 1]], 1) * K
    if swap: uvm = uvm[:, ::-1]
    uvm = uvm + np.array([u0, v0]); lay = o.data.uv_layers[0].data
    for poly in o.data.polygons:
        for li, vi in zip(poly.loop_indices, poly.vertices): lay[li].uv = uvm[vi]
    return float(s[-1])
du, dv = hi - lo; swap = du > dv                                   # el largo del tirante sigue la direccion larga de la isla
cu, cv = (lo + hi) / 2
for name, xs, hw, side in (('outfit_strap_R', -11.6, 2.6, -1), ('outfit_strap_L', 11.4, 2.3, 1)):
    o = O(name); co, center = newpos(xs, hw); old = np.array([v.co[:] for v in o.data.vertices]); assert len(old) == len(co), (len(old), len(co))
    for v, p in zip(o.data.vertices, co): v.co = p
    o.data.update()
    # el orden de vertices del solidify es el mismo que en 5a/5c: se comprueba con la x
    log(name, "dx max vs viejo %.3f mm" % (np.abs(co[:, 0] - old[:, 0]).max() / M))
    length = set_uv(o, co, center, 0, 0, False)
    # reposicionar UV: las UV salen en (ancho, arco) con ancho centrado en 0; ahora se coloca en la isla
    lay = o.data.uv_layers[0].data; A = np.array([l.uv[:] for l in lay]); ext = A.max(0) - A.min(0)
    if swap: A = A[:, ::-1]; ext = ext[::-1]
    off = np.array([cu + 0.045 * side - (A[:, 0].min() + A[:, 0].max()) / 2, cv - (A[:, 1].min() + A[:, 1].max()) / 2]); A = A + off
    for l, a in zip(lay, A): l.uv = a
    log(name, "largo arco %.1f mm" % length, "UV bbox", A.min(0).round(3).tolist(), A.max(0).round(3).tolist(), "swap", swap, "isla", lo.round(3).tolist(), hi.round(3).tolist())
# ---------- boton ----------
ob = O('outfit_button'); th = O('outfit_btnthread'); old = ob.data
cb = np.array([v.co[:] for v in old.vertices]); cc = cb.mean(0); w_, vec = np.linalg.eigh(np.cov((cb - cc).T)); ax = vec[:, 0]
front = np.array([p.normal[:] for p in old.polygons]).mean(0)
if np.dot(front, ax) < 0: ax = -ax
ax = Vector(ax).normalized(); cen = Vector(cc); a1 = ax.cross(V(0, 0, 1)).normalized(); a2 = ax.cross(a1).normalized()
if a1.cross(a2).dot(ax) < 0: a2 = -a2
kd = kdtree.KDTree(len(old.vertices))
for i, v in enumerate(old.vertices): kd.insert(v.co, i)
kd.balance(); grp = [(g.name, g.index) for g in ob.vertex_groups]
oldw = [{gn: next((g.weight for g in v.groups if g.group == gi), 0.0) for gn, gi in grp} for v in old.vertices]
tp = np.array([[(Vector(v.co) - cen).dot(a1) / M, (Vector(v.co) - cen).dot(a2) / M, (Vector(v.co) - cen).dot(ax) / M] for v in th.data.vertices])
holes = []
for sx in (-1, 1):
    for sy in (-1, 1):
        m = (tp[:, 0] * sx > 0.2) & (tp[:, 1] * sy > 0.2) & (tp[:, 2] < 0.9)
        if m.sum() >= 2: holes.append(tp[m][:, :2].mean(0))
log("huecos locales (mm)", [h.round(2).tolist() for h in holes], "n", len(holes))
if len(holes) != 4: holes = [np.array(p) for p in ((0.95, 0.95), (-0.95, 0.95), (0.95, -0.95), (-0.95, -0.95))]
SEG = 48
face_r = [0.0, 0.35, 0.7, 1.05, 1.4, 1.75, 2.2, 2.8, 3.5, 4.2, 4.7]
def face_d(r):
    if r <= 1.6: return 0.62 + 0.08 * (r / 1.6) ** 2
    if r <= 3.4: t = (r - 1.6) / 1.8; return 0.70 + 0.30 * t * t * (3 - 2 * t)
    t = (r - 3.4) / 1.3; return 1.0 + 0.19 * math.sin(t * math.pi / 2)
prof = [(r, face_d(r)) for r in face_r] + [(5.2, 1.08), (5.5, 0.65), (5.58, 0.1), (5.5, -0.5), (5.15, -0.95), (4.3, -1.17), (2.6, -1.17), (0.0, -1.17)]
rng = np.random.default_rng(7); bm = bmesh.new(); rings = []
rim_noise = [0.04 * rng.normal() for _ in range(SEG)]
for k in range(SEG): rim_noise[k] = (rim_noise[k - 1] * 0.5 + rim_noise[k] * 0.5)
for pi, (r, d) in enumerate(prof):
    if r == 0.0: rings.append(bm.verts.new(cen + ax * d * M)); continue
    ring = []
    for k in range(SEG):
        a = 2 * math.pi * k / SEG; rr = r * (1.0 + 0.012 * math.cos(2 * a)) + (rim_noise[k] if r > 5.0 else 0)       # ligeramente oval y con rebaba de uso
        x, y = rr * math.cos(a), rr * 0.965 * math.sin(a); dd = d
        if pi <= len(face_r) - 1 and r < 3.4:
            for h in holes: dd -= 0.36 * math.exp(-(((x - h[0]) ** 2 + (y - h[1]) ** 2) / 0.42 ** 2))        # huecos ciegos
        if pi == len(face_r) - 1 or (r > 5.0 and d > 0): dd += 0.04 * math.sin(3 * a + 1.0)
        ring.append(bm.verts.new(cen + (a1 * x + a2 * y) * M + ax * dd * M))
    rings.append(ring)
def quad(r0, r1):
    if isinstance(r0, list) and isinstance(r1, list):
        for k in range(SEG): bm.faces.new((r0[k], r0[(k + 1) % SEG], r1[(k + 1) % SEG], r1[k]))
    elif isinstance(r0, list):
        for k in range(SEG): bm.faces.new((r0[(k + 1) % SEG], r0[k], r1))
    else:
        for k in range(SEG): bm.faces.new((r0, r1[k], r1[(k + 1) % SEG]))
for i in range(len(rings) - 1): quad(rings[i], rings[i + 1])
bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
if sum(f.normal.dot(ax) * f.calc_center_median().length * 0 + f.normal.dot(ax) for f in bm.faces if (f.calc_center_median() - cen).dot(ax) > 0.9 * M) < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
uvl_ = bm.loops.layers.uv.new("UVMap")
for f in bm.faces:
    for l in f.loops:
        d = l.vert.co - cen; l[uvl_].uv = (0.5 + d.dot(a1) / M / 12.0, 0.5 + d.dot(a2) / M / 12.0)
bm.verts.ensure_lookup_table(); newco = [Vector(v.co) for v in bm.verts]
me = bpy.data.meshes.new("outfit_button_v3c"); bm.to_mesh(me); bm.free()
for p in me.polygons: p.use_smooth = True
name_old = old.name; ob.data = me; bpy.data.meshes.remove(old)
ob.vertex_groups.clear()
for gn, gi in grp: ob.vertex_groups.new(name=gn)
for i, v in enumerate(me.vertices):
    _, j, _ = kd.find(v.co)
    for gn, _gi in grp:
        w = oldw[j][gn]
        if w > 0: ob.vertex_groups[gn].add([i], w, 'REPLACE')
log("boton nuevo: verts", len(me.vertices), "tris", sum(len(p.vertices) - 2 for p in me.polygons), "grupos", [g[0] for g in grp])
# ---------- textura de desgaste (512, 12 mm) ----------
R = 512
def vnz(cells, seed):
    g = np.random.default_rng(seed).random((cells + 2, cells + 2)).astype(np.float32); xs_ = np.linspace(0, cells, R, endpoint=False); i0 = xs_.astype(int); f = xs_ - i0; f = f * f * (3 - 2 * f)
    a = g[i0][:, i0] * (1 - f)[None, :] + g[i0][:, i0 + 1] * f[None, :]; b = g[i0 + 1][:, i0] * (1 - f)[None, :] + g[i0 + 1][:, i0 + 1] * f[None, :]
    return a * (1 - f)[:, None] + b * f[:, None]
yy, xx = np.mgrid[0:R, 0:R].astype(np.float32); X = (xx + 0.5) / R * 12 - 6; Y = (yy + 0.5) / R * 12 - 6; Rr = np.hypot(X, Y / 0.965)
n1 = vnz(6, 1); n2 = vnz(24, 2); n3 = vnz(96, 3)
base = np.array([0.43, 0.375, 0.29], np.float32); C = base[None, None, :] * (0.80 + 0.32 * n1[..., None]) * (0.92 + 0.14 * n2[..., None]) * (0.94 + 0.12 * n3[..., None])
rimw = np.clip((Rr - 4.4) / 1.0, 0, 1) * (0.55 + 0.45 * n2); C = C + (np.array([0.18, 0.165, 0.125], np.float32)[None, None, :]) * rimw[..., None]       # borde mas claro y pulido por el roce
for h in holes:
    dist = np.hypot(X - h[0], Y - h[1]); C = C * (1 - 0.85 * np.exp(-(dist / 0.50) ** 2))[..., None] * (1 - 0.30 * np.exp(-(dist / 1.05) ** 2) * (0.5 + 0.5 * n2))[..., None]
C = C * (1 - 0.22 * np.clip(1 - Rr / 2.3, 0, 1) * n2)[..., None]                                                                                        # mugre en el plato
C = C * (1 - 0.25 * np.clip((n2 - 0.65) * 3, 0, 1))[..., None]
img_name = "tiny_human_v3c_button_albedo"
if img_name in bpy.data.images: bpy.data.images.remove(bpy.data.images[img_name])
img = bpy.data.images.new(img_name, R, R, alpha=False); img.colorspace_settings.name = 'sRGB'
img.pixels.foreach_set(np.concatenate([np.clip(C, 0, 1), np.ones((R, R, 1), np.float32)], -1).astype(np.float32).ravel()); img.update()
img.filepath_raw = TEX + img_name + ".png"; img.file_format = 'PNG'; img.save(); img.pack()
bm_ = bpy.data.materials['v3_button_bone']; nt = bm_.node_tree; bs = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
for n in [n for n in nt.nodes if n.type == 'TEX_IMAGE']: nt.nodes.remove(n)
tx = nt.nodes.new("ShaderNodeTexImage"); tx.image = img; nt.links.new(tx.outputs[0], bs.inputs['Base Color']); bs.inputs['Roughness'].default_value = 0.62
ob.data.materials.clear(); ob.data.materials.append(bm_)
# ---------- cuero: clothes_c apunta a las texturas v3c (sin el tajo) ----------
mc = bpy.data.materials['v3_clothes_c']
for n in mc.node_tree.nodes:
    if n.type == 'TEX_IMAGE':
        suf = 'albedo' if n.image.colorspace_settings.name == 'sRGB' else ('normal' if 'normal' in n.image.filepath else 'orm')
        n.image.filepath = TEX + "tiny_human_v3c_clothes_c_" + suf + ".png"; n.image.reload(); log("img clothes_c", suf, n.image.size[:])
bpy.ops.wm.save_as_mainfile(filepath="C:/Users/usuario/humano_lab/t5b/stageC.blend"); log("OK")
