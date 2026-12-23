# T-209.4 f4: variacion de baja frecuencia del albedo (manchas, suciedad por zonas, desgaste en convexo).
# Hornea un multiplicador (<=1) en espacio de UV desde ruido en espacio de objeto (sin costuras) y curvatura; lo cablea
# a los 4 ms_orox_*. Reentrante: borra sus nodos T209f4_* y vuelve a cablear. Uso: blender -b orox_v3.blend --python este.py -- [--save] [--rebake]
import bpy, sys, os
TEXD="./art/source/2d/textures/"
GAME="./game/assets/textures/"
OUT="orox_v3_lowfreq.png"
RES=4096
LO=float(os.environ.get("LF_LO","0.5"))   # multiplicador minimo (hondo)
RHI=float(os.environ.get("LF_RHI","1.9")); RLO=float(os.environ.get("LF_RLO","0.45"))
S1=float(os.environ.get("LF_S1","7")); S2=float(os.environ.get("LF_S2","55"))
body=bpy.data.objects["Orox_body"]; me=body.data
if "--rebake" in sys.argv or not os.path.exists(TEXD+OUT):
    sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.samples=1
    sc.cycles.use_denoising=False; sc.render.bake.margin=16; sc.render.bake.margin_type='EXTEND'
    old=[m for m in me.materials]
    bm=bpy.data.materials.get("T209f4_bake") or bpy.data.materials.new("T209f4_bake"); bm.use_nodes=True
    N=bm.node_tree.nodes; L=bm.node_tree.links; N.clear()
    def nz(scale,det=5,rough=.55,seed=0):
        t=N.new("ShaderNodeTexNoise"); t.noise_dimensions='3D'; t.inputs["Scale"].default_value=scale
        t.inputs["Detail"].default_value=det; t.inputs["Roughness"].default_value=rough
        mp=N.new("ShaderNodeMapping"); mp.inputs["Location"].default_value=(seed,seed*.7,seed*1.3)
        L.new(tc.outputs["Object"],mp.inputs["Vector"]); L.new(mp.outputs["Vector"],t.inputs["Vector"]); return t.outputs["Fac"]
    tc=N.new("ShaderNodeTexCoord")
    def mix(a,b,f):
        m=N.new("ShaderNodeMath"); m.operation='MULTIPLY_ADD'
        return m
    n1=nz(S1,5,.55,3.1); n2=nz(S2,4,.6,11.7); n3=nz(S2*3,3,.6,5.3)
    s=N.new("ShaderNodeMath"); s.operation='ADD'; L.new(n1,s.inputs[0]); L.new(n2,s.inputs[1])
    s2=N.new("ShaderNodeMath"); s2.operation='MULTIPLY_ADD'; s2.inputs[1].default_value=0.3
    L.new(n3,s2.inputs[0]); L.new(s.outputs[0],s2.inputs[2])
    d=N.new("ShaderNodeMath"); d.operation='DIVIDE'; d.inputs[1].default_value=2.3; n1m=1; L.new(s2.outputs[0],d.inputs[0])
    cr=N.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].position=0.38; cr.color_ramp.elements[1].position=0.56
    cr.color_ramp.elements[0].color=(LO,LO,LO,1); cr.color_ramp.elements[1].color=(1,1,1,1)
    L.new(d.outputs[0],cr.inputs["Fac"])
    # desgaste: en convexo (curvatura > 0.5) se aclara hacia 1
    cimg=bpy.data.images.load(TEXD+"orox_v3_curvature.png",check_existing=True); cimg.colorspace_settings.name="Non-Color"
    ct=N.new("ShaderNodeTexImage"); ct.image=cimg; ct.interpolation="Linear"
    uvn=N.new("ShaderNodeUVMap"); uvn.uv_map=me.uv_layers.active.name; L.new(uvn.outputs["UV"],ct.inputs["Vector"])
    sep=N.new("ShaderNodeSeparateColor"); L.new(ct.outputs["Color"],sep.inputs["Color"])
    mr=N.new("ShaderNodeMapRange"); mr.inputs[1].default_value=0.52; mr.inputs[2].default_value=0.68; mr.inputs[3].default_value=0; mr.inputs[4].default_value=0.6
    mr.clamp=True; L.new(sep.outputs["Red"],mr.inputs[0])
    mx=N.new("ShaderNodeMix"); mx.data_type='RGBA'; L.new(mr.outputs["Result"],mx.inputs["Factor"])
    L.new(cr.outputs["Color"],mx.inputs["A"]); mx.inputs["B"].default_value=(1,1,1,1)
    em=N.new("ShaderNodeEmission"); L.new(mx.outputs["Result"],em.inputs["Color"])
    out=N.new("ShaderNodeOutputMaterial"); L.new(em.outputs[0],out.inputs["Surface"])
    img=bpy.data.images.get("orox_v3_lowfreq")
    if img: bpy.data.images.remove(img)
    img=bpy.data.images.new("orox_v3_lowfreq",RES,RES,alpha=False,float_buffer=False); img.colorspace_settings.name="Non-Color"
    it=N.new("ShaderNodeTexImage"); it.image=img; N.active=it
    for i in range(len(me.materials)): me.materials[i]=bm
    bpy.ops.object.select_all(action='DESELECT'); body.select_set(True); bpy.context.view_layer.objects.active=body
    bpy.ops.object.bake(type='EMIT')
    for i,m in enumerate(old): me.materials[i]=m
    img.filepath_raw=TEXD+OUT; img.file_format='PNG'; img.save()
    import shutil; shutil.copy(TEXD+OUT,GAME+OUT)
    print("BAKED")
