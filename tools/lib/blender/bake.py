"""Horneado Cycles reutilizable (T-227, base: T-223). Blender 5.x, usar con `blender.exe -b --python`.

    exec(open(r"./tools/lib/blender/bake.py", encoding="utf-8").read())
    r = bake_maps(low, high, r"C:/out", "orox", maps=("NORMAL", "AO"), size=2048)

Devuelve {mapa: {"path", "covered", "mean", "std", "md5"}}. Normal y AO miden solo texels cubiertos.
Con curvature=True anade "CURVATURE" (<name>_curvature.png, gris 0,5 = plano, >0,5 convexo, <0,5 concavo).
"""
import bpy, os, hashlib

_NODE_PREFIX = "BAKE_TEX_"


def _stats(img):
    import numpy as np
    px = np.array(img.pixels[:], dtype=np.float32).reshape(-1, 4)[:, :3]
    cov = px.sum(axis=1) > 0
    m = px[cov] if cov.any() else px
    return {"covered": float(cov.mean()), "mean": m.mean(axis=0).round(4).tolist(),
            "std": m.std(axis=0).round(4).tolist(), "md5": hashlib.md5(px.tobytes()).hexdigest()}


def bake_maps(low, high, out_dir, name, maps=("NORMAL", "AO"), size=1024, cage_extrusion=0.15,
              ao_distance=0.5, margin=16, samples=32, device="CPU", curvature=False, curvature_blur=1.0):
    """Hornea `high` -> UV de `low` (selected-to-active con cage). Un PNG por mapa: <out_dir>/<name>_<normal|ao>.png.

    - NORMAL: espacio TANGENT. AO: distancia en scene.world.light_settings.distance (ao_distance).
    - Imagen Non-Color, margin_type EXTEND, ruta absoluta (una relativa da "Could not write image").
    - Reentrante: reutiliza/elimina los nodos BAKE_TEX_* del material, no duplica; low sin material -> crea uno.
    - curvature=True (T-237): mapa de curvatura derivado de la normal TANGENT horneada (no hornea nada mas):
      div(n.xy) en espacio UV = -laplaciano(altura), +convexo / -concavo; blur gaussiano `curvature_blur` texels
      (0 = sin blur), normalizado por el percentil 99 de |c| en texels cubiertos -> 0,5 + 0,5*c. Si NORMAL no esta en
      `maps` se hornea igualmente, pero solo se guarda/devuelve CURVATURE. Escala relativa por malla (no absoluta).
      Mide a lo largo de U/V: con texel density muy anisotropa o islas muy troceadas sale ruido en las costuras.
    - `low` necesita UV; high puede llevar modificadores (se evaluan al hornear).
    """
    sc = bpy.context.scene
    vl = bpy.context.view_layer
    out_dir = os.path.abspath(out_dir)
    os.makedirs(out_dir, exist_ok=True)
    sc.render.engine = 'CYCLES'
    sc.cycles.device = device
    sc.cycles.samples = samples
    if sc.world is None:
        sc.world = bpy.data.worlds.new("bake_world")
    sc.world.light_settings.distance = ao_distance
    if not low.data.materials:
        low.data.materials.append(bpy.data.materials.new(f"{name}_bakemat"))
    mat = low.active_material or low.data.materials[0]
    mat.use_nodes = True
    nt = mat.node_tree
    for n in [n for n in nt.nodes if n.name.startswith(_NODE_PREFIX)]:
        nt.nodes.remove(n)
    res = {}
    want_curv = bool(curvature)
    bake_list = list(maps)
    if want_curv and "NORMAL" not in bake_list:
        bake_list.insert(0, "NORMAL")
    normal_px = None
    for kind in bake_list:
        key = kind.lower()
        iname = f"{name}_{key}"
        old = bpy.data.images.get(iname)
        if old:
            bpy.data.images.remove(old)
        img = bpy.data.images.new(iname, size, size, alpha=False)
        img.colorspace_settings.name = 'Non-Color'
        node = nt.nodes.new('ShaderNodeTexImage')
        node.name = _NODE_PREFIX + kind
        node.image = img
        for n in nt.nodes:
            n.select = False
        nt.nodes.active = node
        node.select = True
        for o in bpy.data.objects:
            o.select_set(False)
        high.hide_render = False
        high.hide_set(False)
        high.select_set(True)
        low.select_set(True)
        vl.objects.active = low
        kw = dict(type=kind, use_clear=True, margin=margin, margin_type='EXTEND',
                  use_selected_to_active=True, use_cage=True, cage_extrusion=cage_extrusion)
        if kind == 'NORMAL':
            kw["normal_space"] = 'TANGENT'
        bpy.ops.object.bake(**kw)
        if kind == 'NORMAL' and want_curv:
            import numpy as np
            normal_px = np.array(img.pixels[:], dtype=np.float32).reshape(img.size[1], img.size[0], 4)[..., :3].copy()
        if kind in maps:
            path = os.path.join(out_dir, f"{iname}.png")
            img.filepath_raw = path
            img.file_format = 'PNG'
            img.save()
            res[kind] = {"path": path, **_stats(img)}
        nt.nodes.remove(node)
    if want_curv:
        res["CURVATURE"] = _curvature_map(normal_px, out_dir, f"{name}_curvature", curvature_blur)
    return res


def _blur(a, s):
    import numpy as np
    if s <= 0:
        return a
    r = max(1, int(round(3 * s)))
    k = np.exp(-0.5 * (np.arange(-r, r + 1) / s) ** 2)
    k /= k.sum()
    for ax in (0, 1):
        p = np.pad(a, [(r, r) if i == ax else (0, 0) for i in range(a.ndim)], mode="edge")
        a = sum(k[i] * np.take(p, range(i, i + a.shape[ax]), axis=ax) for i in range(2 * r + 1))
    return a


def _curvature_map(npx, out_dir, iname, blur):
    """Curvatura desde la normal tangente: c = d(nx)/du + d(ny)/dv (filas Blender: v crece con el indice)."""
    import numpy as np
    cov = npx.sum(axis=2) > 0
    n = npx * 2.0 - 1.0
    n[~cov] = 0.0
    c = np.gradient(n[..., 0], axis=1) + np.gradient(n[..., 1], axis=0)
    c = _blur(c, blur)
    c[~cov] = 0.0
    scale = float(np.percentile(np.abs(c[cov]), 99)) if cov.any() else 0.0
    c = np.clip(c / scale, -1, 1) if scale > 1e-12 else np.zeros_like(c)
    g = np.where(cov, 0.5 + 0.5 * c, 0.5).astype(np.float32)
    h, w = g.shape
    img = bpy.data.images.get(iname)
    if img:
        bpy.data.images.remove(img)
    img = bpy.data.images.new(iname, w, h, alpha=False)
    img.colorspace_settings.name = 'Non-Color'
    rgba = np.empty((h, w, 4), dtype=np.float32)
    rgba[..., :3] = g[..., None]
    rgba[..., 3] = 1.0
    img.pixels.foreach_set(rgba.ravel())
    path = os.path.join(out_dir, f"{iname}.png")
    img.filepath_raw = path
    img.file_format = 'PNG'
    img.save()
    m = g[cov] if cov.any() else g.ravel()
    return {"path": path, "covered": float(cov.mean()), "mean": [round(float(m.mean()), 4)] * 3,
            "std": [round(float(m.std()), 4)] * 3, "md5": hashlib.md5(g.tobytes()).hexdigest(),
            "scale_p99": scale}
