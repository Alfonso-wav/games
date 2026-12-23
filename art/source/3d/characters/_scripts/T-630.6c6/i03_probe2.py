# T-630.6c6 i03: que malla hay en los restos de la esclavina derecha y que vertices forman el pico del talon de la mano izquierda (POSE).
# blender -b --python i03_probe2.py -- <blend>
import sys
sys.argv = sys.argv[:sys.argv.index('--') + 2]
exec(open("./art/source/3d/characters/_scripts/T-630.6c6/i02_probe.py", encoding='utf-8').read().split("P0 = world(ob('v4_parche'))")[0].split("cz = ob('v4_coraza'); sl")[0])
_t = open("./art/source/3d/characters/_scripts/T-630.6c6/i02_probe.py", encoding='utf-8').read(); exec(_t[_t.index("pose('POSE'); dg ="):_t.index("P0 = world(ob('v4_parche'))")])
sh = bone('upperarm_r', .2)
for x, y in ((.65, .10), (.68, .07), (.60, .06), (.55, .09)): probe(sh, (-.35, -1, 0), .055, x, y, 'ax_r_f %.2f %.2f' % (x, y))
for x, y in ((.26, .08), (.30, .10), (.22, .06)): probe(sh, (-.35, 1, 0), .055, x, y, 'ax_r_b %.2f %.2f' % (x, y))
hc = bone('hand_l', 1.0)
for x, y in ((.55, .62), (.57, .63), (.53, .60)): probe(hc, (.75, -.7, .2), .045, x, y, 'mano_l %.2f %.2f' % (x, y))
for x, y in ((.355, .56), (.34, .55), (.37, .54)): probe(hc, (1, .3, 0), .045, x, y, 'mano_l4 %.2f %.2f' % (x, y))
bd = ob('TinyHuman_body'); W = world(bd); bm = bmesh.new(); bm.from_mesh(bd.data); bm.verts.ensure_lookup_table(); c = Vector((18.0, -11.7, 48.8)); out = []
for v in bm.verts:
    p = W[v.index]
    if (p - c).length < 3.5:
        ed = [e.calc_face_angle(0) for e in v.link_edges if len(e.link_faces) == 2]; out.append((max(ed, default=0), v))
for a_, v in sorted(out, key=lambda t: -t[0])[:26]: print('[V]', v.index, f1(W[v.index]), 'd %.1f' % (W[v.index] - c).length, 'ang %.0f' % math.degrees(a_), 'BORDE' if v.is_boundary else '', [e.other_vert(v).index for e in v.link_edges])
print('[V] total', len(out), 'borde', sum(v.is_boundary for _, v in out))
# separacion de vertices coincidentes sin soldar cerca del talon
idx = [v.index for _, v in out]; print('[V] pares coincidentes', [(i, j) for n, i in enumerate(idx) for j in idx[n + 1:] if (W[i] - W[j]).length < .02])