# --- cableado
img=bpy.data.images.get("orox_v3_lowfreq") or bpy.data.images.load(TEXD+OUT)
img.filepath=TEXD+OUT; img.reload(); img.colorspace_settings.name="Non-Color"
for mat in ("cloth","knit","neoprene","rubber"):
    m=bpy.data.materials["ms_orox_"+mat]; N=m.node_tree.nodes; L=m.node_tree.links
    for n in [n for n in N if n.name.startswith("T209f4_")]: N.remove(n)
    aomul=N["T2093b_aomul"]; alb=N["T209f3_albedo"]
    t=N.new("ShaderNodeTexImage"); t.name="T209f4_lf"; t.image=img; t.interpolation="Cubic"
    u=N.new("ShaderNodeUVMap"); u.name="T209f4_uv"; u.uv_map=me.uv_layers.active.name; L.new(u.outputs["UV"],t.inputs["Vector"])
    mu=N.new("ShaderNodeMix"); mu.name="T209f4_mul"; mu.data_type='RGBA'; mu.blend_type='MULTIPLY'; mu.inputs["Factor"].default_value=1.0
    L.new(alb.outputs["Color"],mu.inputs["A"]); L.new(t.outputs["Color"],mu.inputs["B"])
    L.new(mu.outputs["Result"],aomul.inputs["A"])
    # rugosidad: la suciedad (mapa oscuro) es mate, lo limpio/desgastado (claro) brilla mas. El brillo domina M7, no el albedo.
    rt=N["T209f3_rough"]; bsdf=N["Principled BSDF"]
    sp=N.new("ShaderNodeSeparateColor"); sp.name="T209f4_sep"; L.new(t.outputs["Color"],sp.inputs["Color"])
    mr=N.new("ShaderNodeMapRange"); mr.name="T209f4_mr"; mr.clamp=True
    mr.inputs[1].default_value=LO; mr.inputs[2].default_value=1.0; mr.inputs[3].default_value=RHI; mr.inputs[4].default_value=RLO
    L.new(sp.outputs["Red"],mr.inputs[0])
    rm=N.new("ShaderNodeMath"); rm.name="T209f4_rmul"; rm.operation='MULTIPLY'; rm.use_clamp=True
    L.new(rt.outputs["Color"],rm.inputs[0]); L.new(mr.outputs["Result"],rm.inputs[1]); L.new(rm.outputs[0],bsdf.inputs["Roughness"])
print("WIRED")
if "--save" in sys.argv: bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath); print("SAVED")
