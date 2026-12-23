# tento_v31_props_merge.py - T-037.A11 / Bruno. Merges the Tento v3.1 game accessories into ANY rig blend that has the v3.1 base skeleton
# (Hips, Spine, Chest, Neck, Head, snout, Left/Right UpperArm/LowerArm/Hand, UpperLeg/LowerLeg/Foot/Toes).
#   blender -b <target_rig>.blend --python tento_v31_props_merge.py -- [armature_name] [props_blend] [out_blend]
#     armature_name  default: the first armature in the file
#     props_blend    default: art/source/3d/characters/tento_v31_props.blend (read only, appended)
#     out_blend      default: nothing is saved (the caller saves); give a path to save_as
# What it does (idempotent: re-running skips what exists):
#   1. adds the secondary bones lid.L, lid.R, stick (child of RightHand), quiver (child of Chest), flag_1..flag_4 (children of quiver) from
#      tento_v31_props_bones.json (rest positions in the v3.1 rest pose; the target armature must be at the same rest pose and identity transform)
#   2. appends the 10 Tento_* prop objects (and the material tento_props with its 5 atlas maps), parents each to the armature and adds the Armature modifier.
#      Vertex groups already carry the bone names (bone-bound props = 100 % on their bone; harness/splint/tag = weights copied from the body).
import bpy, sys, json, os
from mathutils import Vector
D = './art/source/3d/characters'
a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
arm_name = a[0] if len(a) > 0 and a[0] else None
props = a[1] if len(a) > 1 and a[1] else D + '/tento_v31_props.blend'
outp = a[2] if len(a) > 2 else None
sc = bpy.context.scene
rig = bpy.data.objects.get(arm_name) if arm_name else next((o for o in bpy.data.objects if o.type == 'ARMATURE'), None)
assert rig is not None and rig.type == 'ARMATURE', 'no armature found'
J = json.load(open(D + '/_scripts/tento_v31_props_bones.json', encoding='utf-8'))
if (rig.matrix_world.to_translation().length > 1e-4) or abs(rig.matrix_world.to_scale()[0] - 1) > 1e-4:
    print('MERGE WARNING: armature is not at identity transform; bone positions are in world space of the v3.1 rest pose')
bpy.context.view_layer.objects.active = rig
bpy.ops.object.select_all(action='DESELECT'); rig.select_set(True); bpy.ops.object.mode_set(mode='EDIT'); eb = rig.data.edit_bones
for n in J['order']:
    b = J['bones'][n]
    if eb.get(n): print('MERGE bone exists, skipped:', n); continue
    if eb.get(b['parent']) is None: print('MERGE ERROR parent missing for', n, b['parent']); continue
    e = eb.new(n); e.head = Vector(b['head']); e.tail = Vector(b['tail']); e.roll = b['roll']; e.parent = eb[b['parent']]; e.use_connect = False; e.use_deform = True
bpy.ops.object.mode_set(mode='OBJECT')
meta = json.load(open(D + '/_scripts/tento_v31_props_objects.json', encoding='utf-8'))
names = [n for n in meta['objects'] if n not in bpy.data.objects]
with bpy.data.libraries.load(props, link=False) as (src, dst): dst.objects = list(names)
for o in dst.objects:
    sc.collection.objects.link(o); o.parent = rig; o.matrix_parent_inverse = rig.matrix_world.inverted()
    if not any(m.type == 'ARMATURE' for m in o.modifiers):
        md = o.modifiers.new('Armature', 'ARMATURE'); md.object = rig
    print('MERGE added', o.name, sum(len(p.vertices) - 2 for p in o.data.polygons), 'tris')
if outp: bpy.ops.wm.save_as_mainfile(filepath=outp)
print('MERGE done, bones', len(rig.data.bones))
