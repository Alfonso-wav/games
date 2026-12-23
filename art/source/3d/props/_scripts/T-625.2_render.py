# T-625.2 render de vistas con mapas de desgaste aplicados EN MEMORIA (el .blend y el glb quedan planos).
# Uso: blender -b desk.blend --python este.py -- <ABS out_dir> vista1,vista2 [res_x] [samples]
# Vistas: p1..p5 (hoja), thumb y wire (panel 6, Workbench), dark (prueba de negros).
import bpy, sys, math, os
from mathutils import Vector
a = sys.argv[sys.argv.index("--") + 1:]; OUTD = a[0]; names = a[1].split(","); RX = int(a[2]) if len(a) > 2 else 960; SM = int(a[3]) if len(a) > 3 else 64
ROOT = "./"; LIB = ROOT + "art/source/3d/furniture_steampunk/_library/"; TG = ROOT + "game/assets/textures/furniture_steampunk/"; N = "desk_pedestal_oak"
sc = bpy.context.scene
sc.render.resolution_x = RX; sc.render.resolution_y = int(RX * 9 / 16); sc.render.resolution_percentage = 100
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam
V = {  # (camara, objetivo, mm)
 "p1": ((0, -3.1, 1.62), (0, 0, 0.58), 50),
 "p2": ((1.05, -1.26, 1.70), (0, 0.0, 0.58), 35),
 "p3": ((-3.2, 0.0, 1.10), (0, 0, 0.55), 50),
 "p4": ((1.18, -0.66, 0.52), (0.70, -0.14, 0.40), 50),
 "p5": ((0.15, -1.05, 1.30), (0.10, -0.25, 0.74), 35),
 "thumb": ((1.9, -2.3, 1.45), (0, 0, 0.55), 50), "wire": ((1.9, -2.3, 1.45), (0, 0, 0.55), 50),
}
V["dark"] = V["p2"]
def aim(n):
    loc, tgt, mm = V[n]; cam.location = loc; cam.data.lens = mm; cam.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
wb = [n for n in names if n in ("thumb", "wire")]
if wb:
    sc.render.engine = 'BLENDER_WORKBENCH'; sh = sc.display.shading
    sc.render.film_transparent = False
    for n in wb:
        if n == "thumb":
            sh.type = 'SOLID'; sh.light = 'STUDIO'; sh.color_type = 'SINGLE'; sh.single_color = (0.5, 0.5, 0.5); sh.background_type = 'VIEWPORT'; sh.background_color = (0.5, 0.5, 0.5)
            sc.view_settings.view_transform = 'Standard'
        else:
            sh.type = 'SOLID'; sh.color_type = 'OBJECT'; sh.light = 'FLAT'; sh.background_type = 'VIEWPORT'; sh.background_color = (0.82, 0.8, 0.76); 
            for o in bpy.data.objects:
                if o.type == 'MESH': o.display_type = 'WIRE'; o.color = (0.1, 0.09, 0.08, 1)
            sc.view_settings.view_transform = 'Standard'
        for o in bpy.data.objects:
            if o.name.startswith(N + "-conv") or o.name.startswith(N + "_high"): o.hide_render = True
        aim(n); sc.render.filepath = os.path.join(OUTD, "v_%s.png" % n); bpy.ops.render.render(write_still=True); print("OK", n)
    names = [n for n in names if n not in wb]
if not names: sys.exit(0)
# ---- estudio
with bpy.data.libraries.load(LIB + "sp_lightrig.blend", link=False) as (s, d):
    d.collections = ["sp_lightrig"]; d.worlds = list(s.worlds)
for c in bpy.data.collections:
    if c.name.startswith("sp_lightrig") and c.name not in [x.name for x in sc.collection.children]: sc.collection.children.link(c)
sc.world = bpy.data.worlds["sp_world"] if "sp_world" in bpy.data.worlds else bpy.data.worlds[0]
sc.render.engine = 'CYCLES'; sc.cycles.samples = SM; sc.cycles.use_denoising = True
try:
    sc.cycles.device = 'GPU'; pr = bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type = 'OPTIX'; pr.get_devices()
    for dv in pr.devices: dv.use = True
except Exception as e: print("gpu", e)
sc.view_settings.view_transform = 'AgX'; sc.view_settings.exposure = 0.8
try: sc.view_settings.look = 'AgX - High Contrast'
except Exception as e: print("look", e)
bl = bpy.data.lights.new("desk_bulb_light", 'POINT'); bl.energy = 14; bl.color = (1, 0.6, 0.27); bl.shadow_soft_size = 0.03
bo = bpy.data.objects.new("desk_bulb_light", bl); bo.location = (0.662, 0.06, 0.935); sc.collection.objects.link(bo)
# ---- materiales con mapas (copias locales en memoria)
def img(n, nc=True):
    i = bpy.data.images.load(TG + "%s_%s.png" % (N, n)); i.colorspace_settings.name = 'Non-Color'; i.alpha_mode = 'CHANNEL_PACKED'; return i
