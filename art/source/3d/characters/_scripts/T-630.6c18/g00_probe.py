# T-630.6c18 g00: sondeo de guantes y huesos de mano. Solo lectura.
import sys, bpy
sys.path.insert(0, "./art/source/3d/characters/_scripts/T-630.6c18")
from g18lib import *
a = sys.argv[sys.argv.index('--') + 1:]; bpy.ops.wm.open_mainfile(filepath=a[0])
rig = bpy.data.objects['TinyHuman_body.rig']; gl = bpy.data.objects['c17_guantes']; body = bpy.data.objects['TinyHuman_body']
print('[W] glove mw scale', tuple(round(x, 4) for x in gl.matrix_world.to_scale()), 'trans', tuple(round(x, 4) for x in gl.matrix_world.translation), 'rig mw', tuple(round(x, 4) for x in rig.matrix_world.translation), 'pose', rig.data.pose_position)
print('[B]', [(b.name, [round(x * 1000, 1) for x in b.head_local], round(b.length * 1000, 2)) for b in rig.data.bones if any(k in b.name for k in FING + ('hand',))][:40])
print('[G] grupos', sorted({g.name for g in gl.vertex_groups}))
measure(gl, rig, 'v5')
import bmesh
bm = bmesh.new(); bm.from_mesh(gl.data); print('[G] caras por material', [sum(1 for f in bm.faces if f.material_index == i) for i in range(2)])
for o in bpy.data.objects:
    if o.name in ('v4_hombrera', 'c7_gasogeno', 'c7_gasogeno_tapa', 'carburo_drill_crown', 'carburo_drill_fiador', 'carburo_hand_drill'): print('[N]', o.name, 'smooth faces', sum(1 for p in o.data.polygons if p.use_smooth), '/', len(o.data.polygons), 'autosmooth attrs', [k for k in o.data.attributes.keys() if 'sharp' in k], 'mods', [m.type for m in o.modifiers], 'mw', tuple(round(x, 4) for x in o.matrix_world.translation))
bd = bpy.data.objects['TinyHuman_body']; print('[BODY] tela faces', sum(1 for p in bd.data.polygons if p.material_index == 1), 'of', len(bd.data.polygons))
