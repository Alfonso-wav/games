# T-630.4 fase 5: materiales de 3 atlas, ajuste del peto al limite de profundidad, poke-through, retirada de piel tapada. Guarda t4_c.blend.
import bpy, bmesh, math, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
M = 0.001; TX = "./art/source/2d/textures/tiny_human_v2_"; W = "C:/Users/usuario/humano_lab/t4/"
bpy.ops.wm.open_mainfile(filepath=W + "t4_b.blend")
sc = bpy.context.scene; body = bpy.data.objects['TinyHuman_body']; rig = bpy.data.objects['TinyHuman_body.rig']
print("objetos:", [(o.name, o.type, len(o.data.polygons) if o.type == 'MESH' else 0) for o in bpy.data.objects])
print("body shape_keys:", body.data.shape_keys, "mw identidad:", body.matrix_world == type(body.matrix_world)())
rig.data.pose_position = 'REST'; bpy.context.view_layer.update()
outf = [o for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith('outfit_')]
equ = [o for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith('equip_')]
# ---- materiales
ng = bpy.data.node_groups.new('glTF Material Output', 'ShaderNodeTree'); ng.interface.new_socket('Occlusion', in_out='INPUT', socket_type='NodeSocketFloat')
def mkmat(name, tag):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial'); bs = nt.nodes.new('ShaderNodeBsdfPrincipled')
    def img(suf, cs):
        n = nt.nodes.new('ShaderNodeTexImage'); n.image = bpy.data.images.load(TX + tag + "_" + suf + ".png"); n.image.colorspace_settings.name = cs; return n
    a = img('albedo', 'sRGB'); nm = img('normal', 'Non-Color'); orm = img('orm', 'Non-Color')
    nn = nt.nodes.new('ShaderNodeNormalMap'); sp = nt.nodes.new('ShaderNodeSeparateColor'); gp = nt.nodes.new('ShaderNodeGroup'); gp.node_tree = ng
    L = nt.links.new
    L(a.outputs['Color'], bs.inputs['Base Color']); L(nm.outputs['Color'], nn.inputs['Color']); L(nn.outputs['Normal'], bs.inputs['Normal'])
    L(orm.outputs['Color'], sp.inputs['Color']); L(sp.outputs['Green'], bs.inputs['Roughness']); L(sp.outputs['Blue'], bs.inputs['Metallic'])
    L(sp.outputs['Red'], gp.inputs['Occlusion']); L(bs.outputs['BSDF'], out.inputs['Surface']); return m
mats = {'a': mkmat('v2_clothes_a', 'clothes_a'), 'b': mkmat('v2_clothes_b', 'clothes_b'), 'e': mkmat('v2_equip', 'equip')}
for o in outf + equ:
    k = 'e' if o in equ else ('a' if 'jersey' in o.name else 'b')
    o.data.materials.clear(); o.data.materials.append(mats[k])
    for p in o.data.polygons: p.material_index = 0
    for at in ('aux', 'n0'):
        if at in o.data.attributes: o.data.attributes.remove(o.data.attributes[at])
# ---- profundidad y ajuste del peto
def depth(tag):
    ys = []
    for o in outf:
        if any(k in o.name for k in ('jersey', 'trousers', 'peto')):
            yy = [v.co.y / M for v in o.data.vertices if abs(v.co.x) < 9 * M and 40 * M < v.co.z < 76 * M]
            if yy: print("  prof", tag, o.name, round(min(yy), 2), round(max(yy), 2)); ys += yy
    print("PROFUNDIDAD tronco", tag, round(max(ys) - min(ys), 2), "mm"); return max(ys) - min(ys)
depth("antes")
def squeeze(o, sg_, lim, f=0.15):
    for v in o.data.vertices:
        y = v.co.y / M
        if sg_ < 0 and y < -lim: v.co.y = (-lim + (y + lim) * f) * M
        if sg_ > 0 and y > lim: v.co.y = (lim + (y - lim) * f) * M
jy = [v.co.y / M for v in bpy.data.objects['outfit_jersey'].data.vertices if abs(v.co.x) < 9 * M and 40 * M < v.co.z < 76 * M]
flim = -min(jy) + 0.45; blim = max(jy) + 0.45
squeeze(bpy.data.objects['outfit_peto_front'], -1, flim); squeeze(bpy.data.objects['outfit_peto_back'], 1, blim)
print("limites peto frente/espalda", round(flim, 2), round(blim, 2)); depth("tras squeeze")
dg = bpy.context.evaluated_depsgraph_get()
def poke(label):
    dg = bpy.context.evaluated_depsgraph_get(); bvh = BVHTree.FromObject(body, dg); bad = {}; res = {}
    for o in outf:
        eo = o.evaluated_get(dg); me = eo.to_mesh(); n = 0; w = 0.0; bad[o.name] = []; mw = eo.matrix_world
        for v in me.vertices:
            co = mw @ v.co; loc, nr, idx, d = bvh.find_nearest(co)
            if loc is not None and (co - loc).dot(nr) < -0.02 * M: n += 1; w = max(w, d / M); bad[o.name].append((v.index, nr * (d + 0.15 * M)))
        res[o.name] = (n, round(w, 3)); eo.to_mesh_clear()
    print("poke", label, {k: v for k, v in res.items() if v[0]}); return bad
