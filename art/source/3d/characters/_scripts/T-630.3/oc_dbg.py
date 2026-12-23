# depuracion: colores por objeto y render con th_render_check
import bpy, sys
src, dst = sys.argv[-2], sys.argv[-1]
bpy.ops.wm.open_mainfile(filepath=src)
cols = {'jersey':(0.2,0.3,0.6),'trousers':(0.6,0.5,0.25),'boots':(0.15,0.1,0.08),'peto_front':(0.7,0.15,0.1),'peto_back':(0.1,0.5,0.2),'ties':(0.9,0.9,0.1),'button':(0.9,0.9,0.8)}
for o in bpy.data.objects:
    if o.name.startswith('outfit_') and o.type=='MESH':
        k=o.name[7:]; c=cols.get(k)
        if not c: continue
        m=bpy.data.materials.new('d_'+k); m.use_nodes=True
        m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(*c,1)
        m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=0.6
        o.data.materials.clear(); o.data.materials.append(m)
bpy.ops.wm.save_as_mainfile(filepath=dst)
