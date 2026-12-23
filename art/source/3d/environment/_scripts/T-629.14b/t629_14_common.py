"""T-629.14 (Paco, artista-3d): utilidades comunes de la boca y la rotura del tunel.
Se importa desde los scripts de construccion (blender -b --python). Texturas con numpy (tileables),
materiales Principled con imagenes (viajan en glTF), mallas con bmesh."""
import os
import sys
import math
import random

import bpy
import bmesh
import numpy as np
from mathutils import Vector, noise

ROOT = r"."
TEX = ROOT + "/art/source/2d/textures"
ENVDIR = ROOT + "/art/source/3d/environment"
GLBDIR = ROOT + "/game/assets/models/environment"
PREV = ROOT + "/art/source/3d/_previews"

# ---------------------------------------------------------------- texturas
def _fft_noise(n, beta, seed, aniso=(1.0, 1.0)):
    rng = np.random.default_rng(seed)
    kx = np.fft.fftfreq(n)[None, :] * aniso[0]
    ky = np.fft.fftfreq(n)[:, None] * aniso[1]
    k = np.sqrt(kx * kx + ky * ky)
    k[0, 0] = 1.0
    amp = k ** (-beta / 2.0)
    amp[0, 0] = 0.0
    spec = amp * (rng.normal(size=(n, n)) + 1j * rng.normal(size=(n, n)))
    a = np.real(np.fft.ifft2(spec))
    a -= a.min()
    a /= max(a.max(), 1e-9)
    return a


def _normal_from_height(h, strength):
    gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * strength
    gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * strength
    nz = np.ones_like(h)
    ln = np.sqrt(gx * gx + gy * gy + nz * nz)
    # convencion OpenGL (Y+ arriba en la imagen -> v crece hacia arriba)
    return np.stack([-gx / ln * 0.5 + 0.5, -gy / ln * 0.5 + 0.5, nz / ln * 0.5 + 0.5], -1)


def _save(path, rgb):
    import zlib
    import struct
    a8 = (np.clip(np.nan_to_num(rgb), 0, 1) * 255.0 + 0.5).astype(np.uint8)
    h, w = a8.shape[:2]
    raw = b"".join(b"\x00" + a8[y].tobytes() for y in range(h))

    def chunk(t, d):
        c = struct.pack(">I", len(d)) + t + d
        return c + struct.pack(">I", zlib.crc32(t + d) & 0xFFFFFFFF)

    png = (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 6)) + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)


def hexrgb(h):
    h = h.lstrip("#")
    return np.array([int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4)])


