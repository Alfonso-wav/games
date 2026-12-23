# Tento v3 concept — 02 anatomy detail, masks, props (claws, eyes, harness, tin tube, tag, splint, staff, whiskers)
import bpy, bmesh, math, random, time
import numpy as np
from mathutils import Vector, Matrix, noise, kdtree
exec(open(r'.\art\source\3d\characters\_scripts\tento_v3_lib.py', encoding='utf-8').read())
t0 = time.time()
random.seed(37)
bpy.ops.wm.open_mainfile(filepath=r'.\art\source\3d\characters\tento_v3_concept_v2.blend')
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

# ---------- SCULPT: anatomical displacement along normals (A8b) ----------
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
# crooked, mobile snout: slight lateral bend + droop (old break)
co[:,0] += 0.014*sstep(-0.55, -0.83, co[:,1])
x, y, z = co[:,0], co[:,1], co[:,2]
SPD = {1: ((0.53,-0.33,0.47), (0.25,-0.35,-0.9), (0.55,0.8,0.15)), -1: ((-0.54,-0.42,0.56), (-0.2,-0.7,-0.6), (-0.55,0.8,0.1))}
spades = np.zeros(nv, dtype=np.float32); palm = np.zeros(nv, dtype=np.float32); RELS = {}
for s, (c, yd, zn) in SPD.items():
    M = basis(yd, zn); Mi = np.array(M.inverted()); rel = (co - np.array(c)) @ Mi.T; RELS[s] = rel
    inside = (np.abs(rel[:,0]) < 0.14) & (rel[:,1] > -0.11) & (rel[:,1] < 0.125) & (np.abs(rel[:,2]) < 0.06)
    spades = np.maximum(spades, inside.astype(np.float32) * sstep(0.125, 0.07, np.sqrt((rel[:,0]/1.1)**2+rel[:,1]**2)))
    palm = np.maximum(palm, inside.astype(np.float32) * (rel[:,2] > 0.0) * 1.0)
lump = np.zeros(nv, dtype=np.float32); pore = np.zeros(nv, dtype=np.float32); n5 = np.zeros(nv, dtype=np.float32)
for i in range(nv):
    p = Vector(co[i])
    lump[i] = noise.noise(p*5.0) * 0.6 + noise.noise(p*13.0) * 0.3 + noise.noise(p*27.0) * 0.12
    pore[i] = noise.cell(p*95.0)
    n5[i] = noise.noise(p*4.0 + Vector((7, 3, 1)))
snout = sstep(-0.585, -0.70, y) * (z < 1.0)
sole = sstep(0.052, 0.040, z)
anat = np.zeros(nv, dtype=np.float32)
for sx in (1, -1):
    # shoulder girdle / digger musculature
    anat += 0.020*G((sx*0.41,-0.07,0.93),(0.13,0.13,0.13)) + 0.022*G((sx*0.16,0.12,1.03),(0.15,0.12,0.09))
    anat += 0.016*G((sx*0.22,0.25,0.90),(0.12,0.06,0.13)) + 0.014*Gseg((sx*0.07,0.25,0.98),(sx*0.34,0.21,0.935),0.014)   # scapula + spine of scapula
    anat += 0.012*G((sx*0.2,0.25,0.78),(0.10,0.06,0.10))                                                                   # infraspinatus
    anat += 0.012*G((sx*0.15,-0.12,0.78),(0.13,0.06,0.10))                                                                 # pectoral
    anat += 0.010*G((sx*0.27,0.12,0.66),(0.07,0.12,0.14))                                                                  # latissimus
    anat -= 0.016*G((sx*0.27,0.00,0.53),(0.06,0.16,0.07))                                                                  # sunken flank (old, lean)
    # ribs on the flanks
    anat += 0.0055*np.maximum(0, np.sin((z-0.55)*2*np.pi/0.048))**2 * G((sx*0.27,-0.02,0.67),(0.07,0.20,0.14))
    # skull: brow ridge, hollow cheek, sagging jowl
    anat += 0.013*G((sx*0.075,-0.435,0.975),(0.06,0.045,0.03)) - 0.008*G((sx*0.085,-0.50,0.90),(0.05,0.07,0.04)) + 0.010*G((sx*0.10,-0.34,0.84),(0.07,0.09,0.05))
