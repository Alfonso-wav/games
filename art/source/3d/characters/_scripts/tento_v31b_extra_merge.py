# tento_v31b_extra_merge.py - T-037.A11b / Bruno. Merges the v3.1b extras (whiskers + soil clods) into a rig blend. Needs only the bones snout, LeftHand, RightHand.
#   blender -b <target_rig>.blend --python tento_v31b_extra_merge.py -- [armature_name] [extras_blend] [out_blend]
#     armature_name  default: the first armature in the file
#     extras_blend   default: art/source/3d/characters/tento_v31b_props_extra.blend (read only, appended)
#     out_blend      default: nothing is saved (the caller saves)
# Idempotent. Run it AFTER tento_v31_props_merge.py (or before: they do not depend on each other). Objects: Tento_whiskers (100 % snout), Tento_soil_clods (LeftHand/RightHand).
# T-037.A11f: also creates the bones whisker_L / whisker_R (children of snout; head = centroid of the strand roots of each side, tail along the mean strand
# direction, 15 cm) and splits the whisker weights: root 100 % snout -> tip 100 % whisker_* (smoothstep of the distance to the strand root). Idempotent
# (bones that exist are kept; vertex groups whisker_L/R present = weights untouched). Rotation of whisker_* is in armature axes (pose_deltas), not bone axes.
# Material tento_props_extra comes with the blend (3 maps in art/source/2d/textures/tento_v31b_extra_*.png).
import bpy, sys, bmesh
import numpy as np
from mathutils import Vector
D = './art/source/3d/characters'
a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
arm_name = a[0] if len(a) > 0 and a[0] else None
src_blend = a[1] if len(a) > 1 and a[1] else D + '/tento_v31b_props_extra.blend'
outp = a[2] if len(a) > 2 else None
sc = bpy.context.scene
rig = bpy.data.objects.get(arm_name) if arm_name else next((o for o in bpy.data.objects if o.type == 'ARMATURE'), None)
assert rig is not None and rig.type == 'ARMATURE', 'no armature found'
for bn in ('snout', 'LeftHand', 'RightHand'): assert rig.data.bones.get(bn), 'bone missing: ' + bn
NAMES = ['Tento_whiskers', 'Tento_soil_clods']
names = [n for n in NAMES if n not in bpy.data.objects]
with bpy.data.libraries.load(src_blend, link=False) as (src, dst): dst.objects = list(names)
for o in dst.objects:
    sc.collection.objects.link(o); o.parent = rig; o.matrix_parent_inverse = rig.matrix_world.inverted()
    if not any(m.type == 'ARMATURE' for m in o.modifiers):
        md = o.modifiers.new('Armature', 'ARMATURE'); md.object = rig
    print('EXTRA added', o.name, sum(len(p.vertices) - 2 for p in o.data.polygons), 'tris')


def ensure_whisker_bones(rig, wo, tip_t0=0.08, tip_t1=0.70, blen=0.15):
    """whisker_L / whisker_R under `snout` + weights of `wo`. L = +X (LeftHand x > 0). Returns a short text."""
    if rig.data.bones.get('whisker_L') and rig.data.bones.get('whisker_R') and wo.vertex_groups.get('whisker_L') and wo.vertex_groups.get('whisker_R'):
        return 'whisker bones+weights already there'
    MW = wo.matrix_world; Mi = rig.matrix_world.inverted()
    bm = bmesh.new(); bm.from_mesh(wo.data); bm.verts.ensure_lookup_table()
    seen = set(); strands = []
    for v in bm.verts:                                   # connected components = one strand each
        if v.index in seen: continue
        st = [v]; seen.add(v.index); c = []
        while st:
            a = st.pop(); c.append(a.index)
            for e in a.link_edges:
                o = e.other_vert(a)
                if o.index not in seen: seen.add(o.index); st.append(o)
        strands.append(c)
    P = {i: Mi @ (MW @ v.co) for i, v in zip(range(len(bm.verts)), bm.verts)}
    info = {1: [], -1: []}                               # side -> [(root, tip, idx, ref)]
    for c in strands:
        side = 1 if np.mean([P[i].x for i in c]) > 0 else -1
        root = min(c, key=lambda i: abs(P[i].x)); r = P[root]
        tip = max(c, key=lambda i: (P[i] - r).length)
        info[side].append((r, P[tip], c, (P[tip] - r).length))
    if not rig.data.bones.get('whisker_L'):
        ctx = bpy.context; prev = ctx.view_layer.objects.active
        ctx.view_layer.objects.active = rig; rig.select_set(True)
        bpy.ops.object.mode_set(mode='EDIT')
        eb = rig.data.edit_bones
        for side, nm in ((1, 'whisker_L'), (-1, 'whisker_R')):
            roots = [t[0] for t in info[side]]; h = sum(roots, Vector()) / len(roots)
            d = sum([(t[1] - t[0]) for t in info[side]], Vector()); d.normalize()
            b = eb.new(nm); b.head = h; b.tail = h + d * blen; b.parent = eb['snout']; b.use_connect = False; b.use_deform = True
            b.align_roll(Vector((0, 0, 1)))
        bpy.ops.object.mode_set(mode='OBJECT')
        if prev: ctx.view_layer.objects.active = prev
    vs = wo.vertex_groups.get('snout') or wo.vertex_groups.new(name='snout')
    vl = wo.vertex_groups.get('whisker_L') or wo.vertex_groups.new(name='whisker_L')
    vr = wo.vertex_groups.get('whisker_R') or wo.vertex_groups.new(name='whisker_R')
    for side, vg in ((1, vl), (-1, vr)):
        for r, tip, c, ln in info[side]:
            for i in c:
                t = min(1.0, max(0.0, ((P[i] - r).length / ln - tip_t0) / (tip_t1 - tip_t0))); w = t * t * (3 - 2 * t)
                vs.add([i], 1.0 - w, 'REPLACE'); vg.add([i], w, 'REPLACE')
    bm.free()
    return 'whisker_L/R created: %d + %d strands' % (len(info[1]), len(info[-1]))


wo = bpy.data.objects.get('Tento_whiskers')
if wo is not None: print('EXTRA', ensure_whisker_bones(rig, wo))
if outp: bpy.ops.wm.save_as_mainfile(filepath=outp)
print('EXTRA merge done')
