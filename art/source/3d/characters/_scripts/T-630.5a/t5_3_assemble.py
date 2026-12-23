# T-630.5a fase 3: materiales de 4 atlas, poke-through en reposo y en las dos Actions, medidas (mano-manivela, gatillo-diente, tris, huesos),
# metal visible y siluetas, guarda tiny_human_v3.blend y exporta tiny_human_v3a.glb (2 Actions via NLA). Reentrante: parte siempre de t5_a.blend.
import bpy, bmesh, math, os, re, json, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
M = 0.001; TX = "./art/source/2d/textures/tiny_human_v3_"; W = "C:/Users/usuario/humano_lab/t5/"
OUTB = "./art/source/3d/characters/tiny_human_v3.blend"; GLB = "./art/source/3d/characters/_export/tiny_human_v3a.glb"
bpy.ops.wm.open_mainfile(filepath=W + "t5_a.blend")
sc = bpy.context.scene; body = bpy.data.objects['TinyHuman_body']; rig = bpy.data.objects['TinyHuman_body.rig']; ad = rig.animation_data
print("acciones", [a.name for a in bpy.data.actions], "huesos", len(rig.data.bones))
for a in bpy.data.actions: a.use_fake_user = True
outf = [o for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith('outfit_')]
equ = [o for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith('equip_')]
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
mats = {'a': mkmat('v3_clothes_a', 'clothes_a'), 'b': mkmat('v3_clothes_b', 'clothes_b'), 'c': mkmat('v3_clothes_c', 'clothes_c'), 'e': mkmat('v3_equip', 'equip')}
for o in outf + equ:
    n = o.name
    k = 'e' if o in equ else ('a' if 'jersey' in n else ('c' if any(s in n for s in ('peto', 'strap', 'button', 'btnthread')) else 'b'))
    o.data.materials.clear(); o.data.materials.append(mats[k])
    for p in o.data.polygons: p.material_index = 0
    for at in ('aux', 'n0'):
        if at in o.data.attributes: o.data.attributes.remove(o.data.attributes[at])
    print("mat", n, '->', mats[k].name)
P = rig.pose.bones
def setact(nm):
    ad.action = bpy.data.actions[nm]; ad.action_slot = ad.action.slots[0]; sc.frame_set(1); bpy.context.view_layer.update()
def poke(label, only=None):
    dg = bpy.context.evaluated_depsgraph_get(); bvh = BVHTree.FromObject(body, dg); bad = {}; res = {}
    for o in outf:
        if only and o.name not in only: continue
        eo = o.evaluated_get(dg); me = eo.to_mesh(); n = 0; w = 0.0; bad[o.name] = []; mw = eo.matrix_world
        for v in me.vertices:
            co = mw @ v.co; loc, nr, idx, d = bvh.find_nearest(co)
            if loc is not None and d < 1.5 * M and (co - loc).dot(nr) < -0.02 * M: n += 1; w = max(w, d / M); bad[o.name].append((v.index, nr * (d + 0.15 * M)))
        res[o.name] = (n, round(w, 3)); eo.to_mesh_clear()
    print("poke", label, {k: v for k, v in res.items() if v[0]} or "0 en todas"); return bad
rig.data.pose_position = 'REST'; bpy.context.view_layer.update()
for it in range(6):
    bad = poke("reposo it%d" % it)
    if not any(bad.values()): break
    for nm_, idx in bad.items():
        for i, dl in idx: bpy.data.objects[nm_].data.vertices[i].co += dl
    bpy.context.view_layer.update()
rig.data.pose_position = 'POSE'
for an in ('relaxed_pose', 'relaxed_pose_outfit'):
    setact(an); poke("accion " + an)
# ---- mano izquierda sobre la manivela y gatillo-diente
setact('relaxed_pose_outfit')
ow = bpy.data.objects['equip_winch']; wv = [rig.matrix_world.inverted() @ ow.matrix_world @ v.co for v in ow.data.vertices]
top = [v for v in wv if v.z > 51.2 * M]; Hh = sum(top, Vector()) / len(top)
tips = {pb.name: round((pb.tail - Hh).length / M, 2) for pb in P if re.match(r'(thumb|index|middle|ring|pinky)_03_l', pb.name)}
print("MANO-MANIVELA mu\u00f1eca-asa", round((P['hand_l'].head - Hh).length / M, 2), "mm | puntas dedos a asa", tips)
bm_ = bmesh.new(); bm_.from_mesh(ow.data); xs = [v.co.x for v in bm_.verts]; xw = 19.0 * M
rr = []
for v in bm_.verts:
    x, y, z = v.co.x / M, v.co.y / M, v.co.z / M
    r = math.hypot(y + 1.0, z - 46.5)
    if 19.05 <= x <= 19.95 and abs(y + 1.0) < 1.3 and z > 46.5 and r > 3.001: rr.append(r)
