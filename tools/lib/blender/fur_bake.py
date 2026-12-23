"""fur_bake.py - rasteriza el pelo evaluado de un objeto en mapas sobre las UV de su malla (T-050a).

Salidas (PNG 8 bit, datos; ninguna se lee como color salvo fur_tip, ver --tip-encoding):
  <prefijo>_flow.png     RGBA  RG = flujo en espacio tangente (0.5 = neutro), B = apelmazado (0 si no hay
                               sistema "matted"), A = largo normalizado (1 = largo de referencia)
  <prefijo>_density.png  RGB   R = densidad por area real (normalizada, p99 = 1), G = ID de mechon (0 si no hay), B = 0
  <prefijo>_tip.png      RGB   color de punta
  <prefijo>_sheet.png          lamina de vista previa (flow RG, largo, densidad, apelmazado, punta, mascara UV)

Fuentes de pelo (paso 0 verificado en Blender 5.3.1):
  - Sistemas de particulas HAIR (modificador PARTICLE_SYSTEM): padres + hijos via ParticleSystem.co_hair().
  - Objetos CURVES (hair curves): lee el atributo "surface_uv_coordinate" si existe (SIN PROBAR, T-050a).
  En ambos casos la UV de raiz se recalcula con un BVH de la malla (no se depende del atributo).
Uso (sin interfaz):
  blender.exe -b x.blend --python tools/lib/blender/fur_bake.py -- --obj Tento_body --res 1024 --out-dir <dir> --prefix tento [--godot-out game/assets/textures/fur_test]
Desde Python: bake_fur(obj_name, res=1024, out_dir=..., ...). Solo numpy + mathutils, sin operadores de UI.
Convenciones: fila 0 de la imagen = v 1 (como el editor UV); flujo x = +U, y = +V sobre la superficie.
"""
import sys, time, zlib, struct, argparse, os
import numpy as np

# ------------------------------------------------------------------ PNG / utilidades
def write_png(path, arr):
    """arr uint8 (h,w,c), c in 1..4."""
    h, w, c = arr.shape
    ct = {1: 0, 2: 4, 3: 2, 4: 6}[c]
    raw = b"".join(b"\x00" + arr[y].tobytes() for y in range(h))
    def chunk(t, d):
        b = t + d
        return struct.pack(">I", len(d)) + b + struct.pack(">I", zlib.crc32(b) & 0xffffffff)
    with open(path, "wb") as f:
        f.write(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, ct, 0, 0, 0))
                + chunk(b"IDAT", zlib.compress(raw, 6)) + chunk(b"IEND", b""))

def to8(x):
    return np.clip(np.rint(x * 255.0), 0, 255).astype(np.uint8)

def srgb_encode(c):
    c = np.clip(c, 0, 1)
    return np.where(c <= 0.0031308, c * 12.92, 1.055 * np.power(c, 1 / 2.4) - 0.055)

def box_blur(a, r):
    """Desenfoque de caja (2r+1) separable, bordes a 0. a: (h,w) o (h,w,c)."""
    if r <= 0:
        return a
    out = a.astype(np.float64)
    for ax in (0, 1):
        pad = [(0, 0)] * out.ndim
        pad[ax] = (r + 1, r)
        cs = np.cumsum(np.pad(out, pad), axis=ax)
        n = out.shape[ax]
        sl = lambda s, e: tuple(slice(s, e) if i == ax else slice(None) for i in range(out.ndim))
        out = cs[sl(2 * r + 1, 2 * r + 1 + n)] - cs[sl(0, n)]
    return out

def dilate(maps, valid, iters):
    """Rellena texels no validos con el promedio de sus vecinos validos, iters pasadas. maps (h,w,c)."""
    maps = maps.copy(); valid = valid.copy()
    for _ in range(iters):
        acc = np.zeros_like(maps); cnt = np.zeros(valid.shape, np.float32)
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                if dx == 0 and dy == 0:
                    continue
                v = np.roll(valid, (dy, dx), (0, 1)); m = np.roll(maps, (dy, dx), (0, 1))
                acc += m * v[..., None]; cnt += v
        new = (~valid) & (cnt > 0)
        if not new.any():
            break
        maps[new] = acc[new] / cnt[new][:, None]
        valid = valid | new
    return maps, valid

