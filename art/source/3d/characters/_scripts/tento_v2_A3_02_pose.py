# tento_v2_A3_02_pose.py - ayudas de pose y captura para Tento v2 (T-021.A3/A4). Blender 5.3.
#   exec(open(r"./art/source/3d/characters/_scripts/tento_v2_A3_02_pose.py", encoding="utf-8").read())
# Convencion de pose: un delta por hueso, en grados, euler XYZ en ejes del ARMATURE (independiente del roll),
# aplicado sobre la pose del padre y girando alrededor de la cabeza del hueso (acumulativo hacia los hijos).
import bpy, math, os
import numpy as np
from mathutils import Vector, Matrix, Euler, Quaternion

ARM = "Armature"
PREV = r"./art/source/3d/_previews/tento_v2"


def arm_obj():
    return bpy.data.objects[ARM]


def clear_pose(arm=None):
    arm = arm or arm_obj()
    for pb in arm.pose.bones:
        pb.rotation_mode = "QUATERNION"
        pb.rotation_quaternion = (1, 0, 0, 0)
        pb.location = (0, 0, 0)
        pb.scale = (1, 1, 1)


def _euler(v):
    """(rx, ry, rz) grados XYZ, o (rx, ry, rz, 'YXZ') con otro orden."""
    order = v[3] if len(v) > 3 else "XYZ"
    return Euler([math.radians(a) for a in v[:3]], order).to_matrix()


def pose_deltas(arm, deltas, offsets=None, keyframe=None, scales=None, absolute=None):
    """deltas: {hueso: (rx, ry, rz[, orden])} grados, ejes del armature. offsets: {hueso: (dx, dy, dz)} metros en ejes del
    armature (solo huesos no conectados: Root, Hips...). scales: {hueso: (sx, sy, sz)} locales.
    absolute: {hueso: Matrix3} orientacion final del hueso en ejes del armature (ignora al padre, usado por el IK).
    keyframe=frame inserta claves de rotacion/posicion/escala."""
    deltas, offsets, scales, absolute = deltas or {}, offsets or {}, scales or {}, absolute or {}
    bones = arm.data.bones
    done = {}

    def solve(b):
        if b.name in done:
            return done[b.name]
        Mr = b.matrix_local
        if b.parent:
            Pp = solve(b.parent)
            nat = Pp @ b.parent.matrix_local.inverted() @ Mr
        else:
            nat = Mr.copy()
        M = nat
        if b.name in absolute:
            h = nat.translation.copy()
            M = Matrix.Translation(Vector(offsets.get(b.name, (0, 0, 0)))) @ Matrix.Translation(h) @ Matrix(absolute[b.name]).to_4x4()
        elif b.name in deltas or b.name in offsets:
            h = nat.translation.copy()
            d = _euler(deltas.get(b.name, (0, 0, 0))).to_4x4()
            M = Matrix.Translation(Vector(offsets.get(b.name, (0, 0, 0)))) @ Matrix.Translation(h) @ d @ Matrix.Translation(-h) @ nat
        pb = arm.pose.bones[b.name]
        B = nat.inverted() @ M
        pb.rotation_mode = "QUATERNION"
        pb.rotation_quaternion = B.to_quaternion().normalized()
        pb.location = (0, 0, 0) if b.use_connect else B.translation
        sc = scales.get(b.name, (1, 1, 1))
        pb.scale = sc
        if sc != (1, 1, 1):
            M = M @ Matrix.Diagonal(Vector((*sc, 1)))
        if keyframe is not None:
            pb.keyframe_insert("rotation_quaternion", frame=keyframe, group=b.name)
            if not b.use_connect:
                pb.keyframe_insert("location", frame=keyframe, group=b.name)
            if sc != (1, 1, 1) or b.name in scales:
                pb.keyframe_insert("scale", frame=keyframe, group=b.name)
        done[b.name] = M
        return M

    for b in bones:
        solve(b)
    bpy.context.view_layer.update()
    return done


L_THIGH, L_SHIN = 0.14, 0.095      # longitudes de los huesos de la pierna (metros)


def Rx(deg):
    return Matrix.Rotation(math.radians(deg), 3, "X")


