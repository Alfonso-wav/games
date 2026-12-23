# T-630.5f: une cabeza+cuerpo (head blend, PARAMETRO) con ropa y equipo (clothes3) -> tiny_human_v3d.blend + glb.
# Uso: blender -b --python f10_assemble.py -- <head.blend> <out.blend> [<out.glb> | none] [<clothes.blend>]
# Reentrante por construccion: siempre parte del blend de la cabeza, nunca del resultado anterior.
# Ejemplo cabeza nueva (T-630.5j): ... -- .../tiny_human_v3d_head3.blend .../tiny_human_v3d.blend .../_export/tiny_human_v3d.glb
import bpy, os, sys
from mathutils import Vector
from mathutils.bvhtree import BVHTree
M = 0.001
A = sys.argv[sys.argv.index("--") + 1:]
HEAD, OUTB = A[0], A[1]
GLB = A[2] if len(A) > 2 and A[2].lower() != "none" else None
CLO = A[3] if len(A) > 3 else "./art/source/3d/characters/tiny_human_v3d_clothes3.blend"
bpy.ops.wm.open_mainfile(filepath=HEAD)
sc = bpy.context.scene
rig = bpy.data.objects['TinyHuman_body.rig']; body = bpy.data.objects['TinyHuman_body']; ad = rig.animation_data
for a in bpy.data.actions: a.use_fake_user = True
# 1) fuera la ropa y el equipo viejos de la cabeza (y sus materiales/imagenes huerfanos)
old = [o for o in bpy.data.objects if o.name.startswith(('outfit_', 'equip_'))]
oldmats = set(m for o in old if o.type == 'MESH' for m in o.data.materials if m)
print("[F] ropa/equipo viejos fuera:", sorted(o.name for o in old))
for o in old:
    me = o.data; bpy.data.objects.remove(o, do_unlink=True)
    if me and me.users == 0: bpy.data.meshes.remove(me)
body_mats = set(m for o in bpy.data.objects if o.type == 'MESH' for m in o.data.materials if m)
for m in oldmats:
    if m not in body_mats and m.users == 0: bpy.data.materials.remove(m)
# 2) ropa y equipo nuevos desde clothes3
with bpy.data.libraries.load(CLO, link=False) as (s, d):
    d.objects = [n for n in s.objects if n.startswith(('outfit_', 'equip_'))]
    d.actions = [n for n in s.actions if n == 'idle_pose' and n not in bpy.data.actions]
new = [o for o in d.objects if o]
if 'idle_pose' in bpy.data.actions: bpy.data.actions['idle_pose'].use_fake_user = True
print("[F] acciones:", [x.name for x in bpy.data.actions])
for o in new:
    sc.collection.objects.link(o)
    for md in o.modifiers:
        if md.type == 'ARMATURE': md.object = rig
        for p in ('target', 'object'):
            if hasattr(md, p) and md.type != 'ARMATURE' and getattr(md, p) is not None: print("[F] AVISO modificador", o.name, md.type, p, getattr(md, p).name)
    mpi = o.matrix_parent_inverse.copy()
    o.parent = rig; o.parent_type = 'OBJECT'; o.matrix_parent_inverse = mpi
print("[F] objetos nuevos:", sorted(o.name for o in new))
# dependencias arrastradas por el append (rig/cuerpo duplicados): fuera, y datos huerfanos
for o in [o for o in bpy.data.objects if o not in new and o.name not in ('TinyHuman_body', 'TinyHuman_body.rig') and o.type in ('ARMATURE',) and o.name.startswith('TinyHuman_body.rig.')]:
    ad_ = o.data; print("[F] quito duplicado", o.name); bpy.data.objects.remove(o, do_unlink=True)
    if ad_ and ad_.users == 0: bpy.data.armatures.remove(ad_)
for im in [i for i in bpy.data.images if i.users == 0 and i.name not in ('Render Result', 'Viewer Node')]: bpy.data.images.remove(im)
for im in list(bpy.data.images):  # los originales se borraron: quitar el sufijo .001 de los que quedan
    if im.name.endswith('.001') and im.name[:-4] not in bpy.data.images: im.name = im.name[:-4]
for me in [m for m in bpy.data.meshes if m.users == 0]: bpy.data.meshes.remove(me)
for me in list(bpy.data.meshes):
    if me.name.endswith('.001') and me.name[:-4] not in bpy.data.meshes: me.name = me.name[:-4]
print("[F] sobrantes con .001:", [o.name for o in bpy.data.objects if '.0' in o.name], [m.name for m in bpy.data.materials if '.0' in m.name])
# 3) pose y acciones
rig.data.pose_position = 'POSE'
def setact(nm): ad.action = bpy.data.actions[nm]; ad.action_slot = ad.action.slots[0]; sc.frame_set(1); bpy.context.view_layer.update()
setact('idle_pose')
assert 'idle_pose' in bpy.data.actions and bpy.data.actions['idle_pose'].name == 'idle_pose', "falta idle_pose"
print("[F] idle_pose slots", [s.name_display for s in bpy.data.actions['idle_pose'].slots])
# 4) texturas de las dos fuentes: existen y cargan
imgs = {}
for m in bpy.data.materials:
    if m.node_tree:
        for n in m.node_tree.nodes:
            if n.type == 'TEX_IMAGE' and n.image: imgs[n.image.name] = n.image
