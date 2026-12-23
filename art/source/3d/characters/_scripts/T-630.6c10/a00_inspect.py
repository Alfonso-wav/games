# T-630.6c10 a00: inspeccion SOLO LECTURA de la barrena, el personaje y el blockout empunado.
# blender -b --python a00_inspect.py -- <blend>
import bpy, sys, math
from mathutils import Vector
a = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.open_mainfile(filepath=a[0])
print('FILE', a[0], 'frame', bpy.context.scene.frame_current)
dg = bpy.context.evaluated_depsgraph_get()
for o in sorted(bpy.data.objects, key=lambda o: o.name):
    bb = ''
    tris = ''
    if o.type == 'MESH':
        oe = o.evaluated_get(dg); me = oe.to_mesh(); me.calc_loop_triangles(); tris = len(me.loop_triangles)
        P = [oe.matrix_world @ v.co * 1000 for v in me.vertices]
        if P: bb = '[%.1f %.1f %.1f]..[%.1f %.1f %.1f]' % (tuple(min(p[i] for p in P) for i in range(3)) + tuple(max(p[i] for p in P) for i in range(3)))
        oe.to_mesh_clear()
    mw = o.matrix_world
    print(o.name.ljust(30), o.type.ljust(9), 'par', (o.parent.name if o.parent else '-').ljust(24), 'loc(mm) %.2f %.2f %.2f' % tuple(x * 1000 for x in mw.translation),
          'rot', tuple(round(math.degrees(x), 1) for x in mw.to_euler()), 'tris', tris, bb, 'act', (o.animation_data.action.name if o.animation_data and o.animation_data.action else '-'),
          'hide', o.hide_render, 'col', o.users_collection[0].name if o.users_collection else '-')
print('ACTIONS', [(ac.name, tuple(ac.frame_range)) for ac in bpy.data.actions])
