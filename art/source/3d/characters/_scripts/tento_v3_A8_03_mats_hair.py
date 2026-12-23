# Tento v3 concept — 03 materials + hair particles
import bpy, math, time
t0 = time.time()
bpy.ops.wm.open_mainfile(filepath=r'.\art\source\3d\characters\tento_v3_concept.blend')
def lin(h):
    h = h.lstrip('#'); c = [int(h[i:i+2], 16)/255 for i in (0, 2, 4)]
    return [((v/12.92) if v <= 0.04045 else ((v+0.055)/1.055)**2.4) for v in c] + [1.0]
def ng(mat): mat.use_nodes = True; return mat.node_tree
def node(nt, t, **kw):
    n = nt.nodes.new(t)
    for k, v in kw.items(): setattr(n, k, v)
    return n
def inp(n, name, val):
    try: n.inputs[name].default_value = val
    except Exception as e: print('inp fail', n.name, name, e)
def link(nt, a, b): nt.links.new(a, b)
def pm(name, hexc, rough, metal=0.0, bump=0.25, bscale=60.0, dirt=0.35, hex2=None, sss=0.0, sss_rad=(0.8,0.25,0.15), sss_scale=0.01):
    m = bpy.data.materials.new(name); nt = ng(m)
    for n in list(nt.nodes): nt.nodes.remove(n)
    out = node(nt, 'ShaderNodeOutputMaterial'); bs = node(nt, 'ShaderNodeBsdfPrincipled')
    tc = node(nt, 'ShaderNodeTexCoord')
    nz = node(nt, 'ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = bscale; nz.inputs['Detail'].default_value = 8
    nz2 = node(nt, 'ShaderNodeTexNoise'); nz2.inputs['Scale'].default_value = 5.0; nz2.inputs['Detail'].default_value = 4
    link(nt, tc.outputs['Object'], nz.inputs['Vector']); link(nt, tc.outputs['Object'], nz2.inputs['Vector'])
    mix = node(nt, 'ShaderNodeMix', data_type='RGBA'); inp(mix, 'A', lin(hexc)); inp(mix, 'B', lin(hex2 or hexc))
    ramp = node(nt, 'ShaderNodeMapRange'); inp(ramp, 'From Min', 0.35); inp(ramp, 'From Max', 0.65)
    link(nt, nz2.outputs['Fac'], ramp.inputs['Value']); link(nt, ramp.outputs['Result'], mix.inputs['Factor'])
    link(nt, mix.outputs['Result'], bs.inputs['Base Color'])
    inp(bs, 'Roughness', rough); inp(bs, 'Metallic', metal)
    if sss > 0:
        inp(bs, 'Subsurface Weight', sss); inp(bs, 'Subsurface Radius', sss_rad); inp(bs, 'Subsurface Scale', sss_scale)
    bp = node(nt, 'ShaderNodeBump'); bp.inputs['Strength'].default_value = bump; bp.inputs['Distance'].default_value = 0.004
    link(nt, nz.outputs['Fac'], bp.inputs['Height']); link(nt, bp.outputs['Normal'], bs.inputs['Normal'])
    link(nt, bs.outputs['BSDF'], out.inputs['Surface'])
    return m
# ---------- SKIN ----------
sk = bpy.data.materials.new('tento_skin'); nt = ng(sk)
for n in list(nt.nodes): nt.nodes.remove(n)
out = node(nt, 'ShaderNodeOutputMaterial'); bs = node(nt, 'ShaderNodeBsdfPrincipled'); tc = node(nt, 'ShaderNodeTexCoord')
def attr(name):
    a = node(nt, 'ShaderNodeAttribute', attribute_name=name, attribute_type='GEOMETRY'); return a.outputs['Fac']
def mixc(a, b, f):
    m = node(nt, 'ShaderNodeMix', data_type='RGBA')
    if isinstance(a, list): inp(m, 'A', a)
    else: link(nt, a, m.inputs['A'])
    if isinstance(b, list): inp(m, 'B', b)
    else: link(nt, b, m.inputs['B'])
    link(nt, f, m.inputs['Factor']); return m.outputs['Result']
def mth(op, a, b=None, **kw):
    m = node(nt, 'ShaderNodeMath', operation=op, **kw)
    for i, v in enumerate((a, b)):
        if v is None: continue
        if isinstance(v, (int, float)): m.inputs[i].default_value = v
        else: link(nt, v, m.inputs[i])
    return m.outputs['Value']
bare, scar, wr, palm, snout, rub = [attr(n) for n in ('bare', 'scar', 'wr', 'palm', 'snout', 'rub')]
dn = node(nt, 'ShaderNodeTexNoise'); dn.inputs['Scale'].default_value = 14; dn.inputs['Detail'].default_value = 9; link(nt, tc.outputs['Object'], dn.inputs['Vector'])
dirt_f = mth('MULTIPLY', mth('SUBTRACT', dn.outputs['Fac'], 0.42), mth('ADD', mth('MULTIPLY', palm, 2.0), mth('MULTIPLY', bare, 1.0)))
dirt_f = mth('MINIMUM', mth('MAXIMUM', mth('MULTIPLY', dirt_f, 2.2), 0.0), 0.8)
c = mixc(lin('#2E2829'), lin('#A58280'), bare)
c = mixc(c.__class__ and c, lin('#B58F8B'), scar)
c = mixc(c, lin('#6E4D4D'), mth('MULTIPLY', wr, 0.75))
c = mixc(c, lin('#4A4038'), dirt_f)
# palm tint: greyer, calloused
c = mixc(c, lin('#8F7A74'), mth('MULTIPLY', palm, 0.5))
link(nt, c, bs.inputs['Base Color'])
sep = node(nt, 'ShaderNodeSeparateXYZ'); link(nt, tc.outputs['Object'], sep.inputs['Vector'])
wet = node(nt, 'ShaderNodeMapRange'); inp(wet, 'From Min', -0.69); inp(wet, 'From Max', -0.745); inp(wet, 'To Min', 0.5); inp(wet, 'To Max', 0.17)
link(nt, sep.outputs['Y'], wet.inputs['Value'])
rg = mixc([0.5, 0.5, 0.5, 1], [0.0, 0, 0, 1], mth('MULTIPLY', snout, 0.0))  # placeholder
rough = mth('ADD', mth('MULTIPLY', wet.outputs['Result'], snout), mth('MULTIPLY', 0.52, mth('SUBTRACT', 1.0, snout)))
link(nt, rough, bs.inputs['Roughness'])
inp(bs, 'Subsurface Radius', (1.0, 0.25, 0.15)); inp(bs, 'Subsurface Scale', 0.012)
link(nt, mth('MULTIPLY', bare, 0.7), bs.inputs['Subsurface Weight'])
inp(bs, 'Coat Weight', 0.0)
# micro relief: pores (voronoi) + creases (noise)
vo = node(nt, 'ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = 420; link(nt, tc.outputs['Object'], vo.inputs['Vector'])
n3 = node(nt, 'ShaderNodeTexNoise'); n3.inputs['Scale'].default_value = 90; n3.inputs['Detail'].default_value = 10; link(nt, tc.outputs['Object'], n3.inputs['Vector'])
h = mth('ADD', mth('MULTIPLY', vo.outputs['Distance'], 0.6), mth('MULTIPLY', n3.outputs['Fac'], 0.5))
bpn = node(nt, 'ShaderNodeBump'); bpn.inputs['Strength'].default_value = 0.6; bpn.inputs['Distance'].default_value = 0.0012
link(nt, h, bpn.inputs['Height']); link(nt, bpn.outputs['Normal'], bs.inputs['Normal'])
link(nt, bs.outputs['BSDF'], out.inputs['Surface'])
# ---------- FUR ----------
fu = bpy.data.materials.new('tento_fur'); nt = ng(fu)
for n in list(nt.nodes): nt.nodes.remove(n)
out = node(nt, 'ShaderNodeOutputMaterial'); hb = node(nt, 'ShaderNodeBsdfHairPrincipled')
print('hair inputs', [i.name for i in hb.inputs])
try: hb.parametrization = 'COLOR'
except Exception as e: print(e)
hi = node(nt, 'ShaderNodeHairInfo'); tc = node(nt, 'ShaderNodeTexCoord')
sep = node(nt, 'ShaderNodeSeparateXYZ'); link(nt, tc.outputs['Object'], sep.inputs['Vector'])
ramp = node(nt, 'ShaderNodeValToRGB'); ramp.color_ramp.elements[0].color = lin('#141112'); ramp.color_ramp.elements[1].color = lin('#3E3836')
ramp.color_ramp.elements[0].position = 0.1; ramp.color_ramp.elements[1].position = 0.95
rnd = node(nt, 'ShaderNodeMath', operation='MULTIPLY'); rnd.inputs[1].default_value = 0.22
link(nt, hi.outputs['Random'], rnd.inputs[0])
add = node(nt, 'ShaderNodeMath', operation='ADD'); link(nt, hi.outputs['Intercept'], add.inputs[0]); link(nt, rnd.outputs['Value'], add.inputs[1])
sub = node(nt, 'ShaderNodeMath', operation='SUBTRACT'); link(nt, add.outputs['Value'], sub.inputs[0]); sub.inputs[1].default_value = 0.15
link(nt, sub.outputs['Value'], ramp.inputs['Fac'])
# belly lighter (front/low), spine dusty-dark (coal dust on the back), dry earth near ground
bel = node(nt, 'ShaderNodeMapRange'); inp(bel, 'From Min', -0.02); inp(bel, 'From Max', -0.20); link(nt, sep.outputs['Y'], bel.inputs['Value'])
zl = node(nt, 'ShaderNodeMapRange'); inp(zl, 'From Min', 0.78); inp(zl, 'From Max', 0.55); link(nt, sep.outputs['Z'], zl.inputs['Value'])
bm_ = node(nt, 'ShaderNodeMath', operation='MULTIPLY'); link(nt, bel.outputs['Result'], bm_.inputs[0]); link(nt, zl.outputs['Result'], bm_.inputs[1])
col = node(nt, 'ShaderNodeMix', data_type='RGBA'); link(nt, ramp.outputs['Color'], col.inputs['A']); inp(col, 'B', lin('#4A403C')); link(nt, bm_.outputs['Value'], col.inputs['Factor'])
earth = node(nt, 'ShaderNodeMapRange'); inp(earth, 'From Min', 0.45); inp(earth, 'From Max', 0.05); inp(earth, 'To Max', 0.3); link(nt, sep.outputs['Z'], earth.inputs['Value'])
col2 = node(nt, 'ShaderNodeMix', data_type='RGBA'); link(nt, col.outputs['Result'], col2.inputs['A']); inp(col2, 'B', lin('#51463B')); link(nt, earth.outputs['Result'], col2.inputs['Factor'])
coal = node(nt, 'ShaderNodeMapRange'); inp(coal, 'From Min', 0.12); inp(coal, 'From Max', 0.32); inp(coal, 'To Max', 0.7); link(nt, sep.outputs['Y'], coal.inputs['Value'])
zc = node(nt, 'ShaderNodeMapRange'); inp(zc, 'From Min', 0.7); inp(zc, 'From Max', 0.95); link(nt, sep.outputs['Z'], zc.inputs['Value'])
cm = node(nt, 'ShaderNodeMath', operation='MULTIPLY'); link(nt, coal.outputs['Result'], cm.inputs[0]); link(nt, zc.outputs['Result'], cm.inputs[1])
col3 = node(nt, 'ShaderNodeMix', data_type='RGBA'); link(nt, col2.outputs['Result'], col3.inputs['A']); inp(col3, 'B', lin('#0E0D0E')); link(nt, cm.outputs['Value'], col3.inputs['Factor'])
link(nt, col3.outputs['Result'], hb.inputs['Color'])
inp(hb, 'Roughness', 0.5); inp(hb, 'Radial Roughness', 0.45); inp(hb, 'Coat', 0.03); inp(hb, 'Random Roughness', 0.2)
link(nt, hb.outputs['BSDF'], out.inputs['Surface'])
# ---------- OTHERS ----------
M = {}
M['claw'] = pm('tento_claw', '#A89A82', 0.42, hex2='#6E6250', bump=0.5, bscale=140, sss=0.2)
M['lid'] = pm('tento_lid', '#4A3C3C', 0.45, hex2='#2E2626', bump=0.4, bscale=200, sss=0.5, sss_scale=0.008)
M['leather'] = pm('tento_leather', '#3A322C', 0.55, hex2='#5A4E44', bump=0.8, bscale=45)
M['tin'] = pm('tento_tin', '#A3A29B', 0.45, metal=1.0, hex2='#5E5249', bump=0.35, bscale=25)
M['iron'] = pm('tento_iron', '#4A4845', 0.5, metal=1.0, hex2='#5E5249', bump=0.3, bscale=70)
M['rust'] = pm('tento_rust', '#5A4E46', 0.7, metal=0.6, hex2='#4A3F38', bump=0.5, bscale=50)
M['tape'] = pm('tento_tape', '#36322E', 0.85, hex2='#6B655A', bump=0.7, bscale=60)
M['cloth_red'] = pm('tento_flag', '#7A4640', 0.9, hex2='#4E3834', bump=0.5, bscale=120)
M['rag'] = pm('tento_rag', '#7D735F', 0.95, hex2='#4B4538', bump=0.6, bscale=110)
M['cable'] = pm('tento_cable', '#59655F', 0.5, hex2='#3C4440', bump=0.2, bscale=80)
M['copper'] = pm('tento_copper', '#786A5C', 0.4, metal=1.0, bump=0.2)
M['card'] = pm('tento_card', '#A39580', 0.9, hex2='#6B604E', bump=0.5, bscale=90)
M['lead'] = pm('tento_lead', '#8E9094', 0.55, metal=1.0, bump=0.5, bscale=100)
M['twine'] = pm('tento_twine', '#7A6E58', 0.9, hex2='#4A4234', bump=0.6, bscale=200)
M['whisk'] = pm('tento_whisker', '#8A8480', 0.35, bump=0.0)
M['lamp'] = pm('tento_lamp_dead', '#2A2C2C', 0.08, bump=0.0)
eye = bpy.data.materials.new('tento_eye'); nt = ng(eye)
for n in list(nt.nodes): nt.nodes.remove(n)
out = node(nt, 'ShaderNodeOutputMaterial'); eb = node(nt, 'ShaderNodeBsdfPrincipled')
inp(eb, 'Base Color', lin('#0A0909')); inp(eb, 'Roughness', 0.04); inp(eb, 'Coat Weight', 1.0); inp(eb, 'Coat Roughness', 0.02); inp(eb, 'Specular IOR Level', 1.0)
link(nt, eb.outputs['BSDF'], out.inputs['Surface']); M['eye'] = eye
amap = {'claw': M['claw'], 'tube_band': M['leather'], 'Tento_harness': M['leather'], 'Tento_iron': M['iron'], 'tin_tube': M['tin'],
        'flag_rods': M['rust'], 'flag_cloth': M['cloth_red'], 'flag_lamps': M['lamp'], 'twine': M['twine'], 'tag_card': M['card'], 'tag_lead': M['lead'],
        'splint_rod': M['iron'], 'splint_rag': M['rag'], 'splint_cable': M['cable'], 'splint_copper': M['copper'], 'splint_wire': M['iron'],
        'staff_rebar': M['rust'], 'staff_tape': M['tape'], 'whisker': M['whisk'], 'eye_': M['eye'], 'eyelids': M['lid']}
for ob in bpy.data.objects:
    if ob.type != 'MESH' or ob.name == 'Tento_body': continue
    for k, m in amap.items():
        if ob.name.startswith(k):
            ob.data.materials.clear(); ob.data.materials.append(m); break
    else: print('no mat', ob.name)
# staff tip polished: separate vertex-less trick -> leave to render (bright via bump); tag band: leather
body = bpy.data.objects['Tento_body']; body.data.materials.clear(); body.data.materials.append(sk); body.data.materials.append(fu)
# ---------- HAIR ----------
def setp(o, **kw):
    for k, v in kw.items():
        try: setattr(o, k, v)
        except Exception as e: print('set fail', k, e)
def hair(name, count, length, dens_vg, len_vg, child_n, rad, kink, clump, align_y, seed):
    bpy.context.view_layer.objects.active = body
    mod = body.modifiers.new(name, 'PARTICLE_SYSTEM'); ps = body.particle_systems[-1]; st = ps.settings
    setp(st, type='HAIR', count=count, use_advanced_hair=True, emit_from='FACE', use_modifier_stack=False)
    setp(st, factor_random=0.0)
    setp(st, hair_length=length)
    setp(st, object_align_factor=(0.0, st.normal_factor*align_y, 0.0))
    print(name, 'hair_length', st.hair_length, 'normal', st.normal_factor)
    setp(st, child_type='INTERPOLATED', child_percent=child_n, rendered_child_count=child_n, child_length=0.85, child_radius=0.012, child_roundness=0.5)
    setp(st, clump_factor=clump, roughness_1=kink, roughness_1_size=1.0, roughness_endpoint=kink*0.5, roughness_end_shape=1.0)
    setp(st, display_step=2, render_step=2, root_radius=1.0, tip_radius=0.25, radius_scale=rad)
    setp(st, use_hair_bspline=True, material=2)
    ps.vertex_group_density = dens_vg; ps.vertex_group_length = len_vg
    ps.seed = seed
    return ps
ps1 = hair('fur', 60000, 0.0085, 'fur_dens', 'fur_len', 16, 0.00065, 0.0012, 0.45, 0.35, 3)
ps2 = hair('guard', 5000, 0.022, 'guard_dens', 'fur_len', 5, 0.0007, 0.004, 0.3, 0.45, 11)
print('hair ok', time.time()-t0)
bpy.ops.wm.save_as_mainfile(filepath=r'.\art\source\3d\characters\tento_v3_concept.blend')
