# tento_v31c_leg_02_skinprev.py: blender -b tento_v31_game_rig_c.blend --python this -- <out_prefix>   (Cycles, skin only, raking light: old normal vs c normal on the left leg)
exec(open('./art/source/3d/characters/_scripts/tento_v31c_common.py').read())
pre = sys.argv[sys.argv.index('--') + 1]; T = './art/source/2d/textures/'
sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = 40; sc.cycles.device = 'CPU'; sc.cycles.use_denoising = False
sc.render.resolution_x = sc.render.resolution_y = 900; sc.view_settings.view_transform = 'Standard'
for o in bpy.data.objects:
    if o.name != 'Tento_game': o.hide_render = True
    for m in getattr(o, 'modifiers', []):
        if m.type == 'PARTICLE_SYSTEM': m.show_render = False
body = bpy.data.objects['Tento_game']
mat = bpy.data.materials.new('skinprev'); mat.use_nodes = True; nt = mat.node_tree; nt.nodes.clear()
out = nt.nodes.new('ShaderNodeOutputMaterial'); bs = nt.nodes.new('ShaderNodeBsdfPrincipled'); bs.inputs['Base Color'].default_value = (0.30, 0.20, 0.16, 1); bs.inputs['Roughness'].default_value = 0.55
im = nt.nodes.new('ShaderNodeTexImage'); nm = nt.nodes.new('ShaderNodeNormalMap'); nt.links.new(im.outputs[0], nm.inputs['Color']); nt.links.new(nm.outputs[0], bs.inputs['Normal']); nt.links.new(bs.outputs[0], out.inputs[0]); nm.inputs['Strength'].default_value = 1.0
body.data.materials.clear(); body.data.materials.append(mat)
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs['Color'].default_value = (0.02, 0.02, 0.025, 1)
sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); sc.collection.objects.link(sun); sun.data.energy = 4.0; sun.rotation_euler = (math.radians(75), 0, math.radians(-60))
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = 'ORTHO'; cam.data.ortho_scale = 0.62
cam.location = (2.4, -2.4, 0.33); cam.rotation_euler = (Vector((0.2, 0, 0.26)) - Vector(cam.location)).to_track_quat('-Z', 'Y').to_euler()
for tag, f in (('old', 'tento_v31_normal.png'), ('new', 'tento_v31c_leg_normal.png')):
    img = bpy.data.images.load(T + f, check_existing=False); img.colorspace_settings.name = 'Non-Color'; im.image = img
    sc.render.filepath = '%s_skin_%s.png' % (pre, tag); bpy.ops.render.render(write_still=True)
