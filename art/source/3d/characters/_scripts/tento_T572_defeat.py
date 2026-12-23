"""T-572 (Paco, artista-3d): rehace los clips `defeat` (f0-f14 + cierre f15) y `defeat_loop` (f0-f59 + cierre f60) de Tento.
Blender sin interfaz:  blender.exe -b --python tento_T572_defeat.py -- [--preview] [--nosave]
Reentrante: parte de idle_limp f0 y sustituye las acciones defeat/defeat_loop del .blend base. FK pura, sin constraints.
Convencion: el glb mide (f_fin - f_ini)/30, asi que el ultimo key (f15 / f60) es una copia de la ultima pose (cierre).
"""
import sys, math, json
sys.path.insert(0, "./art/source/3d/characters/_scripts")
from t572_lib import *

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
PREVIEW = "--preview" in ARGS
NOSAVE = "--nosave" in ARGS
OUT = "./art/source/3d/_previews"
TMP = "C:/Users/usuario/AppData/Local/Temp"

bpy.ops.wm.open_mainfile(filepath=BLEND)
snap("idle_limp", 0)
P0 = capture()
M0_stick = arm().pose.bones["stick"].matrix.copy()
arm().animation_data.action = None

# ---------------- parametros de la pose final (tumbado boca abajo) ----------------
HIP_X = 77.0          # cuerpo cae hacia delante
SPINE_X = 0.0
NECK_X = -28.0
HEAD_X = -74.0
HEAD_ROLL = 62.0      # giro de la cabeza sobre la mejilla (torsion del cuello), grados
CHEST_TWIST = 12.0
ARM_X = -158.0        # brazos extendidos hacia delante
ARM_SPLAY = 32.0
LEG_SPLAY = 12.0
CONTACT, SQUASH = 10, 11
HZ_EXP = float(os.environ.get('HZ_EXP', '2.5'))
SQ_SPINE = float(os.environ.get('SQS','-2'))
SQ_CHEST = float(os.environ.get('SQC','-2'))
LIFT = {}   # f -> subida extra de caderas para que el cuerpo no cruce el suelo
UPL = {}    # f -> giro extra de muslos (X, grados) que levanta los pies del suelo
WADJ = {}   # f -> ajuste de caida de bigotes para que no crucen el suelo
DROOP = 40.0

def ease_in(t): return t * t
def clamp01(t): return max(0.0, min(1.0, t))

def prog(f):
    """progreso de la caida 0..1 (contacto en f10)."""
    k = {0: 0.0, 2: 0.03, 4: 0.12, 6: 0.30, 8: 0.58, 9: 0.80, 10: 1.0}
    if f >= 10: return 1.0
    xs = sorted(k); 
    for a, b in zip(xs, xs[1:]):
        if a <= f <= b:
            return k[a] + (k[b] - k[a]) * (f - a) / (b - a)

