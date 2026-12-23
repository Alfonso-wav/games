# T-630.6c8 a01: partes sueltas de la barrena del blockout (SOLO LECTURA)
import bpy, bmesh, sys
bpy.ops.wm.open_mainfile(filepath="./art/source/3d/characters/tiny_human_v4_blockout_A.blend")
o = bpy.data.objects['v4A_barrena_uso']
print('mats', [m.name for m in o.data.materials], 'modifiers', [m.type for m in o.modifiers])
bm = bmesh.new(); bm.from_mesh(o.data)
seen = set(); k = 0
for v in bm.verts:
    if v.index in seen: continue
    stack = [v]; comp = []
    while stack:
        x = stack.pop()
        if x.index in seen: continue
        seen.add(x.index); comp.append(x)
        for e in x.link_edges: stack.append(e.other_vert(x))
    mn = [min(c.co[i] for c in comp) * 1000 for i in range(3)]; mx = [max(c.co[i] for c in comp) * 1000 for i in range(3)]
    if len(comp) > 8 and k < 40:
        print('parte', k, 'verts', len(comp), 'min', [round(x, 1) for x in mn], 'max', [round(x, 1) for x in mx]); k += 1
print('total partes', k)
