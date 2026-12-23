# tento_v31_mast_prev.py - T-037.A14cc / Bruno. Previews of the mast (read-only on every .blend; nothing is saved).
#   blender -b art/source/3d/characters/tento_v31_game_rig_c.blend --python tento_v31_mast_prev.py
# Writes art/source/3d/_previews/tento_v31_mast_{deployed,detail,folded,sil100,sil100_x4,sil100_side}.png and prints MEAST lines (measures).
import bpy, bmesh, math, json
import numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
D = './art/source/3d/characters'; PV = './art/source/3d/_previews/'
def P(*a): print(*a, flush=True)
info = json.load(open(D + '/_scripts/tento_v31_mast_bones.json'))
Zl = Vector(info['frame']['Z']); SL = info['slide_m']
with bpy.data.libraries.load(D + '/tento_v31_mast.blend', link=False) as (s, d): d.objects = ['Tento_mast']
with bpy.data.libraries.load(D + '/tento_v31c_props.blend', link=False) as (s, d): d.objects = ['Tento_quiver', 'Tento_flags', 'Tento_harness']
sc = bpy.context.scene
for o in bpy.data.objects:
    if o.users_collection == () : pass
mast = bpy.data.objects['Tento_mast']; body = bpy.data.objects['Tento_game']
for n in ('Tento_quiver', 'Tento_flags', 'Tento_harness'): sc.collection.objects.link(bpy.data.objects[n])
sc.collection.objects.link(mast); mast.parent = None
for o in bpy.data.objects:
    if o.type == 'MESH':
        for m in list(o.modifiers):
            if m.type in ('PARTICLE_SYSTEM', 'ARMATURE'): o.modifiers.remove(m)
if 'Tento_high' in bpy.data.objects: bpy.data.objects['Tento_high'].hide_render = True; bpy.data.objects['Tento_high'].hide_viewport = True
# ---- measures: folded mast vs body and quiver
def verts_w(ob):
    me = ob.data; out = []
    for v in me.vertices:
        w = {ob.vertex_groups[g.group].name: g.weight for g in v.groups}; out.append((ob.matrix_world @ v.co, w))
    return out
mv = verts_w(mast)
dg = bpy.context.evaluated_depsgraph_get()
tree = BVHTree.FromObject(body, dg)
md = min(tree.find_nearest(p)[3] for p, w in mv); P('MEAS folded: min distance mast->body (m) =', round(md, 4))
qo = bpy.data.objects['Tento_quiver']
qh = Vector(json.load(open(D + '/_scripts/tento_v31_props_bones.json'))['bones']['quiver']['head'])
# radial clearance inside the quiver (r 0.070) for mast verts below the mouth (axis a < 0.58)
worst = 0
for p, w in mv:
    a = (p - qh).dot(Zl)
    if a < 0.58 and 'mast_flag' not in w: worst = max(worst, ((p - qh) - a * Zl).length)
P('MEAS folded: max radial of mast inside quiver (m) =', round(worst, 4), '(quiver inner ~0.070)')
zs = [p.dot(Zl) for p, w in mv]; P('MEAS folded: length along axis =', round(max(zs) - min(zs), 3))
qm = max(0.0, 0.0)
asa = [p for p, w in mv if 'mast_root' in w and (p - qh).dot(Zl) > 0.625 and (p - qh).length > 0]
P('MEAS folded: top of mast above quiver mouth (a=0.625) =', round(max((p - qh).dot(Zl) for p, w in mv if 'mast_flag' not in w) - 0.625, 3))
tp = [ (p - qh).dot(Zl) for p, w in mv if abs(sum(w.values()) - 1) < 1e-3 and w.get('mast_root', 0) == 1 and 0.04 < ((p - qh) - (p - qh).dot(Zl) * Zl).length < 1 ]
qtree = BVHTree.FromObject(qo, bpy.context.evaluated_depsgraph_get())
qd = min(qtree.find_nearest(p)[3] for p, w in mv if 'mast_flag' not in w and (p - qh).dot(Zl) < 0.55)
P('MEAS folded: min BVH distance mast->quiver wall below mouth (m) =', round(qd, 4))
# ---- deployed copy (rigid): ext+flag verts slide +SL along the axis, then stand vertical at the pose spot
dep = mast.copy(); dep.data = mast.data.copy(); dep.name = 'mast_dep'; sc.collection.objects.link(dep)
for v, (p, w) in zip(dep.data.vertices, mv):
    k = w.get('mast_ext', 0) + w.get('mast_flag', 0)
    v.co = dep.matrix_world.inverted() @ (p + Zl * SL * min(1, k))
