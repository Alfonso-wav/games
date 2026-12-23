# Materiales PBR, comprobaciones (poses, profundidad, metal, siluetas), guardado y glb. Reentrante: parte de oc_b.blend.
import bpy, numpy as np, math, json, os
from mathutils import Vector
from mathutils.bvhtree import BVHTree
M = 0.001; TX = "./art/source/2d/textures/tiny_human_outfit_"
WK = "C:/Users/usuario/humano_lab/work/"
bpy.ops.wm.open_mainfile(filepath=WK + "oc_b.blend")
sc = bpy.context.scene
print("objetos:", [(o.name, o.type) for o in bpy.data.objects])
body = bpy.data.objects['TinyHuman_body']; rig = bpy.data.objects['TinyHuman_body.rig']
outf = [o for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith('outfit_')]
equ = [o for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith('equip_')]
# ---- materiales
ng = bpy.data.node_groups.new('glTF Material Output', 'ShaderNodeTree')
ng.interface.new_socket('Occlusion', in_out='INPUT', socket_type='NodeSocketFloat')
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
    L(sp.outputs['Red'], gp.inputs['Occlusion']); L(bs.outputs['BSDF'], out.inputs['Surface'])
    return m
mc = mkmat('outfit_clothes', 'clothes_'.rstrip('_')); me_ = mkmat('outfit_equip', 'equip')
for o in outf + equ:
    o.data.materials.clear(); o.data.materials.append(mc if o in outf else me_)
    for p in o.data.polygons: p.material_index = 0
# ---- profundidad del tronco, ajuste y poke-through
sc.frame_set(1)
def depth_report(tag):
    ys = []
    for o in outf:
        if any(k in o.name for k in ('jersey', 'trousers', 'peto')):
            yy = [v.co.y / M for v in o.data.vertices if abs(v.co.x) < 9 * M and 40 * M < v.co.z < 80 * M]
            if not yy: continue
            print("  prof", tag, o.name, round(min(yy), 2), round(max(yy), 2)); ys += yy
    print("profundidad tronco", tag, round(max(ys) - min(ys), 2), "mm"); return max(ys) - min(ys)
depth_report("antes")
def squeeze(o, sg_, lim):
    for v in o.data.vertices:
        y = v.co.y / M
        if sg_ < 0 and y < -lim: v.co.y = (-lim + (y + lim) * 0.15) * M
        if sg_ > 0 and y > lim: v.co.y = (lim + (y - lim) * 0.15) * M
for o in outf:
    if 'peto_front' in o.name: squeeze(o, -1, 9.55)
    if 'peto_back' in o.name: squeeze(o, 1, 7.0)
depth_report("despues")
def poke(label, fix=False):
    dg = bpy.context.evaluated_depsgraph_get(); bvh = BVHTree.FromObject(body, dg); res = {}; bad = {}
    for o in outf:
        eo = o.evaluated_get(dg); me = eo.to_mesh(); n = 0; worst = 0.0; mw = eo.matrix_world; bad[o.name] = []
        for v in me.vertices:
            co = mw @ v.co; loc, nr, idx, d = bvh.find_nearest(co)
            if loc is not None and (co - loc).dot(nr) < -0.02 * M: n += 1; worst = max(worst, d / M); bad[o.name].append((v.index, nr * (d + 0.15 * M)))
        res[o.name] = (n, len(me.vertices), round(worst, 3)); eo.to_mesh_clear()
    print("poke", label, res); return bad
for it in range(5):
    bad = poke("relaxed_pose")
    if not any(bad.values()): break
    for nm_, idx in bad.items():
        for i, dl in idx: bpy.data.objects[nm_].data.vertices[i].co += dl
    bpy.context.view_layer.update()
# peto contra jersey/trousers (pose relajada)
dg = bpy.context.evaluated_depsgraph_get(); inner = [BVHTree.FromObject(bpy.data.objects[n], dg) for n in ('outfit_jersey', 'outfit_trousers')]
cnt = 0
for n in ('outfit_peto_front', 'outfit_peto_back'):
    eo = bpy.data.objects[n].evaluated_get(dg); me = eo.to_mesh(); fx = []
    for v in me.vertices:
        for bv in inner:
            loc, nr, idx, d = bv.find_nearest(v.co)
            if loc is not None and (v.co - loc).dot(nr) < -0.02 * M: cnt += 1; fx.append((v.index, nr * (d + 0.1 * M))); break
    eo.to_mesh_clear()
    for i, dl in fx: bpy.data.objects[n].data.vertices[i].co += dl