# hips: left (bad) iliac crest juts, right thigh muscular, bony knee
anat += 0.018*G((0.27,0.07,0.46),(0.06,0.09,0.06)) + 0.012*G((-0.19,0.0,0.38),(0.07,0.10,0.11)) + 0.010*G((-0.18,-0.12,0.30),(0.05,0.04,0.05))
anat -= 0.008*G((0.19,0.03,0.30),(0.05,0.08,0.10))        # atrophied left thigh
# arms: triceps/biceps, forearm flexor mass, bony elbows
for sx, ey in ((1, 0.715), (-1, 0.70)):
    anat += 0.016*G((sx*0.45,-0.05,0.80),(0.07,0.09,0.09)) + 0.012*G((sx*0.50,-0.22,0.64),(0.065,0.10,0.07)) + 0.014*G((sx*0.49,-0.085,ey),(0.04,0.04,0.04))
# spine groove + vertebrae (dorsal hump)
cxs = np.interp(z, [0.4, 0.58, 0.8, 1.0, 1.1], [0.03, 0.0, -0.05, -0.06, -0.04])
back = sstep(0.10, 0.22, y) * sstep(0.45, 0.6, z) * (1 - sstep(1.0, 1.1, z))
anat += back*(-0.012*np.exp(-((x-cxs)/0.022)**2) + 0.0045*np.maximum(0, np.sin(z*2*np.pi/0.05))**2*np.exp(-((x-cxs)/0.012)**2))
# snout: deep transverse wrinkles, longitudinal grooves, Eimer papillae, nostrils, median line
ang = np.arctan2(z-0.893, x-0.012*sstep(-0.55,-0.83,y))
wave = np.sin((y*2*np.pi/0.0125) + lump*11.0 + n5*5.0 + np.sin(ang*3)*1.2) * (0.55 + 0.9*np.abs(np.sin(lump*13.0 + y*40)))
wr = snout * (0.0026*wave + 0.0016*np.sin(ang*9 + lump*3)*sstep(-0.66,-0.72,y) + 0.0013*pore*sstep(-0.70,-0.78,y))
nose_disp = np.zeros(nv, dtype=np.float32)
for sx in (1, -1):
    nose_disp -= 0.010*G((sx*0.017+0.014,-0.848,0.894),(0.0085,0.012,0.008)) - 0.0*0
    nose_disp += 0.003*G((sx*0.026+0.014,-0.835,0.899),(0.012,0.02,0.012))
    nose_disp -= 0.004*G((sx*0.095,-0.475,0.955),(0.028,0.028,0.028))     # eye socket
    nose_disp += 0.0035*G((sx*0.092,-0.472,0.998),(0.03,0.03,0.03))*0 
nose_disp -= 0.0045*np.exp(-((x-0.012*sstep(-0.55,-0.83,y))/0.008)**2) * snout * (z > 0.87)    # median groove
# eyelid bags (old, heavy)
for sx in (1, -1):
    anat += 0.006*G((sx*0.10,-0.468,0.945),(0.030,0.030,0.022))
crease = 0.0002*np.sin((y*2*np.pi/0.019)+lump*9.0+n5*6.0) * sstep(-0.40, -0.52, y) * sstep(-0.62, -0.55, y)*(z>0.9)
# scars: snout (xy-line on top face), thigh
ABx = np.array((0.06,-0.60)); Bx = np.array((-0.05,-0.745)); ab = Bx-ABx
t = np.clip(((co[:,:2]-ABx) @ ab)/(ab @ ab), 0, 1); dsn = np.linalg.norm(co[:,:2]-(ABx+t[:,None]*ab), axis=1)
scar_snout = np.exp(-(dsn/0.0042)**2) * (nm[:,2] > 0.25) * (z > 0.89)
scar_thigh = G((0.275,0.03,0.375),(0.016,0.014,0.032))
# spade: calluses, tendons, cracked horn
cr = np.zeros(nv, dtype=np.float32)
for i in np.nonzero(spades > 0.2)[0]:
    cr[i] = abs(noise.noise(Vector(co[i])*34.0))