def two_bone(H, A, l1, l2, pole):
    """IK de dos huesos: devuelve (rodilla, tobillo alcanzado). pole = direccion hacia la que dobla la rodilla."""
    H, A, pole = Vector(H), Vector(A), Vector(pole)
    v = A - H
    D = max(1e-5, min(v.length, (l1 + l2) * 0.9995))
    u = v.normalized()
    x = (l1 * l1 - l2 * l2 + D * D) / (2 * D)
    h = math.sqrt(max(l1 * l1 - x * x, 0.0))
    p = pole - pole.dot(u) * u
    p = p.normalized() if p.length > 1e-6 else Vector((0, -1, 0))
    return H + u * x + p * h, H + u * D


def _aim_matrix(y_dir, z_hint):
    y = Vector(y_dir).normalized()
    z = Vector(z_hint) - Vector(z_hint).dot(y) * y
    z = z.normalized()
    x = y.cross(z)
    return Matrix(((x[0], y[0], z[0]), (x[1], y[1], z[1]), (x[2], y[2], z[2])))


def leg_absolute(arm, side, hip, ankle, foot_deg, pole=(0, -1, 0)):
    """Rotaciones absolutas (ejes del armature) de muslo, pierna y pie para llevar el tobillo a `ankle` desde la
    cadera `hip`. foot_deg: cabeceo del pie en grados (+ = puntera abajo). Devuelve (dict absolute, rodilla, tobillo)."""
    th, sh, ft = side + "UpperLeg", side + "LowerLeg", side + "Foot"
    K, A = two_bone(hip, ankle, L_THIGH, L_SHIN, pole)
    ref = _aim_matrix((0, 0, -1), pole)
    out = {}
    for bn, ydir in ((th, K - Vector(hip)), (sh, A - K)):
        Rr = arm.data.bones[bn].matrix_local.to_3x3()
        out[bn] = _aim_matrix(ydir, pole) @ ref.inverted() @ Rr
    out[ft] = Rx(foot_deg) @ arm.data.bones[ft].matrix_local.to_3x3()
    return out, K, A


def pose_full(arm, deltas=None, offsets=None, legs=None, keyframe=None, scales=None):
    """Pose completa con IK de piernas. legs: {"Left": (ankle(Vector), foot_deg), "Right": (...)} en ejes del armature.
    Primero se coloca el torso (para conocer las caderas) y despues las piernas."""
    deltas = dict(deltas or {})
    pose_deltas(arm, deltas, offsets, None, scales)
    absolute, info = {}, {}
    for side, (ankle, fdeg) in (legs or {}).items():
        H = arm.pose.bones[side + "UpperLeg"].head.copy()
        ab, K, A = leg_absolute(arm, side, H, Vector(ankle), fdeg)
        absolute.update(ab)
        info[side] = (H, K, A)
    pose_deltas(arm, deltas, offsets, keyframe, scales, absolute)
    return info


def bone_world(arm, name, tail=False):
    pb = arm.pose.bones[name]
    return arm.matrix_world @ (pb.tail if tail else pb.head)


# --- camaras y captura -------------------------------------------------------------------------------

def ensure_cam(name="A3cam"):
    cam = bpy.data.objects.get(name)
    if cam is None:
        cd = bpy.data.cameras.new(name)
        cam = bpy.data.objects.new(name, cd)
        bpy.context.scene.collection.objects.link(cam)
    return cam


def aim(cam, loc, target, lens=50, ortho=None):
    cam.location = Vector(loc)
    d = Vector(target) - Vector(loc)
    cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = lens
    if ortho:
        cam.data.type = "ORTHO"; cam.data.ortho_scale = ortho
    else:
        cam.data.type = "PERSP"
    cam.data.clip_end = 100


def setup_render(w=480, h=480, samples=16, engine=None):
    s = bpy.context.scene
    names = [i.identifier for i in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items]
    eng = engine or next((n for n in names if "EEVEE" in n), names[0])
    s.render.engine = eng
    s.render.resolution_x, s.render.resolution_y = w, h
    s.render.resolution_percentage = 100
    s.render.film_transparent = False
    s.render.image_settings.file_format = "PNG"
    try:
        s.eevee.taa_render_samples = samples
    except Exception:
        pass
    return eng


