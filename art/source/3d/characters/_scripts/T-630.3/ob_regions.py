import bpy, numpy as np, bmesh
b=bpy.data.objects['TinyHuman_body']; arm=bpy.data.objects['TinyHuman_body.rig']
arm.data.pose_position='REST'; bpy.context.view_layer.update()
me=b.data
bones=set(bpy.data.objects['TinyHuman_body.rig'].data.bones.keys())
vg={g.index:g.name for g in b.vertex_groups}
best=[]
for v in me.vertices:
    bw=[(g.weight,vg[g.group]) for g in v.groups if vg[g.group] in bones]
    best.append(max(bw)[1] if bw else '')
from collections import Counter
print(Counter(best).most_common(60))
V=np.array([v.co[:]for v in me.vertices])*1000
print("rest bbox",V.min(0),V.max(0))
print("faces",len(me.polygons),"tris",sum(len(p.vertices)-2 for p in me.polygons), "quads",sum(1 for p in me.polygons if len(p.vertices)==4))
# area per group (mm2)
ar=Counter()
for p in me.polygons:
    ar[best[p.vertices[0]]]+=p.area*1e6
print({k:round(v) for k,v in ar.items() if v>30})
print("uv bbox", np.array([l.uv[:] for l in me.uv_layers[0].data]).min(0), np.array([l.uv[:] for l in me.uv_layers[0].data]).max(0))
print("vg names extra", [n for n in vg.values() if n not in bones])
