# T-630.5b fase B: piel nueva a 4096 (poros, arrugas de la frente cortadas y no paralelas, quemadura legible con cuerdas) + parpado del color de la piel.
# Abre stageA.blend, hornea posiciones, pinta por bandas en numpy y escribe tiny_human_v3c_{albedo,normal,orm}.png; guarda stageB.blend. Reentrante.
import bpy, os, sys, math, numpy as np
sys.path.insert(0, "./art/source/3d/characters/_scripts/T-630.2b")
from th_common import *
TEX = "./art/source/2d/textures"; RES = 4096; BAND = 256
def log(*a): print("[B]", *a, flush=True)
bpy.ops.wm.open_mainfile(filepath="C:/Users/usuario/humano_lab/t5b/stageA.blend")
sc = bpy.context.scene; body = bpy.data.objects["TinyHuman_body"]; arm = bpy.data.objects["TinyHuman_body.rig"]; arm.data.pose_position = 'REST'
htop, chin, hh, eye_z, tipz, yc, lsign = [LM[k] for k in ("htop", "chin", "hh", "eye_z", "tipz", "yc", "lsign")]
sc.render.engine = 'CYCLES'; sc.cycles.samples = 1; sc.cycles.device = 'CPU'
# ---- 1) mapa de posiciones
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
P /= S          # coordenadas del cuerpo "viejo" (1.76), las de th_common
log("pos", float(P[..., 2].min()), float(P[..., 2].max()))
# ---- 2) herramientas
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
mmo = 1e-3 / S          # 1 mm en unidades viejas (0.0176)
hair_z = htop - 0.24 * hh
fzs = [eye_z + 0.031 + (hair_z - eye_z - 0.031) * t for t in (0.22, 0.50, 0.78)]
H = np.zeros((RES, RES), np.float32); ALB = np.zeros((RES, RES, 3), np.float32); RGH = np.zeros((RES, RES), np.float32); AOo = np.zeros((RES, RES), np.float32)
def paint(r0, r1):
    X, Y, Z = P[r0:r1, :, 0], P[r0:r1, :, 1], P[r0:r1, :, 2]
    front = sm(yc - 0.01, yc - 0.05, Y)
    chk = (1 - sm(htop - 0.012, htop - 0.004, Z))
    n_lo = fb(X, Y, Z, 60); n_mid = fb(X, Y, Z, 250); n_hi = fb(X, Y, Z, 1500, 2, 3.3)
    burn = burn_fields(X, Y, Z)[0].astype(np.float32); burn = np.clip(burn, 0, 1)
    rim = np.clip(4 * burn * (1 - burn), 0, 1)
    mouth_z = chin + 0.30 * hh
    patch = sm(0.42, 0.62, fb(X, Y, Z, 45, 3, 2.0))
    beard_zone = front * sm(tipz - 0.004, tipz - 0.014, Z) * sm(chin - 0.05, chin - 0.012, Z) * (1 - sm(0.07, 0.09, np.abs(X)))
    lips_in = (1 - sm(0.0030, 0.0042, np.abs(Z - mouth_z))) * (1 - sm(0.0145, 0.0160, np.abs(X))) * front
    beard = beard_zone * patch * (1 - burn) * (1 - lips_in) * sm(0.40, 0.55, fb(X, Y, Z, 900, 2, 5.5) + 0.25 * patch)
    grey = (1 - sm(0.016, 0.030, np.hypot(X, Z - (chin + 0.008)))) * sm(0.35, 0.65, fb(X, Y, Z, 300, 2, 7.0))
    brow_z = eye_z + 0.0235; brow = 0
    for s in (1.0, -1.0):
        arch = brow_z + 0.003 * np.cos(np.clip((X - s * 0.034) / 0.0155, -1, 1) * 1.2) - 0.004 * ((X - s * 0.034) * s / 0.0155)
        brow = brow + (1 - sm(0.0018, 0.0034, np.abs(Z - arch))) * (1 - sm(0.011, 0.0155, np.abs(X - s * 0.034))) * front
    brow = np.clip(brow, 0, 1) * sm(0.30, 0.55, fb(X, Y, Z, 1100, 2, 1.7) + 0.2) * (1 - burn)
    bags = 0
    for s in (1.0, -1.0): bags = bags + (1 - sm(0.004, 0.012, np.hypot((X - s * 0.0325), (Z - (eye_z - 0.014)) * 1.6)))
    bags = np.clip(bags, 0, 1) * front
    # arrugas de la frente: 3 lineas onduladas, inclinadas distinto, con cortes
    wr = 0
    for k, zz in enumerate(fzs):
        tilt = (-0.05, 0.035, -0.02)[k] * (1 if k != 1 else -1)
        dz = Z - zz - tilt * X + 0.0030 * (fb(X, Y, Z, 90, 2, 4.0 + k) - 0.5) * 2 + 0.0012 * np.sin(X * (140 + 40 * k) + k)
        brk = sm(0.30, 0.46, fb(X, Y, Z, 55, 2, 8.0 + 3 * k))
        wr = wr + np.exp(-(dz / 0.0030) ** 2) * brk * (1 - 0.35 * k * 0)
    wr = np.clip(wr, 0, 1) * front * (1 - sm(0.030, 0.046, np.abs(X))) * sm(eye_z + 0.02, eye_z + 0.03, Z) * (1 - burn)
    flush = np.exp(-((X ** 2 + (Z - (tipz - 0.003)) ** 2) / 0.012 ** 2)) * front + 0.5 * (np.exp(-(((np.abs(X) - 0.040) ** 2 + (Z - (eye_z - 0.030)) ** 2) / 0.013 ** 2)) * front)
    ears = sm(0.068, 0.078, np.abs(X)) * (1 - sm(0.100, 0.115, np.abs(X))) * sm(eye_z - 0.07, eye_z - 0.05, Z) * (1 - sm(eye_z + 0.025, eye_z + 0.04, Z))
    knuck = sm(0.62, 0.78, np.abs(X)) * (Z < 1.15) * (Z > 0.7)
    feet = 1 - sm(0.05, 0.12, Z)
    dirtreg = np.clip(0.08 + 0.9 * sm(0.60, 0.80, np.abs(X)) * (Z < 1.15) + 0.6 * feet + 0.35 * sm(0.38, 0.45, np.abs(X)) * (Z < 1.30), 0, 1)
    dirt = sm(0.5, 0.72, fb(X, Y, Z, 28, 4, 11.0)) * dirtreg * 0.6 * (1 - burn * 0.7)
    # poros y relieve fino (en mm)
    cell = 1 - np.abs(fb(X, Y, Z, 520, 2, 3.3) - 0.5) * 2
    pore = np.clip(sm(0.78, 0.95, cell), 0, 1) * sm(0.35, 0.6, fb(X, Y, Z, 60, 2, 6.0))     # puntos oscuros, a manchas
    # albedo
    C = np.empty(X.shape + (3,), np.float32); C[:] = hexc("#9C7F6C")
    C = C * (0.92 + 0.16 * n_lo[..., None]) * (0.97 + 0.06 * n_mid[..., None])
    C = C * (1 - 0.14 * pore[..., None] * (1 - burn[..., None]))
    redv = sm(0.55, 0.85, fb(X, Y, Z, 160, 3, 12.0)) * front * (1 - burn)               # venillas rojas en nariz y pomulos
    C = mix(C, hexc("#8C655C"), np.clip(ears + knuck * 0.8 + 0.55 * flush + 0.22 * redv * (flush > 0.15), 0, 1))
    C = mix(C, C * np.array([0.78, 0.72, 0.80], np.float32), bags * 0.8)
    C = mix(C, C * 0.62, np.clip(wr, 0, 1) * 0.75)
    C = mix(C, hexc("#7A5048"), lips_in * 0.9)
    C = mix(C, hexc("#3F3A36"), beard * 0.62); C = mix(C, hexc("#8A847C"), beard * grey * 0.8)
    C = mix(C, hexc("#3F3A36"), brow * 0.92); C = mix(C, hexc("#2A241D"), dirt)
    cordn = vn(X * 260, Y * 260, Z * 40); cord = np.exp(-((cordn - 0.5) / 0.16) ** 2)            # cuerdas de 0,2-0,4 mm, verticales
    scar = np.empty_like(C); scar[:] = hexc("#A58A7C"); scar = scar * (0.92 + 0.14 * fb(X, Y, Z, 40, 3, 21.0)[..., None])
    scar = mix(scar, hexc("#8C655C"), 0.40 * sm(0.5, 0.8, fb(X, Y, Z, 70, 2, 30.0)))
    scar = mix(scar, scar * 0.74, cord * 0.6)
    scar = mix(scar, hexc("#7A4F48"), rim * 0.55)                                                 # borde enrojecido: se lee la quemadura
    C = mix(C, scar, burn)
    ALB[r0:r1] = np.clip(C, 0, 1)
    h = np.zeros(X.shape, np.float32)
    h += ((fb(X, Y, Z, 520, 2, 3.3) - 0.5) * 0.05 - pore * 0.03 + (fb(X, Y, Z, 170, 2, 6.6) - 0.5) * 0.06) * (1 - burn * 0.97) * (1 - 0.4 * beard)
    h -= wr * 0.30; h -= bags * 0.05 * (fb(X, Y, Z, 700, 1, 2.2) + 0.3)
    h += burn * (0.022 * cord + 0.035 * (fb(X, Y, Z, 140, 2, 8.8) - 0.5))
    H[r0:r1] = h
    rough = 0.58 + 0.07 * (n_mid - 0.5) * 2
    rough = rough * (1 - front * sm(eye_z + 0.015, eye_z + 0.025, Z) * (1 - sm(0.035, 0.05, np.abs(X))) * 0.28)
    rough = rough * (1 - np.exp(-((X ** 2 + (Z - tipz) ** 2) / 0.010 ** 2)) * front * 0.3)
    rough = rough * (1 - burn) + (0.58 + 0.06 * n_mid) * burn
    RGH[r0:r1] = np.clip(rough + beard * 0.15 + dirt * 0.25, 0.3, 0.95)
    AOo[r0:r1] = np.clip(1.0 - 0.35 * bags - 0.40 * wr - 0.2 * dirt, 0, 1)
