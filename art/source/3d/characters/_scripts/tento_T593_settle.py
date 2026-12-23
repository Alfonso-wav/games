"""T-593 (Paco, artista-3d): clip `settle` (asentamiento al parar) de Tento v3.1. Blender sin interfaz.

  blender.exe -b --python tento_T593_settle.py -- --build     crea/reemplaza la accion `settle` en el .blend base y guarda
  blender.exe -b --python tento_T593_settle.py -- --measure   mide (no guarda)
  blender.exe -b --python tento_T593_settle.py -- --sheet     renderiza los paneles de la hoja de contacto en TMP (no guarda)
  blender.exe -b --python tento_T593_settle.py -- --export    exporta los 14 clips a game/assets/models/characters/tento_v31.glb (no guarda el .blend)

Reentrante: --build parte siempre de idle_limp f0 y sustituye la accion `settle`; el resto de acciones no se toca.
Clip: 30 fps, f0..f6 (6 f = 0,20 s), f6 = f0 (vuelve a idle). Pensado como capa ADITIVA sobre idle: f0 = pose idle_limp f0
(referencia); varian solo Hips, Spine, Chest, las dos piernas (muslo, espinilla, pie: pies clavados) y el brazo derecho
(hombro, codo; la mano sigue clavada en la vara). Raiz (objeto armature) sin pista; la cadera no se mueve en X/Y.
Los demas huesos llevan clave constante = idle f0.
"""
import sys, math, os, json
sys.path.insert(0, "./art/source/3d/characters/_scripts")
from t572_lib import *

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
MODE = "export" if "--export" in ARGS else "measure" if "--measure" in ARGS else "sheet" if "--sheet" in ARGS else "build"
TMP = "C:/Users/usuario/AppData/Local/Temp/t593"
os.makedirs(TMP, exist_ok=True)
GLB = "./game/assets/models/characters/tento_v31.glb"
N = 6   # f0..f6 ; f6 = f0

# ------------------------------------------------------------------ curvas (cm / grados), f0..f5 (f6 = f0)
# bajada de la cadera en cada lado. Pierna sana (derecha): carga primero, pico f2 (0,067 s: dentro del retardo SFX).
# Pierna mala (izquierda, rigida): cede mas tarde, pico f4 (+2 f), sin rebote.  Valores en cm, negativo = baja.
HIP_R = [0.0, -1.4, -1.9, -0.9, -0.1, 0.45, 0.0]
HIP_L = [0.0, -0.2, -0.6, -1.1, -1.4, -0.3, 0.0]
SPINE_PITCH = [0.0, 0.9, 1.3, 0.6, -0.3, -0.15, 0.0]    # grados, + = inclina hacia delante (-Y)
CHEST_PITCH = [0.0, 0.4, 0.6, 0.3, -0.2, -0.1, 0.0]
HIP_HALF_W = 0.1685                                       # m, semiancho entre las caderas (medido en idle f0)
ROLL_COMP = 0.6                                           # fraccion del balanceo de pelvis que el torso compensa

VARY = {"Hips", "Spine", "Chest", "LeftUpperLeg", "LeftLowerLeg", "LeftFoot", "RightUpperLeg", "RightLowerLeg", "RightFoot",
        "RightUpperArm", "RightLowerArm", "RightHand"}

def hide_meshes(h):
    for m in meshes(): m.hide_viewport = h

