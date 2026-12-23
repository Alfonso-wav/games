# tento_v2_A11_02_clips.py - clips `probe`, `flag`, `blink` de Tento v2 (T-021.A11b). Blender 5.3. Yumiko Abad (animador).
#   exec(open(r"./art/source/3d/characters/_scripts/tento_v2_A11_02_clips.py", encoding="utf-8").read())
#   show("probe", 3)        # carga la pose del frame 3 de `probe` (sin accion), para mirarla
#   build_probe(); build_flag(); build_blink()   # crean las acciones (cada una se guarda aparte con save())
#   strips()                # tiras PREV/T-021.A11_*.png
# Se hornea un fotograma clave por frame (IK de brazos resuelto en cada frame y pasado a FK), Bezier en todo. Las claves
# de diseno (KEYS) interpolan los parametros del estado con easing propio (incl. `back` = remate de impacto).
# Convenciones de A3/A4 (ver 01): delante = -Y, izquierda = +X. Inclinar hacia delante = +x en Spine/Chest. Giro a la derecha = -z.
import bpy, math
import numpy as np
from mathutils import Vector, Matrix

exec(open(r"./art/source/3d/characters/_scripts/tento_v2_A11_01_gestures.py", encoding="utf-8").read())

SHO_R = Vector((-0.26, 0.0, 0.72))      # hombro derecho en reposo (ejes del armature)
SHO_L = Vector((0.26, 0.0, 0.72))
_ia = math.radians(IDLE_LEAN_OUT)
_iu = Vector((-math.sin(_ia), 0.0, math.cos(_ia)))
_iG = stick_grip_point(IDLE_TIP, _iu)
IDLE_ST = dict(T=tuple(IDLE_TIP), d=tuple(_iG - SHO_R), yaw=100.0, pole=(-0.6, 1.0, 0.0))


def ease(name, t):
    t = max(0.0, min(1.0, t))
    if name == "out":
        return 1 - (1 - t) ** 2.2
    if name == "in":
        return t ** 2.0
    if name == "back":                       # remate: pasa un 9 % y vuelve (easeOutBack suave)
        c1 = 1.1; c3 = c1 + 1
        return 1 + c3 * (t - 1) ** 3 + c1 * (t - 1) ** 2
    if name == "hold":
        return 0.0
    return t * t * (3 - 2 * t)               # smooth


def lerp_any(a, b, t):
    if a is None or b is None:
        return b if t >= 0.5 and b is not None else a
    if isinstance(a, dict):
        return {k: lerp_any(a[k], b[k], t) if k in b else a[k] for k in a}
    if isinstance(a, (tuple, list)):
        return tuple(lerp_any(x, y, t) for x, y in zip(a, b))
    if isinstance(a, bool):
        return b if t >= 0.5 else a
    return a + (b - a) * t


def state_at(keys, f):
    """keys = [(frame, estado, easing_hacia_esta_clave)]. Estado en el instante f (puede ser fraccionario)."""
    if f <= keys[0][0]:
        return keys[0][1]
    for (f0, s0, _), (f1, s1, e) in zip(keys, keys[1:]):
        if f <= f1:
            return lerp_any(s0, s1, ease(e, (f - f0) / float(f1 - f0)))
    return keys[-1][1]


DELAY = {"head": 1, "neck": 1, "snout": 2, "quiver": 1, "flags": 2}


def frame_state(keys, f):
    st = dict(state_at(keys, f))
    for k, dl in DELAY.items():
        st[k] = state_at(keys, f - dl)[k]
    return st


def K(**kw):
    """Clave de diseno: parte de idle (parametros del brazo derecho incluidos) y sobreescribe."""
    base = dict(IDLE_ST)
    base.update(Lw=0.0, Lik=dict(w=(0.07, -0.03, -0.22), n=(0.2, 0, 1.0), yaw=100.0, pole=(0.6, 1.0, 0.0)))
    base.update(kw)
    return S(**base)


