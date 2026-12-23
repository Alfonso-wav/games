# tento_v31_rigd_hand_prev.py: blender -b tento_v31_game_rig_d.blend --python this   (rest preview + pose test)
# tento_v31d_prev.py (T-079a / Bruno): head + hand previews, warm bulb (2700 K), old flat skin vs v31d. T-079i: rig_d (T-079p), same light
import bpy, math, numpy as np
from mathutils import Vector
T = './art/source/2d/textures/'; PV = './art/source/3d/_previews/'
sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = 96; sc.cycles.use_denoising = True
pr = bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type = 'OPTIX'; pr.get_devices()
for d in pr.devices: d.use = (d.type == 'OPTIX')
sc.cycles.device = 'GPU'; sc.view_settings.view_transform = 'Standard'
for o in bpy.data.objects:
    if o.name not in ('Tento_game', 'Tento_toes'): o.hide_render = True
    for m in getattr(o, 'modifiers', []):
        if m.type in ('PARTICLE_SYSTEM', 'ARMATURE'): m.show_render = False
body = bpy.data.objects['Tento_game']; me = body.data; n = len(me.vertices)
def img(f, nc):
    i = bpy.data.images.load(T + f, check_existing=False)
    if nc: i.colorspace_settings.name = 'Non-Color'
    return i
