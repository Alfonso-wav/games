# T-630.6c20 a20: inventario de v8 (copia de v7). Solo lectura.
import sys, bpy
a = sys.argv[sys.argv.index('--') + 1:]; bpy.ops.wm.open_mainfile(filepath=a[0])
rig = bpy.data.objects['TinyHuman_body.rig']
print('[R] frame', bpy.context.scene.frame_current, 'pose_position', rig.data.pose_position, 'action', rig.animation_data.action.name if rig.animation_data and rig.animation_data.action else None, 'actions', [x.name for x in bpy.data.actions])
rows = []
for o in sorted(bpy.data.objects, key=lambda o: o.name):
    if o.type != 'MESH': continue
    me = o.data; me.calc_loop_triangles()
    rows.append((o.name, o.parent.name if o.parent else '-', 'H' if o.hide_render else 'v', 'vg%d' % len(o.vertex_groups), ','.join(m.type[:4] for m in o.modifiers), len(me.vertices), len(me.loop_triangles), ','.join(u.name for u in me.uv_layers), ','.join((m.name if m else '-') for m in me.materials)[:60]))
for r in rows: print('[O]', *r)
print('[N] mallas', len(rows), 'tris', sum(r[6] for r in rows))
for n in ('c17_guantes', 'outfit_boots', 'v4_cana_botas'):
    o = bpy.data.objects.get(n)
    if o: print('[G]', n, [(m.name if m else None) for m in o.data.materials], o.get('c18_orig_mats') and list(o['c18_orig_mats']))
print('[I]', [(i.name, i.filepath, tuple(i.size), i.packed_file is not None) for i in bpy.data.images if i.source == 'FILE'])
print('[A] arm children', [o.name for o in rig.children])
print('[D] barrena', [(o.name, o.parent.name, o.parent_type, o.parent_bone) for o in bpy.data.objects if o.name.startswith('carburo_hand_drill') or o.name == 'barrena_socket'][:12])
print('[B] huesos mano', [b.name for b in rig.data.bones if 'hand' in b.name or 'socket' in b.name])
