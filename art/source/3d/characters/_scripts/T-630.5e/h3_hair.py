# T-630.5e: pelo, cejas y barba como HEBRAS de geometria real (nada de tarjetas ni alfa). Cada pelo es un filo afilado de 1-3 triangulos
# que nace en la piel y se levanta poco. Color por hebra con una rampa minima (raiz oscura, punta mas clara) en tiny_human_v3d_hair_albedo.png.
# Uso: blender -b --python h3_hair.py -- [test]   (test = cejas + barba, sin cuero cabelludo, a humano_lab/t5e/stageH_test.blend)
import bpy, sys, math, numpy as np
from mathutils import Vector, kdtree, bvhtree
sys.path.insert(0, "./art/source/3d/characters/_scripts/T-630.5e")
from h_common import *
TEST = "--" in sys.argv and "test" in sys.argv[sys.argv.index("--") + 1:]
N_BROW, N_BEARD, N_SCALP = 82, 1300, 6000
rng = np.random.default_rng(630)
def log(*a): print("[H]", *a, flush=True)
bpy.ops.wm.open_mainfile(filepath=LAB + "/stageS.blend")
body = bpy.data.objects["TinyHuman_body"]; arm = bpy.data.objects["TinyHuman_body.rig"]; arm.data.pose_position = 'REST'
CTX = make_ctx(body); hcy = CTX["hcy"]; crown = CTX["crown"]
old = {n: bpy.data.objects[n] for n in ("hair_cards", "beard_cards", "brow_cards")}
par, pinv = old["hair_cards"].parent, old["hair_cards"].matrix_parent_inverse.copy(); log("matrix_world body/old", [round(x, 4) for x in body.matrix_world.translation], old["hair_cards"].matrix_world.is_identity)
for n, o in old.items():
    me = o.data; bpy.data.objects.remove(o, do_unlink=True); bpy.data.meshes.remove(me)
# ---- textura de color por hebra: 16 columnas (0-13 pelo oscuro con variacion, 14-15 canoso), 32 filas (raiz a punta)
NC, NR, CW = 16, 32, 8
cols = np.zeros((NR, NC * CW, 3), np.float32); base = np.array([0x3F, 0x3A, 0x36], np.float32) / 255; grey = np.array([0x8A, 0x84, 0x7C], np.float32) / 255
for c in range(NC):
    if c < 14:
        v = 0.78 + 0.45 * ((c * 0.6180339) % 1.0); warm = np.array([1.08, 0.97, 0.88]) if c % 3 == 0 else np.array([1.0, 1.0, 1.02]); cc = base * v * warm
    else: cc = grey * (0.85 + 0.2 * (c - 14))
    for r in range(NR):
        f = r / (NR - 1); k = 0.42 + 0.46 * min(1, f / 0.40) + 0.05 * max(0, (f - 0.7) / 0.3)
        cols[r, c * CW:(c + 1) * CW] = np.clip(cc * k, 0, 1)
name = "tiny_human_v3d_hair_albedo"
if name in bpy.data.images: bpy.data.images.remove(bpy.data.images[name])
img = bpy.data.images.new(name, NC * CW, NR, alpha=False); img.colorspace_settings.name = 'sRGB'
img.pixels.foreach_set(np.concatenate([cols, np.ones((NR, NC * CW, 1), np.float32)], -1).ravel()); img.update()
img.filepath_raw = f"{TEX}/{name}.png"; img.file_format = 'PNG'; img.save(); img.pack()
mat = bpy.data.materials.new("tiny_human_v3d_hair"); mat.use_nodes = True; nt = mat.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
tx = nt.nodes.new("ShaderNodeTexImage"); tx.image = img; tx.interpolation = 'Linear'; tx.extension = 'EXTEND'; nt.links.new(tx.outputs["Color"], b.inputs["Base Color"])
b.inputs["Roughness"].default_value = 0.52; b.inputs["Specular IOR Level"].default_value = 0.45
# ---- superficie: triangulos de la cabeza, BVH y muestreo
me = body.data; V = np.array([v.co[:] for v in me.vertices], np.float64) * 1e3; VN = np.array([v.normal[:] for v in me.vertices], np.float64)
me.calc_loop_triangles(); T = np.array([t.vertices[:] for t in me.loop_triangles])
a, b_, c_ = V[T[:, 0]], V[T[:, 1]], V[T[:, 2]]; area = 0.5 * np.linalg.norm(np.cross(b_ - a, c_ - a), axis=1); cen = (a + b_ + c_) / 3
ok = (cen[:, 2] > 82.0) & (area > 0); idx = np.where(ok)[0]; pr = area[idx] / area[idx].sum()
def sample_surface(n):
    ti = rng.choice(idx, n, p=pr); r1, r2 = rng.random(n), rng.random(n); sq = np.sqrt(r1); w0, w1, w2 = 1 - sq, sq * (1 - r2), sq * r2
    P = w0[:, None] * V[T[ti, 0]] + w1[:, None] * V[T[ti, 1]] + w2[:, None] * V[T[ti, 2]]
    N = w0[:, None] * VN[T[ti, 0]] + w1[:, None] * VN[T[ti, 1]] + w2[:, None] * VN[T[ti, 2]]; N /= np.linalg.norm(N, axis=1, keepdims=True); return P, N
