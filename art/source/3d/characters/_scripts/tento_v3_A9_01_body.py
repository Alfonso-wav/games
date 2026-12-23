# Tento v3 concept v2 (A8b) — 01 body: lofted cylinder torso, hunched, hip drop, dorsal hump, long mobile snout.
# Run headless: blender -b --python this. Facing -Y, up +Z, +X = left of character (bad leg, splint).
import bpy, bmesh, math, time
exec(open(r'.\art\source\3d\characters\_scripts\tento_v3_lib.py', encoding='utf-8').read())
t0 = time.time()
bpy.ops.wm.read_factory_settings(use_empty=True)
bm = bmesh.new()
E = lambda c, r, **k: add_ell(bm, c, r, **k)
T = lambda p, r, **k: add_tube(bm, p, r, **k)

def loft(secs, n=48, pw=2.3, cap=4):
    """secs: (z, cx, cy, rx, ry, roll_deg). Horizontal-ish superelliptic sections stacked in z, capped with domes."""
    rings = []
    for (z, cx, cy, rx, ry, roll) in secs:
        r = math.radians(roll); N = Vector((math.cos(r), 0, -math.sin(r)))
        ring = []
        for k in range(n):
            a = 2 * math.pi * k / n
            ca, sa = math.cos(a), math.sin(a)
            ex = math.copysign(abs(ca) ** (2 / pw), ca) * rx
            ey = math.copysign(abs(sa) ** (2 / pw), sa) * ry
            ring.append(bm.verts.new(Vector((cx, cy, z)) + N * ex + Vector((0, ey, 0))))
        rings.append(ring)
    for a, b in zip(rings[:-1], rings[1:]):
        for k in range(n):
            bm.faces.new((a[k], a[(k + 1) % n], b[(k + 1) % n], b[k]))
    for ring, sgn, sec in ((rings[0], -1, secs[0]), (rings[-1], 1, secs[-1])):
        c = Vector((sec[1], sec[2], sec[0])) + Vector((0, 0, sgn * min(sec[3], sec[4]) * 0.55))
        ap = bm.verts.new(c)
        for k in range(n):
            bm.faces.new((ap, ring[k], ring[(k + 1) % n]) if sgn < 0 else (ap, ring[(k + 1) % n], ring[k]))

# ---- torso: compact cylinder, S-curved spine (pelvis drops left / trunk leans to the crutch side), hunch ----
# z, cx, cy, rx, ry, roll(+ lowers +x = left hip)
loft([
    (0.31, 0.05, 0.10, 0.10, 0.10, 11),
    (0.37, 0.05, 0.10, 0.19, 0.17, 11),
    (0.46, 0.05, 0.11, 0.245, 0.205, 11),
    (0.58, 0.01, 0.11, 0.255, 0.215, 6),
    (0.70, -0.03, 0.10, 0.27, 0.225, 0),
    (0.82, -0.05, 0.11, 0.30, 0.245, -3),
    (0.93, -0.08, 0.14, 0.32, 0.255, -7),
    (1.02, -0.05, 0.16, 0.28, 0.23, -4),
    (1.10, -0.03, 0.13, 0.17, 0.17, -3),
], n=56, pw=2.3)
E((0.02, 0.31, 0.40), (0.035, 0.05, 0.035))            # tail stub
# massive digger shoulders: deltoid + trapezius + pectoral masses (real mole: huge manubrium/pectoral)
E((0.37, -0.05, 0.93), (0.125, 0.115, 0.105))            # deltoid L (higher)
E((-0.39, -0.06, 0.885), (0.125, 0.115, 0.105))            # deltoid R (pressed down on crutch)
E((0.17, 0.10, 1.03), (0.19, 0.20, 0.10))              # trapezius L
E((-0.19, 0.11, 1.01), (0.19, 0.20, 0.10))             # trapezius R
E((0.12, -0.04, 0.80), (0.12, 0.05, 0.08))             # pectoral L
E((-0.13, -0.04, 0.79), (0.12, 0.05, 0.08))            # pectoral R
E((-0.05, 0.17, 0.97), (0.22, 0.16, 0.14))             # dorsal hump (hunch)
# head / snout, no neck, thrust forward and low. Long, tapered, mobile snout
T([(0,-0.06,0.99),(0,-0.24,0.975),(0,-0.43,0.94),(0,-0.59,0.915),(0,-0.72,0.895),(0,-0.82,0.893)], [0.15,0.165,0.118,0.07,0.042,0.03], sx=0.95, sz=0.86, n=44, per=14)
E((0,-0.815,0.893), (0.037,0.034,0.028))               # nose pad (Eimer organ disc)
E((0.05,-0.33,0.855), (0.035,0.09,0.035))                # jowl L
E((-0.05,-0.33,0.855), (0.035,0.09,0.035))               # jowl R
E((0,-0.28,0.86), (0.10,0.13,0.07))                    # throat
E((0,-0.20,1.06), (0.06,0.15,0.035))                   # crown ridge
# arms: short thick humerus, bony elbow, forearm flaring toward the spade
T([(0.34,-0.08,0.945),(0.47,-0.12,0.74),(0.51,-0.25,0.56)], [0.098,0.084,0.060], n=28, per=12)
E((0.485,-0.09,0.715), (0.075,0.08,0.075))             # elbow L
T([(-0.34,-0.09,0.90),(-0.47,-0.16,0.73),(-0.52,-0.32,0.62)], [0.098,0.084,0.060], n=28, per=12)
E((-0.48,-0.10,0.70), (0.075,0.08,0.075))              # elbow R
# spades (palm facing back/out, claws fan forward-down)
SP = {1: ((0.53,-0.33,0.47), (0.25,-0.35,-0.9), (0.55,0.8,0.15)),
      -1: ((-0.54,-0.42,0.56), (-0.2,-0.7,-0.6), (-0.55,0.8,0.1))}
