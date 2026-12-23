# Tento v3 concept v3 (A8e) — 02 anatomy detail (no gym muscles), masks, props (claws, eyes, harness, tin tube, tag, splint, staff, whiskers)
import bpy, bmesh, math, random, time
import numpy as np
from mathutils import Vector, Matrix, noise, kdtree
D = r'.\art\source\3d\characters\_scripts'
exec(open(D + r'\tento_v3_lib.py', encoding='utf-8').read())
exec(open(D + r'\tento_v31_B1_geo.py', encoding='utf-8').read())
t0 = time.time()
random.seed(37)
bpy.ops.wm.open_mainfile(filepath=r'.\art\source\3d\characters\tento_v3_concept_v31b.blend')
body = bpy.data.objects['Tento_body']
dg = bpy.context.evaluated_depsgraph_get()
tree = BVHTree.FromObject(body, dg)
col = bpy.data.collections.new('Tento'); bpy.context.scene.collection.children.link(col)
def link(ob):
    for c in list(ob.users_collection): c.objects.unlink(ob)
    col.objects.link(ob); return ob
link(body)
def first_hit(c, q, md=2.5):
    d = (Vector(q) - Vector(c)).normalized()
    loc, nor, i, dist = tree.ray_cast(Vector(c), d, md)
    return loc, nor
def obj_from_bm(name, bm):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me); col.objects.link(ob); return ob
def smooth(ob):
    for p in ob.data.polygons: p.use_smooth = True
def strip(pts, nors, width, closed=False, nsub=6, off=0.008, jitter=0.0):
    bm = bmesh.new(); rows = []
    n = len(pts)
    for i in range(n):
        a = pts[(i-1) % n] if (closed or i > 0) else pts[i]
        b = pts[(i+1) % n] if (closed or i < n-1) else pts[i]
        T = (b - a).normalized(); N = nors[i]
        S = N.cross(T).normalized()
        w = width * (1 + random.uniform(-jitter, jitter))
        rows.append([bm.verts.new(pts[i] + N*off + S*w*(-0.5 + j/nsub)) for j in range(nsub+1)])
    m = n if closed else n-1
    for i in range(m):
        r0, r1 = rows[i], rows[(i+1) % n]
        for j in range(nsub):
            bm.faces.new((r0[j], r0[j+1], r1[j+1], r1[j]))
    return bm
def solid(ob, th, offset=0.0):
    m = ob.modifiers.new('s', 'SOLIDIFY'); m.thickness = th; m.offset = offset
    bpy.context.view_layer.objects.active = ob
    bpy.ops.object.modifier_apply(modifier='s')
def curve_tube(name, pts, radius, res=3):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'
    cu.bevel_depth = radius; cu.bevel_resolution = res; cu.use_fill_caps = True
    sp = cu.splines.new('POLY'); sp.points.add(len(pts)-1)
    for p, v in zip(sp.points, pts): p.co = (v.x, v.y, v.z, 1)
    ob = bpy.data.objects.new(name, cu); col.objects.link(ob); return ob
def mesh_from_curve(ob):
    dgx = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(dgx))
    n = bpy.data.objects.new(ob.name+'_m', me); col.objects.link(n)
    bpy.data.objects.remove(ob); return n

# ---------- SCULPT: subtle anatomical displacement (barrel torso, wedge skull, bony joints). No deltoid/biceps/pec cuts. ----------
me = body.data; nv = len(me.vertices)
co = np.empty(nv*3, dtype=np.float32); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
nm = np.empty(nv*3, dtype=np.float32); me.vertices.foreach_get('normal', nm); nm = nm.reshape(-1, 3)
def sstep(a, b, v):
    t = np.clip((v-a)/(b-a), 0, 1); return t*t*(3-2*t)
def G(c, ax, pts=None):
    pts = co if pts is None else pts
    d = (pts - np.array(c)) / np.array(ax); return np.exp(-np.sum(d*d, axis=1)*2.0)
def Gseg(A, B, w, pts=None):
    pts = co if pts is None else pts
    A = np.array(A); B = np.array(B); ab = B-A
    t = np.clip(((pts-A) @ ab)/(ab @ ab), 0, 1); d = np.linalg.norm(pts-(A+t[:,None]*ab), axis=1)
    return np.exp(-(d/w)**2)