crack = (1-np.clip(cr/0.06,0,1)) * spades
pads = np.zeros(nv, dtype=np.float32)
for s, rel in RELS.items():
    for i in range(5):
        xi = (i-2)*0.042
        pads += 0.007*np.exp(-(((rel[:,0]-xi)/0.019)**2 + ((rel[:,1]-0.055)/0.02)**2 + ((rel[:,2]-0.034)/0.02)**2))
    pads += 0.008*np.exp(-(((rel[:,0])/0.05)**2 + ((rel[:,1]+0.04)/0.045)**2 + ((rel[:,2]-0.034)/0.02)**2))
    pads += 0.005*np.exp(-(((rel[:,0]-0.0)/0.07)**2 + ((rel[:,1]-0.0)/0.06)**2 + ((rel[:,2]+0.034)/0.02)**2)) * 0.5   # back-of-hand tendon swell
disp = lump*0.0100*(1-spades*0.7) + anat*1.9 + wr + nose_disp + crease + scar_snout*0.0016 + scar_thigh*0.0016 + 0.0009*pore*sole + pads*spades - 0.003*crack
co2 = co + nm * disp[:,None]
co2[:,0] += 0.0   # (positions after bend)
me.vertices.foreach_set('co', co2.flatten()); me.update()
co = co2.copy(); x, y, z = co[:,0], co[:,1], co[:,2]
tree = BVHTree.FromObject(body, bpy.context.evaluated_depsgraph_get())

# ---------- HARNESS paths ----------
C = Vector((0, 0.03, 0.78))
band_ctrl = [(0.20,-0.02,1.12),(0.13,-0.26,0.92),(0.0,-0.32,0.76),(-0.14,-0.28,0.60),(-0.26,-0.10,0.50),
             (-0.26,0.16,0.52),(-0.14,0.26,0.66),(0.0,0.29,0.80),(0.12,0.30,0.95),(0.20,0.14,1.10)]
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
        if loc is None: continue
        pts.append(loc); nors.append(nor)
    return pts, nors
bp, bn = project_loop(closed_cr(band_ctrl, 8), C)
bm = strip(bp, bn, 0.05, closed=True, nsub=6)
harness = obj_from_bm('Tento_harness_band', bm); solid(harness, 0.012); smooth(harness)
# chest strap ring
ring = [Vector((math.cos(a)*0.6, math.sin(a)*0.6, 0)) + Vector((0, 0.03, 0.80)) for a in [2*math.pi*i/48 for i in range(48)]]
cp, cn = project_loop(ring, Vector((0, 0.03, 0.80)))
bm = strip(cp, cn, 0.04, closed=True, nsub=5, off=0.014)
chest = obj_from_bm('Tento_harness_chest', bm); solid(chest, 0.01); smooth(chest)
# iron ring on the back + buckle on chest
bmh = bmesh.new()
loc, nor = first_hit(Vector((0,0.03,0.80)), Vector((0,0.03+1,0.80)))
add_ell(bmh, loc + nor*0.02, (0.03, 0.006, 0.03), ydir=nor, znorm=(0,0,1), seg=24, rings=10)  # flat ring-ish disc (hollowed by material)
loc2, nor2 = first_hit(Vector((0,0.03,0.80)), Vector((0.12,-1,0.80)))
add_ell(bmh, loc2 + nor2*0.02, (0.022, 0.006, 0.026), ydir=nor2, znorm=(0,0,1), seg=20, rings=10)
iron = obj_from_bm('Tento_iron_fittings', bmh); smooth(iron)
harness_path = bp + cp
kd = kdtree.KDTree(len(harness_path))
for i, p in enumerate(harness_path): kd.insert(p, i)
kd.balance()