for it in range(6):
    bad = poke("rest")
    if not any(bad.values()): break
    for nm_, idx in bad.items():
        for i, dl in idx: bpy.data.objects[nm_].data.vertices[i].co += dl
    bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get(); inner = [BVHTree.FromObject(bpy.data.objects[n], dg) for n in ('outfit_jersey', 'outfit_trousers')]; cnt = 0
for n, sy in (('outfit_peto_front', -1.0), ('outfit_peto_back', 1.0)):
    ob = bpy.data.objects[n]; eo = ob.evaluated_get(dg); me_ = eo.to_mesh(); fx = []
    for v in me_.vertices:
        # un rayo hacia fuera (-y delante, +y detras) que choca con el interior de una prenda indica que el vertice esta dentro
        for bv in inner:
            loc, nr, idx, d = bv.ray_cast(v.co - Vector((0, sy, 0)) * 3 * M, Vector((0, sy, 0)), 6 * M)
            if loc is not None and nr.dot(Vector((0, sy, 0))) > 0.1 and d < 3 * M + 0.0:   # superficie atravesada justo en el vertice o por delante
                pass
            if loc is not None and nr.dot(Vector((0, sy, 0))) > 0.1:
                dy = (loc.y - v.co.y) * sy          # >0: la superficie queda por delante del vertice => vertice dentro
                if dy > -0.40 * M and dy < 3 * M: cnt += 1; fx.append((v.index, Vector((0, sy * (dy + 0.45 * M), 0)))); break
    eo.to_mesh_clear()
    for i, dl in fx: ob.data.vertices[i].co += dl
print("peto dentro de jersey/trousers:", cnt); depth("final")
# ---- piel tapada
dg = bpy.context.evaluated_depsgraph_get()
cov = [BVHTree.FromObject(o, dg) for o in outf if not any(k in o.name for k in ('ties', 'btnthread'))]
me = body.data; bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table(); bm.normal_update()
grp = {i: g.name for i, g in enumerate(body.vertex_groups)}
EX = ('hand', 'thumb', 'index', 'middle', 'ring', 'pinky', 'head', 'neck', 'jaw', 'eye', 'tongue', 'teeth')
def dom(v):
    gs = me.vertices[v.index].groups
    return grp[max(gs, key=lambda g: g.weight).group] if gs else ''
def hit(co, nrm):
    best = 9.0
    for b in cov:
        loc, hn, idx, d = b.ray_cast(co + nrm * 0.02 * M, nrm, 5 * M)
        if loc is not None and hn.dot(nrm) > 0.2: best = min(best, d / M)
    return best
cand = set(); n_ex = 0
for f in bm.faces:
    cc = f.calc_center_median()
    if cc.z < 5.0 * M or cc.z > 78 * M and any(k in dom(f.verts[0]) for k in EX + ('spine_05', 'clavicle')): continue
    if any(any(k in dom(v) for k in EX) for v in f.verts): n_ex += 1; continue
    if all(hit(v.co, v.normal) < 4.5 for v in f.verts) and hit(cc, f.normal) < 4.5: cand.add(f.index)
print("candidatas", len(cand), "excluidas por grupo", n_ex)
RINGS = 3; keep = set(f.index for f in bm.faces if f.index not in cand)
for _ in range(RINGS):
    vs = set(v.index for fi in keep for v in bm.faces[fi].verts); keep |= set(f.index for f in bm.faces if any(v.index in vs for v in f.verts))
rem = [i for i in cand if i not in keep]; bm.free()
bpy.ops.object.select_all(action='DESELECT'); body.select_set(True); bpy.context.view_layer.objects.active = body
bpy.ops.object.mode_set(mode='EDIT'); bm = bmesh.from_edit_mesh(body.data); bm.faces.ensure_lookup_table()
bmesh.ops.delete(bm, geom=[bm.faces[i] for i in rem], context='FACES_ONLY')
lv = [v for v in bm.verts if not v.link_faces]; bmesh.ops.delete(bm, geom=lv, context='VERTS'); bmesh.update_edit_mesh(body.data); bpy.ops.object.mode_set(mode='OBJECT')
tr = lambda os_: sum(len(p.vertices) - 2 for o in os_ for p in o.data.polygons)
print("piel retirada: caras", len(rem), "verts sueltos", len(lv), "| tris cuerpo", tr([body]), "ropa", tr(outf), "equipo", tr(equ))
rig.data.pose_position = 'POSE'
bpy.ops.wm.save_as_mainfile(filepath=W + "t4_c.blend")
