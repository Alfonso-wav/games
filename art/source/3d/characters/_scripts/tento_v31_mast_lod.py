# tento_v31_mast_lod.py - T-037.A14cc (LOD for T-037.A14ff) / Bruno. Planted-mast LOD for the MultiMesh FlagMasts: 2 meshes, <=400 tris total.
#   blender -b --factory-startup --python tento_v31_mast_lod.py
# Contract of game/scripts/vfx/flag_masts.gd: mast mesh CENTRED at the origin, 1.45 m tall (y +-0.725 in Godot), vertical;
# banner mesh CENTRED, in the XY plane (faces +Z), 0.45*0.7 x 0.30*0.7 m, two-sided geometry. The script places the banner at x = radius + bw/2.
# Both use the atlas of tento_v31_mast.blend (material tento_mast, same UV bands). Out: art/source/3d/props/flag_mast_lod.{blend,glb}
import bpy, bmesh, math, random
from mathutils import Vector, Matrix
D = './art/source/3d/characters'; OUT = './art/source/3d/props/flag_mast_lod'
def P(*a): print(*a, flush=True)
R = random.Random(7)
BANDS = {'steel': (0.77, 0.99), 'brass': (0.65, 0.75), 'tape': (0.525, 0.63), 'cloth': (0.01, 0.45)}
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
with bpy.data.libraries.load(D + '/tento_v31_mast.blend', link=False) as (s, d): d.materials = ['tento_mast']
mat = d.materials[0]; sc = bpy.context.scene
def buv(b, u, v): v0, v1 = BANDS[b]; return Vector((0.01 + 0.98 * u, v0 + (v1 - v0) * v))
def lathe(bm, band, prof, n, cap0=False, cap1=False, noise=0.0):
    rings = []; z0, z1 = prof[0][0], prof[-1][0]; L = (z1 - z0) or 1
    for z, r in prof:
        rings.append([bm.verts.new(Vector((r * (1 + noise * (R.random() * 2 - 1)) * math.cos(2 * math.pi * k / n), r * math.sin(2 * math.pi * k / n), z))) for k in range(n)])
    uvl = bm.loops.layers.uv.verify()
    def face(vs, uvs, sm):
        f = bm.faces.new(vs); f.smooth = sm
        for lp, uv in zip(f.loops, uvs): lp[uvl].uv = uv
    for i in range(len(prof) - 1):
        ua, ub = (prof[i][0] - z0) / L, (prof[i + 1][0] - z0) / L
        for k in range(n):
            k1 = (k + 1) % n
            face([rings[i][k], rings[i][k1], rings[i + 1][k1], rings[i + 1][k]], [buv(band, ua, k / n), buv(band, ua, (k + 1) / n), buv(band, ub, (k + 1) / n), buv(band, ub, k / n)], True)
    if cap0: face(list(reversed(rings[0])), [buv(band, .5, .5)] * n, False)
    if cap1: face(list(rings[-1]), [buv(band, .5, .5)] * n, False)
# ---- mast (Blender Z up, centred; glTF export turns it into Y up)
bm = bmesh.new(); N = 10
lathe(bm, 'steel', [(-0.825, 0.034), (-0.800, 0.046), (-0.070, 0.045)], N, cap0=True, noise=0.01)     # contera + lower tube 9 cm
lathe(bm, 'brass', [(-0.070, 0.046), (-0.064, 0.056), (-0.006, 0.056), (0.0, 0.043)], N, noise=0.012)   # collar 11 cm
lathe(bm, 'steel', [(0.0, 0.040), (0.820, 0.040), (0.825, 0.034)], N, cap1=True, noise=0.01)           # upper tube 8 cm
lathe(bm, 'tape', [(-0.025, 0.0425), (0.275, 0.0425)], N)
lathe(bm, 'tape', [(-0.475, 0.0468), (-0.080, 0.0468)], N)                                              # asa on the lower tube                                                # grip tape, deployed 0.80-1.10 m
# crossbar toward the banner side (+X), 5 mm above the banner top
uvl = bm.loops.layers.uv.verify()
sx, sy, sz = 0.17, 0.006, 0.006; cx = 0.045 + 0.17
vs = [bm.verts.new(Vector((cx + x, y, 0.80 + z))) for x, y, z in [(-sx, -sy, -sz), (sx, -sy, -sz), (sx, sy, -sz), (-sx, sy, -sz), (-sx, -sy, sz), (sx, -sy, sz), (sx, sy, sz), (-sx, sy, sz)]]
for idx in [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (2, 3, 7, 6), (1, 2, 6, 5), (3, 0, 4, 7)]:
    f = bm.faces.new([vs[i] for i in idx])
    for lp in f.loops: lp[uvl].uv = buv('steel', .5, .5)
me_m = bpy.data.meshes.new('flag_mast_lod_mast'); bm.to_mesh(me_m); tm = sum(len(p.vertices) - 2 for p in me_m.polygons); bm.free()
# ---- banner: 0.315 x 0.21 (0.7 scale), centred, XZ plane in Blender (-Y front = +Z in Godot), two-sided, ragged bottom + burnt corner removed
bm = bmesh.new(); uvl = bm.loops.layers.uv.verify(); NX, NZ, Wd, Hh = 5, 3, 0.315, 0.21
jit = [[(R.random() - .5, R.random() - .5) for j in range(NZ + 1)] for i in range(NX + 1)]
def bv(i, j, back):
    t = j / NZ; half = Wd / 2 * (0.9 + 0.1 * t)
    x = -half + 2 * half * i / NX + 0.006 * jit[i][j][0]
    z = Hh / 2 - Hh * t + (0.02 * jit[i][j][1] if j == NZ else 0)
    y = 0.007 * math.sin(x * 20 + 0.7) * (0.3 + 0.7 * t) + (0.003 if back else 0)
    return bm.verts.new(Vector((x, y, z))), buv('cloth', i / NX, 1 - j / NZ)
