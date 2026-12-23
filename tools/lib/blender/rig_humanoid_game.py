# rig_humanoid_game.py - esqueleto humanoide de juego por script (T-021.E3). Blender 5.x.
#
# Genera: armature (<=30 huesos, nombres de SkeletonProfileHumanoid o nombres "alt"), malla en bloque
# pesada al 100 % a su hueso, un clip por datos (walk_test) con IK analitico de piernas, y la
# exportacion glb. Generico: proporciones por parametro (dict PROPORTIONS_CAPATAZ por defecto).
#
# Uso (execute_blender_code):
#   exec(open(r"./tools/lib/blender/rig_humanoid_game.py").read())
#   rig = build_rig("proxy", naming="humanoid")          # {"armature","mesh","names","bones",...}
#   info = add_walk_test(rig)                             # {"speed_mps","cycle_s","frames",...}
#   export_glb([rig["armature"], rig["mesh"]], r"C:/.../tento_proxy.glb")
# Convencion: personaje mira a -Y, +Z arriba, izquierda = +X (convencion .L de Blender); el exportador
# glTF lo deja con +Y arriba y mirando a +Z (el frente de un modelo de Godot). T-pose (brazos en +-X).
# Huesos: Y local hacia el hijo (head->tail), roll: Z local hacia -Y en huesos verticales y hacia +Z
# en los horizontales (brazos, pies, bigotes). Los huesos de cadena van conectados.
import bpy, bmesh, math, json, struct
from mathutils import Vector, Matrix, Quaternion

# --- Nombres ---------------------------------------------------------------------------------
# Claves internas -> nombre de hueso. "humanoid" = SkeletonProfileHumanoid (BoneMap automatico).
NAMES_HUMANOID = {
    "hips": "Hips", "spine": "Spine", "chest": "Chest", "neck": "Neck", "head": "Head",
    "shoulder.L": "LeftShoulder", "upper_arm.L": "LeftUpperArm", "lower_arm.L": "LeftLowerArm", "hand.L": "LeftHand",
    "shoulder.R": "RightShoulder", "upper_arm.R": "RightUpperArm", "lower_arm.R": "RightLowerArm", "hand.R": "RightHand",
    "upper_leg.L": "LeftUpperLeg", "lower_leg.L": "LeftLowerLeg", "foot.L": "LeftFoot", "toes.L": "LeftToes",
    "upper_leg.R": "RightUpperLeg", "lower_leg.R": "RightLowerLeg", "foot.R": "RightFoot", "toes.R": "RightToes",
    "whisker.L": "whisker.L", "whisker.R": "whisker.R", "stick": "stick",
}
# Nombres distintos (estilo motor/Unreal) para probar el retarget: ninguno coincide con el perfil.
NAMES_ALT = {
    "hips": "pelvis", "spine": "spine_01", "chest": "spine_02", "neck": "neck_01", "head": "head_top",
    "shoulder.L": "clavicle_l", "upper_arm.L": "upperarm_l", "lower_arm.L": "forearm_l", "hand.L": "hand_l",
    "shoulder.R": "clavicle_r", "upper_arm.R": "upperarm_r", "lower_arm.R": "forearm_r", "hand.R": "hand_r",
    "upper_leg.L": "thigh_l", "lower_leg.L": "calf_l", "foot.L": "foot_l", "toes.L": "ball_l",
    "upper_leg.R": "thigh_r", "lower_leg.R": "calf_r", "foot.R": "foot_r", "toes.R": "ball_r",
    "whisker.L": "whisker_l", "whisker.R": "whisker_r", "stick": "prop_stick",
}
NAMING = {"humanoid": NAMES_HUMANOID, "alt": NAMES_ALT}

# --- Proporciones (metros, esqueleto a escala 1; "scale" lo multiplica todo) -------------------
PROPORTIONS_CAPATAZ = {
    "hip_z": 0.32,          # cadera (cabeza del hueso Hips y raiz de las piernas)
    "leg_x": 0.07,          # separacion lateral de las piernas
    "upper_leg": 0.15, "lower_leg": 0.13,   # 0,28 m hasta el tobillo (z = 0,04)
    "foot_len": 0.10, "toes_len": 0.06,
    "spine_top": 0.55, "chest_top": 0.72, "neck_top": 0.79, "head_top": 1.40,   # 2,3 cabezas de 0,61 m
    "shoulder_z": 0.68, "shoulder_x0": 0.05, "shoulder_x1": 0.17,
    "upper_arm": 0.18, "lower_arm": 0.16, "hand": 0.08,
    "stick_len": 0.90,
}


