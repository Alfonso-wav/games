# T-630.6c2 d01: sondeo de solo lectura (ojos, cuerpo, materiales, UV, pose)
import sys, os, json, math
import bpy, bmesh
from mathutils import Vector
bpy.ops.wm.open_mainfile(filepath="./art/source/3d/characters/tiny_human_v4_common.blend")
ob = lambda n: bpy.data.objects[n]
for n in ('eye_L', 'eye_L_lid', 'TinyHuman_body', 'v4_coraza', 'v4_mangas', 'outfit_trousers', 'v4_rodete', 'outfit_boots', 'v4_grapas', 'v4_parche', 'outfit_soles'):
    o = ob(n); me = o.data
    cnt = {}
    for p in me.polygons: cnt[p.material_index] = cnt.get(p.material_index, 0) + 1
    print("[P]", n, "uv", [u.name for u in me.uv_layers], "slots", [(i, s.material.name if s.material else None, cnt.get(i, 0)) for i, s in enumerate(o.material_slots)], "polys", len(me.polygons), "tris-vs-quads", sum(1 for p in me.polygons if len(p.vertices) == 3), sum(1 for p in me.polygons if len(p.vertices) == 4), "attrs", [a.name for a in me.attributes][:8])
    for m in o.modifiers:
        if m.type == 'SOLIDIFY': print("   solidify", m.thickness, m.offset, m.use_rim, m.use_even_offset)
        if m.type == 'ARMATURE': print("   armature", m.object.name if m.object else None)
print("[P] pose file", os.path.exists("C:/tmp/c1/pose_uso.json"))
rig = ob('TinyHuman_body.rig')
print("[P] actions", [a.name for a in bpy.data.actions], "pose_position", rig.data.pose_position)
print("[P] materials", [(m.name, tuple(round(x, 3) for x in m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value[:3]), round(m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value, 2)) for m in bpy.data.materials if m.use_nodes and 'Principled BSDF' in m.node_tree.nodes][:60])
# cobertura del cuerpo por region
body = ob('TinyHuman_body'); me = body.data
reg = {}
for p in me.polygons:
    gs = {}
    for vi in p.vertices:
        for g in me.vertices[vi].groups:
            nm = body.vertex_groups[g.group].name; gs[nm] = gs.get(nm, 0) + g.weight
    top = max(gs, key=gs.get) if gs else ''
    k = ('head' if ('head' in top or 'neck' in top or 'jaw' in top or 'eye' in top) else 'hand' if ('hand' in top or 'thumb' in top or 'index' in top or 'middle' in top or 'ring' in top or 'pinky' in top) else 'foot' if ('foot' in top or 'ball' in top or 'toe' in top) else 'leg' if ('thigh' in top or 'calf' in top) else 'arm' if ('arm' in top or 'clav' in top) else 'torso')
    reg[k] = reg.get(k, 0) + (len(p.vertices) - 2)
print("[P] body tris por region (aprox)", reg)
