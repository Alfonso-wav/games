# T-630.6c14 p01: aplica a b14_pack.py las correcciones tras la primera construccion. Un solo uso.
F = "./art/source/3d/characters/_scripts/T-630.6c14/b14_pack.py"
s = open(F, encoding="utf-8").read()
def R(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:70]); s = s.replace(a, b)
# deposito +DT en y (pose) y tubo con mezcla
R("CL = [o for o in ms if not", """def shift(o, f):
    P = evm(o)[0]; W = [wof(o, i) for i in range(len(o.data.vertices))]; assert len(P) == len(W), o.name
    for w in W:
        q = sum(w.values())
        for k in w: w[k] /= q
    for i, v in enumerate(o.data.vertices): v.co = (P[i] + f(P[i])) * MM
    unskin(o, W)
sm = lambda t: (lambda u: u * u * (3 - 2 * u))(min(1, max(0, t)))
DT = E('DT', 1.2)
for o in TK: shift(o, lambda p: Vector((0, DT, 0)))
shift(TUB, lambda p: Vector((0, DT * (1 - sm((p.z - 82) / 14)), 0))); bpy.context.view_layer.update()
CL = [o for o in ms if not""")
R("E('NX', 11)", "E('NX', 9)"); R("E('NZ', 9)", "E('NZ', 8)")
# abrazaderas: patas en ejes de la barrena, entre los alambres del guardamonte
R("cl_hi = W_(0, -22.95, 0); cl_lo = W_(0, -2.75, 0); ZM = cl_hi.z;", """YH, YL = E('YH', -23.1), E('YL', -3.05)
def zend(y, wy): return min((k * -.01 for k in range(200, 1400)), key=lambda z: abs(W_(0, y, z).y - wy))
ZH, ZLc = zend(YH, FY[1] - .12 + .07), zend(YL, FY[1] - .12 + .07); cl_hi = W_(0, YH, ZH); cl_lo = W_(0, YL, ZLc); ZM = cl_hi.z; ZB = cl_lo.z + E('ZBO', 0);""")
R("(ZB - .6, ZB + .6)", "(ZB - .5, ZB + .5)")
R("box(bm, (UX[1] + .56, UX[1] + 1.2), (yb[0], tcy + 1), (tz0 - 2.6, tz0 - .76), ('+z',))", "box(bm, (UX[1] - .45, UX[1] + .5), (FY[1] + .02, tcy - 1.6), (ZF - .6, ZF + .6), ('-y',))")
R("n = 12; a0, a1 = math.radians(197)", "n = 16; a0, a1 = math.radians(197)")
R("for k in range(n + 1):\n    t = a0", """TKT = tree_of(TK)[0]; ha = abs(a1 - a0) / n
def rad(t):
    m = 7.0
    for q in range(-6, 7):
        for dz in (-.8, -.4, 0, .4, .8):
            d = Vector((math.cos(t + q * ha / 6), math.sin(t + q * ha / 6), 0)); h = TKT.ray_cast(Vector((tcx, tcy, ZF + dz)) + d * 20, -d, 20)
            if h[0] is not None: m = max(m, 20 - h[3])
    return (m + .06) / math.cos(ha / 2)
for k in range(n + 1):
    RB = rad(a0 + (a1 - a0) * k / n)
    t = a0""")
R("for r, z in ((RB, ZF - .7), (RB + .45, ZF - .7)", "for r, z in ((RB, ZF - .7), (RB + .45, ZF - .7)")
R("E('RH', 2.08), E('RL', 3.4)", "E('RH', 2.08), E('RL', 3.48)")
R("band(-22.95, .5, RH, .75, 10); band(-2.75, .55, RL, .7, 12)", "band(YH, .45, RH, .75, 10); band(YL, .5, RL, .7, 12)")
R("for c, r, hw in ((cl_hi, RH + .5, 1.5), (cl_lo, RL + .5, 1.3)):\n    box(bm, (c.x - hw, c.x + hw), (yb[1] + .05, c.y - r + .1), (c.z - .45, c.z + .45))", """for yc, r, hw, hh, ze in ((YH, RH + .5, 1.3, .36, ZH), (YL, RL + .45, 1.1, .33, ZLc)):
    v0 = len(bm.verts); box(bm, (-hw, hw), (yc - hh, yc + hh), (ze, -r)); bm.verts.ensure_lookup_table()
    for v in bm.verts[v0:]: v.co = W_(*v.co)""")
