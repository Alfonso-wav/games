# Tento v3 concept — 01 body blockout -> voxel remesh (~200k quads). Run headless: blender -b --python this
import bpy, bmesh, math, time
exec(open(r'.\art\source\3d\characters\_scripts\tento_v3_lib.py', encoding='utf-8').read())
t0 = time.time()
bpy.ops.wm.read_factory_settings(use_empty=True)
bm = bmesh.new()
E = lambda c, r, **k: add_ell(bm, c, r, **k)
T = lambda p, r, **k: add_tube(bm, p, r, **k)
# torso / C-spine
E((0, 0.09, 0.46), (0.24, 0.22, 0.20))            # pelvis
E((0, -0.03, 0.69), (0.28, 0.25, 0.29))           # torso
E((0, -0.15, 0.56), (0.22, 0.18, 0.20))           # sagging belly
E((0, -0.04, 0.93), (0.36, 0.22, 0.15))           # wide shoulder girdle (0.66 joints)
E((0, 0.10, 0.93), (0.25, 0.20, 0.17))            # dorsal hump
E((0, 0.31, 0.40), (0.035, 0.05, 0.035))          # tail stub
# head / snout, no neck, thrust forward
T([(0,-0.10,1.05),(0,-0.28,1.03),(0,-0.45,0.97),(0,-0.59,0.925),(0,-0.70,0.895)], [0.17,0.19,0.13,0.078,0.046], sx=0.98, sz=0.92, n=40, per=14)
E((0.095,-0.42,0.91), (0.085,0.13,0.075))        # jowl L
E((-0.095,-0.42,0.91), (0.085,0.13,0.075))       # jowl R
E((0,-0.30,0.90), (0.10,0.13,0.07))              # chin / throat
E((0,-0.22,1.12), (0.07,0.15,0.04))              # crown ridge
# arms
T([(0.33,-0.10,0.93),(0.47,-0.13,0.72),(0.51,-0.25,0.56)], [0.125,0.105,0.075], n=28, per=12)
T([(-0.33,-0.10,0.93),(-0.47,-0.16,0.74),(-0.52,-0.32,0.62)], [0.125,0.105,0.075], n=28, per=12)
# spades (palm facing back/out, claws fan forward-down)
SP = {1: ((0.53,-0.33,0.47), (0.25,-0.35,-0.9), (0.55,0.8,0.15)),
      -1: ((-0.54,-0.42,0.56), (-0.2,-0.7,-0.6), (-0.55,0.8,0.1))}
for s, (c, yd, zn) in SP.items():
    E(c, (0.125, 0.11, 0.036), ydir=yd, znorm=zn, seg=40, rings=24)
    M = basis(yd, zn)
    for i in range(5):
        xi = (i - 2) * 0.042
        E(Vector(c) + M @ Vector((xi, 0.09 - abs(i-2)*0.008, 0)), (0.02, 0.02, 0.022), seg=16, rings=10)
# legs. LEFT (+x) rigid, thinner, turned in, toe only
T([(0.17,0.08,0.47),(0.19,0.03,0.29)], [0.11,0.082], n=28, per=10)
T([(0.19,0.03,0.29),(0.205,-0.03,0.11)], [0.074,0.05], n=24, per=10)
T([(0.205,-0.025,0.085),(0.17,-0.215,0.032)], [0.05,0.04], sz=0.85, n=24, per=8)
# RIGHT (-x) bent, bearing weight
T([(-0.17,0.08,0.47),(-0.18,-0.06,0.30)], [0.12,0.09], n=28, per=10)
T([(-0.18,-0.06,0.30),(-0.17,0.01,0.10)], [0.083,0.058], n=24, per=10)
T([(-0.17,0.00,0.075),(-0.17,-0.19,0.035)], [0.06,0.045], sz=0.85, n=24, per=8)
me = bpy.data.meshes.new('raw'); bm.to_mesh(me); bm.free()
ob = bpy.data.objects.new('Tento_body', me)
bpy.context.scene.collection.objects.link(ob)
bpy.context.view_layer.objects.active = ob; ob.select_set(True)
m = ob.modifiers.new('rm', 'REMESH')
m.mode = 'VOXEL'; m.voxel_size = 0.005; m.adaptivity = 0.0; m.use_smooth_shade = True
bpy.ops.object.modifier_apply(modifier='rm')
sm = ob.modifiers.new('sm', 'SMOOTH'); sm.factor = 0.5; sm.iterations = 8
bpy.ops.object.modifier_apply(modifier='sm')
bpy.ops.object.shade_smooth()
print('faces', len(ob.data.polygons), 'dims', tuple(round(x,3) for x in ob.dimensions), 'time', round(time.time()-t0,1))
bpy.ops.wm.save_as_mainfile(filepath=r'.\art\source\3d\characters\tento_v3_concept.blend')
