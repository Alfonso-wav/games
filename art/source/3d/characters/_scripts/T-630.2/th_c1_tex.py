# T-630.2 fase C1: texturas procedurales (albedo, normal, ORM), ojos, pelo y materiales del humano diminuto.
# Reentrante: lee work/th_b1.blend y escribe work/th_c1.blend + PNG en art/source/2d/textures/.
# Hornea un mapa de posiciones por UV (Cycles, emision) y pinta con ruido 3D en numpy.
import bpy, os, math, numpy as np
from mathutils import Vector

WORK = "C:/Users/usuario/humano_lab/work"
TEX = "./art/source/2d/textures"
RES = 2048
def log(*a): print("[C1]", *a, flush=True)

bpy.ops.wm.open_mainfile(filepath=WORK + "/th_b1.blend")
sc = bpy.context.scene
lm = dict(sc["lm"])
htop, chin, hh, eye_z, ytip, tipz, yc, lsign = [lm[k] for k in ("htop", "chin", "hh", "eye_z", "ytip", "tipz", "yc", "lsign")]
log("lm", {k: (round(v, 4) if isinstance(v, float) else v) for k, v in lm.items() if k != "T"})
body = bpy.data.objects["TinyHuman_body"]
sc.render.engine = 'CYCLES'; sc.cycles.samples = 1; sc.cycles.device = 'CPU'

# ---------- 1) mapa de posiciones (espacio del objeto) ----------
posimg = bpy.data.images.new("pos", RES, RES, alpha=False, float_buffer=True); posimg.colorspace_settings.name = 'Non-Color'
pm = bpy.data.materials.new("posmat"); pm.use_nodes = True
nt = pm.node_tree; nt.nodes.clear()
g = nt.nodes.new("ShaderNodeNewGeometry"); em = nt.nodes.new("ShaderNodeEmission"); out = nt.nodes.new("ShaderNodeOutputMaterial")
nt.links.new(g.outputs["Position"], em.inputs["Color"]); nt.links.new(em.outputs[0], out.inputs[0])
tn = nt.nodes.new("ShaderNodeTexImage"); tn.image = posimg; nt.nodes.active = tn
body.data.materials.clear(); body.data.materials.append(pm)
for o in bpy.data.objects: o.select_set(False)
body.select_set(True); bpy.context.view_layer.objects.active = body
bpy.ops.object.bake(type='EMIT', margin=24, margin_type='EXTEND', use_clear=True)
P = np.empty(RES * RES * 4, np.float32); posimg.pixels.foreach_get(P); P = P.reshape(RES, RES, 4)[..., :3].copy()
log("pos bake", float(P[..., 2].min()), float(P[..., 2].max()))
X, Y, Z = P[..., 0], P[..., 1], P[..., 2]

# ---------- 2) ruido 3D vectorizado ----------
def _h(ix, iy, iz):
    n = (ix.astype(np.int64) * 374761393 + iy.astype(np.int64) * 668265263 + iz.astype(np.int64) * 1274126177) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    n = (n ^ (n >> 16)) & 0xFFFFFFFF
    return (n / 4294967295.0).astype(np.float32)
def vnoise(x, y, z):
    ix, iy, iz = np.floor(x), np.floor(y), np.floor(z)
    fx, fy, fz = x - ix, y - iy, z - iz
    fx, fy, fz = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy), fz * fz * (3 - 2 * fz)
    r = 0
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                w = (fx if dx else 1 - fx) * (fy if dy else 1 - fy) * (fz if dz else 1 - fz)
                r = r + w * _h(ix + dx, iy + dy, iz + dz)
    return r
def fbm(freq, oct=3, sx=1.0, sy=1.0, sz=1.0, off=0.0):
    a, tot, r = 1.0, 0.0, 0
    for k in range(oct):
        f = freq * (2 ** k)
        r = r + a * vnoise(X * f * sx + off + 17.3 * k, Y * f * sy + off, Z * f * sz + off - 5.1 * k); tot += a; a *= 0.5
    return r / tot