# ---------- ATTRIBUTES + HAIR GROUPS (after harness so rub mask exists) ----------
pink = np.clip(np.maximum(snout, sole*0.5), 0, 1)
d_h = np.empty(nv, dtype=np.float32)
for i in range(nv): d_h[i] = kd.find(Vector(co[i]))[2]
rub = np.exp(-(d_h/0.04)**2)
elbowR = G((-0.50,-0.02,0.73),(0.07,0.07,0.07))
scar = np.clip(np.maximum(scar_thigh, scar_snout), 0, 1)
bald = np.maximum.reduce([G((0.27,0.10,0.45),(0.07,0.08,0.08)), G((0.0,0.02,1.13),(0.05,0.07,0.03)), G((-0.04,0.27,0.99),(0.05,0.04,0.07)),
                          G((0.20,-0.20,0.72),(0.045,0.05,0.05)), G((-0.27,0.05,0.62),(0.05,0.09,0.06)), elbowR*0.9, G((0.49,-0.09,0.715),(0.05,0.05,0.05))])
for nme, arr in (('bald', bald), ('bare', pink), ('hand', spades), ('crack', crack), ('scar', scar), ('wr', np.clip(np.abs(wr)/0.0055, 0, 1) * snout), ('palm', palm), ('snout', snout), ('rub', rub), ('lump', (lump+0.5).clip(0,1))):
    a = me.attributes.new(nme, 'FLOAT', 'POINT'); a.data.foreach_set('value', arr.astype(np.float32))
# bald patches (mange / old rubs) + thinning
bald = np.maximum.reduce([G((0.27,0.10,0.45),(0.07,0.08,0.08)), G((0.0,0.02,1.13),(0.05,0.07,0.03)), G((-0.04,0.27,0.99),(0.05,0.04,0.07)),
                          G((0.20,-0.20,0.72),(0.045,0.05,0.05)), G((-0.27,0.05,0.62),(0.05,0.09,0.06)), elbowR*0.9, G((0.49,-0.09,0.715),(0.05,0.05,0.05))])
thin = 1 - 0.7*sstep(0.10, 0.28, n5)
dens = np.clip(1 - np.maximum.reduce([pink, spades*(0.82+0.18*palm), scar, rub*0.85, bald*0.95]), 0, 1) * thin
shin = (x > 0.12) & (z < 0.42) & (z > 0.07); dens = np.where(shin, dens*0.7, dens)
flen = np.clip((0.6 + 0.4*dens) * (1 - 0.45*spades), 0, 1)
# matted, dirt-caked clumps: lower body, forearms, belly
matt = np.clip(sstep(0.50, 0.7, n5*1.0 + 0.5*lump + 0.25) * (sstep(0.55, 0.25, z)*0.9 + 0.35*sstep(0.8, 0.5, z)*sstep(-0.1, -0.3, y)), 0, 1) * dens
guard = np.clip(G((0,-0.15,1.05),(0.28,0.22,0.18)) + G((0,-0.35,0.93),(0.2,0.2,0.12))*0.8 + G((0,0.05,0.97),(0.4,0.25,0.2))*0.8, 0, 1) * dens
for gname, arr in (('fur_dens', dens), ('fur_len', flen), ('guard_dens', guard), ('matt_dens', matt)):
    vg = body.vertex_groups.new(name=gname)
    q = np.round(np.clip(arr, 0, 1) * 20).astype(int)
    for lvl in range(1, 21):
        idx = np.nonzero(q == lvl)[0].tolist()
        if idx: vg.add(idx, lvl/20.0, 'REPLACE')
me.update()


# ---------- CLAWS ----------
claw_objs = []
def make_claw(name, base, ydir, znorm, xi, fan_deg, L, r0, rtip, curl=0.25, n=16):
    M = basis(ydir, znorm)
    a = math.radians(fan_deg)
    d = M @ Vector((math.sin(a), math.cos(a), 0)).normalized()
    up = M @ Vector((0, 0, 1))
    p0 = base; p1 = base + d*L*0.5 + up*L*curl*0.25; p2 = base + d*L + up*L*curl
    bmc = bmesh.new(); add_tube(bmc, [p0, p1, p2], [r0, (r0+rtip)*0.55, rtip], sx=1.0, sz=0.8, n=n, per=8, capk=0.6 if rtip > 0.004 else 1.4, cap_rings=3)
    ob = obj_from_bm(name, bmc)
    # rough tip / broken chip displacement
    for v in ob.data.vertices:
        w = (v.co - p0).length / max(L, 1e-4)
        v.co += Vector((noise.noise(v.co*160)*0.0008, noise.noise(v.co*160+Vector((3,1,2)))*0.0008, noise.noise(v.co*160+Vector((9,5,1)))*0.0008)) * (0.5 + w)
    a = ob.data.attributes.new('tipw', 'FLOAT', 'POINT')
    a.data.foreach_set('value', [min(1.0, max(0.0, (v.co - p0).length / max(L, 1e-4))) for v in ob.data.vertices])
    smooth(ob); claw_objs.append(ob); return ob
