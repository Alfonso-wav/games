# T-630.5b: inspeccion de v3b (objetos, materiales, imagenes, UV, medidas de nariz/oreja)
import bpy, numpy as np
bpy.ops.wm.open_mainfile(filepath="./art/source/3d/characters/tiny_human_v3b.blend")
M=0.001
for o in bpy.data.objects:
    if o.type=='MESH':
        me=o.data; print("OBJ",o.name,len(me.vertices),sum(len(p.vertices)-2 for p in me.polygons),[m.name if m else None for m in me.materials],[u.name for u in me.uv_layers],[g.name for g in o.vertex_groups][:6], o.parent.name if o.parent else None)
for m in bpy.data.materials:
    if m.node_tree:
        print("MAT",m.name,[ (n.type, n.image.name if n.type=='TEX_IMAGE' and n.image else '') for n in m.node_tree.nodes if n.type in('TEX_IMAGE','VERTEX_COLOR','BSDF_PRINCIPLED')])
for i in bpy.data.images: print("IMG",i.name,i.size[:],i.colorspace_settings.name,i.filepath, i.packed_file is not None)
body=bpy.data.objects['TinyHuman_body']
print("vgroups body",[g.name for g in body.vertex_groups])
print("color attrs",[c.name for c in body.data.color_attributes])
print("bbox body", [round(c/M,2) for c in body.dimensions])
