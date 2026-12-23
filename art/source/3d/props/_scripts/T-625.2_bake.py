# T-625.2 horneado + mapas. blender -b desk.blend --python este.py  (no guarda el .blend). Reentrante (reescribe PNG).
import bpy, os, math, numpy as np
exec(open("./tools/lib/blender/bake.py", encoding="utf-8").read())
D = "./"; TA = D + "art/source/2d/textures/"; TG = D + "game/assets/textures/furniture_steampunk/"; N = "desk_pedestal_oak"
os.makedirs(TA, exist_ok=True); os.makedirs(TG, exist_ok=True); SZ = 2048
sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'
dg = bpy.context.evaluated_depsgraph_get()
SRC = [bpy.data.objects[n] for n in (N + "_body", N + "_metal", N + "_drawer_c")]
def joined(name):
    obs = []
    for o in SRC:
        c = o.copy(); c.data = o.evaluated_get(dg).to_mesh().copy(); c.parent = None; c.matrix_world = o.matrix_world.copy(); sc.collection.objects.link(c); obs.append(c)
    bpy.ops.object.select_all(action='DESELECT')
    for c in obs: c.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]; bpy.ops.object.join(); j = bpy.context.view_layer.objects.active; j.name = name; return j
hi = bpy.data.objects[N + "_high"]; hi.hide_set(False); hi.hide_viewport = False
# ---- A: normal (alto->bajo), AO, curvatura
if os.environ.get("FORCE_A") or not os.path.exists(TA + N + "_curvature.png"):
    lowA = joined("lowA"); lowA.data.materials.clear()
    r = bake_maps(lowA, hi, TA, N, maps=("NORMAL",), size=SZ, cage_extrusion=0.012, ao_distance=0.25, margin=8, samples=24, curvature=True)
    print("BAKE_A", {k: (v["covered"], v["mean"]) for k, v in r.items()})
    bpy.data.objects.remove(lowA)
else: print("BAKE_A saltado (cache)")
if sc.world is None: sc.world = bpy.data.worlds.new("bake_world")
sc.world.light_settings.distance = 0.25
# ---- B: pos, nrm, idx, bump con materiales temporales por ranura
lowB = joined("lowB"); names = [s.material.name for s in lowB.material_slots]; print("SLOTS", names)
def newimg(n, flt=True):
    im = bpy.data.images.new(n, SZ, SZ, alpha=True, float_buffer=flt); im.colorspace_settings.name = 'Non-Color'; return im
