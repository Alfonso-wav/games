# tento_v31_mast_merge.py - T-037.A14cc / Bruno. Merges the beacon mast (Tento_mast + bones mast_root / mast_ext / mast_flag) into a rig blend.
#   blender -b <rig>.blend --python tento_v31_mast_merge.py -- [armature_name] [mast_blend] [out_blend]
#     armature_name  default Tento_rig;  mast_blend default art/source/3d/characters/tento_v31_mast.blend (read only, appended);  out_blend default: nothing saved
# Run it AFTER tento_v31_props_merge.py (needs the bone 'quiver'; falls back to Chest). Idempotent (existing object / bones are kept).
# build_tento_v31.py hook (not applied by me): in _bstep add   elif name == "mast": _run_merge(SD + "/tento_v31_mast_merge.py", [RIG, "", out]); _check_modifiers(bpy, ("Tento_mast",))
#   and put "mast" after "extra" in STEPS / the internal() chain. Object Tento_mast: 100 % skinned, 3 deform groups mast_root / mast_ext / mast_flag.
# Rest = FOLDED in the quiver. Deploy: pose mast_ext loc.y = +0.67 (bone axis). Idle: pose mast_flag scale (0.22, 0.15, 1.0).
import bpy, sys, json
from mathutils import Vector
D = './art/source/3d/characters'
a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
arm_name = a[0] if len(a) > 0 and a[0] else 'Tento_rig'
src = a[1] if len(a) > 1 and a[1] else D + '/tento_v31_mast.blend'
outp = a[2] if len(a) > 2 and a[2] else None
sc = bpy.context.scene; rig = bpy.data.objects.get(arm_name)
assert rig is not None and rig.type == 'ARMATURE', 'armature not found: ' + str(arm_name)
info = json.load(open(D + '/_scripts/tento_v31_mast_bones.json'))
par0 = 'quiver' if rig.data.bones.get('quiver') else 'Chest'
assert rig.data.bones.get(par0), 'neither quiver nor Chest in the rig'
if not all(rig.data.bones.get(n) for n in info['bones']):
    ctx = bpy.context; prev = ctx.view_layer.objects.active
    ctx.view_layer.objects.active = rig; rig.select_set(True); bpy.ops.object.mode_set(mode='EDIT'); eb = rig.data.edit_bones
    for n, b in info['bones'].items():
        if eb.get(n): continue
        e = eb.new(n); e.head = Vector(b['head']); e.tail = Vector(b['tail']); e.align_roll(Vector(b['roll_to'])); e.use_deform = True
        e.parent = eb[b['parent'] if b['parent'] else par0]; e.use_connect = False
    bpy.ops.object.mode_set(mode='OBJECT')
    if prev: ctx.view_layer.objects.active = prev
    print('MAST bones created under', par0, flush=True)
if 'Tento_mast' not in bpy.data.objects:
    with bpy.data.libraries.load(src, link=False) as (s, d): d.objects = ['Tento_mast']
    o = d.objects[0]; sc.collection.objects.link(o); o.parent = rig; o.matrix_parent_inverse = rig.matrix_world.inverted()
    for m in list(o.modifiers): o.modifiers.remove(m)
    md = o.modifiers.new('Armature', 'ARMATURE'); md.object = rig
    print('MAST added', sum(len(p.vertices) - 2 for p in o.data.polygons), 'tris', flush=True)
if outp: bpy.ops.wm.save_as_mainfile(filepath=outp)
print('MAST merge done', flush=True)