def make_textures(n=1024):
    os.makedirs(TEX, exist_ok=True)
    # ----- tierra humeda: terrones + grano fino + zonas mas mojadas
    big = _fft_noise(n, 2.6, 11)
    mid = _fft_noise(n, 2.0, 12)
    fine = _fft_noise(n, 1.2, 13)
    clump = np.clip((mid - 0.35) * 2.2, 0, 1)
    h = 0.45 * big + 0.35 * clump + 0.20 * fine
    wet = np.clip((_fft_noise(n, 3.0, 14) - 0.5) * 3.0 + 0.5, 0, 1)
    dark, light = hexrgb("#1F1610"), hexrgb("#4A3626")
    t = np.clip(h * 1.15 - 0.1, 0, 1)[..., None]
    alb = dark + (light - dark) * t
    alb = alb * (1.0 - 0.35 * wet[..., None]) * (0.9 + 0.2 * fine[..., None])
    # guijarros claros sueltos
    rng = np.random.default_rng(5)
    for _ in range(26):
        cx, cy = rng.integers(0, n, 2)
        r = int(rng.integers(3, 9))
        yy, xx = np.ogrid[-r:r + 1, -r:r + 1]
        m = (xx * xx + yy * yy <= r * r)
        ys = (np.arange(-r, r + 1) + cy) % n
        xs = (np.arange(-r, r + 1) + cx) % n
        sub = alb[np.ix_(ys, xs)]
        sub[m] = hexrgb("#6B5C4C") * (0.8 + 0.4 * rng.random())
        alb[np.ix_(ys, xs)] = sub
        h[np.ix_(ys, xs)] = np.where(m, h[np.ix_(ys, xs)] + 0.25, h[np.ix_(ys, xs)])
    _save(TEX + "/burrow_soil_albedo.png", alb)
    _save(TEX + "/burrow_soil_normal.png", _normal_from_height(h, 9.0))
    rough = np.clip(0.93 - 0.28 * wet - 0.05 * fine, 0, 1)
    _save(TEX + "/burrow_soil_rough.png", np.repeat(rough[..., None], 3, -1))

    # ----- madera: veta a lo largo de U (x). Estiramos el ruido en u.
    def grain(seed):
        g1 = _fft_noise(n, 3.2, seed, aniso=(0.06, 1.0))
        g2 = _fft_noise(n, 2.0, seed + 1, aniso=(0.12, 1.0))
        g3 = _fft_noise(n, 1.6, seed + 2, aniso=(0.25, 1.0))
        rings = 0.5 + 0.5 * np.sin(g1 * 38.0)
        return 0.5 * g2 + 0.25 * g3 + 0.25 * rings, g1

    gA, g1 = grain(30)
    hgt = gA
    for name, hexc in (("oak", "#4A3A2C"), ("walnut", "#3B2A1F")):
        base = hexrgb(hexc)
        a = base * (0.62 + 0.8 * gA[..., None])
        # poros oscuros y desgaste claro
        pores = np.clip((_fft_noise(n, 1.0, 40, aniso=(0.1, 1.0)) - 0.8) * 5, 0, 1)
        a = a * (1 - 0.35 * pores[..., None])
        _save(TEX + "/breach_wood_%s_albedo.png" % name, a)
    _save(TEX + "/breach_wood_normal.png", _normal_from_height(hgt, 5.0))
    r = np.clip(0.52 + 0.25 * gA, 0, 1)
    _save(TEX + "/breach_wood_rough.png", np.repeat(r[..., None], 3, -1))

    # ----- madera partida: fibra clara, muy estirada
    f1 = _fft_noise(n, 2.4, 50, aniso=(0.03, 1.0))
    f2 = _fft_noise(n, 1.5, 51, aniso=(0.06, 1.0))
    fib = 0.6 * f1 + 0.4 * f2
    lo, hi = hexrgb("#5A4128"), hexrgb("#A88858")
    a = lo + (hi - lo) * np.clip(fib * 1.3 - 0.12, 0, 1)[..., None]
    _save(TEX + "/breach_split_albedo.png", a)
    _save(TEX + "/breach_split_normal.png", _normal_from_height(fib, 11.0))
    _save(TEX + "/breach_split_rough.png", np.repeat(np.full((n, n, 1), 0.85, np.float32), 3, -1))


# ---------------------------------------------------------------- materiales
def _img(path, nonc=False):
    im = bpy.data.images.load(path, check_existing=True)
    if nonc:
        im.colorspace_settings.name = "Non-Color"
    return im