# --- IK del brazo izquierdo (opcional): st["Lik"] = dict(w=muñeca relativa al hombro izq, n=normal de la pala, yaw, pole) -------
_M = Matrix.Diagonal((-1, 1, 1))


def left_ik(arm, lik):
    SL = arm.pose.bones["LeftUpperArm"].head.copy()
    W = SL + Vector(lik["w"])
    n = Vector(lik["n"]); n = Vector((-n.x, n.y, n.z))
    Rh = _M @ hand_rotation(n, lik.get("yaw", 100.0)) @ _M
    return arm_absolute(arm, "Left", SL, W, Rh, lik.get("pole", (0.6, 1.0, 0.0)))


_pose_state_01 = pose_state


def pose_state(st, keyframe=None):          # sustituye al de 01: anade IK del brazo izquierdo
    if st["idle"]:
        return _pose_state_01(st, keyframe)
    arm = arm_obj()
    deltas = deltas_of(st)
    for sd, sg in SIDES:
        if sd == "Right":
            a = arm_down(sg, swing=4, elbow=8, out=-4)
            deltas["RightUpperArm"], deltas["RightLowerArm"] = a["upper"], a["lower"]
    offsets = {"Hips": tuple(st["off"])}
    pose_deltas(arm, deltas, offsets, None, None)
    absolute, info = {}, {}
    for side, (ankle, fdeg) in (st["legs"] or ankles()).items():
        Hh = arm.pose.bones[side + "UpperLeg"].head.copy()
        ab, Kk, A = leg_absolute(arm, side, Hh, Vector(ankle), fdeg)
        absolute.update(ab)
    Sh = arm.pose.bones["RightUpperArm"].head.copy()
    T = Vector(st["T"])
    dd = Vector(st["d"])
    for _ in range(40):                       # si la muneca no llega (brazo de 0,255 m), el agarre se acerca al hombro
        G = Sh + dd
        v = T - G; g = v.length; u = -v / g
        Rh = hand_rotation(u, st["yaw"])
        W = G + Rh @ Vector((GRIP_OFF, 0, 0))
        if (W - Sh).length <= st.get("cap", 0.248):
            break
        dd = dd * 0.98
    ab, E_, A_ = arm_absolute(arm, "Right", Sh, W, Rh, st["pole"])
    absolute.update(ab)
    AL = None
    lw = st.get("Lw", 0.0)
    if lw > 0.001:                              # brazo izquierdo: mezcla FK (colgando) -> IK segun Lw (rotaciones por slerp)
        fk = {bn: arm.pose.bones[bn].matrix.to_3x3().to_quaternion() for bn in ("LeftUpperArm", "LeftLowerArm", "LeftHand")}
        abL, EL, AL = left_ik(arm, st["Lik"])
        for bn, q0 in fk.items():
            absolute[bn] = q0.slerp(Matrix(abL[bn]).to_quaternion(), min(1.0, lw)).to_matrix()
    offsets["stick"] = tuple(u * (STICK_G0 - g))
    pose_deltas(arm, deltas, offsets, keyframe, None, absolute)
    bpy.context.view_layer.update()
    return dict(G=G, W=W, Sh=Sh, g=g, u=u, WL=AL)


def deltas_ext(st):
    return deltas_of(st)


