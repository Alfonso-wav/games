# T-630.5j: ceja izquierda (+X) peinada. Mismas raices, mismo numero de pelos y misma topologia (5 verts, 3 caras por hebra): solo se mueven los vertices.
# La ceja derecha no se toca. Uso: J_SRC=<blend> J_OUT=<blend> blender -b --python j_brow.py
import bpy, os, sys, math, numpy as np
from mathutils import Vector, bvhtree
sys.path.insert(0, "./art/source/3d/characters/_scripts/T-630.5j2")
from e_common import *
SRC = os.environ["J_SRC"]; OUT = os.environ["J_OUT"]
def log(*a): print("[B]", *a, flush=True)
bpy.ops.wm.open_mainfile(filepath=SRC)
body = bpy.data.objects["TinyHuman_body"]; arm = bpy.data.objects["TinyHuman_body.rig"]; arm.data.pose_position = 'REST'
CTX = make_ctx(body); brow = bpy.data.objects["brow_strands"]; me = brow.data
nv = len(me.vertices); ns = nv // 5; assert ns * 5 == nv, nv
co = np.empty(nv * 3, np.float64); me.vertices.foreach_get("co", co); co = co.reshape(ns, 5, 3) * 1e3
left = co[:, :, 0].mean(1) > 0; idx = np.where(left)[0]; log("hebras", ns, "izquierdas", len(idx), "primeras", idx[:3], "ultimas", idx[-3:])
assert (idx == np.arange(len(idx))).all()
dg = bpy.context.evaluated_depsgraph_get(); bvh = bvhtree.BVHTree.FromObject(body, dg)
rng = np.random.default_rng(6305)
def smn_(a, b, x): return smn(a, b, x)
R, N = [], []
for i in idx:
    p0 = (co[i, 0] + co[i, 1]) / 2; h = bvh.find_nearest(Vector(p0 * 1e-3)); R.append(np.array(h[0]) * 1e3); N.append(np.array(h[1]))
R = np.array(R); N = np.array(N); n = len(R)
t = np.clip((R[:, 0] - (BROW_XC - BROW_HL)) / (2 * BROW_HL), 0, 1)
ang = np.radians(66 - 88 * t ** 0.9 + rng.normal(0, 6, n))
stray = rng.random(n) < 0.06; ang[stray] = np.radians(rng.uniform(0, 70, stray.sum()))     # sin pelos sueltos colgando hacia el ojo
D = np.stack([np.cos(ang), np.zeros(n), np.sin(ang)], 1)
def tangent(D, N):
    D = D - (D * N).sum(1, keepdims=True) * N; L = np.linalg.norm(D, axis=1, keepdims=True)
    fb = np.cross(N, np.array([1.0, 0, 0])); fb /= np.linalg.norm(fb, axis=1, keepdims=True) + 1e-9
    D = np.where(L < 0.15, fb, D / np.maximum(L, 1e-9)); return D / np.linalg.norm(D, axis=1, keepdims=True)
D = tangent(D, N)
L = rng.uniform(0.55, 0.82, n) * np.where(stray, 1.15, 1.0); W = rng.uniform(0.055, 0.078, n); lift = np.radians(rng.uniform(5, 15, n)); tipjit = 0.07
B = np.cross(D, N); B /= np.linalg.norm(B, axis=1, keepdims=True)
p0 = R - N * 0.03; a0 = lift[:, None]
def adv(p, a, ln): return p + ln[:, None] * (D * np.cos(a) + N * np.sin(a))
p1 = adv(p0, a0, L * 0.5); p2 = adv(p1, a0 * 0.35, L * 0.5) + B * (L * tipjit * rng.normal(0, 1, n))[:, None]
w1 = (W * 0.72)[:, None] / 2
new = np.stack([p0 - B * W[:, None] / 2, p0 + B * W[:, None] / 2, p1 + B * w1, p1 - B * w1, p2], 1)
co[idx] = new
me.vertices.foreach_set("co", (co * 1e-3).reshape(-1)); me.update()
log("cola: angulo medio grados", float(np.degrees(ang[t > 0.8]).mean()), "min", float(np.degrees(ang).min()))
bpy.ops.wm.save_as_mainfile(filepath=OUT); log("OK", OUT)