co[:,0] += 0.014*sstep(-0.55, -0.80, co[:,1])         # old break: snout bends a little
x, y, z = co[:,0], co[:,1], co[:,2]
spf = np.zeros(nv, dtype=np.float32); spades = np.zeros(nv, dtype=np.float32); palm = np.zeros(nv, dtype=np.float32); RELS = {}
for s, (c, yd, zn) in SPD.items():
    M = basis(yd, zn); Mi = np.array(M.inverted()); rel = (co - np.array(c)) @ Mi.T; RELS[s] = rel
    inside2 = (np.abs(rel[:,0]) < 0.17) & (rel[:,1] > -0.11) & (rel[:,1] < 0.11) & (np.abs(rel[:,2]) < 0.07)
    spf = np.maximum(spf, inside2.astype(np.float32) * sstep(0.16, 0.07, np.sqrt((rel[:,0]/1.7)**2+rel[:,1]**2)))   # v3.1: feathered pala hair thinning (no disc)
    inside = (np.abs(rel[:,0]) < 0.115) & (rel[:,1] > -0.075) & (rel[:,1] < 0.075) & (np.abs(rel[:,2]) < 0.045)
    spades = np.maximum(spades, inside.astype(np.float32) * sstep(0.105, 0.055, np.sqrt((rel[:,0]/1.7)**2+rel[:,1]**2)))
    palm = np.maximum(palm, inside.astype(np.float32) * (rel[:,2] > 0.0) * 1.0)
# feet masks (local frame)
sole = np.zeros(nv, dtype=np.float32); footm = np.zeros(nv, dtype=np.float32)
for s in (1, -1):
    A, f = FOOT[s]; Mi = np.array(foot_basis(s).inverted()); rel = (co - np.array(A)) @ Mi.T
    reg = ((np.abs(rel[:,0]) < 0.075) & (rel[:,1] > -0.045) & (rel[:,1] < 0.20) & (rel[:,2] < 0.02) & (rel[:,2] > -0.07)).astype(np.float32)
    footm = np.maximum(footm, reg)
    sole = np.maximum(sole, reg * sstep(-0.028, -0.040, rel[:,2]))
lump = np.zeros(nv, dtype=np.float32); pore = np.zeros(nv, dtype=np.float32); n5 = np.zeros(nv, dtype=np.float32)
for i in range(nv):
    p = Vector(co[i])
    lump[i] = noise.noise(p*5.0) * 0.6 + noise.noise(p*13.0) * 0.3 + noise.noise(p*27.0) * 0.12
    pore[i] = noise.cell(p*95.0)
    n5[i] = noise.noise(p*4.0 + Vector((7, 3, 1)))
snout = sstep(-0.52, -0.66, y) * (z < 1.16)          # wrinkled snout skin
tip = sstep(-0.655, -0.685, y) * (z < 1.15)            # bare flesh: last 0.12 m
anat = np.zeros(nv, dtype=np.float32)
for sx in (1, -1):
    anat += 0.006*Gseg((sx*0.10,-0.14,1.16),(sx*0.075,-0.42,1.075),0.022)               # thin zygomatic arch
    anat += 0.004*G((sx*0.11,0.0,1.20),(0.09,0.10,0.08))                                 # broad nape (skull is widest at the back)
    anat += 0.007*G((sx*0.21,0.25,1.02),(0.11,0.06,0.12))                                # shoulder blade under the hump (just volume)
    anat += 0.0035*np.maximum(0, np.sin((z-0.55)*2*np.pi/0.05))**2 * G((sx*0.28,0.0,0.76),(0.06,0.20,0.15))   # faint ribs, old and lean
anat += 0.018*G((0.30,0.12,0.50),(0.06,0.09,0.06))     # left iliac crest juts (+0.04 hip)
anat += 0.008*G((-0.19,-0.04,0.32),(0.06,0.08,0.08)) + 0.008*G((-0.185,-0.12,0.27),(0.05,0.04,0.05))   # right thigh and bony knee
anat -= 0.008*G((0.19,0.11,0.38),(0.05,0.08,0.10))     # atrophied left thigh
cxs = np.interp(z, [0.4, 0.6, 0.8, 1.0, 1.3], [0.05, 0.0, -0.04, -0.06, -0.06])
back = sstep(0.14, 0.28, y) * sstep(0.45, 0.6, z) * (1 - sstep(1.22, 1.34, z))
anat += back*(-0.010*np.exp(-((x-cxs)/0.022)**2) + 0.004*np.maximum(0, np.sin(z*2*np.pi/0.05))**2*np.exp(-((x-cxs)/0.012)**2))
ang = np.arctan2(z-1.03, x-0.012*sstep(-0.55,-0.80,y))
wave = np.sin((y*2*np.pi/0.0125) + lump*11.0 + n5*5.0 + np.sin(ang*3)*1.2) * (0.55 + 0.9*np.abs(np.sin(lump*13.0 + y*40)))
wr = snout * (0.0026*wave + 0.0016*np.sin(ang*9 + lump*3)*sstep(-0.62,-0.68,y) + 0.0013*pore*sstep(-0.66,-0.74,y))
nose_disp = np.zeros(nv, dtype=np.float32)
for sx in (1, -1):
    nose_disp -= 0.010*G((sx*0.017+0.014,-0.826,1.017),(0.0085,0.012,0.008))
    nose_disp += 0.003*G((sx*0.026+0.014,-0.813,1.023),(0.012,0.02,0.012))
    nose_disp -= 0.006*G((sx*0.082,-0.412,1.115),(0.030,0.030,0.030))     # sunken eye (slit under the fur)
    anat += 0.005*G((sx*0.085,-0.405,1.09),(0.030,0.030,0.022))            # heavy eyelid bag