rot = Zl.rotation_difference(Vector((0, 0, 1))).to_matrix().to_4x4()
Bw = Vector(info['frame']['B'])
def place(x, y, zbase=0.034):
    dep.matrix_world = Matrix.Translation(Vector((x, y, zbase))) @ rot @ Matrix.Translation(-Bw)
place(0.25, -0.32)
dpv = [dep.matrix_world @ v.co for v in dep.data.vertices]
P('MEAS deployed: height of tip over ground =', round(max(p.z for p in dpv), 3), 'length along axis =', round(max(p.z for p in dpv) - min(p.z for p in dpv), 3))
body_hz = max((body.matrix_world @ v.co).z for v in body.data.vertices if (body.matrix_world @ v.co).y < -0.2)
P('MEAS body head-region top z =', round(body_hz, 3))
tris = sum(len(p.vertices) - 2 for p in mast.data.polygons); P('MEAS tris =', tris)
xs = [p.x for p in dpv]; P('MEAS deployed tube radius check: lower 0.045 upper 0.040 collar 0.056 (by construction)')
# ---- render helpers
eng = None
for e in ('BLENDER_EEVEE', 'BLENDER_EEVEE_NEXT', 'BLENDER_WORKBENCH'):
    try: sc.render.engine = e; eng = e; break
    except TypeError: continue
P('ENGINE', eng)
sc.render.image_settings.file_format = 'PNG'; sc.render.film_transparent = False
w = bpy.data.worlds.new('w'); w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (0.012, 0.013, 0.016, 1); w.node_tree.nodes['Background'].inputs[1].default_value = 1.0; sc.world = w
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam
def look(obj, loc, tgt):
    obj.location = loc; obj.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
lights = []
def mklight(kind, loc, tgt, energy, color, size=0.5):
    l = bpy.data.lights.new('l', kind); l.energy = energy; l.color = color
    if kind == 'SUN': l.angle = 0.1
    else: l.shadow_soft_size = size
    o = bpy.data.objects.new('l', l); sc.collection.objects.link(o); look(o, loc, tgt); lights.append(o); return o
def clear_lights():
    for o in lights: bpy.data.objects.remove(o)
    lights.clear()
def shot(name, w_, h_, loc, tgt, lens=None, ortho=None, hide=()):
    sc.render.resolution_x, sc.render.resolution_y = w_, h_
    cam.data.type = 'ORTHO' if ortho else 'PERSP'
    if ortho: cam.data.ortho_scale = ortho
    else: cam.data.lens = lens
    look(cam, loc, tgt)
    for o in bpy.data.objects:
        if o.type == 'MESH': o.hide_render = o.name in hide
    sc.render.filepath = PV + name; bpy.ops.render.render(write_still=True); P('RENDER', name)
def dark_light(key_dir=(-1, -0.4, 0.5)):
    clear_lights()
    mklight('SUN', (-3, -1.2, 2.0), (0, 0, 0.9), 3.2, (0.78, 0.86, 1.0))
    mklight('SUN', (3, 2.5, 1.0), (0, 0, 0.9), 1.4, (1.0, 0.62, 0.38))