# ------------------------------------------------------------------ geometria base
def mesh_arrays(obj, depsgraph, uvmap=None):
    """Triangulos de la malla evaluada: pos (T,3,3), uv (T,3,2), world_area/uv_area (T), T,B,N por triangulo."""
    ev = obj.evaluated_get(depsgraph)
    me = ev.to_mesh()
    me.calc_loop_triangles()
    uvl = me.uv_layers.get(uvmap) if uvmap else (me.uv_layers.active or (me.uv_layers[0] if me.uv_layers else None))
    if uvl is None:
        ev.to_mesh_clear()
        raise RuntimeError("La malla %s no tiene UV (haz un desplegado antes)" % obj.name)
    nv, nt, nl = len(me.vertices), len(me.loop_triangles), len(me.loops)
    co = np.empty(nv * 3, np.float32); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
    tv = np.empty(nt * 3, np.int32); me.loop_triangles.foreach_get("vertices", tv); tv = tv.reshape(-1, 3)
    tl = np.empty(nt * 3, np.int32); me.loop_triangles.foreach_get("loops", tl); tl = tl.reshape(-1, 3)
    uvs = np.empty(nl * 2, np.float32); uvl.uv.foreach_get("vector", uvs); uvs = uvs.reshape(-1, 2)
    uvname = uvl.name
    ev.to_mesh_clear()
    P = co[tv].astype(np.float64); U = uvs[tl].astype(np.float64)
    e1, e2 = P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]
    d1, d2 = U[:, 1] - U[:, 0], U[:, 2] - U[:, 0]
    wa = 0.5 * np.linalg.norm(np.cross(e1, e2), axis=1)
    ua = 0.5 * np.abs(d1[:, 0] * d2[:, 1] - d1[:, 1] * d2[:, 0])
    det = d1[:, 0] * d2[:, 1] - d2[:, 0] * d1[:, 1]
    det_s = np.where(np.abs(det) < 1e-14, 1e-14, det)[:, None]
    Tv = (e1 * d2[:, 1:2] - e2 * d1[:, 1:2]) / det_s       # dP/du
    Bv = (e2 * d1[:, 0:1] - e1 * d2[:, 0:1]) / det_s       # dP/dv
    N = np.cross(e1, e2); N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-20)
    Tv -= N * np.sum(Tv * N, 1, keepdims=True); Tv /= np.maximum(np.linalg.norm(Tv, axis=1, keepdims=True), 1e-20)
    Bv -= N * np.sum(Bv * N, 1, keepdims=True); Bv /= np.maximum(np.linalg.norm(Bv, axis=1, keepdims=True), 1e-20)
    ratio = wa / np.maximum(ua, 1e-12)
    good = ua > 1e-10
    return dict(co=co, tv=tv, P=P, U=U, T=Tv, B=Bv, N=N, ratio=ratio, good=good, uvname=uvname)

