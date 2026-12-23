# T-627 (Paco): audita clipping pelo <-> prendas en Tento y calcula la mascara de densidad por UV.
#   blender.exe -b tento_v31_flag_throw_base.blend --python tento_T627_audit.py -- --out <dir> [--res 512] [--poses 3]
# Solo lectura del .blend. Salidas en <dir>: cloth_mask.npy (float32 RxR, 1 = pelo libre, 0 = bajo prenda; fila 0 = v 1),
#   cards_cross.json (indices de carta que cruzan ropa), audit.json (cifras). Reentrante.
import bpy, sys, json, math, os
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
def opt(k, d): return type(d)(ARGS[ARGS.index(k) + 1]) if k in ARGS else d
OUT = opt("--out", "./art/source/3d/_previews/t627/_wip"); R = opt("--res", 512); NPOSE = opt("--poses", 3)
L_FUR = 0.022            # fur_length del material
RING = 0.008             # radio de dilatacion tangencial (peinado + viento ~ 0,013 m a 0,6; cubierto a medias, el difuminado hace el resto)
CLOTH = ("Tento_harness", "Tento_tag", "Tento_splint", "Tento_quiver", "Tento_mast")
os.makedirs(OUT, exist_ok=True)
arm = bpy.data.objects["Tento_rig"]; body = bpy.data.objects["Tento_game"]; cards = bpy.data.objects.get("Tento_fur_cards")
sc = bpy.context.scene

# ------------------------------------------------------------- texel -> (triangulo, baricentricas), una vez
me = body.data; me.calc_loop_triangles()
nt = len(me.loop_triangles)
tv = np.empty(nt * 3, np.int32); me.loop_triangles.foreach_get("vertices", tv); tv = tv.reshape(-1, 3)
tl = np.empty(nt * 3, np.int32); me.loop_triangles.foreach_get("loops", tl); tl = tl.reshape(-1, 3)
uvs = np.empty(len(me.loops) * 2, np.float32); me.uv_layers.active.data.foreach_get("uv", uvs); uvs = uvs.reshape(-1, 2).astype(np.float64)
tex_tri = []; tex_xy = []; tex_bary = []
for t in range(nt):
    U = uvs[tl[t]] * R; U[:, 1] = (1 - uvs[tl[t]][:, 1]) * R   # x,y en texeles, fila 0 = v 1
    x0, x1 = int(math.floor(U[:, 0].min() - 0.5)), int(math.ceil(U[:, 0].max() + 0.5))
    y0, y1 = int(math.floor(U[:, 1].min() - 0.5)), int(math.ceil(U[:, 1].max() + 0.5))
    x0 = max(x0, 0); y0 = max(y0, 0); x1 = min(x1, R - 1); y1 = min(y1, R - 1)
    if x1 < x0 or y1 < y0: continue
    gx, gy = np.meshgrid(np.arange(x0, x1 + 1), np.arange(y0, y1 + 1))
    px = gx.ravel() + 0.5; py = gy.ravel() + 0.5
    a, b, c = U
    den = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
    if abs(den) < 1e-12: continue
    w0 = ((b[1] - c[1]) * (px - c[0]) + (c[0] - b[0]) * (py - c[1])) / den
    w1 = ((c[1] - a[1]) * (px - c[0]) + (a[0] - c[0]) * (py - c[1])) / den
    w2 = 1 - w0 - w1
    ok = (w0 >= -0.02) & (w1 >= -0.02) & (w2 >= -0.02)
    if not ok.any(): continue
    n = int(ok.sum())
    tex_tri.append(np.full(n, t, np.int32)); tex_xy.append(np.stack([gx.ravel()[ok], gy.ravel()[ok]], 1))
    tex_bary.append(np.stack([w0[ok], w1[ok], w2[ok]], 1))
tex_tri = np.concatenate(tex_tri); tex_xy = np.concatenate(tex_xy); tex_bary = np.concatenate(tex_bary)
# un texel puede caer en varios triangulos (margen 0,02): se queda el de mayor min-baricentrica
key = tex_xy[:, 1] * R + tex_xy[:, 0]
order = np.lexsort((-tex_bary.min(1), key)); key_s = key[order]
first = np.concatenate([[True], key_s[1:] != key_s[:-1]]); sel = order[first]
tex_tri, tex_xy, tex_bary = tex_tri[sel], tex_xy[sel], tex_bary[sel]
NT = len(tex_tri); print("T627 texels validos", NT, "de", R * R)

def eval_mesh(obj, dg):
    ev = obj.evaluated_get(dg); m = ev.to_mesh()
    n = len(m.vertices); co = np.empty(n * 3, np.float32); m.vertices.foreach_get("co", co); co = co.reshape(-1, 3).astype(np.float64)
    vn = np.empty(n * 3, np.float32); m.vertices.foreach_get("normal", vn); vn = vn.reshape(-1, 3).astype(np.float64)
    mw = np.array(obj.matrix_world); co = co @ mw[:3, :3].T + mw[:3, 3]; vn = vn @ mw[:3, :3].T
    polys = [tuple(p.vertices) for p in m.polygons]
    ev.to_mesh_clear()
    return co, vn, polys

