# T-630.5i paso 5: malla. (1) suaviza pantalon y manga (Taubin, fronteras fijas, desplazamiento acotado), (2) arregla las dos esquinas coplanares del cabestrante
# (cuadrado negro), (3) corrige hundimientos en reposo y en las 2 Actions (el vertice 1189 del pantalon y el 2533 del jersey), (4) guarda stage_i.blend y vuelca t7_tris.npz.
# Uso: blender -b --python i5_mesh.py   (reentrante: parte siempre de tiny_human_v3d_clothes2.blend)
import bpy, bmesh, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
M = 0.001; LAB = "C:/Users/usuario/humano_lab/t5i/"
bpy.ops.wm.open_mainfile(filepath="./art/source/3d/characters/tiny_human_v3d_clothes2.blend")
sc = bpy.context.scene; body = bpy.data.objects['TinyHuman_body']; rig = bpy.data.objects['TinyHuman_body.rig']; ad = rig.animation_data
for a in bpy.data.actions: a.use_fake_user = True
def setact(nm): ad.action = bpy.data.actions[nm]; ad.action_slot = ad.action.slots[0]; sc.frame_set(1); bpy.context.view_layer.update()
rig.data.pose_position = 'REST'; bpy.context.view_layer.update()
def smooth(o, wfun, iters=10, lam=0.5, mu=-0.53, cap=0.6):
    me = o.data; bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table(); n = len(bm.verts)
    P0 = np.array([v.co[:] for v in bm.verts]) / M; nb = [[e.other_vert(v).index for e in v.link_edges] for v in bm.verts]
    bd = np.array([any(e.is_boundary for e in v.link_edges) for v in bm.verts]); w = np.array([wfun(p) for p in P0]) * (~bd)
    # los vecinos de la frontera tambien se atenuan para no crear escalon
    P = P0.copy()
    def lap(P): return np.array([P[nb[i]].mean(0) - P[i] if nb[i] else np.zeros(3) for i in range(n)])
    for it in range(iters):
        for f in (lam, mu): P = P + (f * w)[:, None] * lap(P)
    d = P - P0; dl = np.linalg.norm(d, axis=1); sc_ = np.minimum(1, cap / np.maximum(dl, 1e-9)); P = P0 + d * sc_[:, None]
    rough = lambda Q: float(np.mean(np.linalg.norm(lap(Q), axis=1)[w > 0.5]))
    print("suavizado", o.name, "verts activos", int((w > 0.5).sum()), "rugosidad mm antes", round(rough(P0), 4), "despues", round(rough(P), 4), "desplaz max mm", round(float(np.linalg.norm(P - P0, axis=1).max()), 3), "medio", round(float(np.linalg.norm(P - P0, axis=1)[w > 0.5].mean()), 3))
    for i, v in enumerate(bm.verts): me.vertices[i].co = Vector(P[i] * M)
    me.update(); bm.free()
ramp = lambda x, a, b: float(np.clip((x - a) / (b - a), 0, 1))
trw = lambda p: ramp(p[2], 9.0, 14.0) * (1 - ramp(p[2], 44.0, 49.0))                       # pantalon: todo salvo bajos y cintura
jsw = lambda p: ramp(abs(p[0]), 11.0, 14.0) * ramp(p[2], 50.0, 54.0) * (1 - ramp(p[2], 80.0, 84.0))       # manga: |x| > 11 (el torso va a |x| < 11,3)
smooth(bpy.data.objects['outfit_trousers'], trw, iters=36)
smooth(bpy.data.objects['outfit_jersey'], jsw, iters=10)
# cabestrante: las barras 3 y 4 (x 18..19) se solapan con las 1 y 2 en las esquinas -> caras coplanares (z-fighting = cuadrado negro). Se acortan para quedar a tope.
w_ = bpy.data.objects['equip_winch']; mw = w_.matrix_world; mi = mw.inverted(); moved = 0
for v in w_.data.vertices:
    p = mw @ v.co; x, y, z = p.x / M, p.y / M, p.z / M
    if 17.9 < x < 19.1 and (y < -5.5 or y > 3.5) and abs(y) <= 7.01:
        if abs(z - 42.5) < 0.01: p.z = 43.8 * M; v.co = mi @ p; moved += 1
        elif abs(z - 50.5) < 0.01: p.z = 49.2 * M; v.co = mi @ p; moved += 1