for im in imgs.values():
    if im.packed_file is None and im.source == 'FILE':
        im.filepath = bpy.path.abspath(im.filepath) if im.filepath.startswith('//') else im.filepath
        if not os.path.exists(bpy.path.abspath(im.filepath)): print("[F] FALTA textura", im.name, im.filepath)
        im.reload()
    print("[F] img", im.name, tuple(im.size), im.colorspace_settings.name, "packed" if im.packed_file else os.path.basename(im.filepath))
# 5) poke-through
outf = [o for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith('outfit_')]
equ = [o for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith('equip_')]
def poke(label):
    dg = bpy.context.evaluated_depsgraph_get(); bvh = BVHTree.FromObject(body, dg); res = {}; tot = 0
    for o in outf:
        eo = o.evaluated_get(dg); me = eo.to_mesh(); n = 0; w = 0.0; mw = eo.matrix_world
        for v in me.vertices:
            co = mw @ v.co; loc, nr, idx, dd = bvh.find_nearest(co)
            if loc is not None and dd < 1.5 * M and (co - loc).dot(nr) < -0.02 * M: n += 1; w = max(w, dd / M)
        res[o.name] = (n, round(w, 3)); tot += n; eo.to_mesh_clear()
    print("[F] poke", label, "TOTAL", tot, {k: v for k, v in res.items() if v[0]} or "0 en todas")
    # barba/pelo/cejas contra el jersey: vertices por DEBAJO de la superficie del jersey (dentro de la tela) a menos de 2 mm
    jer = bpy.data.objects['outfit_jersey']; jb = BVHTree.FromObject(jer.evaluated_get(dg), dg); jmw = jer.evaluated_get(dg).matrix_world
    for hn in ('beard_strands', 'beard_cards', 'hair_cards', 'brow_strands', 'brow_cards'):
        ho = bpy.data.objects.get(hn)
        if ho is None: continue
        he = ho.evaluated_get(dg); hm = he.to_mesh(); n = 0; mn = 1e9; dmin = 1e9
        for v in hm.vertices:
            co = he.matrix_world @ v.co; loc, nr, idx, dd = jb.find_nearest(co)
            if loc is None: continue
            dmin = min(dmin, dd / M)
            sd = (co - loc).dot(nr)
            if dd < 2 * M and sd < 0: n += 1; mn = min(mn, sd / M)
        he.to_mesh_clear(); print("[F]   %s vs jersey: verts dentro de la tela %d, prof max %.3f mm, dist min %.3f mm" % (hn, n, -mn if n else 0, dmin))
    # piel (cuerpo) por encima de la superficie del jersey: vertices de piel fuera de la tela cerca del cuello
    be = body.evaluated_get(dg); bm_ = be.to_mesh(); n = 0; mx = 0.0
    for v in bm_.vertices:
        co = be.matrix_world @ v.co; loc, nr, idx, dd = jb.find_nearest(co)
        if loc is not None and dd < 0.6 * M and (co - loc).dot(nr) > 0.02 * M and co.z > 0.07: n += 1; mx = max(mx, dd / M)
    be.to_mesh_clear(); print("[F]   piel z>70mm a <0.6mm del jersey y por fuera de la tela:", n, "max", round(mx, 3), "mm")
rig.data.pose_position = 'REST'; bpy.context.view_layer.update(); poke("reposo")
rig.data.pose_position = 'POSE'
for an in ('relaxed_pose', 'relaxed_pose_outfit', 'idle_pose'): setact(an); poke("accion " + an)
# 6) cuentas
tr = lambda os_: sum(len(p.vertices) - 2 for o in os_ for p in o.data.polygons)
meshes = [o for o in bpy.data.objects if o.type == 'MESH']
HAIRN = ('hair_cards', 'brow_strands', 'beard_strands', 'beard_cards', 'brow_cards')
hair = [o for o in meshes if o.name in HAIRN]
print("[F] TRIS cuerpo", tr([body]), "ropa", tr(outf), "equipo", tr(equ), "pelo", tr(hair), "sin pelo", tr(meshes) - tr(hair), "huesos", len(rig.data.bones))
print("[F] objetos", sorted(o.name for o in meshes))
setact('idle_pose'); rig.data.pose_position = 'POSE'
print("[F] duplicados .0xx:", [o.name for o in bpy.data.objects if '.0' in o.name], [m.name for m in bpy.data.materials if '.0' in m.name], [i.name for i in bpy.data.images if '.0' in i.name])
print("[F] mallas (objeto -> datos):", {o.name: o.data.name for o in bpy.data.objects if o.type == 'MESH' and o.data.name != o.name})
print("[F] materiales en uso", sorted((m.name, m.users) for m in bpy.data.materials))
os.makedirs(os.path.dirname(OUTB), exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=OUTB); print("[F] guardado", OUTB)
# 7) glb
if GLB:
    for nm_ in ('relaxed_pose', 'relaxed_pose_outfit', 'idle_pose'):
        a = bpy.data.actions[nm_]; ad.action = None; tk = ad.nla_tracks.new(); tk.name = nm_; st = tk.strips.new(nm_, 1, a)
        try: st.action_slot = a.slots[0]
        except Exception as e: print("[F] strip slot", e)
    ad.action = None; sel = [rig] + meshes; bpy.ops.object.select_all(action='DESELECT')
    for o in sel: o.select_set(True)
    bpy.context.view_layer.objects.active = rig; os.makedirs(os.path.dirname(GLB), exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=GLB, export_format='GLB', use_selection=True, export_apply=False, export_animations=True, export_yup=True, export_animation_mode='NLA_TRACKS', export_image_format='JPEG', export_jpeg_quality=88)
    print("[F] glb bytes", os.path.getsize(GLB), "objetos", len(sel))
print("[F] OK")