def build_pose(f, hips_z_final, breath=0.0):
    """aplica la pose del frame f sobre la pose de pie P0. Devuelve dict con datos extra."""
    apply(P0)
    s = prog(f)
    sa = clamp01(s * 1.12)          # brazos van por delante
    sh = clamp01((s - 0.2) / 0.8)   # cabeza se retrasa
    sq = {SQUASH: 1.0, 12: 0.0, 13: 0.0}.get(f, 0.0)          # compresion al impacto
    reb = {12: 0.026, 13: 0.009}.get(f, 0.0)                  # rebote de caderas (<=3 cm)
    roll = {10: 0.55, 11: 1.0, 12: 1.0, 13: 1.0}.get(f, 1.0 if f >= 14 else 0.0)
    # cuerpo
    rotw("Hips", X, HIP_X * s)
    pivy = arm().pose.bones["Hips"].head
    hz = 0.476 + (hips_z_final - 0.476) * (s ** HZ_EXP) - 0.016 * sq + reb + LIFT.get(f, 0.0)
    hy = -0.30 * s
    movw("Hips", (0.0, hy, hz - arm().pose.bones["Hips"].head.z))
    rotw("Spine", X, (SPINE_X + SQ_SPINE * sq) * s)
    rotw("Chest", Y, CHEST_TWIST * s)      # torsion del torso sobre el eje de la columna (eje -Y tras la caida)
    rotw("Chest", X, SQ_CHEST * sq)
    rotw("Neck", X, NECK_X * sh)
    rotw("Head", X, HEAD_X * sh)
    rotw("Head", Y, -HEAD_ROLL * roll * clamp01(s))   # mejilla al suelo (eje del hocico)
    # bigotes: barridos hacia atras en la caida, caidos y quietos desde el contacto
    dr = {10: DROOP * 0.9, 11: DROOP + 6, 12: DROOP + 3, 13: DROOP + 1}.get(f, DROOP if f >= 14 else 0.45 * DROOP * s)
    dr += WADJ.get(f, 0.0)
    rotw("whisker_L", X, dr); rotw("whisker_R", X, dr)
    rotw("whisker_L", Z, 14 * s); rotw("whisker_R", Z, -14 * s)
    # brazos hacia delante y abiertos
    for b, sg in (("LeftUpperArm", 1), ("RightUpperArm", -1)):
        rotw(b, X, ARM_X * sa)
        rotw(b, Z, sg * (ARM_SPLAY + 6 * sq) * sa)
    rotw("LeftLowerArm", X, -10 * sa); rotw("RightLowerArm", X, -18 * sa)
    # piernas atras, abiertas
    for b, sg in (("LeftUpperLeg", 1), ("RightUpperLeg", -1)):
        rotw(b, Z, sg * LEG_SPLAY * s)
        rotw(b, X, UPL.get(f, 0.0))
    rotw("LeftLowerLeg", X, 36 * s); rotw("RightLowerLeg", X, 46 * s)
    rotw("LeftFoot", X, 28 * s); rotw("RightFoot", X, 18 * s)
    # carcaj torcido sobre la espalda (no cruza el suelo)
    rotw("quiver", X, 40 * s); rotw("quiver", Z, 135 * s)
    if breath:
        movw("Chest", (0, 0, breath))
    return {"s": s}

# ------------ bastón: suelto del brazo, cae y rebota en el suelo ------------
def stick_final_matrix(hand_tail):
    """matriz mundo final del bastón: tumbado en el suelo, a 0.15-0.25 m de la mano."""
    R = Matrix.Rotation(math.radians(90), 4, X) @ Matrix.Rotation(math.radians(-20), 4, Z)  # eje z->-Y, girado
    R = Matrix.Rotation(math.radians(-32), 4, Z) @ Matrix.Rotation(math.radians(90), 4, X)
    base = R @ M0_stick.to_3x3().to_4x4()
    base.translation = Vector((0, 0, 0))
    best = None
    return base

def stick_mesh_verts_for(M):
    """vertices del bastón si pb.matrix = M (usa pose real y la evalua)."""
    arm().pose.bones["stick"].matrix = M; upd()
    return verts_world(bpy.data.objects["Tento_stick"])

def solve_stick(hand_tail, target=0.20):
    """tumba el baston en el suelo a ~target de la punta de la mano (vertice mas cercano), bisecando el desplazamiento lateral."""
    R = Matrix.Rotation(math.radians(62), 4, Z) @ Matrix.Rotation(math.radians(90), 4, X)
    rot = R.to_3x3() @ M0_stick.to_3x3()
    def place(d):
        M = rot.to_4x4(); M.translation = Vector((hand_tail.x - 0.12, hand_tail.y + d, 0.3))
        vs = stick_mesh_verts_for(M)
        dz = -min(v.z for v in vs) + 0.002
        M.translation.z += dz
        vs = [v + Vector((0, 0, dz)) for v in vs]
        return M, min((v - hand_tail).length for v in vs)
    lo, hi = 0.0, 1.2
    for _ in range(30):
        mid = (lo + hi) / 2
        M, dist = place(mid)
        if dist < target: lo = mid
        else: hi = mid
    M, dist = place((lo + hi) / 2)
    return M, dist

# ---------------- construir todos los frames ----------------
def mesh_minz(names=None):
    return min(minz(o.name) for o in meshes() if names is None or o.name in names)

BODY = ["Tento_game", "Tento_harness", "Tento_claws_hand", "Tento_claws_foot", "Tento_toes", "Tento_eyes", "Tento_lids", "Tento_tag", "Tento_soil_clods", "Tento_splint"]

