# T-630.5l: inspecciona head4 y clothes5: acciones, materiales->texturas, huesos
import bpy, sys, os
for P in sys.argv[sys.argv.index("--")+1:]:
    bpy.ops.wm.open_mainfile(filepath=P)
    print("[I] ====", os.path.basename(P))
    print("[I] actions", [(a.name, a.users, a.use_fake_user, tuple(a.frame_range)) for a in bpy.data.actions])
    rig = bpy.data.objects.get('TinyHuman_body.rig'); print("[I] huesos", len(rig.data.bones) if rig else None, "pose_position", rig.data.pose_position if rig else None, "action activa", rig.animation_data.action.name if rig and rig.animation_data and rig.animation_data.action else None)
    for m in bpy.data.materials:
        if m.node_tree:
            tx = [(n.image.name, n.image.filepath, n.image.packed_file is not None) for n in m.node_tree.nodes if n.type=='TEX_IMAGE' and n.image]
            print("[I] mat", m.name, m.users, tx)
    print("[I] objetos", sorted((o.name, o.type) for o in bpy.data.objects if o.name.startswith(('TinyHuman','hair','brow','beard'))))
    print("[I] objs ropa/equipo", sorted(o.name for o in bpy.data.objects if o.name.startswith(('outfit_','equip_'))))
