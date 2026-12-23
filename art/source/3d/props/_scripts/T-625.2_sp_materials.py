# T-625.2: biblioteca de materiales sp_* (Principled, procedural para Blender; el glb lleva valores planos + mapas del tech-artist).
exec(open("./art/source/3d/props/_scripts/T-625.2_common.py", encoding="utf-8").read())
reset_scene()


def N(nt, t, **kw):
    n = nt.nodes.new(t)
    for k, v in kw.items(): setattr(n, k, v)
    return n


def mix_col(nt, fac, a, b, blend='MIX'):
    m = N(nt, 'ShaderNodeMix', data_type='RGBA', blend_type=blend)
    m.inputs[0].default_value = fac if not hasattr(fac, 'node') else 1.0
    if hasattr(fac, 'node'): nt.links.new(fac, m.inputs[0])
    for i, x in ((6, a), (7, b)):
        if hasattr(x, 'node'): nt.links.new(x, m.inputs[i])
        else: m.inputs[i].default_value = (*x, 1.0) if len(x) == 3 else x
    return m.outputs[2]


def ramp(nt, fac, stops):
    r = N(nt, 'ShaderNodeValToRGB'); r.color_ramp.elements[0].position = stops[0][0]; r.color_ramp.elements[0].color = (stops[0][1],) * 3 + (1,)
    r.color_ramp.elements[1].position = stops[1][0]; r.color_ramp.elements[1].color = (stops[1][1],) * 3 + (1,)
    nt.links.new(fac, r.inputs[0]); return r.outputs[0]


def noise(nt, scale, mapping=(1, 1, 1), detail=6, rough=0.55):
    tc = N(nt, 'ShaderNodeTexCoord'); mp = N(nt, 'ShaderNodeMapping'); mp.inputs['Scale'].default_value = mapping
    nt.links.new(tc.outputs['Object'], mp.inputs[0])
    n = N(nt, 'ShaderNodeTexNoise', noise_dimensions='3D'); n.inputs['Scale'].default_value = scale
    n.inputs['Detail'].default_value = detail; n.inputs['Roughness'].default_value = rough
    nt.links.new(mp.outputs[0], n.inputs['Vector']); return n.outputs['Fac']


def build(name, base, kind, rough, metal=0.0, alt=None, bump=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    out = N(nt, 'ShaderNodeOutputMaterial'); pb = N(nt, 'ShaderNodeBsdfPrincipled'); nt.links.new(pb.outputs[0], out.inputs[0])
    vc = N(nt, 'ShaderNodeVertexColor', layer_name='Color')
    b = lin(base); height = None
    if kind in ('oak', 'mahogany'):
        g = noise(nt, 2.0, (3, 70, 70), 7, 0.6); g2 = noise(nt, 14.0, (2, 40, 40), 4, 0.5)
        shade = ramp(nt, g, [(0.30, 0.78), (0.70, 1.12)]); ray = ramp(nt, g2, [(0.62, 1.0), (0.80, 1.08)])
        col = mix_col(nt, 1.0, mix_col(nt, 1.0, b + (1,), shade, 'MULTIPLY'), ray, 'MULTIPLY')
        rr = noise(nt, 30.0, (1, 20, 20), 3)
        mr = N(nt, 'ShaderNodeMapRange'); mr.inputs[1].default_value = 0.3; mr.inputs[2].default_value = 0.7
        mr.inputs[3].default_value = rough - 0.05; mr.inputs[4].default_value = rough + 0.05; nt.links.new(rr, mr.inputs[0])
        nt.links.new(mr.outputs[0], pb.inputs['Roughness']); height = g
    elif kind == 'leather':
        g = noise(nt, 160.0, (1, 1, 1), 5, 0.6); g2 = noise(nt, 3.0, (1, 1, 1), 4)
        col = mix_col(nt, 1.0, mix_col(nt, 1.0, b + (1,), ramp(nt, g2, [(0.3, 0.8), (0.7, 1.15)]), 'MULTIPLY'), ramp(nt, g, [(0.3, 0.9), (0.7, 1.05)]), 'MULTIPLY')
        pb.inputs['Roughness'].default_value = rough; height = g
    elif kind == 'brass':
        k = noise(nt, 9.0, (1, 1, 1), 8, 0.6); mask = ramp(nt, k, [(0.60, 0.0), (0.70, 1.0)])
        col = mix_col(nt, mask, b + (1,), lin(alt) + (1,)); pb.inputs['Roughness'].default_value = rough
        mr = N(nt, 'ShaderNodeMath', operation='MULTIPLY'); nt.links.new(mask, mr.inputs[0]); mr.inputs[1].default_value = -0.12
        ad = N(nt, 'ShaderNodeMath', operation='ADD'); nt.links.new(mr.outputs[0], ad.inputs[0]); ad.inputs[1].default_value = rough
        nt.links.new(ad.outputs[0], pb.inputs['Roughness']); height = noise(nt, 120.0, (1, 1, 1), 4)
    elif kind == 'copper':
        k = noise(nt, 7.0, (1, 1, 1), 8, 0.6); mask = ramp(nt, k, [(0.66, 0.0), (0.76, 1.0)])
        col = mix_col(nt, mask, b + (1,), lin(alt) + (1,))
        inv = N(nt, 'ShaderNodeMath', operation='SUBTRACT'); inv.inputs[0].default_value = 1.0; nt.links.new(mask, inv.inputs[1])
        nt.links.new(inv.outputs[0], pb.inputs['Metallic'])
        r2 = N(nt, 'ShaderNodeMath', operation='MULTIPLY_ADD'); nt.links.new(mask, r2.inputs[0]); r2.inputs[1].default_value = 0.3; r2.inputs[2].default_value = rough
        nt.links.new(r2.outputs[0], pb.inputs['Roughness']); height = noise(nt, 90.0, (1, 1, 1), 4)
    else:  # enamel
        g = noise(nt, 40.0, (1, 1, 1), 4)
        col = mix_col(nt, 1.0, b + (1,), ramp(nt, g, [(0.3, 0.92), (0.7, 1.0)]), 'MULTIPLY'); pb.inputs['Roughness'].default_value = rough
    col = mix_col(nt, 1.0, col, vc.outputs['Color'], 'MULTIPLY')
    nt.links.new(col, pb.inputs['Base Color'])
    if kind != 'copper': pb.inputs['Metallic'].default_value = metal
    if height is not None and bump > 0:
        bn = N(nt, 'ShaderNodeBump'); bn.inputs['Strength'].default_value = 1.0; bn.inputs['Distance'].default_value = bump
        nt.links.new(height, bn.inputs['Height']); nt.links.new(bn.outputs['Normal'], pb.inputs['Normal'])
    m.diffuse_color = (*b, 1)
    return m


build("sp_oak", "#4A3A2C", 'oak', 0.60, bump=0.0015)
build("sp_mahogany", "#36201A", 'mahogany', 0.58, bump=0.0015)
build("sp_leather", "#4A231C", 'leather', 0.70, bump=0.0008)
build("sp_brass", "#8A7448", 'brass', 0.42, metal=1.0, alt="#B39A5E", bump=0.0004)
build("sp_copper", "#7A5B44", 'copper', 0.45, metal=1.0, alt="#4F6B5E", bump=0.0006)
build("sp_enamel", "#C9BFAE", 'enamel', 0.55)
for m in bpy.data.materials: m.use_fake_user = True
bpy.ops.wm.save_as_mainfile(filepath=LIB + "sp_materials.blend", compress=True)
print("MATS", [m.name for m in bpy.data.materials])