DEBUG = "--debug" in ARGS
def dbg(tag, f=14, hzf=0.2):
    build_pose(f, hzf)
    print("DBG", tag, {o.name: round(minz(o.name), 3) for o in meshes()})
    print("DBG snout tail", [round(x,2) for x in wpos("snout","tail")])
    print("DBG bones", {pb.name: [round(x, 2) for x in pb.head] for pb in arm().pose.bones if pb.name in ("Hips","Spine","Chest","Neck","Head","snout","LeftHand","RightHand","LeftFoot","RightFoot","quiver")})
    for nm, eye in (("R", (3.2, -1.0, 1.3)), ("L", (-3.2, -1.0, 1.3)), ("F", (0.3, -3.4, 1.4))):
        shot(f"{TMP}/t572_{tag}_{nm}.png", eye, (0, -0.2, 0.3), res=480)
if DEBUG:
    render_setup(480)
    g = bpy.data.objects["A3ground"]; g.material_slots[0].material.node_tree.nodes["Principled BSDF"].inputs[0].default_value = (0.05, 0.045, 0.04, 1)
    dbg("d1", 14, float(ARGS[ARGS.index('--hz')+1]) if '--hz' in ARGS else 0.2)
    from collections import Counter
    for nm in ("Tento_game", "Tento_tag", "Tento_harness"):
        o = bpy.data.objects[nm]; dg = bpy.context.evaluated_depsgraph_get(); e = o.evaluated_get(dg); me = e.to_mesh()
        c = Counter(); 
        for v in me.vertices:
            w = e.matrix_world @ v.co
            if w.z < -0.05:
                g = max(o.data.vertices[v.index].groups, key=lambda g: g.weight)
                c[o.vertex_groups[g.group].name] += 1
        print("DBG low", nm, dict(c))
        lows = sorted([(e.matrix_world @ v.co) for v in me.vertices], key=lambda w: w.z)[:6]
        print("DBG lowpos", nm, [[round(x, 2) for x in w] for w in lows])
    sys.exit(0)

# calibracion: caderas z final para que el cuerpo apoye (min z = 0)
hz = 0.20
for _ in range(8):
    build_pose(14, hz)
    m = mesh_minz(BODY)
    hz -= m
HIPS_Z_FINAL = hz
for _ in range(14):
    build_pose(14, HIPS_Z_FINAL)
    if minz("Tento_whiskers") >= -0.004 or DROOP <= 0: break
    DROOP = max(0.0, DROOP - 4.0)
print("T572 DROOP", DROOP, "whisker minz", round(minz("Tento_whiskers"), 3))
print("T572 HIPS_Z_FINAL", round(hz, 3))

def stick_data():
    build_pose(14, HIPS_Z_FINAL)
    ht = wpos("RightHand", "tail")
    M, dist = solve_stick(ht)
    return M, dist

# correccion por frame: el cuerpo no cruza el suelo en la caida/impacto; los bigotes tampoco
HIPS_PREV = {}
for f in range(2, 14):
    build_pose(f, HIPS_Z_FINAL)
    if mesh_minz(BODY) >= -0.004:
        HIPS_PREV[f] = wpos('Hips').z; continue
    m = mesh_minz(BODY)
    if m < -0.004:
        LIFT[f] = -m
        if f < 10:
            # las caderas nunca suben durante la caida: tope = altura del frame anterior
            build_pose(f, HIPS_Z_FINAL); h = wpos("Hips").z
            prev_h = HIPS_PREV.get(f - 1, 0.476)
            over = h - (prev_h - 0.004)
            if over > 0: LIFT[f] = max(0.0, LIFT[f] - over)
    build_pose(f, HIPS_Z_FINAL); HIPS_PREV[f] = wpos("Hips").z
print("T572 UPL", UPL)
if "--scan" in sys.argv:
    LIFT.clear(); WADJ.clear()
    for f in (10, 11, 12):
        row = []
        for w in (-60, -30, 0, 30, 60):
            WADJ[f] = float(w); build_pose(f, HIPS_Z_FINAL); row.append((w, round(minz("Tento_whiskers"), 3)))
        WADJ[f] = 0.0; build_pose(f, HIPS_Z_FINAL)
        print("T572 scan whisk", f, row, "body", round(mesh_minz(BODY), 3), "game", round(minz("Tento_game"), 3))
    sys.exit(0)

M_stick_final, stick_dist = stick_data()
print("T572 stick dist", round(stick_dist, 3))

