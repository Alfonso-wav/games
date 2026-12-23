import bpy
bpy.ops.wm.open_mainfile(filepath="./art/source/3d/characters/tiny_human_v3d_head2.blend")
for n in ("tiny_human_v3d_head2_hair", "tiny_human_v3d_hair", "tiny_human_skin"):
    m = bpy.data.materials[n]
    print(n, [a for a in dir(m) if "shadow" in a.lower() or "blend" in a.lower() or "alpha" in a.lower()])
    for a in dir(m):
        if "shadow" in a.lower(): print("  ", a, getattr(m, a))
    try: print("  cycles", [a for a in dir(m.cycles) if "shadow" in a.lower()])
    except Exception as e: print("  no cycles", e)
