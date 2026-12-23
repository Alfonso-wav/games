# a01: islas de la barrena y acciones (solo lectura)
import bpy, bmesh, sys, math
bpy.ops.wm.open_mainfile(filepath="./art/source/3d/characters/carburo_hand_drill.blend")
for o in bpy.data.objects:
    ad = o.animation_data
    print('[E]', o.name, o.type, 'loc', [round(v * 1000, 2) for v in o.location], 'rot', [round(math.degrees(v), 1) for v in o.rotation_euler], 'scale', [round(v, 3) for v in o.scale], 'act', ad.action.name if ad and ad.action else None, 'mats', [m.name for m in o.data.materials] if o.type == 'MESH' else '')
for ac in bpy.data.actions:
    print('[A]', ac.name, ac.frame_range[:])
    try: fcs = list(ac.fcurves)
    except Exception:
        fcs = [f for l in ac.layers for s in l.strips for cb in s.channelbags for f in cb.fcurves]
    for f in fcs: print('   ', f.data_path, f.array_index, [round(k.co[1], 4) for k in f.keyframe_points][:6])
o = bpy.data.objects['carburo_hand_drill']
bm = bmesh.new(); bm.from_mesh(o.data); seen = set(); k = 0
for v in bm.verts:
    if v.index in seen: continue
    stack = [v]; comp = []
    while stack:
        x = stack.pop()
        if x.index in seen: continue
        seen.add(x.index); comp.append(x)
        for e in x.link_edges: stack.append(e.other_vert(x))
    mn = [min(c.co[i] * 1000 for c in comp) for i in range(3)]; mx = [max(c.co[i] * 1000 for c in comp) for i in range(3)]
    print('[I] %d verts %4d x %.1f..%.1f y %.1f..%.1f z %.1f..%.1f' % (k, len(comp), mn[0], mx[0], mn[1], mx[1], mn[2], mx[2])); k += 1
