# tento_v31_props_01_build.py - T-037.A11 / Bruno. Low-poly game accessories of Tento v3.1 from the high concept pieces.
# blender -b tento_v3_concept_v31c.blend --python this          (the concept file is NOT saved; scratch goes to SCR)
# Writes SCR/tento_v31_props_scratch.blend (high pieces + low objects) and SCR/props_meta.json (bones, groups, high->low map).
import sys, time
LIB = './art/source/3d/characters/_scripts/tento_v31_props_lib.py'
exec(open(LIB, encoding='utf-8').read())
t0 = time.time(); O = bpy.data.objects
for n in [o.name for o in O if o.name == 'Tento_body' or o.name == 'soil_clods' or o.name.startswith('whisker')]: bpy.data.objects.remove(O[n])
meta = {'bones': {}, 'groups': {}, 'low': {}, 'high': {}, 'weights_from_body': []}
LOW = {}


def lowobj(name, bm, groups=None):
    ob = make_obj(name, bm); LOW[name] = ob
    if groups:
        meta['groups'][name] = groups
        for g in groups: ob.vertex_groups.new(name=g)
        lg = ob.data.attributes['gid'].data
        for i in range(len(ob.data.vertices)):
            gi = lg[i].value
            if gi >= 0: ob.vertex_groups[groups[gi]].add([i], 1.0, 'REPLACE')
    return ob


# ---------------- claws (measured from the concept claws: 4 rings + tip) ----------------
def claw_lo(ob, bm, sides, tns, mid, gid):
    P = verts_np(ob); c, vt = pca(P); d, a2, a3 = vt[0], vt[1], vt[2]; t = (P - c) @ d
    L0 = t.max() - t.min()
    def spread(m):
        q = P[m] - c; return np.linalg.norm(q - np.outer(q @ d, d), axis=1).mean()
    if spread(t < t.min() + 0.25 * L0) < spread(t > t.max() - 0.25 * L0): d = -d; t = -t
    tmin, tmax = t.min(), t.max(); L = tmax - tmin; rings = []
    for tn in tns:
        tc = tmin + tn * L; m = np.abs(t - tc) < 0.07 * L
        if m.sum() < 3: m = np.abs(t - tc) < 0.15 * L
        Q = P[m]; cen = Q.mean(0); w = (Q - cen) @ a2; h = (Q - cen) @ a3
        rings.append((V(cen), V(a2) * max((w.max() - w.min()) / 2, 5e-4), V(a3) * max((h.max() - h.min()) / 2, 3.5e-4)))
    tip = P[np.argmax(t)]
    ring_tube(bm, rings, sides, mid, gid, tip=tip, base_cap=True, aux=list(tns) + [1.0])


bh = new_bm_layers(); bf = new_bm_layers()
for o in sorted([o for o in O if o.name.startswith('claw_L') or o.name.startswith('claw_R')], key=lambda o: o.name):
    claw_lo(o, bh, 6, [0.04, 0.36, 0.68, 0.94], MAT['claw'], 0 if o.name.startswith('claw_L') else 1)
for o in sorted([o for o in O if o.name.startswith('claw_foot')], key=lambda o: o.name):
    claw_lo(o, bf, 5, [0.05, 0.5, 0.92], MAT['claw_foot'], 0 if o.name.startswith('claw_foot1_') else 1)
recalc(bh); recalc(bf)
lowobj('Tento_claws_hand', bh, ['LeftHand', 'RightHand']); lowobj('Tento_claws_foot', bf, ['LeftToes', 'RightToes'])
meta['high']['Tento_claws_hand'] = [o.name for o in O if o.name.startswith('claw_L') or o.name.startswith('claw_R')]
meta['high']['Tento_claws_foot'] = [o.name for o in O if o.name.startswith('claw_foot')]