def sm(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def hexc(h): return np.array([int(h[i:i + 2], 16) / 255.0 for i in (1, 3, 5)], np.float32)
def mix(c, col, a): return c * (1 - a[..., None]) + col * a[..., None]

# ---------- 3) mascaras ----------
front = sm(yc - 0.01, yc - 0.05, Y)
face = front * sm(chin - 0.03, chin + 0.01, Z) * (1 - sm(htop - 0.012, htop - 0.004, Z)) * (1 - sm(0.07, 0.085, np.abs(X)))
mouth_z = chin + 0.30 * hh
n_lo = fbm(60, 3); n_mid = fbm(250, 3); n_hi = fbm(1500, 2, off=3.3)
# quemadura en su lado izquierdo (+X): temporal -> mejilla -> oreja -> cuello -> clavicula
pts = [(0.066, eye_z + 0.030), (0.074, eye_z - 0.010), (0.070, eye_z - 0.045), (0.060, chin - 0.010), (0.062, 1.51), (0.090, 1.44)]
def segd(px, pz, a, b):
    ax, az = a; bx, bz = b; dx, dz = bx - ax, bz - az
    t = np.clip(((px - ax) * dx + (pz - az) * dz) / (dx * dx + dz * dz), 0, 1)
    return np.hypot(px - (ax + t * dx), pz - (az + t * dz))
dmin = np.full(X.shape, 9.0, np.float32)
for a, b in zip(pts[:-1], pts[1:]): dmin = np.minimum(dmin, segd(X, Z, a, b))
wburn = 0.020 + 0.012 * sm(chin, eye_z, Z)
dd = dmin + 0.007 * (fbm(90, 3, off=9.0) - 0.5) * 2
burn = (1 - sm(wburn * 0.75, wburn, dd)) * sm(0.02, 0.05, X * lsign) * (1 - sm(yc + 0.03, yc + 0.07, Y)) * (1 - sm(0.115, 0.14, np.abs(X))) * sm(1.40, 1.43, Z)
burn *= (1 - sm(0.8 * 1.0 + 0.7, 2.0, Z))  # nada por encima del craneo
log("burn px", int((burn > 0.5).sum()))
# barba: tercio inferior de la cara y cuello alto, a parches, no sobre la quemadura
patch = sm(0.42, 0.62, fbm(45, 3, off=2.0))
beard_zone = front * sm(tipz - 0.004, tipz - 0.014, Z) * sm(chin - 0.05, chin - 0.012, Z) * (1 - sm(0.07, 0.09, np.abs(X)))
beard_zone *= (1 - 0.6 * sm(eye_z - 0.040, eye_z - 0.065, Z) * 0)  # el limite alto lo da tipz
lips = sm(0.0035, 0.0045, np.abs(Z - mouth_z)) * 1.0
lips_in = (1 - sm(0.0030, 0.0042, np.abs(Z - mouth_z))) * (1 - sm(0.0145, 0.0160, np.abs(X))) * front
beard = beard_zone * patch * (1 - burn) * (1 - lips_in) * sm(0.40, 0.55, fbm(900, 2, off=5.5) + 0.25 * patch)
grey = sm(0.012, 0.004, np.hypot(X, Z - (chin + 0.012))) * 0.0 + (1 - sm(0.016, 0.030, np.hypot(X, Z - (chin + 0.008)))) * sm(0.35, 0.65, fbm(300, 2, off=7.0))
# cejas
brow_z = eye_z + 0.0235
brow_x = 0.0325 + 0.0
brow = 0
for s in (1.0, -1.0):
    bxl = (np.abs(X - s * 0.034) < 0.0155)
    arch = brow_z + 0.003 * np.cos(np.clip((X - s * 0.034) / 0.0155, -1, 1) * 1.2) - 0.004 * ((X - s * 0.034) * s / 0.0155)
    bm_ = (1 - sm(0.0018, 0.0034, np.abs(Z - arch))) * (1 - sm(0.011, 0.0155, np.abs(X - s * 0.034))) * front
    brow = brow + bm_
brow = np.clip(brow, 0, 1) * sm(0.30, 0.55, fbm(1100, 2, off=1.7) + 0.2) * (1 - burn)
# ojeras, arrugas de la frente, rubor
bags = 0
for s in (1.0, -1.0):
    bags = bags + (1 - sm(0.004, 0.012, np.hypot((X - s * 0.0325) * 1.0, (Z - (eye_z - 0.014)) * 1.6)))
bags = np.clip(bags, 0, 1) * front
hair_z = htop - 0.24 * hh
fz = [eye_z + 0.031 + (hair_z - eye_z - 0.031) * t for t in (0.25, 0.5, 0.75)]
wr = 0
dist_z = Z + 0.0009 * (fbm(500, 2, off=4.0) - 0.5) * 2 + 0.0004 * np.sin(X * 380)
for zz in fz: wr = wr + np.exp(-((dist_z - zz) / 0.00075) ** 2)
wr = wr * front * (1 - sm(0.032, 0.046, np.abs(X))) * sm(eye_z + 0.02, eye_z + 0.03, Z)
flush = np.exp(-(((X) ** 2 + (Z - (tipz - 0.003)) ** 2) / 0.012 ** 2)) * front + 0.5 * (np.exp(-(((np.abs(X) - 0.040) ** 2 + (Z - (eye_z - 0.030)) ** 2) / 0.013 ** 2)) * front)
ears = np.clip(sm(0.068, 0.078, np.abs(X)) * (1 - sm(0.095, 0.11, np.abs(X))) * (1 - sm(eye_z + 0.02, eye_z + 0.03, Z)) * sm(eye_z - 0.075, eye_z - 0.055, Z), 0, 1) * (1 - sm(yc + 0.02, yc + 0.05, Y)) * sm(yc - 0.02, yc - 0.0, Y) * 0 \
    + sm(0.068, 0.078, np.abs(X)) * (1 - sm(0.100, 0.115, np.abs(X))) * sm(eye_z - 0.07, eye_z - 0.05, Z) * (1 - sm(eye_z + 0.025, eye_z + 0.04, Z))
knuck = sm(0.50, 0.58, np.abs(X)) * (1 - sm(0.72, 0.80, np.abs(X))) * sm(0.01, 0.03, 1.0 - Z) * 0 + sm(0.62, 0.78, np.abs(X)) * (Z < 1.15) * (Z > 0.7)
feet = 1 - sm(0.05, 0.12, Z)
dirtreg = np.clip(0.25 + 0.9 * sm(0.60, 0.80, np.abs(X)) * (Z < 1.15) + 0.6 * feet + 0.5 * sm(0.45, 0.2, np.abs(Z - 0.5)) * 0 + 0.35 * sm(0.38, 0.45, np.abs(X)) * (Z < 1.30), 0, 1)
dirt = sm(0.5, 0.72, fbm(28, 4, off=11.0)) * dirtreg * 0.6 * (1 - burn * 0.7)

# ---------- 4) albedo ----------
C = np.empty(X.shape + (3,), np.float32); C[:] = hexc("#9C7F6C")
C = C * (0.93 + 0.14 * n_lo[..., None]) * (0.97 + 0.06 * n_mid[..., None])
C = mix(C, hexc("#8C655C"), np.clip(ears + knuck * 0.8 + 0.55 * flush, 0, 1))
C = mix(C, C * np.array([0.78, 0.72, 0.80], np.float32), bags * 0.8)
C = mix(C, C * 0.72, np.clip(wr, 0, 1) * 0.6)
C = mix(C, hexc("#7A5048"), lips_in * 0.9)
C = mix(C, hexc("#3F3A36") * 1.0, beard * 0.62)
C = mix(C, hexc("#8A847C"), beard * grey * 0.8)
C = mix(C, hexc("#3F3A36"), brow * 0.92)
C = mix(C, hexc("#2A241D"), dirt)
scar_col = np.empty_like(C); scar_col[:] = hexc("#B39A8C")
scar_col = scar_col * (0.94 + 0.10 * fbm(40, 3, off=21.0)[..., None])
cord = np.exp(-(((fbm(1, 1) * 0 + vnoise(X * 700, Y * 700, Z * 90)) - 0.5) / 0.12) ** 2)
scar_col = mix(scar_col, hexc("#8C655C"), 0.35 * sm(0.55, 0.8, fbm(70, 2, off=30.0)))
scar_col = mix(scar_col, scar_col * 0.82, cord * 0.5)
C = mix(C, scar_col, burn)
albedo = np.clip(C, 0, 1)

# ---------- 5) altura -> normal, y ORM ----------
h = np.zeros(X.shape, np.float32)                       # milimetros
pore = (fbm(1700, 2, off=3.3) - 0.5) * 0.30 + (fbm(550, 2, off=6.6) - 0.5) * 0.35
h += pore * (1 - burn * 0.95) * (1 - 0.5 * beard)
h -= wr * 0.45
h -= bags * 0.12 * (fbm(900, 1, off=2.2) + 0.3)
ridge = vnoise(X * 700, Y * 700, Z * 90)
h += burn * (0.28 * np.abs(ridge - 0.5) * 2 + 0.10 * (fbm(140, 2, off=8.8) - 0.5))
ex = 0.5   # mm por texel (aprox.)
gy, gx = np.gradient(h)
nrm = np.stack([-gx / ex, -gy / ex, np.ones_like(h)], -1); nrm /= np.linalg.norm(nrm, axis=-1, keepdims=True)
normal = np.clip(nrm * 0.5 + 0.5, 0, 1)
rough = 0.58 + 0.07 * (n_mid - 0.5) * 2
rough = rough * (1 - front * sm(eye_z + 0.015, eye_z + 0.025, Z) * (1 - sm(0.035, 0.05, np.abs(X))) * 0.28)
rough = rough * (1 - np.exp(-((X ** 2 + (Z - tipz) ** 2) / 0.010 ** 2)) * front * 0.3)
rough = rough * (1 - burn) + (0.40 + 0.05 * n_mid) * burn
rough = np.clip(rough + beard * 0.15 + dirt * 0.25, 0.3, 0.95)
ao = np.clip(1.0 - 0.35 * bags - 0.25 * wr - 0.2 * dirt, 0, 1)
orm = np.stack([ao, rough, np.zeros_like(rough)], -1)

def save_img(name, arr, noncolor):
    img = bpy.data.images.new(name, arr.shape[1], arr.shape[0], alpha=False)
    img.colorspace_settings.name = 'Non-Color' if noncolor else 'sRGB'   # antes de los pixeles: cambiarlo despues regenera el buffer en negro
    rgba = np.concatenate([arr, np.ones(arr.shape[:2] + (1,), np.float32)], -1).astype(np.float32)
    img.pixels.foreach_set(rgba.ravel()); img.update()
    img.filepath_raw = f"{TEX}/{name}.png"; img.file_format = 'PNG'; img.save(); img.pack()
    return img
os.makedirs(TEX, exist_ok=True)
im_alb = save_img("tiny_human_albedo", albedo, False)
im_nrm = save_img("tiny_human_normal", normal, True)
im_orm = save_img("tiny_human_orm", orm, True)
log("texturas guardadas", RES)

# ---------- 6) ojo y pelo ----------
W2, H2 = 512, 256
u = (np.arange(W2) + 0.5) / W2; v = (np.arange(H2) + 0.5) / H2
U, V = np.meshgrid(u, v)
t = (1 - V) * math.pi           # angulo desde el polo que mira a -Y
phi = U * 2 * math.pi
rn = np.random.default_rng(7)
streak = (np.sin(phi * 60 + 3 * np.sin(phi * 7)) * 0.5 + 0.5)
eye = np.empty((H2, W2, 3), np.float32); eye[:] = hexc("#B8B0A4")
veins = np.clip(rn.random((H2, W2)).astype(np.float32), 0, 1)
eye = mix(eye, hexc("#A07A70"), sm(0.8, 1.0, veins) * 0.25 * sm(0.7, 1.2, t))
iris_r = 0.36; pupil_r = 0.14; lim = 0.40
iris = hexc("#5E5A4E")[None, None, :] * (0.75 + 0.5 * streak[..., None])
eye = mix(eye, iris, 1 - sm(iris_r - 0.02, iris_r, t))
eye = mix(eye, hexc("#201C18"), sm(lim - 0.03, lim, t) * (1 - sm(lim, lim + 0.04, t)) * 0.7 * (t > iris_r - 0.01))
eye = mix(eye, hexc("#0C0A09"), 1 - sm(pupil_r - 0.01, pupil_r, t))
im_eye = save_img("tiny_human_eye_albedo", np.clip(eye, 0, 1), False)
hairc = np.empty((256, 256, 3), np.float32); hairc[:] = hexc("#3F3A36")
st = rn.random((256, 256)).astype(np.float32)
hairc = mix(hairc, hexc("#8A847C"), sm(0.86, 0.97, st) * 0.55)
hairc = hairc * (0.80 + 0.35 * np.tile(rn.random((1, 256)).astype(np.float32), (256, 1))[..., None])
im_hair = save_img("tiny_human_hair_albedo", np.clip(hairc, 0, 1), False)

# ---------- 7) materiales ----------
def occ_group():
    ng = bpy.data.node_groups.get("glTF Material Output")
    if ng: return ng
    ng = bpy.data.node_groups.new("glTF Material Output", 'ShaderNodeTree')
    ng.interface.new_socket("Occlusion", in_out='INPUT', socket_type='NodeSocketFloat')
    return ng
def principled(name, base_img=None, base=None, rough=0.7, orm=None, nrm=None, sss=0.0, nrm_s=1.0, spec=0.5):
    m = bpy.data.materials.new(name); m.use_nodes = True
    t = m.node_tree; t.nodes.clear()
    o = t.nodes.new("ShaderNodeOutputMaterial"); b = t.nodes.new("ShaderNodeBsdfPrincipled")
    t.links.new(b.outputs[0], o.inputs[0])
    if base_img:
        ti = t.nodes.new("ShaderNodeTexImage"); ti.image = base_img; t.links.new(ti.outputs[0], b.inputs["Base Color"])
    else:
        b.inputs["Base Color"].default_value = base
    b.inputs["Roughness"].default_value = rough
    b.inputs["Specular IOR Level"].default_value = spec
    if sss:
        b.inputs["Subsurface Weight"].default_value = sss
        b.inputs["Subsurface Radius"].default_value = (0.0035, 0.0012, 0.0008)
        b.inputs["Subsurface Scale"].default_value = 1.0
    if orm:
        to = t.nodes.new("ShaderNodeTexImage"); to.image = orm
        sp = t.nodes.new("ShaderNodeSeparateColor"); t.links.new(to.outputs[0], sp.inputs[0])
        t.links.new(sp.outputs[1], b.inputs["Roughness"]); t.links.new(sp.outputs[2], b.inputs["Metallic"])
        gn = t.nodes.new("ShaderNodeGroup"); gn.node_tree = occ_group(); t.links.new(sp.outputs[0], gn.inputs["Occlusion"])
    if nrm:
        tn_ = t.nodes.new("ShaderNodeTexImage"); tn_.image = nrm
        nm = t.nodes.new("ShaderNodeNormalMap"); nm.inputs["Strength"].default_value = nrm_s
        t.links.new(tn_.outputs[0], nm.inputs["Color"]); t.links.new(nm.outputs[0], b.inputs["Normal"])
    return m
def lin(h):
    c = hexc(h); c = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    return (float(c[0]), float(c[1]), float(c[2]), 1.0)
skin = principled("tiny_human_skin", base_img=im_alb, orm=im_orm, nrm=im_nrm, sss=0.05, nrm_s=1.0)
eyem = principled("tiny_human_eye", base_img=im_eye, rough=0.12, spec=0.8)
hairm = principled("tiny_human_hair", base_img=im_hair, rough=0.62)
clothm = principled("tiny_human_placeholder_cloth", base=lin("#2B2824"), rough=0.92)
def assign(o, m):
    o.data.materials.clear(); o.data.materials.append(m)
assign(body, skin)
for o in bpy.data.objects:
    if o.type != 'MESH': continue
    if o.name.startswith("eye"): assign(o, eyem)
    elif o.name.startswith("hair"): assign(o, hairm)
    elif "PLACEHOLDER" in o.name: assign(o, clothm)
# pelo: una subdivision para que el borde no sea de cristal roto
hair = bpy.data.objects["hair_cap"]
sd = hair.modifiers.new("sd", 'SUBSURF'); sd.levels = 1; sd.render_levels = 1
hair.modifiers.move_to_index(sd.name and "sd", 0) if False else bpy.ops.object.modifier_move_to_index({"object": hair}, modifier="sd", index=0) if False else None
bpy.context.view_layer.objects.active = hair
for o in bpy.data.objects: o.select_set(False)
hair.select_set(True)
try:
    bpy.ops.object.modifier_move_to_index(modifier="sd", index=0)
except Exception as e:
    log("move", e)
bpy.ops.object.modifier_apply(modifier="sd")
log("pelo tris", sum(len(p.vertices) - 2 for p in hair.data.polygons))
for m in list(bpy.data.materials):
    if m.name == "posmat": bpy.data.materials.remove(m)
bpy.data.images.remove(posimg)
bpy.ops.wm.save_as_mainfile(filepath=WORK + "/th_c1.blend")
log("OK")