print("peto dentro de jersey/trousers (vertices):", cnt)
ub = [pb for pb in rig.pose.bones if 'upperarm' in pb.name]; modes = {pb.name: pb.rotation_mode for pb in ub}
def wrist_x(side):
    dg = bpy.context.evaluated_depsgraph_get(); r = rig.evaluated_get(dg)
    hb = [b for b in r.pose.bones if 'hand' in b.name and b.name.endswith(side)]; return abs((r.matrix_world @ hb[0].head).x)
ws = {}
for sign in (1, -1):
    for pb in ub: pb.rotation_mode = 'XYZ'; pb.rotation_euler = (0, math.radians(50) * sign * (1 if pb.name.endswith('_l') else -1), 0)
    bpy.context.view_layer.update(); ws[sign] = wrist_x('_l'); print("sign", sign, "wrist_x_l", round(ws[sign] / M, 1))
sg = 1 if ws[1] < ws[-1] else -1
for pb in ub: pb.rotation_euler = (0, math.radians(50) * sg * (1 if pb.name.endswith('_l') else -1), 0)
bpy.context.view_layer.update(); poke("brazos_abajo")
for pb in ub: pb.rotation_euler = (0, 0, 0); pb.rotation_mode = modes[pb.name]
sc.frame_set(1); bpy.context.view_layer.update(); print("muneca_l tras reset", round(wrist_x('_l') / M, 1))
# ---- tris
tr = lambda os_: sum(len(p.vertices) - 2 for o in os_ for p in o.data.polygons)
print("tris ropa", tr(outf), "equipo", tr(equ), "cuerpo", tr([body]))
# ---- renders Workbench: metal % y siluetas
sc.render.engine = 'BLENDER_WORKBENCH'; sh = sc.display.shading; sh.light = 'FLAT'; sh.color_type = 'OBJECT'; sh.show_cavity = False
sc.view_settings.view_transform = 'Standard'
cam = bpy.data.objects.new('cm', bpy.data.cameras.new('cm')); sc.collection.objects.link(cam); sc.camera = cam
cam.data.type = 'ORTHO'; cam.data.ortho_scale = 0.125; cam.data.clip_end = 5
meshes = [o for o in sc.objects if o.type == 'MESH']
def shoot(d, path, res=700):
    sc.render.resolution_x = res; sc.render.resolution_y = res; ctr = Vector((0, -0.0, 0.052)); d = Vector(d).normalized()
    cam.location = ctr + d * 0.5; cam.rotation_euler = (ctr - cam.location).to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = path; bpy.ops.render.render(write_still=True)
    im = bpy.data.images.load(path); a = np.array(im.pixels[:]).reshape(res, res, 4); bpy.data.images.remove(im); return a
sc.render.film_transparent = True
for o in meshes: o.color = (1, 1, 1, 1)
for o in equ:
    if any(k in o.name for k in ('hook', 'winch', 'thimble')): o.color = (1, 0, 0, 1)
for nm_, d in (('front', (0, -1, 0)), ('back', (0, 1, 0))):
    a = shoot(d, WK + "metal_" + nm_ + ".png"); vis = a[..., 3] > 0.5; red = vis & (a[..., 0] > 0.8) & (a[..., 1] < 0.3)
    print("metal visible", nm_, round(100 * red.sum() / vis.sum(), 2), "%")
sc.world = sc.world or bpy.data.worlds.new('w'); sc.world.use_nodes = False; sc.world.color = (1, 1, 1)
sc.render.film_transparent = False; sh.color_type = 'SINGLE'; sh.single_color = (0, 0, 0)
shoot((0.7, 0.7, 0.1), WK + "sil_a.png", 250); shoot((-0.7, 0.7, 0.1), WK + "sil_b.png", 250)
for o in meshes: o.color = (0.8, 0.8, 0.8, 1)
# ---- guardado y glb
sc.render.engine = 'CYCLES'
for o in (cam,): bpy.data.objects.remove(o)
bpy.ops.wm.save_as_mainfile(filepath="./art/source/3d/characters/tiny_human_outfit_v1.blend")
bpy.ops.object.select_all(action='DESELECT'); sel = [rig]
for o in bpy.data.objects:
    if o.type == 'MESH' and not any(k in o.name.lower() for k in ('hair_cap', 'eye_', 'floor', 'plane')): sel.append(o)
for o in sel: o.select_set(True)
bpy.context.view_layer.objects.active = rig
print("glb:", [o.name for o in sel])
glb = "./art/source/3d/characters/_export/tiny_human_outfit_v1.glb"
bpy.ops.export_scene.gltf(filepath=glb, export_format='GLB', use_selection=True, export_apply=False, export_animations=True, export_yup=True)
print("glb bytes", os.path.getsize(glb))