nose_disp -= 0.0045*np.exp(-((x-0.012*sstep(-0.55,-0.80,y))/0.008)**2) * snout * (z > 0.98)    # median groove
crease = 0.0002*np.sin((y*2*np.pi/0.019)+lump*9.0+n5*6.0) * sstep(-0.40, -0.52, y) * sstep(-0.62, -0.55, y)*(z>1.0)
ABx = np.array((0.03,-0.58)); Bx = np.array((-0.03,-0.74)); ab = Bx-ABx
t = np.clip(((co[:,:2]-ABx) @ ab)/(ab @ ab), 0, 1); dsn = np.linalg.norm(co[:,:2]-(ABx+t[:,None]*ab), axis=1)
scar_snout = np.exp(-(dsn/0.0042)**2) * (nm[:,2] > 0.25) * (z > 1.0)
scar_thigh = G((0.279,0.11,0.40),(0.016,0.014,0.032))
cr = np.zeros(nv, dtype=np.float32)
for i in np.nonzero(spades > 0.2)[0]:
    cr[i] = abs(noise.noise(Vector(co[i])*34.0))
crack = (1-np.clip(cr/0.06,0,1)) * spades
pads = np.zeros(nv, dtype=np.float32)
for s, rel in RELS.items():
    for i in range(5):
        xi = (i-2)*0.042
        pads += 0.006*np.exp(-(((rel[:,0]-xi)/0.019)**2 + ((rel[:,1]-0.035)/0.016)**2 + ((rel[:,2]-0.020)/0.014)**2))
    pads += 0.007*np.exp(-(((rel[:,0])/0.05)**2 + ((rel[:,1]+0.015)/0.03)**2 + ((rel[:,2]-0.020)/0.014)**2))
disp = lump*0.0100*(1-spades*0.7) + anat*1.9 + wr + nose_disp + crease + scar_snout*0.0016 + scar_thigh*0.0016 + 0.0009*pore*sole + pads*spades - 0.003*crack
co2 = co + nm * disp[:,None]
me.vertices.foreach_set('co', co2.flatten()); me.update()
co = co2.copy(); x, y, z = co[:,0], co[:,1], co[:,2]
tree = BVHTree.FromObject(body, bpy.context.evaluated_depsgraph_get())

# ---------- HARNESS paths (v2 control loop rescaled to the 1.40 m body) ----------
Cold = Vector((0, 0.03, 0.78)); C = Vector((-0.03, 0.03, 0.88)); SCL = (1.12, 1.25, 1.40)
def rs(p):
    r = Vector(p) - Cold; return C + Vector((r.x*SCL[0], r.y*SCL[1], r.z*SCL[2]))
band_old = [(0.20,-0.02,1.12),(0.13,-0.26,0.92),(0.0,-0.32,0.76),(-0.14,-0.28,0.60),(-0.26,-0.10,0.50),
            (-0.26,0.16,0.52),(-0.14,0.26,0.66),(0.0,0.29,0.80),(0.12,0.30,0.95),(0.20,0.14,1.10)]
band_ctrl = [rs(p) for p in band_old]; band_ctrl[0] = Vector((0.30, -0.03, 1.12)); band_ctrl[-1] = Vector((0.30, 0.15, 1.12))   # v3.1: strap crosses the shoulder shelf (dome is narrower now); no loose ends above the skull
def closed_cr(ctrl, per):
    P = [Vector(c) for c in ctrl]; out = []
    n = len(P)
    for i in range(n):
        p0, p1, p2, p3 = P[(i-1)%n], P[i], P[(i+1)%n], P[(i+2)%n]
        for k in range(per):
            t = k/per
            out.append(0.5*((2*p1)+(-p0+p2)*t+(2*p0-5*p1+4*p2-p3)*t*t+(-p0+3*p1-3*p2+p3)*t**3))
    return out
def project_loop(samples, c):
    pts, nors = [], []
    for q in samples:
        loc, nor = first_hit(c, q)
        if loc is None: print('MISS strap sample', q); continue
        pts.append(loc); nors.append(nor)
    return pts, nors
