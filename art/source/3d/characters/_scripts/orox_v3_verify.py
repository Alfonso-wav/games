import bpy, bmesh, numpy as np, json, math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
bpy.ops.wm.open_mainfile(filepath="./art/source/3d/characters/orox_v3.blend")
R={}
body=bpy.data.objects["Orox_body"]; rig=bpy.data.objects["Orox_rig"]
V=np.array([tuple(v.co) for v in body.data.vertices])
allv=[V]+[np.array([tuple(v.co) for v in bpy.data.objects[n].data.vertices]) for n in ("orox_eye_L","orox_eye_R")]
R["bbox_z"]=[float(V[:,2].min()),float(V[:,2].max())]
def width(z0,z1,mask=None):
    m=(V[:,2]>=z0)&(V[:,2]<=z1)
    return float(V[m,0].max()-V[m,0].min())
dom=[max(((g.weight,body.vertex_groups[g.group].name) for g in vv.groups),default=(0,""))[1] for vv in body.data.vertices]
tor=np.array([d in("hips","spine","chest") for d in dom])
R["hips_w z.42-.5"]=float(np.ptp(V[tor&(V[:,2]>.42)&(V[:,2]<.50),0]))
R["waist_w z.56-.64"]=float(np.ptp(V[tor&(V[:,2]>.56)&(V[:,2]<.64),0]))
hm=(V[:,2]>1.0)&(V[:,2]<1.40)&(np.abs(V[:,0])<.4)
R["head_w"]=float(np.ptp(V[hm,0])); R["head_h(z .89-1.40)"]=1.40-0.89
hh=(V[:,2]>0.93); 
R["head_depth"]=float(np.ptp(V[hh,1])); R["head_w_max"]=float(np.ptp(V[hh,0]))
R["shoulder_w z.78-.82 torso"]=float(np.ptp(V[(V[:,2]>.78)&(V[:,2]<.82)&(np.abs(V[:,0])<.215),0]))
# altura hombros
for s in (1,-1):
    m=(np.sign(V[:,0])==s)&(np.abs(V[:,0])>.15)&(np.abs(V[:,0])<.22)&(V[:,2]>.7)&(V[:,2]<.9)
    R["shoulder_top_z_%s"%("L" if s>0 else "R")]=float(V[m,2].max())
# brazos
for s,n in ((1,"L"),(-1,"R")):
    m=(np.sign(V[:,0])==s)&(np.abs(V[:,0])>.23)&(V[:,2]>.38)&(V[:,2]<.8)
    R["arm_x_max_"+n]=float(np.abs(V[m,0]).max())
    for z0,z1,k in ((.6,.62,"upper"),(.595,.615,"elbow"),(.5,.52,"fore")):
        mm=m&(V[:,2]>z0)&(V[:,2]<z1)
tris=lambda o:sum(len(p.vertices)-2 for p in o.data.polygons)
R["tris_body"]=tris(body); R["tris_eyes_corneas"]=sum(tris(bpy.data.objects[n]) for n in("orox_eye_L","orox_eye_R","orox_cornea_L","orox_cornea_R"))
R["tris_cornea_each"]=tris(bpy.data.objects["orox_cornea_L"])
R["total_tris"]=R["tris_body"]+R["tris_eyes_corneas"]
# pies
for s,n in ((1,"L"),(-1,"R")):
    m=(np.sign(V[:,0])==s)&np.array([d in("foot_"+n,"toe_"+n) for d in dom])&(V[:,2]<0.12)
    R["foot_%s_len"%n]=float(np.ptp(V[m,1])); R["foot_%s_wid"%n]=float(np.ptp(V[m,0])); R["foot_%s_top"%n]=float(V[m,2].max())
