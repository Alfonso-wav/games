# T-630.6c18 a00: inventario de v5: mallas, tris, materiales, UV, padres, modificadores, imagenes. Solo lectura.
import sys, bpy
a = sys.argv[sys.argv.index('--') + 1:]; bpy.ops.wm.open_mainfile(filepath=a[0])
tot = 0
for o in sorted(bpy.data.objects, key=lambda o: o.name):
    if o.type != 'MESH': continue
    me = o.data; t = sum(len(p.vertices) - 2 for p in me.polygons); tot += t
    print('[O] %-34s tris %6d verts %6d uv %s mats %s par %s mods %s vis %s' % (o.name, t, len(me.vertices), [u.name for u in me.uv_layers], [m.name if m else None for m in me.materials], o.parent.name if o.parent else None, [m.type for m in o.modifiers], not o.hide_render))
print('[T] total', tot)
for m in bpy.data.materials:
    img = [n.image.name for n in (m.node_tree.nodes if m.node_tree else []) if n.type == 'TEX_IMAGE' and n.image]
    print('[M]', m.name, 'users', m.users, 'imgs', img)
for i in bpy.data.images: print('[I]', i.name, i.size[:], i.filepath, 'packed' if i.packed_file else '')
print('[S]', bpy.context.scene.render.engine, bpy.context.scene.unit_settings.scale_length)
