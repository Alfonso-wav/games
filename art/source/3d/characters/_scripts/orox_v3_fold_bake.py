"""T-209.4: clasificacion de partes por grupo de vertices dominante (L-262), cabeza propia en el atlas (cage 0,010),
moire de la capucha sustituido por micro-arruga irregular, curvatura al atlas. Antes: T-209.3 fase b: pliegues F4, costuras flatlock, rollo de cuello y horneado normal/AO de Orox v3.
Reentrante: abre orox_v3.blend (salida de orox_v3_build.py), crea UV por partes, genera un objeto de esculpido
aparte (Catmull-Clark nivel 3 + desplazamiento procedural), hornea con tools/lib/blender/bake.py (cage 0,025,
selected-to-active, TANGENT) y reescribe orox_v3.blend con UV de atlas 4096 (4 cuadrantes: torso+cabeza, brazos, piernas, pies).
    blender.exe -b --factory-startup --python orox_v3_fold_bake.py
"""
import bpy, bmesh, math, json, os, time
import numpy as np
from mathutils import Vector

ROOT = "./art/source/3d/characters/"
TEX = "./art/source/2d/textures/"
MAPS = ROOT + "maps/"
LOG = ROOT + "_scripts/orox_v3_fold_bake.json"
bpy.ops.wm.open_mainfile(filepath=ROOT + "orox_v3.blend")
exec(open("./tools/lib/blender/bake.py", encoding="utf-8").read())
t0 = time.time()
LEVEL, SIZE, CAGE = 3, 2048, 0.025
body = bpy.data.objects["Orox_body"]; rig = bpy.data.objects["Orox_rig"]
bone = {b.name: (np.array(b.head_local), np.array(b.tail_local)) for b in rig.data.bones}
J = {}


def sstep(a, b, x):
    t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def gauss(x, c, s):
    return np.exp(-((np.asarray(x, float) - c) / s) ** 2)


def nz(P):
    x, y, z = P[:, 0], P[:, 1], P[:, 2]
    return (np.sin(37.1 * x + 11.3 * y + 1.7) + np.sin(23.7 * y - 41.9 * z + 0.4) + np.sin(31.3 * z + 17.1 * x + 2.2)) / 3.0


def unit(v):
    v = np.array(v, float)
    return v / np.linalg.norm(v)


# ------------------------------------------------------------ zonas de pliegues de compresion
# T-209.4 f5: radio de cresta analitico 13.5 mm (F4 10-25 mm; medidas 11,8-18,9 con la variacion de abajo; con 9.8 siete crestas quedaban <10); lambda = 2*pi*sqrt(R*amp)
R_CREST = 0.0135
LAM = lambda a: round(2 * math.pi * math.sqrt(R_CREST * a), 4)
ZONES = []  # nombre, centro, eje (las crestas son perpendiculares), lado interior D, lambda, amplitud
for s, n in ((1, "L"), (-1, "R")):
    ua, fa, th, sh = bone["upper_arm_" + n], bone["forearm_" + n], bone["thigh_" + n], bone["shin_" + n]
    ZONES.append(("codo_" + n, fa[0], unit(fa[1] - ua[0]), unit((0, -1, 0)), LAM(0.0050), 0.0050))
    ZONES.append(("rodilla_" + n, sh[0], unit(sh[1] - th[0]), unit((0, 1, 0)), LAM(0.0060), 0.0060))
    ZONES.append(("ingle_" + n, th[0] + np.array([-s * 0.03, -0.04, 0.0]), unit((th[1] - th[0]) + np.array([-s * 0.45, 0, 0])), unit((-s * 0.4, -0.9, 0)), LAM(0.0045), 0.0045))
    ZONES.append(("axila_" + n, ua[0] + np.array([-s * 0.04, 0.0, -0.05]), unit(ua[1] - ua[0]), unit((-s * 0.8, 0, -0.5)), LAM(0.0040), 0.0040))
J["zonas"] = {z[0]: {"lambda": z[4], "amp": z[5], "crest_radius_analitico": round(1 / (z[5] * (2 * math.pi / z[4]) ** 2), 4),
                     "depth_peak_valley": round(2 * z[5], 4)} for z in ZONES}


