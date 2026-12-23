# render malla en alambre (Cycles, modificador Wireframe emisivo). Uso: -- <blend> <out.png> <obj1,obj2> <x,y,z objetivo mm> <dist mm> <dirx,diry,dirz> <res> <rest|pose> [accion]
import bpy, sys
from mathutils import Vector
a = sys.argv[sys.argv.index("--")+1:]
bpy.ops.wm.open_mainfile(filepath=a[0]); sc = bpy.context.scene
names = a[2].split(","); tgt = Vector([float(x)/1000 for x in a[3].split(",")]); dist = float(a[4])/1000; d = Vector([float(x) for x in a[5].split(",")]).normalized()
res = int(a[6]); rig = [o for o in bpy.data.objects if o.type=='ARMATURE'][0]; rig.data.pose_position = 'REST' if a[7]=='rest' else 'POSE'
if len(a) > 8:
    ad = rig.animation_data; ad.action = bpy.data.actions[a[8]]; ad.action_slot = ad.action.slots[0]
sc.frame_set(1)
clay = bpy.data.materials.new("clay"); clay.use_nodes=True; clay.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value=(0.02,0.02,0.025,1)
em = bpy.data.materials.new("em"); em.use_nodes=True; nt=em.node_tree; nt.nodes.clear(); e=nt.nodes.new("ShaderNodeEmission"); e.inputs[1].default_value=3; o_=nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(e.outputs[0], o_.inputs[0])
for o in list(bpy.data.objects):
    if o.type == 'MESH':
        if o.name not in names: o.hide_render = True; continue
        w = o.copy(); w.data = o.data.copy(); sc.collection.objects.link(w)
        w.data.materials.clear(); w.data.materials.append(em)
        m = w.modifiers.new("wf", 'WIREFRAME'); m.thickness = 0.00006; m.use_even_offset=False
        o.data.materials.clear(); o.data.materials.append(clay)
sc.render.engine = 'CYCLES'; sc.cycles.samples = 16; sc.cycles.device='GPU'
pr = bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type = 'OPTIX'; pr.get_devices()
for dv in pr.devices: dv.use = True
sc.render.resolution_x = res; sc.render.resolution_y = res
sc.world = bpy.data.worlds.new("w"); sc.world.color=(0.01,0.01,0.012)
cd = bpy.data.cameras.new("c"); cam = bpy.data.objects.new("c", cd); sc.collection.objects.link(cam); sc.camera = cam; cd.lens=85; cd.clip_start=0.0005
cam.location = tgt + d*dist; cam.rotation_euler = (tgt-cam.location).to_track_quat('-Z','Y').to_euler()
sc.render.filepath = a[1]; bpy.ops.render.render(write_still=True)