bp, bn = project_loop(closed_cr(band_ctrl, 8), C)
bm = strip(bp, bn, 0.05, closed=True, nsub=6)
harness = obj_from_bm('Tento_harness_band', bm); solid(harness, 0.012); smooth(harness)
CR = Vector((-0.03, 0.03, 0.70))
ring = [CR + Vector((math.cos(a)*0.7, math.sin(a)*0.7, 0)) for a in [2*math.pi*i/48 for i in range(48)]]
cp, cn = project_loop(ring, CR)
bm = strip(cp, cn, 0.04, closed=True, nsub=5, off=0.014)
chest = obj_from_bm('Tento_harness_chest', bm); solid(chest, 0.01); smooth(chest)
bmh = bmesh.new()
loc, nor = first_hit(CR, CR + Vector((0, 1, 0)))
add_ell(bmh, loc + nor*0.02, (0.03, 0.006, 0.03), ydir=nor, znorm=(0,0,1), seg=24, rings=10)
loc2, nor2 = first_hit(CR, CR + Vector((0.12, -1, 0.0)))
add_ell(bmh, loc2 + nor2*0.02, (0.022, 0.006, 0.026), ydir=nor2, znorm=(0,0,1), seg=20, rings=10)
iron = obj_from_bm('Tento_iron_fittings', bmh); smooth(iron)
harness_path = bp + cp
kd = kdtree.KDTree(len(harness_path))
for i, p in enumerate(harness_path): kd.insert(p, i)
kd.balance()

# ---------- ATTRIBUTES + HAIR GROUPS ----------
pink = np.clip(np.maximum(tip, sole*0.9), 0, 1)
d_h = np.empty(nv, dtype=np.float32)
for i in range(nv): d_h[i] = kd.find(Vector(co[i]))[2]
rub = np.exp(-(d_h/0.04)**2)
scar = np.clip(np.maximum(scar_thigh, scar_snout), 0, 1)
bald = np.maximum.reduce([G((0.30,0.12,0.50),(0.07,0.08,0.08)), G((-0.05,0.31,1.22),(0.05,0.04,0.07)),
                          G((0.16,-0.27,0.60),(0.045,0.05,0.05)), G((-0.31,0.08,0.75),(0.05,0.09,0.06)), G((-0.30,-0.15,0.93),(0.05,0.05,0.05))*0.9])
for nme, arr in (('bald', bald), ('bare', pink), ('hand', spades), ('crack', crack), ('scar', scar), ('wr', np.clip(np.abs(wr)/0.0055, 0, 1) * snout), ('palm', palm), ('snout', snout), ('rub', rub), ('lump', (lump+0.5).clip(0,1))):
    a = me.attributes.new(nme, 'FLOAT', 'POINT'); a.data.foreach_set('value', arr.astype(np.float32))
thin = 1 - 0.7*sstep(0.10, 0.28, n5)
dens = np.clip(1 - np.maximum.reduce([pink, spf*(0.75+0.25*palm), scar, rub*0.85, bald*0.95]), 0, 1) * thin
shin = (x > 0.12) & (z < 0.42) & (z > 0.07); dens = np.where(shin, dens*0.7, dens)
dens = np.where(footm > 0.5, dens*0.30, dens)         # sparse hair on the feet
flen = np.clip((0.6 + 0.4*dens) * (1 - 0.45*spades), 0, 1)
matt = np.clip(sstep(0.50, 0.7, n5*1.0 + 0.5*lump + 0.25) * (sstep(0.60, 0.28, z)*0.9 + 0.35*sstep(0.85, 0.55, z)*sstep(0.0, -0.2, y)), 0, 1) * dens
guard = np.clip(G((0,-0.15,1.15),(0.30,0.25,0.18)) + G((0,-0.35,1.08),(0.2,0.2,0.12))*0.8 + G((0,0.06,1.12),(0.4,0.25,0.2))*0.8, 0, 1) * dens
for gname, arr in (('fur_dens', dens), ('fur_len', flen), ('guard_dens', guard), ('matt_dens', matt)):
    vg = body.vertex_groups.new(name=gname)
    q = np.round(np.clip(arr, 0, 1) * 20).astype(int)
    for lvl in range(1, 21):
        idx = np.nonzero(q == lvl)[0].tolist()
        if idx: vg.add(idx, lvl/20.0, 'REPLACE')
me.update()

# ---------- CLAWS ----------
claw_objs = []
def make_claw(name, base, ydir, znorm, fan_deg, L, r0, rtip, curl=0.2, n=16):
    M = basis(ydir, znorm)
    a = math.radians(fan_deg)
    d = M @ Vector((math.sin(a), math.cos(a), 0)).normalized()
    up = M @ Vector((0, 0, 1))
    p0 = base; p1 = base + d*L*0.5 + up*L*curl*0.25; p2 = base + d*L + up*L*curl
    bmc = bmesh.new(); add_tube(bmc, [p0, p1, p2], [r0, (r0+rtip)*0.55, rtip], sx=1.45, sz=0.32, n=n, per=8, capk=0.6 if rtip > 0.004 else 1.4, cap_rings=3, up=tuple(up))
    ob = obj_from_bm(name, bmc)
    for v in ob.data.vertices:
        w = (v.co - p0).length / max(L, 1e-4)
        v.co += Vector((noise.noise(v.co*160)*0.0008, noise.noise(v.co*160+Vector((3,1,2)))*0.0008, noise.noise(v.co*160+Vector((9,5,1)))*0.0008)) * (0.5 + w)
    a = ob.data.attributes.new('tipw', 'FLOAT', 'POINT')
    a.data.foreach_set('value', [min(1.0, max(0.0, (v.co - p0).length / max(L, 1e-4))) for v in ob.data.vertices])
    smooth(ob); claw_objs.append(ob); return ob