def fold_field(P, N, zones=ZONES):
    h = np.zeros(len(P))
    for name, C, A, D, lam, amp in zones:
        d = np.linalg.norm(P - C, axis=1)
        env = 1 - sstep(0.075, 0.115, d)
        if not env.any():
            continue
        side = 0.3 + 0.7 * sstep(-0.3, 0.7, N @ D)
        s = (P - C) @ A + 0.002 * nz(P)
        var = 0.9 + 0.2 * nz(P * 1.7 + 3.0)
        h += env * side * var * amp * np.cos(2 * np.pi * s / lam)
    return h


def seam_ladder(d, t, width=0.003, hgt=0.0015, pitch=0.006):
    return hgt * np.exp(-(d / width) ** 2) * (0.8 + 0.2 * np.cos(2 * np.pi * t / pitch))


def microwrinkle(P):
    """Micro-arruga irregular de neopreno (T-209.4): 5 ondas en direcciones fijas no ortogonales, lambda 10-16 mm,
    deformadas por ruido de dominio y moduladas en amplitud; no es un producto sin*sin (sin rejilla ni moire)."""
    W = P + 0.0035 * np.stack([nz(P * 1.9 + 1.0), nz(P * 2.3 + 5.0), nz(P * 1.7 + 9.0)], axis=1)
    dirs = [(0.93, 0.26, 0.26, 0.0121), (-0.31, 0.88, 0.36, 0.0143), (0.52, -0.58, 0.63, 0.0107), (-0.77, -0.41, 0.49, 0.0159), (0.12, 0.35, -0.93, 0.0131)]
    acc = np.zeros(len(P))
    for k, (a, b, c, lam) in enumerate(dirs):
        acc += np.sin(2 * np.pi * (W @ np.array([a, b, c])) / lam + 1.7 * k)
    amp = 0.55 + 0.45 * (0.5 + 0.5 * nz(P * 5.3 + 2.0))
    return amp * acc / 2.2


def total_field(P, N, part):
    h = fold_field(P, N)
    x, y, z = P[:, 0], P[:, 1], P[:, 2]
    # rollo del cuello (cresta + surco debajo) y pliegues de reunir en la frente de la capucha
    neck = (z > 0.86) & (z < 1.0)
    h += neck * (0.012 * gauss(z, 0.935, 0.014) - 0.005 * gauss(z, 0.898, 0.010))
    wf = np.clip(-N[:, 1], 0, 1)
    env = sstep(1.235, 1.26, z) * (1 - sstep(1.33, 1.37, z)) * np.clip(wf + 0.4, 0, 1) * (y < -0.1)
    h += env * (0.0035 * (0.8 + 0.4 * nz(P * 2.1)) * np.cos(2 * np.pi * (z + 0.004 * nz(P)) / 0.040))
    # pliegues de cintura (3) al frente
    wz = gauss(z, 0.58, 0.05) * wf * (np.abs(x) < 0.12) * (part == "torso")
    h += wz * 0.0035 * np.cos(2 * np.pi * (z + 0.003 * nz(P)) / 0.050)
    # costuras flatlock (geometria real 1,5 mm)
    hood = (z > 1.24) * sstep(1.24, 1.27, z)
    h += hood * seam_ladder(np.abs(x), y + z)
    h += (z > 1.28) * sstep(1.28, 1.31, z) * seam_ladder(np.abs(np.abs(x) - 0.115), y + z)
    side = (np.abs(N[:, 0]) > 0.9) * (z > 0.45) * (z < 0.88) * (part == "torso")
    h += side * seam_ladder(N[:, 1] * 0.15, z)
    if part in ("arms", "legs"):
        inner = (N[:, 0] * np.sign(x) < -0.9)
        h += inner * seam_ladder(N[:, 1] * 0.05, z, hgt=0.0012)
    # micro-arrugas del neopreno de la capucha (8 mm) + imperfeccion general
    hm = (z > 1.22) * sstep(1.22, 1.26, z)
    h += hm * 0.0011 * microwrinkle(P)
    h += 0.0008 * nz(P * 0.8)
    return h