def thin(P, mind, limit):
    kd = kdtree.KDTree(len(P)); sel = []
    for i, p in enumerate(P): kd.insert(Vector(p), i)
    kd.balance(); taken = np.zeros(len(P), bool)
    for i in range(len(P)):
        if taken[i]: continue
        sel.append(i)
        for (_, j, _) in kd.find_range(Vector(P[i]), mind): taken[j] = True
        if len(sel) >= limit: break
    return np.array(sel, int)
def tangent(D, N):
    D = D - (D * N).sum(1, keepdims=True) * N; L = np.linalg.norm(D, axis=1, keepdims=True)
    fb = np.cross(N, np.array([1.0, 0, 0])); fb /= np.linalg.norm(fb, axis=1, keepdims=True) + 1e-9
    D = np.where(L < 0.15, fb, D / np.maximum(L, 1e-9)); return D / np.linalg.norm(D, axis=1, keepdims=True)
dg = bpy.context.evaluated_depsgraph_get(); bvh = bvhtree.BVHTree.FromObject(body, dg)
# ---- constructor de hebras
def strands(R, N, D, L, W, lift, col, nseg, tipjit=0.12, pull=0.0):
    n = len(R); B = np.cross(D, N); B /= np.linalg.norm(B, axis=1, keepdims=True); mm_ = 1e-3
    p0 = R - N * 0.03; a0 = lift[:, None]
    def adv(p, ang, ln): return p + ln[:, None] * (D * np.cos(ang) + N * np.sin(ang))
    if nseg == 1:
        tip = adv(p0, a0, L) + B * (L * tipjit * rng.normal(0, 1, n))[:, None] - N * (pull * L)[:, None]
        verts = np.stack([p0 - B * W[:, None] / 2, p0 + B * W[:, None] / 2, tip], 1)  # n,3,3
        uvv = np.stack([np.stack([col, np.full(n, 0.03)], 1), np.stack([col, np.full(n, 0.03)], 1), np.stack([col, np.full(n, 0.97)], 1)], 1)
        faces = np.arange(n * 3).reshape(n, 3)[:, None, :]
    else:
        p1 = adv(p0, a0, L * 0.5); p2 = adv(p1, a0 * 0.35, L * 0.5) + B * (L * tipjit * rng.normal(0, 1, n))[:, None]
        w1 = (W * 0.72)[:, None] / 2
        verts = np.stack([p0 - B * W[:, None] / 2, p0 + B * W[:, None] / 2, p1 + B * w1, p1 - B * w1, p2], 1)  # n,5,3
        uvv = np.stack([np.stack([col, np.full(n, v)], 1) for v in (0.03, 0.03, 0.5, 0.5, 0.97)], 1)
        i = np.arange(n * 5).reshape(n, 5); faces = np.stack([i[:, [0, 1, 2]], i[:, [0, 2, 3]], i[:, [3, 2, 4]]], 1)
    return verts.reshape(-1, 3) * mm_, faces.reshape(-1, 3), uvv.reshape(-1, 2)
def make_obj(nm, parts):
    Vv = np.concatenate([p[0] for p in parts]); off = 0; Ff = []
    for p in parts: Ff.append(p[1] + off); off += len(p[0])
    Ff = np.concatenate(Ff); UV = np.concatenate([p[2] for p in parts])
    m = bpy.data.meshes.new(nm); m.from_pydata(Vv.tolist(), [], Ff.tolist()); m.update()
    uvl = m.uv_layers.new(name="UVMap"); li = np.empty(len(m.loops), np.int32); m.loops.foreach_get("vertex_index", li); uvl.data.foreach_set("uv", UV[li].ravel())
    m.materials.append(mat); ob = bpy.data.objects.new(nm, m); bpy.context.scene.collection.objects.link(ob)
    ob.parent = par; ob.matrix_parent_inverse = pinv; vg = ob.vertex_groups.new(name="head"); vg.add(list(range(len(Vv))), 1.0, 'REPLACE')
    md = ob.modifiers.new("Armature", 'ARMATURE'); md.object = arm; md.use_vertex_groups = True
    log(nm, "verts", len(Vv), "tris", len(Ff)); return ob, len(Ff)
