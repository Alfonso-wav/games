# render rapido de cara/cuerpo a escala 0.1 m. env: TH_BLEND TH_OUT TH_VIEWS TH_RES
import bpy, os, math
from mathutils import Vector, Matrix
blend=os.environ["TH_BLEND"]; out=os.environ["TH_OUT"]; views=os.environ.get("TH_VIEWS","face").split(","); res=int(os.environ.get("TH_RES","900"))
os.makedirs(out,exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=blend); sc=bpy.context.scene
sc.render.engine='CYCLES'; sc.cycles.device='GPU'
try:
    pr=bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type='OPTIX'; pr.get_devices()
    for d in pr.devices: d.use=True
except Exception as e: print(e)
sc.cycles.samples=int(os.environ.get("TH_SAMPLES","64")); sc.cycles.use_denoising=True
sc.render.image_settings.file_format='PNG'
K=0.1/1.75
w=bpy.data.worlds.new("w"); sc.world=w; w.use_nodes=True
w.node_tree.nodes["Background"].inputs[0].default_value=(0.012,0.016,0.026,1)
def light(n,loc,e,col,size,tgt):
    d=bpy.data.lights.new(n,'AREA'); d.energy=e; d.color=col; d.size=size
    o=bpy.data.objects.new(n,d); sc.collection.objects.link(o); o.location=loc
    o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
def setup(tgt, k):
    for o in [o for o in sc.objects if o.type=='LIGHT']: bpy.data.objects.remove(o)
    light("key",(tgt[0]+1.4*k,tgt[1]-1.2*k,tgt[2]+0.5*k),90*k*k,(1.0,0.745,0.525),0.6*k,tgt)
    light("rim",(tgt[0]-1.5*k,tgt[1]+1.3*k,tgt[2]+0.6*k),45*k*k,(0.56,0.67,0.84),0.8*k,tgt)
    light("fill",(tgt[0]-0.5*k,tgt[1]-2.2*k,tgt[2]+0.2*k),6*k*k,(0.56,0.67,0.84),1.2*k,tgt)
bpy.ops.mesh.primitive_plane_add(size=1.0,location=(0,0,0)); fl=bpy.context.object
m=bpy.data.materials.new("floor"); m.use_nodes=True; b=m.node_tree.nodes["Principled BSDF"]
b.inputs["Base Color"].default_value=(0.03,0.022,0.016,1); b.inputs["Roughness"].default_value=0.8; fl.data.materials.append(m)
cd=bpy.data.cameras.new("c"); cam=bpy.data.objects.new("c",cd); sc.collection.objects.link(cam); sc.camera=cam; cd.clip_start=0.0005; cd.clip_end=10
# vistas: (direccion, objetivo z (m), distancia, lente, ancho de imagen/alto)
V={"front":((0,-1,0),0.05,0.30,50,(0.7,1)),"side":((1,0,0),0.05,0.30,50,(0.7,1)),"back":((0,1,0),0.05,0.30,50,(0.7,1)),"q3":((0.7,-0.7,0),0.05,0.30,50,(0.7,1)),
   "face":((0.25,-1,0.05),0.0938,0.052,85,(1,1)),"face3":((0.85,-0.6,0.05),0.0938,0.052,85,(1,1)),"facel":((1,-0.15,0.0),0.0925,0.085,85,(1,1)),"eye":((0.15,-1,0.0),0.0943,0.035,85,(1,1)),"eyef":((0.0,-1,0.0),0.0944,0.017,85,(1,1))}
dgp=bpy.context.evaluated_depsgraph_get()
def ectr(n):
    o=bpy.data.objects[n].evaluated_get(dgp); ps=[o.matrix_world@v.co for v in o.data.vertices]; return sum(ps,Vector())/len(ps)
eL,eR=ectr("eye_L"),ectr("eye_R"); emid=(eL+eR)/2; yaw=math.atan2((eL.y-eR.y),(eL.x-eR.x)); print("EYES",tuple(round(c*1e3,2) for c in emid),"yaw",math.degrees(yaw),flush=True)
for v in views:
    d,z,dist,lens,asp=V[v]; d=Vector(d).normalized(); tgt=Vector((0,-0.0025 if z>0.09 else -0.002,z))
    if z>0.09:
        tgt=Vector((emid.x,emid.y,emid.z+(z-0.0943))); d=Matrix.Rotation(yaw,3,'Z')@d
    setup(tgt,0.057 if z<0.09 else 0.057)
    fl.scale=(0.5,0.5,1)
    cd.lens=lens; cam.location=tgt+d*dist; cam.rotation_euler=(tgt-cam.location).to_track_quat('-Z','Y').to_euler()
    sc.render.resolution_x=int(res*asp[0]); sc.render.resolution_y=int(res*asp[1]); sc.render.filepath=f"{out}/{v}.png"
    bpy.ops.render.render(write_still=True); print("rendered",v,flush=True)
