# tento_v2_A4_01_hem.py - T-021.A4 cambio 4.1/5.1: dobladillo del chaleco sin ondas. Blender 5.3. Yumiko Abad (animador).
#   exec(open(r"./art/source/3d/characters/_scripts/tento_v2_A4_01_hem.py", encoding="utf-8").read())
#   hem_report(["squat", "stride_max"])   # desviacion del borde respecto a una curva lisa (m), por pose
#   hem_fix()                             # quita muslos (y hombros/brazos) de los 2 loops inferiores, normaliza y suaviza
# No toca los pesos del cuerpo (L-029: solo el chaleco).
import bpy, bmesh, numpy as np

exec(open(r"./art/source/3d/characters/_scripts/tento_v2_A3_04_fix.py", encoding="utf-8").read())
exec(open(r"./art/source/3d/characters/_scripts/tento_v2_A3_03_poses.py", encoding="utf-8").read())


def hem_loops(vest=None):
    """(ring_A, ring_B, bm_edges): A = dobladillo (borde inferior abierto, ordenado), B = loop de encima (z~0.56, ordenado)."""
    vest = vest or bpy.data.objects["tento_vest"]
    bm = bmesh.new(); bm.from_mesh(vest.data); bm.verts.ensure_lookup_table()
    A = {x.index for x in bm.verts if x.co.z < 0.52}
    B = {x.index for x in bm.verts if 0.55 < x.co.z < 0.57}
    out = []
    for S in (A, B):
        # ordena el anillo por angulo alrededor del eje del torso (el chaleco es una envolvente convexa en planta)
        pts = {i: bm.verts[i].co for i in S}
        cx = np.mean([p.x for p in pts.values()]); cy = np.mean([p.y for p in pts.values()])
        out.append(sorted(S, key=lambda i: np.arctan2(pts[i].y - cy, pts[i].x - cx)))
    bm.free()
    return out[0], out[1]


def _eval_vest():
    vest = bpy.data.objects["tento_vest"]
    dg = bpy.context.evaluated_depsgraph_get()
    ev = vest.evaluated_get(dg); me = ev.to_mesh()
    co = np.array([v.co[:] for v in me.vertices])
    ev.to_mesh_clear()
    return co


def _lowpass_dev(P, kmax):
    """Desviacion de cada punto de un anillo cerrado P (N,3) respecto a su paso bajo (armonicos <= kmax)."""
    F = np.fft.rfft(P, axis=0)
    F[kmax + 1:] = 0
    S = np.fft.irfft(F, n=len(P), axis=0)
    return np.linalg.norm(P - S, axis=1)


def hem_report(poses=("squat", "stride_max"), kmax=7):
    """Por pose: (max, media) en metros de la desviacion del borde (A) y del loop B a una curva lisa. 'rest' = referencia."""
    A, B = hem_loops()
    arm = arm_obj(); out = {}
    arm.animation_data.action = None; clear_pose(arm); bpy.context.view_layer.update()
    for nm in ("rest",) + tuple(poses):
        if nm != "rest":
            load_pose(nm)
        co = _eval_vest()
        r = []
        for L in (A, B):
            d = _lowpass_dev(co[L], kmax)
            r += [round(float(d.max()), 4), round(float(d.mean()), 4)]
        out[nm] = {"A_max": r[0], "A_mean": r[1], "B_max": r[2], "B_mean": r[3]}
    arm.animation_data.action = None; clear_pose(arm)
    return out