R("((-22.95, RH + .85), (-2.75, RL + .8))", "((YH, RH + .85), (YL, RL + .8))")
# hombreras
R("NA = 16;", "NA = int(E('NA', 12));")
R("(Vector((x0, FY[1] + .06, ZT - 1.0)), Y0), (Vector((x0, FY[1] + .06, ZT + .7)), Y0)", "(Vector((x0, FY[1] - .06, ZT - 1.0)), Y0), (Vector((x0, FY[1] - .06, ZT + .7)), Y0)")
# tubo: abombado hasta 0 cruces (tambien con las hombreras)
R("bpy.context.view_layer.update()\n# ---------- cruces por pieza", """bpy.context.view_layer.update()
TP0 = evm(TUB)[0]; TW = [wof(TUB, i) for i in range(len(TP0))]; TTR = evm(TUB)[1]
for w in TW:
    q = sum(w.values())
    for k in w: w[k] /= q
OTT = tree_of([o for o in bpy.data.objects if ismesh(o) and o is not TUB and not o.name.startswith(HAIRN + ('c7_gasogeno', 'stage'))])[0]
bw = lambda z: sm((z - 81) / 2.5) * (1 - sm((z - 88) / 8))
def tubx(d): return len(BVHTree.FromPolygons([p + Vector(d) * bw(p.z) for p in TP0], TTR).overlap(OTT))
base = tubx((0, 0, 0)); cand = sorted([(abs(x) + abs(y) + abs(z), (x, y, z)) for x in (-2, -1, 0, 1, 2) for y in (-1, 0, 1, 2) for z in (0, .5, 1, 1.5, 2, 2.5, 3, 4)]); bst = min((tubx(d), q, d) for q, d in cand)
for i, v in enumerate(TUB.data.vertices): v.co = (TP0[i] + Vector(bst[2]) * bw(TP0[i].z)) * MM
unskin(TUB, TW); bpy.context.view_layer.update(); print('[U] tubo cruces base', base, 'elegido', bst)
# ---------- cruces por pieza""")
R("for o in NEW + DR + TK:", "for o in NEW + DR + TK + [TUB]:")
# poda de caras ocultas: la barrena NO tapa (en c12 pasa a las manos)
R("tot = 0\n", """ND = 400; ga = math.pi * (3 - math.sqrt(5)); DI = [Vector((math.cos(ga * i) * math.sqrt(1 - (1 - 2 * (i + .5) / ND) ** 2), math.sin(ga * i) * math.sqrt(1 - (1 - 2 * (i + .5) / ND) ** 2), 1 - 2 * (i + .5) / ND)) for i in range(ND)]
PR = NEW + [COR] + [o for o in TK if o.name.endswith(('gasogeno', 'tapa', 'valvula', 'costura'))]; hid = {}
for mode in ('POSE', 'REST'):
    rig.data.pose_position = mode; bpy.context.view_layer.update()
    BT = tree_of([o for o in bpy.data.objects if ismesh(o) and 'vidrio' not in o.name and not o.name.startswith(HAIRN + ('carburo_', 'stage'))])[0]
    for o in PR:
        oe = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = oe.to_mesh(); assert len(me.polygons) == len(o.data.polygons), o.name
        P = [oe.matrix_world @ v.co / MM for v in me.vertices]; hs = set()
        for p in me.polygons:
            if mode == 'REST' and p.index not in hid[o.name]: continue
            vs = [P[i] for i in p.vertices]; c = sum(vs, Vector()) / len(vs); nn = (vs[1] - vs[0]).cross(vs[2] - vs[0]).normalized()
            seen = any(d.dot(nn) * sg > .03 and BT.ray_cast(q + nn * sg * .01, d, 200)[0] is None for q in [c] + [c.lerp(v, .9) for v in vs] + [c.lerp((v + w) / 2, .9) for v, w in zip(vs, vs[1:] + vs[:1])] for sg in (1, -1) for d in DI)
            if not seen: hs.add(p.index)
        hid[o.name] = hs; oe.to_mesh_clear()
rig.data.pose_position = 'POSE'
for o in PR:
    t0 = tris(o); bm = bmesh.new(); bm.from_mesh(o.data); bm.faces.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[bm.faces[i] for i in hid[o.name]], context='FACES'); bm.to_mesh(o.data); bm.free(); o.data.update(); bpy.context.view_layer.update(); print('[H] poda', o.name, t0, '->', tris(o))
tot = 0
""")
open(F, "w", encoding="utf-8", newline="\n").write(s); print("ok")