print("cabestrante: vertices movidos", moved)
w_.data.update(); bpy.context.view_layer.update()
outf = [o for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith('outfit_')]; equ = [o for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith('equip_')]
def poke(label, fix=False, extra=0.15):
    dg = bpy.context.evaluated_depsgraph_get(); bvh = BVHTree.FromObject(body, dg); res = {}; bad = {}
    for o in outf:
        eo = o.evaluated_get(dg); me = eo.to_mesh(); mw_ = eo.matrix_world; bad[o.name] = []; n = 0; wst = 0.0
        for v in me.vertices:
            co = mw_ @ v.co; loc, nr, idx, d = bvh.find_nearest(co)
            if loc is not None and d < 1.5 * M and (co - loc).dot(nr) < -0.02 * M: n += 1; wst = max(wst, d / M); bad[o.name].append((v.index, (-(co - loc).dot(nr) + extra * M)))
        res[o.name] = (n, round(wst, 3)); eo.to_mesh_clear()
    print("poke", label, {k: v for k, v in res.items() if v[0]} or "0 en todas")
    if fix:
        for nm_, lst in bad.items():
            o = bpy.data.objects[nm_]; o.data.calc_normals_split() if hasattr(o.data, 'calc_normals_split') else None
            for i, need in lst: v = o.data.vertices[i]; v.co += v.normal * need
    return sum(len(v) for v in bad.values())
for it in range(6):
    if poke("reposo it%d" % it, True) == 0: break
    bpy.context.view_layer.update()
rig.data.pose_position = 'POSE'
for it in range(5):
    tot = 0
    for an in ('relaxed_pose', 'relaxed_pose_outfit'):
        setact(an); rig.data.pose_position = 'POSE'; bpy.context.view_layer.update(); tot += poke("accion " + an + " it%d" % it, True, 0.2)
    if tot == 0: break
rig.data.pose_position = 'REST'; bpy.context.view_layer.update(); poke("reposo final")
for an in ('relaxed_pose', 'relaxed_pose_outfit'): rig.data.pose_position = 'POSE'; setact(an); poke("final " + an)
rig.data.pose_position = 'REST'; bpy.context.view_layer.update(); setact('relaxed_pose_outfit'); rig.data.pose_position = 'REST'
bpy.ops.wm.save_as_mainfile(filepath=LAB + "stage_i.blend")
# volcado (formato t6_tris.npz; aux por vertice mas cercano al de 5g)
old = np.load("C:/Users/usuario/humano_lab/t5g/t6_tris.npz", allow_pickle=True); oldn = list(old['names'])
outs = sorted(outf + equ, key=lambda o: o.name); names = [o.name for o in outs]; assert names == oldn, (names, oldn)
amat = {'v3_clothes_a': 0, 'v3_clothes_b': 1, 'v3_clothes_c': 3}; Ps, Us, Ns, Xs, Is, As = [], [], [], [], [], []
for oi, o in enumerate(outs):
    me = o.data; me.calc_loop_triangles(); mw = o.matrix_world; mn = mw.to_3x3().inverted().transposed()
    V = np.array([(mw @ v.co)[:] for v in me.vertices]) / M; uv = np.array([l.uv[:] for l in me.uv_layers[0].data])
    cn = np.array([c.vector[:] for c in me.corner_normals]) @ np.array(mn).T; cn /= np.maximum(np.linalg.norm(cn, axis=1, keepdims=True), 1e-9)
    if 'aux' in me.attributes: aux = np.array([d.vector[:] for d in me.attributes['aux'].data], np.float32)
    else:
        sel = old['I'] == oi; oP = old['P'][sel].reshape(-1, 3); ov = old['X'][sel].reshape(-1, 3)
        ix = np.concatenate([np.argmin(((V[j:j+400, None, :] - oP[None, :, :])**2).sum(2), axis=1) for j in range(0, len(V), 400)]); aux = ov[ix].astype(np.float32)
    mat = o.data.materials[0].name if o.data.materials else 'equip'; at = amat.get(mat, 2)
    for t in me.loop_triangles: Ps.append(V[list(t.vertices)]); Us.append(uv[list(t.loops)]); Ns.append(cn[list(t.loops)]); Xs.append(aux[list(t.vertices)]); Is.append(oi); As.append(at)
np.savez(LAB + "t7_tris.npz", P=np.array(Ps, np.float32), U=np.array(Us, np.float32), N=np.array(Ns, np.float32), X=np.array(Xs, np.float32), I=np.array(Is, np.int32), A=np.array(As, np.int32), names=np.array(names))
tr = lambda os_: sum(len(p.vertices) - 2 for o in os_ for p in o.data.polygons)
hair = [o for o in bpy.data.objects if o.name in ('hair_cards', 'beard_cards', 'brow_cards')]; meshes = [o for o in bpy.data.objects if o.type == 'MESH']
print("dump", len(Ps), "TRIS sin pelo", tr(meshes) - tr(hair), "huesos", len(rig.data.bones), "acciones", [a.name for a in bpy.data.actions])