def cloth_bvh(dg):
    allco = []; allpo = []; off = 0; owner = []
    for nme in CLOTH:
        co, _, polys = eval_mesh(bpy.data.objects[nme], dg)
        allco.append(co); allpo += [tuple(i + off for i in p) for p in polys]; owner += [nme] * len(polys); off += len(co)
    allco = np.concatenate(allco)
    return BVHTree.FromPolygons([Vector(v) for v in allco], allpo, all_triangles=False), owner

# ------------------------------------------------------------- poses
acts = list(bpy.data.actions)
poses = [("rest", None, None)]
for a in acts:
    f0, f1 = (int(a.frame_range[0]), int(a.frame_range[1])) if hasattr(a, "frame_range") else (0, 10)
    frs = sorted(set([f0, (f0 + f1) // 2, f1] if NPOSE >= 3 else [(f0 + f1) // 2]))
    for f in frs: poses.append((a.name, a, f))
arm.animation_data_create()
def set_pose(a, f):
    if a is None:
        arm.animation_data.action = None; arm.data.pose_position = "REST"
    else:
        arm.data.pose_position = "POSE"; arm.animation_data.action = a
        try: arm.animation_data.action_slot = a.slots[0]
        except Exception: pass
        sc.frame_set(f)
    bpy.context.view_layer.update()

hit_any = np.zeros(NT, bool); hit_count = np.zeros(NT, np.float32)
hit_owner = {n: 0 for n in CLOTH}
cards_cross = set(); per_pose = []
ci = None
if cards:
    cm = cards.data
    card_polys = [tuple(p.vertices) for p in cm.polygons]
    edges = sorted({tuple(sorted((p[i], p[(i + 1) % len(p)]))) for p in card_polys for i in range(len(p))})
    print("T627 cards verts", len(cm.vertices), "polys", len(cm.polygons), "edges", len(edges))
CPC = 6   # vertices por carta (3 filas x 2), comprobado abajo
cand = None
for pname, a, f in poses:
    set_pose(a, f); dg = bpy.context.evaluated_depsgraph_get()
    bvh, owner = cloth_bvh(dg)
    co, vn, _ = eval_mesh(body, dg)
    P = (co[tv[tex_tri]] * tex_bary[..., None]).sum(1); N = (vn[tv[tex_tri]] * tex_bary[..., None]).sum(1)
    N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12)
    if cand is None:   # candidatos en reposo: texeles a menos de 6 cm de alguna prenda
        d = np.array([(lambda r: r[3] if r[0] is not None else 9.0)(bvh.find_nearest(Vector(p), 0.06)) for p in P])
        cand = np.where(d < 0.06)[0]; print("T627 candidatos", len(cand), "de", NT)
    # anillo tangencial
    ax = np.where(np.abs(N[:, 2:3]) < 0.9, np.array([[0, 0, 1.0]]), np.array([[1.0, 0, 0]]))
    t1 = np.cross(N, ax); t1 /= np.maximum(np.linalg.norm(t1, axis=1, keepdims=True), 1e-12); t2 = np.cross(N, t1)
    offs = [(0, 0)] + [(RING * math.cos(k * math.pi / 3), RING * math.sin(k * math.pi / 3)) for k in range(6)]
    hits = np.zeros(NT, np.float32); npos = 0
    for i in cand:
        n = Vector(N[i]); h = 0
        for (ox, oy) in offs:
            o = Vector(P[i] + t1[i] * ox + t2[i] * oy - N[i] * 0.004)
            r = bvh.ray_cast(o, n, L_FUR + 0.004)
            if r[0] is not None:
                h += 1
                if ox == 0 and oy == 0: hit_owner[owner[r[2]]] += 1
        hits[i] = h / len(offs)
    hit_count = np.maximum(hit_count, hits); hit_any |= hits > 0
    ncen = int((hits > 0).sum())
    # tarjetas
    nc = 0
    if cards:
        cco, _, _ = eval_mesh(cards, dg)
        for (i0, i1) in edges:
            p0 = Vector(cco[i0]); p1 = Vector(cco[i1]); dv = p1 - p0; dl = dv.length
            if dl < 1e-7: continue
            r = bvh.ray_cast(p0, dv / dl, dl)
            if r[0] is not None:
                cards_cross.add(i0 // CPC); nc += 1
    per_pose.append((pname, f, ncen, nc))
    print("T627 pose", pname, f, "texeles con choque", ncen, "aristas de carta que cruzan", nc, "cartas acum", len(cards_cross))

arm.data.pose_position = "POSE"
mask_raw = np.zeros((R, R), np.float32); valid = np.zeros((R, R), bool)
mask_raw[tex_xy[:, 1], tex_xy[:, 0]] = hit_count; valid[tex_xy[:, 1], tex_xy[:, 0]] = True
np.save(os.path.join(OUT, "cloth_hit.npy"), mask_raw); np.save(os.path.join(OUT, "valid.npy"), valid)
json.dump(sorted(cards_cross), open(os.path.join(OUT, "cards_cross.json"), "w"))
summ = {"texels_valid": int(NT), "texels_hit_any_pose": int(hit_any.sum()), "pct_body_texels_hit": float(100 * hit_any.mean()),
        "hit_by_cloth_center_ray": hit_owner, "cards_total": len(cards.data.vertices) // CPC if cards else 0, "cards_crossing": len(cards_cross),
        "per_pose": per_pose}
json.dump(summ, open(os.path.join(OUT, "audit.json"), "w"), indent=1)
print("T627 AUDIT", json.dumps({k: v for k, v in summ.items() if k != "per_pose"}))
