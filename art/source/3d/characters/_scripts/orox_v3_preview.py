import bpy, sys, math, json, numpy as np
from mathutils import Vector
CH="./art/source/3d/characters/"
PV="./art/source/3d/_previews/"
mode=sys.argv[sys.argv.index("--")+1]   # v3 | v2
bpy.ops.wm.open_mainfile(filepath=CH+("orox_v3.blend" if mode=="v3" else "orox_v2.blend"))
sc=bpy.context.scene
for o in list(bpy.data.objects):
    if o.type in("LIGHT","CAMERA"): bpy.data.objects.remove(o)
sc.render.engine='CYCLES'; sc.cycles.samples=40; sc.cycles.device='CPU'; sc.cycles.use_denoising=False
sc.view_settings.view_transform='Standard'; sc.view_settings.look='None'
w=bpy.data.worlds.new("w"); w.use_nodes=True; w.node_tree.nodes["Background"].inputs[0].default_value=(.01,.011,.014,1); w.node_tree.nodes["Background"].inputs[1].default_value=1
sc.world=w
def light(name,loc,energy,color=(1,1,1),size=.3):
    l=bpy.data.lights.new(name,'AREA'); l.energy=energy; l.color=color; l.size=size
    o=bpy.data.objects.new(name,l); sc.collection.objects.link(o); o.location=loc
    d=Vector((0,0,.9))-Vector(loc); o.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
# lateral oscura + rim (leccion T-209.0)
light("key",(1.6,-1.2,1.8),170,(1,.92,.8),.6)
light("rim",(-1.4,1.8,1.7),650,(.6,.75,1),.5)
cam_d=bpy.data.cameras.new("c"); cam=bpy.data.objects.new("c",cam_d); sc.collection.objects.link(cam); sc.camera=cam
cam_d.lens=50
def shoot(name,loc,target,res,lens=50):
    cam_d.lens=lens; cam.location=loc
    cam.rotation_euler=(Vector(target)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
    sc.render.resolution_x,sc.render.resolution_y=res; sc.render.filepath=PV+"_t2093b_"+name+".png"
    bpy.ops.render.render(write_still=True)
def sigmaL(path,cx,cy,n=64):
    im=bpy.data.images.load(path); W,H=im.size; a=np.array(im.pixels[:]).reshape(H,W,4)[:,:,:3]
    c=a[H-cy-n//2:H-cy+n//2, cx-n//2:cx+n//2]
    lin=np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
    Y=lin@np.array([.2126,.7152,.0722]); L=np.where(Y>216/24389,116*np.cbrt(Y)-16,Y*24389/27)
    return float(L.std()), float(L.mean())
if mode=="v3":
    shoot("front",(0,-4.2,.75),(0,0,.72),(560,860),70)
    shoot("side",(4.2,0,.75),(0,0,.72),(560,860),70)
    shoot("q34",(3.0,-3.0,.75),(0,0,.72),(560,860),70)
    shoot("eye",(.35,-.85,1.18),(.05,-.3,1.17),(560,560),60)
# C02: retrato a 1.1 m, 1080p
cx,cy=960,540
shoot("c02_"+mode,(0,-1.1-.0,1.13),(0,-.1,1.13),(1920,1080),50)
# recorte de capucha: punto de la capucha ~ z 1.30 frente
P=Vector((0,-.20,1.28)); from bpy_extras.object_utils import world_to_camera_view
co=world_to_camera_view(sc,cam,P); px=int(co.x*1920); py=int((1-co.y)*1080)
res={}
for nm,(x,y) in {"hood_top":(px,py),"hood_forehead":(960,int((1-world_to_camera_view(sc,cam,Vector((0,-.33,1.26))).y)*1080))}.items():
    res[nm]=sigmaL(PV+"_t2093b_c02_%s.png"%mode,x,y)
print("M7",mode,json.dumps(res))
json.dump(res,open(CH+"_scripts/orox_m7_%s.json"%mode,"w"))
