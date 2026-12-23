import sys, bpy
a = sys.argv[sys.argv.index('--') + 1:]; bpy.ops.wm.open_mainfile(filepath=a[0])
rig = bpy.data.objects['TinyHuman_body.rig']
print('[B]', [(b.name, b.parent.name if b.parent else '-', tuple(round(x, 2) for x in (b.tail_local - b.head_local).normalized()), b.use_connect) for b in rig.data.bones if not any(f in b.name for f in ('_02_', '_03_'))])
print('[B] rot modes', {pb.rotation_mode for pb in rig.pose.bones}, 'frame', bpy.context.scene.frame_current, 'rig rot', tuple(rig.rotation_euler), 'loc', tuple(round(x, 3) for x in rig.location), 'scale', tuple(rig.scale))
