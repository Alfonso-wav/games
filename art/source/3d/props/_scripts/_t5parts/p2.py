

# ----------------------------------------------------------------------------- escena, luz, mundo, camara
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    G['MATC'].clear()


def mk_light(kind, name, loc, energy, col, size=.05, target=None, size_y=None, hide=True, angle=1.5):
    ld = bpy.data.lights.new(name, kind)
    ld.energy = energy
    ld.color = hexc(col)[:3]
    if kind == 'POINT':
        ld.shadow_soft_size = size
    elif kind == 'AREA':
        ld.shape = 'RECTANGLE' if size_y else 'SQUARE'
        ld.size = size
        if size_y:
            ld.size_y = size_y
    elif kind == 'SUN':
        ld.angle = radians(angle)
    ob = bpy.data.objects.new(name, ld)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = loc
    if target is not None:
        ob.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    if hide:
        ob.visible_camera = False
    return ob


def world(strength, fog, hor='5E7899', mid='233450', top='080C15'):
    w = bpy.data.worlds.new('W')
    bpy.context.scene.world = w
    w.use_nodes = True
    N, L = w.node_tree.nodes, w.node_tree.links
    N.clear()
    out = N.new('ShaderNodeOutputWorld')
    bg = N.new('ShaderNodeBackground')
    bg.inputs['Strength'].default_value = strength
    tc = N.new('ShaderNodeTexCoord')
    sp = N.new('ShaderNodeSeparateXYZ')
    L.new(tc.outputs['Generated'], sp.inputs[0])
    mr = N.new('ShaderNodeMapRange')
    mr.inputs['From Min'].default_value = -.02
    mr.inputs['From Max'].default_value = .95
    mr.clamp = True
    L.new(sp.outputs['Z'], mr.inputs['Value'])
    cr = N.new('ShaderNodeValToRGB')
    cr.color_ramp.elements[0].position = 0.0
    cr.color_ramp.elements[0].color = hexc(hor)
    cr.color_ramp.elements[1].position = 1.0
    cr.color_ramp.elements[1].color = hexc(top)
    e = cr.color_ramp.elements.new(.32)
    e.color = hexc(mid)
    L.new(mr.outputs['Result'], cr.inputs['Fac'])
    L.new(cr.outputs['Color'], bg.inputs['Color'])
    L.new(bg.outputs[0], out.inputs['Surface'])
    if fog > 0:
        v = N.new('ShaderNodeVolumePrincipled')
        v.inputs['Density'].default_value = fog
        v.inputs['Color'].default_value = hexc('9AA3B0')
        v.inputs['Anisotropy'].default_value = .45
        L.new(v.outputs[0], out.inputs['Volume'])
    return w


def mat_fogvol(key):
    m, N, L = G['_basic'](key)
    o = N.new('ShaderNodeOutputMaterial')
    v = N.new('ShaderNodeVolumeScatter')
    v.inputs['Color'].default_value = hexc('6E7684')
    v.inputs['Anisotropy'].default_value = .3
    tc = N.new('ShaderNodeTexCoord')
    mp = N.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (.22, .22, .6)
    L.new(tc.outputs['Object'], mp.inputs['Vector'])
    nz = N.new('ShaderNodeTexNoise')
    nz.inputs['Scale'].default_value = 1.0
    nz.inputs['Detail'].default_value = 3
    L.new(mp.outputs[0], nz.inputs['Vector'])
    ra = N.new('ShaderNodeMapRange')
    ra.inputs['From Min'].default_value = .38
    ra.inputs['From Max'].default_value = .75
    ra.inputs['To Min'].default_value = 0.0
    ra.inputs['To Max'].default_value = .3
    L.new(nz.outputs['Fac'], ra.inputs['Value'])
    sc = N.new('ShaderNodeSeparateXYZ')
    L.new(tc.outputs['Object'], sc.inputs[0])
    hz = N.new('ShaderNodeMapRange')
    hz.inputs['From Min'].default_value = 0.0
    hz.inputs['From Max'].default_value = 1.4
    hz.inputs['To Min'].default_value = 1.0
    hz.inputs['To Max'].default_value = 0.0
    L.new(sc.outputs['Z'], hz.inputs['Value'])
    mu = N.new('ShaderNodeMath')
    mu.operation = 'MULTIPLY'
    L.new(ra.outputs['Result'], mu.inputs[0])
    L.new(hz.outputs['Result'], mu.inputs[1])
    L.new(mu.outputs[0], v.inputs['Density'])
    L.new(v.outputs[0], o.inputs['Volume'])
    return m