def rasterize_mask(U, res, good):
    """Mascara booleana (res,res) de texels cuyo centro cae dentro de algun triangulo UV. Fila 0 = v 1."""
    mask = np.zeros((res, res), bool)
    X = U[:, :, 0] * res; Y = (1.0 - U[:, :, 1]) * res
    x0 = np.floor(X.min(1) - 0.5).astype(np.int64); x1 = np.ceil(X.max(1) - 0.5).astype(np.int64)
    y0 = np.floor(Y.min(1) - 0.5).astype(np.int64); y1 = np.ceil(Y.max(1) - 0.5).astype(np.int64)
    sel = good & (x1 >= 0) & (y1 >= 0) & (x0 < res) & (y0 < res)
    idx = np.nonzero(sel)[0]
    w = (x1 - x0)[idx]; h = (y1 - y0)[idx]
    small = idx[(w <= 24) & (h <= 24)]
    big = idx[(w > 24) | (h > 24)]
    def inside(ti, px, py):
        ax, ay = X[ti, 0], Y[ti, 0]; bx, by = X[ti, 1], Y[ti, 1]; cx, cy = X[ti, 2], Y[ti, 2]
        den = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
        den = np.where(np.abs(den) < 1e-12, 1e-12, den)
        l1 = ((by - cy) * (px - cx) + (cx - bx) * (py - cy)) / den
        l2 = ((cy - ay) * (px - cx) + (ax - cx) * (py - cy)) / den
        l3 = 1 - l1 - l2
        e = -1e-6
        return (l1 >= e) & (l2 >= e) & (l3 >= e)
    if len(small):
        ws = int((x1 - x0)[small].max()); hs = int((y1 - y0)[small].max())
        for dy in range(hs + 1):
            for dx in range(ws + 1):
                ti = small[((x1[small] - x0[small]) >= dx) & ((y1[small] - y0[small]) >= dy)]
                px = x0[ti] + dx; py = y0[ti] + dy
                ok = (px >= 0) & (px < res) & (py >= 0) & (py < res)
                ti, px, py = ti[ok], px[ok], py[ok]
                hit = inside(ti, px + 0.5, py + 0.5)
                mask[py[hit], px[hit]] = True
    for t in big:
        gx, gy = np.meshgrid(np.arange(max(x0[t], 0), min(x1[t], res - 1) + 1),
                             np.arange(max(y0[t], 0), min(y1[t], res - 1) + 1))
        hit = inside(np.full(gx.shape, t), gx + 0.5, gy + 0.5)
        mask[gy[hit], gx[hit]] = True
    return mask

# ------------------------------------------------------------------ hebras
def system_tip_color(obj, slot_name):
    """Color de punta lineal de un sistema: tope de la rampa de color del material, o 'Color' del Hair BSDF, o gris."""
    import bpy
    mat = bpy.data.materials.get(slot_name) if slot_name else None
    if mat and mat.node_tree:
        for n in mat.node_tree.nodes:
            if n.type == "VALTORGB":
                el = max(n.color_ramp.elements, key=lambda e: e.position)
                return np.array(el.color[:3], np.float64)
        for n in mat.node_tree.nodes:
            if n.type in ("BSDF_HAIR_PRINCIPLED", "BSDF_HAIR"):
                return np.array(n.inputs["Color"].default_value[:3], np.float64)
    return np.array([0.1, 0.1, 0.1])

def _fix_trailing_zero_keys(arr):
    """co_hair devuelve (0,0,0) en las claves que no existen (hijos). Las rellena prolongando el ultimo tramo valido."""
    zero = (np.abs(arr).sum(2) == 0.0)
    zero[:, 0] = False
    bad = np.nonzero(zero.any(1))[0]
    for i in bad:
        nv = int(np.argmax(zero[i])) if zero[i].any() else arr.shape[1]
        if nv < 2:
            continue
        step = arr[i, nv - 1] - arr[i, nv - 2]
        for k in range(nv, arr.shape[1]):
            arr[i, k] = arr[i, k - 1] + step
    return arr, len(bad)

