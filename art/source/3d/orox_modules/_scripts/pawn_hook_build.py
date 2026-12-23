# T-273.1 pawn_hook: gancho con lata de hojalata, chip dentro, etiqueta 0417. Blender -b, metros.
# Origen = punto de enganche del cable (arriba del grillete). Cuelga hacia -Z.
import bpy, bmesh, math, os, random
import numpy as np
from mathutils import Vector, Matrix

ROOT = "./art/source/3d/orox_modules"
TEX = ROOT + "/textures"
os.makedirs(TEX, exist_ok=True)
random.seed(273); np.random.seed(273)

# regiones del atlas (u0,u1,v0,v1)
REG = {"tin": (0, .5, .5, 1), "iron": (.5, 1, .5, 1), "cable": (0, .5, .25, .5), "card": (.5, 1, .25, .5),
       "tag": (0, .25, 0, .25), "rust": (.25, .5, 0, .25), "dark": (.5, 1, 0, .25)}

bpy.ops.wm.read_factory_settings(use_empty=True)
bm = bmesh.new()
uvl = bm.loops.layers.uv.new("UVMap")
dvl = bm.verts.layers.deform.new()
GROUPS = {"hook_root": 0, "can_lid": 1}
COUNT = {}

def reg_uv(reg, u, v):
    u0, u1, v0, v1 = REG[reg]; m = 0.004
    return (u0 + m + (u1 - u0 - 2 * m) * u, v0 + m + (v1 - v0 - 2 * m) * v)

def tri_count(faces): return sum(len(f.verts) - 2 for f in faces)

class Part:
    def __init__(self, name): self.name = name; self.f0 = set(bm.faces); self.v0 = set(bm.verts)
    def done(self, group="hook_root"):
        fs = [f for f in bm.faces if f not in self.f0]
        vs = [v for v in bm.verts if v not in self.v0]
        for v in vs: v[dvl][GROUPS[group]] = 1.0
        COUNT[self.name] = COUNT.get(self.name, 0) + tri_count(fs)
        return vs

def frames(pts):
    out = []; prevN = None
    for i, p in enumerate(pts):
        a = pts[max(i - 1, 0)]; b = pts[min(i + 1, len(pts) - 1)]
        T = (b - a).normalized()
        if prevN is None:
            U = Vector((0, 1, 0)) if abs(T.y) < .9 else Vector((1, 0, 0))
            N = U.cross(T).normalized()
        else:
            N = (prevN - T * prevN.dot(T)).normalized()
        B = T.cross(N); prevN = N; out.append((T, N, B))
    return out

def tube(pts, radii, sides, reg, caps=(True, True), closed=False, v_scale=1.0):
    pts = [Vector(p) for p in pts]
    if isinstance(radii, (int, float)): radii = [radii] * len(pts)
    fr = frames(pts); rings = []
    for p, (T, N, B), r in zip(pts, fr, radii):
        rings.append([bm.verts.new(p + r * (math.cos(2 * math.pi * k / sides) * N + math.sin(2 * math.pi * k / sides) * B)) for k in range(sides)])
    nseg = len(pts) - 1 + (1 if closed else 0)
    for i in range(nseg):
        a = rings[i]; b = rings[(i + 1) % len(rings)]
        for k in range(sides):
            k2 = (k + 1) % sides
            try: f = bm.faces.new((a[k], a[k2], b[k2], b[k]))
            except ValueError: continue
            ua = abs(2 * k / sides - 1); ub = abs(2 * (k + 1) / sides - 1)
            v0 = (i / nseg) * v_scale % 1.0; v1 = ((i + 1) / nseg) * v_scale % 1.0
            if v1 < v0: v1 = v0 + (1 / nseg) * v_scale
            for l, (u, v) in zip(f.loops, [(ua, v0), (ub, v0), (ub, v1), (ua, v1)]):
                l[uvl].uv = reg_uv(reg, u, v)
    if not closed:
        for flag, ring, flip in ((caps[0], rings[0], True), (caps[1], rings[-1], False)):
            if not flag: continue
            f = bm.faces.new(list(reversed(ring)) if flip else ring)
            for k, l in enumerate(f.loops):
                a = 2 * math.pi * k / sides
                l[uvl].uv = reg_uv(reg, .5 + .45 * math.cos(a), .5 + .45 * math.sin(a))