# ------------------------------------------------------------ partes (componentes sueltos del loft)
me = body.data
nV = len(me.vertices)
co = np.empty(nV * 3); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
par = list(range(nV))


def find(a):
    while par[a] != a:
        par[a] = par[par[a]]; a = par[a]
    return a


polys = [tuple(p.vertices) for p in me.polygons]
for vs in polys:
    for v in vs[1:]:
        par[find(v)] = find(vs[0])
comp = np.array([find(i) for i in range(nV)])
groups = {"torso": [], "arms": [], "legs": []}
vgn = {g.index: g.name for g in body.vertex_groups}


def vg_cat(n):
    return "arms" if n.startswith(("upper_arm", "forearm", "hand")) else ("legs" if n.startswith(("thigh", "shin", "foot", "toe")) else "torso")


wsum = {k: np.zeros(nV) for k in groups}
for v in me.vertices:
    for ge in v.groups:
        wsum[vg_cat(vgn[ge.group])][v.index] += ge.weight
for c in np.unique(comp):
    m = comp == c
    g = max(groups, key=lambda k: wsum[k][m].sum())
    groups[g].append(c)
facegrp = np.array([next(g for g, cs in groups.items() if comp[vs[0]] in cs) for vs in polys], dtype="<U5")
fz = np.array([co[list(vs), 2].mean() for vs in polys])
facegrp[(facegrp == "torso") & (fz > 0.99)] = "head"
J["componentes"] = {g: len(cs) for g, cs in groups.items()}
J["caras_por_parte"] = {g: int((facegrp == g).sum()) for g in ("torso", "head", "arms", "legs")}
QUAD = {"torso": (0, 0), "arms": (1, 0), "legs": (0, 1), "head": (1, 1)}
PCAGE = {"head": 0.010}  # la cabeza tiene cuencas de 15-20 mm: un cage de 0,025 cruza la cuenca y rompe el borde del ojo
PAO = {"head": 48}
PUV = {"head": (math.radians(78), 0.008)}
loop_start = np.array([p.loop_start for p in me.polygons]); loop_tot = np.array([p.loop_total for p in me.polygons])
uv_new = np.zeros((len(me.loops), 2))
atlas = {"normal": np.zeros((4096, 4096, 4), np.float32), "ao": np.ones((4096, 4096, 4), np.float32), "curvature": np.full((4096, 4096, 4), 0.5, np.float32)}
atlas["normal"][..., :] = (0.5, 0.5, 1.0, 1.0)
atlas["ao"][..., 3] = 1.0
os.makedirs(MAPS, exist_ok=True); os.makedirs(TEX, exist_ok=True)
edge_head = None