tot = 0
# ---- CEJAS
parts = []
for s in (1.0, -1.0):
    cnt = int(N_BROW * (1.0 if s > 0 else 1.0)); t = np.clip(rng.beta(1.0, 1.25, cnt * 2), 0, 1)
    v = np.clip(rng.normal(0, 0.52, cnt * 2), -1, 1) * brow_h(t); x = s * (BROW_XC - BROW_HL + 2 * BROW_HL * t); z = brow_zc(t, CTX) + v
    R, Nn, Tt, Zz = [], [], [], []
    for xx, zz, tt in zip(x, z, t):
        h = bvh.ray_cast(Vector((xx * 1e-3, (hcy - 6) * 1e-3, zz * 1e-3)), Vector((0, 1, 0)))
        if h[0] is None: continue
        R.append(np.array(h[0]) * 1e3); Nn.append(np.array(h[1])); Tt.append(tt)
    R = np.array(R); Nn = np.array(Nn); Tt = np.array(Tt)
    keep = rng.random(len(R)) > smn(0.03, 0.20, burn_mm(R)); R, Nn, Tt = R[keep][:cnt], Nn[keep][:cnt], Tt[keep][:cnt]; n = len(R)
    ang = np.radians(66 - 92 * Tt ** 0.9 + rng.normal(0, 11, n)); stray = rng.random(n) < 0.10; ang[stray] = np.radians(rng.uniform(-70, 80, stray.sum()))
    D = np.stack([s * np.cos(ang), np.zeros(n), np.sin(ang)], 1); D = tangent(D, Nn)
    L = rng.uniform(0.55, 0.88, n) * np.where(stray, 1.3, 1.0); W = rng.uniform(0.055, 0.078, n); lift = np.radians(rng.uniform(5, 15, n)); col = (rng.integers(0, 14, n) + 0.5) / NC
    parts.append(strands(R, Nn, D, L, W, lift, col, 3, 0.10)); log("ceja", s, n)
ob, k = make_obj("brow_strands", parts); tot += k
# ---- BARBA
cand, cN = sample_surface(160000); Pm = cand; z_, p_ = beard_fields(Pm, CTX); acc = rng.random(len(Pm)) < z_ * p_ * 1.0
Pb, Nb = Pm[acc], cN[acc]; pm_ = rng.permutation(len(Pb)); Pb, Nb = Pb[pm_], Nb[pm_]
log("barba candidatos", len(Pb)); sel = thin(Pb, 0.10, N_BEARD); Pb, Nb = Pb[sel], Nb[sel]; n = len(Pb)
dr = np.stack([-0.25 * Pb[:, 0] / (np.abs(Pb[:, 0]) + 1.0) + rng.normal(0, 0.18, n), 0.35 + rng.normal(0, 0.1, n), -np.ones(n)], 1); D = tangent(dr, Nb)
gm = (1 - smn(0.9, 1.7, np.hypot(Pb[:, 0], Pb[:, 2] - (CTX["chin_z"] + 0.45)))) * (rng.random(n) < 0.35)
col = np.where(gm > 0.5, (rng.integers(14, 16, n) + 0.5) / NC, (rng.integers(0, 14, n) + 0.5) / NC)
L = rng.uniform(0.22, 0.46, n) * np.where(gm > 0.5, 1.2, 1.0); W = rng.uniform(0.040, 0.056, n); lift = np.radians(rng.uniform(16, 34, n))
ob, k = make_obj("beard_strands", [strands(Pb, Nb, D, L, W, lift, col, 1, 0.10)]); tot += k
# ---- PELO
if not TEST:
    cand, cN = sample_surface(260000); Dh = hair_density(cand, CTX); acc = rng.random(len(cand)) < Dh
    Ph, Nh = cand[acc], cN[acc]; pm_ = rng.permutation(len(Ph)); Ph, Nh = Ph[pm_], Nh[pm_]; log("pelo candidatos", len(Ph))
    sel = thin(Ph, 0.085, N_SCALP); Ph, Nh = Ph[sel], Nh[sel]; n = len(Ph); Wp = np.array([0.0, hcy + 3.0, crown])
    dr = np.stack([Ph[:, 0] * 0.35, 0.9 + 0.10 * (Ph[:, 1] - Wp[1]), (Ph[:, 2] - Wp[2]) * 0.6 - 0.25], 1) + rng.normal(0, 0.12, (n, 3)); D = tangent(dr, Nh)
    L = 1.5 + 0.9 * rng.random(n) + 1.2 * smn(90.5, 87.6, Ph[:, 2]); W = rng.uniform(0.10, 0.14, n); lift = np.radians(rng.uniform(4, 10, n)); pl = rng.uniform(0.16, 0.34, n)
    col = np.where(rng.random(n) < 0.035, (rng.integers(14, 16, n) + 0.5) / NC, (rng.integers(0, 14, n) + 0.5) / NC)
    ob, k = make_obj("hair_strands", [strands(Ph, Nh, D, L, W, lift, col, 1, 0.10, pl)]); tot += k
log("TRIANGULOS pelo+barba+cejas", tot)
out = (LAB + "/stageH_test.blend") if TEST else (CH + "/tiny_human_v3d_head.blend")
bpy.ops.wm.save_as_mainfile(filepath=out); log("OK", out)
