"""T-627: escalas, bbox y pesos de mallas de prenda (solo lectura)."""
import bpy
from mathutils import Vector
arm = bpy.data.objects["Tento_rig"]
print("RIG scale", tuple(arm.scale), "loc", tuple(arm.location), "pose_pos", arm.data.pose_position)
for n in ("Tento_game","Tento_harness","Tento_tag","Tento_splint","Tento_quiver","Tento_mast","Tento_lids","Tento_fur_cards","Tento_flags","Tento_stick","Tento_soil_clods","Tento_toes"):
    o = bpy.data.objects[n]
    ws = [o.matrix_world @ Vector(c) for c in o.bound_box]
    mn = [min(w[i] for w in ws) for i in range(3)]; mx = [max(w[i] for w in ws) for i in range(3)]
    print("BB", n, "scale", tuple(round(x,3) for x in o.scale), "min", [round(x,3) for x in mn], "max", [round(x,3) for x in mx], "vg", [g.name for g in o.vertex_groups][:12])
    m = o.data
    import bmesh
    bm = bmesh.new(); bm.from_mesh(m)
    print("   boundary edges", sum(1 for e in bm.edges if e.is_boundary), "nonman", sum(1 for e in bm.edges if not e.is_manifold), "mat", [s.material.name for s in o.material_slots])
    bm.free()