def _spec(P):
    """Lista de huesos: (clave, padre, head, tail, conectado, roll_ref, (grosor_a, grosor_b))."""
    lx, hz = P["leg_x"], P["hip_z"]
    ank = hz - P["upper_leg"] - P["lower_leg"]
    up, fw = Vector((0, 0, 1)), Vector((0, -1, 0))
    S = []
    S.append(("hips", None, (0, 0, hz), (0, 0, 0.40), False, fw, (0.26, 0.20)))
    S.append(("spine", "hips", (0, 0, 0.40), (0, 0, P["spine_top"]), True, fw, (0.30, 0.22)))
    S.append(("chest", "spine", (0, 0, P["spine_top"]), (0, 0, P["chest_top"]), True, fw, (0.34, 0.24)))
    S.append(("neck", "chest", (0, 0, P["chest_top"]), (0, 0, P["neck_top"]), True, fw, (0.14, 0.14)))
    S.append(("head", "neck", (0, 0, P["neck_top"]), (0, 0, P["head_top"]), True, fw, (0.46, 0.50)))
    for sd, sg in (("L", 1), ("R", -1)):
        x0, x1 = sg * P["shoulder_x0"], sg * P["shoulder_x1"]
        x2, x3 = x1 + sg * P["upper_arm"], x1 + sg * (P["upper_arm"] + P["lower_arm"])
        x4 = x3 + sg * P["hand"]
        z = P["shoulder_z"]
        S.append(("shoulder." + sd, "chest", (x0, 0, z), (x1, 0, z), False, up, (0.10, 0.10)))
        S.append(("upper_arm." + sd, "shoulder." + sd, (x1, 0, z), (x2, 0, z), True, up, (0.09, 0.09)))
        S.append(("lower_arm." + sd, "upper_arm." + sd, (x2, 0, z), (x3, 0, z), True, up, (0.08, 0.08)))
        S.append(("hand." + sd, "lower_arm." + sd, (x3, 0, z), (x4, 0, z), True, up, (0.10, 0.10)))
        x = sg * lx
        S.append(("upper_leg." + sd, "hips", (x, 0, hz), (x, 0, hz - P["upper_leg"]), False, fw, (0.11, 0.11)))
        S.append(("lower_leg." + sd, "upper_leg." + sd, (x, 0, hz - P["upper_leg"]), (x, 0, ank), True, fw, (0.09, 0.09)))
        S.append(("foot." + sd, "lower_leg." + sd, (x, 0, ank), (x, -P["foot_len"], ank - 0.02), True, up, (0.09, 0.08)))
        S.append(("toes." + sd, "foot." + sd, (x, -P["foot_len"], ank - 0.02), (x, -P["foot_len"] - P["toes_len"], ank - 0.02), True, up, (0.09, 0.04)))
        S.append(("whisker." + sd, "head", (sg * 0.04, -0.27, 1.05), (sg * 0.22, -0.30, 1.07), False, up, (0.01, 0.01)))
    xh = -(P["shoulder_x1"] + P["upper_arm"] + P["lower_arm"] + 0.04)
    S.append(("stick", "hand.R", (xh, 0, 0.25), (xh, 0, 0.25 + P["stick_len"]), False, fw, (0.04, 0.04)))
    return S


def _scaled(spec, s):
    return [(k, p, tuple(c * s for c in h), tuple(c * s for c in t), cn, rr, tuple(w * s for w in th))
            for (k, p, h, t, cn, rr, th) in spec]


def _box(bm, lo, hi):
    vs = [bm.verts.new((x, y, z)) for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])]
    for idx in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)):
        bm.faces.new([vs[i] for i in idx])
    return vs


