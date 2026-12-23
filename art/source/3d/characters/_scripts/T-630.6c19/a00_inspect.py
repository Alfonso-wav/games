# T-630.6c19 a00: materiales originales por objeto y propiedades. Solo lectura.
import sys, bpy
a = sys.argv[sys.argv.index('--') + 1:]; bpy.ops.wm.open_mainfile(filepath=a[0])
for m in bpy.data.materials:
    if m.node_tree:
        for nd in m.node_tree.nodes:
            if nd.type == 'BSDF_PRINCIPLED':
                print('[M] %-22s col %s rough %.2f metal %.2f' % (m.name, tuple(round(x, 3) for x in nd.inputs['Base Color'].default_value[:3]), nd.inputs['Roughness'].default_value, nd.inputs['Metallic'].default_value)); break
for o in sorted(bpy.data.objects, key=lambda o: o.name):
    if o.type == 'MESH' and 'c18_orig_mats' in o:
        print('[O] %-28s %s' % (o.name, list(o['c18_orig_mats'])))
rig = bpy.data.objects['TinyHuman_body.rig']
print('[R] pose', rig.data.pose_position, 'action', rig.animation_data.action.name if rig.animation_data and rig.animation_data.action else None)