# ---------------- eyes and lids ----------------
be = new_bm_layers(); eye_c = {}
for nm, gi in (('eye_L', 0), ('eye_R', 0)):
    c, vt, ext = ellipsoid_fit(verts_np(O[nm])); eye_c[nm[-1]] = c
    r = bmesh.ops.create_uvsphere(be, u_segments=10, v_segments=6, radius=1.0)
    for v in r['verts']: v.co = V(c) + V(((np.array(v.co) * ext) @ vt))
    fs = {f for v in r['verts'] for f in v.link_faces}; tag(be, r['verts'], list(fs), MAT['eye'], 0)
recalc(be); lowobj('Tento_eyes', be, ['Head'])
bl = new_bm_layers(); lids = O['eyelids']; parts = [ellipsoid_fit(verts_np(lids)[p]) for p in loose_parts(lids)]
for c, vt, ext in parts:
    side = 'L' if c[0] > 0 else 'R'; mate = [q for q in parts if (q[0][0] > 0) == (c[0] > 0)]
    upper = c[2] >= max(q[0][2] for q in mate) - 1e-9
    gi = (0 if side == 'L' else 1) if upper else 2
    r = bmesh.ops.create_uvsphere(bl, u_segments=10, v_segments=6, radius=1.0)
    for v in r['verts']: v.co = V(c) + V(((np.array(v.co) * ext) @ vt))
    fs = {f for v in r['verts'] for f in v.link_faces}; tag(bl, r['verts'], list(fs), MAT['lid'], gi)
recalc(bl); lowobj('Tento_lids', bl, ['lid.L', 'lid.R', 'Head'])
meta['high']['Tento_eyes'] = ['eye_L', 'eye_R']; meta['high']['Tento_lids'] = ['eyelids']
for sd, nm in (('L', 'lid.L'), ('R', 'lid.R')):   # hinge bone along the lateral axis through the eye centre (twist = blink)
    c = eye_c[sd]; lat = V((1 if sd == 'L' else -1, 0, 0))
    meta['bones'][nm] = dict(parent='Head', head=list(V(c) - lat * 0.022), tail=list(V(c) + lat * 0.022), roll=0.0)

# ---------------- harness (ribbons from the first half of the solidified vertices) ----------------
def ribbon(ob, rows, cols, rstep, cidx, th):
    P = verts_np(ob)[:rows * cols].reshape(rows, cols, 3); R = list(range(0, rows, rstep)); bm = bmesh.new()
    G = [[bm.verts.new(V(P[i, j])) for j in cidx] for i in R]; n = len(G)
    for i in range(n):
        for j in range(len(cidx) - 1):
            bm.faces.new((G[i][j], G[i][j + 1], G[(i + 1) % n][j + 1], G[(i + 1) % n][j]))
    out = eval_mod(bm, 'SOLIDIFY', thickness=th, offset=0.0); bm.free(); recalc(out); return out
bhx = new_bm_layers()
append_bm(bhx, ribbon(O['Tento_harness_band'], 80, 7, 2, [0, 3, 6], 0.012), MAT['leather'])
append_bm(bhx, ribbon(O['Tento_harness_chest'], 48, 6, 2, [0, 3, 5], 0.010), MAT['leather'])
fit = O['Tento_iron_fittings']
for p in loose_parts(fit):
    c, vt, ext = ellipsoid_fit(verts_np(fit)[p]); r = bmesh.ops.create_uvsphere(bhx, u_segments=10, v_segments=5, radius=1.0)
    for v in r['verts']: v.co = V(c) + V(((np.array(v.co) * ext) @ vt))
    fs = {f for v in r['verts'] for f in v.link_faces}; tag(bhx, r['verts'], list(fs), MAT['iron'], -1)
recalc(bhx); lowobj('Tento_harness', bhx); meta['weights_from_body'].append('Tento_harness')
meta['high']['Tento_harness'] = ['Tento_harness_band', 'Tento_harness_chest', 'Tento_iron_fittings']

