# Tento v3.1c (T-037.A9 fase 2) - 07 bake high -> low (Tento_game + Tento_toes): normal (tangent, OpenGL), AO, curvature (pointiness), masks. Writes art/source/2d/textures/tento_v31_* + PNG copies in game/assets/textures/tento_v31/.
# blender -b tento_v31_game.blend --python this -- [res=2048]   (nothing saved into the .blend: temp materials)
import bpy, sys, os, shutil, time
a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
R = int(a[0]) if a else 2048
OUT = r'.\art\source\2d\textures'; GAME = r'.\game\assets\textures\tento_v31'
t0 = time.time(); sc = bpy.context.scene
sc.render.engine = 'CYCLES'
pr = bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type = 'OPTIX'; pr.get_devices()
for d in pr.devices: d.use = (d.type == 'OPTIX')
sc.cycles.device = 'GPU'
hi = bpy.data.objects['Tento_high']; lo = bpy.data.objects['Tento_game']; toes = bpy.data.objects['Tento_toes']
hi.hide_set(False); hi.hide_viewport = False; hi.hide_render = False
for m in list(lo.modifiers): lo.modifiers.remove(m)           # no hair in the bake
def tmpmat(name, ob_list, img=None):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial'); return m, nt, out
def setup_low(img):
    m, nt, out = tmpmat('bk_lo', None)
    tx = nt.nodes.new('ShaderNodeTexImage'); tx.image = img; nt.nodes.active = tx; tx.select = True
    em = nt.nodes.new('ShaderNodeEmission'); nt.links.new(em.outputs[0], out.inputs[0])
    for ob in (lo, toes):
        ob.data.materials.clear(); ob.data.materials.append(m)
        for p in ob.data.polygons: p.material_index = 0
def set_high(builder):
    m, nt, out = tmpmat('bk_hi', None); builder(nt, out)
    hi.data.materials.clear(); hi.data.materials.append(m)
    for p in hi.data.polygons: p.material_index = 0
def em_from(nt, out, color_out):
    em = nt.nodes.new('ShaderNodeEmission'); nt.links.new(color_out, em.inputs[0]); nt.links.new(em.outputs[0], out.inputs[0])
def attr(nt, name):
    n = nt.nodes.new('ShaderNodeAttribute'); n.attribute_name = name; return n.outputs['Fac']
def bake(kind, name, builder=None, srgb=False, samples=1, **kw):
    img = bpy.data.images.new(name, R, R, alpha=False, float_buffer=False)
    img.colorspace_settings.name = 'sRGB' if srgb else 'Non-Color'
    setup_low(img)
    if builder: set_high(builder)
    sc.cycles.samples = samples; sc.cycles.use_denoising = False
    first = True
    for tgt in (lo, toes):
        bpy.ops.object.select_all(action='DESELECT'); hi.select_set(True); tgt.select_set(True); bpy.context.view_layer.objects.active = tgt
        bpy.ops.object.bake(type=kind, use_selected_to_active=True, cage_extrusion=0.012, max_ray_distance=0.03, margin=16, margin_type='EXTEND', use_clear=first, target='IMAGE_TEXTURES', **kw)
        first = False
    path = os.path.join(OUT, name + '.png'); img.filepath_raw = path; img.file_format = 'PNG'; img.save(); shutil.copy(path, os.path.join(GAME, name + '.png'))
    print('BAKE', name, round(time.time() - t0, 1)); return img
os.makedirs(GAME, exist_ok=True)
bake('NORMAL', 'tento_v31_normal', normal_space='TANGENT')
bake('AO', 'tento_v31_ao', samples=48)
def curv(nt, out):
    g = nt.nodes.new('ShaderNodeNewGeometry'); cr = nt.nodes.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].position = 0.43; cr.color_ramp.elements[1].position = 0.57
    cr.color_ramp.elements.new(0.5).color = (0.5, 0.5, 0.5, 1); nt.links.new(g.outputs['Pointiness'], cr.inputs[0]); em_from(nt, out, cr.outputs[0])
bake('EMIT', 'tento_v31_curv', builder=curv)
def mk(chs):
    def b(nt, out):
        c = nt.nodes.new('ShaderNodeCombineColor')
        for i, ch in enumerate(chs): nt.links.new(attr(nt, ch), c.inputs[i])
        em_from(nt, out, c.outputs[0])
    return b
bake('EMIT', 'tento_v31_mask', builder=mk(('bare', 'scar', 'crack')))      # R skin without fur, G scars, B cracks / dirt
bake('EMIT', 'tento_v31_mask2', builder=mk(('hand', 'palm', 'rub')))       # R leather hand, G palm, B rubbed / worn
print('bake done', round(time.time() - t0, 1))
