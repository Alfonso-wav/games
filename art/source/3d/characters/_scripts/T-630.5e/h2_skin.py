# T-630.5e: piel v3d. Parte de v3c. Cambios: cuero cabelludo oscurecido bajo el pelo, sombra de barba (puntos de foliculo) sin tiras,
# ceja pintada suave bajo los pelos reales, quemadura tensa con cordones que se cruzan en todas direcciones (sin vertical dominante),
# rugosidad 0,40 y SSS apagado sobre la quemadura (alfa del albedo), arrugas de la frente mas cortadas y menos onduladas.
# Escribe tiny_human_v3d_{albedo,normal,orm}.png y humano_lab/t5e/stageS.blend. Reentrante.
import bpy, os, sys, math, numpy as np
sys.path.insert(0, "./art/source/3d/characters/_scripts/T-630.5e")
from h_common import *
RES = 4096; BAND = 256
def log(*a): print("[S]", *a, flush=True)
bpy.ops.wm.open_mainfile(filepath=CH + "/tiny_human_v3c.blend")
sc = bpy.context.scene; body = bpy.data.objects["TinyHuman_body"]; arm = bpy.data.objects["TinyHuman_body.rig"]; arm.data.pose_position = 'REST'
htop, chin, hh, eye_z, tipz, yc = [LM[k] for k in ("htop", "chin", "hh", "eye_z", "tipz", "yc")]
CTX = make_ctx(body); log("ctx", {k: round(float(v), 2) for k, v in CTX.items() if np.isscalar(v)})
# el multiplicador de vertice de v3c (scalp_tint) oscurecia la piel a manchas: a 1
ca = body.data.color_attributes
if "scalp_tint" in ca:
    a = ca["scalp_tint"]; n = len(a.data); a.data.foreach_set("color", np.ones(n * 4, np.float32)); body.data.update()
sc.render.engine = 'CYCLES'; sc.cycles.samples = 1; sc.cycles.device = 'CPU'
posimg = bpy.data.images.new("pos", RES, RES, alpha=False, float_buffer=True); posimg.colorspace_settings.name = 'Non-Color'
pm = bpy.data.materials.new("posmat"); pm.use_nodes = True; nt = pm.node_tree; nt.nodes.clear()
g = nt.nodes.new("ShaderNodeNewGeometry"); em = nt.nodes.new("ShaderNodeEmission"); out = nt.nodes.new("ShaderNodeOutputMaterial")
nt.links.new(g.outputs["Position"], em.inputs["Color"]); nt.links.new(em.outputs[0], out.inputs[0])
tn = nt.nodes.new("ShaderNodeTexImage"); tn.image = posimg; nt.nodes.active = tn
oldmats = list(body.data.materials); body.data.materials.clear(); body.data.materials.append(pm)
for o in bpy.data.objects: o.select_set(False)
body.select_set(True); bpy.context.view_layer.objects.active = body
bpy.ops.object.bake(type='EMIT', margin=32, margin_type='EXTEND', use_clear=True)
P = np.empty(RES * RES * 4, np.float32); posimg.pixels.foreach_get(P); P = P.reshape(RES, RES, 4)[..., :3].copy()
body.data.materials.clear()
for m in oldmats: body.data.materials.append(m)
bpy.data.images.remove(posimg); bpy.data.materials.remove(pm)
P /= S; log("pos", float(P[..., 2].min()), float(P[..., 2].max()))

def _h(ix, iy, iz):
    n = (ix.astype(np.int64) * 374761393 + iy.astype(np.int64) * 668265263 + iz.astype(np.int64) * 1274126177) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF; n = (n ^ (n >> 16)) & 0xFFFFFFFF
    return (n / 4294967295.0).astype(np.float32)
def vn(x, y, z):
    ix, iy, iz = np.floor(x), np.floor(y), np.floor(z); fx, fy, fz = x - ix, y - iy, z - iz
    fx, fy, fz = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy), fz * fz * (3 - 2 * fz); r = 0
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1): r = r + (fx if dx else 1 - fx) * (fy if dy else 1 - fy) * (fz if dz else 1 - fz) * _h(ix + dx, iy + dy, iz + dz)
    return r
