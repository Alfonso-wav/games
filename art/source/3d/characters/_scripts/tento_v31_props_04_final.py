# tento_v31_props_04_final.py - T-037.A11 / Bruno. Builds art/source/3d/characters/tento_v31_props.blend:
#  - copy of the rig (Tento_rig + Tento_game + Tento_toes, appended from tento_v31_game_rig.blend, read only; fur removed from the copy) + secondary bones
#  - the 10 low prop objects with the single atlas material tento_props, skinned to the rig (bone-bound or weights copied from the body)
# blender -b --factory-startup --python this
import sys, time
LIB = './art/source/3d/characters/_scripts/tento_v31_props_lib.py'
exec(open(LIB, encoding='utf-8').read())
t0 = time.time(); sc = bpy.context.scene
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
meta = json.load(open(SCR + '/props_meta.json')); LOW = list(meta['low'])
with bpy.data.libraries.load(D + '/tento_v31_game_rig.blend', link=False) as (src, dst): dst.objects = ['Tento_rig', 'Tento_game', 'Tento_toes']
with bpy.data.libraries.load(SCR + '/tento_v31_props_scratch_uv.blend', link=False) as (src, dst): dst.objects = list(LOW)
rig = bpy.data.objects['Tento_rig']; body = bpy.data.objects['Tento_game']; toes = bpy.data.objects['Tento_toes']
for o in bpy.data.objects: sc.collection.objects.link(o)
for m in list(body.modifiers):
    if m.type == 'PARTICLE_SYSTEM': body.modifiers.remove(m)
body.hide_render = False
# ---------- secondary bones ----------
bpy.context.view_layer.objects.active = rig; rig.select_set(True); bpy.ops.object.mode_set(mode='EDIT'); eb = rig.data.edit_bones
order = ['lid.L', 'lid.R', 'stick', 'quiver', 'flag_1', 'flag_2', 'flag_3', 'flag_4']
for n in order:
    b = meta['bones'][n]; e = eb.get(n) or eb.new(n); e.head = V(b['head']); e.tail = V(b['tail']); e.roll = b['roll']; e.parent = eb[b['parent']]; e.use_connect = False; e.use_deform = True
bpy.ops.object.mode_set(mode='OBJECT')
json.dump({'bones': {n: meta['bones'][n] for n in order}, 'order': order}, open(D + '/_scripts/tento_v31_props_bones.json', 'w'), indent=1)
json.dump({'objects': LOW, 'tris': meta['low']}, open(D + '/_scripts/tento_v31_props_objects.json', 'w'), indent=1)
print('bones now', len(rig.data.bones))
# ---------- atlas material ----------
mt = bpy.data.materials.new('tento_props'); mt.use_nodes = True; nt = mt.node_tree; nt.nodes.clear()
out = nt.nodes.new('ShaderNodeOutputMaterial'); pb = nt.nodes.new('ShaderNodeBsdfPrincipled'); nt.links.new(pb.outputs['BSDF'], out.inputs['Surface'])
def img(suffix, srgb):
    i = bpy.data.images.load(TEX + '/tento_v31_props_' + suffix + '.png'); i.colorspace_settings.name = 'sRGB' if srgb else 'Non-Color'; n = nt.nodes.new('ShaderNodeTexImage'); n.image = i; n.label = suffix; return n