# ---------------- tag (card, lead seal, twine) ----------------
bt = new_bm_layers()
append_bm(bt, decim(bm_from_ob(O['tag_card']), 72), MAT['card']); append_bm(bt, decim(bm_from_ob(O['tag_lead_seal']), 40), MAT['lead'])
Pt = verts_np(O['twine_m']); rg = decode_rings(Pt); print('twine rings', len(rg), [x[2] for x in rg][:4])
pt_tube(bt, [c for c, r, n in rg], [0.0023] * len(rg), 3, MAT['twine'], caps=(True, True))
recalc(bt); lowobj('Tento_tag', bt); meta['weights_from_body'].append('Tento_tag'); meta['high']['Tento_tag'] = ['tag_card', 'tag_lead_seal', 'twine_m']

# ---------------- splint (rods, wire, cable, copper, rags) ----------------
bs = new_bm_layers()
for nm, sides, step, mid in (('splint_rod0_m', 6, 1, MAT['iron']), ('splint_rod180_m', 6, 1, MAT['iron']), ('splint_wire_m', 3, 2, MAT['iron']), ('splint_cable_m', 4, 2, MAT['cable'])):
    rg = decode_rings(verts_np(O[nm])); rg = rg[::step] + ([rg[-1]] if (len(rg) - 1) % step else []); print(nm, 'rings', len(rg))
    pt_tube(bs, [c for c, r, n in rg], [max(r, 0.0015) for c, r, n in rg], sides, mid, caps=(True, True))
append_bm(bs, bm_from_ob(O['splint_copper_m']), MAT['copper'])
for k in (0, 1, 3):
    append_bm(bs, ribbon(O['splint_rag%d' % k], 32, 4, 2, [0, 3], 0.006), MAT['rag'])
    append_bm(bs, bm_from_ob(O['splint_ragtail%d' % k]), MAT['rag'])
recalc(bs); lowobj('Tento_splint', bs); meta['weights_from_body'].append('Tento_splint')
meta['high']['Tento_splint'] = [o.name for o in O if o.name.startswith('splint_')]

# ---------------- stick (rebar + tape) ----------------
bk = new_bm_layers(); Ps = verts_np(O['staff_rebar']); c, d, t0_, t1_, _ = axis_fit(Ps, (0, 0, 1)); d = V(d); c = V(c)
def at(t): return c + d * t
ws = [0.0, 0.03, 0.06, 0.09] + list(np.linspace(0.20, t1_ - t0_, 6)); rs = []
for w in ws:
    p = max(0.0, 1.0 - w / 0.09); rs.append(0.0178 * (1.0 - 0.8 * p ** 1.5))
ax_ = (d.cross(Vector((0, 1, 0))) if abs(d.y) < 0.9 else d.cross(Vector((1, 0, 0)))).normalized()
pt_tube(bk, [at(t0_ + w) for w in ws], rs, 10, MAT['rust'], 0, caps=(True, True), ref=ax_)
Pg = verts_np(O['staff_tape']); tg = (Pg - np.array(c)) @ np.array(d); ta, tb = tg.min(), tg.max()
pt_tube(bk, [at(ta), at(ta + 0.01), at(tb - 0.01), at(tb)], [0.0195, 0.0215, 0.0215, 0.0195], 12, MAT['tape'], 0, caps=(True, True), ref=ax_)
recalc(bk); lowobj('Tento_stick', bk, ['stick']); meta['high']['Tento_stick'] = ['staff_rebar', 'staff_tape']
meta['bones']['stick'] = dict(parent='RightHand', head=list(at(0.5 * (ta + tb))), tail=list(at(t1_)), roll=0.0)

# ---------------- quiver (tin tube + two bands) ----------------
bq = new_bm_layers(); Pq = verts_np(O['tin_tube']); c, d, q0, q1, rq = axis_fit(Pq, (-0.26, 0.03, 0.56)); c = V(c); d = V(d)
ax_ = (d.cross(Vector((0, 1, 0))) if abs(d.y) < 0.9 else d.cross(Vector((1, 0, 0)))).normalized()
ts = np.linspace(q0, q1, 14); pt_tube(bq, [c + d * t for t in ts], [0.0705] * len(ts), 16, MAT['tin'], 0, caps=(True, True), ref=ax_)
for nm in ('tube_band2', 'tube_band7'):
    cb = np.array(O[nm].data.vertices[0].co) * 0 + verts_np(O[nm]).mean(0); tb_ = (cb - np.array(c)) @ np.array(d)
    rr = 0.0748; offs = [-0.018, -0.015, 0.015, 0.018]; rad = [rr * 0.985, rr, rr, rr * 0.985]
    pt_tube(bq, [c + d * (tb_ + o) for o in offs], rad, 16, MAT['leather'], 0, caps=(False, False), ref=ax_)
