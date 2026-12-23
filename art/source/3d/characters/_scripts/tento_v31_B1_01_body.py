# Tento v3 concept v3 (A8e) — 01 body: fusiform barrel torso, wedge skull, short arms with flat spades, flat narrow feet. 1.40 m.
# Run headless: blender -b --python this. Facing -Y, up +Z, +X = left of character (bad leg, splint). Env VOX=0.008 for quick previews.
import bpy, bmesh, math, time, os
D = r'.\art\source\3d\characters\_scripts'
exec(open(D + r'\tento_v3_lib.py', encoding='utf-8').read())
exec(open(D + r'\tento_v31_B1_geo.py', encoding='utf-8').read())
t0 = time.time()
bpy.ops.wm.read_factory_settings(use_empty=True)
bm = bmesh.new()
E = lambda c, r, **k: add_ell(bm, c, r, **k)
T = lambda p, r, **k: add_tube(bm, p, r, **k)

def loft(secs, n=56, pw=2.3):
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

loft(TORSO)
E((0.03, 0.36, 0.40), (0.035, 0.05, 0.035))                      # tail stub (small, do not fatten)
# chest barrel mass and shoulder slope flowing into the skull (no deltoids, no pecs: the strength is volume)
E((-0.03, -0.05, 0.98), (0.30, 0.25, 0.14))                        # chest barrel
E((0.17, 0.02, 1.01), (0.14, 0.19, 0.06)); E((-0.25, 0.02, 1.01), (0.14, 0.19, 0.06))   # shoulder slope into the nape
E((-0.03, 0.12, 1.22), (0.13, 0.16, 0.13))                        # dorsal hump
# wedge skull + snout
T(HEAD_PTS, HEAD_R, sx=HEAD_SX, sz=HEAD_SZ, n=44, per=14)
E(NOSE_C, (0.037, 0.034, 0.028))                                  # nose pad (Eimer organ disc)
E((0, -0.26, 1.02), (0.09, 0.15, 0.06))                          # throat: heavy, continuous with chest
# arms: almost no arm on view; humerus inside the body, short forearm stub into the flat spade
SP = SPD
for s, (c, yd, zn) in SP.items():
    c = Vector(c); y = Vector(yd).normalized()
    T(ARM_PTS[s] + [tuple(c - y * 0.045)], [0.095, 0.082, 0.064], n=28, per=12)
    E(c, PLATE, ydir=yd, znorm=zn, seg=40, rings=24)
    M = basis(yd, zn)
    for i in range(5):
        xi = (i - 2) * 0.042
        E(Vector(c) + M @ Vector((xi, 0.056 - abs(i - 2) * 0.004, 0)), (0.021, 0.026, 0.020), seg=16, rings=10)
# legs. LEFT (+x): rigid, thinner, hip +0.04, drags the toe. RIGHT (-x): bears weight.
T([HIP_L, KNEE_L], [0.100, 0.068], n=28, per=10)    # v3.1: thighs -15 % volume, tapered
T([KNEE_L, ANK_L], [0.060, 0.038], n=24, per=10)
T([HIP_R, KNEE_R], [0.127, 0.080], n=28, per=10)
T([KNEE_R, ANK_R], [0.070, 0.043], n=24, per=10)
# flat narrow feet 0.20 x 0.12, <= 0.06 high, five thin toes
for s in (1, -1):
    A, f = FOOT[s]; M = foot_basis(s); up = M @ Vector((0, 0, 1))
    add_ell(bm, A + f * 0.065 - up * 0.022, (0.056, 0.078, 0.026), ydir=f, znorm=up, seg=32, rings=18)
    for (b, t) in toe_tips(s):
        add_tube(bm, [b - f * 0.01, t], [0.0090, 0.0065], sz=0.72, n=14, per=5, up=tuple(up))
me = bpy.data.meshes.new('raw'); bm.to_mesh(me); bm.free()
ob = bpy.data.objects.new('Tento_body', me)
bpy.context.scene.collection.objects.link(ob)
bpy.context.view_layer.objects.active = ob; ob.select_set(True)
m = ob.modifiers.new('rm', 'REMESH')
m.mode = 'VOXEL'; m.voxel_size = float(os.environ.get('VOX', '0.005')); m.adaptivity = 0.0; m.use_smooth_shade = True
bpy.ops.object.modifier_apply(modifier='rm')
sm = ob.modifiers.new('sm', 'SMOOTH'); sm.factor = 0.5; sm.iterations = 10
bpy.ops.object.modifier_apply(modifier='sm')
bpy.ops.object.shade_smooth()
print('faces', len(ob.data.polygons), 'dims', tuple(round(x, 3) for x in ob.dimensions), 'time', round(time.time() - t0, 1))
bpy.ops.wm.save_as_mainfile(filepath=r'.\art\source\3d\characters\tento_v3_concept_v31b.blend')
