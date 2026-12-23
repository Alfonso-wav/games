# T-630.6c16 paso 1: retira las muñecas de la barrena (IK), recoge y ciñe el puño de las mangas, borra la piel de manos y antebrazos.
# blender -b --python s16_arms.py -- <entrada> <salida>
#   DL / DR = desplazamiento de la muñeca en ejes locales de la barrena (mm); SWL / SWR = giro del codo (grados); RET = recogida del puño; CIN = escala radial
#   SCAN=1: no guarda, barre SWR y DR y cuenta cruces de la manga derecha con c14_straps
import bpy, sys, os, itertools, numpy as np
a = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.open_mainfile(filepath=a[0]); bpy.context.scene.frame_set(1)
sys.path.insert(0, "./art/source/3d/characters/_scripts/T-630.6c12")
from p12lib import *
from mathutils.bvhtree import BVHTree
E = lambda k, d: [float(x) for x in os.environ.get(k, d).split(',')]
DL, DR, SWL, SWR = E('DL', '2,1.2,-0.4'), E('DR', '-6,0,-2'), E('SWL', '0')[0], E('SWR', '0')[0]
RET, CIN = E('RET', '2.6,2.6'), E('CIN', '.80,.80')
root = bpy.data.objects['carburo_hand_drill']; R3 = root.matrix_world.to_3x3(); body = bpy.data.objects['TinyHuman_body']
SL = [bpy.data.objects[n] for n in ('v4_mangas', 'v4_ataduras_mangas')]
# ---- puños: la manga se recoge hacia el codo y se ciñe a la muñeca (malla en reposo) ----
OFFm = rig.matrix_world.translation
for k, s in enumerate('lr'):
    w = rig.matrix_world @ rig.data.bones['hand_' + s].head_local; e = rig.matrix_world @ rig.data.bones['lowerarm_' + s].head_local; ax = (w - e).normalized()
    ring = []
    for o in SL:
        g = {x.index: x.name for x in o.vertex_groups}
        for v in o.data.vertices:
            m = {g[q.group]: q.weight for q in v.groups}; p = o.matrix_world @ v.co; t = (p - w).dot(ax) * 1000
            if m.get('lowerarm_' + s, 0) + m.get('hand_' + s, 0) > .6 and t > -4: ring.append(p)
    c0 = sum(ring, Vector()) / len(ring); c0 = c0 - ax * (c0 - w).dot(ax); print('[A] eje del puño', s, 'desvio respecto al hueso', [round(x * 1000, 2) for x in (c0 - w)], 'n', len(ring))
    for o in SL:
        gi = {x.name: x.index for x in o.vertex_groups}; Mi = o.matrix_world.inverted()
        for v in o.data.vertices:
            m = {q.group: q.weight for q in v.groups}; wl = m.get(gi['lowerarm_' + s], 0); wh = m.get(gi['hand_' + s], 0)
            if wl + wh < .02: continue
            if wh: o.vertex_groups['lowerarm_' + s].add([v.index], wl + wh, 'REPLACE'); o.vertex_groups['hand_' + s].remove([v.index])
            p = o.matrix_world @ v.co; t = (p - w).dot(ax) * 1000; u = min(max((t + 12) / 8, 0), 1); u = u * u * (3 - 2 * u) * min(1, wl + wh)
            r = (p - c0) - ax * (p - c0).dot(ax); p = p - r * (1 - CIN[k]) * u - ax * RET[k] * u * .001; v.co = Mi @ p
# ---- piel dentro de guante y manga ----
vg = {g.index: g.name for g in body.vertex_groups}; KILL = ('hand_', 'lowerarm_', 'index_', 'middle_', 'ring_', 'pinky_', 'thumb_') + (('upperarm_',) if os.environ.get('KILLUP', '1') == '1' else ())
bones = {b.name for b in rig.data.bones}; dead = set()
for v in body.data.vertices:
    d = sum(q.weight for q in v.groups if vg[q.group] in bones and vg[q.group].startswith(KILL));
    if d > .8: dead.add(v.index)
