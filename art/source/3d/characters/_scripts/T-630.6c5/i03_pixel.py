# T-630.6c5 i03: que malla se ve en un pixel de una vista de j10 (atraviesa y lista los 4 primeros impactos).
# blender -b --python i03_pixel.py -- <blend>
import sys
sys.path.insert(0, "./art/source/3d/characters/_scripts/T-630.6c1")
from rlib import *
a = sys.argv[sys.argv.index('--') + 1:]; bpy.ops.wm.open_mainfile(filepath=a[0]); rig = bpy.data.objects['TinyHuman_body.rig']; rig.data.pose_position = 'POSE'; bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get(); sc = bpy.context.scene; b = rig.pose.bones['upperarm_r']; h = rig.matrix_world @ b.head
VS = {'zoom_r2': (h + Vector((.0015, -.005, .0045)), (-1, -.55, .5), .02, [(165, 220), (150, 260), (195, 175), (215, 140), (180, 110)]), 'zoom_r': (h + Vector((.0015, -.005, .0055)), (-.75, -1, .2), .017, [(205, 265), (225, 240), (165, 320), (275, 180)])}
for n, (tg, d, dist, px) in VS.items():
    d = Vector(d).normalized(); q = (-d).to_track_quat('-Z', 'Y'); cam = tg + d * dist; r_, u_ = q @ Vector((1, 0, 0)), q @ Vector((0, 1, 0)); hw = 18 / 85
    for x, y in px:
        v = (-d + r_ * hw * (x / 240 - 1) + u_ * hw * (1 - y / 240)).normalized(); o = cam.copy(); out = []
        for _ in range(4):
            ok, loc, nn, idx, ob, _m = sc.ray_cast(dg, o, v)
            if not ok: out.append('NADA'); break
            me = ob.evaluated_get(dg).data; mt = me.materials[me.polygons[idx].material_index].name if me.materials else '-'
            out.append((ob.name, mt, 'cara' if nn.dot(v) < 0 else 'REVES', round((loc - cam).length / MM, 1), tuple(round(c, 1) for c in rig.matrix_world.inverted() @ loc / MM))); o = loc + v * 2e-5
        print("[Q]", n, (x, y), *out, sep='\n     ')
body = bpy.data.objects['TinyHuman_body']; rig.data.pose_position = 'REST'; bpy.context.view_layer.update()
bm = bmesh.new(); bm.from_mesh(body.data); E = [e for e in bm.edges if e.is_boundary and 65 < e.verts[0].co.z / MM < 90]; print("[Q] borde abierto del cuerpo en hombros", len(E), [tuple(round(c, 1) for c in e.verts[0].co / MM) for e in E[:12]])
print("[Q] paraguas", [(n.type, [round(c, 3) for c in n.inputs['Base Color'].default_value]) for n in bpy.data.materials['v4_tela_paraguas'].node_tree.nodes if n.type == 'BSDF_PRINCIPLED'])