def read_strands(obj, depsgraph, matted_key="matted", clump_attr="clump_id"):
    """Devuelve dict: pts (N,K,3) espacio objeto, system (N) indice, matted (N) bool, tip (N,3) lineal, clump (N)."""
    ev = obj.evaluated_get(depsgraph)
    pts, sysi, matt, tip, clump = [], [], [], [], []
    if obj.type == "CURVES":
        c = ev.data
        npts = len(c.points); ncur = len(c.curves)
        pos = np.empty(npts * 3, np.float32); c.points.foreach_get("position", pos); pos = pos.reshape(-1, 3)
        lens = np.array([cv.points_length for cv in c.curves])
        K = int(np.bincount(lens).argmax())
        keep = np.nonzero(lens == K)[0]
        starts = np.concatenate([[0], np.cumsum(lens)[:-1]])
        p = np.stack([pos[starts[i]:starts[i] + K] for i in keep]) if len(keep) else np.zeros((0, K, 3))
        pts.append(p.astype(np.float64)); sysi.append(np.zeros(len(p), np.int32)); matt.append(np.zeros(len(p), bool))
        tip.append(np.tile(system_tip_color(obj, None), (len(p), 1)))
        cl = np.zeros(len(p))
        if clump_attr in c.attributes:
            a = np.empty(ncur, np.float32); c.attributes[clump_attr].data.foreach_get("value", a); cl = a[keep]
        clump.append(cl)
    else:
        for si, ps in enumerate(ev.particle_systems):
            s = ps.settings
            if s.type != "HAIR":
                continue
            n = len(ps.particles) + len(ps.child_particles)
            K = 2 ** s.display_step + 1
            arr = np.empty((n, K, 3), np.float64)
            for k in range(K):
                arr[:, k, :] = np.array([tuple(ps.co_hair(object=ev, particle_no=i, step=k)) for i in range(n)])
            slot = obj.material_slots[s.material - 1].material.name if 0 < s.material <= len(obj.material_slots) and obj.material_slots[s.material - 1].material else None
            arr, nfix = _fix_trailing_zero_keys(arr)
            ok = np.abs(arr[:, -1] - arr[:, 0]).sum(1) > 1e-9    # hebras con puntas validas
            if nfix:
                print("  AVISO %s: %d hebras con claves finales a cero (hijos): extrapoladas por el ultimo tramo" % (ps.name, nfix))
            pts.append(arr[ok]); sysi.append(np.full(ok.sum(), si, np.int32))
            matt.append(np.full(ok.sum(), matted_key in ps.name.lower() or matted_key in (slot or "").lower(), bool))
            tip.append(np.tile(system_tip_color(obj, slot), (ok.sum(), 1)))
            clump.append(np.zeros(ok.sum()))
            print("  sistema %-8s hebras=%d (padres %d) K=%d validas=%d matted=%s slot=%s"
                  % (ps.name, n, len(ps.particles), K, ok.sum(), matted_key in ps.name.lower(), slot))
    return dict(pts=np.concatenate(pts), system=np.concatenate(sysi), matted=np.concatenate(matt),
                tip=np.concatenate(tip), clump=np.concatenate(clump))

def locate_roots(obj, depsgraph, m, roots):
    """Triangulo y baricentricas de cada raiz via BVH. Devuelve tri (N), bary (N,3), dist (N)."""
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    bvh = BVHTree.FromPolygons([tuple(v) for v in m["co"]], [tuple(t) for t in m["tv"]], epsilon=0.0)
    n = len(roots)
    tri = np.empty(n, np.int64); dist = np.empty(n); hit = np.empty((n, 3))
    fn = bvh.find_nearest
    for i in range(n):
        loc, nor, idx, d = fn(Vector(roots[i]))
        tri[i] = idx if idx is not None else -1; dist[i] = d if d is not None else 1e9; hit[i] = loc if loc else (0, 0, 0)
    ok = tri >= 0
    P = m["P"][np.where(ok, tri, 0)]
    a, b, c = P[:, 0], P[:, 1], P[:, 2]
    v0, v1, v2 = b - a, c - a, hit - a
    d00 = (v0 * v0).sum(1); d01 = (v0 * v1).sum(1); d11 = (v1 * v1).sum(1)
    d20 = (v2 * v0).sum(1); d21 = (v2 * v1).sum(1)
    den = np.where(np.abs(d00 * d11 - d01 * d01) < 1e-30, 1e-30, d00 * d11 - d01 * d01)
    v = (d11 * d20 - d01 * d21) / den; w = (d00 * d21 - d01 * d20) / den
    bary = np.stack([1 - v - w, v, w], 1)
    return tri, bary, dist

