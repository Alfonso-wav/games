# T-630.6c14 p04: poda sobre triangulos reales (la anterior agujereaba el deposito), larguero derecho fuera de la espiral y portabrocas arriba. Un solo uso.
F = "./art/source/3d/characters/_scripts/T-630.6c14/b14_pack.py"
s = open(F, encoding="utf-8").read()
def R(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:70]); s = s.replace(a, b)
R("        for p in me.polygons:\n            if mode == 'REST' and p.index not in hid[o.name]: continue\n", """        me.calc_loop_triangles(); LT_ = {}
        for t in me.loop_triangles: LT_.setdefault(t.polygon_index, []).append(tuple(t.vertices))
        def vis(vs):
            c = sum(vs, Vector()) / 3; nn = (vs[1] - vs[0]).cross(vs[2] - vs[0])
            if nn.length < 1e-9: return False
            nn.normalize(); q_ = [c] + [c.lerp(v, .85) for v in vs] + [c.lerp((v + w) / 2, .85) for v, w in zip(vs, vs[1:] + vs[:1])]
            return any(d.dot(nn) * sg > .03 and BU.ray_cast(q + nn * sg * .004, d, 200)[0] is None for q in q_ for sg in (1, -1) for d in DI)
        for p in me.polygons:
            if mode == 'REST' and p.index not in hid[o.name]: continue
            if not any(vis([P[i] for i in t]) for t in LT_[p.index]): hs.add(p.index)
        hid[o.name] = hs; oe.to_mesh_clear(); continue
        for p in me.polygons:
""")
R("E('UXR', -13.4)", "E('UXR', -14.3)")
R("# ---------- 5) hombreras", """# ---------- 4b) portabrocas: tubo de cuero con tapas de laton sobre el travesano alto; llena el fondo entre bastidor y broca ----------
bm = bmesh.new(); n = 10; CR = E('CR', 2.55); cx0, cx1 = E('CX0', -6.4), E('CX1', 8.2); cy_, cz_ = yb[1] + .55 + CR, E('CZ', 78.75); LC = []
PROF = [(cx0, .8), (cx0 + .35, 1.05), (cx0 + 2.0, 1.05), (cx0 + 2.0, .96), (cx1 - 2.0, .96), (cx1 - 2.0, 1.05), (cx1 - .35, 1.05), (cx1, .8)]
for x, k_ in PROF: LC.append([bm.verts.new((x, cy_ + math.cos(2 * math.pi * k / n) * CR * k_, cz_ + math.sin(2 * math.pi * k / n) * CR * k_)) for k in range(n)])
for r in range(len(LC) - 1):
    for k in range(n): bm.faces.new((LC[r][k], LC[r][(k + 1) % n], LC[r + 1][(k + 1) % n], LC[r + 1][k])).material_index = 0 if r == 3 else 1
for r in (0, -1): bm.faces.new(LC[r]).material_index = 1
for x in (cx0 + 3.2, cx1 - 3.2):
    nb = len(bm.faces); box(bm, (x - .6, x + .6), (yb[1] + .04, cy_ - CR * .6), (ZT - .5, ZT + .5), ('+y',)); bm.faces.ensure_lookup_table()
    for f in bm.faces[nb:]: f.material_index = 1
bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); qv = addobj('c14_quiver', bm, MT('c2_cuero'), GW); qv.data.materials.append(MT('c2_laton'))
# ---------- 5) hombreras""")
R("NEW = [pad, fr, cp, ro, st]", "NEW = [pad, fr, cp, ro, st, qv]")
R("print('[D] barrena-abr", "print('[D] portabrocas-bastidor %.3f' % dmin(qv, [fr])); print('[D] barrena-abr")
open(F, "w", encoding="utf-8", newline="\n").write(s); print("ok")
