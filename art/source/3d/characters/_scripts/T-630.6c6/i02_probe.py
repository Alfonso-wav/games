# T-630.6c6 i02: arcos de sisa y anillos altos de manga (REST y POSE), que malla hay en unos pixeles, vertices del talon de la mano izquierda, sin peso.
# blender -b --python i02_probe.py -- <blend>
import sys
sys.argv = sys.argv[:sys.argv.index('--') + 2]
exec(open("./art/source/3d/characters/_scripts/T-630.6c6/i01_diag.py", encoding='utf-8').read().split("cz = ob('v4_coraza'); print")[0])
cz = ob('v4_coraza'); sl = ob('v4_mangas'); PC, PS = {}, {}
for pz in ('REST', 'POSE'): pose(pz); PC[pz] = world(cz); PS[pz] = world(sl)
print('[M] mods', {n: [(m.type, round(getattr(m, 'thickness', 0) / MM, 2), getattr(m, 'offset', 0)) for m in ob(n).modifiers] for n in [o.name for o in bpy.data.objects if o.name.startswith(('v4', 'v5'))]})
print('[M] mallas', [(o.name, len(o.data.vertices)) for o in bpy.data.objects if o.type == 'MESH' and not o.hide_render])
L = max(loops(cz), key=len)
print('[A] borde alto coraza: idx REST | POSE'); print(' '.join('%d%s|%s' % (i, f1(PC['REST'][i]), f1(PC['POSE'][i])) for i in L))
for a, n in ((0, 'l'), (1, 'r')):
    b = rig.pose.bones['upperarm_' + n].bone; print('[H] rest upperarm', n, f1(b.head_local / MM), f1(b.tail_local / MM))
    for i in (0, 2, 3, 4, 5, 6): print('[S]', n, i, ' '.join('%s' % f1(PS['REST'][a * 396 + i * 18 + k]) for k in range(18)))
    print('[S] POSE', n, 5, ' '.join('%s' % f1(PS['POSE'][a * 396 + 5 * 18 + k]) for k in range(18)))
pose('POSE'); dg = bpy.context.evaluated_depsgraph_get(); sc = bpy.context.scene
vis = [o for o in bpy.data.objects if o.type == 'MESH' and not o.hide_render and not o.name.startswith('stage')]
HID = [o for o in bpy.data.objects if o.type == 'MESH' and o not in vis]
for o in HID: o.hide_viewport = True
bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
def bone(n, t): b = rig.pose.bones[n]; return rig.matrix_world @ b.head.lerp(b.tail, t)
def probe(tgt, d, dist, px, py, tag):   # px,py en 0..1 desde arriba a la izquierda, panel cuadrado, 85 mm
    d = Vector(d).normalized(); q = d.to_track_quat('Z', 'Y'); h = 18 / 85; r = (q @ Vector(((px * 2 - 1) * h, (1 - py * 2) * h, -1))).normalized(); out = []; o0 = tgt + d * dist
    for _ in range(4):
        ok, p, n, fi, ob_, m = sc.ray_cast(dg, o0, r)
        if not ok: break
        out.append((ob_.name, f1(p / MM), fi)); o0 = p + r * 2e-5
    print('[P]', tag, out)
P0 = world(ob('v4_parche')); gc = Vector([(min(p[i] for p in P0) + max(p[i] for p in P0)) / 2 * MM for i in range(3)])
for x, y in ((.79, .45), (.69, .25), (.79, .30), (.3, .20), (.5, .43), (.6, .75)): probe(gc, (-1, -.65, .05), .045, x, y, 'grapas %.2f %.2f' % (x, y))
for x, y in ((.70, .56), (.72, .53)): probe(Vector((.010, 0, .053)), (1, -.45, .25), .055, x, y, 'cad_l %.2f %.2f' % (x, y))
for x, y in ((.53, .62), (.62, .72)): probe(Vector((.008, .003, .053)), (.7, 1, .25), .055, x, y, 'cad_l_b %.2f %.2f' % (x, y))
hc = bone('hand_l', 1.0)
for x, y in ((.55, .63), (.53, .58), (.50, .50)): probe(hc, (.75, -.7, .2), .045, x, y, 'mano %.2f %.2f' % (x, y))
bd = ob('TinyHuman_body'); W = world(bd); wr = bone('hand_l', 0) / MM; ax = (bone('hand_l', 1.0) / MM - wr).normalized(); bm = bmesh.new(); bm.from_mesh(bd.data); bm.verts.ensure_lookup_table()
print('[B] cuerpo mods', [(m.type, m.name) for m in bd.modifiers], 'muneca', f1(wr), 'eje', f1(ax * 10), 'keys', bool(bd.data.shape_keys))
if len(W) == len(bm.verts):
    for v in bm.verts:
        p = W[v.index]
        if (p - wr).length < 5 and -1.5 < (p - wr).dot(ax) < 3.5:
            ed = [e.calc_face_angle(0) for e in v.link_edges]; av = sum((W[e.other_vert(v).index] for e in v.link_edges), Vector()) / len(v.link_edges)
            print('[B]', v.index, f1(p), 't %.1f' % (p - wr).dot(ax), 'lap %.2f' % (p - av).length, 'ang %.0f' % math.degrees(max(ed)), 'borde' if v.is_boundary else '', [e.other_vert(v).index for e in v.link_edges])
for o in vis:
    if not o.vertex_groups: continue
    n = sum(1 for v in o.data.vertices if sum(g.weight for g in v.groups) < .01)
    if n: print('[W] sin peso', o.name, n, o.parent_type, o.parent_bone)