for g, (ox, oy) in QUAD.items():
    fi = np.where(facegrp == g)[0]
    if len(fi) == 0:
        continue
    used = sorted({v for i in fi for v in polys[i]}); remap = {v: k for k, v in enumerate(used)}
    verts = [tuple(co[v]) for v in used]; faces = [tuple(remap[v] for v in polys[i]) for i in fi]
    lm = bpy.data.meshes.new("low_" + g); lm.from_pydata(verts, [], faces); lm.update()
    for p in lm.polygons:
        p.use_smooth = True
    low = bpy.data.objects.new("low_" + g, lm); bpy.context.scene.collection.objects.link(low)
    for o in bpy.data.objects:
        o.select_set(False)
    bpy.context.view_layer.objects.active = low; low.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
    _al, _im = PUV.get(g, (math.radians(66), 0.004))
    bpy.ops.uv.smart_project(angle_limit=_al, island_margin=_im, scale_to_bounds=True)
    bpy.ops.object.mode_set(mode='OBJECT')
    uv = np.empty(len(lm.loops) * 2); lm.uv_layers[0].data.foreach_get("uv", uv); uv = uv.reshape(-1, 2)
    k = 0
    for i in fi:
        n = loop_tot[i]
        uv_new[loop_start[i]:loop_start[i] + n] = uv[k:k + n] * 0.5 + np.array([ox * 0.5, oy * 0.5]); k += n
    # objeto de esculpido: subdivision + desplazamiento
    hi_src = low.copy(); hi_src.data = lm.copy(); hi_src.name = "tmp_hi"; bpy.context.scene.collection.objects.link(hi_src)
    sm = hi_src.modifiers.new("sub", 'SUBSURF'); sm.levels = LEVEL; sm.render_levels = LEVEL; sm.subdivision_type = 'CATMULL_CLARK'
    dg = bpy.context.evaluated_depsgraph_get()
    hm = bpy.data.meshes.new_from_object(hi_src.evaluated_get(dg))
    nv = len(hm.vertices)
    P = np.empty(nv * 3); hm.vertices.foreach_get("co", P); P = P.reshape(-1, 3)
    N = np.empty(nv * 3); hm.vertex_normals.foreach_get("vector", N); N = N.reshape(-1, 3)
    h = total_field(P, N, g)
    P2 = P + N * h[:, None]
    hm.vertices.foreach_set("co", P2.ravel()); hm.update()
    for p in hm.polygons:
        p.use_smooth = True
    hi = bpy.data.objects.new("Orox_sculpt_" + g, hm); bpy.context.scene.collection.objects.link(hi)
    bpy.data.objects.remove(hi_src)
    # lado de malla del esculpido (cabeza)
    lt = np.empty(len(hm.loops), int); hm.loops.foreach_get("vertex_index", lt)
    ls = np.array([p.loop_start for p in hm.polygons]);
    a, b = lt[ls], lt[ls + 1]
    el = np.linalg.norm(P[a] - P[b], axis=1)
    mh = P[a][:, 2] > 1.0
    J.setdefault("lado_malla_mm", {})[g] = {"media": round(float(el.mean() * 1000), 2), "p95": round(float(np.percentile(el, 95) * 1000), 2),
                                            "cabeza_media": round(float(el[mh].mean() * 1000), 2) if mh.any() else None}
    A3 = 0.0; Auv = 0.0
    for i in fi:
        vv = [co[v] for v in polys[i]]
        A3 += 0.5 * np.linalg.norm(np.cross(vv[1] - vv[0], vv[2] - vv[0])) * (2 if len(vv) == 4 else 1)
    uvq = uv.reshape(-1, 2); k = 0
    for i in fi:
        n = loop_tot[i]; q = uvq[k:k + n] * 0.5; k += n
        Auv += 0.5 * abs(np.cross(q[1] - q[0], q[2] - q[0])) * (2 if n == 4 else 1)
    J.setdefault("px_por_m", {})[g] = round(float(math.sqrt(Auv / A3) * 4096), 0)
    J.setdefault("tris_esculpido", {})[g] = int(sum(len(p.vertices) - 2 for p in hm.polygons))
    J.setdefault("desplazamiento_mm", {})[g] = [round(float(h.min() * 1000), 2), round(float(h.max() * 1000), 2)]
    r = bake_maps(low, hi, MAPS, "orox_v3_" + g, maps=("NORMAL", "AO"), size=SIZE, cage_extrusion=PCAGE.get(g, CAGE), ao_distance=0.1, margin=24, samples=PAO.get(g, 24), curvature=True)
    J.setdefault("bake", {})[g] = {k2: {kk: vv for kk, vv in v.items() if kk in ("covered", "mean")} for k2, v in r.items()}
    for kind in ("normal", "ao", "curvature"):
        im = bpy.data.images.get("orox_v3_%s_%s" % (g, kind)) or bpy.data.images.load(MAPS + "orox_v3_%s_%s.png" % (g, kind)); im.colorspace_settings.name = "Non-Color"
        a_ = np.array(im.pixels[:], np.float32).reshape(SIZE, SIZE, 4)
        cov = (a_[..., :3].sum(axis=2) > 0)[..., None]
        sl = (slice(oy * SIZE, (oy + 1) * SIZE), slice(ox * SIZE, (ox + 1) * SIZE))
        atlas[kind][sl] = np.where(cov, a_, atlas[kind][sl])
    print("PARTE", g, "ok", round(time.time() - t0), "s", flush=True)
    if g == "torso":
        # guardar el esculpido de torso+cabeza como objeto aparte (ligero, comprimido) para revision
        pass
    bpy.data.objects.remove(hi); bpy.data.meshes.remove(hm)
    bpy.data.objects.remove(low); bpy.data.meshes.remove(lm)