def height(nt, nm):
    tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); nt.links.new(tc.outputs['Object'], mp.inputs[0])
    def noise(sc3, det=4):
        n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Detail'].default_value = det; n.inputs['Roughness'].default_value = 0.6
        m = nt.nodes.new('ShaderNodeMapping'); m.inputs['Scale'].default_value = sc3; nt.links.new(tc.outputs['Object'], m.inputs[0]); nt.links.new(m.outputs[0], n.inputs['Vector']); return n
    if nm in ("sp_oak", "sp_mahogany"):
        a = noise((4, 700, 700)); b = noise((700, 4, 700)); g = nt.nodes.new('ShaderNodeNewGeometry')
        sp = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(g.outputs['Normal'], sp.inputs[0]); ab = nt.nodes.new('ShaderNodeMath'); ab.operation = 'ABSOLUTE'; nt.links.new(sp.outputs['X'], ab.inputs[0])
        gt = nt.nodes.new('ShaderNodeMath'); gt.operation = 'GREATER_THAN'; gt.inputs[1].default_value = 0.5; nt.links.new(ab.outputs[0], gt.inputs[0])
        mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'FLOAT'; nt.links.new(gt.outputs[0], mx.inputs['Factor']); nt.links.new(a.outputs['Fac'], mx.inputs['A']); nt.links.new(b.outputs['Fac'], mx.inputs['B']); return mx.outputs['Result'], 0.25
    if nm == "sp_leather":
        v = nt.nodes.new('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value = 260; nt.links.new(tc.outputs['Object'], v.inputs['Vector']); return v.outputs['Distance'], 0.6
    n = noise((900, 900, 900), 2); return n.outputs['Fac'], 0.06
def tmat(nm, mode, k, img):
    m = bpy.data.materials.new("T_%s_%s" % (mode, nm)); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial'); im = nt.nodes.new('ShaderNodeTexImage'); im.image = img; nt.nodes.active = im
    if mode == 'bump':
        bs = nt.nodes.new('ShaderNodeBsdfPrincipled'); nt.links.new(bs.outputs[0], out.inputs[0]); h, st = height(nt, nm)
        bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = st; bp.inputs['Distance'].default_value = 0.001; nt.links.new(h, bp.inputs['Height']); nt.links.new(bp.outputs[0], bs.inputs['Normal'])
    else:
        em = nt.nodes.new('ShaderNodeEmission'); nt.links.new(em.outputs[0], out.inputs[0])
        if mode == 'pos' or mode == 'nrm':
            g = nt.nodes.new('ShaderNodeNewGeometry'); vm = nt.nodes.new('ShaderNodeVectorMath'); vm.operation = 'MULTIPLY_ADD'
            if mode == 'pos': nt.links.new(g.outputs['Position'], vm.inputs[0]); vm.inputs[1].default_value = (1 / 1.42, 1 / 0.8, 1 / 1.1); vm.inputs[2].default_value = (0.71 / 1.42, 0.4 / 0.8, 0)
            else: nt.links.new(g.outputs['Normal'], vm.inputs[0]); vm.inputs[1].default_value = (0.5, 0.5, 0.5); vm.inputs[2].default_value = (0.5, 0.5, 0.5)
            nt.links.new(vm.outputs[0], em.inputs['Color'])
        else: v = (k + 1) / 10.0; em.inputs['Color'].default_value = (v, v, v, 1)
    return m
def do_bake(mode, btype, flt=True):
    img = newimg("img_" + mode, flt)
    for i, s in enumerate(lowB.material_slots): s.material = tmat(names[i], mode, i, img)
    sc.cycles.samples = 4 if btype == 'EMIT' else 24
    bpy.ops.object.bake(type=btype, normal_space='TANGENT', margin=8, margin_type='EXTEND', use_clear=True, use_selected_to_active=False)
    a = np.empty(SZ * SZ * 4, np.float32); img.pixels.foreach_get(a); return a.reshape(SZ, SZ, 4)
bpy.ops.object.select_all(action='DESELECT'); lowB.select_set(True); bpy.context.view_layer.objects.active = lowB
CB = TA + "_bakeB.npz"
if os.path.exists(CB) and not os.environ.get("FORCE_B"):
    z_ = np.load(CB); pos, nrm, idxm, bump, aoB = [z_[k_] for k_ in ("pos", "nrm", "idx", "bump", "ao")]; print("BAKE_B cache")
else:
    pos = do_bake('pos', 'EMIT'); nrm = do_bake('nrm', 'EMIT'); idxm = do_bake('idx', 'EMIT'); bump = do_bake('bump', 'NORMAL'); aoB = do_bake('ao', 'AO')
    np.savez_compressed(CB, pos=pos, nrm=nrm, idx=idxm, bump=bump, ao=aoB)
# ---- densidad de texel
me = lowB.data; uv = me.uv_layers.active.data; dens = {"all": [], "pad": [], "lock": []}; warea = []
for p in me.polygons:
    if p.area < 1e-5: continue
    ua = 0.0; pts = [uv[l].uv for l in p.loop_indices]
    for i in range(len(pts)): ua += pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1]
    d = math.sqrt(abs(ua) / 2 * SZ * SZ / p.area); nm = names[p.material_index]; c = p.center; dens["all"].append(d); warea.append(p.area)
    if nm == "sp_leather" and p.normal.z > 0.9 and p.area > 0.005: dens["pad"].append(d)
    if nm == "sp_brass" and p.normal.x > 0.9 and 0.67 < c.x < 0.68 and p.area > 0.015: dens["lock"].append(d)
