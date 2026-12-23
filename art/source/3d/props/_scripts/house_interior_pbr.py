"""T-628.3c/3f - UVs en metros + materiales PBR (albedo/normal/ORM) para house_interior.blend y export a .glb.

Blender SIN interfaz (T-628.3f, relanzable sobre el .blend ya procesado):
  PBR_SAVE=1 "C:/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b --python house_interior_pbr.py -- all
  (antes, con el python de sistema: python steampunk_textures.py   para regenerar las texturas)
  Salida: .glb TEMPORAL en _previews/T-628/_t3f/house_interior_new.glb; el definitivo se sustituye a mano tras comprobarlo.
  T-628.3f: veta por COMPONENTE CONEXO (no por objeto), almohadas de lino (ranura pbr_linen en bone.003),
  separacion de caras coplanares (5 del encargo + solapes de marcos), materiales viejos renombrados zz_ para que sea reentrante.
Las texturas salen de steampunk_textures.py (python de sistema). Aqui:
  1. UVs por proyeccion cubica en metros (cascara = coordenadas de mundo; mueble = coordenadas locales de su empty).
     Maderas: la veta va por U, a lo largo de la dimension mayor del objeto.
  2. Materiales `pbr_<set>` (Principled + albedo + normal + ORM; oclusion via grupo «glTF Material Output»).
     glass/mirror/filament/gas se quedan sin textura (`flat_*`): son vidrio y emisivos que el brief pide conmutables.
  3. Guarda el .blend y exporta a un .glb TEMPORAL; la sustitucion del definitivo la hace `finish` (variable PBR_FINISH=1).
"""
import bpy
import bmesh
import os
import sys
import json
import math
import hashlib
import shutil
from mathutils import Vector

ROOT = '.'
BLEND = ROOT + '/art/source/3d/rooms/steampunk/house_interior.blend'
TEXD = ROOT + '/art/source/2d/textures/steampunk'
GLB = ROOT + '/game/assets/models/rooms/house_interior.glb'
TMPD = ROOT + '/art/source/3d/_previews/T-628/_t3f'
TMP = TMPD + '/house_interior_new.glb'
BACKUP = TMPD + '/house_interior_3a_backup.glb'

STATS = json.load(open(TEXD + '/sets_stats.json'))
a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else ['all']
WANT = set(STATS) if (not a or a[0] == 'all') else set(a[0].split(','))
WOODS = {'oak', 'walnut', 'mahog', 'burnt'}
ALIAS = {'sp_oak': 'oak', 'sp_mahogany': 'mahog', 'sp_brass': 'brass', 'sp_copper': 'copper',
         'sp_leather': 'leather', 'sp_enamel': 'enamel'}
FLAT_KEYS = ('glass', 'mirror', 'filament', 'gas', 'sky')


