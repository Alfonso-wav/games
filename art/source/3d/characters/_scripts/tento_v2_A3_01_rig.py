# tento_v2_A3_01_rig.py - rig de Tento v2 (T-021.A3). Blender 5.3. Yumiko Abad (animador).
# Se ejecuta sobre mole_v2_block.blend (T-pose, mira a -Y, +Z arriba, izquierda = +X):
#   exec(open(r"./art/source/3d/characters/_scripts/tento_v2_A3_01_rig.py", encoding="utf-8").read())
#   build_armature()      # crea "Armature" con los huesos (nombres SkeletonProfileHumanoid + extras del brief)
#   weight_body()         # pesos del cuerpo (heat + limpieza) y piezas rigidas
# Nombres: SkeletonProfileHumanoid tal cual (Hips, Spine, Chest, Neck, Head, LeftShoulder...) y los extras del brief
# con su nombre (snout, lid.L, lid.R, whisker, quiver, flag_1..3, stick). Mapeo brief -> humanoide en BRIEF_TO_HUMANOID.
import bpy, bmesh, math
import numpy as np
from mathutils import Vector, Matrix

ARM = "Armature"
BRIEF_TO_HUMANOID = {
    "root": "Root", "hips": "Hips", "spine": "Spine", "chest": "Chest", "neck": "Neck", "head": "Head",
    "shoulder.L": "LeftShoulder", "upper_arm.L": "LeftUpperArm", "forearm.L": "LeftLowerArm", "hand.L": "LeftHand",
    "shoulder.R": "RightShoulder", "upper_arm.R": "RightUpperArm", "forearm.R": "RightLowerArm", "hand.R": "RightHand",
    "thigh.L": "LeftUpperLeg", "shin.L": "LeftLowerLeg", "foot.L": "LeftFoot", "toe.L": "LeftToes",
    "thigh.R": "RightUpperLeg", "shin.R": "RightLowerLeg", "foot.R": "RightFoot", "toe.R": "RightToes",
    "snout": "snout", "lid.L": "lid.L", "lid.R": "lid.R", "whisker": "whisker",
    "quiver": "quiver", "flag_1": "flag_1", "flag_2": "flag_2", "flag_3": "flag_3", "stick": "stick",
}
# huesos que deforman la malla del cuerpo (heat) y huesos rigidos
BODY_BONES = ["Hips", "Spine", "Chest", "Neck", "Head", "snout",
              "LeftShoulder", "LeftUpperArm", "LeftLowerArm", "LeftHand",
              "RightShoulder", "RightUpperArm", "RightLowerArm", "RightHand",
              "LeftUpperLeg", "LeftLowerLeg", "LeftFoot", "LeftToes",
              "RightUpperLeg", "RightLowerLeg", "RightFoot", "RightToes"]

# Articulaciones (metros, T-pose). Medidas sobre los loops de la malla en bloque.
HIP_Z, KNEE_Z, ANK_Z, LEG_X = 0.30, 0.16, 0.065, 0.14
SH_X, EL_X, WR_X, HAND_X, ARM_Z = 0.26, 0.40, 0.515, 0.666, 0.72


def _tube_axis(obj, island_mask=None):
    co = np.array([v.co[:] for v in obj.data.vertices])
    if island_mask is not None:
        co = co[island_mask]
    c = co.mean(0)
    u, s, vt = np.linalg.svd(co - c)
    d = vt[0]
    if d[2] < 0:
        d = -d
    t = (co - c) @ d
    return c, d, t.min(), t.max()


def _islands(o):
    bm = bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table()
    seen, out = set(), []
    for v in bm.verts:
        if v.index in seen:
            continue
        st, comp = [v], []
        seen.add(v.index)
        while st:
            a = st.pop(); comp.append(a.index)
            for e in a.link_edges:
                b = e.other_vert(a)
                if b.index not in seen:
                    seen.add(b.index); st.append(b)
        out.append(comp)
    bm.free()
    return out


def quiver_parts():
    """Devuelve (indices_tubo, indices_correa) de tento_quiver: el tubo es la isla con y>0.2."""
    q = bpy.data.objects["tento_quiver"]
    isl = _islands(q)
    ys = [np.mean([q.data.vertices[i].co.y for i in c]) for c in isl]
    tube = isl[int(np.argmax(ys))]
    strap = isl[int(np.argmin(ys))]
    return tube, strap