def mat_tex(name, alb, nrm, rough, metal=0.0, nstrength=1.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        if n.type != "OUTPUT_MATERIAL":
            nt.nodes.remove(n)
    out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
    b = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(b.outputs["BSDF"], out.inputs["Surface"])
    ta = nt.nodes.new("ShaderNodeTexImage")
    ta.image = _img(alb)
    nt.links.new(ta.outputs["Color"], b.inputs["Base Color"])
    tr = nt.nodes.new("ShaderNodeTexImage")
    tr.image = _img(rough, True)
    nt.links.new(tr.outputs["Color"], b.inputs["Roughness"])
    tn = nt.nodes.new("ShaderNodeTexImage")
    tn.image = _img(nrm, True)
    nm = nt.nodes.new("ShaderNodeNormalMap")
    nm.inputs["Strength"].default_value = nstrength
    nt.links.new(tn.outputs["Color"], nm.inputs["Color"])
    nt.links.new(nm.outputs["Normal"], b.inputs["Normal"])
    b.inputs["Metallic"].default_value = metal
    return m


def mat_flat(name, hexc, rough, metal=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    c = hexrgb(hexc)
    # el color hex es sRGB: Blender espera lineal
    lin = [(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4) for x in c]
    b.inputs["Base Color"].default_value = (lin[0], lin[1], lin[2], 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    return m


def make_materials():
    d = {}
    d["soil"] = mat_tex("burrow_soil", TEX + "/burrow_soil_albedo.png", TEX + "/burrow_soil_normal.png",
                        TEX + "/burrow_soil_rough.png", nstrength=1.2)
    d["oak"] = mat_tex("breach_wood_oak", TEX + "/breach_wood_oak_albedo.png", TEX + "/breach_wood_normal.png",
                       TEX + "/breach_wood_rough.png")
    d["walnut"] = mat_tex("breach_wood_walnut", TEX + "/breach_wood_walnut_albedo.png",
                          TEX + "/breach_wood_normal.png", TEX + "/breach_wood_rough.png")
    d["split"] = mat_tex("breach_wood_split", TEX + "/breach_split_albedo.png", TEX + "/breach_split_normal.png",
                         TEX + "/breach_split_rough.png", nstrength=1.4)
    d["brass"] = mat_flat("burrow_brass", "#6F5E3C", 0.5, 0.85)
    d["black"] = mat_flat("tunnel_black", "#030303", 1.0, 0.0)
    d["nail"] = mat_flat("breach_nail_rust", "#6B3A1F", 0.7, 0.6)
    return d


# ---------------------------------------------------------------- mallas
def new_obj(bm, name, mats, collection=None, uv=None):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for m in mats:
        me.materials.append(m)
    me.validate()
    ob = bpy.data.objects.new(name, me)
    (collection or bpy.context.scene.collection).objects.link(ob)
    return ob


def uv_world(bm, scale=0.25, mode="tri"):
    """UV por proyeccion. tri: triplanar por cara (eje dominante). wood: u=x (veta), v=y o z."""
    uvl = bm.loops.layers.uv.verify()
    for f in bm.faces:
        nrm = f.normal
        ax = max(range(3), key=lambda i: abs(nrm[i]))
        for l in f.loops:
            p = l.vert.co
            if mode == "wood":
                u = p.x / scale
                v = (p.y if ax == 2 else p.z) / (scale * 0.5)
                if ax == 0:
                    u = p.y / scale
            elif ax == 2:
                u, v = p.x / scale, p.y / scale
            elif ax == 1:
                u, v = p.x / scale, p.z / scale
            else:
                u, v = p.y / scale, p.z / scale
            l[uvl].uv = (u, v)


def fbm3(p, seed_off=0.0, octaves=4):
    return noise.fractal(Vector((p[0] + seed_off, p[1] + seed_off * 0.7, p[2] + seed_off * 0.3)), 0.6, 2.1, octaves, noise_basis="PERLIN_NEW") if False else noise.fractal(Vector((p[0] + seed_off, p[1] + seed_off * 0.7, p[2] + seed_off * 0.3)), 0.6, 2.1, octaves)


def smooth(a, b, x):
    t = max(0.0, min(1.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def export_selected(glb, names):
    os.makedirs(os.path.dirname(glb), exist_ok=True)
    for o in bpy.context.scene.objects:
        o.select_set(o.name in names)
    bpy.context.view_layer.objects.active = bpy.data.objects[names[0]]
    props = dict(use_selection=True, filepath=glb, export_format="GLB", export_yup=True, export_apply=True,
                 use_visible=False, export_animations=False, export_cameras=False, export_lights=False,
                 export_materials="EXPORT", export_vertex_color="ACTIVE")
    valid = bpy.ops.export_scene.gltf.get_rna_type().properties.keys()
    bpy.ops.export_scene.gltf(**{k: v for k, v in props.items() if k in valid})


def tri_count(objs):
    dg = bpy.context.evaluated_depsgraph_get()
    t = 0
    for o in objs:
        if o.type != "MESH":
            continue
        me = o.evaluated_get(dg).to_mesh()
        t += sum(len(p.vertices) - 2 for p in me.polygons)
        o.evaluated_get(dg).to_mesh_clear()
    return t