def hexc(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    c = [x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c]
    return (c[0], c[1], c[2], 1)


# colores de reserva (sets aun sin textura, solo en el piloto)
FLAT = dict(oak=('4A3A2C', .55, 0), walnut=('3B2A1F', .5, 0), mahog=('36201A', .45, 0), burnt=('1B1511', .75, 0),
            brass=('8A7440', .4, 1), copper=('7A5240', .38, 1), iron=('34373C', .5, 1), rust=('5E3A22', .85, .3),
            leather=('45211A', .45, 0), leatherb=('231C16', .4, 0), cloth=('3E4650', .95, 0), blanket=('3A1C19', .95, 0),
            bone=('B5AC9A', .45, 0), soot=('17181B', .9, 0), paper=('2F2E27', .93, 0), plaster=('2A2723', .95, 0),
            stain=('1B130D', .25, 0), mirror=('A7ADAF', .1, 1), enamel=('6E6A5C', .4, 0))


def setkey(mat):
    base = mat.name.split('.')[0]
    for pre in ('zz_', 'flat_', 'pbr_'):
        if base.startswith(pre):
            base = base[len(pre):]
    return ALIAS.get(base, base)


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
    return im


def pbr_material(key):
    m = bpy.data.materials.new('pbr_' + key)
    m.use_nodes = True
    nt = m.node_tree
    bs = [n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'][0]
    glb = TEXD + '/_glb/'
    ta = nt.nodes.new('ShaderNodeTexImage')
    ta.image = img(glb + key + '_albedo.jpg', 'sRGB', key + '_albedo')
    tn = nt.nodes.new('ShaderNodeTexImage')
    tn.image = img(glb + key + '_normal.jpg', 'Non-Color', key + '_normal')
    to = nt.nodes.new('ShaderNodeTexImage')
    to.image = img(TEXD + '/' + key + '_orm.png', 'Non-Color', key + '_orm')
    for t in (ta, tn, to):
        t.interpolation = 'Linear'
        t.extension = 'REPEAT'
    nm = nt.nodes.new('ShaderNodeNormalMap')
    nm.space = 'TANGENT'
    nm.inputs['Strength'].default_value = 1.0
    sep = nt.nodes.new('ShaderNodeSeparateColor')
    L = nt.links.new
    L(ta.outputs['Color'], bs.inputs['Base Color'])
    L(tn.outputs['Color'], nm.inputs['Color'])
    L(nm.outputs['Normal'], bs.inputs['Normal'])
    L(to.outputs['Color'], sep.inputs['Color'])
    L(sep.outputs['Green'], bs.inputs['Roughness'])
    L(sep.outputs['Blue'], bs.inputs['Metallic'])
    gn = nt.nodes.new('ShaderNodeGroup')
    gn.node_tree = occlusion_group()
    L(sep.outputs['Red'], gn.inputs['Occlusion'])
    return m


def flat_material(key):
    nm = bpy.data.materials.new('flat_' + key)
    nm.use_nodes = True
    b = [n for n in nm.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'][0]
    if key == 'glass':
        b.inputs['Base Color'].default_value = hexc('C9D4CE')
        b.inputs['Alpha'].default_value = .18
        b.inputs['Roughness'].default_value = .05
        for attr, val in (('surface_render_method', 'BLENDED'), ('blend_method', 'BLEND')):
            try:
                setattr(nm, attr, val)
            except Exception:
                pass
    elif key in ('filament', 'gas'):
        b.inputs['Base Color'].default_value = hexc('FFC27A')
        b.inputs['Emission Color'].default_value = hexc('FFB060')
        b.inputs['Emission Strength'].default_value = 8.0
    elif key in FLAT:
        c, r, mt = FLAT[key]
        b.inputs['Base Color'].default_value = hexc(c)
        b.inputs['Roughness'].default_value = r
        b.inputs['Metallic'].default_value = mt
    else:
        b.inputs['Base Color'].default_value = hexc('3A3A3A')
        b.inputs['Roughness'].default_value = .7
    return nm


# ---------------------------------------------------------------- UVs
def top_root(ob):
    while ob.parent:
        ob = ob.parent
    return ob


def assign_uvs(ob, slot_sets):
    """slot_sets: lista (por ranura de material) con el nombre del set o None."""
    if ob.data.users > 1:
        ob.data = ob.data.copy()
    me = ob.data
    root = top_root(ob)
    furniture = root is not ob
    M = (root.matrix_world.inverted() @ ob.matrix_world) if furniture else ob.matrix_world
    M3 = M.to_3x3()
    h = int(hashlib.md5(ob.name.encode()).hexdigest()[:8], 16)
    offs = ((h & 0xFFFF) / 65535.0, ((h >> 16) & 0xFFFF) / 65535.0) if furniture else (0.0, 0.0)
    bm = bmesh.new()
    bm.from_mesh(me)
    for l in list(bm.loops.layers.uv):
        bm.loops.layers.uv.remove(l)
    uvl = bm.loops.layers.uv.new('UVMap')
    bm.faces.ensure_lookup_table()
    bm.verts.ensure_lookup_table()
    bm.verts.index_update()
    comp = {}
    cext = []
    for f0 in bm.faces:
        if f0.index in comp:
            continue
        cid = len(cext)
        st, comp[f0.index], vs = [f0], cid, set()
        while st:
            f1 = st.pop()
            vs.update(v.index for v in f1.verts)
            for e in f1.edges:
                for f2 in e.link_faces:
                    if f2.index not in comp:
                        comp[f2.index] = cid
                        st.append(f2)
        pp = [M @ bm.verts[i].co for i in vs]
        cext.append([max(p[i] for p in pp) - min(p[i] for p in pp) for i in range(3)])
    for f in bm.faces:
        ext = cext[comp[f.index]]  # la veta sigue el largo de CADA pieza, no del objeto entero
        k = slot_sets[f.material_index] if f.material_index < len(slot_sets) else None
        tile = STATS[k]['tile_m'] if k in STATS else 1.0
        n = M3 @ f.normal
        ax = max(range(3), key=lambda i: abs(n[i]))
        inpl = [i for i in range(3) if i != ax]  # ejes en el plano de la cara
        if k in WOODS:  # veta por U: eje de mayor extension del objeto
            inpl.sort(key=lambda i: -ext[i])
        else:           # X, Y -> horizontal / Z vertical como V (papel pintado derecho en las paredes)
            inpl.sort(key=lambda i: (i == 2))
            if ax == 2:
                inpl = [0, 1]
        for lp in f.loops:
            p = M @ lp.vert.co
            lp[uvl].uv = (p[inpl[0]] / tile + offs[0], p[inpl[1]] / tile + offs[1])
    ng = [f for f in bm.faces if len(f.verts) > 4]  # tangentes: Blender solo las calcula en tris y quads
    if ng:
        bmesh.ops.triangulate(bm, faces=ng)
    bm.to_mesh(me)
    bm.free()


def face_world(ob, f):
    M = ob.matrix_world
    pts = [M @ v.co for v in f.verts]
    n = M.to_3x3() @ f.normal
    return pts, n.normalized()


def edit(ob):
    if ob.data.users > 1:
        ob.data = ob.data.copy()
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    return bm


def nudge_face(ob, bm, f, d, n):
    inv = ob.matrix_world.to_3x3().inverted()
    delta = inv @ (n * d)
    for v in f.verts:
        v.co += delta


# las 5 caras del encargo de 3e (coincidian con el exterior): 6 mm a lo largo de su normal (hacia la sala)
NUDGE = [('bedroom_shell_paper', (-5.033, 2.3, 6.3)), ('bedroom_shell_walnut.z.001', (-5.024, 1.863, 4.85)),
         ('bedroom_shell_walnut.z.001', (-5.024, 3.118, 4.85)), ('recib_shell_burnt.x', (5.03, -3.258, 0.577))]


def separate_faces():
    moved = []
    for name, pt in NUDGE:
        ob = bpy.data.objects.get(name)
        if ob is None:
            print('NUDGE sin objeto', name)
            continue
        bm = edit(ob)
        done = False
        for f in bm.faces:
            pts, n = face_world(ob, f)
            ax = max(range(3), key=lambda i: abs(n[i]))
            if abs(n[ax]) < .99 or abs(pts[0][ax] - pt[ax]) > .0006:
                continue
            o = [i for i in range(3) if i != ax]
            if all(min(p[i] for p in pts) - .002 <= pt[i] <= max(p[i] for p in pts) + .002 for i in o):
                nudge_face(ob, bm, f, .006, n)
                moved.append((name, f.index))
                done = True
                break
        if done:
            bm.to_mesh(ob.data)
        bm.free()
    print('NUDGE caras movidas', moved)


def separate_overlaps():
    """Caras coplanares con la misma normal que se solapan entre piezas de la misma sala (z-fighting / cuadrados negros en las
    esquinas de marcos): la del objeto de nombre mayor se hunde 1.5 mm."""
    groups = {}
    for ob in bpy.data.objects:
        if ob.type == 'MESH' and '_shell_' in ob.name:
            groups.setdefault(ob.name.split('_shell_')[0], []).append(ob)
    total = 0
    for g, obs in groups.items():
        obs.sort(key=lambda o: o.name)
        rects = {}  # (eje, signo, plano en 0.1 mm) -> [(objeto, cara, rect)]
        bms = {}
        for ob in obs:
            bm = edit(ob)
            bms[ob.name] = bm
            for f in bm.faces:
                pts, n = face_world(ob, f)
                ax = max(range(3), key=lambda i: abs(n[i]))
                if abs(n[ax]) < .99:
                    continue
                o = [i for i in range(3) if i != ax]
                r = (min(p[o[0]] for p in pts), max(p[o[0]] for p in pts), min(p[o[1]] for p in pts), max(p[o[1]] for p in pts))
                rects.setdefault((ax, n[ax] > 0, round(pts[0][ax] * 5000)), []).append((ob.name, f.index, r, n))
        todo = set()
        nrm = {}
        for k, lst in rects.items():
            for i, (na, fa, ra, nn) in enumerate(lst):
                for nb, fb, rb, _ in lst[i + 1:]:
                    if na == nb:
                        continue
                    w = min(ra[1], rb[1]) - max(ra[0], rb[0])
                    h = min(ra[3], rb[3]) - max(ra[2], rb[2])
                    if w > .003 and h > .003:
                        key2 = (max(na, nb), fb if nb > na else fa)
                        todo.add(key2)
                        nrm[key2] = nn
        byname = {o.name: o for o in obs}
        for nm, fi in todo:
            nn = nrm[(nm, fi)]
            bm = bms[nm]
            bm.faces.ensure_lookup_table()
            nudge_face(byname[nm], bm, bm.faces[fi], -.0015, nn)
            total += 1
        for nm, bm in bms.items():
            if any(t[0] == nm for t in todo):
                bm.to_mesh(byname[nm].data)
            bm.free()
    print('SOLAPES separados', total)


def make_pillows(ob, linen):
    """Sustituye cada componente de 54 caras ~0.55x0.32x0.09 (caja) por un cojin de lino con la MISMA caja exterior."""
    if any(m and 'linen' in m.name for m in ob.data.materials):
        return 0
    bm = edit(ob)
    bm.faces.ensure_lookup_table()
    seen, comps = set(), []
    for f0 in bm.faces:
        if f0.index in seen:
            continue
        st, cf = [f0], []
        seen.add(f0.index)
        while st:
            f1 = st.pop()
            cf.append(f1)
            for e in f1.edges:
                for f2 in e.link_faces:
                    if f2.index not in seen:
                        seen.add(f2.index)
                        st.append(f2)
        comps.append(cf)
    ob.data.materials.append(linen)
    mi = len(ob.data.materials) - 1
    sc = ob.matrix_world.to_scale()
    n = 0
    import random
    for cf in comps:
        vs = {v for f in cf for v in f.verts}
        lo = [min(v.co[i] for v in vs) for i in range(3)]
        hi = [max(v.co[i] for v in vs) for i in range(3)]
        dims = sorted((hi[i] - lo[i]) * abs(sc[i]) for i in range(3))
        if len(cf) != 54 or not (.5 < dims[2] < .6 and .28 < dims[1] < .36 and dims[0] < .12):
            continue
        c = [(lo[i] + hi[i]) / 2 for i in range(3)]
        hh = [(hi[i] - lo[i]) / 2 for i in range(3)]
        t = min(range(3), key=lambda i: hh[i] * abs(sc[i]))
        o = [i for i in range(3) if i != t]
        bmesh.ops.delete(bm, geom=cf, context='FACES')
        bmesh.ops.delete(bm, geom=[v for v in vs if v.is_valid and not v.link_faces], context='VERTS')
        cube = bmesh.ops.create_cube(bm, size=2.0)
        ed = list({e for v in cube['verts'] for e in v.link_edges})
        bmesh.ops.subdivide_edges(bm, edges=ed, cuts=11, use_grid_fill=True)
        gv = [v for v in bm.verts if v.is_valid and all(-1.0001 <= x <= 1.0001 for x in v.co) and v.link_faces and
              max(abs(x) for x in v.co) > .9999]
        rnd = random.Random(7 + n)
        ph = [rnd.uniform(0, 6.28) for _ in range(6)]
        for v in gv:
            q = Vector(v.co)
            m4 = (q.x ** 4 + q.y ** 4 + q.z ** 4) ** .25
            q = q * (max(abs(x) for x in q) / m4)
            u, w = q[o[0]], q[o[1]]
            prof = .45 + .55 * (1 - u * u) * (1 - w * w)
            z = q[t]
            q[t] = z * prof
            wr = .0035 * (math.sin(5.1 * u + 3.3 * w + ph[0]) * math.sin(4.3 * w - 2.1 * u + ph[1]) + .5 * math.sin(11 * u + ph[2]) * math.sin(9 * w + ph[3]))
            q[t] += wr * (1 if z >= 0 else -1) * min(1, abs(z) * 1.5) / max(hh[t], 1e-4) * .5
            p = [c[i] + hh[i] * q[i] for i in range(3)]
            for i in range(3):
                p[i] = min(max(p[i], lo[i]), hi[i])
            v.co = Vector(p)
        for f in bm.faces:
            if f.is_valid and all(v in gv for v in f.verts) and f.material_index == 0 and f not in cf:
                f.material_index = mi
                f.smooth = True
        n += 1
    bm.normal_update()
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    bm.to_mesh(ob.data)
    bm.free()
    return n


def main():
    bpy.ops.wm.open_mainfile(filepath=BLEND)
    for m in bpy.data.materials:  # reentrancia: los materiales de la pasada anterior no deben chocar de nombre con los nuevos
        if m.name.startswith(('pbr_', 'flat_')):
            m.name = 'zz_' + m.name
    cache = {}
    stats_set = {}
    for ob in [o for o in bpy.data.objects if o.type == 'MESH']:
        if ob.data.users > 1 or ob.data.library:  # malla propia (y local: los herrajes del escritorio vienen enlazados de sp_hardware.blend) por objeto: los materiales y UVs de uno no pisan a otro
            ob.data = ob.data.copy()
    separate_faces()
    separate_overlaps()
    for ob in [o for o in bpy.data.objects if o.type == 'MESH']:
        slot_sets = []
        for i, sl in enumerate(ob.material_slots):
            m = sl.material
            if m is None:
                slot_sets.append(None)
                continue
            key = setkey(m)
            slot_sets.append(key if key in STATS else None)
            tex = key in WANT and key in STATS
            ck = ('pbr_' if tex else 'flat_') + key
            if ck not in cache:
                cache[ck] = pbr_material(key) if tex else flat_material(key)
            sl.link = 'DATA'
            ob.data.materials[i] = cache[ck]
            stats_set[ck] = stats_set.get(ck, 0) + 1
        if ob.name == 'bone.003' and 'linen' in WANT:
            lin = cache.get('pbr_linen') or pbr_material('linen')
            cache['pbr_linen'] = lin
            k = make_pillows(ob, lin)
            if k:
                slot_sets.append('linen')
            print('ALMOHADAS', k)
        if ob.name.startswith('shell_sky'):
            continue
        assign_uvs(ob, slot_sets)
    # limpiar materiales huerfanos (los procedurales)
    for m in list(bpy.data.materials):
        if m.users == 0:
            bpy.data.materials.remove(m)
    print('MATERIALES', json.dumps(stats_set))
    os.makedirs(TMPD, exist_ok=True)
    bpy.ops.object.select_all(action='DESELECT')
    vl = bpy.context.view_layer
    for ob in bpy.data.objects:
        if ob.name in vl.objects and not (ob.name.startswith('shell_sky') or ob.type != 'MESH'):
            ob.select_set(True)
    bpy.ops.export_scene.gltf(filepath=TMP, export_format='GLB', use_selection=True, export_apply=True, export_yup=True,
                              export_lights=False, export_cameras=False, export_tangents=True,
                              export_image_format='AUTO', export_jpeg_quality=90)
    print('GLB_TMP', TMP, os.path.getsize(TMP))
    if os.environ.get('PBR_SAVE') == '1':
        bpy.ops.wm.save_as_mainfile(filepath=BLEND)
        print('BLEND guardado')


main()