# 1) deployed alone, front 3/4 (mast only)
place(0.0, 0.0); dark_light()
others = [o.name for o in bpy.data.objects if o.type == 'MESH' and o.name != 'mast_dep']
shot('tento_v31_mast_deployed.png', 640, 960, (0.55, -3.6, 0.78), (0, 0, 0.78), lens=70, hide=others)
# 2) detail of the head: banner, crossbar, collar
shot('tento_v31_mast_detail.png', 960, 640, (-0.5, -1.35, 1.12), (0, -0.06, 1.1), lens=60, hide=others)
# 3) folded in the quiver on the body (back 3/4 view); the flag is furled by pose: scale (0.22, 0.15, 1) about the bar
fb = info['bones']['mast_flag']; hd = Vector(fb['head']); Xl = Vector(info['frame']['X']); Yl = Vector(info['frame']['Y'])
fm = mast.copy(); fm.data = mast.data.copy(); fm.name = 'mast_furl'; sc.collection.objects.link(fm)
for v, (p, w_) in zip(fm.data.vertices, mv):
    k = w_.get('mast_flag', 0)
    if k > 0:
        d = p - hd; x, y, z = d.dot(Xl) * 0.22, d.dot(Yl), d.dot(Zl) * 0.15
        v.co = hd + Xl * x + Yl * y + Zl * z
mast.hide_render = True
dep.hide_render = True
place(0.25, -0.32)
shot('tento_v31_mast_folded.png', 900, 900, (1.6, 1.9, 1.15), (0.0, 0.42, 0.95), lens=50, hide=('mast_dep', 'Tento_high', 'Tento_mast'))
# 4) silhouettes at 100 px: Tento standing, mast deployed in front of the chest, flat black on white
for o in bpy.data.objects:
    if o.type == 'MESH': o.hide_render = True
sc.render.engine = 'BLENDER_WORKBENCH'
sh = sc.display.shading; sh.light = 'FLAT'; sh.color_type = 'SINGLE'; sh.single_color = (0, 0, 0); sh.background_type = 'WORLD'
w.node_tree.nodes['Background'].inputs[0].default_value = (1, 1, 1, 1); w.color = (1, 1, 1)
sc.view_settings.view_transform = 'Standard'; sc.display_settings.display_device = 'sRGB'
sc.display.render_aa = 'OFF' if False else '8'
def sil(name, loc, tgt, mast_on=True):
    for o in bpy.data.objects:
        if o.type == 'MESH': o.hide_render = o.name in ('Tento_high', 'mast_dep', 'Tento_mast', 'mast_furl')
    dep.hide_render = not mast_on
    shot(name, 100, 100, loc, tgt, ortho=1.7, hide=tuple(o.name for o in bpy.data.objects if o.type == 'MESH' and (o.name in ('Tento_high', 'Tento_mast', 'mast_furl') or (o.name == 'mast_dep' and not mast_on))))
place(0.0, -0.32)
sil('tento_v31_mast_sil100.png', (0, -6, 0.75), (0, 0, 0.75))
sil('tento_v31_mast_sil100_side.png', (-6, 0, 0.75), (0, 0, 0.75))
place(0.56, -0.32)
sil('tento_v31_mast_sil100_beside.png', (0, -6, 0.75), (0, 0, 0.75))
place(0.0, -0.32)
sil('tento_v31_mast_sil100_nomast.png', (0, -6, 0.75), (0, 0, 0.75), mast_on=False)
# 4x nearest-neighbour copy for the eyes
im = bpy.data.images.load(PV + 'tento_v31_mast_sil100.png'); a = np.array(im.pixels[:]).reshape(100, 100, 4)
big = np.repeat(np.repeat(a, 4, 0), 4, 1); o = bpy.data.images.new('x4', 400, 400); o.pixels.foreach_set(big.ravel().astype(np.float32)); o.filepath_raw = PV + 'tento_v31_mast_sil100_x4.png'; o.file_format = 'PNG'; o.save()
# bar width in px at 100 px height
col = (a[..., 0] < 0.5)
rows_ = [r for r in range(100)]
P('MEAST sil100 black px per row (top->bottom):', [int(col[r].sum()) for r in range(0, 100, 5)])
P('DONE')