_o = np.argsort(dens["all"]); _w = np.cumsum(np.array(warea)[_o]); print("DENS area-weighted median", round(float(np.array(dens["all"])[_o][np.searchsorted(_w, _w[-1] / 2)])), "p10", round(float(np.array(dens["all"])[_o][np.searchsorted(_w, _w[-1] * 0.1)])))
for k, v in dens.items():
    if v: v = np.array(v); print("DENS", k, "n", len(v), "median", round(float(np.median(v))), "p10", round(float(np.percentile(v, 10))), "min", round(float(v.min())))
# ---- combinar
cov = idxm[..., 0] > 0.05; k = np.clip(np.round(idxm[..., 0] * 10) - 1, 0, 5).astype(int)
P = np.stack([pos[..., 0] * 1.42 - 0.71, pos[..., 1] * 0.8 - 0.4, pos[..., 2] * 1.1], -1); Nn = nrm[..., :3] * 2 - 1
def save(path, a, alpha=None):
    im = bpy.data.images.new(os.path.basename(path), SZ, SZ, alpha=True); im.colorspace_settings.name = 'Non-Color'; im.alpha_mode = 'CHANNEL_PACKED'
    o = np.ones((SZ, SZ, 4), np.float32); o[..., :a.shape[-1]] = a; im.pixels.foreach_set(o.ravel()); im.update()
    im.filepath_raw = path; im.file_format = 'PNG'; im.save(); print("PNG", path)
def rd(path):
    im = bpy.data.images.load(path); a = np.empty(SZ * SZ * 4, np.float32); im.pixels.foreach_get(a); return a.reshape(SZ, SZ, 4)
A = rd(TA + N + "_normal.png"); ao = aoB[..., 0]; cu = rd(TA + N + "_curvature.png")[..., 0]
# normal = alto->bajo + bump de material (suma de desviaciones, UDN)
nx = (A[..., 0] * 2 - 1) + (bump[..., 0] * 2 - 1); ny = (A[..., 1] * 2 - 1) + (bump[..., 1] * 2 - 1); nz = np.maximum(A[..., 2] * 2 - 1, 0.2)
l = np.sqrt(nx * nx + ny * ny + nz * nz); fin = np.stack([nx / l * 0.5 + 0.5, ny / l * 0.5 + 0.5, nz / l * 0.5 + 0.5], -1); fin[~cov] = (0.5, 0.5, 1.0)
save(TG + N + "_normal.png", fin)
save(TA + N + "_mask.png", np.stack([(k / 5.0), cov.astype(np.float32), np.zeros_like(ao)], -1))
rng = np.random.RandomState(7); F = rng.uniform(20, 140, (12, 3)); PH = rng.uniform(0, 6.28, 12)
def noise(P, s=1.0):
    q = P * s; acc = 0
    for i in range(12): acc = acc + np.sin(q @ (F[i] / 8.0) + PH[i])
    return acc / 12.0 * 0.5 + 0.5