# ------------------------------------------------------------------ bake
def bake_fur(obj_name, res=1024, out_dir=".", prefix="fur", uvmap=None, pad=6, blur=2,
             length_ref=None, tip_encoding="srgb", matted_key="matted", sheet=True, godot_out=None):
    import bpy
    t0 = time.time()
    obj = bpy.data.objects[obj_name]
    dg = bpy.context.evaluated_depsgraph_get()
    print("Blender", bpy.app.version_string, "| objeto", obj.name, obj.type)
    m = mesh_arrays(obj, dg, uvmap)
    print("  malla: %d triangulos, UV '%s'" % (len(m["tv"]), m["uvname"]))
    t1 = time.time()
    S = read_strands(obj, dg, matted_key)
    pts = S["pts"]; N = len(pts)
    print("  hebras leidas: %d (%.1fs)" % (N, time.time() - t1))
    t2 = time.time()
    tri, bary, dist = locate_roots(obj, dg, m, pts[:, 0])
    print("  raices localizadas (%.1fs), distancia raiz-malla max %.4f m, p99 %.4f m"
          % (time.time() - t2, dist.max(), np.percentile(dist, 99)))
    keep = (tri >= 0) & m["good"][np.maximum(tri, 0)]
    pts, tri, bary = pts[keep], tri[keep], bary[keep]
    matt = S["matted"][keep]; tipc = S["tip"][keep]; clump = S["clump"][keep]
    # por hebra
    uv = (m["U"][tri] * bary[:, :, None]).sum(1)
    segs = np.linalg.norm(np.diff(pts, axis=1), axis=2).sum(1)
    d = pts[:, -1] - pts[:, 0]
    d /= np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-12)
    fx = (d * m["T"][tri]).sum(1); fy = (d * m["B"][tri]).sum(1)
    w = 1.0 / np.maximum(m["ratio"][tri], 1e-9)
    ref = length_ref if length_ref else float(np.percentile(segs, 99))
    px = np.clip((uv[:, 0] * res).astype(np.int64), 0, res - 1)
    py = np.clip(((1.0 - uv[:, 1]) * res).astype(np.int64), 0, res - 1)
    lin = py * res + px
    def acc(v):
        return np.bincount(lin, weights=v, minlength=res * res).reshape(res, res)
    cnt = acc(np.ones(len(lin))); sw = acc(w); sfx = acc(fx); sfy = acc(fy); sl = acc(segs)
    smat = acc(matt.astype(np.float64))
    stip = np.stack([acc(tipc[:, i]) for i in range(3)], -1)
    sclump = acc(clump)
    # mascara de islas + raices
    mask = rasterize_mask(m["U"], res, m["good"]) | (cnt > 0)
    mf = mask.astype(np.float64)
    B = lambda a: box_blur(a, blur)
    bm = np.maximum(B(mf), 1e-9); bc = B(cnt); has = bc > 0.5
    safe = np.maximum(bc, 1e-9)
    dens = B(sw) / bm
    p99 = np.percentile(dens[mask & (dens > 0)], 99) if (dens > 0).any() else 1.0
    dens = np.clip(dens / p99, 0, 1) * mask
    flow = np.zeros((res, res, 4))
    flow[..., 0] = np.where(has, B(sfx) / safe, 0) * 0.5 + 0.5
    flow[..., 1] = np.where(has, B(sfy) / safe, 0) * 0.5 + 0.5
    flow[..., 2] = np.where(has, B(smat) / safe, 0)
    flow[..., 3] = np.clip(np.where(has, B(sl) / safe, 0) / ref, 0, 1)
    tipimg = np.where(has[..., None], B(stip) / safe[..., None], 0)
    if tip_encoding == "srgb":
        tipimg = srgb_encode(tipimg)
    tuft = np.where(has, B(sclump) / safe, 0)
    tuft = np.mod(np.rint(tuft) * 0.6180339887, 1.0) * (tuft > 0)
    # padding fuera de las islas (neutro donde no hay datos)
    neutral = np.array([0.5, 0.5, 0, 0])
    flow[~mask] = neutral
    fmap = np.concatenate([flow, dens[..., None], tuft[..., None], tipimg], -1)
    valid = mask.copy()
    fmap_p, valid_p = dilate(fmap, valid, pad)
    flow_o, dens_o, tuft_o, tip_o = fmap_p[..., :4], fmap_p[..., 4], fmap_p[..., 5], fmap_p[..., 6:9]
    os.makedirs(out_dir, exist_ok=True)
    write_png(os.path.join(out_dir, prefix + "_flow.png"), to8(flow_o))
    write_png(os.path.join(out_dir, prefix + "_density.png"),
              to8(np.stack([dens_o, tuft_o, np.zeros_like(dens_o)], -1)))
    write_png(os.path.join(out_dir, prefix + "_tip.png"), to8(tip_o))
    if godot_out:  # copia directa para Godot (sin hoja de vista previa)
        os.makedirs(godot_out, exist_ok=True)
        write_png(os.path.join(godot_out, prefix + "_flow.png"), to8(flow_o))
        write_png(os.path.join(godot_out, prefix + "_density.png"),
                  to8(np.stack([dens_o, tuft_o, np.zeros_like(dens_o)], -1)))
        write_png(os.path.join(godot_out, prefix + "_tip.png"), to8(tip_o))
    stats = dict(strands=int(N), used=int(len(pts)), res=res, length_ref=ref, p99_density_raw=float(p99),
                 mask_cover=float(mask.mean()), strand_texels=float((cnt > 0).mean()),
                 sum_check_pct=100.0 * (sw.sum() / max(w.sum(), 1e-12) - 1.0), uvmap=m["uvname"],
                 matted_strands=int(matt.sum()), seconds=time.time() - t0)
    # control de integracion: la suma de la densidad cruda sin normalizar debe igualar el conteo ponderado
    # ver 'sum_check_pct' (error del rasterizado, esperado 0)
    if sheet:
        h = res
        def rgb(a):
            return np.repeat(a[..., None], 3, -1) if a.ndim == 2 else a
        p_flow = np.stack([flow_o[..., 0], flow_o[..., 1], np.full((h, h), 0.5)], -1)
        panels = [p_flow, rgb(flow_o[..., 3]), rgb(dens_o), rgb(flow_o[..., 2]), tip_o,
                  rgb(np.where(mask, 1.0, 0.0) * 0.8 + valid_p * 0.2)]
        row1 = np.concatenate(panels[:3], 1); row2 = np.concatenate(panels[3:], 1)
        sh = np.concatenate([row1, row2], 0)
        if res > 512:
            f = res // 512
            sh = sh[::f, ::f]
        write_png(os.path.join(out_dir, prefix + "_sheet.png"), to8(sh))
    stats["seconds"] = time.time() - t0
    print("RESULT", {k: (round(v, 4) if isinstance(v, float) else v) for k, v in stats.items()})
    return stats

if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--obj", required=True); ap.add_argument("--res", type=int, default=1024)
    ap.add_argument("--out-dir", required=True); ap.add_argument("--prefix", default="fur")
    ap.add_argument("--uvmap", default=None); ap.add_argument("--pad", type=int, default=6)
    ap.add_argument("--blur", type=int, default=2); ap.add_argument("--length-ref", type=float, default=None)
    ap.add_argument("--tip-encoding", choices=["srgb", "linear"], default="srgb")
    ap.add_argument("--godot-out", default=None, help="carpeta extra (p.ej. game/assets/textures/fur_test) donde se escriben <prefijo>_flow/_density/_tip.png")
    a = ap.parse_args(argv)
    bake_fur(a.obj, a.res, a.out_dir, a.prefix, a.uvmap, a.pad, a.blur, a.length_ref, a.tip_encoding,
             godot_out=a.godot_out)
