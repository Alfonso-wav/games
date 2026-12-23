# Tento v3.1c game mesh (T-037.A9 fase 2) - 05 toes: 5 toes per foot as a separate object Tento_toes (10 x 36 tris = 360). UV in a free strip at the top of the body atlas (v 0.905..0.985), 916 px/m at 2048.
# blender -b tento_v31_game.blend --python this
import bpy, bmesh, math, time
from mathutils import Vector, Matrix
D = r'.\art\source\3d\characters'
ns = {'Vector': Vector, 'Matrix': Matrix, 'math': math, '__builtins__': __builtins__}
exec(open(D + '/_scripts/tento_v31c_geo.py', encoding='utf-8').read(), ns)
toe_tips, FOOT, foot_basis = ns['toe_tips'], ns['FOOT'], ns['foot_basis']
DENS = 916.0 / 2048.0                                  # uv per metre (texel density of the body atlas)
bm = bmesh.new(); uvl = bm.loops.layers.uv.new('UVMap')
slot = 0
def ring(c, X, Z, rx, rz, n=6, off=0.0):
    return [c + X * (rx * math.cos(2 * math.pi * (k + off) / n)) + Z * (rz * math.sin(2 * math.pi * (k + off) / n)) for k in range(n)]
for s in (1, -1):
    A, f = FOOT[s]; M = foot_basis(s); up = M @ Vector((0, 0, 1)); f = Vector(f)
    for k, (b, t) in enumerate(toe_tips(s)):
        ax = (t - (b - f * 0.01)); L = ax.length; d = ax.normalized()
        X = d.cross(up).normalized(); Z = X.cross(d).normalized()
        P = [b - f * 0.01, b - f * 0.01 + ax * 0.5 + up * 0.0015, t]
        R = [(0.0092, 0.0092 * 0.72), (0.0082, 0.0082 * 0.72), (0.0064, 0.0064 * 0.72)]
        rings = [ring(P[i], X, Z, R[i][0], R[i][1]) for i in range(3)]
        vr = [[bm.verts.new(p) for p in r] for r in rings]
        base_c = bm.verts.new(P[0] - d * 0.002); tip_c = bm.verts.new(t + d * 0.003 - up * 0.001)
        # island origin
        u0 = (0.012 + slot * 0.0345); v0 = 0.915; slot += 1
        per = [sum((rings[i][j] - rings[i][(j + 1) % 6]).length for j in range(6)) for i in range(3)]
        seg = [ (P[1] - P[0]).length, (P[2] - P[1]).length ]
        def uvr(i, j):  # ring i (0..2), column j (0..6)
            return (u0 + (per[i] * (j / 6.0 - 0.5)) * DENS + 0.0124, v0 + 0.02 + (sum(seg[:i])) * DENS)
        faces = []
        for i in range(2):
            for j in range(6):
                j2 = (j + 1) % 6
                f_ = bm.faces.new((vr[i][j], vr[i][j2], vr[i + 1][j2], vr[i + 1][j]))
                for l, (ii, jj) in zip(f_.loops, ((i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j))): l[uvl].uv = uvr(ii, jj)
        # tip cap fan (above tube) and base cap fan (below)
        for j in range(6):
            j2 = (j + 1) % 6
            ft = bm.faces.new((vr[2][j], vr[2][j2], tip_c)); fb = bm.faces.new((vr[0][j2], vr[0][j], base_c))
            c_t = (u0 + 0.0124, v0 + 0.02 + L * DENS + R[2][0] * DENS * 1.1); c_b = (u0 + 0.0124, v0 + 0.02 - R[0][0] * DENS * 1.1)
            for fc, c, rr, sg in ((ft, c_t, R[2][0], 1), (fb, c_b, R[0][0], -1)):
                for l in fc.loops:
                    if l.vert in (tip_c, base_c): l[uvl].uv = c
                    else:
                        jj = [v for v in (vr[2] if fc is ft else vr[0])].index(l.vert); a = 2 * math.pi * jj / 6
                        l[uvl].uv = (c[0] + math.cos(a) * rr * DENS * 1.0, c[1] + math.sin(a) * rr * DENS * 1.0)
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
me = bpy.data.meshes.new('Tento_toes'); bm.to_mesh(me); bm.free()
ob = bpy.data.objects.new('Tento_toes', me); bpy.context.scene.collection.objects.link(ob)
sk = bpy.data.materials.get('tento_skin') or bpy.data.objects['Tento_game'].data.materials[0]; me.materials.append(sk)
for p in me.polygons: p.use_smooth = True
print('TOES verts', len(me.vertices), 'tris', sum(len(p.vertices) - 2 for p in me.polygons))
bpy.ops.wm.save_as_mainfile(filepath=D + r'\tento_v31_game.blend')