def solve_chain(upper, lower, foot, target_head, M_end):
    """gira upper y lower sobre X (y el muslo sobre Y, para absorber el balanceo de la pelvis) para que la cola de `lower` caiga en target_head (y,z); luego restaura la
    orientacion mundo de `foot` (M_end). Newton con jacobiano numerico."""
    o = arm(); pu, pl, pf = o.pose.bones[upper], o.pose.bones[lower], o.pose.bones[foot]
    qu = (pu.location.copy(), pu.rotation_quaternion.copy(), pu.scale.copy())
    ql = (pl.location.copy(), pl.rotation_quaternion.copy(), pl.scale.copy())
    def reset():
        pu.location, pu.rotation_quaternion, pu.scale = [x.copy() for x in qu]
        pl.location, pl.rotation_quaternion, pl.scale = [x.copy() for x in ql]
        upd()
    def ev(a, b, c):
        reset(); rotw(upper, Y, c); rotw(upper, X, a); rotw(lower, X, b)
        t = wpos(lower, "tail"); return Vector((t.x - target_head.x, t.y - target_head.y, t.z - target_head.z))
    a = b = c = 0.0
    for _ in range(12):
        e = ev(a, b, c)
        if e.length < 1e-5: break
        h = 0.4
        ea = ev(a + h, b, c); eb = ev(a, b + h, c); ec = ev(a, b, c + h)
        J = Matrix(((( ea.x - e.x) / h, (eb.x - e.x) / h, (ec.x - e.x) / h),
                    (( ea.y - e.y) / h, (eb.y - e.y) / h, (ec.y - e.y) / h),
                    (( ea.z - e.z) / h, (eb.z - e.z) / h, (ec.z - e.z) / h)))
        d = J.inverted() @ e
        a -= d.x; b -= d.y; c -= d.z
    e = ev(a, b, c)
    pf.matrix = M_end; upd()
    return a, b, c, e.length

def run_solve(f, P0, M0, T0):
    """pose del frame f (devuelve capture())."""
    apply(P0)
    zR, zL = HIP_R[f] / 100.0, HIP_L[f] / 100.0
    theta = math.degrees((zR - zL) / (2 * HIP_HALF_W))     # + gira sobre Y: baja el lado +X (izquierdo)... se comprueba abajo
    rotw("Hips", Y, theta)
    movw("Hips", (0.0, 0.0, (zR + zL) / 2.0))
    rotw("Spine", Y, -theta * ROLL_COMP)                   # el torso compensa parte del balanceo
    rotw("Spine", X, SPINE_PITCH[f]); rotw("Chest", X, CHEST_PITCH[f])
    out = {}
    out["legL"] = solve_chain("LeftUpperLeg", "LeftLowerLeg", "LeftFoot", T0["LeftFoot"], M0["LeftFoot"])
    out["legR"] = solve_chain("RightUpperLeg", "RightLowerLeg", "RightFoot", T0["RightFoot"], M0["RightFoot"])
    out["armR"] = solve_chain("RightUpperArm", "RightLowerArm", "RightHand", T0["RightHand"], M0["RightHand"])
    # el resto de canales de pie/mano: ubicacion de P0 (solo rotacion varia)
    for n in ("LeftFoot", "RightFoot", "RightHand"):
        o = arm().pose.bones[n]; o.location = P0[n][0].copy()
    upd()
    out["pose"] = capture()
    return out

INIT_ACTION = None
def load_ref():
    bpy.ops.wm.open_mainfile(filepath=BLEND)
    ad = arm().animation_data
    global INIT_ACTION
    INIT_ACTION = ad.action if ad else None
    snap("idle_limp", 0)
    P0 = capture()
    M0 = {pb.name: pb.matrix.copy() for pb in arm().pose.bones}
    T0 = {"LeftFoot": wpos("LeftLowerLeg", "tail"), "RightFoot": wpos("RightLowerLeg", "tail"), "RightHand": wpos("RightLowerArm", "tail")}
    return P0, M0, T0

def frames_states(P0, M0, T0):
    hide_meshes(True)
    res = {}
    for f in range(0, N):
        res[f] = run_solve(f, P0, M0, T0)
    hide_meshes(False)
    states = {f: {k: ((v[0].copy(), v[1].copy(), v[2].copy()) if k in VARY else (P0[k][0].copy(), P0[k][1].copy(), P0[k][2].copy()))
                  for k, v in res[f]["pose"].items()} for f in res}     # huesos fuera de VARY: exactamente idle f0
    states[N] = {k: (v[0].copy(), v[1].copy(), v[2].copy()) for k, v in P0.items()}    # f6 = f0 exacto
    return states, res