def bone_table():
    """[(nombre, padre, head, tail, conectado, roll_ref)] en el orden de creacion."""
    up, fw = Vector((0, 0, 1)), Vector((0, -1, 0))
    T = []
    T.append(("Root", None, (0, 0, 0), (0, 0, 0.12), False, fw))
    T.append(("Hips", "Root", (0, 0.0, 0.32), (0, 0, 0.44), False, fw))
    T.append(("Spine", "Hips", (0, 0, 0.44), (0, 0, 0.60), True, fw))
    T.append(("Chest", "Spine", (0, 0, 0.60), (0, 0, 0.80), True, fw))
    T.append(("Neck", "Chest", (0, 0, 0.80), (0, 0.03, 0.92), True, fw))
    T.append(("Head", "Neck", (0, 0.03, 0.92), (0, 0.03, 1.30), True, fw))
    T.append(("snout", "Head", (0, -0.20, 1.06), (0, -0.50, 1.10), False, up))
    T.append(("whisker", "snout", (0, -0.37, 1.04), (0, -0.43, 1.04), False, up))
    for sd, sg in (("Left", 1), ("Right", -1)):
        z = ARM_Z
        T.append((sd + "Shoulder", "Chest", (sg * 0.08, 0, z), (sg * SH_X, 0, z), False, up))
        T.append((sd + "UpperArm", sd + "Shoulder", (sg * SH_X, 0, z), (sg * EL_X, 0, z), True, up))
        T.append((sd + "LowerArm", sd + "UpperArm", (sg * EL_X, 0, z), (sg * WR_X, 0, z), True, up))
        T.append((sd + "Hand", sd + "LowerArm", (sg * WR_X, 0, z), (sg * HAND_X, 0, z), True, up))
        x = sg * LEG_X
        T.append((sd + "UpperLeg", "Hips", (x, 0, HIP_Z), (x, 0, KNEE_Z), False, fw))
        T.append((sd + "LowerLeg", sd + "UpperLeg", (x, 0, KNEE_Z), (x, 0, ANK_Z), True, fw))
        T.append((sd + "Foot", sd + "LowerLeg", (x, 0, ANK_Z), (x, -0.10, 0.03), True, up))
        T.append((sd + "Toes", sd + "Foot", (x, -0.10, 0.03), (x, -0.15, 0.015), True, up))
    for nm, sg in (("lid.L", 1), ("lid.R", -1)):
        e = bpy.data.objects["tento_" + nm]
        co = np.array([v.co[:] for v in e.data.vertices])
        cy, cz = (co[:, 1].min() + co[:, 1].max()) / 2, co[:, 2].max() - 0.004
        T.append((nm, "Head", (sg * 0.114, cy, cz), (sg * 0.172, cy, cz), False, up))
    # carcaj y banderitas
    q = bpy.data.objects["tento_quiver"]
    tube, _ = quiver_parts()
    mask = np.zeros(len(q.data.vertices), bool); mask[tube] = True
    c, d, t0, t1 = _tube_axis(q, mask)
    head = c + d * (t0 + 0.04)
    tail = c + d * t1
    T.append(("quiver", "Chest", tuple(head), tuple(tail), False, fw))
    for i in (1, 2, 3):
        f = bpy.data.objects["tento_flag_%d" % i]
        co = np.array([v.co[:] for v in f.data.vertices])
        base = np.array([0.159, 0.28, 0.715])
        far = co[np.argmax(np.linalg.norm(co - base, axis=1))]
        mast = (far - base) / np.linalg.norm(far - base)
        T.append(("flag_%d" % i, "quiver", tuple(base), tuple(base + mast * 0.30), False, fw))
    # vara: eje en la mano derecha (x = -0.585), el hueso arranca en el centro de la empunadura
    T.append(("stick", "RightHand", (-0.585, 0, 0.725), (-0.585, 0, 2.07), False, fw))
    return T


def _smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0.0, 1.0)
    return t * t * (3 - 2 * t)