ta = img('albedo', True); tr = img('rough', False); tm = img('metal', False); tn = img('normal', False); tao = img('ao', False)
nt.links.new(ta.outputs['Color'], pb.inputs['Base Color']); nt.links.new(tr.outputs['Color'], pb.inputs['Roughness']); nt.links.new(tm.outputs['Color'], pb.inputs['Metallic'])
nm = nt.nodes.new('ShaderNodeNormalMap'); nm.space = 'TANGENT'; nm.uv_map = 'UVMap'; nt.links.new(tn.outputs['Color'], nm.inputs['Color']); nt.links.new(nm.outputs['Normal'], pb.inputs['Normal'])
for k, nd in enumerate((ta, tr, tm, tn, tao)): nd.location = (-500, 300 - k * 280)
mt.use_backface_culling = False
# ---------- weights copied from the body ----------
from mathutils.bvhtree import BVHTree
dg = bpy.context.evaluated_depsgraph_get(); bm_b = bmesh.new(); bm_b.from_mesh(body.data); bm_b.transform(body.matrix_world); bm_b.faces.ensure_lookup_table(); bm_b.verts.ensure_lookup_table()
tree = BVHTree.FromBMesh(bm_b)
base_bones = [b.name for b in rig.data.bones if b.name not in order]
gname = {g.index: g.name for g in body.vertex_groups}; nvb = len(body.data.vertices); Wb = np.zeros((nvb, len(base_bones)), np.float32); bi = {n: i for i, n in enumerate(base_bones)}
for v in body.data.vertices:
    for g in v.groups:
        if gname[g.group] in bi: Wb[v.index, bi[gname[g.group]]] = g.weight
tri_v = {i: [l.vert.index for l in f.loops] for i, f in enumerate(bm_b.faces)}
def copy_weights(ob):
    for g in list(ob.vertex_groups): ob.vertex_groups.remove(g)
    for n in base_bones: ob.vertex_groups.new(name=n)
    M = np.array(ob.matrix_world); stats = []
    W = np.zeros((len(ob.data.vertices), len(base_bones)), np.float32); inside = 0
    for v in ob.data.vertices:
        p = V(M[:3, :3] @ np.array(v.co) + M[:3, 3]); loc, nor, fi, dist = tree.find_nearest(p)
        vs = tri_v[fi]; pts = [bm_b.verts[i].co for i in vs]
        # barycentric on the (possibly quad) face: use inverse-distance weights of its corners
        d = np.array([max((q - loc).length, 1e-5) for q in pts]); w = (1 / d) / (1 / d).sum()
        r = (w[:, None] * Wb[vs]).sum(0)
        if (p - loc).dot(nor) < 0: inside += 1
        W[v.index] = r
    for i in range(len(W)):
        r = W[i]
        if (r > 0).sum() > 4: r[np.argsort(r)[:-4]] = 0
        s = r.sum(); r = r / s if s > 1e-6 else r
        for j in np.nonzero(r > 1e-3)[0]: ob.vertex_groups[base_bones[j]].add([i], float(r[j]), 'REPLACE')
    print('WEIGHTS', ob.name, 'verts', len(W), 'below body surface', inside)
# ---------- finish the props ----------
for n in LOW:
    ob = bpy.data.objects[n]; ob.data.materials.clear(); ob.data.materials.append(mt)
    for att in ('gid',):
        if att in ob.data.attributes: ob.data.attributes.remove(ob.data.attributes[att])
    if 'aux' in ob.data.attributes: ob.data.attributes['aux'].name = 'tipw'
    if n in meta['weights_from_body']: copy_weights(ob)
    ob.parent = rig; ob.matrix_parent_inverse = rig.matrix_world.inverted()
    md = ob.modifiers.new('Armature', 'ARMATURE'); md.object = rig
# ---------- clean up ----------
for im in list(bpy.data.images):
    if im.name.startswith('tento_v31_props_normal_raw') or im.users == 0: bpy.data.images.remove(im)
for m in list(bpy.data.materials):
    if m.users == 0: bpy.data.materials.remove(m)
tot = sum(tri_count(bpy.data.objects[n]) for n in LOW)
print('PROPS tris', tot, {n: tri_count(bpy.data.objects[n]) for n in LOW})
# collections
col = bpy.data.collections.new('props'); sc.collection.children.link(col)
for n in LOW: sc.collection.objects.unlink(bpy.data.objects[n]); col.objects.link(bpy.data.objects[n])
bpy.ops.wm.save_as_mainfile(filepath=D + '/tento_v31_props.blend')
print('SAVED', round(time.time() - t0, 1))