lens = [0.055, 0.072, 0.082, 0.074, 0.05]
for s, (c, yd, zn) in SPD.items():
    M = basis(yd, zn)
    for i in range(5):
        xi = (i-2) * 0.046
        base = Vector(c) + M @ Vector((xi, 0.098 - abs(i-2)*0.012, 0.0))
        L = lens[i] * (1.0 + random.uniform(-0.06, 0.06)); rt = 0.0018
        if s == -1 and i == 3: L = 0.03; rt = 0.0075      # broken claw (right hand)
        if s == 1 and i == 0: L = 0.038; rt = 0.004       # worn
        make_claw(('claw_R' if s == -1 else 'claw_L') + str(i), base, yd, zn, xi, (i-2)*13*(1 if s==1 else 1), L, 0.0125 if i not in (0,4) else 0.010, rt)
# foot claws
for (fx, fy, fz, dirv) in ((0.17,-0.21,0.032,(-0.12,-1,-0.05)), (-0.17,-0.19,0.035,(0,-1,-0.05))):
    for k in range(5):
        px = fx + (k-2)*0.017*(1 if True else 1)
        base = Vector((px, fy-0.025, fz - 0.002 + 0.0)); d = Vector(dirv).normalized()
        bmc = bmesh.new(); add_tube(bmc, [base, base + d*0.011, base + d*0.022 + Vector((0,0,-0.004))], [0.005, 0.0035, 0.0009], n=10, per=4, capk=1.2, cap_rings=2)
        o = obj_from_bm('claw_foot%d_%d' % (int(fx*100), k), bmc); smooth(o); claw_objs.append(o)

# ---------- EYES ----------
eye_objs = []; lid_bm = bmesh.new()
for sx in (1, -1):
    org = Vector((0, -0.465, 0.955)); d = Vector((sx*0.85, -0.12, 0.52)).normalized()
    loc, nor = first_hit(org, org + d)
    ec = loc - nor*0.0065
    bme = bmesh.new(); add_ell(bme, ec, (0.0125, 0.0125, 0.0125), ydir=nor, seg=32, rings=20)
    eo = obj_from_bm('eye_' + ('L' if sx == 1 else 'R'), bme); smooth(eo); eye_objs.append(eo)
    u = (Vector((0, 0, 1)) - nor*nor.z).normalized()   # up along surface
    closed = 1.0 if sx == 1 else 0.0
    add_ell(lid_bm, loc + u*(0.0070 - 0.0030*closed) + nor*0.0005, (0.0185, 0.0105, 0.0105), ydir=u, znorm=nor, seg=24, rings=14)
    add_ell(lid_bm, loc - u*(0.0072 - 0.0030*closed) + nor*0.0005, (0.0175, 0.0095, 0.0095), ydir=u, znorm=nor, seg=24, rings=14)
lids = obj_from_bm('eyelids', lid_bm); smooth(lids)

# ---------- TIN TUBE + FLAGS ----------
Bt = Vector((0.12, 0.42, 0.60)); Tt = Vector((-0.14, 0.47, 1.10))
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
# leather bands holding the tube
bands = []
for w in (0.22, 0.72):
    c = Bt + (Tt-Bt)*w; bmb = bmesh.new(); add_tube(bmb, [c - ax*0.018, c + ax*0.018], [0.0745, 0.0745], n=40, per=3, capk=0.02, cap_rings=1)
    bands.append(smooth(obj_from_bm('tube_band%d' % int(w*10), bmb)))