# --- claves de diseno ------------------------------------------------------------------------------------------------
# probe: f0 idle | f1-2 anticipacion (cuerpo baja 2-3 cm, la vara sube) | f3 TOC | f4-9 escucha | f9-12 vuelta a idle
def probe_keys():
    LI = dict(w=(-0.10, -0.17, -0.12), n=(0.2, -0.4, 1.0), yaw=100.0, pole=(0.6, 1.0, 0.2))
    ks = []
    ks.append((0, K(), "smooth"))
    ks.append((2, K(off=(0, 0, -0.03), spine=(5, 0, 0), chest=(3, 0, 0), head=(-4, 0, 0),
                    d=(-0.12, -0.14, -0.10), T=(-0.30, -0.80, 0.38), yaw=100, Lik=LI, Lw=1.0), "smooth"))
    ks.append((3, K(off=(0, 0, -0.045), spine=(10, 0, -3), chest=(6, 0, -2), head=(6, 0, 0), snout=4,
                    d=(-0.10, -0.21, -0.20), T=(-0.34, -1.40, -0.03), yaw=100, Lik=LI, Lw=1.0), "back"))
    ks.append((5, K(off=(0, 0, -0.035), spine=(8, 0, -3), chest=(5, 0, -2), head=(16, 0, -6), snout=12,
                    d=(-0.10, -0.21, -0.20), T=(-0.34, -1.38, -0.03), yaw=100, Lik=LI, Lw=1.0), "out"))
    ks.append((8, K(off=(0, 0, -0.03), spine=(7, 0, -3), chest=(4, 0, -2), head=(18, 0, -8), snout=16,
                    d=(-0.10, -0.21, -0.20), T=(-0.34, -1.38, -0.03), yaw=100, Lik=LI, Lw=1.0), "smooth"))
    ks.append((10, K(off=(0, 0, -0.012), spine=(3, 0, -1), chest=(2, 0, 0), head=(5, 0, -2), snout=4,
                     d=(-0.12, -0.16, -0.14), T=(-0.33, -0.55, 0.10), Lik=dict(w=(0.0, -0.08, -0.15), n=(0.2, -0.4, 1.0), yaw=100.0, pole=(0.6, 1.0, 0.1)), Lw=0.6), "smooth"))
    ks.append((12, K(), "out"))
    return ks


PAT_W = (-0.095, 0.15, -0.02)    # muneca izquierda relativa al hombro en el contacto (A11c: afinada por medida, hueco <= 1,5 cm)
PAT_N = (0.0, 1.0, 0.3)           # normal de la pala en el contacto

# flag: f0 idle | f1-3 giro de muñeca, la vara sube y baja de punta | f4 PLANT (vertical corto, mas empinado y rapido que probe)
#       | f5-12 la vara se retira y la pala izquierda da una palmadita al carcaj (pat f8) y vuelve
def flag_keys():
    LP = dict(w=PAT_W, n=PAT_N, yaw=100.0, pole=(0.6, 0.3, 0.8))     # pala izquierda hacia el carcaj (contacto en f8, se mantiene en f9)
    LH = dict(w=(-0.01, 0.14, -0.08), n=PAT_N, yaw=100.0, pole=(0.6, 0.3, 0.8))
    ks = []
    ks.append((0, K(), "smooth"))
    ks.append((1, K(off=(0, 0, -0.012), spine=(2, 0, 0), d=(-0.12, -0.14, -0.04), T=(-0.34, -0.40, 0.20), yaw=125), "smooth"))
    ks.append((2, K(off=(0, 0, -0.02), spine=(6, 0, -1), chest=(3, 0, 0), head=(-4, 0, 0),
                    d=(-0.12, -0.12, 0.08), T=(-0.33, -0.80, 0.46), yaw=130), "smooth"))
    ks.append((3, K(off=(0, 0, -0.03), spine=(9, 0, -2), chest=(5, 0, -1), head=(4, 0, 0),
                    d=(-0.11, -0.12, 0.10), T=(-0.32, -1.04, 0.16), yaw=130), "in"))
    ks.append((4, K(off=(0, 0, -0.06), spine=(14, 0, -3), chest=(8, 0, -2), head=(10, 0, -3), snout=5,
                    d=(-0.10, -0.12, 0.06), T=(-0.32, -1.04, -0.05), yaw=125), "back"))
    ks.append((6, K(off=(0, 0, -0.04), spine=(11, 0, -2), chest=(6, 0, -2), head=(12, 0, -4), snout=6,
                    d=(-0.10, -0.12, 0.06), T=(-0.32, -1.04, -0.04), yaw=125, Lik=LH, Lw=0.5), "out"))
    ks.append((8, K(off=(0, 0, -0.02), spine=(3, 0, 8), chest=(1, 0, 20), head=(4, 0, 12), snout=2,
                    d=(-0.12, -0.14, -0.04), T=(-0.34, -0.55, 0.06), yaw=110, Lik=LP, Lw=1.0), "smooth"))
    ks.append((9, K(off=(0, 0, -0.025), spine=(3, 0, 7), chest=(1, 0, 17), head=(5, 0, 10), snout=2,
                    d=(-0.12, -0.14, -0.04), T=(-0.34, -0.45, 0.05), yaw=105, Lik=LP, Lw=1.0), "out"))      # contacto se mantiene f8-9
    ks.append((10, K(off=(0, 0, -0.015), spine=(2, 0, 4), chest=(1, 0, 9), head=(3, 0, 6), snout=1,
                     d=(-0.12, -0.14, -0.04), T=(-0.34, -0.50, 0.06), yaw=100, Lik=LH, Lw=1.0), "smooth"))   # la pala se despega
    ks.append((11, K(off=(0, 0, -0.008), spine=(1, 0, 2), chest=(0, 0, 4), head=(2, 0, 3), snout=0,
                     d=(-0.12, -0.15, -0.08), T=(-0.34, -0.55, 0.06), yaw=100,
                     Lik=dict(w=(0.03, 0.10, -0.14), n=PAT_N, yaw=100.0, pole=(0.6, 0.3, 0.8)), Lw=0.8), "smooth"))
    ks.append((12, K(), "smooth"))
    return ks