def _set_weights(obj, W, names):
    """W: (n_verts, n_bones) -> grupos de vertices del objeto (solo pesos > 1e-4)."""
    for g in list(obj.vertex_groups):
        obj.vertex_groups.remove(g)
    vg = {n: obj.vertex_groups.new(name=n) for n in names}
    for i in range(W.shape[0]):
        for j, n in enumerate(names):
            if W[i, j] > 1e-4:
                vg[n].add([i], float(W[i, j]), "REPLACE")


def _get_weights(obj, names):
    idx = {g.index: g.name for g in obj.vertex_groups}
    pos = {n: i for i, n in enumerate(names)}
    W = np.zeros((len(obj.data.vertices), len(names)))
    for v in obj.data.vertices:
        for g in v.groups:
            n = idx[g.group]
            if n in pos:
                W[v.index, pos[n]] = g.weight
    return W


def _parent_rigid(obj, arm):
    obj.parent = arm
    obj.matrix_parent_inverse = Matrix.Identity(4)
    for m in list(obj.modifiers):
        if m.type == "ARMATURE":
            obj.modifiers.remove(m)
    m = obj.modifiers.new("Armature", "ARMATURE")
    m.object = arm


def heat_weights(arm, body):
    """Heat de Blender solo con los huesos que deforman el cuerpo; deja el objeto parenteado al armature."""
    for b in arm.data.bones:
        b.use_deform = b.name in BODY_BONES
    for g in list(body.vertex_groups):
        body.vertex_groups.remove(g)
    for m in list(body.modifiers):
        body.modifiers.remove(m)
    body.parent = None
    for o in bpy.context.view_layer.objects:
        o.select_set(False)
    body.select_set(True); arm.select_set(True)
    bpy.context.view_layer.objects.active = arm
    with bpy.context.temp_override(active_object=arm, selected_objects=[body, arm], selected_editable_objects=[body, arm]):
        bpy.ops.object.parent_set(type="ARMATURE_AUTO")