def fb(X, Y, Z, freq, oc=3, off=0.0):
    a, tot, r = 1.0, 0.0, 0
    for k in range(oc):
        f = freq * (2 ** k); r = r + a * vn(X * f + off + 17.3 * k, Y * f + off, Z * f + off - 5.1 * k); tot += a; a *= 0.5
    return r / tot
def sm(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def hexc(h): return np.array([int(h[i:i + 2], 16) / 255.0 for i in (1, 3, 5)], np.float32)
def mix(c, col, a): return c * (1 - a[..., None]) + col * a[..., None]
hair_z = htop - 0.24 * hh
fzs = [eye_z + 0.031 + (hair_z - eye_z - 0.031) * t for t in (0.22, 0.50, 0.78)]
H = np.zeros((RES, RES), np.float32); ALB = np.zeros((RES, RES, 3), np.float32); RGH = np.zeros((RES, RES), np.float32)
AOo = np.zeros((RES, RES), np.float32); BM = np.zeros((RES, RES), np.float32)
def paint(r0, r1):
    X, Y, Z = P[r0:r1, :, 0], P[r0:r1, :, 1], P[r0:r1, :, 2]; shp = X.shape
    Pm = P[r0:r1].reshape(-1, 3).astype(np.float64) * (S * 1e3)
    Dh = hair_density(Pm, CTX).reshape(shp).astype(np.float32)
    bz, bpt = beard_fields(Pm, CTX); bz = bz.reshape(shp).astype(np.float32); bpt = bpt.reshape(shp).astype(np.float32)
    bm = brow_field(Pm, CTX).reshape(shp).astype(np.float32)
    front = sm(yc - 0.01, yc - 0.05, Y)
    n_lo = fb(X, Y, Z, 60); n_mid = fb(X, Y, Z, 250)
    burn = np.clip(burn_fields(X, Y, Z)[0].astype(np.float32), 0, 1); rim = np.clip(4 * burn * (1 - burn), 0, 1)
    mouth_z = chin + 0.30 * hh
    lips_in = (1 - sm(0.0030, 0.0042, np.abs(Z - mouth_z))) * (1 - sm(0.0145, 0.0160, np.abs(X))) * front
    grey = (1 - sm(0.016, 0.030, np.hypot(X, Z - (chin + 0.008)))) * sm(0.35, 0.65, fb(X, Y, Z, 300, 2, 7.0))
    bags = 0
    for s in (1.0, -1.0): bags = bags + (1 - sm(0.004, 0.012, np.hypot((X - s * 0.0325), (Z - (eye_z - 0.014)) * 1.6)))
    bags = np.clip(bags, 0, 1) * front
    # arrugas: cortadas (mas rotas), casi rectas, finas
    wr = 0
    for k, zz in enumerate(fzs):
        tilt = (-0.05, 0.035, -0.02)[k] * (1 if k != 1 else -1)
        dz = Z - zz - tilt * X + 0.0009 * (fb(X, Y, Z, 90, 2, 4.0 + k) - 0.5) * 2 + 0.0003 * np.sin(X * (140 + 40 * k) + k)
        brk = sm(0.26, 0.68, fb(X, Y, Z, 70, 2, 8.0 + 3 * k))
        wr = wr + np.exp(-(dz / 0.0022) ** 2) * brk
    wr = np.clip(wr, 0, 1) * front * (1 - sm(0.030, 0.046, np.abs(X))) * sm(eye_z + 0.02, eye_z + 0.03, Z) * (1 - burn)
    flush = np.exp(-((X ** 2 + (Z - (tipz - 0.003)) ** 2) / 0.016 ** 2)) * front + 0.5 * (np.exp(-(((np.abs(X) - 0.040) ** 2 + (Z - (eye_z - 0.030)) ** 2) / 0.013 ** 2)) * front)
    ears = sm(0.068, 0.078, np.abs(X)) * (1 - sm(0.100, 0.115, np.abs(X))) * sm(eye_z - 0.07, eye_z - 0.05, Z) * (1 - sm(eye_z + 0.025, eye_z + 0.04, Z))
    knuck = sm(0.62, 0.78, np.abs(X)) * (Z < 1.15) * (Z > 0.7)
    feet = 1 - sm(0.05, 0.12, Z)
    dirtreg = np.clip(0.08 + 0.9 * sm(0.60, 0.80, np.abs(X)) * (Z < 1.15) + 0.6 * feet + 0.35 * sm(0.38, 0.45, np.abs(X)) * (Z < 1.30), 0, 1)
    dirt = sm(0.5, 0.72, fb(X, Y, Z, 28, 4, 11.0)) * dirtreg * 0.6 * (1 - burn * 0.7)
    cell = 1 - np.abs(fb(X, Y, Z, 520, 2, 3.3) - 0.5) * 2
    pore = np.clip(sm(0.78, 0.95, cell), 0, 1) * sm(0.35, 0.6, fb(X, Y, Z, 60, 2, 6.0))
    # ---- barba: sombra suave + puntos de foliculo (~0,1 mm); nada de tiras
    dots = np.maximum(sm(0.64, 0.80, vn(X * 780 + 3.1, Y * 780, Z * 780 - 1.7)), sm(0.66, 0.82, vn(X * 1300, Y * 1300 + 2.2, Z * 1300)))
    bsoft = bz * bpt * (0.30 + 0.45 * sm(0.30, 0.70, fb(X, Y, Z, 200, 2, 9.0)))
    bdot = bz * np.power(bpt, 0.7) * dots
    # ---- cuero cabelludo: oscuro bajo el pelo, mas visible donde es ralo
    dz_ = np.clip(Dh * 1.4, 0, 1) ** 1.3 * (1 - lips_in)
    sdot = dz_ * sm(0.62, 0.80, vn(X * 700, Y * 700 + 1.3, Z * 700))
    # ---- albedo
    C = np.empty(shp + (3,), np.float32); C[:] = hexc("#9C7F6C")
    C = C * (0.92 + 0.16 * n_lo[..., None]) * (0.97 + 0.06 * n_mid[..., None])
    C = C * (1 - 0.14 * pore[..., None] * (1 - burn[..., None]))
    redv = sm(0.55, 0.85, fb(X, Y, Z, 160, 3, 12.0)) * front * (1 - burn)
    C = mix(C, hexc("#8C655C"), np.clip(ears + knuck * 0.8 + 0.55 * flush + 0.22 * redv * (flush > 0.15), 0, 1))
    C = mix(C, C * np.array([0.78, 0.72, 0.80], np.float32), bags * 0.8)
    C = mix(C, C * 0.62, np.clip(wr, 0, 1) * 0.28)
    C = mix(C, hexc("#7A5048"), lips_in * 0.9)
    C = mix(C, hexc("#5C5350"), bsoft * 0.62)
    C = mix(C, hexc("#3F3A36"), bdot * 0.85); C = mix(C, hexc("#8A847C"), bdot * grey * 0.8)
    C = mix(C, C * np.array([0.52, 0.47, 0.46], np.float32), dz_ * 0.65); C = mix(C, hexc("#3F3A36"), sdot * 0.45)
    bdots = sm(0.58, 0.76, vn(X * 760 + 1.7, Y * 760, Z * 760))
    C = mix(C, hexc("#5A504A"), bm * 0.55); C = mix(C, hexc("#3F3A36"), bm * bdots * 0.7)
    C = mix(C, hexc("#2A241D"), dirt)
    # ---- quemadura: crestas isotropicas que se cruzan (3 capas de ruido 3D a distinta frecuencia, sin direccion preferida)
    def ridge(f, off, w): return np.exp(-((vn(X * f + off, Y * f - off, Z * f + 2 * off) - 0.5) / w) ** 2)
    cord = np.clip(ridge(150, 3.1, 0.13) + 0.9 * ridge(215, 11.7, 0.12) + 0.7 * ridge(105, 27.3, 0.14), 0, 1)
    scar = np.empty_like(C); scar[:] = hexc("#B39A8C"); scar = scar * (0.95 + 0.10 * fb(X, Y, Z, 40, 3, 21.0)[..., None])
    scar = mix(scar, hexc("#A1857A"), 0.30 * sm(0.5, 0.8, fb(X, Y, Z, 70, 2, 30.0)))
    scar = mix(scar, scar * 0.80, cord * 0.55)
    scar = mix(scar, hexc("#8E6A60"), rim * 0.50)
    C = mix(C, scar, burn)
    ALB[r0:r1] = np.clip(C, 0, 1); BM[r0:r1] = burn
    h = np.zeros(shp, np.float32)
    h += ((fb(X, Y, Z, 520, 2, 3.3) - 0.5) * 0.05 - pore * 0.03 + (fb(X, Y, Z, 170, 2, 6.6) - 0.5) * 0.06) * 0.65 * (1 - burn * 0.97)
    h -= wr * 0.10; h -= bags * 0.05 * (fb(X, Y, Z, 700, 1, 2.2) + 0.3); h -= 0.02 * bdot
    h += burn * (0.026 * cord + 0.015 * (fb(X, Y, Z, 140, 2, 8.8) - 0.5))
    H[r0:r1] = h
    rough = 0.58 + 0.07 * (n_mid - 0.5) * 2
    rough = rough * (1 - front * sm(eye_z + 0.015, eye_z + 0.025, Z) * (1 - sm(0.035, 0.05, np.abs(X))) * 0.28)
    rough = rough * (1 - np.exp(-((X ** 2 + (Z - tipz) ** 2) / 0.010 ** 2)) * front * 0.3)
    rough = rough * (1 - burn) + (0.40 + 0.05 * (n_mid - 0.5) * 2 - 0.03 * cord) * burn
    RGH[r0:r1] = np.clip(rough + bsoft * 0.10 + dirt * 0.25 + dz_ * 0.05, 0.3, 0.95)
    AOo[r0:r1] = np.clip(1.0 - 0.35 * bags - 0.40 * wr - 0.2 * dirt - 0.15 * dz_, 0, 1)
for r0 in range(0, RES, BAND): paint(r0, min(RES, r0 + BAND)); log("banda", r0)
ex = 0.05
gy, gx = np.gradient(H); gx = gx / ex; gy = gy / ex
nrm = np.stack([-gx, -gy, np.ones_like(H)], -1); nrm /= np.linalg.norm(nrm, axis=-1, keepdims=True); NRM = (nrm * 0.5 + 0.5).astype(np.float32); del nrm
def save_img(name, arr, noncolor, alpha=None):
    if name in bpy.data.images: bpy.data.images.remove(bpy.data.images[name])
    img = bpy.data.images.new(name, arr.shape[1], arr.shape[0], alpha=alpha is not None); img.colorspace_settings.name = 'Non-Color' if noncolor else 'sRGB'
    if alpha is not None: img.alpha_mode = 'CHANNEL_PACKED'
    a4 = np.ones(arr.shape[:2], np.float32) if alpha is None else alpha
    rgba = np.concatenate([arr, a4[..., None]], -1).astype(np.float32); img.pixels.foreach_set(rgba.ravel()); img.update()
    img.filepath_raw = f"{TEX}/{name}.png"; img.file_format = 'PNG'; img.save(); img.pack(); return img
ia = save_img("tiny_human_v3d_albedo", ALB, False, alpha=1.0 - 0.95 * BM); inr = save_img("tiny_human_v3d_normal", NRM, True)
io = save_img("tiny_human_v3d_orm", np.stack([AOo, RGH, np.zeros_like(RGH)], -1), True)
skin = bpy.data.materials["tiny_human_skin"]; nt = skin.node_tree
for n in nt.nodes:
    if n.type == 'TEX_IMAGE':
        nm = n.image.name; n.image = ia if "albedo" in nm else (inr if "normal" in nm else io); log("nodo", n.name, "->", n.image.name)
# SSS apagado sobre la quemadura: peso = 0,05 x alfa del albedo (alfa = 1 - 0,95 quemadura)
bsdf = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); tex_a = next(n for n in nt.nodes if n.type == 'TEX_IMAGE' and n.image == ia)
w0 = bsdf.inputs["Subsurface Weight"].default_value
if not bsdf.inputs["Subsurface Weight"].is_linked:
    mu = nt.nodes.new("ShaderNodeMath"); mu.operation = 'MULTIPLY'; mu.inputs[1].default_value = w0
    nt.links.new(tex_a.outputs["Alpha"], mu.inputs[0]); nt.links.new(mu.outputs[0], bsdf.inputs["Subsurface Weight"]); log("sss ligado a alfa, peso", w0)
bpy.ops.wm.save_as_mainfile(filepath=LAB + "/stageS.blend"); log("OK")