recalc(bq); lowobj('Tento_quiver', bq, ['quiver']); meta['high']['Tento_quiver'] = ['tin_tube', 'tube_band2', 'tube_band7']
meta['bones']['quiver'] = dict(parent='Chest', head=list(c + d * (q0 + 0.04)), tail=list(c + d * q1), roll=0.0)

# ---------------- flags (rod + dead lamp + cloth per flag) ----------------
rods = O['flag_rods']; Pr = verts_np(rods); rp = loose_parts(rods); R_ = []
for p in rp:
    cc, dd, a0, a1, rad = axis_fit(Pr[p], (0, 0, 1)); R_.append((cc + dd * a1, cc, dd, a0, a1, rad))
R_.sort(key=lambda r: r[0][0]); bfl = new_bm_layers(); names = []
lamps = O['flag_lamps_dead']; lp = [ellipsoid_fit(verts_np(lamps)[p]) for p in loose_parts(lamps)]
cloth = O['flag_cloth']; cp_ = loose_parts(cloth); Pc = verts_np(cloth)
def seg_d(p, a, b):
    ab = b - a; u = np.clip((p - a) @ ab / (ab @ ab), 0, 1); return np.linalg.norm(p - (a + u * ab))
for gi, (tip_, cc, dd, a0, a1, rad) in enumerate(R_):
    a = cc + dd * a0; b = cc + dd * a1; fl = 'flag_%d' % (gi + 1); names.append(fl)
    ax_ = (V(dd).cross(Vector((0, 1, 0)))).normalized()
    pt_tube(bfl, [V(a), V(a) + V(dd) * 0.5 * (a1 - a0), V(b)], [rad * 1.0, rad * 1.0, rad * 0.85], 5, MAT['iron'], gi, caps=(True, True), ref=ax_)
    j = min(range(len(lp)), key=lambda k: np.linalg.norm(lp[k][0] - b)); c_, vt_, ext_ = lp[j]
    r = bmesh.ops.create_uvsphere(bfl, u_segments=8, v_segments=4, radius=1.0)
    for v in r['verts']: v.co = V(c_) + V(((np.array(v.co) * ext_) @ vt_))
    fs = {f for v in r['verts'] for f in v.link_faces}; tag(bfl, r['verts'], list(fs), MAT['lamp'], gi)
    jc = min(range(len(cp_)), key=lambda k: seg_d(Pc[cp_[k]].mean(0), a, b))
    cb_ = decim(part_bm(cloth, cp_[jc]), 56); append_bm(bfl, cb_, MAT['flag'], gi)
    meta['bones'][fl] = dict(parent='quiver', head=list(V(a) + V(dd) * 0.12), tail=list(V(b)), roll=0.0)
recalc(bfl); lowobj('Tento_flags', bfl, names); meta['high']['Tento_flags'] = ['flag_cloth', 'flag_rods', 'flag_lamps_dead']

# ---------------- report ----------------
tot = 0
for n, ob in LOW.items():
    t = tri_count(ob); tot += t; meta['low'][n] = t; print('LOW %-18s tris %5d verts %5d' % (n, t, len(ob.data.vertices)))
print('LOW TOTAL tris', tot, 'time', round(time.time() - t0, 1))
json.dump(meta, open(SCR + '/props_meta.json', 'w'), indent=1)
bpy.ops.wm.save_as_mainfile(filepath=SCR + '/tento_v31_props_scratch.blend')