def lathe(prof, sides, reg, cx=0, cy=0, vv=(0, 1)):
    rings = []
    for r, z in prof:
        if r < 1e-9: rings.append(bm.verts.new((cx, cy, z)))
        else: rings.append([bm.verts.new((cx + r * math.cos(2 * math.pi * k / sides), cy + r * math.sin(2 * math.pi * k / sides), z)) for k in range(sides)])
    n = len(prof) - 1
    for i in range(n):
        a, b = rings[i], rings[i + 1]
        va = vv[0] + (vv[1] - vv[0]) * i / n; vb = vv[0] + (vv[1] - vv[0]) * (i + 1) / n
        for k in range(sides):
            k2 = (k + 1) % sides
            ua = abs(2 * k / sides - 1); ub = abs(2 * (k + 1) / sides - 1)
            if isinstance(a, list) and isinstance(b, list): vs, uvs = (a[k], b[k], b[k2], a[k2]), [(ua, va), (ua, vb), (ub, vb), (ub, va)]
            elif isinstance(a, list): vs, uvs = (a[k], b, a[k2]), [(ua, va), (.5, vb), (ub, va)]
            else: vs, uvs = (a, b[k2], b[k]), [(.5, va), (ub, vb), (ua, vb)]
            try: f = bm.faces.new(vs)
            except ValueError: continue
            for l, (u, v) in zip(f.loops, uvs): l[uvl].uv = reg_uv(reg, u, v)
    return

def box(x0, x1, y0, y1, z0, z1, reg):
    vs = [bm.verts.new((x, y, z)) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]
    idx = lambda i, j, k: vs[i * 4 + j * 2 + k]
    quads = [((0, 0, 0), (0, 1, 0), (0, 1, 1), (0, 0, 1)), ((1, 0, 0), (1, 0, 1), (1, 1, 1), (1, 1, 0)),
             ((0, 0, 0), (0, 0, 1), (1, 0, 1), (1, 0, 0)), ((0, 1, 0), (1, 1, 0), (1, 1, 1), (0, 1, 1)),
             ((0, 0, 0), (1, 0, 0), (1, 1, 0), (0, 1, 0)), ((0, 0, 1), (0, 1, 1), (1, 1, 1), (1, 0, 1))]
    for q in quads:
        f = bm.faces.new([idx(*c) for c in q])
        for l, (u, v) in zip(f.loops, [(0, 0), (1, 0), (1, 1), (0, 1)]): l[uvl].uv = reg_uv(reg, u, v)
    return vs

def arc(c, r, a0, a1, n, plane="xz"):
    out = []
    for i in range(n + 1):
        a = math.radians(a0 + (a1 - a0) * i / n)
        out.append(Vector((c[0] + r * math.cos(a), c[1], c[2] + r * math.sin(a))))
    return out

# ---------------- cable (160 tris objetivo)
p = Part("cable")
cab = [(0.0035 * math.sin(i * .9), 0.002 * math.sin(i * .5), 0.14 - 0.14 * i / 9) for i in range(10)]
cab[-1] = (0, 0, 0)
tube(cab, 0.0042, 8, "cable", caps=(True, False)); p.done()

# ---------------- grillete (180)
p = Part("grillete")
bow = [(-0.016, 0, -0.004), (-0.016, 0, -0.022)] + [tuple(v) for v in arc((0, 0, -0.022), 0.016, 180, 360, 6)][1:-1] + [(0.016, 0, -0.022), (0.016, 0, -0.004)]
tube(bow, 0.0028, 6, "iron")
tube([(-0.021, 0, -0.004), (0.021, 0, -0.004)], 0.0036, 8, "iron")
p.done()