def flag_extra(st, f):
    """Sacudida del carcaj tras la palmadita (contacto en f8; respuesta con 1 f de retraso) y banderitas que cimbrean con otro retraso."""
    PLANT = {5: 4.0, 6: -2.0, 7: 0.8}               # A11c C3: giro local del carcaj, pico 1 f despues del plant (f4)
    q = PLANT.get(f, 0.0)
    if f >= 9:                                       # A11c C1: bote de 4 grados 1 f despues del contacto (f8)
        k = f - 9
        q = 4.0 * math.cos(k * 0.9) * (0.7 ** k) * (0.0 if f >= 12 else 1.0)     # f12 = reposo (el clip vuelve a idle)
    st["quiver"] = (q, 0.0)
    if f >= 5:
        st["flags"] = tuple((q * m, 0.0) for m in (0.8, -0.65, 0.5))
    return st


def build_flag():
    return _build("flag", flag_keys(), flag_extra, marks=(("plant", 4),))


def save():
    bpy.ops.wm.save_mainfile()
    return bpy.data.filepath


def probe_extra(st, f):
    """Bigotes que vibran en la escucha (f4-9): +-, un cambio de signo por frame, con envolvente."""
    amp = 0.0
    if 4 <= f <= 9:
        amp = 7.0 * (1.0 if f <= 7 else (10 - f) / 3.0)
    st["whisker"] = amp * (1 if f % 2 == 0 else -1)
    return st


def _build(name, keys, extra=None, n=12, marks=()):
    arm = arm_obj()
    if arm.animation_data is None:
        arm.animation_data_create()
    old = bpy.data.actions.get(name)
    if old:
        old.use_fake_user = False
        arm.animation_data.action = None
        bpy.data.actions.remove(old)
    act = bpy.data.actions.new(name); act.use_fake_user = True
    arm.animation_data.action = act
    clear_pose(arm)
    info = {}
    for f in range(n + 1):
        st = frame_state(keys, f)
        if extra:
            st = extra(st, f)
        info[f] = pose_state(st, keyframe=f)
    act.use_frame_range = True; act.frame_start = 0; act.frame_end = n
    for fc in fcurves_of(act):
        for kp in fc.keyframe_points:
            kp.interpolation = "BEZIER"
    for nm, fr in marks:
        m = act.pose_markers.new(nm); m.frame = fr
    return info


def build_probe():
    return _build("probe", probe_keys(), probe_extra, marks=(("impact", 3),))