for s, (c, yd, zn) in SP.items():
    E(c, (0.125, 0.11, 0.036), ydir=yd, znorm=zn, seg=40, rings=24)
    M = basis(yd, zn)
    for i in range(5):
        xi = (i - 2) * 0.042
        E(Vector(c) + M @ Vector((xi, 0.09 - abs(i-2)*0.008, 0)), (0.02, 0.02, 0.022), seg=16, rings=10)
# legs. LEFT (+x) rigid, thinner (atrophied), hip dropped, toe only. RIGHT (-x) bent, bearing weight
T([(0.17,0.08,0.455),(0.19,0.03,0.29)], [0.105,0.078], n=28, per=10)
T([(0.19,0.03,0.29),(0.205,-0.03,0.11)], [0.066,0.042], n=24, per=10)
T([(0.205,-0.025,0.085),(0.17,-0.215,0.032)], [0.05,0.04], sz=0.85, n=24, per=8)
T([(-0.17,0.08,0.47),(-0.18,-0.06,0.30)], [0.135,0.095], n=28, per=10)
T([(-0.18,-0.06,0.30),(-0.17,0.01,0.10)], [0.08,0.048], n=24, per=10)
T([(-0.17,0.00,0.075),(-0.17,-0.19,0.035)], [0.06,0.045], sz=0.85, n=24, per=8)
me = bpy.data.meshes.new('raw'); bm.to_mesh(me); bm.free()
ob = bpy.data.objects.new('Tento_body', me)
bpy.context.scene.collection.objects.link(ob)
bpy.context.view_layer.objects.active = ob; ob.select_set(True)
m = ob.modifiers.new('rm', 'REMESH')
m.mode = 'VOXEL'; m.voxel_size = 0.005; m.adaptivity = 0.0; m.use_smooth_shade = True
bpy.ops.object.modifier_apply(modifier='rm')
sm = ob.modifiers.new('sm', 'SMOOTH'); sm.factor = 0.5; sm.iterations = 10
bpy.ops.object.modifier_apply(modifier='sm')
bpy.ops.object.shade_smooth()
print('faces', len(ob.data.polygons), 'dims', tuple(round(x,3) for x in ob.dimensions), 'time', round(time.time()-t0,1))
bpy.ops.wm.save_as_mainfile(filepath=r'.\art\source\3d\characters\tento_v3_concept_v2.blend')
