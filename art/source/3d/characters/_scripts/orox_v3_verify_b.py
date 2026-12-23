import bpy, numpy as np, json, math
CH="./art/source/3d/characters/"
bpy.ops.wm.open_mainfile(filepath=CH+"orox_v3.blend")
body=bpy.data.objects["Orox_body"]; rig=bpy.data.objects["Orox_rig"]
V=np.array([tuple(v.co) for v in body.data.vertices]); R={}
bj=json.load(open(CH+"_scripts/orox_v3_build.log.json"))
# ---- F1/F2: perfil por filas z de 5 mm (frontal: x ; lateral: y)
def runs(prof,zs,tol=0.0006):
    # tramos rectos: ventana creciente con residuo < tol
    best=0;i=0;n=len(zs);arcs=0
    while i<n-3:
        j=i+3
        while j<n:
            p=np.polyfit(zs[i:j+1],prof[i:j+1],1)
            if np.abs(np.polyval(p,zs[i:j+1])-prof[i:j+1]).max()>tol: break
            j+=1
        L=zs[j-1]-zs[i]; best=max(best,L); i=max(i+1,j-1)
    return best
def tangent_turn(prof,zs):
    d=np.diff(prof)/np.diff(zs); a=np.degrees(np.arctan(d))
    # mayor arco de curvatura casi constante (+-15%) en grados
    k=np.diff(a)/np.diff(zs[:-1]); worst=0;i=0
    while i<len(k)-3:
        if abs(k[i])<20: i+=1;continue
        j=i
        while j+1<len(k) and abs(k[j+1])>20 and np.sign(k[j+1])==np.sign(k[i]) and abs(k[j+1]/k[i]-1)<.15: j+=1
        worst=max(worst,abs(a[j+1]-a[i])); i=j+1
    return worst
zs=np.arange(0.012,1.38,0.005)
for axn,ax in (("front",0),("side",1)):
    out={}
    for sd in (1,-1):
        pr=[]; ok=[]
        for z in zs:
            m=(np.abs(V[:,2]-z)<0.004)
            if m.sum()<3: pr.append(np.nan);continue
            pr.append(V[m,ax].max() if sd>0 else V[m,ax].min())
        pr=np.array(pr); ok=~np.isnan(pr)
        # segmentos continuos
        seg=np.split(np.arange(len(zs))[ok],np.where(np.diff(np.arange(len(zs))[ok])>1)[0]+1)
        L=max(runs(pr[s],zs[s]) for s in seg if len(s)>4)
        out["recto_max_m_%s"%("+" if sd>0 else "-")]=round(float(L),3)
        out["arco_max_deg_%s"%("+" if sd>0 else "-")]=round(float(max(tangent_turn(pr[s],zs[s]) for s in seg if len(s)>6)),1)
    R["F12_"+axn]=out
# ---- F5: cabeza vs elipse de mejor ajuste (frontal x-z, lateral y-z), z 0.93..1.40
H=V[(V[:,2]>0.93)]
for nm,a in (("front",0),("side",1)):
    zz=np.arange(0.95,1.39,0.01); dev=[]
    for z in zz:
        m=np.abs(H[:,2]-z)<0.006
        dev.append((H[m,a].max()-H[m,a].min())/2 if m.any() else np.nan)
    w=np.array(dev); ctr=(0.93+1.40)/2; b=(1.40-0.93)/2
    ell=np.nanmax(w)*np.sqrt(np.clip(1-((zz-ctr)/b)**2,0,1))
    d=np.abs(w-ell)/np.nanmax(w)
    R["F5_"+nm]={"max_dev_frac":round(float(np.nanmax(d)),3),"zonas>=4%":int(((d>=.04)&~np.isnan(d)).sum()),"z_de_desviacion":[round(float(z),2) for z in zz[(d>=.04)&~np.isnan(d)]][:12]}