VIEWS["side"] = ((4.2, -0.55, 0.85), (0, -0.55, 0.6), 38)            # perfil izquierdo; encuadra la vara hasta 1,5 m delante
VIEWS["front34"] = ((-2.6, -3.0, 1.2), (0, -0.5, 0.6), 40)           # 3/4 delantero derecho
VIEWS["backL"] = ((2.0, 1.3, 1.0), (0.1, 0.1, 0.6), 60)                    # 3/4 trasero izquierdo cerca (palmadita al carcaj)
VIEWS["patL"] = ((1.3, 0.3, 0.72), (0.12, 0.27, 0.66), 50)               # A11c C1: perfil izquierdo cerca del carcaj (contacto f8-9)
VIEWS["eyeF"] =((0, -1.1, 1.12), (0, -0.14, 1.12), 85)
VIEWS["eye34"] = ((0.7, -0.9, 1.15), (0.05, -0.14, 1.12), 85)
VIEWS["eyeG"] = ((0, 10 * math.cos(math.radians(45)), 10 * math.sin(math.radians(45))), (0, -0.1, 1.0), 400)   # a cam de juego, cerca


def tile2(act, f, view, size, mark=None):
    """Viñeta de la accion `act` en el frame f. Rotulo con el numero de frame; rojo = marca de juego (impact/plant)."""
    arm = arm_obj(); arm.animation_data.action = bpy.data.actions[act]
    bpy.context.scene.frame_set(f)
    pth = TMP + "/t2_%s_%s_%d.png" % (act, view, f)
    _shoot(view, pth, size)
    im = load_img(pth)
    if mark:
        im[:5, :, :3] = (0.85, 0.1, 0.1); im[-5:, :, :3] = (0.85, 0.1, 0.1); im[:, :5, :3] = (0.85, 0.1, 0.1); im[:, -5:, :3] = (0.85, 0.1, 0.1)
        draw_text(im, "f%d" % f, 8, 8, scale=3, bg=(0.75, 0.1, 0.1))
    else:
        draw_text(im, "f%d" % f, 8, 8, scale=3)
    return im


def strip(act, views, frames, size, mark_frames=(), name=None):
    _setup()
    rows = [np.concatenate([tile2(act, f, v, size, mark=(f in mark_frames)) for f in frames], axis=1) for v in views]
    dst = PREV + "/" + (name or "T-021.A11_%s.png" % act)
    save_img(np.concatenate(rows, axis=0), dst)
    arm_obj().animation_data.action = None; clear_pose()
    return dst


# A11c C2: camara de juego DE FRENTE (yaw 180) y 3/4 delantero (yaw 135). Pitch 45, 6 m, FOV vertical 60 grados a 1080p = 156 px/m:
# se renderiza una ventana de REAL_PX px a esa escala (lens = 935 px de focal * 36 mm / REAL_PX) y se amplia UP veces sin filtrar.
REAL_PX, UP = 100, 3
GAME_LENS = 935.3 * 36.0 / REAL_PX


def _gcam(yaw_deg, dist=6.0, pitch_deg=45.0, tgt=(0.0, -0.14, 1.1)):
    h = dist * math.cos(math.radians(pitch_deg)); z = dist * math.sin(math.radians(pitch_deg)) + tgt[2]
    y = math.radians(yaw_deg)
    return ((h * math.sin(y) + tgt[0], h * math.cos(y) + tgt[1], z), tgt, GAME_LENS)


VIEWS["gameF"] = _gcam(180)       # a camara de juego, de frente
VIEWS["gameF34"] = _gcam(135)     # a camara de juego, 3/4 delantero izquierdo


def tile_game(act, f, view, mark=False):
    arm = arm_obj(); arm.animation_data.action = bpy.data.actions[act]
    bpy.context.scene.frame_set(f)
    pth = TMP + "/tg_%s_%s_%d.png" % (act, view, f)
    _shoot(view, pth, REAL_PX)
    im = load_img(pth)
    im = np.kron(im, np.ones((UP, UP, 1), dtype=im.dtype))
    draw_text(im, "f%d" % f, 8, 8, scale=3)
    return im


