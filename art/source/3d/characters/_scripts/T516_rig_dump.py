# T-516: volcado de solo lectura del rig (huesos, deform, longitud, grupos de vertices, pesos). No guarda nada.
import bpy, sys
from mathutils import Vector
print('=== BLEND', bpy.data.filepath)
for arm in [o for o in bpy.data.objects if o.type == 'ARMATURE']:
    print('--- ARMATURE obj', arm.name, 'data', arm.data.name, 'bones', len(arm.data.bones), 'scale', tuple(round(x,3) for x in arm.scale), 'loc', tuple(round(x,3) for x in arm.location))
    ad = arm.animation_data
    print('    action', ad.action.name if ad and ad.action else None, 'nla tracks', len(ad.nla_tracks) if ad else 0)
    print('    actions in file:', [a.name for a in bpy.data.actions][:40])
    for b in arm.data.bones:
        L = b.length
        d = (b.tail_local - b.head_local).normalized()
        pb = arm.pose.bones.get(b.name)
        cons = [c.type for c in pb.constraints] if pb else []
        print(f'  BONE {b.name!r} parent={b.parent.name if b.parent else None!r} len={L*arm.scale[0]:.4f} deform={b.use_deform} head={tuple(round(x,3) for x in b.head_local)} dir={tuple(round(x,2) for x in d)} conn={b.use_connect} cons={cons} inh_rot={b.use_inherit_rotation}')
    # mesh weight stats per bone
    for ob in bpy.data.objects:
        if ob.type != 'MESH':
            continue
        mods = [(m.type, getattr(m, 'object', None).name if getattr(m, 'object', None) else None) for m in ob.modifiers if m.type == 'ARMATURE']
        if not mods:
            continue
        vgs = {g.index: g.name for g in ob.vertex_groups}
        stats = {}
        for v in ob.data.vertices:
            for g in v.groups:
                if g.weight > 0.001:
                    s = stats.setdefault(vgs[g.group], [0, 0.0, 0.0])
                    s[0] += 1; s[1] += g.weight; s[2] = max(s[2], g.weight)
        print(f'  MESH {ob.name} verts={len(ob.data.vertices)} arm_mod={mods} groups={len(vgs)} parent={ob.parent.name if ob.parent else None}')
        interesting = [k for k in stats if any(t in k.lower() for t in ('whisk', 'snout', 'head', 'neck', 'lid', 'ear', 'nose', 'jaw'))]
        for k in sorted(interesting):
            n, sw, mx = stats[k]
            print(f'      vg {k}: verts={n} mean_w={sw/n:.3f} max_w={mx:.3f}')
        orphan = [n for n in vgs.values() if n not in arm.data.bones]
        if orphan:
            print('      vgroups sin hueso:', orphan[:20])
# whisker meshes anywhere
for ob in bpy.data.objects:
    if ob.type == 'MESH' and any(t in ob.name.lower() for t in ('whisk', 'snout', 'nose')):
        bb = [ob.matrix_world @ Vector(c) for c in ob.bound_box]
        print('WHISKER-ish mesh', ob.name, 'verts', len(ob.data.vertices), 'parent', ob.parent.name if ob.parent else None, 'parent_type', ob.parent_type, 'parent_bone', ob.parent_bone, 'dim', tuple(round(x,3) for x in ob.dimensions), 'vgroups', [g.name for g in ob.vertex_groups][:12])
