# tento_v31_props_05_toefix.py - T-037.A11 bonus / Bruno. Re-bakes ONLY the 10 toe islands of the body atlas (dark smudges at the toe-foot joint:
# rays from the toe base hit the sole of the high mesh with a 12 mm cage). Small cage (4 mm / 9 mm), old maps are the canvas (use_clear=False).
# blender -b tento_v31_game_rig.blend --python this     (read only: nothing saved into the .blend)  ->  tento_v31_{normal,ao}_toefix.png
import bpy, os, time
T = './art/source/2d/textures'; R = 2048; t0 = time.time(); sc = bpy.context.scene; O = bpy.data.objects
sc.render.engine = 'CYCLES'; pr = bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type = 'OPTIX'; pr.get_devices()
for d in pr.devices: d.use = (d.type == 'OPTIX')
sc.cycles.device = 'GPU'; sc.cycles.use_denoising = False
hi, toes = O['Tento_high'], O['Tento_toes']; hi.hide_set(False); hi.hide_viewport = False; hi.hide_render = False
for m in list(toes.modifiers): toes.modifiers.remove(m)
def go(kind, src, dst, **kw):
    im = bpy.data.images.load(T + '/' + src); im.colorspace_settings.name = 'Non-Color'
    m = bpy.data.materials.new('t_' + kind); m.use_nodes = True; nt = m.node_tree; tx = nt.nodes.new('ShaderNodeTexImage'); tx.image = im; nt.nodes.active = tx; tx.select = True
    toes.data.materials.clear(); toes.data.materials.append(m)
    bpy.ops.object.select_all(action='DESELECT'); hi.select_set(True); toes.select_set(True); bpy.context.view_layer.objects.active = toes
    sc.cycles.samples = kw.pop('samples', 1)
    bpy.ops.object.bake(type=kind, use_selected_to_active=True, cage_extrusion=0.004, max_ray_distance=0.009, margin=8, margin_type='EXTEND', use_clear=False, target='IMAGE_TEXTURES', **kw)
    im.filepath_raw = T + '/' + dst; im.file_format = 'PNG'; im.save(); print('TOEFIX', dst, round(time.time() - t0, 1))
go('NORMAL', 'tento_v31_normal.png', 'tento_v31_normal_toefix.png', normal_space='TANGENT')
go('AO', 'tento_v31_ao.png', 'tento_v31_ao_toefix.png', samples=48)