# ---------------- gancho (520): ojo + vastago + J + pestillo roto
p = Part("gancho")
eye = arc((0, 0, -0.034), 0.0065, 0, 360, 8)[:-1]
tube(eye, 0.0026, 6, "iron", closed=True)
shank = [(0, 0, -0.0405), (-0.004, 0, -0.05), (-0.011, 0, -0.062), (-0.014, 0, -0.075), (-0.014, 0, -0.09)]
jarc = [tuple(v) for v in arc((0, 0, -0.09), 0.014, 180, 380, 9)][1:]
path = shank + jarc
rad = [0.0033] * len(shank) + [0.0033 - 0.0011 * i / len(jarc) for i in range(len(jarc))]
tube(path, rad, 8, "iron")
p.done()
p = Part("pestillo")
# boss de pivote en el vastago y pestillo partido (muñon + fragmento colgando)
tube([(-0.0185, 0.0035, -0.088), (-0.0185, 0.0085, -0.088)], 0.0032, 8, "rust")
tube([(-0.0185, 0.0085, -0.088), (-0.012, 0.0095, -0.083), (-0.004, 0.0095, -0.079)], 0.0014, 6, "rust")
tube([(0.011, 0.0035, -0.078), (0.0125, 0.0035, -0.085), (0.0112, 0.0042, -0.093)], 0.0012, 5, "rust")
p.done()

# ---------------- lata (400 con tapa y cama)
CAN_TOP, CAN_BOT, R = -0.20, -0.30, 0.0375
p = Part("lata_cuerpo")
prof = [(0, CAN_BOT), (R, CAN_BOT), (R, -0.272), (R + .0012, -0.270), (R + .0012, -0.264), (R, -0.262), (R, CAN_TOP),
        (R + .0015, CAN_TOP), (R + .0015, CAN_TOP + .002), (R - .0022, CAN_TOP + .002), (R - .0022, -0.236), (0, -0.236)]
lathe(prof, 14, "tin"); p.done()
p = Part("lata_cama"); box(-0.033, 0.033, -0.017, 0.017, -0.236, -0.222, "card"); p.done()
p = Part("lata_asa")
for s in (-1, 1): tube([(s * R, 0, -0.215), (s * (R + 0.0055), 0, -0.215)], 0.0028, 6, "iron")
bail = [(-R - .004, 0, -0.215), (-0.032, 0, -0.17), (-0.022, 0, -0.125), (-0.01, 0, -0.103), (0, 0, -0.097), (0.01, 0, -0.103), (0.022, 0, -0.125), (0.032, 0, -0.17), (R + .004, 0, -0.215)]
tube(bail, 0.0013, 4, "iron"); p.done()
p = Part("lata_tapa")
lathe([(0, 0.0), (R - .0004, 0.0), (R + .0006, .0022), (R - .002, .0022)], 14, "tin")
lathe([(R - .002, .0022), (R - .004, .0022), (0, .0022)], 14, "tin")
lid_faces = [v for v in bm.verts if v not in p.v0]
M = Matrix.Translation((0, R, CAN_TOP)) @ Matrix.Rotation(-math.radians(110), 4, "X") @ Matrix.Translation((0, -R, 0))
# la tapa se construyo centrada en el origen: moverla a su sitio de lata (centro en 0,0,CAN_TOP) y girarla sobre la bisagra trasera
for v in lid_faces: v.co = M @ (v.co + Vector((0, 0, 0)))
p.done("can_lid")

# ---------------- etiqueta 0417
p = Part("etiqueta")
ang = math.radians(8)
ctr = Vector((0.050, -0.050, -0.222))
plate = box(-0.018, 0.018, -0.0006, 0.0006, -0.012, 0.012, "tag")
# UV planar sobre la cara frontal (-Y): usar x,z
for f in bm.faces:
    if f in p.f0: continue
    for l in f.loops:
        co = l.vert.co
        if abs(f.normal.y) > .5: l[uvl].uv = reg_uv("tag", (co.x + .018) / .036, (co.z + .012) / .024)
Rz = Matrix.Rotation(ang, 4, "Z")
for v in [v for v in bm.verts if v not in p.v0]: v.co = ctr + Rz @ v.co
thread = [Vector((R + .0045, 0, -0.215)), Vector((0.0445, -0.022, -0.207)), Vector((0.0485, -0.040, -0.204)), ctr + Rz @ Vector((-0.0145, 0, 0.0075)), ctr + Rz @ Vector((-0.0145, 0, 0.0045)),
          ctr + Rz @ Vector((-0.0165, 0, 0.0035))]
tube(thread, 0.0009, 4, "cable"); p.done()

