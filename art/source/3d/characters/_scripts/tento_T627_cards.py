# T-627: retira las tarjetas de pelo que cruzan prendas (lista de tento_T627_audit.py) y guarda el .blend.
#   blender.exe -b tento_v31_flag_throw_base.blend --python tento_T627_cards.py -- --list <cards_cross.json> [--save]
# Reentrante: si el .blend ya no tiene esas tarjetas (otro recuento), vuelve a correr la auditoria antes. No toca huesos ni acciones.
import bpy, bmesh, sys, json
A = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
lst = json.load(open(A[A.index("--list") + 1])); CPC = 6
o = bpy.data.objects["Tento_fur_cards"]; m = o.data
for p in m.polygons: assert len({v // CPC for v in p.vertices}) == 1, "poligono que mezcla cartas"
n0 = len(m.vertices) // CPC
bm = bmesh.new(); bm.from_mesh(m); bm.verts.ensure_lookup_table()
kill = [bm.verts[v] for c in set(lst) for v in range(c * CPC, c * CPC + CPC) if c * CPC + CPC <= len(bm.verts)]
bmesh.ops.delete(bm, geom=kill, context="VERTS")
bm.to_mesh(m); bm.free(); m.update()
print("T627 cartas %d -> %d (retiradas %d) | tris %d | grupos %d" % (n0, len(m.vertices) // CPC, n0 - len(m.vertices) // CPC, sum(len(p.vertices) - 2 for p in m.polygons), len(o.vertex_groups)))
if "--save" in A:
    bpy.ops.wm.save_mainfile(); print("T627 blend guardado")
