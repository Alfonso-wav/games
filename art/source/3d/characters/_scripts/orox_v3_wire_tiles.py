# T-209.4 f3: cablea los tiles PBR (albedo*AO, rough, normal combinada) en ms_orox_*. Reentrante.
import bpy, bmesh, math, sys, json
TEX="./game/assets/textures/"
TILE=0.1024
obj=bpy.data.objects["Orox_body"]
# escala UV: metros de superficie por unidad UV
me=obj.data; uv=me.uv_layers.active.data
wa=0.0; ua=0.0
mw=obj.matrix_world
for p in me.polygons:
    v=[mw@me.vertices[i].co for i in p.vertices]
    u=[uv[l].uv for l in p.loop_indices]
    for k in range(1,len(v)-1):
        wa+=((v[k]-v[0]).cross(v[k+1]-v[0])).length/2
        ua+=abs((u[k][0]-u[0][0])*(u[k+1][1]-u[0][1])-(u[k+1][0]-u[0][0])*(u[k][1]-u[0][1]))/2
m_per_uv=math.sqrt(wa/max(ua,1e-9)); scale=m_per_uv/TILE
import os
scale=m_per_uv/TILE*float(os.environ.get("WIRE_K","1"))
print("UVSCALE",m_per_uv,scale)
def img(name,fn,nc):
    i=bpy.data.images.get(name) or bpy.data.images.load(TEX+fn,check_existing=True)
    i.name=name; i.filepath=TEX+fn; i.reload(); i.colorspace_settings.name="sRGB" if not nc else "Non-Color"; return i
for mat in ("cloth","knit","neoprene","rubber"):
    m=bpy.data.materials.get("ms_orox_"+mat)
    if not m: print("FALTA",mat); continue
    nt=m.node_tree; N=nt.nodes; L=nt.links
    for n in [n for n in N if n.name.startswith("T209f3_")]: N.remove(n)
    bsdf=N["Principled BSDF"]; aomul=N["T2093b_aomul"]; nmap=N["T2093b_nmap"]
    tc=N.new("ShaderNodeTexCoord"); tc.name="T209f3_tc"
    mp=N.new("ShaderNodeMapping"); mp.name="T209f3_map"
    for k in range(3): mp.inputs["Scale"].default_value[k]=scale if k<2 else 1
    L.new(tc.outputs["UV"],mp.inputs["Vector"])
    def tex(nm,suf,nc):
        t=N.new("ShaderNodeTexImage"); t.name="T209f3_"+nm; t.image=img("orox_v3_%s_%s"%(mat,suf),"orox_v3_%s_%s.png"%(mat,suf),nc)
        t.interpolation="Cubic"; t.extension="REPEAT"; L.new(mp.outputs["Vector"],t.inputs["Vector"]); return t
    ta=tex("albedo","albedo",False); tr=tex("rough","rough",True); tn=tex("normal","normal",True)
    L.new(ta.outputs["Color"],aomul.inputs["A"])
    L.new(tr.outputs["Color"],bsdf.inputs["Roughness"])
    n2=N.new("ShaderNodeNormalMap"); n2.name="T209f3_nmap2"; n2.inputs["Strength"].default_value=1.0
    n2.uv_map=me.uv_layers.active.name
    L.new(tn.outputs["Color"],n2.inputs["Color"])
    add=N.new("ShaderNodeVectorMath"); add.name="T209f3_add"; add.operation="ADD"
    nrm=N.new("ShaderNodeVectorMath"); nrm.name="T209f3_norm"; nrm.operation="NORMALIZE"
    L.new(nmap.outputs["Normal"],add.inputs[0]); L.new(n2.outputs["Normal"],add.inputs[1])
    L.new(add.outputs["Vector"],nrm.inputs[0]); L.new(nrm.outputs["Vector"],bsdf.inputs["Normal"])
    assert "T2093b_ao" in N and "T2093b_aomul" in N
    print("OK",mat)
if "--save" in sys.argv: bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath); print("SAVED")