bm = bmesh.new(); bm.from_mesh(body.data); bm.verts.ensure_lookup_table(); n0 = len(bm.faces)
F = [f for f in bm.faces if all(v.index in dead for v in f.verts)]; bmesh.ops.delete(bm, geom=F, context='FACES'); bm.to_mesh(body.data); print('[A] caras de piel borradas', len(F), 'de', n0); bm.free()
# ---- brazos ----
S = Skel(); B0 = {k: v.copy() for k, v in S.B.items()}
def arm(s, D, sw):
    c = {}; hR = S.pose('hand_' + s, c).to_3x3(); sh = S.pose('upperarm_' + s, c).translation.copy(); el = S.pose('lowerarm_' + s, c).translation.copy(); wr = S.pose('hand_' + s, c).translation.copy()
    T = wr + R3 @ Vector(D); u = (T - sh).normalized(); h = (el - sh) - u * (el - sh).dot(u)
    keep = {k: v.copy() for k, v in S.B.items()}; E_, ok = two_bone(S, 'upperarm_' + s, 'lowerarm_' + s, T, h, sw); S.B = keep
    # giro minimo desde la pose de c15: conserva la torsion del brazo y con ella el sitio del puño
    S.turn('upperarm_' + s, (el - sh).rotation_difference(E_ - sh).to_matrix()); e2 = S.head('lowerarm_' + s); w2 = S.head('hand_' + s); S.turn('lowerarm_' + s, (w2 - e2).rotation_difference(T - e2).to_matrix())
    S.set_rot('hand_' + s, hR); return el, E_, ok
def tree(o):
    dg = bpy.context.evaluated_depsgraph_get(); oe = o.evaluated_get(dg); me = oe.to_mesh(); V = [oe.matrix_world @ v.co for v in me.vertices]; me.calc_loop_triangles(); T = [tuple(t.vertices) for t in me.loop_triangles]; oe.to_mesh_clear(); return BVHTree.FromPolygons(V, T), V, T
def pairs(names):
    st = tree(bpy.data.objects['c14_straps'])[0]; dr = [tree(o)[0] for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith('carburo_') and not o.hide_render]; res = []
    for o in SL + [body]:
        t = tree(o); q = t[0].overlap(st); L = sum(1 for i, _ in q if t[1][t[2][i][0]].x > 0); dd = [i for d in dr for i, _ in t[0].overlap(d)]; dl = sum(1 for i in dd if t[1][t[2][i][0]].x > 0)
        res.append((o.name[:12], 'correas izq', L, 'der', len(q) - L, 'barrena izq', dl, 'der', len(dd) - dl))
    return res
if os.environ.get('SCAN'):
    DRS = [[float(x) for x in q.split(',')] for q in os.environ.get('DRS', '-5,0.3,-0.8;-5,-1.5,-0.8;-6,0,-2').split(';')]; SW = E('SWS', '-40,-20,0,20,40')
    for s, base in (('r', DRS), ('l', [DL] if os.environ.get('SCAN') == '2' else [])):
        for D in base:
            for sw in SW:
                S.B = {k: v.copy() for k, v in B0.items()}; el, en, ok = arm(s, D, sw); apply_pose(S); r = pairs(None); print('[S]', s, D, sw, 'codo', [round(x, 1) for x in en + OFF], 'dcodo %.1f' % (en - el).length, ok, r)
    sys.exit()
for s, D, sw in (('l', DL, SWL), ('r', DR, SWR)):
    el, en, ok = arm(s, D, sw); print('[A]', s, 'codo', [round(x, 2) for x in el + OFF], '->', [round(x, 2) for x in en + OFF], 'movido %.2f' % (en - el).length, 'alcanza', ok)
old = rig.animation_data.action if rig.animation_data else None; nm = old.name if old else 'use_pose'
apply_pose(S, 'c16_tmp'); new = rig.animation_data.action
if old: bpy.data.actions.remove(old)
new.name = nm
print('[A]', *pairs(None), sep='\n    ')
o = bpy.data.objects.get('c15_correa_asa')
if o: m = o.data; bpy.data.objects.remove(o, do_unlink=True); bpy.data.meshes.remove(m)
bpy.ops.wm.save_as_mainfile(filepath=a[1]); print('[A] objetos', len(bpy.data.objects))
