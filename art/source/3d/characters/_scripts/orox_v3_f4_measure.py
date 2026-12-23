# T-209.4 f4: F2 (arco de curvatura constante), F3 (radio de bordes de costura/panel), mano y encorvamiento, con definicion explicita.
import bpy,bmesh,numpy as np,json,math
o=bpy.data.objects["Orox_body"]; r=bpy.data.objects["Orox_rig"]; R={}
V=np.array([tuple(v.co) for v in o.data.vertices])
# F2: silueta (lado + y -) por filas z de 1 cm, curvatura suavizada; arco = giro acumulado de la tangente mientras k se mantiene dentro de +-25% de la mediana de la ventana y |k|>1.5 1/m
def f2(ax):
    zs=np.arange(0.03,1.38,0.01); out=[]
    for sd in(1,-1):
        pr=np.array([ (V[np.abs(V[:,2]-z)<0.006,ax].max() if sd>0 else V[np.abs(V[:,2]-z)<0.006,ax].min()) if (np.abs(V[:,2]-z)<0.006).sum()>2 else np.nan for z in zs])
        ok=~np.isnan(pr); z=zs[ok]; p=np.convolve(np.pad(pr[ok],2,mode="edge"),np.ones(5)/5,mode="valid")
        dz=0.01; d1=np.gradient(p,dz); d2=np.gradient(d1,dz); k=d2/(1+d1**2)**1.5; th=np.degrees(np.arctan(d1))
        best=0;i=0;n=len(k)
        while i<n-2:
            if abs(k[i])<1.5: i+=1; continue
            j=i+1
            while j<n and np.sign(k[j])==np.sign(k[i]) and abs(k[j])>1.5 and abs(k[j]/np.median(k[i:j+1])-1)<0.25: j+=1
            best=max(best,abs(th[j-1]-th[i])); i=max(j,i+1)
        out.append(round(float(best),1))
    return out
R["F2_arco_max_deg"]={"frente":f2(0),"perfil":f2(1)}
# F3: radio de curvatura en aristas de costura = longitud media de las aristas vecinas / giro diedro (rad)
bm=bmesh.new(); bm.from_mesh(o.data); bm.edges.ensure_lookup_table()
rad=[]
for e in bm.edges:
    if len(e.link_faces)==2 and np.degrees(e.calc_face_angle(0))>25:
        a=e.calc_face_angle(0)
        L=np.mean([x.calc_length() for f in e.link_faces for x in f.edges])
        rad.append(L/max(a,1e-4))
rad=np.array(rad if rad else [1.0]); R["F3_bordes_diedro_gt25"]={"aristas":int(len(rad)),"radio_mm_p5_p50_p95":[round(float(np.percentile(rad,q))*1000,1) for q in(5,50,95)],"menor_2mm":int((rad<.002).sum()),"entre_4_10mm_frac":round(float(((rad>=.004)&(rad<=.010)).mean()),2)}
# todas las aristas con diedro > 60 grados (aristas vivas)
ang=np.array([e.calc_face_angle(0) for e in bm.edges if len(e.link_faces)==2]); R["aristas_vivas_diedro>60deg"]=int((np.degrees(ang)>60).sum())
# mano: vertices en radio de 0.15 m de la punta del hueso hand_X y por debajo del pie de antebrazo; largo = distancia muneca (head) -> vertice mas lejano
for n in("hand_L","hand_R"):
    b=r.data.bones[n]; h=np.array(b.head_local); t=np.array(b.tail_local); ax=(t-h)/np.linalg.norm(t-h)
    s=(V-h)@ax; perp=np.linalg.norm((V-h)-np.outer(s,ax),axis=1); m=(s>-0.01)&(s<0.2)&(perp<0.06)&(V[:,2]<h[2]+0.01)
    R[n]={"hueso_m":round(float(np.linalg.norm(t-h)),3),"malla_largo_m":round(float(s[m].max()-max(s[m].min(),0)),3)}
# encorvamiento: inclinacion respecto a la vertical del eje del torso (centro de los anillos de la caja toracica, z .56 -> .86) y del hueso spine+chest
def cy(z): 
    m=np.abs(V[:,2]-z)<0.006; m&=np.abs(V[:,0])<0.2; return V[m,1].mean()
a=math.degrees(math.atan2(cy(.56)-cy(.86),.30)); R["encorvado_malla_deg_z056_086"]=round(a,1)
h=np.array(r.data.bones["hips"].head_local); c=np.array(r.data.bones["chest"].tail_local); R["encorvado_huesos_hips_chest_deg"]=round(math.degrees(math.atan2(h[1]-c[1],c[2]-h[2])),1)
json.dump(R,open("./art/source/3d/characters/_scripts/orox_v3_f4_measure.json","w"),indent=1); print("F4M",json.dumps(R))