def build_rig(name="proxy", naming="humanoid", scale=1.0, proportions=None, scene=None, collection=None):
    """Crea armature + malla en bloque (un solo objeto, pesos 100 % por hueso) y los enlaza a la
    coleccion (por defecto la raiz de `scene`). La escena debe ser la del contexto (usa bpy.ops).
    naming: "humanoid" | "alt" | dict clave->nombre. Devuelve dict con armature, mesh, names
    (clave->nombre), bones (nombres en orden), height_m (de la malla sin la vara)."""
    scene = scene or bpy.context.scene
    names = dict(NAMING[naming] if isinstance(naming, str) else naming)
    P = dict(PROPORTIONS_CAPATAZ)
    P.update(proportions or {})
    spec = _scaled(_spec(P), scale)
    coll = collection or scene.collection
    adata = bpy.data.armatures.new(name + "_rig")
    arm = bpy.data.objects.new(name + "_rig", adata)
    coll.objects.link(arm)
    bpy.context.view_layer.objects.active = arm
    arm.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    ebs = {}
    for key, parent, h, t, conn, rr, th in spec:
        eb = adata.edit_bones.new(names[key])
        eb.head, eb.tail = Vector(h), Vector(t)
        if parent:
            eb.parent = ebs[parent]
            eb.use_connect = conn
        eb.align_roll(rr)
        ebs[key] = eb
    bpy.ops.object.mode_set(mode="OBJECT")
    # malla en bloque
    bm = bmesh.new()
    deform = bm.verts.layers.deform.verify()
    obj = bpy.data.objects.new(name + "_mesh", bpy.data.meshes.new(name + "_mesh"))
    groups = {names[k]: obj.vertex_groups.new(name=names[k]) for k, *_ in spec}
    for key, parent, h, t, conn, rr, th in spec:
        h, t = Vector(h), Vector(t)
        ax = max(range(3), key=lambda i: abs((t - h)[i]))
        others = [i for i in range(3) if i != ax]
        lo, hi = [0.0] * 3, [0.0] * 3
        lo[ax], hi[ax] = min(h[ax], t[ax]), max(h[ax], t[ax])
        for i, w in zip(others, th):
            lo[i], hi[i] = h[i] - w / 2, h[i] + w / 2
        for v in _box(bm, lo, hi):
            v[deform][groups[names[key]].index] = 1.0
    bm.to_mesh(obj.data)
    bm.free()
    coll.objects.link(obj)
    obj.parent = arm
    mod = obj.modifiers.new("Armature", "ARMATURE")
    mod.object = arm
    zs = [v.co.z for v in obj.data.vertices]
    return {"armature": arm, "mesh": obj, "names": names, "bones": [names[s[0]] for s in spec],
            "scale": scale, "proportions": P, "height_m": round(max(z for z in zs if z <= P["head_top"] * scale + 1e-6), 4)}


# --- Pose por datos -----------------------------------------------------------------------------

def pose_world(arm, rot=None, head=None, frame=None, keyframe=False):
    """Pone la pose pedida en espacio del armature (sin depender del depsgraph).
    rot:  {hueso: matriz 3x3 / Quaternion} rotacion ABSOLUTA respecto al reposo, en ejes del armature
          (D = rot @ orientacion_reposo). Un hueso sin entrada hereda la rotacion del padre.
    head: {hueso: Vector} posicion de la cabeza en el armature (solo Hips y huesos no conectados).
    Con keyframe=True inserta rotacion (y posicion si el hueso no esta conectado) en `frame`.
    Devuelve {hueso: Matrix 4x4 de la pose conseguida}."""
    rot, head = rot or {}, head or {}
    bones = arm.data.bones
    done = {}

    def solve(b):
        if b.name in done:
            return done[b.name]
        Mr = b.matrix_local
        nat = (solve(b.parent) @ b.parent.matrix_local.inverted() @ Mr) if b.parent else Mr.copy()
        if b.name in rot or b.name in head:
            if b.name in rot:
                r = rot[b.name]
                r3 = (r.to_matrix() if isinstance(r, Quaternion) else Matrix(r).to_3x3()) @ Mr.to_3x3()
            else:
                r3 = nat.to_3x3()
            M = Matrix.Translation(head.get(b.name, nat.translation)) @ r3.to_4x4()
        else:
            M = nat
        pb = arm.pose.bones[b.name]
        B = nat.inverted() @ M
        pb.rotation_mode = "QUATERNION"
        pb.rotation_quaternion = B.to_quaternion().normalized()
        pb.scale = (1, 1, 1)
        pb.location = (0, 0, 0) if b.use_connect else B.translation
        if keyframe:
            pb.keyframe_insert("rotation_quaternion", frame=frame, group=b.name)
            if not b.use_connect and (b.name in head or B.translation.length > 1e-7):
                pb.keyframe_insert("location", frame=frame, group=b.name)
        done[b.name] = M
        return M

    for b in bones:
        solve(b)
    return done


def _leg_ik(H, A, l1, l2):
    """IK plano (y,z) de dos huesos. H cadera, A tobillo deseado (tuplas y,z). La rodilla va hacia -y
    (delante). Devuelve (angulo_muslo, angulo_pierna): giro en X desde 'hacia abajo' (+ = hacia atras)."""
    dy, dz = A[0] - H[0], A[1] - H[1]
    D = min(math.hypot(dy, dz), l1 + l2 - 1e-5)
    base = math.atan2(dz, dy)
    beta = math.acos(max(-1.0, min(1.0, (l1 * l1 + D * D - l2 * l2) / (2 * l1 * D))))
    best = None
    for sg in (1, -1):
        th = base + sg * beta
        K = (H[0] + l1 * math.cos(th), H[1] + l1 * math.sin(th))
        if best is None or K[0] < best[1][0]:
            best = (th, K)
    th, K = best
    ang_t = (K[0] - H[0], K[1] - H[1])
    ang_s = (A[0] - K[0], A[1] - K[1])
    a1 = math.atan2(ang_t[0], -ang_t[1])
    a2 = math.atan2(ang_s[0], -ang_s[1])
    return a1, a2


def _rx(a):
    return Matrix.Rotation(a, 3, "X")


