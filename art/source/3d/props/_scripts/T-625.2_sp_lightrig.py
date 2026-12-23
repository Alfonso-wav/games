# T-625.2: estudio de luz §8 (sp_lightrig.blend): fondo dy_void, suelo de tablas dy_wood_rot, llave de bombilla desnuda, contra de luna, niebla 0,02.
exec(open("./art/source/3d/props/_scripts/T-625.2_common.py", encoding="utf-8").read())
reset_scene()
sc = bpy.context.scene
col = bpy.data.collections.new("sp_lightrig"); sc.collection.children.link(col)
# mundo
w = bpy.data.worlds.new("sp_world"); w.use_nodes = True; nt = w.node_tree; nt.nodes.clear()
o = nt.nodes.new('ShaderNodeOutputWorld'); bg = nt.nodes.new('ShaderNodeBackground'); bg.inputs[0].default_value = (*lin("#07080A"), 1); bg.inputs[1].default_value = 1.0
nt.links.new(bg.outputs[0], o.inputs['Surface'])
pv = nt.nodes.new('ShaderNodeVolumePrincipled'); pv.inputs['Density'].default_value = 0.02; pv.inputs['Anisotropy'].default_value = 0.4
nt.links.new(pv.outputs[0], o.inputs['Volume']); sc.world = w
# suelo: tablas oscuras
fm = bpy.data.materials.new("sp_floor_boards"); fm.use_nodes = True; fn = fm.node_tree; pb = next(n for n in fn.nodes if n.type == 'BSDF_PRINCIPLED')
b0 = lin("#2F2820"); tc = fn.nodes.new('ShaderNodeTexCoord'); br = fn.nodes.new('ShaderNodeTexBrick'); br.offset = 0.5; br.inputs['Scale'].default_value = 1.0
br.inputs['Color1'].default_value = (b0[0], b0[1], b0[2], 1); br.inputs['Color2'].default_value = (b0[0] * .6, b0[1] * .6, b0[2] * .6, 1); br.inputs['Mortar'].default_value = (0, 0, 0, 1)
br.inputs['Mortar Size'].default_value = 0.01; br.inputs['Brick Width'].default_value = 3.0; br.inputs['Row Height'].default_value = 0.16
fn.links.new(tc.outputs['Object'], br.inputs['Vector']); fn.links.new(br.outputs['Color'], pb.inputs['Base Color']); pb.inputs['Roughness'].default_value = 0.65
bm = new_bm(); box(bm, (0, 0, -0.01), (8, 8, 0.02), 0.0); fl = to_obj(bm, "sp_floor", [fm], col)
# luz clave: bombilla desnuda a 1,9 m de alto y 1,2 m delante-izquierda (en -X, -Y)
lm = bpy.data.materials.new("sp_light_filament"); lm.use_nodes = True; ln = lm.node_tree; ln.nodes.clear()
eo = ln.nodes.new('ShaderNodeOutputMaterial'); em = ln.nodes.new('ShaderNodeEmission'); em.inputs[0].default_value = (*lin("#FF9A45"), 1); em.inputs[1].default_value = 30.0
ln.links.new(em.outputs[0], eo.inputs[0])
bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=12, v_segments=8, radius=0.035); me = bpy.data.meshes.new("sp_key_bulb"); bm.to_mesh(me); bm.free(); me.materials.append(lm)
kb = bpy.data.objects.new("sp_key_bulb", me); kb.location = (-1.2, -1.2, 1.9); col.objects.link(kb)
kl = bpy.data.lights.new("sp_key", 'POINT'); kl.color = lin("#FF9A45"); kl.energy = 420; kl.shadow_soft_size = 0.04
ko = bpy.data.objects.new("sp_key", kl); ko.location = kb.location; col.objects.link(ko)
rl = bpy.data.lights.new("sp_rim", 'AREA'); rl.color = lin("#7E9CC8"); rl.energy = 180; rl.size = 0.8
ro = bpy.data.objects.new("sp_rim", rl); ro.location = (1.6, 1.7, 1.5); col.objects.link(ro)
d = (Vector((0, 0, 0.7)) - ro.location); ro.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
sc.view_settings.view_transform = 'AgX'
try: sc.view_settings.look = 'AgX - High Contrast'
except Exception as e: print("look", e)
for o in bpy.data.objects: o.use_fake_user = True
bpy.data.collections["sp_lightrig"].use_fake_user = True
bpy.ops.wm.save_as_mainfile(filepath=LIB + "sp_lightrig.blend", compress=True)
print("RIG ok", [o.name for o in bpy.data.objects])