lens = [0.052, 0.062, 0.068, 0.062, 0.050]     # 0.06 m claws in a flat, tight row
for s, (c, yd, zn) in SPD.items():
    M = basis(yd, zn)
    for i in range(5):
        xi = (i-2) * 0.042
        base = Vector(c) + M @ Vector((xi, 0.046 - abs(i-2)*0.004, 0.0))
        L = lens[i] * (1.0 + random.uniform(-0.05, 0.05)); rt = 0.0022
        if s == -1 and i == 3: L = 0.03; rt = 0.0075      # broken claw (right hand)
        if s == 1 and i == 0: L = 0.038; rt = 0.004       # worn
        make_claw(('claw_R' if s == -1 else 'claw_L') + str(i), base, yd, zn, (i-2)*5, L, 0.0135 if i not in (0,4) else 0.011, rt)
# toe claws: dark, short, on every toe tip
for s in (1, -1):
    A, f = FOOT[s]; up = foot_basis(s) @ Vector((0, 0, 1))
    for k, (b, t_) in enumerate(toe_tips(s)):
        bmc = bmesh.new(); add_tube(bmc, [t_ - f*0.004, t_ + f*0.010 - up*0.002, t_ + f*0.021 - up*0.006], [0.0058, 0.0040, 0.0010], sx=1.0, sz=0.7, n=10, per=4, capk=1.2, cap_rings=2, up=tuple(up))
        o = obj_from_bm('claw_foot%d_%d' % (s, k), bmc); smooth(o); claw_objs.append(o)

# ---------- EYES (tiny, almost hidden) ----------
eye_objs = []; lid_bm = bmesh.new()
for sx in (1, -1):
    org = Vector(EYE_ORG); d = Vector((sx*0.85, -0.12, 0.52)).normalized()
    loc, nor = first_hit(org, org + d)
    ec = loc - nor*0.010
    bme = bmesh.new(); add_ell(bme, ec, (0.0145, 0.0145, 0.0145), ydir=nor, seg=32, rings=20)
    eo = obj_from_bm('eye_' + ('L' if sx == 1 else 'R'), bme); smooth(eo); eye_objs.append(eo)
    u = (Vector((0, 0, 1)) - nor*nor.z).normalized()
    closed = 1.0 if sx == 1 else 0.0
    add_ell(lid_bm, loc + u*(0.0075 - 0.0032*closed) + nor*0.0005, (0.0205, 0.0115, 0.0115), ydir=u, znorm=nor, seg=24, rings=14)
    add_ell(lid_bm, loc - u*(0.0078 - 0.0032*closed) + nor*0.0005, (0.0195, 0.0105, 0.0105), ydir=u, znorm=nor, seg=24, rings=14)
lids = obj_from_bm('eyelids', lid_bm); smooth(lids)

# ---------- TIN TUBE + FLAGS ----------
Bt = Vector((0.12, 0.44, 0.68)); Tt = Vector((-0.14, 0.47, 1.24))
bmt = bmesh.new(); add_tube(bmt, [Bt, Tt], [0.07, 0.07], n=56, per=70, capk=0.04, cap_rings=2)
tube = obj_from_bm('tin_tube', bmt)
ax = (Tt - Bt).normalized()
for v in tube.data.vertices:
    p = v.co; w = (p - Bt).dot(ax)/(Tt-Bt).length
    dent = 0.0
    for (cw, ca, r, amp) in ((0.35, 0.8, 0.07, -0.008), (0.7, 3.9, 0.05, -0.006), (0.15, 2.4, 0.04, -0.005), (0.85, 5.2, 0.06, -0.007)):
        cp_ = Bt + (Tt-Bt)*cw
        dd = (p - (cp_ + Vector((math.cos(ca), 0, math.sin(ca)))*0.07)).length
        dent += amp*math.exp(-(dd/r)**2)
    radial = (p - (Bt + ax*((p-Bt).dot(ax)))).normalized()
    v.co += radial*(dent + noise.noise(p*30)*0.0007)