def _rz(a):
    return Matrix.Rotation(a, 3, "Z")


def add_walk_test(rig, action_name="walk_test", fps=30, cycle_frames=18, half_stride=0.11, duty=0.6,
                  lift=0.04, hip_amp=0.0175, arm_swing_rad=0.35, scene=None):
    """Clip de marcha in place, cerrado (frame 0 == frame cycle_frames), una clave por frame, hecho por
    datos: pies por trayectoria (apoyo lineal a la velocidad del clip, vuelo suavizado) + IK analitico
    de piernas + cadera con 2 minimos y 2 maximos por ciclo + brazos en contrafase.
    Las 8 poses clave de la marcha (contacto, bajada, paso, subida por pierna) son los instantes
    phi=0, .125, .25, .375 (+0,5) del propio ciclo: no hay mas claves que frames.
    La raiz debe avanzar a `speed_mps` (en -Y) para que los pies no patinen.
    Devuelve {action, speed_mps, cycle_s, frames, fps, loop}."""
    scene = scene or bpy.context.scene
    arm, nm, s = rig["armature"], rig["names"], rig["scale"]
    P = rig["proportions"]
    sh = half_stride * s
    T = cycle_frames / fps
    speed = 2 * sh / (duty * T)
    hz0 = P["hip_z"] * s
    l1, l2 = P["upper_leg"] * s, P["lower_leg"] * s
    ank = hz0 - l1 - l2
    zmid = hz0 - 0.0375 * s
    arm.animation_data_create()
    act = bpy.data.actions.new(action_name)
    arm.animation_data.action = act
    for f in range(cycle_frames + 1):
        phi = (f / cycle_frames) % 1.0
        rot, head = {}, {}
        zh = zmid - hip_amp * s * math.cos(4 * math.pi * (phi - 0.05))
        head[nm["hips"]] = Vector((0, 0, zh))
        fwd = {}
        for sd, sg, ph in (("L", 1, phi), ("R", -1, (phi + 0.5) % 1.0)):
            if ph < duty:
                fx, fz = sh - 2 * sh * (ph / duty), 0.0
            else:
                u = (ph - duty) / (1 - duty)
                e = 3 * u * u - 2 * u ** 3
                fx, fz = -sh + 2 * sh * e, lift * s * math.sin(math.pi * u)
            fwd[sd] = fx
            a1, a2 = _leg_ik((0.0, zh), (-fx, ank + fz), l1, l2)
            rot[nm["upper_leg." + sd]] = _rx(a1)
            rot[nm["lower_leg." + sd]] = _rx(a2)
            rot[nm["foot." + sd]] = Matrix.Identity(3)
        rot[nm["upper_arm.L"]] = _rz(-arm_swing_rad * fwd["R"] / sh)
        rot[nm["upper_arm.R"]] = _rz(arm_swing_rad * fwd["L"] / sh)
        pose_world(arm, rot, head, frame=f, keyframe=True)
    try:
        act.use_frame_range = True
        act.frame_start, act.frame_end = 0, cycle_frames
        act.use_cyclic = True
    except Exception:
        pass
    scene.render.fps, scene.render.fps_base = fps, 1.0
    scene.frame_start, scene.frame_end = 0, cycle_frames
    return {"action": act, "speed_mps": speed, "cycle_s": T, "frames": cycle_frames, "fps": fps, "loop": True}


# --- Exportacion y comprobacion --------------------------------------------------------------------

def export_glb(objects, path, animations=True, scene=None):
    """Exporta `objects` (armature + malla) a glb binario, +Y arriba, un clip por accion.
    Solo pasa al exportador las opciones que existen en esta version de Blender."""
    for o in bpy.context.view_layer.objects:
        o.select_set(False)
    for o in objects:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objects[0]
    want = dict(filepath=path, export_format="GLB", use_selection=True, export_yup=True,
                export_animations=animations, export_animation_mode="ACTIONS", export_apply=False,
                export_skins=True, export_def_bones=False, export_force_sampling=True)
    ok = bpy.ops.export_scene.gltf.get_rna_type().properties.keys()
    return bpy.ops.export_scene.gltf(**{k: v for k, v in want.items() if k in ok})


def inspect_glb(path):
    """Lee la cabecera JSON de un glb: huesos del skin, animaciones, maximo de influencias por vertice."""
    with open(path, "rb") as f:
        f.read(12)
        ln, _ = struct.unpack("<II", f.read(8))
        j = json.loads(f.read(ln))
    skins = j.get("skins", [])
    joints = [j["nodes"][i]["name"] for i in skins[0]["joints"]] if skins else []
    return {"joints": joints, "joint_count": len(joints), "animations": [a["name"] for a in j.get("animations", [])],
            "meshes": [m["name"] for m in j.get("meshes", [])]}
