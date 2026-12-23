# T-630.6c19 v19: comprueba que todas las imagenes de v7 cargan (tamano > 0) tras reabrir.
import sys, bpy
bpy.ops.wm.open_mainfile(filepath=sys.argv[sys.argv.index('--') + 1])
bad = [i.name for i in bpy.data.images if i.type == 'IMAGE' and i.source == 'FILE' and (i.size[0] == 0 or i.has_data is False and not i.packed_file and i.size[0] == 0)]
print('[V] imagenes', len([i for i in bpy.data.images if i.source == 'FILE']), 'sin cargar', bad)
for i in bpy.data.images:
    if i.name.startswith('c19_'): print('[V]', i.name, tuple(i.size), i.filepath)