def write_action(states):
    old = bpy.data.actions.get("settle")
    if old: bpy.data.actions.remove(old)
    a = bpy.data.actions.new("settle"); a.use_fake_user = True
    o = arm(); o.animation_data_create(); o.animation_data.action = a
    try: o.animation_data.action_slot = a.slots[0]
    except Exception: pass
    prevq = {}
    for f in sorted(states):
        for n, (l, q, s) in states[f].items():
            pb = o.pose.bones[n]; q = q.copy()
            if n in prevq and q.dot(prevq[n]) < 0: q.negate()
            prevq[n] = q
            pb.location = l; pb.rotation_quaternion = q; pb.scale = s
            pb.keyframe_insert("location", frame=f)
            pb.keyframe_insert("rotation_quaternion", frame=f)
            pb.keyframe_insert("scale", frame=f)
    a.use_frame_range = True; a.frame_start = 0; a.frame_end = N
    return a

# ------------------------------------------------------------------ medidas sobre la accion guardada en el blend
def measure():
    print("T593 --- medidas (accion settle, escena %s fps)" % bpy.context.scene.render.fps)
    a = bpy.data.actions["settle"]
    print("T593 rango", a.frame_start, a.frame_end, "duracion s", (a.frame_end - a.frame_start) / bpy.context.scene.render.fps)
    o = arm()
    snap("idle_limp", 0)
    ref = {n: wpos(n) for n in ("Hips", "Chest", "LeftFoot", "RightFoot", "RightHand", "stick", "Head")}
    refq = {pb.name: (pb.location.copy(), pb.rotation_quaternion.copy(), pb.scale.copy()) for pb in o.pose.bones}
    refmin = {m.name: minz(m.name) for m in meshes()}
    stick_tip0 = Vector(wpos("stick", "tail")); stick_head0 = Vector(wpos("stick", "head"))
    set_action("settle")
    print("T593 obj armature loc/rot/scale:", tuple(o.location), tuple(o.rotation_euler), tuple(o.scale), "(sin pista de objeto)")
    varied = {}
    rows = []
    for f in range(0, N + 1):
        bpy.context.scene.frame_set(f); upd()
        row = {"f": f}
        row["chest_dz_cm"] = round((wpos("Chest").z - ref["Chest"].z) * 100, 3)
        row["hips_dz_cm"] = round((wpos("Hips").z - ref["Hips"].z) * 100, 3)
        row["hips_dxy_mm"] = round((Vector((wpos("Hips").x, wpos("Hips").y)) - Vector((ref["Hips"].x, ref["Hips"].y))).length * 1000, 3)
        row["footL_mm"] = round((wpos("LeftFoot") - ref["LeftFoot"]).length * 1000, 3)
        row["footR_mm"] = round((wpos("RightFoot") - ref["RightFoot"]).length * 1000, 3)
        row["hand_mm"] = round((wpos("RightHand") - ref["RightHand"]).length * 1000, 3)
        row["stick_tip_mm"] = round((Vector(wpos("stick", "tail")) - stick_tip0).length * 1000, 3)
        row["stick_head_mm"] = round((Vector(wpos("stick", "head")) - stick_head0).length * 1000, 3)
        row["head_dz_cm"] = round((wpos("Head").z - ref["Head"].z) * 100, 3)
        row["minz_game_mm"] = round((minz("Tento_game") - refmin["Tento_game"]) * 1000, 3)
        row["minz_claws_mm"] = round((minz("Tento_claws_foot") - refmin["Tento_claws_foot"]) * 1000, 3)
        row["minz_stick_mm"] = round((minz("Tento_stick") - refmin["Tento_stick"]) * 1000, 3)
        rows.append(row)
        for pb in o.pose.bones:
            l0, q0, s0 = refq[pb.name]
            ang = math.degrees(2 * math.acos(min(1.0, abs((q0.inverted() @ pb.rotation_quaternion).w))))
            dl = (pb.location - l0).length
            if ang > 1e-3 or dl > 1e-6:
                v = varied.setdefault(pb.name, [0.0, 0.0]); v[0] = max(v[0], ang); v[1] = max(v[1], dl)
    json.dump(rows, open(TMP + "/rows.json", "w"))
    for r in rows: print("T593 ROW", json.dumps(r))
    print("T593 huesos que varian (max grados, max loc m):", json.dumps({k: [round(v[0], 3), round(v[1], 5)] for k, v in varied.items()}))
    allb = [pb.name for pb in o.pose.bones]
    print("T593 huesos constantes:", len([b for b in allb if b not in varied]), "de", len(allb))
    chest = [r["chest_dz_cm"] for r in rows]
    print("T593 CHEST min %.3f cm  max(rebote) %.3f cm  f6-f0 %.5f" % (min(chest), max(chest), chest[-1] - chest[0]))
    # f6 == f0
    bpy.context.scene.frame_set(6); upd()
    d6 = max(((pb.rotation_quaternion - refq[pb.name][1]).magnitude + (pb.location - refq[pb.name][0]).length) for pb in o.pose.bones)
    print("T593 f6 vs f0 desviacion maxima de canal:", d6)
    return rows

