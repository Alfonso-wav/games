"""T-334 (D-042 b): suaviza los pesos de la CINTURA de Orox_body (v3): frontera hips/spine (y spine/chest) en todo el torso.
Reentrante: parte siempre de los pesos que habia antes de la primera ejecucion (snapshot JSON propio, posterior a T-319).
No toca vertices cuyo grupo dominante sea brazo, pierna, cabeza o cola.
blender.exe -b <orox_v3.blend> --python este.py -- [--save] [--iters N] [--ring R] [--alpha A]"""
import bpy, sys, os, json, numpy as np
argv = sys.argv[sys.argv.index("--") + 1:]
def opt(k, d): return type(d)(argv[argv.index(k) + 1]) if k in argv else d
ITERS = opt("--iters", 40); RING = opt("--ring", 6); ALPHA = opt("--alpha", 0.5)
SNAP = os.path.join(os.path.dirname(os.path.abspath(__file__)), "orox_v3_T334_weights_orig.json")
ob = bpy.data.objects["Orox_body"]; me = ob.data
names = [g.name for g in ob.vertex_groups]; gi = {n: i for i, n in enumerate(names)}
nv = len(me.vertices)
if not os.path.exists(SNAP):
    json.dump({str(v.index): {names[g.group]: g.weight for g in v.groups} for v in me.vertices}, open(SNAP, "w"))
W0 = json.load(open(SNAP))
W = np.zeros((nv, len(names)))
for k, d in W0.items():
    for n, w in d.items(): W[int(k), gi[n]] = w
TRUNK = [gi[n] for n in ("hips", "spine", "chest")]
dom = W.argmax(1); istr = np.isin(dom, TRUNK)
nb = [[] for _ in range(nv)]
for e in me.edges:
    a, b = e.vertices; nb[a].append(b); nb[b].append(a)
seed = {i for i in range(nv) if istr[i] and any(dom[j] != dom[i] and dom[j] in TRUNK for j in nb[i])}
seed = {i for i in seed if dom[i] in (gi["hips"], gi["spine"])}
dist = {i: 0 for i in seed}; fr = list(seed)
for r in range(RING):
    nxt = []
    for i in fr:
        for j in nb[i]:
            if j not in dist and istr[j]: dist[j] = r + 1; nxt.append(j)
    fr = nxt
band = np.array(sorted(dist)); print("band", len(band), "seeds", len(seed))
Wn = W.copy()
for _ in range(ITERS):
    mean = np.array([Wn[nb[i]].mean(0) if nb[i] else Wn[i] for i in band])
    Wn[band] = (1 - ALPHA) * Wn[band] + ALPHA * mean
ch = 0
for i in band:
    w = Wn[i].copy(); w[w < 0.03] = 0
    top = np.argsort(w)[::-1][:4]; keep = np.zeros_like(w); keep[top] = w[top]
    s = keep.sum()
    if s <= 0: continue
    keep /= s
    for g in range(len(names)):
        if keep[g] > 0: ob.vertex_groups[g].add([int(i)], float(keep[g]), "REPLACE")
        elif W[i, g] > 0 or Wn[i, g] > 0:
            try: ob.vertex_groups[g].remove([int(i)])
            except RuntimeError: pass
    ch += 1
print("changed", ch)
if "--save" in argv:
    bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath); print("SAVED")