for r0 in range(0, RES, BAND): paint(r0, min(RES, r0 + BAND))
log("pintado")
# fila UV 0 = abajo en Blender; el array ya esta en orden de pixeles de Blender
ex = 0.05  # mm por texel a ~77 px/mm
gy, gx = np.gradient(H); gx = gx / ex; gy = gy / ex
nrm = np.stack([-gx, -gy, np.ones_like(H)], -1); nrm /= np.linalg.norm(nrm, axis=-1, keepdims=True); NRM = (nrm * 0.5 + 0.5).astype(np.float32); del nrm
def save_img(name, arr, noncolor):
    if name in bpy.data.images: bpy.data.images.remove(bpy.data.images[name])
    img = bpy.data.images.new(name, arr.shape[1], arr.shape[0], alpha=False); img.colorspace_settings.name = 'Non-Color' if noncolor else 'sRGB'
    rgba = np.concatenate([arr, np.ones(arr.shape[:2] + (1,), np.float32)], -1).astype(np.float32); img.pixels.foreach_set(rgba.ravel()); img.update()
    img.filepath_raw = f"{TEX}/{name}.png"; img.file_format = 'PNG'; img.save(); img.pack(); return img
ia = save_img("tiny_human_v3c_albedo", ALB, False); inr = save_img("tiny_human_v3c_normal", NRM, True); io = save_img("tiny_human_v3c_orm", np.stack([AOo, RGH, np.zeros_like(RGH)], -1), True)
skin = bpy.data.materials["tiny_human_skin"]
for n in skin.node_tree.nodes:
    if n.type == 'TEX_IMAGE':
        nm = n.image.name
        n.image = ia if "albedo" in nm else (inr if "normal" in nm else io)
        log("nodo", n.name, "->", n.image.name)
# ---- parpado: color de la piel (sin tinte rosa de mas)
lid = bpy.data.materials["tiny_human_v0b_lid"]; b = next(n for n in lid.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
b.inputs["Base Color"].default_value = (0.265, 0.168, 0.122, 1); b.inputs["Roughness"].default_value = 0.6; b.inputs["Subsurface Weight"].default_value = 0.15
bpy.ops.wm.save_as_mainfile(filepath="C:/Users/usuario/humano_lab/t5b/stageB.blend"); log("OK")
