# tento_v31_props_02_uv_bake.py - T-037.A11 / Bruno. One UV atlas for every Tento_* low prop (2048), then bake normal (high -> low) and AO.
# blender -b SCR/tento_v31_props_scratch.blend --python this -- [res=2048]     writes SCR/tento_v31_props_scratch_uv.blend + art/source/2d/textures/tento_v31_props_{normal_raw,ao}.png
import sys, time
LIB = './art/source/3d/characters/_scripts/tento_v31_props_lib.py'
exec(open(LIB, encoding='utf-8').read())
a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
R = int(a[0]) if a else 2048
t0 = time.time(); O = bpy.data.objects; sc = bpy.context.scene
meta = json.load(open(SCR + '/props_meta.json'))
LOW = [n for n in meta['low']]
# ---- body as AO occluder (copy from the rig file; the rig file is only read)
RIG = D + '/tento_v31_game_rig.blend'
with bpy.data.libraries.load(RIG, link=False) as (src, dst): dst.objects = ['Tento_game', 'Tento_toes']
for o in dst.objects:
    sc.collection.objects.link(o); o.parent = None
    for m in list(o.modifiers): o.modifiers.remove(m)
# ---- UV atlas: smart project -> average scale -> pack
bpy.ops.object.select_all(action='DESELECT')
for n in LOW:
    ob = O[n]; ob.select_set(True)
    if 'UVMap' not in ob.data.uv_layers: ob.data.uv_layers.new(name='UVMap')
bpy.context.view_layer.objects.active = O[LOW[0]]
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0.0, correct_aspect=True, scale_to_bounds=False)
bpy.ops.uv.average_islands_scale(); bpy.ops.uv.pack_islands(margin=0.004, rotate=True)
bpy.ops.object.mode_set(mode='OBJECT')
# texel density and coverage
A3 = 0.0; Auv = 0.0; vmin = [9, 9]; vmax = [-9, -9]
for n in LOW:
    me = O[n].data; uv = me.uv_layers['UVMap'].data
    for p in me.polygons:
        A3 += p.area; pts = [uv[l].uv for l in p.loop_indices]
        for i in range(1, len(pts) - 1):
            Auv += abs((pts[i][0] - pts[0][0]) * (pts[i + 1][1] - pts[0][1]) - (pts[i + 1][0] - pts[0][0]) * (pts[i][1] - pts[0][1])) / 2
        for q in pts: vmin = [min(vmin[0], q[0]), min(vmin[1], q[1])]; vmax = [max(vmax[0], q[0]), max(vmax[1], q[1])]
print('UV area3d %.3f m2  uv area %.3f  density %.0f px/m at %d  bounds %s %s' % (A3, Auv, math.sqrt(Auv / A3) * R, R, vmin, vmax))
# ---- bake
sc.render.engine = 'CYCLES'
pr = bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type = 'OPTIX'; pr.get_devices()
for d in pr.devices: d.use = (d.type == 'OPTIX')
sc.cycles.device = 'GPU'; sc.cycles.use_denoising = False
for o in O:
    if o.type == 'MESH': o.hide_viewport = False
def tmpmat(img):
    m = bpy.data.materials.new('bk_' + img.name); m.use_nodes = True; nt = m.node_tree
    tx = nt.nodes.new('ShaderNodeTexImage'); tx.image = img; nt.nodes.active = tx; tx.select = True; return m
def bake(kind, name, ext_ray, samples=1, margin=8, **kw):
    img = bpy.data.images.new(name, R, R, alpha=False, float_buffer=False); img.colorspace_settings.name = 'Non-Color'
    mt = tmpmat(img); first = True
    for n in LOW:
        lo = O[n]; lo.data.materials.clear(); lo.data.materials.append(mt)
        bpy.ops.object.select_all(action='DESELECT')
        sc.cycles.samples = samples
        if kind == 'NORMAL':
            for h in meta['high'][n]: O[h].hide_render = False; O[h].select_set(True)
            lo.select_set(True); bpy.context.view_layer.objects.active = lo
            ce, md = ext_ray.get(n, (0.006, 0.012))
            bpy.ops.object.bake(type='NORMAL', use_selected_to_active=True, cage_extrusion=ce, max_ray_distance=md, margin=margin, margin_type='EXTEND', use_clear=first, normal_space='TANGENT', target='IMAGE_TEXTURES')
        else:
            lo.select_set(True); bpy.context.view_layer.objects.active = lo
            bpy.ops.object.bake(type='AO', margin=margin, margin_type='EXTEND', use_clear=first, target='IMAGE_TEXTURES')
        first = False
    path = TEX + '/' + name + '.png'; img.filepath_raw = path; img.file_format = 'PNG'; img.save(); print('BAKE', name, round(time.time() - t0, 1)); return img
ER = {'Tento_claws_hand': (0.004, 0.010), 'Tento_claws_foot': (0.003, 0.008), 'Tento_eyes': (0.003, 0.006), 'Tento_lids': (0.003, 0.006), 'Tento_harness': (0.016, 0.034),
      'Tento_tag': (0.005, 0.010), 'Tento_splint': (0.012, 0.026), 'Tento_stick': (0.006, 0.012), 'Tento_quiver': (0.009, 0.018), 'Tento_flags': (0.004, 0.010)}
bake('NORMAL', 'tento_v31_props_normal_raw', ER)
# AO: highs out of the render, body in
for n, hs in meta['high'].items():
    for h in hs: O[h].hide_render = True
bake('AO', 'tento_v31_props_ao', ER, samples=64)
for o in list(O):
    if o.name in ('Tento_game', 'Tento_toes'): o.hide_render = True
bpy.ops.wm.save_as_mainfile(filepath=SCR + '/tento_v31_props_scratch_uv.blend')
print('DONE', round(time.time() - t0, 1))