bm.normal_update()
tot = 0
for k, v in COUNT.items(): print("PART", k, v); tot += v
print("TOTAL_TRIS", tot)

me = bpy.data.meshes.new("pawn_hook"); bm.to_mesh(me)
ob = bpy.data.objects.new("pawn_hook", me); bpy.context.collection.objects.link(ob)
for n in GROUPS: ob.vertex_groups.new(name=n)
for v in me.vertices:
    pass
# transferir pesos desde bmesh
bm.verts.index_update()
for v in bm.verts:
    for gi, w in v[dvl].items(): ob.vertex_groups[gi].add([v.index], w, "REPLACE")
# triangular para contar de verdad
bm2 = bmesh.new(); bm2.from_mesh(me); print("MESH_TRIS", sum(len(f.verts) - 2 for f in bm2.faces)); bm2.free()
for pl in me.polygons: pl.use_smooth = True

# ---------------- esqueleto
arm_d = bpy.data.armatures.new("pawn_hook_rig"); arm = bpy.data.objects.new("pawn_hook_rig", arm_d)
bpy.context.collection.objects.link(arm); bpy.context.view_layer.objects.active = arm
bpy.ops.object.mode_set(mode="EDIT")
def bone(name, h, t, parent=None):
    b = arm_d.edit_bones.new(name); b.head = h; b.tail = t
    if parent: b.parent = arm_d.edit_bones[parent]
    return b
bone("hook_root", (0, 0, 0), (0, 0, -0.03))
bone("hook_chip_slot", (0, 0, -0.21), (0, -0.02, -0.21), "hook_root")
bone("can_lid", (0, R, CAN_TOP), (0.02, R, CAN_TOP), "hook_root")
bpy.ops.object.mode_set(mode="OBJECT")
ob.parent = arm
mod = ob.modifiers.new("Armature", "ARMATURE"); mod.object = arm

# ---------------- atlas 512
def blur(a, k=5):
    for ax in (0, 1):
        s = np.zeros_like(a)
        for d in range(-k, k + 1): s += np.roll(a, d, ax)
        a = s / (2 * k + 1)
    return a