# flags: 4 rods with tattered red cloth and a dead pilot lamp
flag_objs = []; rod_bm = bmesh.new(); cloth_bm = bmesh.new(); lamp_bm = bmesh.new()
top = Tt + ax*0.01
for k in range(4):
    sp_ang = (k-1.5)*0.30
    dirv = (ax + Vector((math.sin(sp_ang)*0.8, -0.35 + random.uniform(-0.1,0.1), 0))).normalized()
    Lr = 0.19 + 0.04*k - 0.05*(k % 2)
    start = top + Vector((math.cos(k*1.7)*0.03, math.sin(k*1.7)*0.03*0.0 + 0, 0))
    end = start + dirv*Lr
    add_tube(rod_bm, [start - dirv*0.12, end], [0.0035, 0.0035], n=8, per=6, capk=0.8, cap_rings=2)
    add_ell(lamp_bm, end - dirv*0.012, (0.009, 0.014, 0.009), ydir=dirv, znorm=(0,1,0), seg=14, rings=8)
    # cloth: subdivided quad hanging from rod near the tip
    side = dirv.cross(Vector((0,1,0))).normalized(); upv = side.cross(dirv).normalized()
    w_, h_ = 0.085, 0.060
    nu, nv_ = 12, 8
    grid = []
    for i in range(nu+1):
        row = []
        for j in range(nv_+1):
            u = i/nu; v = j/nv_
            pos = end - dirv*(0.03 + u*w_) + side*(0.0) - Vector((0,0,1))*(v*h_*(1.0 + 0.3*u)) * 0.5
            pos += upv*0.0 + Vector((0, 1, 0))*(noise.noise(Vector((u*4, v*4, k*3.0)))*0.012 + 0.006*math.sin(u*9 + k))
            row.append(cloth_bm.verts.new(pos))
        grid.append(row)
    for i in range(nu):
        for j in range(nv_):
            # ragged lower/far edge: drop some faces
            if (j > nv_*0.55 and random.random() < 0.35*(i/nu+0.3)) or (i > nu*0.75 and random.random() < 0.45): continue
            cloth_bm.faces.new((grid[i][j], grid[i+1][j], grid[i+1][j+1], grid[i][j+1]))
rods = obj_from_bm('flag_rods', rod_bm); smooth(rods)
lamps = obj_from_bm('flag_lamps_dead', lamp_bm); smooth(lamps)
cloth = obj_from_bm('flag_cloth', cloth_bm)
cloth.modifiers.new('sol', 'SOLIDIFY').thickness = 0.0015
# ---------- TAG (cardboard + lead seal + twine) ----------
C2 = Vector((0, 0.0, 0.80))
tag_ctrl = [Vector(p) for p in ((0.20,-0.12,1.05),(0.13,-0.30,0.88),(0.06,-0.35,0.78),(0.0,-0.37,0.72),(-0.06,-0.35,0.78),(-0.13,-0.30,0.88),(-0.20,-0.12,1.05))]
tp, tn = [], []
for q in catmull(tag_ctrl, 6):
    loc, nor = first_hit(C2, q)
    if loc: tp.append(loc + nor*0.007); tn.append(nor)
twine = mesh_from_curve(curve_tube('twine', tp, 0.0022, 2))
loc, nor = first_hit(C2, Vector((0, -0.4, 0.66)))
tagc = loc + nor*0.022
bmg = bmesh.new()
add_ell(bmg, tagc + Vector((0,0,-0.01)), (0.05, 0.0035, 0.032), ydir=nor, znorm=(0,0,1), seg=16, rings=8)
tagcard = obj_from_bm('tag_card', bmg)
# squared card: flatten ellipsoid into a box-ish by clamping
for v in tagcard.data.vertices:
    v.co.x = max(min(v.co.x, tagc.x+0.05), tagc.x-0.05)
bml = bmesh.new(); add_tube(bml, [tagc + Vector((0,-0.0025,0.032)), tagc + Vector((0,-0.0025,0.043))], [0.0085, 0.0085], sx=1.0, sz=0.55, n=20, per=2, capk=0.1, cap_rings=1)
seal = obj_from_bm('tag_lead_seal', bml); smooth(seal); smooth(tagcard)

# ---------- SPLINT (left leg) ----------
A0 = Vector((0.17, 0.08, 0.47)); A1 = Vector((0.205, -0.03, 0.11))
def axis_at(z):
    t = (A0.z - z)/(A0.z - A1.z); return A0.lerp(A1, t)