def mk(new):
    m = bpy.data.materials.new('p'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial'); b = nt.nodes.new('ShaderNodeBsdfPrincipled'); nt.links.new(b.outputs[0], out.inputs[0])
    if new:
        ta = nt.nodes.new('ShaderNodeTexImage'); ta.image = img('tento_v31d_albedo.png', False); nt.links.new(ta.outputs[0], b.inputs['Base Color'])
        to = nt.nodes.new('ShaderNodeTexImage'); to.image = img('tento_v31d_orm.png', True); sp = nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(to.outputs[0], sp.inputs[0]); nt.links.new(sp.outputs[1], b.inputs['Roughness'])
        tn = nt.nodes.new('ShaderNodeTexImage'); tn.image = img('tento_v31d_normal.png', True)
    else:
        b.inputs['Base Color'].default_value = (0.38, 0.22, 0.20, 1); b.inputs['Roughness'].default_value = 0.42     # the old flat pink-rubber look
        tn = nt.nodes.new('ShaderNodeTexImage'); tn.image = img('tento_v31_normal.png', True)
    nm = nt.nodes.new('ShaderNodeNormalMap'); nt.links.new(tn.outputs[0], nm.inputs['Color']); nt.links.new(nm.outputs[0], b.inputs['Normal'])
    b.inputs['Subsurface Weight'].default_value = 0.12; b.inputs['Subsurface Radius'].default_value = (0.5, 0.32, 0.25)
    return m
mats = {}
w = bpy.data.worlds.new('w'); w.use_nodes = True; sc.world = w; bg = w.node_tree.nodes['Background']; bg.inputs[0].default_value = (0.012, 0.014, 0.02, 1); bg.inputs[1].default_value = 1.0
bulb = bpy.data.objects.new('bulb', bpy.data.lights.new('bulb', 'POINT')); sc.collection.objects.link(bulb); bulb.data.color = (1.0, 0.70, 0.42); bulb.data.energy = 48; bulb.data.shadow_soft_size = 0.04
fill = bpy.data.objects.new('fill', bpy.data.lights.new('fill', 'AREA')); sc.collection.objects.link(fill); fill.data.color = (0.55, 0.65, 1.0); fill.data.energy = 6; fill.data.size = 1.0
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.lens = 85
sc.render.resolution_x = sc.render.resolution_y = 900
gi = {g.index: g.name for g in body.vertex_groups}; W = {}
for v in me.vertices:
    for g in v.groups: W.setdefault(gi[g.group], {})[v.index] = g.weight
P = np.empty(n * 3, np.float32); me.vertices.foreach_get('co', P); P = P.reshape(-1, 3); Nn = np.empty(n * 3, np.float32); me.vertices.foreach_get('normal', Nn); Nn = Nn.reshape(-1, 3)
def attr(nm):
    a = np.zeros(n, np.float32); me.attributes[nm].data.foreach_get('value', a); return a
sn = attr('snout') > 0.5; head_t = P[sn].mean(0); pa = attr('palm'); hg = np.zeros(n); 
for k in ('RightHand',): 
    for i, wv in W[k].items(): hg[i] = wv
sel = (pa > 0.4) & (hg > 0.5); hp = P[sel].mean(0); hn = Nn[sel].mean(0); hn /= np.linalg.norm(hn)
print('snout centre', head_t, 'palm', hp, hn, sel.sum())
def shot(path, tgt, camdir, dist, lightoff):
    tgt = Vector(tgt); d = Vector(camdir).normalized(); cam.location = tgt + d * dist
    cam.rotation_euler = (tgt - cam.location).to_track_quat('-Z', 'Y').to_euler()
    up = Vector((0, 0, 1)); side = d.cross(up).normalized() if abs(d.z) < 0.9 else Vector((1, 0, 0))
    bulb.location = tgt + d * 0.45 + side * -0.35 + up * 0.38; fill.location = tgt + d * 0.8 + side * 0.6 - up * 0.1
    fill.rotation_euler = (tgt - fill.location).to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = path; bpy.ops.render.render(write_still=True)

def mk2(kind):
    m = bpy.data.materials.new(kind); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial'); b = nt.nodes.new('ShaderNodeBsdfPrincipled'); nt.links.new(b.outputs[0], out.inputs[0])
    b.inputs['Base Color'].default_value = (0.35, 0.35, 0.35, 1); b.inputs['Roughness'].default_value = 0.5
    if kind == 'normal':
        tn = nt.nodes.new('ShaderNodeTexImage'); tn.image = img('tento_v31d_normal.png', True); nm = nt.nodes.new('ShaderNodeNormalMap'); nt.links.new(tn.outputs[0], nm.inputs['Color']); nt.links.new(nm.outputs[0], b.inputs['Normal'])
    if kind == 'albedo':
        ta = nt.nodes.new('ShaderNodeTexImage'); ta.image = img('tento_v31d_albedo.png', False); nt.links.new(ta.outputs[0], b.inputs['Base Color'])
    if kind == 'uv':
        uv = nt.nodes.new('ShaderNodeUVMap'); em = nt.nodes.new('ShaderNodeEmission'); nt.links.new(uv.outputs[0], em.inputs[0]); nt.links.new(em.outputs[0], out.inputs[0])
    return m
hx = hp
for k in ('flat', 'normal', 'albedo', 'uv'):
    for o in (body, bpy.data.objects.get('Tento_toes')):
        if o: o.data.materials.clear(); o.data.materials.append(mk2(k))
    shot(PV + 'tento_v31d_hand_rigd_%s_T079w.png' % k, hp, tuple(hn * 0.9 + np.array([0, -0.3, 0.2])), 0.50, False)
# UV seam report near the hand
import bmesh
bm = bmesh.new(); bm.from_mesh(me); uvl = bm.loops.layers.uv.active
seam = []
for e in bm.edges:
    if len(e.link_faces) == 2:
        a = [l for l in e.link_loops]
        l0, l1 = a[0], a[1]
        v = e.verts[0]
        u0 = [l[uvl].uv.copy() for l in v.link_loops if l.face in e.link_faces]
        if len(u0) == 2 and (u0[0] - u0[1]).length > 1e-4:
            seam.append(e)
dist = np.array([ (np.array(e.verts[0].co) - hp).dot(np.array(e.verts[0].co) - hp) ** .5 for e in seam])
print('SEAM edges', len(seam), 'within 0.12m of palm', int((dist < 0.12).sum()), 'within 0.06', int((dist < 0.06).sum()))
print('PREV done')
