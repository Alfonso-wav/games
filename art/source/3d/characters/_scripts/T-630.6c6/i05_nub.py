# T-630.6c6 i05: posicion real del pezon del munon: rayo desde las vistas munon y munon3 por el pixel donde se ve, y vertices de alrededor (POSE, mm).
# blender -b --python i05_nub.py -- <blend>
import sys
sys.argv = sys.argv[:sys.argv.index('--') + 2]
exec(open("./art/source/3d/characters/_scripts/T-630.6c6/i01_diag.py", encoding='utf-8').read().split("cz = ob('v4_coraza'); print")[0])
pose('POSE'); bd = ob('TinyHuman_body'); T, _ = bvh_of([bd]); W = world(bd); C0 = Vector((18.5, -13.2, 48.3)); H = []
for nm, d, pts in (('munon', (.9, -.5, .1), ((.55, .33), (.56, .30), (.54, .36))), ('munon3', (.3, -1, -.2), ((.52, .36), (.51, .33), (.50, .38)))):
    d = Vector(d).normalized(); q = d.to_track_quat('Z', 'Y'); eye = C0 + d * 24
    for x, y in pts:
        r = (q @ Vector(((x - .5) * 36 / 85, (.5 - y) * 36 / 85, -1))).normalized(); h, n = ray(T, eye, r, 60)
        if h is not None: p = eye + r * h; H.append(p); print('[N]', nm, x, y, 'dist %.1f' % h, f1(p))
        else: print('[N]', nm, x, y, 'nada')
bm = bmesh.new(); bm.from_mesh(bd.data); bm.verts.ensure_lookup_table()
near = [p for p in H if (p - C0).length < 6]
if near:
    c = sum(near, Vector()) / len(near); print('[N] centro', f1(c))
    for v in sorted((v for v in bm.verts if (W[v.index] - c).length < 2.5), key=lambda v: (W[v.index] - c).length)[:40]:
        print('[N]', v.index, '%.2f %.2f %.2f' % tuple(W[v.index]), 'd %.2f' % (W[v.index] - c).length, 'ang %.0f' % math.degrees(max((e.calc_face_angle(0) for e in v.link_edges if len(e.link_faces) == 2), default=0)), 'arista media %.2f' % (sum((W[e.other_vert(v).index] - W[v.index]).length for e in v.link_edges) / len(v.link_edges)), 'BORDE' if v.is_boundary else '')
