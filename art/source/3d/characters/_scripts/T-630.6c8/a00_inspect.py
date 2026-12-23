# T-630.6c8 a00: inspeccion SOLO LECTURA de blockouts y personaje (no guarda nada).
# blender -b --python a00_inspect.py -- <blend>
import bpy, sys
a = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.open_mainfile(filepath=a[0])
print('FILE', a[0])
for o in bpy.data.objects:
    n = o.name.lower()
    if any(k in n for k in ('barrena', 'drill', 'socket', 'grip', 'asa', 'espiral')):
        bb = [o.matrix_world @ __import__('mathutils').Vector(c) for c in o.bound_box] if o.type == 'MESH' else []
        mn = [round(min(v[i] for v in bb) * 1000, 2) for i in range(3)] if bb else None
        mx = [round(max(v[i] for v in bb) * 1000, 2) for i in range(3)] if bb else None
        print(o.name, o.type, 'loc(mm)', [round(x * 1000, 2) for x in o.matrix_world.translation], 'rotEul', [round(x, 1) for x in __import__('math').degrees(1) * __import__('mathutils').Vector(o.matrix_world.to_euler())], 'parent', o.parent.name if o.parent else None, 'bb', mn, mx,
              'tris', sum(len(p.vertices) - 2 for p in o.data.polygons) if o.type == 'MESH' else '')
