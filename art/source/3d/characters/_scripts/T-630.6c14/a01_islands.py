# T-630.6c14 a01: islas de la barrena en su espacio local (mm) y vista ortografica local (3 vistas) para entender que se puede abrazar. Solo lectura.
import sys
sys.path.insert(0, "./art/source/3d/characters/_scripts/T-630.6c10")
from c10lib import *
import numpy as np
a = sys.argv[sys.argv.index('--') + 1:]; bpy.ops.wm.open_mainfile(filepath=a[0]); bpy.context.view_layer.update()
I = ob('barrena_socket').matrix_world.inverted()
for o in bpy.data.objects:
    if not o.name.startswith('carburo_') or o.type != 'MESH': continue
    bm = bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table(); seen = set(); mw = I @ o.matrix_world
    for v in bm.verts:
        if v.index in seen: continue
        st = [v]; seen.add(v.index); isl = []; F = set()
        while st:
            q = st.pop(); isl.append(q)
            for f in q.link_faces: F.add(f)
            for e in q.link_edges:
                w = e.other_vert(q)
                if w.index not in seen: seen.add(w.index); st.append(w)
        P = [mw @ q.co / MM for q in isl]; mats = {o.data.materials[f.material_index].name for f in F}
        print('[I] %-24s v%4d t%4d x %.1f..%.1f y %.1f..%.1f z %.1f..%.1f %s' % (o.name[8:], len(isl), sum(len(f.verts) - 2 for f in F), *[g(p[i] for p in P) for i in range(3) for g in (min, max)], mats))
    bm.free()
# render local
keep = [o for o in bpy.data.objects if o.name.startswith('carburo_')]
for o in bpy.data.objects:
    if o.type in ('MESH', 'LIGHT') and o not in keep: o.hide_render = True
sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = 16; sc.cycles.use_denoising = True; sc.render.resolution_x = 700; sc.render.resolution_y = 900; sc.render.resolution_percentage = 100
w = bpy.data.worlds.new('n'); w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (1, 1, 1, 1); w.node_tree.nodes['Background'].inputs[1].default_value = 2.0; sc.world = w; sc.view_settings.exposure = 1.0
cd = bpy.data.cameras.new('c'); cd.type = 'ORTHO'; cd.ortho_scale = .068; cd.clip_start = .001; cam = bpy.data.objects.new('c', cd); sc.collection.objects.link(cam); sc.camera = cam
S = ob('barrena_socket').matrix_world; ims = []
for d in ((0, 0, 1), (0, 0, -1), (1, 0, 0), (-1, 0, 0)):
    d = Vector(d); y = Vector((0, -1, 0)); x = y.cross(d); L = Matrix((x, y, d)).transposed().to_4x4(); L.translation = Vector((0, -.024, 0)) + d * .1
    cam.matrix_world = S @ L; f = bpy.app.tempdir + 'v.png'; sc.render.filepath = f; bpy.ops.render.render(write_still=True); im = bpy.data.images.load(f, check_existing=False); ims.append(np.array(im.pixels[:], dtype=np.float32).reshape(900, 700, 4))
c = np.concatenate(ims, 1); out = bpy.data.images.new('s', c.shape[1], c.shape[0]); out.pixels = c.ravel().tolist(); out.filepath_raw = a[1]; out.file_format = 'PNG'; out.save()
