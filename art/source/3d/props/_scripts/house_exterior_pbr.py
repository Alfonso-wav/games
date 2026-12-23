"""T-628.3d - UVs en metros + materiales PBR (albedo/normal/ORM) para house_exterior.blend y export a .glb.

Blender SIN interfaz (relanzable: la clave del material sale del NOMBRE DEL OBJETO, no del material que lleve):
  PBR_SAVE=1 "C:/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b <house_exterior.blend> --python house_exterior_pbr.py
  Variables: EXT_OUT = carpeta de salida (por defecto Temp\\paco_t3d\\out): deja ahi house_exterior_new.glb (y el .blend si PBR_SAVE=1)
  (antes, con el python de sistema: python exterior_textures.py   para regenerar los sets nuevos del exterior)

Sets: los NUEVOS (slate, brick, stone, clap, clap_rot, mud, ground, patina) salen de steampunk/exterior/ ; los que ya existian del
interior (oak, walnut, burnt, brass, copper, iron, rust, soot, stain, bone, cloth, leatherb) se LEEN de steampunk/ sin tocarlos.
Sin textura (`flat_*`): glass, gas, fire, water, dial, win_dim, win_lit (emision y transparencia del brief).
UVs (todas en metros, densidad = tile_m de cada set):
  - veta (clap, clap_rot, oak, walnut, burnt): U a lo largo del eje principal (PCA) de cada pieza suelta, proyectado en el plano de la cara;
    desplazamiento aleatorio por pieza (hash de su centroide: reproducible).
  - pizarra (slate*): U horizontal en el plano de la cara, V por la pendiente; desplazamiento aleatorio por pieza.
  - terreno (terrain, dirt): planta (x, y) con deformacion suave de UV (senos largos) + color de vertice COLOR_0 de baja frecuencia.
  - resto (metales, ladrillo, piedra, pátina, hollin...): proyeccion cubica en coordenadas de mundo (puerta: locales de Door_Main).
"""
import bpy
import bmesh
import os
import sys
import json
import math
import hashlib
from mathutils import Vector
import numpy as np

ROOT = '.'
TEXD = ROOT + '/art/source/2d/textures/steampunk'
EXTD = TEXD + '/exterior'
OUTD = os.environ.get('EXT_OUT', 'C:/Users/usuario/AppData/Local/Temp/paco_t3d/out').replace('\\', '/')
os.makedirs(OUTD, exist_ok=True)
TMP = OUTD + '/house_exterior_new.glb'

STATS = json.load(open(TEXD + '/sets_stats.json'))
STATS.update(json.load(open(EXTD + '/sets_stats.json')))
NEW_SETS = {'slate', 'slate_b', 'slate_c', 'brick', 'stone', 'clap', 'clap_rot', 'mud', 'ground', 'patina', 'oak_ext', 'oak_door'}
OLD_SETS = {'oak', 'walnut', 'burnt', 'brass', 'copper', 'iron', 'rust', 'soot', 'stain', 'bone', 'cloth', 'leatherb'}
# clave de objeto -> set de textura
KEYMAP = {'stone2': 'stone', 'dirt': 'mud', 'terrain': 'ground'}
FLAT_KEYS = ('glass', 'gas', 'fire', 'water', 'dial', 'win_dim', 'win_lit')
SKIP = ('fogvol', 'steam')            # no se exportan (no estaban en el .glb de partida)
GRAIN = {'clap', 'clap_rot', 'oak_ext', 'walnut', 'burnt'}
SLATE = {'slate', 'slate_b', 'slate_c'}
TERRAIN = {'mud', 'ground'}
METAL = {'brass', 'copper', 'iron', 'rust'}
NO_OFFSET = {'brick'}                  # mortero continuo: sin desplazamiento por pieza
CAP_PX = {'oak': 1024}                 # el roble del interior es de 2048 px; en el exterior solo es puerta y remates
SHARED_NM = {'slate_b': 'slate', 'slate_c': 'slate'}   # variantes de color: normal y ORM de la pizarra