x, y, z = P[..., 0], P[..., 1], P[..., 2]; TOP = 0.76
top = (Nn[..., 2] > 0.9) & (z > 0.757) & (z < 0.7605); pad = top & (k == 2); wood = top & (k == 0) & ~((np.abs(x) < 0.451) & (y > -0.311) & (y < 0.191))
# R: aristas (curvatura + D1: canto delantero pulido, mas ancho ante el hueco de rodillas)
edge = np.clip((cu - 0.5) * 6, 0, 1)
band = (z > 0.745) & (((np.abs(x) < 0.30) & (y < -0.352)) | ((np.abs(x) >= 0.30) & (y < -0.367)))
edge = np.maximum(edge, band.astype(np.float32) * (0.7 + 0.3 * noise(P, 1.5)))
# G: suciedad = grietas (AO) + altura (suelo a 0,20 m) + hollin bajo la bombilla
grime = np.clip(1 - z / 0.20, 0, 1) * (0.35 + 0.5 * noise(P, 2.0))
bulb = np.array([0.662, 0.06, 0.935]); db = np.linalg.norm(P - bulb, axis=-1); soot = np.clip(1 - db / 0.30, 0, 1) ** 1.3 * np.where(Nn[..., 2] < -0.3, 1.0, 0.55)
dirt = np.clip(0.6 * (1 - ao) ** 1.2 + grime + soot * 0.9, 0, 1)
# B: barniz levantado / craquelado: alrededor del racor y bajo la bombilla, y grietas del tapete (franja de 0,08 m del borde delantero)
def cracks(u, v, s, w):
    wu = u * s + 1.6 * noise(P, 3.0); wv = v * s + 1.6 * noise(P, 3.7); return (np.abs(np.sin(wu)) * np.abs(np.sin(wv + 0.5 * wu)) < w).astype(np.float32)
fit = np.array([-0.30, 0.347, 0.7425]); df = np.linalg.norm(P - fit, axis=-1)
zone = ((df < 0.12) | (db < 0.14)) & ~pad
lift = zone.astype(np.float32) * cracks(x, y + z, 220, 0.05) * np.clip(1.5 - np.minimum(df, db) / 0.08, 0, 1)
wrist = pad & (y < -0.23)
lift = np.maximum(lift, wrist.astype(np.float32) * cracks(x, y, 180, 0.07)) 
lift = np.maximum(lift, (top & (k == 0)).astype(np.float32) * np.clip(noise(P, 1.2) - 0.62, 0, 1) * 2)
# A: manchas del tablero (cerco de taza O 0,08; tinta que llega al tapete; quemadura de 0,04 en el canto; fuga bajo el racor)
def disc(cx, cy, r, soft=0.004): return np.clip(1 - (np.hypot(x - cx, y - cy) - r) / soft, 0, 1)
ring = np.clip(1 - np.abs(np.hypot(x + 0.50, y + 0.20) - 0.04) / 0.0035, 0, 1) * 0.9 + disc(-0.50, -0.20, 0.037) * 0.18
ink = np.clip(1 - np.hypot((x - 0.43) / 0.045, (y + 0.07) / 0.09) + 0.35 * noise(P, 2.5) - 0.2, 0, 1)
burn = np.clip(1 - np.hypot(x + 0.55, y + 0.372) / 0.02, 0, 1) * (z > 0.735)
leak = np.clip(1 - np.hypot(x - fit[0], y - fit[1]) / 0.05, 0, 1) * (Nn[..., 2] > 0.3) * (z > 0.74) * 0.9
stain = np.clip(np.maximum.reduce([(ring + ink * 0.9) * wood, burn, leak]) , 0, 1)
stain = np.maximum(stain, np.clip((noise(P, 0.8) - 0.7) * 2, 0, 0.4) * wood)
wear = np.stack([edge, dirt, lift, stain], -1); wear[~cov] = 0
save(TG + N + "_wear.png", wear)
# ORM: R = AO, G = rugosidad, B = metal
base_r = np.array([0.60, 0.58, 0.70, 0.42, 0.45, 0.55], np.float32)[k]; metal = np.array([0, 0, 0, 1, 1, 0], np.float32)[k]
rough = base_r + 0.18 * lift + 0.10 * dirt - 0.12 * edge * metal - 0.06 * edge * (1 - metal)
rough = np.where(metal > 0, np.clip(rough, 0.30, 0.9), np.clip(rough, 0.55, 0.95)); met = np.clip(metal * (1 - 0.35 * dirt) , 0, 1)
orm = np.stack([np.clip(ao, 0, 1), rough, met], -1); orm[~cov] = (1, 0.7, 0)
save(TG + N + "_orm.png", orm)
print("STATS wear mean", wear[cov].mean(0).round(3), "edge>0.5 front-band px", int(band.sum()), "rough min/max", rough[cov].min().round(3), rough[cov].max().round(3))