def weight_body():
    """Pesos del cuerpo (heat + cabeza rigida con transicion de cuello + hocico + limite de 4 influencias) y piezas rigidas."""
    arm = bpy.data.objects[ARM]
    body = bpy.data.objects["tento_body"]
    heat_weights(arm, body)
    names = BODY_BONES
    W = _get_weights(body, names)
    co = np.array([v.co[:] for v in body.data.vertices])
    j = {n: i for i, n in enumerate(names)}
    # cabeza: cráneo, cara y mejillas rigidos a Head; transicion a Neck entre z 0.84 y 0.96
    head_zone = (np.abs(co[:, 0]) < 0.25) & (co[:, 2] > 0.80)
    wh = _smooth(0.86, 0.97, co[:, 2])
    for i in np.where(head_zone)[0]:
        rest = W[i].copy(); rest[j["Head"]] = 0; rest[j["snout"]] = 0
        # el resto (cuello/pecho/hombros) sale del heat, o de Neck si el heat no dio nada
        if rest.sum() < 1e-6:
            rest[j["Neck"]] = 1.0
        rest /= rest.sum()
        W[i] = rest * (1 - wh[i])
        W[i, j["Head"]] = wh[i]
    # hocico: de y=-0.22 (a la altura de las mejillas) a -0.36 pasa de Head a snout
    ws = _smooth(0.22, 0.36, -co[:, 1]) * (co[:, 2] > 0.92) * (np.abs(co[:, 0]) < 0.22)
    W[:, j["snout"]] = W[:, j["Head"]] * ws
    W[:, j["Head"]] *= (1 - ws)
    # manos: palas rigidas a Hand desde x=0.53, transicion antebrazo -> mano entre 0.49 y 0.53
    for sd, sg in (("Left", 1), ("Right", -1)):
        ax = sg * co[:, 0]
        zone = (ax > 0.47)
        wh2 = _smooth(0.495, 0.535, ax)
        for i in np.where(zone)[0]:
            rest = W[i].copy(); rest[j[sd + "Hand"]] = 0
            if rest.sum() < 1e-6:
                rest[j[sd + "LowerArm"]] = 1
            rest /= rest.sum()
            W[i] = rest * (1 - wh2[i]); W[i, j[sd + "Hand"]] = wh2[i]
    # limite de 4 influencias + normalizar
    for i in range(W.shape[0]):
        if (W[i] > 1e-4).sum() > 4:
            keep = np.argsort(W[i])[::-1][:4]
            m = np.zeros_like(W[i]); m[keep] = W[i][keep]; W[i] = m
        W[i] /= W[i].sum()
    _set_weights(body, W, names)
    _parent_rigid(body, arm)
    # piezas rigidas
    def rigid(objname, bone):
        o = bpy.data.objects[objname]
        for g in list(o.vertex_groups):
            o.vertex_groups.remove(g)
        vg = o.vertex_groups.new(name=bone)
        vg.add(list(range(len(o.data.vertices))), 1.0, "REPLACE")
        _parent_rigid(o, arm)
    for n, b in (("tento_helmet", "Head"), ("tento_eye.L", "Head"), ("tento_eye.R", "Head"),
                 ("tento_lid.L", "lid.L"), ("tento_lid.R", "lid.R"), ("tento_whiskers", "whisker"),
                 ("tento_claws.L", "LeftHand"), ("tento_claws.R", "RightHand"), ("tento_stick", "stick"),
                 ("tento_flag_1", "flag_1"), ("tento_flag_2", "flag_2"), ("tento_flag_3", "flag_3")):
        rigid(n, b)
    # carcaj: tubo rigido a quiver; correa y chaleco copian el peso del cuerpo mas cercano
    q = bpy.data.objects["tento_quiver"]
    tube, strap = quiver_parts()
    for g in list(q.vertex_groups):
        q.vertex_groups.remove(g)
    vgq = q.vertex_groups.new(name="quiver"); vgq.add(tube, 1.0, "REPLACE")
    vgc = q.vertex_groups.new(name="Chest"); vgc.add(strap, 1.0, "REPLACE")
    _parent_rigid(q, arm)
    Wb = _get_weights(body, names)
    for objname in ("tento_vest",):
        o = bpy.data.objects[objname]
        pts = np.array([v.co[:] for v in o.data.vertices])
        Wo = np.zeros((len(pts), len(names)))
        for i, p in enumerate(pts):
            k = np.argmin(np.linalg.norm(co - p, axis=1))
            Wo[i] = Wb[k]
        _set_weights(o, Wo, names)
        _parent_rigid(o, arm)
    # la correa: pesos del cuerpo (sigue al torso); el tubo queda rigido a quiver
    pts = np.array([q.data.vertices[i].co[:] for i in strap])
    Ws = np.zeros((len(q.data.vertices), len(names)))
    for n_i, i in enumerate(strap):
        k = np.argmin(np.linalg.norm(co - pts[n_i], axis=1))
        Ws[i] = Wb[k]
    for g in list(q.vertex_groups):
        q.vertex_groups.remove(g)
    vgq = q.vertex_groups.new(name="quiver"); vgq.add(tube, 1.0, "REPLACE")
    vgs = {n: q.vertex_groups.new(name=n) for n in names}
    for i in strap:
        for jn, n in enumerate(names):
            if Ws[i, jn] > 1e-4:
                vgs[n].add([i], float(Ws[i, jn]), "REPLACE")
    for b in arm.data.bones:
        b.use_deform = b.name != "Root"
    return {"verts": len(co)}


def build_armature():
    scn = bpy.context.scene
    scn.render.fps, scn.render.fps_base = 30, 1.0
    if ARM in bpy.data.objects:
        bpy.data.objects.remove(bpy.data.objects[ARM], do_unlink=True)
    ad = bpy.data.armatures.new(ARM)
    arm = bpy.data.objects.new(ARM, ad)
    scn.collection.objects.link(arm)
    bpy.context.view_layer.objects.active = arm
    for o in bpy.context.view_layer.objects:
        o.select_set(False)
    arm.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    ebs = {}
    for nm, parent, h, t, conn, rr in bone_table():
        eb = ad.edit_bones.new(nm)
        eb.head, eb.tail = Vector(h), Vector(t)
        if parent:
            eb.parent = ebs[parent]
            eb.use_connect = conn
        eb.align_roll(rr)
        ebs[nm] = eb
    bpy.ops.object.mode_set(mode="OBJECT")
    ad.display_type = "OCTAHEDRAL"
    arm.show_in_front = True
    return arm
