# T-630.6c20 v20: reabre el glb en una escena vacia y mide: altura, huesos, triangulos, mallas, imagenes con datos, UV del cuerpo y de cada material, barrena.
# blender -b --python v20_glbcheck.py -- <tiny_human_v8.glb>
import sys, bpy, numpy as np
bpy.ops.wm.read_factory_settings(use_empty=True)
G = sys.argv[sys.argv.index('--') + 1]; bpy.ops.import_scene.gltf(filepath=G)
shapes = [o for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith('Icosphere')]   # formas de hueso que crea el importador, no son del glb
print('[V] formas de hueso del importador (excluidas):', len(shapes), sum(len(o.data.polygons) for o in shapes), 'tris')
ms = [o for o in bpy.data.objects if o.type == 'MESH' and o not in shapes]; ar = [o for o in bpy.data.objects if o.type == 'ARMATURE']
tris = 0; lo = np.full(3, 1e9); hi = np.full(3, -1e9); dg = bpy.context.evaluated_depsgraph_get()
for o in ms:
    eo = o.evaluated_get(dg); me = eo.to_mesh(); me.calc_loop_triangles(); tris += len(me.loop_triangles)
    c = np.array([tuple(o.matrix_world @ v.co) for v in me.vertices]); eo.to_mesh_clear()
    if len(c): lo = np.minimum(lo, c.min(0)); hi = np.maximum(hi, c.max(0))
print('[V] mallas', len(ms), 'armature', len(ar), 'huesos', sum(len(a.data.bones) for a in ar), 'tris', tris)
print('[V] bbox mm (X,Y,Z): ancho %.2f fondo %.2f alto %.2f' % tuple((hi - lo) * 1000))
print('[V] mallas con skin (Armature):', sum(1 for o in ms if any(m.type == 'ARMATURE' for m in o.modifiers)), '| con vertex groups:', sum(1 for o in ms if len(o.vertex_groups)))
ims = [i for i in bpy.data.images if i.name != 'Render Result']
print('[V] imagenes', len(ims), [(i.name, tuple(i.size), bool(i.has_data) or bool(i.packed_file)) for i in ims])
body = next((o for o in ms if o.name.startswith('TinyHuman_body') and o.type == 'MESH' and len(o.data.vertices) > 2000), None)
print('[V] cuerpo', body.name if body else None, 'UV sets', [u.name for u in body.data.uv_layers] if body else None)
for m in bpy.data.materials:
    uvs = sorted({n.uv_map for n in m.node_tree.nodes if n.type == 'UVMAP'}) if m.node_tree else []; tx = sorted({n.image.name for n in m.node_tree.nodes if n.type == 'TEX_IMAGE' and n.image}) if m.node_tree else []
    if m.name.startswith(('c19_', 'skin', 'TinyHuman', 'Body')) or 'body' in m.name.lower(): print('[V] mat', m.name, 'uvmap nodes', uvs, 'imgs', tx)
dr = [o for o in bpy.data.objects if 'drill' in o.name]
print('[V] barrena:', [(o.name, o.type, o.parent.name if o.parent else None, o.parent_type, o.parent_bone) for o in sorted(dr, key=lambda o: o.name)], 'total piezas', len(dr))
for n in ('barrena_socket', 'carburo_hand_drill'):
    o = bpy.data.objects.get(n); print('[V]', n, (o.type, o.parent.name if o.parent else None, o.parent_type, o.parent_bone) if o else 'NO ESTA EN EL GLB')
print('[V] materiales', len(bpy.data.materials), '| nombres ejemplo', sorted(m.name for m in bpy.data.materials)[:6])