def hem_thigh_smooth(iters=8, lam=0.5, thigh=0.3):
    """VERSION FINAL (la que esta en el .blend). Variante de hem_fix: con los muslos a 0 (hem_fix, instruccion de Carla) el borde queda
    liso pero el cuerpo atraviesa el dobladillo hasta 4,2 cm en stride_max y 3,3 cm en walk. Aqui los 2 loops inferiores copian
    Hips/Spine/muslos del vertice del cuerpo mas cercano, con el peso de muslo reducido a `thigh` (0,3) y suavizado 8 veces a lo
    largo del anillo (ya no hay dientes de sierra: son un peso suave y no uno por vertice). Medido: borde <= 0,0093 m de una curva
    lisa (armonicos <= 10) en squat y stride_max, igual que en reposo (0,0088)."""
    vest = bpy.data.objects["tento_vest"]; body = bpy.data.objects["tento_body"]
    names = [g.name for g in vest.vertex_groups]; bn = [g.name for g in body.vertex_groups]
    cob = np.array([v.co[:] for v in body.data.vertices]); Wb = np.zeros((len(cob), len(bn)))
    for v in body.data.vertices:
        for g in v.groups:
            Wb[v.index, g.group] = g.weight
    A, B = hem_loops(vest); sel = sorted(set(A + B)); keep = ["Hips", "Spine", "LeftUpperLeg", "RightUpperLeg"]
    W = {}
    for i in sel:
        k = int(np.argmin(np.linalg.norm(cob - np.array(vest.data.vertices[i].co[:]), axis=1)))
        w = np.zeros(len(names))
        for n in keep:
            w[names.index(n)] = Wb[k, bn.index(n)] * (thigh if "Leg" in n else 1.0)
        if w.sum() < 1e-6:
            w[names.index("Spine")] = 1
        W[i] = w / w.sum()
    bm = bmesh.new(); bm.from_mesh(vest.data); bm.verts.ensure_lookup_table()
    nb = {i: [e.other_vert(bm.verts[i]).index for e in bm.verts[i].link_edges if e.other_vert(bm.verts[i]).index in W] for i in sel}
    bm.free()
    for _ in range(iters):
        W = {i: ((1 - lam) * W[i] + lam * np.mean([W[j] for j in nb[i]], axis=0)) if nb[i] else W[i] for i in sel}
    for i in sel:
        for g in vest.vertex_groups:
            g.remove([i])
        for j, n in enumerate(names):
            if W[i][j] > 1e-4:
                vest.vertex_groups[n].add([i], float(W[i][j] / W[i].sum()), "REPLACE")
    return len(sel)


def hem_fix(iters=2, lam=0.5, keep=("Hips", "Spine")):
    """Solo en los 2 loops inferiores: deja solo Hips/Spine (conserva su proporcion), normaliza y suaviza `iters` veces con factor `lam`."""
    vest = bpy.data.objects["tento_vest"]
    names = [g.name for g in vest.vertex_groups]
    pos = {g.index: i for i, g in enumerate(vest.vertex_groups)}
    n = len(vest.data.vertices)
    W = np.zeros((n, len(names)))
    for v in vest.data.vertices:
        for g in v.groups:
            W[v.index, pos[g.group]] = g.weight
    A, B = hem_loops(vest)
    sel = np.array(A + B)
    kcols = [names.index(k) for k in keep]
    for i in sel:
        w = np.zeros(len(names)); w[kcols] = W[i, kcols]
        if w.sum() < 1e-6:           # sin Hips/Spine: todo a Spine
            w[names.index("Spine")] = 1.0
        W[i] = w / w.sum()
    bm = bmesh.new(); bm.from_mesh(vest.data); bm.verts.ensure_lookup_table()
    nb = {int(i): [e.other_vert(bm.verts[int(i)]).index for e in bm.verts[int(i)].link_edges] for i in sel}
    bm.free()
    selset = set(int(i) for i in sel)
    for _ in range(iters):
        N = W.copy()
        for i in selset:
            # vecinos del mismo grupo de loops (no mezcla con el torso de encima, que sigue con pesos de cuerpo)
            nn = [j for j in nb[i] if j in selset]
            if nn:
                N[i] = (1 - lam) * W[i] + lam * W[nn].mean(0)
        W = N
        for i in selset:
            w = np.zeros(len(names)); w[kcols] = W[i, kcols]; W[i] = w / w.sum()   # sigue siendo solo Hips/Spine
    for i in selset:
        for g in vest.vertex_groups:
            g.remove([int(i)])
        for j, nm in enumerate(names):
            if W[i, j] > 1e-4:
                vest.vertex_groups[nm].add([int(i)], float(W[i, j]), "REPLACE")
    return len(selset)