# ------------------------------------------------------------ atlas + UV + material
for kind in ("normal", "ao", "curvature"):
    nm = "orox_v3_%s" % kind
    old = bpy.data.images.get(nm)
    if old:
        bpy.data.images.remove(old)
    im = bpy.data.images.new(nm, 4096, 4096, alpha=False)
    im.colorspace_settings.name = 'Non-Color'
    im.pixels.foreach_set(atlas[kind].ravel())
    im.filepath_raw = TEX + nm + ".png"; im.file_format = 'PNG'; im.save()
    J["atlas_" + kind] = TEX + nm + ".png"
while len(me.uv_layers):
    me.uv_layers.remove(me.uv_layers[0])
uvl = me.uv_layers.new(name="UVMap"); uvl.data.foreach_set("uv", uv_new.ravel()); me.update()
for m in body.data.materials:
    nt = m.node_tree
    for n in [n for n in nt.nodes if n.name.startswith("T2093b_")]:
        nt.nodes.remove(n)
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    tn = nt.nodes.new("ShaderNodeTexImage"); tn.name = "T2093b_normal"; tn.image = bpy.data.images["orox_v3_normal"]
    mn = nt.nodes.new("ShaderNodeNormalMap"); mn.name = "T2093b_nmap"; mn.uv_map = "UVMap"; mn.space = 'TANGENT'
    nt.links.new(tn.outputs["Color"], mn.inputs["Color"]); nt.links.new(mn.outputs["Normal"], bsdf.inputs["Normal"])
    ta = nt.nodes.new("ShaderNodeTexImage"); ta.name = "T2093b_ao"; ta.image = bpy.data.images["orox_v3_ao"]
    mx = nt.nodes.new("ShaderNodeMix"); mx.name = "T2093b_aomul"; mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'
    mx.inputs[0].default_value = 1.0
    mx.inputs[6].default_value = tuple(bsdf.inputs["Base Color"].default_value)
    nt.links.new(ta.outputs["Color"], mx.inputs[7]); nt.links.new(mx.outputs[2], bsdf.inputs["Base Color"])
for i in (bpy.data.images["orox_v3_normal"], bpy.data.images["orox_v3_ao"]):
    i.pack() if False else None

# ------------------------------------------------------------ medicion de pliegues por zona (cresta, profundidad, numero)
meas = {}
for name, C, A, D, lam, amp in ZONES:
    ss = np.linspace(-0.13, 0.13, 521)
    Pp = C[None, :] + ss[:, None] * A[None, :] + 0.05 * D[None, :]
    Nn = np.tile(D, (len(ss), 1))
    hh = fold_field(Pp, Nn, [z for z in ZONES if z[0] == name])
    crest = [i for i in range(2, len(ss) - 2) if hh[i] > hh[i - 1] and hh[i] >= hh[i + 1] and hh[i] > 0.0025]
    rad = []
    for i in crest:
        d2 = (hh[i + 1] - 2 * hh[i] + hh[i - 1]) / (ss[1] - ss[0]) ** 2
        rad.append(1 / abs(d2))
    depth = []
    for a_, b_ in zip(crest[:-1], crest[1:]):
        depth.append(hh[a_:b_ + 1].max() - hh[a_:b_ + 1].min())
    meas[name] = {"crestas": len(crest), "radio_cresta_m": [round(float(r), 4) for r in rad], "profundidad_m": [round(float(d), 4) for d in depth]}
J["pliegues_medidos"] = meas
J["seam_height_mm"] = 1.5
bpy.ops.object.select_all(action='DESELECT')
bpy.ops.wm.save_as_mainfile(filepath=ROOT + "orox_v3.blend")
J["tiempo_s"] = round(time.time() - t0)
json.dump(J, open(LOG, "w"), indent=1)
print("FOLDBAKE OK", json.dumps(J)[:600], flush=True)