tree_body = tree
def leg_hit(z, ang_deg):
    a = math.radians(ang_deg); c = axis_at(z)
    d = Vector((math.cos(a), math.sin(a), 0))
    loc, nor, i, dist = tree.ray_cast(c, d, 0.4)
    return loc, nor
rod_objs = []
for ang in (0, 180):
    pts = []
    for z_ in np.linspace(0.40, 0.085, 12):
        loc, nor = leg_hit(float(z_), ang)
        if loc: pts.append(loc + nor*0.011)
    pts[0] = pts[0] + Vector((0.0, 0, 0.0))
    if ang == 180: pts.append(pts[-1] + Vector((-0.012, -0.018, -0.002)))   # bent-out wire end at ankle
    else: pts[0] = pts[0] + Vector((0.0, 0.01, 0.03))
    rod_objs.append(mesh_from_curve(curve_tube('splint_rod%d' % ang, pts, 0.0095, 4)))
ties = []; rag_bm = bmesh.new(); cable_pts = None
tie_z = [0.375, 0.285, 0.2, 0.125]
for ti, z_ in enumerate(tie_z):
    pts, nors = [], []
    for k in range(32):
        a = 360.0*k/32; loc, nor = leg_hit(z_ + 0.012*math.sin(math.radians(a)*2), a)
        if loc: pts.append(loc); nors.append(nor)
    if ti == 2:   # electric cable, 3 turns spiral
        sp = []
        for k in range(0, 96):
            a = 360.0*k/32; zz = z_ - 0.02 + 0.04*k/96
            loc, nor = leg_hit(zz, a)
            if loc: sp.append(loc + nor*0.007)
        cable = mesh_from_curve(curve_tube('splint_cable', sp, 0.0048, 3))
        # exposed copper end
        cu_end = mesh_from_curve(curve_tube('splint_copper', [sp[-1], sp[-1] + Vector((0.01, -0.012, 0.012)), sp[-1] + Vector((0.02, -0.02, 0.03))], 0.0016, 2))
    else:
        b = strip(pts, nors, 0.034 + 0.006*ti, closed=True, nsub=3, off=0.007, jitter=0.12)
        for v in b.verts: v.co += Vector((noise.noise(v.co*60)*0.0015, noise.noise(v.co*60+Vector((5,4,3)))*0.0015, 0))
        bm_me = bpy.data.meshes.new('rag%d' % ti); b.to_mesh(bm_me); b.free()
        o = bpy.data.objects.new('splint_rag%d' % ti, bm_me); col.objects.link(o); solid(o, 0.006); smooth(o); ties.append(o)
        # dangling tail strip
        i0 = 0; tpos = pts[0] + nors[0]*0.012
        bt = bmesh.new()
        r0 = [bt.verts.new(tpos + Vector((-0.008 + 0.016*j, 0, 0))) for j in range(2)]
        prev = r0
        for s in range(1, 7):
            sag = Vector((0.004*s + noise.noise(Vector((s, ti, 1)))*0.006, -0.006*s, -0.012*s))
            row = [bt.verts.new(tpos + sag + Vector((-0.008 + 0.016*j, 0, 0))) for j in range(2)]
            bt.faces.new((prev[0], prev[1], row[1], row[0])); prev = row
        o2 = obj_from_bm('splint_ragtail%d' % ti, bt); solid(o2, 0.004); ties.append(o2)
# twisted fine wire between rags
wp = []
for k in range(0, 70):
    a = 360.0*k/10.0; zz = 0.335 - 0.03*k/70.0
    loc, nor = leg_hit(zz, a)
    if loc: wp.append(loc + nor*0.0125)
wire = mesh_from_curve(curve_tube('splint_wire', wp, 0.0022, 2))

