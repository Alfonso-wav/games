# Tento v3.1 game mesh (T-037.A9) - 01 retopo: Tento_body (160k voxel tris) -> quadriflow quads -> shrinkwrap to the high mesh.
# blender -b --python this   (env QF=target quads, default 10500 = ~21k tris). Saves tento_v31_game.blend with Tento_game (low) + Tento_high (hidden, source for bake).
import bpy, bmesh, os, time, math
from mathutils import Vector
t0 = time.time(); QF = int(os.environ.get('QF', '10500'))
SRC = r'.\art\source\3d\characters\tento_v3_concept_v31b.blend'
OUT = r'.\art\source\3d\characters\tento_v31_game.blend'
bpy.ops.wm.open_mainfile(filepath=SRC)
hi = bpy.data.objects['Tento_body']
for ob in bpy.data.objects:
    if ob is not hi: bpy.data.objects.remove(ob, do_unlink=True)
hi.name = 'Tento_high'; hi.data.name = 'Tento_high'
# high without particle systems (they live on the game mesh later); keep vertex groups + attributes as bake/transfer source
for m in list(hi.modifiers): hi.modifiers.remove(m)
print('HIGH verts', len(hi.data.vertices), 'vgroups', [g.name for g in hi.vertex_groups])
lo = hi.copy(); lo.data = hi.data.copy(); lo.name = 'Tento_game'; lo.data.name = 'Tento_game'
bpy.context.scene.collection.objects.link(lo)
bpy.ops.object.select_all(action='DESELECT')
bpy.context.view_layer.objects.active = lo; lo.select_set(True)
# drop vertex groups + attributes before quadriflow (re-transferred later by script 03)
lo.vertex_groups.clear()
for a in [a.name for a in lo.data.attributes if not a.name.startswith('.') and a.name != 'position']:
    lo.data.attributes.remove(lo.data.attributes[a])
bm_ = bmesh.new(); bm_.from_mesh(lo.data); bmesh.ops.remove_doubles(bm_, verts=bm_.verts, dist=1e-6); bmesh.ops.dissolve_degenerate(bm_, edges=bm_.edges, dist=1e-6); bmesh.ops.triangulate(bm_, faces=bm_.faces); bmesh.ops.recalc_face_normals(bm_, faces=bm_.faces); print('nonman', sum(1 for e in bm_.edges if not e.is_manifold), 'faces', len(bm_.faces)); print('volume', bm_.calc_volume(signed=True)); bm_.to_mesh(lo.data); bm_.free()
dm = lo.modifiers.new('dec', 'DECIMATE'); dm.decimate_type = 'COLLAPSE'; dm.ratio = float(os.environ.get('DEC', '0.15')); dm.use_collapse_triangulate = True
bpy.ops.object.modifier_apply(modifier='dec'); print('decimated faces', len(lo.data.polygons))
r = bpy.ops.object.quadriflow_remesh(mode='FACES', target_faces=QF, use_mesh_symmetry=False, use_preserve_sharp=False, use_preserve_boundary=False, smooth_normals=True, seed=3)
print('quadriflow', r, 'faces', len(lo.data.polygons), 'time', round(time.time() - t0, 1))
nq = sum(1 for p in lo.data.polygons if len(p.vertices) == 4); print('quads', nq, 'tris/ngons', len(lo.data.polygons) - nq, 'tris total', sum(len(p.vertices) - 2 for p in lo.data.polygons))
# re-project onto the high mesh (quadriflow shrinks thin forms a little)
sw = lo.modifiers.new('sw', 'SHRINKWRAP'); sw.target = hi; sw.wrap_method = 'NEAREST_SURFACEPOINT'; sw.wrap_mode = 'ON_SURFACE'
bpy.ops.object.modifier_apply(modifier='sw')
bpy.ops.object.shade_smooth()
hi.hide_set(True)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print('done', round(time.time() - t0, 1))
