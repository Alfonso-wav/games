# T-209.4 f5: vistas de la hoja + renders de moire (headless). blender -b orox_v3.blend --python este -- <views|moire>
import bpy, sys, math
from mathutils import Vector
CH="./art/source/3d/characters/"; PV="./art/source/3d/_previews/"
what=sys.argv[sys.argv.index("--")+1]
bpy.ops.wm.open_mainfile(filepath=CH+"orox_v3.blend")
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
    o.rotation_euler=(Vector((0,0,.9))-Vector(loc)).to_track_quat('-Z','Y').to_euler()
light("key",(1.6,-1.2,1.8),170,(1,.92,.8),.6); light("rim",(-1.4,1.8,1.7),650,(.6,.75,1),.5)
cd=bpy.data.cameras.new("c"); cam=bpy.data.objects.new("c",cd); sc.collection.objects.link(cam); sc.camera=cam
def shoot(path,loc,target,res,lens=50,samples=40,vfov=None):
    if vfov: cd.sensor_fit='VERTICAL'; cd.sensor_height=24; cd.lens=12/math.tan(math.radians(vfov/2))
    else: cd.sensor_fit='AUTO'; cd.sensor_height=24; cd.lens=lens
    sc.cycles.samples=samples; cam.location=loc
    cam.rotation_euler=(Vector(target)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
    sc.render.resolution_x,sc.render.resolution_y=res; sc.render.resolution_percentage=100; sc.render.filepath=path
    bpy.ops.render.render(write_still=True)
if what=="views":
    pass
    P=PV+"_f5_"
    shoot(P+"front.png",(0,-4.2,.75),(0,0,.72),(560,860),70)
    shoot(P+"q34.png",(3.0,-3.0,.75),(0,0,.72),(560,860),70)
    shoot(P+"side.png",(4.2,0,.75),(0,0,.72),(560,860),70)
    shoot(P+"portrait.png",(0,-1.9,1.1),(0,0,1.1),(560,860),50)
    shoot(P+"temple.png",(1.3,-1.1,1.15),(0,-.1,1.12),(560,860),50)
else:
    for d in(2.4,4.5):
        for tag,res,s in(("1x",(1280,720),24),("4x",(5120,2880),24)):
            shoot(PV+"_f5_moire_%s_%s.png"%(d,tag),(0,-d,.8),(0,0,.8),res,samples=s,vfov=60)