def ensure_world_light():
    w = bpy.context.scene.world
    if w is None:
        w = bpy.data.worlds.new("A3world"); bpy.context.scene.world = w
    w.use_nodes = True
    bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs[0].default_value = (0.62, 0.66, 0.72, 1); bg.inputs[1].default_value = 1.0
    sun = bpy.data.objects.get("A3sun")
    if sun is None:
        ld = bpy.data.lights.new("A3sun", "SUN"); ld.energy = 2.0
        sun = bpy.data.objects.new("A3sun", ld); bpy.context.scene.collection.objects.link(sun)
    sun.rotation_euler = (math.radians(50), 0, math.radians(-35))
    return sun


def ground_plane():
    g = bpy.data.objects.get("A3ground")
    if g is None:
        me = bpy.data.meshes.new("A3ground")
        me.from_pydata([(-40, -40, 0), (40, -40, 0), (40, 40, 0), (-40, 40, 0)], [], [(0, 1, 2, 3)])
        g = bpy.data.objects.new("A3ground", me)
        bpy.context.scene.collection.objects.link(g)
        m = bpy.data.materials.new("A3ground_mat"); m.use_nodes = True
        bsdf = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        bsdf.inputs["Base Color"].default_value = (0.62, 0.52, 0.36, 1)
        bsdf.inputs["Roughness"].default_value = 1.0
        for k in ("Specular IOR Level", "Specular"):
            if k in bsdf.inputs:
                bsdf.inputs[k].default_value = 0.0
        g.data.materials.append(m)
    return g


def render_to(path, cam):
    bpy.context.scene.camera = cam
    bpy.context.scene.render.filepath = path
    bpy.ops.render.render(write_still=True)
    return path


# --- fuente de digitos 5x7 para numerar vinietas (sin PIL) -------------------------------------------------
_DIG = {
    "0": ["01110", "10001", "10011", "10101", "11001", "10001", "01110"],
    "1": ["00100", "01100", "00100", "00100", "00100", "00100", "01110"],
    "2": ["01110", "10001", "00001", "00010", "00100", "01000", "11111"],
    "3": ["11110", "00001", "00001", "01110", "00001", "00001", "11110"],
    "4": ["00010", "00110", "01010", "10010", "11111", "00010", "00010"],
    "5": ["11111", "10000", "11110", "00001", "00001", "10001", "01110"],
    "6": ["00110", "01000", "10000", "11110", "10001", "10001", "01110"],
    "7": ["11111", "00001", "00010", "00100", "01000", "01000", "01000"],
    "8": ["01110", "10001", "10001", "01110", "10001", "10001", "01110"],
    "9": ["01110", "10001", "10001", "01111", "00001", "00010", "01100"],
    "f": ["00110", "01000", "01000", "11100", "01000", "01000", "01000"],
    " ": ["00000"] * 7,
    "F": ["11111", "10000", "10000", "11110", "10000", "10000", "10000"],
}


def draw_text(img, text, x, y, scale=3, color=(1, 1, 1), bg=(0, 0, 0)):
    """Dibuja `text` en img (H,W,4 float, origen arriba-izquierda) con la fuente 5x7."""
    cw = 6 * scale
    w = cw * len(text) + 2 * scale
    h = 7 * scale + 2 * scale
    H, W = img.shape[:2]
    x0, y0 = max(0, x), max(0, y)
    img[y0:min(H, y0 + h), x0:min(W, x0 + w), :3] = bg
    for i, ch in enumerate(text):
        g = _DIG.get(ch, _DIG[" "])
        for r, row in enumerate(g):
            for c, bit in enumerate(row):
                if bit == "1":
                    yy, xx = y0 + scale + r * scale, x0 + scale + i * cw + c * scale
                    img[yy:yy + scale, xx:xx + scale, :3] = color
    return img


def load_img(path):
    im = bpy.data.images.load(path, check_existing=False)
    w, h = im.size
    a = np.array(im.pixels[:], dtype=np.float32).reshape(h, w, 4)[::-1]  # arriba primero
    bpy.data.images.remove(im)
    return a


def save_img(arr, path):
    h, w = arr.shape[:2]
    im = bpy.data.images.new("tmp_save", w, h, alpha=True)
    im.pixels = arr[::-1].astype(np.float32).ravel().tolist()
    im.filepath_raw = path
    im.file_format = "PNG"
    im.save()
    bpy.data.images.remove(im)