smooth(tube)
bands = []
for w in (0.22, 0.72):
    c = Bt + (Tt-Bt)*w; bmb = bmesh.new(); add_tube(bmb, [c - ax*0.018, c + ax*0.018], [0.0745, 0.0745], n=40, per=3, capk=0.02, cap_rings=1)
    bands.append(smooth(obj_from_bm('tube_band%d' % int(w*10), bmb)))
rod_bm = bmesh.new(); cloth_bm = bmesh.new(); lamp_bm = bmesh.new()
top = Tt + ax*0.01
for k in range(4):
    sp_ang = (k-1.5)*0.30
    dirv = (ax + Vector((math.sin(sp_ang)*0.8, -0.35 + random.uniform(-0.1,0.1), 0))).normalized()
    Lr = 0.19 + 0.04*k - 0.05*(k % 2)
    start = top + Vector((math.cos(k*1.7)*0.03, 0, 0))
    end = start + dirv*Lr
    add_tube(rod_bm, [start - dirv*0.12, end], [0.0035, 0.0035], n=8, per=6, capk=0.8, cap_rings=2)
    add_ell(lamp_bm, end - dirv*0.012, (0.009, 0.014, 0.009), ydir=dirv, znorm=(0,1,0), seg=14, rings=8)
    side = dirv.cross(Vector((0,1,0))).normalized(); upv = side.cross(dirv).normalized()
    w_, h_ = 0.085, 0.060
    nu, nv_ = 12, 8
    grid = []
    for i in range(nu+1):
        row = []
        for j in range(nv_+1):
            u = i/nu; v = j/nv_
            pos = end - dirv*(0.03 + u*w_) - Vector((0,0,1))*(v*h_*(1.0 + 0.3*u)) * 0.5
            pos += Vector((0, 1, 0))*(noise.noise(Vector((u*4, v*4, k*3.0)))*0.012 + 0.006*math.sin(u*9 + k))
            row.append(cloth_bm.verts.new(pos))
        grid.append(row)
    for i in range(nu):
        for j in range(nv_):
            if (j > nv_*0.55 and random.random() < 0.35*(i/nu+0.3)) or (i > nu*0.75 and random.random() < 0.45): continue
            cloth_bm.faces.new((grid[i][j], grid[i+1][j], grid[i+1][j+1], grid[i][j+1]))
rods = obj_from_bm('flag_rods', rod_bm); smooth(rods)
lamps = obj_from_bm('flag_lamps_dead', lamp_bm); smooth(lamps)
cloth = obj_from_bm('flag_cloth', cloth_bm)
cloth.modifiers.new('sol', 'SOLIDIFY').thickness = 0.0015
# ---------- TAG ----------
C2 = Vector((-0.02, 0.0, 0.88))
tag_old = ((0.20,-0.12,1.05),(0.13,-0.30,0.88),(0.06,-0.35,0.78),(0.0,-0.37,0.72),(-0.06,-0.35,0.78),(-0.13,-0.30,0.88),(-0.20,-0.12,1.05))
tag_ctrl = [rs(p) for p in tag_old]; tag_ctrl[0].x += 0.05; tag_ctrl[-1].x -= 0.05
tp, tn = [], []
for q in catmull(tag_ctrl, 6):
    loc, nor = first_hit(C2, q)
    if loc: tp.append(loc + nor*0.007); tn.append(nor)
twine = mesh_from_curve(curve_tube('twine', tp, 0.0022, 2))
loc, nor = first_hit(C2, rs((0, -0.4, 0.66)))
tagc = loc + nor*0.022
bmg = bmesh.new()
add_ell(bmg, tagc + Vector((0,0,-0.01)), (0.05, 0.0035, 0.032), ydir=nor, znorm=(0,0,1), seg=16, rings=8)
tagcard = obj_from_bm('tag_card', bmg)
for v in tagcard.data.vertices:
    v.co.x = max(min(v.co.x, tagc.x+0.05), tagc.x-0.05)
bml = bmesh.new(); add_tube(bml, [tagc + Vector((0,-0.0025,0.032)), tagc + Vector((0,-0.0025,0.043))], [0.0085, 0.0085], sx=1.0, sz=0.55, n=20, per=2, capk=0.1, cap_rings=1)
seal = obj_from_bm('tag_lead_seal', bml); smooth(seal); smooth(tagcard)

# ---------- SPLINT (left leg, nearly straight) ----------
LZ = [ANK_L[2], KNEE_L[2], HIP_L[2]]
def axis_at(zz):
    zz = min(max(zz, LZ[0]), LZ[2])
    P = [Vector(ANK_L), Vector(KNEE_L), Vector(HIP_L)]
    if zz <= LZ[1]: t = (zz - LZ[0])/(LZ[1]-LZ[0]); return P[0].lerp(P[1], t)
    t = (zz - LZ[1])/(LZ[2]-LZ[1]); return P[1].lerp(P[2], t)