# ---------- STAFF (corrugated rebar, 1.15 m) ----------
d = Vector((0.06, 0.14, 1.0)).normalized(); G = Vector((-0.60, -0.60, 0.0))
Ttop = G + d*1.15
bms = bmesh.new(); add_tube(bms, [G, Ttop], [0.0175, 0.0175], n=24, per=230, capk=0.5, cap_rings=3)
staff = obj_from_bm('staff_rebar', bms)
for v in staff.data.vertices:
    w = (v.co - G).dot(d)
    radial = (v.co - (G + d*w)); rl = radial.length
    if rl < 1e-6: continue
    rib = 0.0016*max(0, math.sin(w*2*math.pi/0.022))**2 + 0.0008*(math.cos(math.atan2(radial.y, radial.x)*2) if False else 0)
    pointy = max(0.0, 1.0 - w/0.09)       # sharpened tip
    scale = (1.0 - 0.8*pointy**1.5)
    v.co = (G + d*w) + radial.normalized()*((rl + rib + noise.noise(v.co*55)*0.0004) * scale)
smooth(staff)
# tape + rag grip 0.38..0.68 above tip
bmw = bmesh.new(); add_tube(bmw, [G + d*0.40, G + d*0.68], [0.0215, 0.0215], n=28, per=40, capk=0.05, cap_rings=1)
grip = obj_from_bm('staff_tape', bmw)
for v in grip.data.vertices:
    w = (v.co - G).dot(d); radial = v.co - (G + d*w)
    v.co += radial.normalized()*(0.0018*math.sin(w*2*math.pi/0.012) + noise.noise(v.co*40)*0.0012)
smooth(grip)
# ---------- SOIL CLODS stuck in the spades ----------
soil_bm = bmesh.new()
for s_, (c, yd, zn) in SPD.items():
    M = basis(yd, zn)
    for k in range(22):
        rx_ = random.uniform(-0.115, 0.115); ry_ = random.uniform(-0.09, 0.105); side = random.choice((-1, 1))
        if k < 6: ry_ = random.uniform(0.08, 0.10); rx_ = (k - 2.5) * 0.034        # packed between the claws
        r = random.uniform(0.005, 0.013) * (1.3 if k < 6 else 1.0)
        res = bmesh.ops.create_icosphere(soil_bm, subdivisions=2, radius=1.0)
        cen = Vector(c) + M @ Vector((rx_, ry_, side*0.034))
        sc_ = Vector((random.uniform(0.8, 1.3), random.uniform(0.8, 1.3), random.uniform(0.5, 0.9)))
        for v in res['verts']:
            q = Vector((v.co.x*sc_.x, v.co.y*sc_.y, v.co.z*sc_.z))
            q = q * (1 + noise.noise(v.co*3 + cen*40)*0.45)
            v.co = cen + M @ (q * r)
soil = obj_from_bm('soil_clods', soil_bm); smooth(soil)
# ---------- WHISKERS ----------
whisk = []
for sx in (1, -1):
    for row in range(2):
        for k in range(4):
            y0 = -0.775 - row*0.016 - k*0.003
            org = Vector((0.014, y0, 0.892 + row*0.010))
            dirp = Vector((sx*(0.9 - 0.06*k), -0.1 + 0.08*k, 0.1 + (0.1 if row==0 else 0.35)*(1.0-0.0)))
            loc, nor = first_hit(org, org + dirp)
            if not loc: continue
            L = random.uniform(0.085, 0.12)
            broken = (sx == -1 and row == 0 and k == 1)
            if broken: L = 0.032
            side = Vector((sx, 0, 0)); out = (nor*0.5 + Vector((sx*0.7, -0.35, 0.1 if row else -0.05))).normalized()
            pts = [loc - nor*0.002, loc + out*L*0.35 + Vector((0,0,0.004)), loc + out*L*0.7 + Vector((0,-0.008,-0.002)) + Vector((0,0,-0.01)), loc + out*L + Vector((0,-0.012,-0.02))]
            if broken: pts = pts[:2] + [pts[1] + out*0.006 + Vector((0,0.002,-0.003))]
            whisk.append(mesh_from_curve(curve_tube('whisker_%d_%d_%d' % (sx, row, k), pts, 0.00075, 2)))
print('done', round(time.time()-t0, 1), 'objects', len(bpy.data.objects))
bpy.ops.wm.save_as_mainfile(filepath=r'.\art\source\3d\characters\tento_v3_concept_v2.blend')