def hexc(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    c = [x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c]
    return (c[0], c[1], c[2], 1)


def objkey(ob):
    return ob.name.split('.')[0]


def setname(ob):
    """3h: el roble del exterior tiene sus propios sets (oscuros y grises): la hoja de la puerta (hija de Door_Main) lleva `oak_door`
    (textura no repetida con tablones, barro en el pie y grasa en el pomo) y el resto (porche, viga) `oak_ext`. El `oak` del interior no se usa aqui."""
    k = objkey(ob)
    if k == 'oak':
        return 'oak_door' if (ob.parent is not None and ob.parent.name == 'Door_Main') else 'oak_ext'
    return KEYMAP.get(k, k)


# ---------------------------------------------------------------- materiales
_gltf_group = None


def occlusion_group():
    global _gltf_group
    if _gltf_group is None:
        g = bpy.data.node_groups.get('glTF Material Output')
        if g is None:
            g = bpy.data.node_groups.new('glTF Material Output', 'ShaderNodeTree')
            g.interface.new_socket('Occlusion', in_out='INPUT', socket_type='NodeSocketFloat')
        _gltf_group = g
    return _gltf_group


def img(path, cs, name):
    im = bpy.data.images.get(name)
    if im is None:
        im = bpy.data.images.load(path)
        im.name = name
    else:
        im.filepath = path
        im.reload()
    im.colorspace_settings.name = cs
    cap = CAP_PX.get(name.split('_')[0] if name.rsplit('_', 1)[0] in CAP_PX else name, 0)
    if cap and im.size[0] > cap:       # solo en memoria (el fichero de origen no se toca): el .glb se queda bajo el limite
        im.scale(cap, cap)
    return im


def set_paths(s):
    """(albedo jpg, normal jpg, orm png) del set."""
    d = EXTD if s in NEW_SETS else TEXD
    nm = SHARED_NM.get(s, s)
    dn = EXTD if nm in NEW_SETS else TEXD
    return (d + '/_glb/' + s + '_albedo.jpg', dn + '/_glb/' + nm + '_normal.jpg', dn + '/' + nm + '_orm.png', nm)


def _retira(nombre):
    """Reentrancia: si el .blend ya trae el material de una pasada anterior, se renombra para que el nuevo conserve el nombre exacto (el viejo se borra al final por no tener usuarios)."""
    v = bpy.data.materials.get(nombre)
    if v:
        v.name = 'viejo_' + nombre


def pbr_material(s, vcol=False):
    _retira('pbr_' + s)
    m = bpy.data.materials.new('pbr_' + s)
    m.use_nodes = True
    nt = m.node_tree
    bs = [n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'][0]
    pa, pn, po, nm = set_paths(s)
    ta = nt.nodes.new('ShaderNodeTexImage')
    ta.image = img(pa, 'sRGB', s + '_albedo')
    tn = nt.nodes.new('ShaderNodeTexImage')
    tn.image = img(pn, 'Non-Color', nm + '_normal')
    to = nt.nodes.new('ShaderNodeTexImage')
    to.image = img(po, 'Non-Color', nm + '_orm')
    for t in (ta, tn, to):
        t.interpolation = 'Linear'
        t.extension = 'REPEAT'
    nmn = nt.nodes.new('ShaderNodeNormalMap')
    nmn.space = 'TANGENT'
    nmn.inputs['Strength'].default_value = 1.0
    sep = nt.nodes.new('ShaderNodeSeparateColor')
    L = nt.links.new
    if vcol:   # color de vertice de baja frecuencia x albedo (rompe la repeticion del terreno)
        va = nt.nodes.new('ShaderNodeVertexColor')
        va.layer_name = 'Color'
        mx = nt.nodes.new('ShaderNodeMix')
        mx.data_type = 'RGBA'
        mx.blend_type = 'MULTIPLY'
        mx.inputs[0].default_value = 1.0
        L(ta.outputs['Color'], mx.inputs[6])
        L(va.outputs['Color'], mx.inputs[7])
        L(mx.outputs[2], bs.inputs['Base Color'])
    else:
        L(ta.outputs['Color'], bs.inputs['Base Color'])
    L(tn.outputs['Color'], nmn.inputs['Color'])
    L(nmn.outputs['Normal'], bs.inputs['Normal'])
    L(to.outputs['Color'], sep.inputs['Color'])
    L(sep.outputs['Green'], bs.inputs['Roughness'])
    L(sep.outputs['Blue'], bs.inputs['Metallic'])
    gn = nt.nodes.new('ShaderNodeGroup')
    gn.node_tree = occlusion_group()
    L(sep.outputs['Red'], gn.inputs['Occlusion'])
    return m


def flat_material(key):
    """Mismos valores que el .glb de partida (flat_win_*, flat_gas, flat_fire con emision 8; flat_glass alfa .18)."""
    _retira('flat_' + key)
    nm = bpy.data.materials.new('flat_' + key)
    nm.use_nodes = True
    b = [n for n in nm.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'][0]
    if key == 'glass':
        b.inputs['Base Color'].default_value = hexc('3A3A3A')
        b.inputs['Alpha'].default_value = .18
        b.inputs['Roughness'].default_value = .8
        for attr, val in (('surface_render_method', 'BLENDED'), ('blend_method', 'BLEND')):
            try:
                setattr(nm, attr, val)
            except Exception:
                pass
    elif key in ('gas', 'fire', 'win_dim', 'win_lit'):
        b.inputs['Base Color'].default_value = hexc('3A3A3A')
        b.inputs['Roughness'].default_value = .8
        b.inputs['Emission Color'].default_value = hexc('FF6A1F' if key == 'fire' else 'FF9A45')
        b.inputs['Emission Strength'].default_value = 8.0
    elif key == 'water':
        b.inputs['Base Color'].default_value = hexc('070A0D')
        b.inputs['Roughness'].default_value = .05
    elif key == 'dial':
        b.inputs['Base Color'].default_value = hexc('D9B27A')
        b.inputs['Roughness'].default_value = .6
    return nm


# ---------------------------------------------------------------- UVs
def root_of(ob):
    while ob.parent:
        ob = ob.parent
    return ob


def hash01(s):
    h = int(hashlib.md5(s.encode()).hexdigest()[:8], 16)
    return ((h & 0xFFFF) / 65535.0, ((h >> 16) & 0xFFFF) / 65535.0)


def terrain_warp(x, y, amp, seed):
    """Deformacion suave del dominio UV (metros): senos de 40-120 m. Rompe la rejilla del tile sin textura gigante."""
    r = hash01('warp' + seed)
    p = [r[0] * 6.28, r[1] * 6.28]
    dx = amp * (math.sin(6.283 * x / 83.0 + 0.6 * math.sin(6.283 * y / 117.0) + p[0]) +
                0.6 * math.sin(6.283 * (x + y) / 47.0 + p[1]))
    dy = amp * (math.sin(6.283 * y / 71.0 + 0.6 * math.sin(6.283 * x / 101.0) + p[1]) +
                0.6 * math.sin(6.283 * (x - y) / 53.0 + p[0]))
    return dx, dy


def terrain_color(x, y):
    """COLOR_0: baja frecuencia (25-150 m), 0.78-1.0 con leve deriva calida/fria."""
    v = (math.sin(6.283 * x / 61.0 + 1.3) * math.sin(6.283 * y / 77.0 + 0.4) + 0.6 * math.sin(6.283 * (x + 0.7 * y) / 139.0) +
         0.4 * math.sin(6.283 * (x - 1.3 * y) / 29.0 + 2.0)) / 2.0         # ~ -1..1
    t = max(-1.0, min(1.0, v))
    lum = 0.89 + 0.11 * t
    wr = 0.04 * math.sin(6.283 * (x * 0.6 + y) / 97.0 + 0.9)
    return (min(1.0, lum * (1 + wr)), lum, min(1.0, lum * (1 - wr)), 1.0)


def assign_uvs(ob, s):
    """s: nombre del set de textura. Devuelve lista de razones de estiramiento (UV*tile^2 / area 3D) por cara."""
    if ob.data.users > 1:
        ob.data = ob.data.copy()
    me = ob.data
    root = root_of(ob)
    M = (root.matrix_world.inverted() @ ob.matrix_world) if root is not ob else ob.matrix_world
    M3 = M.to_3x3()
    tile = STATS[s]['tile_m']
    bm = bmesh.new()
    bm.from_mesh(me)
    for l in list(bm.loops.layers.uv):
        bm.loops.layers.uv.remove(l)
    for l in list(bm.loops.layers.float_color):
        bm.loops.layers.float_color.remove(l)
    uvl = bm.loops.layers.uv.new('UVMap')
    bm.faces.ensure_lookup_table()
    bm.verts.ensure_lookup_table()
    # piezas sueltas (componentes conexos por caras)
    comp = {}
    cinfo = []
    for f0 in bm.faces:
        if f0.index in comp:
            continue
        cid = len(cinfo)
        comp[f0.index] = cid
        st, vs = [f0], set()
        while st:
            f1 = st.pop()
            vs.update(v.index for v in f1.verts)
            for e in f1.edges:
                for f2 in e.link_faces:
                    if f2.index not in comp:
                        comp[f2.index] = cid
                        st.append(f2)
        pts = np.array([tuple(M @ bm.verts[i].co) for i in vs])
        cen = pts.mean(axis=0)
        ext = pts.max(axis=0) - pts.min(axis=0)
        # eje principal (PCA); signo canonico: la componente mayor en valor absoluto, positiva
        ax = Vector((1, 0, 0))
        if len(pts) >= 3:
            c = np.cov((pts - cen).T)
            w, v = np.linalg.eigh(c)
            e = v[:, int(np.argmax(w))]
            if e[int(np.argmax(np.abs(e)))] < 0:
                e = -e
            ax = Vector((float(e[0]), float(e[1]), float(e[2])))
        off = (0.0, 0.0) if s in NO_OFFSET else hash01(ob.name + s + '%.3f,%.3f,%.3f' % tuple(cen))
        cinfo.append((ax, ext, off))
    Z = Vector((0, 0, 1))
    for f in bm.faces:
        ax, ext, off = cinfo[comp[f.index]]
        n = (M3 @ f.normal).normalized()
        if s in GRAIN:
            g = ax - n * ax.dot(n)
            if g.length < 0.2:     # testa o cara casi perpendicular al eje: usa el eje del mundo mas alineado con el plano
                cand = [Vector(a) for a in ((1, 0, 0), (0, 1, 0), (0, 0, 1))]
                cand = [c - n * c.dot(n) for c in cand]
                g = max(cand, key=lambda c: c.length)
            g.normalize()
            vd = n.cross(g)
            for lp in f.loops:
                p = M @ lp.vert.co
                lp[uvl].uv = (p.dot(g) / tile + off[0], p.dot(vd) / tile + off[1])
        elif s == 'oak_door':          # proyeccion plana en el marco local de la hoja: U = altura, V = ancho desde la bisagra (sin desplazamiento)
            a = max(range(3), key=lambda i: abs(n[i]))
            for lp in f.loops:
                p = M @ lp.vert.co
                lp[uvl].uv = (p.z / tile, p.x / tile) if a != 2 else (p.y / tile, p.x / tile)
        elif s in SLATE:
            if abs(n.z) > 0.985:
                h, sl = Vector((1, 0, 0)), Vector((0, 1, 0))
            else:
                h = n.cross(Z).normalized()
                sl = h.cross(n).normalized()          # hacia arriba por la pendiente
            for lp in f.loops:
                p = M @ lp.vert.co
                lp[uvl].uv = (p.dot(h) / tile + off[0], p.dot(sl) / tile + off[1])
        elif s in TERRAIN:
            amp = 1.5 if s == 'ground' else 0.8
            for lp in f.loops:
                p = M @ lp.vert.co
                dx, dy = terrain_warp(p.x, p.y, amp, s)
                lp[uvl].uv = ((p.x + dx) / tile, (p.y + dy) / tile)
        else:                                          # proyeccion cubica
            a = max(range(3), key=lambda i: abs(n[i]))
            inpl = [i for i in range(3) if i != a]
            if s in METAL:
                inpl.sort(key=lambda i: -ext[i])       # U a lo largo de la dimension mayor de la pieza
            else:
                inpl.sort(key=lambda i: (i == 2))      # horizontal / vertical (z = V)
                if a == 2:
                    inpl = [0, 1]
            for lp in f.loops:
                p = M @ lp.vert.co
                lp[uvl].uv = (p[inpl[0]] / tile + off[0], p[inpl[1]] / tile + off[1])
    ratios = []
    for f in bm.faces:
        a3 = f.calc_area()
        if a3 < 1e-8:
            continue
        uv = [lp[uvl].uv for lp in f.loops]
        a2 = 0.5 * abs(sum(uv[i].x * uv[(i + 1) % len(uv)].y - uv[(i + 1) % len(uv)].x * uv[i].y for i in range(len(uv))))
        ratios.append((a2 * tile * tile / a3, a3))
    ng = [f for f in bm.faces if len(f.verts) > 4]     # tangentes: Blender solo las calcula en tris y quads
    if ng:
        bmesh.ops.triangulate(bm, faces=ng)
    if s in TERRAIN:                                    # COLOR_0 de baja frecuencia (por vertice)
        cl = bm.loops.layers.float_color.new('Color')
        for f in bm.faces:
            for lp in f.loops:
                p = M @ lp.vert.co
                lp[cl] = terrain_color(p.x, p.y)
    bm.to_mesh(me)
    bm.free()
    return ratios


# ---------------------------------------------------------------- proceso
def main():
    meshes = [o for o in bpy.data.objects if o.type == 'MESH' and not o.name.startswith(SKIP)]
    mats = {}
    report = {}
    for ob in sorted(meshes, key=lambda o: o.name):
        k = objkey(ob)
        s = setname(ob)
        if k in FLAT_KEYS:
            if k not in mats:
                mats[k] = flat_material(k)
            mat = mats[k]
            ratios = []
        else:
            if s not in STATS:
                raise SystemExit('Sin set de textura para ' + ob.name)
            if s not in mats:
                mats[s] = pbr_material(s, vcol=(s in TERRAIN))
            mat = mats[s]
            ratios = assign_uvs(ob, s)
        ob.data.materials.clear()
        ob.data.materials.append(mat)
        if ratios:
            r = np.array([x[0] for x in ratios])
            w = np.array([x[1] for x in ratios])
            o = np.argsort(r)
            cw = np.cumsum(w[o]) / w.sum()
            pct = lambda q: float(r[o][min(np.searchsorted(cw, q), len(r) - 1)])
            report[ob.name] = dict(set=s, faces=len(r), p05=round(pct(0.05), 3), p50=round(pct(0.5), 3), p95=round(pct(0.95), 3))
    for m in list(bpy.data.materials):   # reentrancia: fuera los materiales sin uso (los del .blend de partida o de pasadas anteriores)
        if m.users == 0:
            bpy.data.materials.remove(m)
    for im in list(bpy.data.images):
        if im.users == 0:
            bpy.data.images.remove(im)
    json.dump(report, open(OUTD + '/uv_stretch.json', 'w'), indent=1)
    # exportar solo mallas + empties (puerta y fuentes de vapor); sin luces, camaras, vapor ni niebla
    for o in bpy.data.objects:
        o.select_set(False)
    n_sel = 0
    for o in bpy.data.objects:
        if (o.type == 'MESH' and not o.name.startswith(SKIP)) or (o.type == 'EMPTY' and (o.name == 'Door_Main' or o.name.startswith('Source_'))):
            o.select_set(True)
            n_sel += 1
    print('EXPORT objetos', n_sel)
    kw = dict(filepath=TMP, export_format='GLB', use_selection=True, export_apply=True, export_yup=True, export_lights=False,
              export_cameras=False, export_tangents=True, export_image_format=os.environ.get('EXT_IMG', 'JPEG'), export_jpeg_quality=int(os.environ.get('EXT_Q', '86')), export_extras=True)
    try:
        bpy.ops.export_scene.gltf(export_vertex_color='MATERIAL', **kw)
    except TypeError:
        bpy.ops.export_scene.gltf(**kw)
    print('GLB', TMP, os.path.getsize(TMP))
    if os.environ.get('PBR_SAVE') == '1':
        bpy.ops.wm.save_as_mainfile(filepath=OUTD + '/house_exterior.blend', copy=True)
        print('BLEND', OUTD + '/house_exterior.blend')


main()