def r_leg(zz): return float(np.interp(zz, [0.125, 0.20, 0.30, 0.40, 0.50], [0.040, 0.055, 0.074, 0.092, 0.106]))
def leg_hit(zz, ang_deg):
    a = math.radians(ang_deg); c = axis_at(zz)
    d = Vector((math.cos(a), math.sin(a), 0))
    loc, nor, i, dist = tree.ray_cast(c, d, 0.4)
    if loc is None or dist > r_leg(zz)*1.35 + 0.012:
        return c + d*r_leg(zz), d
    return loc, nor
rod_objs = []
for ang in (0, 180):
    pts = []
    for z_ in np.linspace(0.37, 0.165, 12):
        loc, nor = leg_hit(float(z_), ang)
        if loc: pts.append(loc + nor*0.011)
    if ang == 180: pts.append(pts[-1] + Vector((-0.012, 0.014, -0.012)))   # bent-out wire end at the ankle
    else: pts[0] = pts[0] + Vector((0.0, 0.01, 0.03))
    rod_objs.append(mesh_from_curve(curve_tube('splint_rod%d' % ang, pts, 0.0095, 4)))
ties = []; cable_pts = None
tie_z = [0.355, 0.285, 0.215, 0.165]
for ti, z_ in enumerate(tie_z):
    pts, nors = [], []
    for k in range(32):
        a = 360.0*k/32; loc, nor = leg_hit(z_ + 0.012*math.sin(math.radians(a)*2), a)
        if loc: pts.append(loc); nors.append(nor)
    if ti == 2:
        sp = []
        for k in range(0, 96):
            a = 360.0*k/32; zz = z_ - 0.02 + 0.04*k/96
            loc, nor = leg_hit(zz, a)
            if loc: sp.append(loc + nor*0.007)
        cable = mesh_from_curve(curve_tube('splint_cable', sp, 0.0048, 3))
        cu_end = mesh_from_curve(curve_tube('splint_copper', [sp[-1], sp[-1] + Vector((0.01, -0.012, 0.012)), sp[-1] + Vector((0.02, -0.02, 0.03))], 0.0016, 2))
    else:
        b = strip(pts, nors, 0.034 + 0.006*ti, closed=True, nsub=3, off=0.007, jitter=0.12)
        for v in b.verts: v.co += Vector((noise.noise(v.co*60)*0.0015, noise.noise(v.co*60+Vector((5,4,3)))*0.0015, 0))
        bm_me = bpy.data.meshes.new('rag%d' % ti); b.to_mesh(bm_me); b.free()
        o = bpy.data.objects.new('splint_rag%d' % ti, bm_me); col.objects.link(o); solid(o, 0.006); smooth(o); ties.append(o)
        tpos = pts[0] + nors[0]*0.012
        bt = bmesh.new()
        r0 = [bt.verts.new(tpos + Vector((-0.008 + 0.016*j, 0, 0))) for j in range(2)]
        prev = r0
        for s_ in range(1, 7):
            sag = Vector((0.004*s_ + noise.noise(Vector((s_, ti, 1)))*0.006, -0.006*s_, -0.012*s_))
            row = [bt.verts.new(tpos + sag + Vector((-0.008 + 0.016*j, 0, 0))) for j in range(2)]
            bt.faces.new((prev[0], prev[1], row[1], row[0])); prev = row
        o2 = obj_from_bm('splint_ragtail%d' % ti, bt); solid(o2, 0.004); ties.append(o2)
wp = []
for k in range(0, 70):
    a = 360.0*k/10.0; zz = 0.325 - 0.03*k/70.0
    loc, nor = leg_hit(zz, a)
    if loc: wp.append(loc + nor*0.0125)
wire = mesh_from_curve(curve_tube('splint_wire', wp, 0.0022, 2))

# ---------- STAFF (corrugated rebar, 1.15 m) — the right spade rests on it ----------
cR, ydR, znR = SPD[-1]
P = Vector(cR) + Vector(ydR).normalized()*0.150 + Vector((0, -0.01, 0))   # v3.1: staff held just beyond the claw tips, not through the pala
d = Vector((0.02, 0.05, 1.0)).normalized(); Gp = P - d*(P.z/d.z)
SLEN = P.z/d.z + 0.05
Ttop = Gp + d*SLEN
bms = bmesh.new(); add_tube(bms, [Gp, Ttop], [0.0175, 0.0175], n=24, per=200, capk=0.5, cap_rings=3)
staff = obj_from_bm('staff_rebar', bms)
for v in staff.data.vertices:
    w = (v.co - Gp).dot(d)
    radial = (v.co - (Gp + d*w)); rl = radial.length
    if rl < 1e-6: continue
    rib = 0.0016*max(0, math.sin(w*2*math.pi/0.022))**2
    pointy = max(0.0, 1.0 - w/0.09)
    scale = (1.0 - 0.8*pointy**1.5)
    v.co = (Gp + d*w) + radial.normalized()*((rl + rib + noise.noise(v.co*55)*0.0004) * scale)
