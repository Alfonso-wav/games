# T-630.6c16 a06: verificacion corta de un fichero: objetos, piel, padres de los guantes, llama a la vista desde la camara principal. Solo lectura.
# blender -b --python a06_final.py -- <blend>
import bpy, sys
from mathutils import Vector
bpy.ops.wm.open_mainfile(filepath=sys.argv[sys.argv.index('--') + 1]); bpy.context.scene.frame_set(1); dg = bpy.context.evaluated_depsgraph_get()
print('[F] objetos', len(bpy.data.objects), 'caras de piel', len(bpy.data.objects['TinyHuman_body'].data.polygons))
for n in ('c16_guante_l', 'c16_guante_r', 'c16_correa_asa'):
    o = bpy.data.objects.get(n)
    if o: print('[F]', n, 'padre', o.parent and o.parent.name, 'grupos', [g.name for g in o.vertex_groups], 'mods', [m.type for m in o.modifiers], 'escala', tuple(o.scale), 'materiales', [m.name for m in o.data.materials])
print('[F] argollas o c15 restantes', [o.name for o in bpy.data.objects if 'c15' in o.name or 'anilla' in o.name or 'argolla' in o.name])
cam = Vector((-.002, -.012, .054)) + Vector((.62, -1, .22)).normalized() * .27; f = bpy.data.objects['c7_lampara_llama']; oe = f.evaluated_get(dg); me = oe.to_mesh(); P = [oe.matrix_world @ p.center for p in me.polygons]; oe.to_mesh_clear(); v = 0; who = {}
for p in P:
    d = (p - cam).normalized(); o_ = cam.copy()
    for _ in range(20):
        h, loc, _n, _i, ob, _m = bpy.context.scene.ray_cast(dg, o_, d)
        if not h or not (ob.hide_render or ob.name.startswith('stage_')): break
        o_ = loc + d * 1e-6
    if h and ob.name == f.name and (loc - p).length < 3e-5: v += 1
    elif h and ob.name != f.name: who[ob.name] = who.get(ob.name, 0) + 1
print('[F] llama: caras a la vista', v, 'de', len(P), '(la mitad mira al otro lado); la tapan', who)