# ---- F6: caras planas opuestas >0.06 con normales <3 deg
me=body.data; me.calc_loop_triangles()
cen=[];nor=[];ar=[]
for p in me.polygons: cen.append(p.center);nor.append(p.normal);ar.append(p.area)
cen=np.array(cen);nor=np.array(nor);ar=np.array(ar)
big=0
# malla de patches planos: agrupar caras de torso en rejilla 6 cm y medir dispersion de normales
cell=np.floor(cen/0.06).astype(int); keys={}
for i,c in enumerate(map(tuple,cell)): keys.setdefault(c,[]).append(i)
flat=[]
for c,ids in keys.items():
    if len(ids)<8: continue
    n=nor[ids]; mean=n.mean(0); mean/=np.linalg.norm(mean)
    ang=np.degrees(np.arccos(np.clip(n@mean,-1,1))).max()
    if ang<3 and ar[ids].sum()>=0.06*0.06*0.8: flat.append((c,mean))
opp=0
for i in range(len(flat)):
    for j in range(i+1,len(flat)):
        if flat[i][1]@flat[j][1]<-0.9945: opp+=1
R["F6_parches_planos_>=6x6cm_dev<3deg"]=len(flat); R["F6_pares_opuestos"]=opp
# ---- manos y encorvamiento
for s,n in ((1,"L"),(-1,"R")):
    m=(np.sign(V[:,0])==s)&(V[:,2]<0.40)&(np.abs(V[:,0])>0.2)&(V[:,2]>0.25)
    R["hand_%s"%n]={"zmin":round(float(V[m,2].min()),3),"largo_z":round(float(np.ptp(V[m,2])),3)}
b=rig.data.bones
def ang(a,c):
    v=np.array(b[c].head_local)-np.array(b[a].head_local); return math.degrees(math.atan2(-v[1],v[2]))
R["stoop_deg_spine_to_head"]=round(ang("hips","head") if "head" in b else float("nan"),1)
R["stoop_deg_chest_neck"]=round(ang("spine","neck") if "neck" in b else float("nan"),1)
# ---- huesos vs v2 (L-211)
j2=bj["rest_v2"]; dev={}
for bn in b:
    h,t=np.array(bn.head_local),np.array(bn.tail_local)
    if bn.name in j2: dev[bn.name]=round(float(max(np.abs(h-np.array(j2[bn.name][0])).max(),np.abs(t-np.array(j2[bn.name][1])).max())*1000),2)
    else: dev[bn.name]="nuevo"
R["huesos_total"]=len(b); R["huesos_v2_sin_cambio"]=sum(1 for v in dev.values() if v==0 or v==0.0)
R["huesos_con_desviacion_mm"]={k:v for k,v in dev.items() if v not in (0,0.0)}
R["huesos_tail_"]=[x.name for x in b if x.name.startswith("tail_")]
R["huesos_nombres"]=[x.name for x in b]
R["socket_temple_R"]={"head":[round(c,4) for c in b["socket_temple_R"].head_local],"tail":[round(c,4) for c in b["socket_temple_R"].tail_local],"v2_tail":j2["socket_temple_R"][1]}
# ---- orden de materiales (L-221)
R["orden_materiales_body"]=[m.name for m in body.data.materials]
cnt=np.zeros(len(body.data.materials),int)
for p in me.polygons: cnt[p.material_index]+=1
R["caras_por_material"]=dict(zip(R["orden_materiales_body"],map(int,cnt)))
R["objetos_con_material"]={o.name:[m.name for m in o.data.materials] for o in bpy.data.objects if o.type=="MESH" and o is not body}
R["sheen_weight"]={m.name:round(float(next(n for n in m.node_tree.nodes if n.type=="BSDF_PRINCIPLED").inputs["Sheen Weight"].default_value),3) for m in bpy.data.materials if m.node_tree}
R["nodos_T2093b"]={m.name:sorted(n.name for n in m.node_tree.nodes if n.name.startswith("T2093b_")) for m in body.data.materials}
R["tris_body"]=sum(len(p.vertices)-2 for p in me.polygons)
R["uv_layers"]=[u.name for u in me.uv_layers]
uv=np.empty(len(me.loops)*2); me.uv_layers[0].data.foreach_get("uv",uv); R["uv_rango"]=[round(float(uv.min()),3),round(float(uv.max()),3)]
R["shape_keys"]=[k.name for k in me.shape_keys.key_blocks]
json.dump(R,open(CH+"_scripts/orox_v3_verify_b.json","w"),indent=1); print("VB",json.dumps(R)[:200])