def strip_mixed(act, views, frames, size, game_views=(), name=None):
    _setup()
    rows = [np.concatenate([tile2(act, f, v, size) for f in frames], axis=1) for v in views]
    rows += [np.concatenate([tile_game(act, f, v) for f in frames], axis=1) for v in game_views]
    dst = PREV + "/" + (name or "T-021.A11_%s.png" % act)
    save_img(np.concatenate(rows, axis=0), dst)
    arm_obj().animation_data.action = None; clear_pose()
    return dst


def strips():
    """Regenera las tiras de A11c: flag (13 f, 3 vistas de 200 px) y blink (6 f, vistas de cerca 300 px + 2 filas a camara de juego)."""
    out = [strip("flag", ["game", "side", "backL", "patL"], range(13), 200, mark_frames=(4,))]
    out.append(strip_mixed("blink", ["eyeF", "eye34"], range(6), REAL_PX * UP, game_views=("gameF", "gameF34"), name="T-021.A11_blink.png"))
    return out


def show(clip, f):
    keys = {"probe": probe_keys, "flag": globals().get("flag_keys")}[clip]()
    arm = arm_obj()
    arm.animation_data.action = None
    clear_pose(arm)
    st = frame_state(keys, f)
    ex = {"probe": probe_extra, "flag": globals().get("flag_extra")}[clip]
    if ex:
        st = ex(st, f)
    return pose_state(st)


def check(clip, frames=range(13)):
    """Alcance del brazo derecho: distancia muneca-hombro (max 0,255) y separacion mano-vara."""
    out = {}
    for f in frames:
        i = show(clip, f)
        arm = arm_obj()
        rh = arm.pose.bones["RightHand"]
        hc = (rh.head + rh.tail) / 2
        tip, cap = stick_tip_cap()
        ax = (cap - tip).normalized()
        sep = ((hc - tip) - ((hc - tip).dot(ax)) * ax).length
        out[f] = (round((i["W"] - i["Sh"]).length, 3), round(sep, 3), tuple(round(x, 2) for x in tip), tuple(round(x, 2) for x in cap))
    return out


# --- A11c: medidas por script (hueco y penetracion garras-carcaj, giro local del carcaj) -------------------------------------
from mathutils.bvhtree import BVHTree


def _wmesh(n):
    o = bpy.data.objects[n].evaluated_get(bpy.context.evaluated_depsgraph_get())
    me = o.to_mesh()
    return [o.matrix_world @ v.co for v in me.vertices], [tuple(p.vertices) for p in me.polygons], o


def gap(clawname="tento_claws.L", qname="tento_quiver"):
    """(hueco minimo en cm, vertices de la garra dentro del carcaj) con la pose actual."""
    cv, _, co = _wmesh(clawname); qv, qp, qo = _wmesh(qname)
    bt = BVHTree.FromPolygons(qv, qp)
    dmin, inside = 1e9, 0
    dirs = (Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1)), Vector((-1, 0, 0)), Vector((0, -1, 0)), Vector((0, 0, -1)))
    for v in cv:
        loc, nrm, idx, d = bt.find_nearest(v)
        dmin = min(dmin, d)
        # dentro = el rayo corta el carcaj en un numero impar de caras en la mayoria de las 6 direcciones
        odd = 0
        for dr in dirs:
            p = v.copy(); n = 0
            for _ in range(8):
                hit, _n, _i, _d = bt.ray_cast(p, dr)
                if hit is None:
                    break
                n += 1; p = hit + dr * 1e-5
            odd += n % 2
        if odd >= 4:
            inside += 1
    co.to_mesh_clear(); qo.to_mesh_clear()
    return round(dmin * 100, 2), inside


