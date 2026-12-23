import bpy, sys
def info():
    return (sorted(o.name for o in bpy.data.objects), sorted(m.name for m in bpy.data.materials if m.users), sorted(b.name for o in bpy.data.objects if o.type == "ARMATURE" for b in o.data.bones))
bpy.ops.wm.open_mainfile(filepath="./art/source/3d/characters/tiny_human_v3d_head2.blend"); a = info()
bpy.ops.wm.open_mainfile(filepath="./art/source/3d/characters/tiny_human_v3d_head3.blend"); b = info()
for i, n in enumerate(("objetos", "materiales", "huesos")):
    print("[N]", n, "head2", len(a[i]), "head3", len(b[i]), "IGUALES" if a[i] == b[i] else ("solo head2: %s  solo head3: %s" % (sorted(set(a[i]) - set(b[i])), sorted(set(b[i]) - set(a[i])))))
for o in bpy.data.objects:
    if o.name in ("hair_cards", "brow_strands", "beard_strands"):
        print("[N]", o.name, "tris", sum(len(p.vertices) - 2 for p in o.data.polygons))