def sheet():
    """renderiza paneles lateral (ortografica) y 3/4 de los frames 0,2,4,5 con luz lateral oscura."""
    render_setup(560)
    sun = bpy.data.objects["A3sun"]; sun.data.energy = 3.0
    sun.rotation_euler = (math.radians(60), 0, math.radians(100))
    w = bpy.context.scene.world; bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND"); bg.inputs[1].default_value = 0.25
    g = bpy.data.objects["A3ground"]; g.material_slots[0].material.node_tree.nodes["Principled BSDF"].inputs[0].default_value = (0.05, 0.045, 0.04, 1)
    set_action("settle")
    # camara ortografica lateral derecha (+X) y 3/4 frontal (-Y, +X)
    for f in (0, 2, 4, 5):
        bpy.context.scene.frame_set(f); upd()
        shot(f"{TMP}/side_f{f}.png", (4.0, 0.0, 0.6), (0.0, 0.0, 0.6), res=560, ortho=1.2)   # 466,7 px/m, centro z=0,6 en y=280
        shot(f"{TMP}/front_f{f}.png", (2.6, -3.0, 0.95), (0.0, 0.0, 0.7), lens=50, res=560)
    print("T593 sheet frames listos en", TMP)

if MODE == "export":
    bpy.ops.wm.open_mainfile(filepath=BLEND)
    exec(open("./tools/lib/blender/export_rig_glb.py", encoding="utf-8").read())
    clips = {"cine_lying": ("cine_lying", 0, 60), "defeat": ("defeat", 0, 15), "defeat_loop": ("defeat_loop", 0, 60),
             "flag": ("flag", 0, 12), "flag_throw": ("flag_throw", 0, 15), "flag_v5": ("flag_v5", 0, 12),
             "idle_limp": ("idle_limp", 0, 108), "probe": ("probe", 0, 12), "unflag": ("unflag", 0, 15),
             "victory": ("victory", 0, 36), "victory_loop": ("victory_loop", 0, 60), "walk_limp": ("walk_limp", 0, 20),
             "walk_limp_slow": ("walk_limp_slow", 0, 30), "settle": ("settle", 0, N)}
    out = ARGS[ARGS.index("--out") + 1] if "--out" in ARGS else GLB
    r = export_rig(out, clips, only_types=("ARMATURE", "MESH"))
    print("T593 EXPORT", json.dumps(r))
    sys.exit(0)

P0, M0, T0 = load_ref()
if MODE == "build":
    states, res = frames_states(P0, M0, T0)
    for f in res: print("T593 solve f%d" % f, {k: [round(x, 3) for x in v] for k, v in res[f].items() if k != "pose"})
    write_action(states)
    arm().animation_data.action = INIT_ACTION      # deja el .blend como estaba (accion activa original)
    if INIT_ACTION: bpy.context.scene.frame_set(0)
    bpy.ops.wm.save_mainfile()
    print("T593 saved base blend")
elif MODE == "measure":
    measure()
elif MODE == "sheet":
    sheet()
