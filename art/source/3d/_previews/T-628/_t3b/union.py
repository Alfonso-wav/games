import bpy, math
from mathutils import Vector
P='./'
OUT=P+'art/source/3d/_previews/T-628/_t3b/'
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=P+'game/assets/models/buildings/house_exterior.glb')
bpy.ops.import_scene.gltf(filepath='C:/Users/usuario/AppData/Local/Temp/t628_3e/house_interior.glb')
for ob in bpy.data.objects:
    if ob.type=='MESH' and any(t in ob.name for t in ('_high','_lod1','_lod2')): ob.hide_render=True
d=bpy.data.objects.get('Door_Main')
if d: d.rotation_mode='XYZ'; d.rotation_euler[2]=math.radians(95)
sc=bpy.context.scene
w=bpy.data.worlds.new('w'); w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.35,.42,.6,1); w.node_tree.nodes['Background'].inputs[1].default_value=1.2; sc.world=w
def light(k,loc,e,rot=None):
    l=bpy.data.lights.new(k,k); l.energy=e
    o=bpy.data.objects.new(k,l); sc.collection.objects.link(o); o.location=loc
    if rot: o.rotation_euler=rot
    return o
light('SUN',(0,0,50),4,(math.radians(40),0,math.radians(-30)))
for loc in ((-1.2,-2.5,3.4),(-2.4,2.0,3.2),(0,-1,3.2)): light('POINT',loc,700)
sc.render.engine='CYCLES'; sc.cycles.samples=32; sc.cycles.use_denoising=True
sc.render.resolution_x=640; sc.render.resolution_y=360
def shot(n,loc,tgt,lens):
    c=bpy.data.objects.new('c'+n,bpy.data.cameras.new('c'+n)); sc.collection.objects.link(c)
    c.location=loc; c.data.lens=lens
    c.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
    sc.camera=c; sc.render.filepath=OUT+'u_'+n+'.png'; bpy.ops.render.render(write_still=True)
shot('cancela',(-1.2,-16,1.7),(-1.2,-4.5,1.8),28)
shot('puerta_fuera',(-3.6,-8.3,1.7),(-1.6,-4.3,1.4),30)
shot('puerta_dentro',(-1.2,-1.2,2.3),(-1.2,-4.3,1.7),26)
shot('ventana_estudio',(-2.4,0.6,2.3),(-2.4,4.3,2.1),24)
print('UNIONDONE')