SPECIAL['fogvol'] = mat_fogvol
SPECIAL['water'] = lambda k: G['mat_flat'](k, '070A0D', .04, 0.)
SPECIAL['dial'] = lambda k: G['mat_emit'](k, 'FFB070', 1.0)


def mat_terrain(key):
    """suelo lejano: el mismo barro, pero se funde con el color del horizonte a partir de 50 m."""
    m = G['std_mat'](key, **dict(SPEC['dirt'], sc=(.3, .3, .3)))
    N, L = m.node_tree.nodes, m.node_tree.links
    out = next(n for n in N if n.type == 'OUTPUT_MATERIAL')
    src = out.inputs['Surface'].links[0].from_socket
    em = N.new('ShaderNodeEmission')
    em.inputs['Color'].default_value = hexc('5C6F90')
    em.inputs['Strength'].default_value = 1.0
    tc = N.new('ShaderNodeTexCoord')
    ln = N.new('ShaderNodeVectorMath')
    ln.operation = 'LENGTH'
    L.new(tc.outputs['Object'], ln.inputs[0])
    mr = N.new('ShaderNodeMapRange')
    mr.clamp = True
    mr.inputs['From Min'].default_value = 50.0
    mr.inputs['From Max'].default_value = 230.0
    L.new(ln.outputs['Value'], mr.inputs['Value'])
    mx = N.new('ShaderNodeMixShader')
    L.new(mr.outputs['Result'], mx.inputs['Fac'])
    L.new(src, mx.inputs[1])
    L.new(em.outputs[0], mx.inputs[2])
    L.new(mx.outputs[0], out.inputs['Surface'])
    return m


def mat_steam(key):
    m, N, L = G['_basic'](key)
    o = N.new('ShaderNodeOutputMaterial')
    v = N.new('ShaderNodeVolumeScatter')
    v.inputs['Color'].default_value = hexc('C8D4E8')
    v.inputs['Anisotropy'].default_value = .4
    tc = N.new('ShaderNodeTexCoord')
    n1 = N.new('ShaderNodeTexNoise')
    n1.inputs['Scale'].default_value = 1.6
    n1.inputs['Detail'].default_value = 4
    L.new(tc.outputs['Object'], n1.inputs['Vector'])
    n2 = N.new('ShaderNodeTexNoise')
    n2.inputs['Scale'].default_value = 5.0
    n2.inputs['Detail'].default_value = 2
    L.new(tc.outputs['Object'], n2.inputs['Vector'])
    a = N.new('ShaderNodeMath')
    a.operation = 'MULTIPLY'
    a.inputs[1].default_value = .35
    L.new(n2.outputs['Fac'], a.inputs[0])
    b = N.new('ShaderNodeMath')
    b.operation = 'MULTIPLY_ADD'
    b.inputs[1].default_value = .65
    L.new(n1.outputs['Fac'], b.inputs[0])
    L.new(a.outputs[0], b.inputs[2])
    mr = N.new('ShaderNodeMapRange')
    mr.clamp = True
    mr.inputs['From Min'].default_value = .4
    mr.inputs['From Max'].default_value = .65
    mr.inputs['To Min'].default_value = 0.0
    mr.inputs['To Max'].default_value = STEAM_D
    L.new(b.outputs[0], mr.inputs['Value'])
    L.new(mr.outputs['Result'], v.inputs['Density'])
    L.new(v.outputs[0], o.inputs['Volume'])
    return m


STEAM_D = 4.5
SPECIAL['terrain'] = mat_terrain
SPECIAL['steam'] = mat_steam