bm_.free()
print("GATILLO-DIENTE: r punta gatillo", round(min(rr), 3) if rr else None, "r punta diente 3.000 => holgura", round(min(rr) - 3.0, 3) if rr else None, "mm")
# ---- tris
tr = lambda os_: sum(len(p.vertices) - 2 for o in os_ for p in o.data.polygons)
meshes = [o for o in bpy.data.objects if o.type == 'MESH']
print("TRIS cuerpo", tr([body]), "ropa", tr(outf), "equipo", tr(equ), "pelo", tr([o for o in meshes if o.name in ('hair_cards', 'beard_cards', 'brow_cards')]), "total", tr(meshes), "huesos", len(rig.data.bones))
# ---- profundidad final del tronco
ys = []
for o in outf:
    if any(k in o.name for k in ('jersey', 'trousers', 'peto')):
        ys += [v.co.y / M for v in o.data.vertices if abs(v.co.x) < 9 * M and 40 * M < v.co.z < 76 * M]
print("PROFUNDIDAD tronco final", round(max(ys) - min(ys), 2), "mm")
# ---- metal visible y siluetas (Workbench, pose outfit)
sc.render.engine = 'BLENDER_WORKBENCH'; sh = sc.display.shading; sh.light = 'FLAT'; sh.color_type = 'OBJECT'; sh.show_cavity = False; sc.view_settings.view_transform = 'Standard'
cam = bpy.data.objects.new('cm', bpy.data.cameras.new('cm')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = 'ORTHO'; cam.data.ortho_scale = 0.125; cam.data.clip_end = 5
def shoot(d, path, res=700):
    sc.render.resolution_x = res; sc.render.resolution_y = res; ctr = Vector((0, 0, 0.052)); d = Vector(d).normalized()
    cam.location = ctr + d * 0.5; cam.rotation_euler = (ctr - cam.location).to_track_quat('-Z', 'Y').to_euler(); sc.render.filepath = path; bpy.ops.render.render(write_still=True)
    im = bpy.data.images.load(path); a = np.array(im.pixels[:]).reshape(res, res, 4); bpy.data.images.remove(im); return a
sc.render.film_transparent = True
for o in meshes: o.color = (1, 1, 1, 1)
for o in equ:
    if any(k in o.name for k in ('hook', 'winch', 'thimble')): o.color = (1, 0, 0, 1)
for nm_, dd in (('front', (0, -1, 0)), ('back', (0, 1, 0))):
    a = shoot(dd, W + "metal_" + nm_ + ".png"); vis = a[..., 3] > 0.5; red = vis & (a[..., 0] > 0.8) & (a[..., 1] < 0.3); print("METAL visible", nm_, round(100 * red.sum() / vis.sum(), 2), "%")
sc.world = sc.world or bpy.data.worlds.new('w'); sc.world.use_nodes = False; sc.world.color = (1, 1, 1); sc.render.film_transparent = False
sh.color_type = 'SINGLE'; sh.single_color = (0, 0, 0)
shoot((0.7, 0.7, 0.1), W + "sil_a.png", 250); shoot((-0.7, 0.7, 0.1), W + "sil_b.png", 250); shoot((0.0, 1.0, 0.05), W + "sil_c.png", 250)
bpy.data.objects.remove(cam); sc.render.engine = 'CYCLES'
for o in meshes: o.color = (0.8, 0.8, 0.8, 1)
setact('relaxed_pose_outfit')
bpy.ops.wm.save_as_mainfile(filepath=OUTB)
act_keep = ad.action
for nm_ in ('relaxed_pose', 'relaxed_pose_outfit'):
    a = bpy.data.actions[nm_]; ad.action = None; tk = ad.nla_tracks.new(); tk.name = nm_
    st = tk.strips.new(nm_, 1, a)
    try: st.action_slot = a.slots[0]
    except Exception as e: print("strip slot", e)
ad.action = None
sel = [rig] + meshes; bpy.ops.object.select_all(action='DESELECT')
for o in sel: o.select_set(True)
bpy.context.view_layer.objects.active = rig
os.makedirs(os.path.dirname(GLB), exist_ok=True)
bpy.ops.export_scene.gltf(filepath=GLB, export_format='GLB', use_selection=True, export_apply=False, export_animations=True, export_yup=True, export_animation_mode='NLA_TRACKS')
print("glb bytes", os.path.getsize(GLB), "objetos", len(sel))
# restaurar el .blend con solo la accion activa (sin pistas NLA temporales)
bpy.ops.wm.open_mainfile(filepath=OUTB); print("blend reabierto; acciones", [a.name for a in bpy.data.actions])