def eye_hidden(act="blink", frames=range(6)):
    """Por frame y ojo: (vertices del blanco/pupila tapados por el cuerpo mirando desde delante -Y, vertices totales). 0 tapados = una pieza."""
    arm = arm_obj(); arm.animation_data.action = bpy.data.actions[act]
    out = {}
    for f in frames:
        bpy.context.scene.frame_set(f)
        bv, bp, bo = _wmesh("tento_body")
        bt = BVHTree.FromPolygons(bv, bp)
        r = []
        for n in ("tento_eye.L", "tento_eye.R"):
            ev, _, eo = _wmesh(n)
            hid = 0
            for v in ev:
                hit = bt.ray_cast(v + Vector((0, -0.0005, 0)), Vector((0, -1, 0)))
                hid += hit[0] is not None
            r.append((hid, len(ev))); eo.to_mesh_clear()
        bo.to_mesh_clear()
        out[f] = r
    arm.animation_data.action = None; clear_pose(arm)
    return out


def quiver_local(act, frames=range(13)):
    """Giro local de `quiver` respecto a Chest (grados, rotacion total relativa a reposo) por frame, con la accion `act`."""
    arm = arm_obj(); arm.animation_data.action = bpy.data.actions[act]
    out = {}
    for f in frames:
        bpy.context.scene.frame_set(f)
        q = arm.pose.bones["quiver"]
        out[f] = round(math.degrees(q.matrix_basis.to_quaternion().angle), 2)
    return out


# --- blink: aplastamiento del ojo (A9r de Carla), sin parpado nuevo ----------------------------------------------------
# Los vertices de tento_eye.L/R pesan 100 % a lid.L/R (antes Head; en reposo se mueven igual porque lid.* cuelga de Head).
# El hueso lid.X escala el ojo en vertical (Z del armature) con pivote en el arco inferior (z = EYE_PIVOT_Z): blanco y pupila a un
# % de su altura; la tira del parpado (misma malla de hueso) baja con el. Ningun vertice sale de la orbita (solo se achata).
EYE_PIVOT_Z = 1.095
BLINK_S = {0: 1.0, 1: 0.45, 2: 0.03, 3: 0.40, 4: 0.80, 5: 1.0}
# A11c C2: f1 y f3 adelantan el ojo 5 mm (-Y) para que el blanco aplastado quede por delante del pelaje (antes 0 y +3 mm: se rompia en
# trozos); f2 hunde 9 mm (antes 6) para que el hilo del ojo cerrado quede bajo el pelaje.
BLINK_DY = {0: 0.0, 1: -0.005, 2: 0.009, 3: -0.005, 4: 0.0, 5: 0.0}      # desplazamiento Y del ojo (+Y = hacia dentro de la cabeza)
# escala vertical por frame: cierra en 2 f, abre en 3 f


def lid_basis(bone, s, dy=0.0):
    rest = bone.matrix_local
    P = Vector((rest.translation.x, rest.translation.y, EYE_PIVOT_Z))
    D = Matrix.Translation((0, dy, 0)) @ Matrix.Translation(P) @ Matrix.Diagonal((1, 1, s, 1)) @ Matrix.Translation(-P)
    return rest.inverted() @ D @ rest


def build_blink():
    arm = arm_obj()
    if arm.animation_data is None:
        arm.animation_data_create()
    old = bpy.data.actions.get("blink")
    if old:
        old.use_fake_user = False; arm.animation_data.action = None; bpy.data.actions.remove(old)
    act = bpy.data.actions.new("blink"); act.use_fake_user = True
    arm.animation_data.action = act
    clear_pose(arm)
    for f, s in BLINK_S.items():
        for sd in ("L", "R"):
            b = arm.data.bones["lid." + sd]; pb = arm.pose.bones["lid." + sd]
            loc, rot, sc = lid_basis(b, s, BLINK_DY[f]).decompose()
            pb.rotation_mode = "QUATERNION"
            pb.location = loc; pb.rotation_quaternion = rot; pb.scale = sc
            pb.keyframe_insert("location", frame=f, group=pb.name)
            pb.keyframe_insert("rotation_quaternion", frame=f, group=pb.name)
            pb.keyframe_insert("scale", frame=f, group=pb.name)
    act.use_frame_range = True; act.frame_start = 0; act.frame_end = 5
    for fc in fcurves_of(act):
        for kp in fc.keyframe_points:
            kp.interpolation = "BEZIER"
    arm.animation_data.action = None
    clear_pose(arm)
    return act.name