def set_render(exp, w, h, samples):
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    G['setup_gpu'](sc)
    cy = sc.cycles
    cy.samples = samples
    cy.use_adaptive_sampling = True
    cy.adaptive_threshold = .03
    cy.use_denoising = True
    try:
        cy.denoiser = 'OPENIMAGEDENOISE'
    except Exception:
        pass
    cy.max_bounces = 8
    cy.volume_bounces = 1
    cy.caustics_reflective = cy.caustics_refractive = False
    cy.sample_clamp_indirect = 4.0
    vs = sc.view_settings
    vs.view_transform = 'AgX'
    try:
        looks = [i.identifier for i in vs.bl_rna.properties['look'].enum_items]
        pick = [x for x in looks if 'High Contrast' in x and 'Very' not in x]
        if pick:
            vs.look = pick[0]
    except Exception as ex:
        print('look', ex)
    vs.exposure = exp
    sc.render.resolution_x, sc.render.resolution_y = w, h
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = 'PNG'


def mk_cam(name, loc, tgt, lens=24):
    cd = bpy.data.cameras.new(name)
    cd.lens = lens
    cd.clip_start = .05
    cd.clip_end = 400
    ob = bpy.data.objects.new(name, cd)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = loc
    ob.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    return ob


FLAT = {
    'clap': ('3A2F25', .8, 0), 'clap_rot': ('1B1612', .9, 0), 'oak': ('4A3A2C', .55, 0), 'walnut': ('3B2A1F', .5, 0),
    'mahog': ('3A2018', .5, 0), 'burnt': ('1B1511', .75, 0), 'brass': ('8A7440', .4, 1), 'copper': ('7A5240', .38, 1),
    'patina': ('4F6B5C', .6, .5), 'iron': ('34373C', .5, 1), 'rust': ('5E3A22', .85, .3), 'soot': ('17181B', .9, 0),
    'stone': ('55555A', .9, 0), 'stone2': ('3C3D40', .9, 0), 'plaster': ('2A2723', .95, 0), 'stain': ('1B130D', .25, 0),
    'brick': ('4A2E26', .9, 0), 'slate': ('202329', .5, 0), 'slate_b': ('1B1E23', .55, 0), 'slate_c': ('1E2622', .5, 0),
    'mud': ('1A140F', .5, 0), 'cloth': ('3A332B', .95, 0), 'leather': ('3A2A20', .7, 0), 'leatherb': ('2A1F18', .75, 0),
    'bone': ('8A8576', .8, 0), 'blanket': ('3A2F2A', .95, 0), 'leatherd': ('241912', .7, 0), 'water': ('070A0D', .05, 0),
    'dirt': ('1A1510', .93, 0), 'terrain': ('1A1510', .93, 0), 'dial': ('D9B27A', .6, 0),
}


def export_glb(path):
    sc = bpy.context.scene
    cache = {}
    sel = []
    for ob in bpy.context.view_layer.objects:
        if ob.type != 'MESH':
            continue
        key = ob.name.split('.')[0]
        if key in ('sky', 'fogvol', 'steam'):
            continue
        for i, sl in enumerate(ob.material_slots):
            if key not in cache:
                hx, ro, me = FLAT.get(key, ('3A3A3A', .8, 0))
                m = bpy.data.materials.new('flat_' + key)
                m.use_nodes = True
                b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
                b.inputs['Base Color'].default_value = hexc(hx)
                b.inputs['Roughness'].default_value = ro
                b.inputs['Metallic'].default_value = me
                if key == 'glass':
                    b.inputs['Alpha'].default_value = .18
                    m.blend_method = 'BLEND' if hasattr(m, 'blend_method') else None
                if key in ('win_lit', 'win_dim', 'gas', 'fire', 'filament'):
                    b.inputs['Emission Color'].default_value = hexc({'fire': 'FF6A1F'}.get(key, 'FF9A45'))
                    b.inputs['Emission Strength'].default_value = 8.0
                cache[key] = m
            sl.link = 'DATA'
            ob.data.materials[i] = cache[key]
        sel.append(ob)
    bpy.ops.object.select_all(action='DESELECT')
    for ob in sel:
        ob.select_set(True)
    for ob in bpy.context.view_layer.objects:
        if ob.type == 'EMPTY' and (ob.name == 'Door_Main' or ob.name.startswith('Source_')):
            ob.select_set(True)
    bpy.context.view_layer.objects.active = sel[0]
    bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', use_selection=True, export_apply=True,
                              export_yup=True, export_lights=False, export_cameras=False, export_extras=True)
