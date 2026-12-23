# T-625.2 (Paco, artista-3d): ayudas comunes del mobiliario steampunk. Se carga con exec(open(...).read()).
import bpy, bmesh, math, os, json, random
from mathutils import Vector, Matrix
ROOT = "./"
FS = ROOT + "art/source/3d/furniture_steampunk/"
LIB = FS + "_library/"
_T = [0]


def lin(h):
    h = h.lstrip("#"); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(((x / 12.92) if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4) for x in c)


def new_bm():
    bm = bmesh.new(); bm.faces.layers.int.new("tag"); bm.loops.layers.float_color.new("Color"); return bm


def _merge(bm, tb, tag, color):
    tl = bm.faces.layers.int["tag"]; cl = bm.loops.layers.float_color["Color"]
    vm = {v: bm.verts.new(v.co) for v in tb.verts}; out = []
    for f in tb.faces:
        nf = bm.faces.new([vm[v] for v in f.verts]); nf[tl] = tag
        for l in nf.loops: l[cl] = color
        out.append(nf)
    return out


def tagn():
    _T[0] += 1; return _T[0]


def box(bm, c, s, b=0.002, color=(1, 1, 1, 1), rotz=0.0, rotx=0.0, tag=None, segs=1, roty=0.0):
    tb = bmesh.new(); bmesh.ops.create_cube(tb, size=1.0)
    for v in tb.verts: v.co = Vector((v.co.x * s[0], v.co.y * s[1], v.co.z * s[2]))
    if b > 0: bmesh.ops.bevel(tb, geom=list(tb.edges), offset=min(b, min(s) * 0.45), segments=segs, affect='EDGES')
    if rotx: bmesh.ops.rotate(tb, verts=tb.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(rotx, 3, 'X'))
    if roty: bmesh.ops.rotate(tb, verts=tb.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(roty, 3, 'Y'))
    if rotz: bmesh.ops.rotate(tb, verts=tb.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(rotz, 3, 'Z'))
    bmesh.ops.translate(tb, verts=tb.verts, vec=c)
    f = _merge(bm, tb, tag if tag is not None else tagn(), color); tb.free(); return f


def cyl(bm, c, r, h, axis='Z', seg=12, r2=None, color=(1, 1, 1, 1), tag=None, caps=True):
    tb = bmesh.new()
    bmesh.ops.create_cone(tb, cap_ends=caps, cap_tris=False, segments=seg, radius1=r, radius2=(r if r2 is None else r2), depth=h)
    if axis == 'X': bmesh.ops.rotate(tb, verts=tb.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(math.pi / 2, 3, 'Y'))
    if axis == 'Y': bmesh.ops.rotate(tb, verts=tb.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(math.pi / 2, 3, 'X'))
    bmesh.ops.translate(tb, verts=tb.verts, vec=c)
    f = _merge(bm, tb, tag if tag is not None else tagn(), color); tb.free(); return f


def dome(bm, c, r, axis='Y', sign=-1, color=(1, 1, 1, 1), seg=8, tag=None):
    tb = bmesh.new(); bmesh.ops.create_uvsphere(tb, u_segments=seg, v_segments=4, radius=r)
    kill = [v for v in tb.verts if (v.co.z * (1 if axis == 'Z' else 0) + v.co.y * (1 if axis == 'Y' else 0) + v.co.x * (1 if axis == 'X' else 0)) * sign < -1e-5]
    bmesh.ops.delete(tb, geom=kill, context='VERTS')
    if axis == 'Y': bmesh.ops.rotate(tb, verts=tb.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(-math.pi / 2, 3, 'X'))
    bmesh.ops.translate(tb, verts=tb.verts, vec=c)
    f = _merge(bm, tb, tag if tag is not None else tagn(), color); tb.free(); return f


def prism(bm, prof, x0, x1, color=(1, 1, 1, 1), tag=None, b=0.0):
    """Perfil (y,z) extruido de x0 a x1."""
    tb = bmesh.new()
    a = [tb.verts.new((x0, p[0], p[1])) for p in prof]; c2 = [tb.verts.new((x1, p[0], p[1])) for p in prof]
    n = len(prof)
    tb.faces.new(a[::-1]); tb.faces.new(c2)
    for i in range(n): tb.faces.new([a[i], a[(i + 1) % n], c2[(i + 1) % n], c2[i]])
    bmesh.ops.recalc_face_normals(tb, faces=tb.faces)
    if b > 0: bmesh.ops.bevel(tb, geom=list(tb.edges), offset=b, segments=1, affect='EDGES')
    f = _merge(bm, tb, tag if tag is not None else tagn(), color); tb.free(); return f


def to_obj(bm, name, mats, coll=None, loc=(0, 0, 0)):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for m in mats: me.materials.append(m)
    ob = bpy.data.objects.new(name, me); ob.location = loc
    (coll or bpy.context.scene.collection).objects.link(ob); return ob


def smooth(ob):
    for p in ob.data.polygons: p.use_smooth = True
    bpy.context.view_layer.objects.active = ob
    for o in bpy.context.view_layer.objects: o.select_set(False)
    ob.select_set(True)
    md = ob.modifiers.new("wn", 'WEIGHTED_NORMAL'); md.keep_sharp = True; md.weight = 50
    bpy.ops.object.modifier_apply(modifier=md.name)


def reset_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene; sc.unit_settings.system = 'METRIC'; sc.unit_settings.scale_length = 1.0