R["sole_h"]=float(V[(V[:,2]<0.0071)].shape[0]>0)
# ojos
eL=bpy.data.objects["orox_eye_L"];eR=bpy.data.objects["orox_eye_R"]
cL=np.mean([tuple(v.co) for v in eL.data.vertices],axis=0);cR=np.mean([tuple(v.co) for v in eR.data.vertices],axis=0)
R["eye_diam"]=float(np.ptp([v.co.x for v in eL.data.vertices])); R["eye_sep"]=float(abs(cL[0]-cR[0]))
R["eye_z_frac_of_head(.89-1.40)"]=float((cL[2]-0.89)/(1.40-0.89)); R["eye_z_frac_of_total"]=float(cL[2]/1.40)
# raycast apertura / parpados: rejilla frontal
bm=bmesh.new(); bm.from_mesh(body.data); tree=BVHTree.FromBMesh(bm)
cornea=bpy.data.objects["orox_cornea_L"]; cbm=bmesh.new(); cbm.from_mesh(cornea.data); ctree=BVHTree.FromBMesh(cbm)
r=0.029*1.03; cz=cL[2]; cx=cL[0]
N=121; xs=np.linspace(cx-.04,cx+.04,N); zs=np.linspace(cz-.04,cz+.04,N)
vis=np.zeros((N,N),bool)
for i,z in enumerate(zs):
    for j,x in enumerate(xs):
        o=Vector((x,-0.6,z)); d=Vector((0,1,0))
        hc=ctree.ray_cast(o,d); hb=tree.ray_cast(o,d)
        if hc[0] is not None and (hb[0] is None or hc[0].y<=hb[0].y+1e-5): vis[i,j]=True
dx=xs[1]-xs[0]
cols=vis.any(axis=0); rows=vis.any(axis=1)
R["opening_w"]=float(cols.sum()*dx); R["opening_h"]=float(rows.sum()*dx)
zc=zs[rows]; 
R["eye_visible_z"]=[float(zc.min()),float(zc.max())]
# cobertura: proyeccion del disco del ojo (diam .058) vs visible
disc=np.array([[ (x-cx)**2+(z-cz)**2<=0.029**2 for x in xs] for z in zs])
R["visible_frac_of_disc"]=float((vis&disc).sum()/disc.sum())
top_cover=(cz+0.029-zc.max())/0.058; bot_cover=(zc.min()-(cz-0.029))/0.058
R["upper_lid_cover"]=float(top_cover); R["lower_lid_cover"]=float(bot_cover)
# cornea vs plano ceja pomulo
j=json.load(open("./art/source/3d/characters/_scripts/orox_v3_build.log.json"))
R["cornea_tip_minus_plane_mm"]=float((j["eye"]["TIP"]-j["eye"]["y_plane"])*1000)
R["eye_behind_lip_frac"]=float((j["eye"]["YL"]-(j["eye"]["CY"]-0.029))/0.058)
# relieve: ceja y sien (distancia en y del frente a z) 
def front_y(x,z):
    h=tree.ray_cast(Vector((x,-0.8,z)),Vector((0,1,0))); return None if h[0] is None else h[0].y
yb=front_y(0.075,1.235);yc=front_y(.075,1.19);ycheek=front_y(.15,1.082)
R["front_y_brow/eyezone/cheek"]=[yb,yc,ycheek]
# F1/F2 silueta frontal y lateral y 3/4: perfil por proyeccion, tramos rectos
def silhouette(axis_pair):
    pass
# rig
inv=rig.matrix_world
R["bones"]=len(rig.data.bones)
j2=j["rest_v2"]; dev={}
for b in rig.data.bones:
    h=np.array(b.head_local);t=np.array(b.tail_local)
    h0,t0=np.array(j2[b.name][0]),np.array(j2[b.name][1])
    dev[b.name]=[float(np.abs(h-h0).max()*1000),float(np.abs(t-t0).max()*1000)]
R["bone_dev_mm_nonzero"]={k:v for k,v in dev.items() if max(v)>0.01}
# sockets
sock={}
for b in rig.data.bones:
    if b.name.startswith("socket_"):
        h=Vector(b.head_local); t=Vector(b.tail_local); n=(t-h).normalized()
        loc,nrm,idx,dist=tree.find_nearest(h)
        sock[b.name]={"dist_mm":round(dist*1000,2),"angle_deg":round(math.degrees(n.angle(nrm)),1),"len":round((t-h).length,4),"deform":b.use_deform,"parent":b.parent.name if b.parent else None}
R["sockets"]=sock
R["materials"]={m.name:(next(n for n in m.node_tree.nodes if n.type=="BSDF_PRINCIPLED").inputs["Sheen Weight"].default_value) for m in bpy.data.materials}
R["body_mats"]=[m.name for m in body.data.materials]
R["vgroups"]=len(body.vertex_groups); R["zero_weight_verts"]=sum(1 for v in body.data.vertices if sum(g.weight for g in v.groups)<0.01)
R["shape_keys"]=[k.name for k in body.data.shape_keys.key_blocks]
json.dump(R,open("./art/source/3d/characters/_scripts/orox_v3_verify.json","w"),indent=1)
print("VERIFY",json.dumps(R,indent=1))