for back in (False, True):
    cache = {}
    def g(i, j):
        if (i, j) not in cache: cache[(i, j)] = bv(i, j, back)
        return cache[(i, j)]
    for ci in range(NX):
        for cj in range(NZ):
            tl, bl, br, tr = g(ci, cj), g(ci, cj + 1), g(ci + 1, cj + 1), g(ci + 1, cj)
            for n, tri in enumerate(((tl, bl, br), (tl, br, tr))):
                if (ci, cj, n) in ((NX - 1, NZ - 1, 0), (NX - 1, NZ - 1, 1), (NX - 2, NZ - 1, 1)): continue
                tri = tri if not back else tuple(reversed(tri))
                f = bm.faces.new([t[0] for t in tri]); f.smooth = True
                for lp, t in zip(f.loops, tri): lp[uvl].uv = t[1]
# T-081g: broken-neon triangle on the banner front (-Y). The LOD had NO neon geometry -> the emissive texels were never sampled.
# Emission texels live in atlas band 'neon' u 0.5-1.0, v 0.47-0.498 (full rows). LIT strip -> u 0.75 (emissive); dead strips -> u 0.25 (not emissive).
# Flat strips (2 tris each, lit one two-sided = 4): 2+4+2 = 8 tris. Front y -0.012 clears the banner ripple (|y| <= 0.007 + 0.003 back).
def neon_strip(p0, p1, w, u, yy, both=False):
    d = Vector((p1[0] - p0[0], 0, p1[1] - p0[1])); n = Vector((-d.z, 0, d.x)).normalized() * (w / 2)
    a, b = Vector((p0[0], yy, p0[1])), Vector((p1[0], yy, p1[1]))
    q = [bm.verts.new(a - n), bm.verts.new(b - n), bm.verts.new(b + n), bm.verts.new(a + n)]
    uv = [Vector((u - .12, 0.483)), Vector((u + .12, 0.483)), Vector((u + .12, 0.487)), Vector((u - .12, 0.487))]
    for order, off in (([3, 2, 1, 0], 0.0), ([0, 1, 2, 3], 0.002)) if both else (([3, 2, 1, 0], 0.0),):
        qq = q if off == 0 else [bm.verts.new(v.co + Vector((0, off, 0))) for v in q]   # back copy: own verts (bmesh refuses duplicate faces)
        f = bm.faces.new([qq[k] for k in order]); f.smooth = False; f.normal_update()
        if (f.normal.y > 0) == (off == 0): f.normal_flip()
        for lp, k in zip(f.loops, order): lp[uvl].uv = uv[k]
NA, NBL, NBR, NW = (0.0, 0.055), (-0.065, -0.045), (0.065, -0.045), 0.018
neon_strip(NA, NBL, NW, 0.25, -0.012)                 # left leg dead
neon_strip(NA, NBR, NW, 0.75, -0.012, both=True)      # right leg LIT
neon_strip(NBL, NBR, NW, 0.25, -0.012)                # bottom bar dead
me_b =bpy.data.meshes.new('flag_mast_lod_banner'); bm.to_mesh(me_b); tb = sum(len(p.vertices) - 2 for p in me_b.polygons); bm.free()
objs = []
for me in (me_m, me_b):
    me.materials.append(mat); o = bpy.data.objects.new(me.name, me); sc.collection.objects.link(o); objs.append(o)
P('LOD TRIS mast', tm, 'banner', tb, 'total', tm + tb)
assert tm + tb <= 400
bpy.ops.wm.save_as_mainfile(filepath=OUT + '.blend')
for o in bpy.data.objects: o.select_set(o in objs)
bpy.context.view_layer.objects.active = objs[0]
bpy.ops.export_scene.gltf(filepath=OUT + '.glb', export_format='GLB', use_selection=True, export_apply=True, export_yup=True, export_materials='EXPORT')
import os; P('GLB', os.path.getsize(OUT + '.glb'), 'bytes')
zs = [v.co.z for v in me_m.vertices]; P('mast height', round(max(zs) - min(zs), 3), 'centre', round((max(zs) + min(zs)) / 2, 3))
P('DONE')

# ---- T-081g: dim-light test render (Cycles CPU, not exported). Banner moved to its in-game place (x = 0.045 + 0.1575, under the crossbar).
for o in objs: o.select_set(False)
objs[1].location = (0.045 + 0.1575, 0, 0.80 - 0.105 - 0.006)
P('MATERIAL', [(n.type, n.name) for n in mat.node_tree.nodes]); bsdf = [n for n in mat.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'][0]
P('EMISSION strength', bsdf.inputs['Emission Strength'].default_value, 'linked', bsdf.inputs['Emission Color'].is_linked)
w = bpy.data.worlds.new('w'); w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (0.012, 0.014, 0.02, 1); sc.world = w
sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); sun.data.energy = 0.6; sun.data.color = (0.75, 0.85, 1.0)
sun.rotation_euler = (math.radians(70), 0, math.radians(-60)); sc.collection.objects.link(sun)
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); cam.data.type = 'ORTHO'; cam.data.ortho_scale = 1.0
cam.location = (0.12, -3, 0.5); cam.rotation_euler = (math.radians(90), 0, 0); sc.collection.objects.link(cam); sc.camera = cam
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 48; sc.cycles.use_denoising = False
sc.render.resolution_x = 800; sc.render.resolution_y = 800; sc.view_settings.view_transform = 'Standard'
sc.render.filepath = './art/source/3d/_previews/flag_mast_lod_neon.png'
bpy.ops.render.render(write_still=True); P('RENDER done')