smooth(staff)
bmw = bmesh.new(); add_tube(bmw, [Gp + d*(P.z-0.20), Gp + d*(P.z+0.03)], [0.0215, 0.0215], n=28, per=40, capk=0.05, cap_rings=1)
grip = obj_from_bm('staff_tape', bmw)
for v in grip.data.vertices:
    w = (v.co - Gp).dot(d); radial = v.co - (Gp + d*w)
    v.co += radial.normalized()*(0.0018*math.sin(w*2*math.pi/0.012) + noise.noise(v.co*40)*0.0012)
smooth(grip)
# ---------- SOIL CLODS stuck in the spades ----------
soil_bm = bmesh.new()
for s_, (c, yd, zn) in SPD.items():
    M = basis(yd, zn)
    for k in range(18):
        rx_ = random.uniform(-0.10, 0.10); ry_ = random.uniform(-0.05, 0.06); side = random.choice((-1, 1))
        if k < 6: ry_ = random.uniform(0.05, 0.075); rx_ = (k - 2.5) * 0.034
        r = random.uniform(0.005, 0.012) * (1.3 if k < 6 else 1.0)
        res = bmesh.ops.create_icosphere(soil_bm, subdivisions=2, radius=1.0)
        cen = Vector(c) + M @ Vector((rx_, ry_, side*0.024))
        sc_ = Vector((random.uniform(0.8, 1.3), random.uniform(0.8, 1.3), random.uniform(0.5, 0.9)))
        for v in res['verts']:
            q = Vector((v.co.x*sc_.x, v.co.y*sc_.y, v.co.z*sc_.z))
            q = q * (1 + noise.noise(v.co*3 + cen*40)*0.45)
            v.co = cen + M @ (q * r)
soil = obj_from_bm('soil_clods', soil_bm); smooth(soil)
# ---------- WHISKERS ----------
for sx in (1, -1):
    for row in range(2):
        for k in range(4):
            y0 = NOSE_C[1] + 0.02 - row*0.016 - k*0.003
            org = Vector((0.014, y0, NOSE_C[2] + row*0.010))
            dirp = Vector((sx*(0.9 - 0.06*k), -0.1 + 0.08*k, 0.1 + (0.1 if row==0 else 0.35)))
            loc, nor = first_hit(org, org + dirp)
            if not loc: continue
            L = random.uniform(0.085, 0.12)
            broken = (sx == -1 and row == 0 and k == 1)
            if broken: L = 0.032
            out = (nor*0.5 + Vector((sx*0.7, -0.35, 0.1 if row else -0.05))).normalized()
            pts = [loc - nor*0.002, loc + out*L*0.35 + Vector((0,0,0.004)), loc + out*L*0.7 + Vector((0,-0.008,-0.012)), loc + out*L + Vector((0,-0.012,-0.02))]
            if broken: pts = pts[:2] + [pts[1] + out*0.006 + Vector((0,0.002,-0.003))]
            mesh_from_curve(curve_tube('whisker_%d_%d_%d' % (sx, row, k), pts, 0.00075, 2))

# ---------- MEASURES (printed for the report) ----------
zs = co[:,2]; xs = co[:,0]
print('M body_top_z', round(float(zs.max()), 3), 'body_min_z', round(float(zs.min()), 3))
print('M hip_L', HIP_L[2], 'hip_R', HIP_R[2], 'leg_len_R hip-ankle', round((Vector(HIP_R)-Vector(ANK_R)).length, 3), 'leg_len_L', round((Vector(HIP_L)-Vector(ANK_L)).length, 3))
sh = (zs > 1.0) & (zs < 1.2) & (np.abs(co[:,1]) < 0.35)
print('M shoulder_width(z1.0-1.2, y|<0.35)', round(float(xs[sh].max()-xs[sh].min()), 3))
hd = (co[:,1] < -0.10) & (co[:,1] > -0.16) & (zs > 0.9)
print('M head_width(y -0.10..-0.16, torso-free)', round(float(xs[hd].max()-xs[hd].min()), 3))
for s, (c, yd, zn) in SPD.items():
    tips = [Vector(c) + Vector(yd).normalized()*(PLATE[1] + 0.06)]
    print('M spade', s, 'tip', tuple(round(v, 3) for v in tips[0]), 'plate_w', PLATE[0]*2, 'plate_len+claw', round(PLATE[1]*2 + 0.06, 3))
print('done', round(time.time()-t0, 1), 'objects', len(bpy.data.objects))
bpy.ops.wm.save_as_mainfile(filepath=r'.\art\source\3d\characters\tento_v3_concept_v31b.blend')