RELEASE, LAND = 3, 11
frames = {}   # f -> capture()
extra = {}
def make_frame(f, breath=0.0):
    build_pose(f, HIPS_Z_FINAL, breath)
    pb = arm().pose.bones["stick"]
    if f >= RELEASE:
        # matriz de liberacion = pose "pegada" al brazo en el frame RELEASE
        if "rel" not in extra:
            build_pose(RELEASE, HIPS_Z_FINAL)
            extra["rel"] = arm().pose.bones["stick"].matrix.copy()
            build_pose(f, HIPS_Z_FINAL, breath)
        Mr = extra["rel"]
        u = clamp01((f - RELEASE) / (LAND - RELEASE))
        ue = u * u
        pos = Mr.translation.lerp(M_stick_final.translation, ue)
        # arco: un poco hacia arriba al principio
        pos.z += 0.12 * math.sin(math.pi * u) * (1 - u)
        q = Mr.to_quaternion().slerp(M_stick_final.to_quaternion(), clamp01(u * 1.15))
        M = q.to_matrix().to_4x4(); M.translation = pos
        if f >= LAND:
            M = M_stick_final.copy()
            zb = {12: 0.030, 13: 0.008}.get(f, 0.0)
            M.translation.z += zb
        pb.matrix = M; upd()
    return capture()

for f in range(0, 15):
    frames[f] = make_frame(f)
    extra[f] = {"hips_z": wpos("Hips").z}

# bucle: f0 = defeat f14, respiracion <= 2 mm (ciclo cerrado)
loop = {}
for f in range(0, 60):
    br = 0.002 * math.sin(2 * math.pi * f / 60.0)
    build_pose(14, HIPS_Z_FINAL, br)
    arm().pose.bones["stick"].matrix = M_stick_final; upd()
    loop[f] = capture()

# ---------------- escribir acciones ----------------
def write_action(name, frame_states, hold_frame):
    old = bpy.data.actions.get(name)
    if old: bpy.data.actions.remove(old)
    a = bpy.data.actions.new(name); a.use_fake_user = True
    o = arm(); o.animation_data_create(); o.animation_data.action = a
    prevq = {}
    seq = sorted(frame_states)
    seq_all = seq + [hold_frame]
    for f in seq_all:
        st = frame_states[f] if f in frame_states else frame_states[seq[-1]]
        for n, (l, q, s) in st.items():
            pb = o.pose.bones[n]
            q = q.copy()
            if n in prevq and q.dot(prevq[n]) < 0: q.negate()
            prevq[n] = q
            pb.location = l; pb.rotation_quaternion = q; pb.scale = s
            pb.keyframe_insert("location", frame=f)
            pb.keyframe_insert("rotation_quaternion", frame=f)
            pb.keyframe_insert("scale", frame=f)
    return a

a1 = write_action("defeat", frames, 15)
a2 = write_action("defeat_loop", loop, 60)
for a in (a1, a2):
    print("T572 action", a.name, [round(x) for x in a.frame_range])
arm().animation_data.action = None

# ---------------- medidas ----------------
def measure():
    res = {}
    set_action("defeat")
    hips = {}; minzs = {}
    for f in range(0, 16):
        bpy.context.scene.frame_set(f); upd()
        hips[f] = round(wpos("Hips").z, 3)
        minzs[f] = {n: round(minz(n), 3) for n in ("Tento_game", "Tento_quiver", "Tento_mast", "Tento_flags", "Tento_stick", "Tento_whiskers", "Tento_harness")}
    res["hips_z"] = hips; res["minz"] = minzs
    return res

def preview(tag, frames_=(0, 6, 10, 14), views=(("F", (0.9, -3.6, 1.2)), ("R", (-3.4, -0.6, 1.3)), ("L", (3.4, -0.6, 1.3)))):
    render_setup(420)
    g = bpy.data.objects["A3ground"]; g.material_slots[0].material.node_tree.nodes["Principled BSDF"].inputs[0].default_value = (0.05, 0.045, 0.04, 1)
    set_action("defeat")
    for f in frames_:
        bpy.context.scene.frame_set(f); upd()
        for vn, eye in views:
            shot(f"{TMP}/t572_{tag}_{f}_{vn}.png", eye, (0, -0.3, 0.3), res=420)

if PREVIEW:
    import importlib
    try:
        preview("pv", (8, 9, 11, 12), (("F", (0.9, -3.6, 1.2)), ("T", (0.01, -0.35, 4.4)), ("L", (3.4, -0.6, 1.3))))
    except Exception as ex:
        print("T572 preview error", ex)

if NOSAVE is False:
    bpy.ops.wm.save_mainfile()
    print("T572 saved base blend")