def noise(sc):
    n = np.random.rand(512 // sc + 2, 512 // sc + 2).astype(np.float32)
    n = np.kron(n, np.ones((sc, sc), np.float32))[:512, :512]
    return blur(n, max(2, sc // 2))
def S(c): return np.array(c, np.float32) / 255
alb = np.zeros((512, 512, 3), np.float32); h = np.zeros((512, 512), np.float32)
rough = np.full((512, 512), .7, np.float32); met = np.zeros((512, 512), np.float32)
ao = np.ones((512, 512), np.float32)
def sl(r):
    u0, u1, v0, v1 = REG[r]; return slice(int(v0 * 512), int(v1 * 512)), slice(int(u0 * 512), int(u1 * 512))
def fill(r, base, rustc=None, rustamt=.4, met_v=0., rough_v=.7, dirt=.35):
    s = sl(r); hh, ww = (s[0].stop - s[0].start), (s[1].stop - s[1].start)
    n1 = noise(32)[:hh, :ww]; n2 = noise(8)[:hh, :ww]; n3 = np.random.rand(hh, ww).astype(np.float32)
    col = S(base)[None, None, :] * (.75 + .5 * n1[..., None]) * (.9 + .2 * n3[..., None])
    if rustc is not None:
        m = np.clip((n1 * 1.6 + n2 * .6 - 1.05) * 4 + rustamt, 0, 1)[..., None]
        col = col * (1 - m) + S(rustc)[None, None, :] * (.7 + .5 * n2[..., None]) * m
        rough[s] = np.where(m[..., 0] > .5, .85, rough_v)
    else: rough[s] = rough_v
    gr = np.clip((1 - n2) * dirt, 0, 1)[..., None]
    col = col * (1 - gr * .55)
    alb[s] = col; h[s] = n2 * .5 + n3 * .1; met[s] = met_v
    # rayas de rozadura
    for _ in range(14):
        y = random.randrange(hh); x = random.randrange(ww); L = random.randrange(10, 60)
        for i in range(L):
            xx = min(ww - 1, x + i); yy = min(hh - 1, y + int(i * .15))
            alb[s][yy, xx] = alb[s][yy, xx] * .6; h[s][yy, xx] -= .3
fill("tin", (96, 95, 89), (107, 58, 31), .35, .55, .62, .5)
fill("iron", (80, 83, 87), (107, 58, 31), .3, .6, .58, .4)
fill("cable", (30, 29, 27), None, 0, 0, .8, .3)
fill("card", (108, 86, 60), None, 0, 0, .9, .5)
fill("rust", (84, 60, 42), (107, 58, 31), .7, .3, .8, .5)
fill("dark", (34, 33, 32), (107, 58, 31), .15, .4, .7, .3)
# etiqueta: papel sucio + 0417
fill("tag", (163, 146, 116), None, 0, 0, .9, .6)
alb[sl("tag")] *= .62  # sucio, sin reflejos fuertes
F = {"0": ["01110", "10001", "10011", "10101", "11001", "10001", "01110"], "4": ["00010", "00110", "01010", "10010", "11111", "00010", "00010"],
     "1": ["00100", "01100", "00100", "00100", "00100", "00100", "01110"], "7": ["11111", "00001", "00010", "00100", "01000", "01000", "01000"]}
sy, sx = sl("tag"); x0 = sx.start + 8; y0 = sy.start + 40
for ci, ch in enumerate("0417"):
    for r_, row in enumerate(F[ch]):
        for c_, v in enumerate(row):
            if v == "1":
                ys = y0 + (6 - r_) * 7; xs = x0 + ci * 27 + c_ * 4
                alb[ys:ys + 7, xs:xs + 4] = S((38, 34, 30)); h[ys:ys + 7, xs:xs + 4] -= .25
alb[sy.start + 6:sy.start + 14, sx.start + 6:sx.start + 12] = S((20, 20, 20))
alb = np.clip(alb, 0, 1)
k = 3.0
dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * k; dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * k
n = np.dstack([-dx, -dy, np.ones_like(h)]); n /= np.linalg.norm(n, axis=2, keepdims=True); nrm = n * .5 + .5
orm = np.dstack([ao, np.clip(rough, .55, 1), met])

def mkimg(name, arr, cs):
    print("MK", name, float(arr.mean()))
    img = bpy.data.images.new(name, 512, 512, alpha=False, float_buffer=True)
    img.colorspace_settings.name = cs
    rgba = np.dstack([arr, np.ones(arr.shape[:2], np.float32)])
    img.pixels = rgba.astype(np.float32).ravel().tolist(); img.update()
    p_ = f"{TEX}/{name}.png"; img.filepath_raw = p_; img.file_format = "PNG"; img.save(); img.pack()
    return img
imgs = [mkimg("pawn_hook_albedo", alb, "sRGB"), mkimg("pawn_hook_normal", nrm, "Non-Color"), mkimg("pawn_hook_orm", orm, "Non-Color")]
m = bpy.data.materials.new("ms_orox_module_hook"); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
out = nt.nodes.new("ShaderNodeOutputMaterial"); b = nt.nodes.new("ShaderNodeBsdfPrincipled"); nt.links.new(b.outputs[0], out.inputs[0])
ta, tn, to = [nt.nodes.new("ShaderNodeTexImage") for _ in range(3)]
for t, i in zip((ta, tn, to), imgs): t.image = i
nm = nt.nodes.new("ShaderNodeNormalMap"); sp = nt.nodes.new("ShaderNodeSeparateColor")
nt.links.new(ta.outputs[0], b.inputs["Base Color"]); nt.links.new(tn.outputs[0], nm.inputs["Color"]); nt.links.new(nm.outputs[0], b.inputs["Normal"])
nt.links.new(to.outputs[0], sp.inputs[0]); nt.links.new(sp.outputs[1], b.inputs["Roughness"]); nt.links.new(sp.outputs[2], b.inputs["Metallic"])
ob.data.materials.append(m)
bb = [v.co for v in me.vertices]
print("MEAS bbox_m", [round(max(v[i] for v in bb) - min(v[i] for v in bb), 4) for i in range(3)], "zmin", round(min(v.z for v in bb), 4), "zmax", round(max(v.z for v in bb), 4))
bpy.ops.wm.save_as_mainfile(filepath=ROOT + "/pawn_hook.blend")