IW, IO, IN = img("wear"), img("orm"), img("normal")
def wear_mat(src):
    m = src.copy(); m.name = "w_" + src.name; nt = m.node_tree; L = nt.links
    pb = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); uv = nt.nodes.new('ShaderNodeUVMap')
    def tex(i):
        t = nt.nodes.new('ShaderNodeTexImage'); t.image = i; t.interpolation = 'Linear'; L.new(uv.outputs[0], t.inputs[0]); return t
    tw, to, tn = tex(IW), tex(IO), tex(IN)
    sp = nt.nodes.new('ShaderNodeSeparateColor'); L.new(tw.outputs['Color'], sp.inputs[0])
    inp = pb.inputs['Base Color']; cur = inp.links[0].from_socket if inp.links else None
    def mix(fac_sock, A, Bcol, mult=False):
        mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MIX'
        if fac_sock is not None:
            sc_ = nt.nodes.new('ShaderNodeMath'); sc_.operation = 'MULTIPLY'; L.new(fac_sock[0], sc_.inputs[0]); sc_.inputs[1].default_value = fac_sock[1]; L.new(sc_.outputs[0], mx.inputs['Factor'])
        if cur is None and A is None: mx.inputs['A'].default_value = inp.default_value
        elif A is not None: L.new(A, mx.inputs['A'])
        return mx
    c0 = cur
    def tint(src_sock, k):  # src * k (k puede ser >1)
        mm = nt.nodes.new('ShaderNodeMix'); mm.data_type = 'RGBA'; mm.blend_type = 'MULTIPLY'; mm.inputs['Factor'].default_value = 1.0
        if src_sock is not None: L.new(src_sock, mm.inputs['A'])
        else: mm.inputs['A'].default_value = inp.default_value
        mm.inputs['B'].default_value = (k, k, k, 1); return mm.outputs['Result']
    dark = tint(c0, 0.28); light = tint(c0, 2.4)
    m1 = mix((sp.outputs['Green'], 0.65), c0, None); L.new(dark, m1.inputs['B'])
    m2 = mix((sp.outputs['Red'], 0.75), m1.outputs['Result'], None); L.new(light, m2.inputs['B'])
    m3 = mix((sp.outputs['Blue'], 0.5), m2.outputs['Result'], None); m3.inputs['B'].default_value = (0.30, 0.24, 0.17, 1)
    dk2 = tint(m3.outputs['Result'], 0.10); m4 = mix((tw.outputs['Alpha'], 1.0), m3.outputs['Result'], None); L.new(dk2, m4.inputs['B'])
    L.new(m4.outputs['Result'], inp)
    so = nt.nodes.new('ShaderNodeSeparateColor'); L.new(to.outputs['Color'], so.inputs[0])
    L.new(so.outputs['Green'], pb.inputs['Roughness']); L.new(so.outputs['Blue'], pb.inputs['Metallic'])
    nm = nt.nodes.new('ShaderNodeNormalMap'); L.new(tn.outputs['Color'], nm.inputs['Color']); nm.inputs['Strength'].default_value = 1.0; L.new(nm.outputs[0], pb.inputs['Normal'])
    if src.name == "sp_enamel":  # vidrio opalino de la bombilla: emision calida
        pb.inputs['Emission Color'].default_value = (1.0, 0.62, 0.28, 1); pb.inputs['Emission Strength'].default_value = 5.0
    return m
cache = {}
for on in (N + "_body", N + "_metal", N + "_drawer_c"):
    o = bpy.data.objects[on]
    for s_ in o.material_slots:
        if s_.material is None: continue
        if s_.material.name not in cache: cache[s_.material.name] = wear_mat(s_.material)
        s_.material = cache[s_.material.name]
# cajon central abierto 0,18 m en p5 (los tiradores son hijos y le siguen)
dc = bpy.data.objects[N + "_drawer_c"]; y0 = dc.location.y
for n in names:
    dc.location.y = y0 - (0.18 if n == "p5" else 0.0); bpy.context.view_layer.update(); aim(n)
    sc.render.filepath = os.path.join(OUTD, "v_%s.png" % n); bpy.ops.render.render(write_still=True); print("OK", n)
