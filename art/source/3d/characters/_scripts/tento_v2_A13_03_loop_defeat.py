# tento_v2_A13_03_loop_defeat.py - A13 fase 3: clips `victory_loop` (60 f, bucle) y `defeat` (24 f, no bucle) de Tento v2. Blender 5.3. Yumiko Abad (animador).
#   exec(open(r"./art/source/3d/characters/_scripts/tento_v2_A13_03_loop_defeat.py", encoding="utf-8").read())
#   build_victory_loop(); save()       # UAL1 Idle_Torch_Loop (38 f -> 60 f, TimeScale 0,633) + capa victory_style_add, sobre la pose de victory f36
#   build_defeat(); save()             # propio (Hit_Knockback de UAL2 descartado: cae tumbado, ver informe)
#   strips13_3()                       # tiras T-021.A13_victory_loop.png y T-021.A13_defeat.png
# Datos de UAL (ual_torch_data.json) = cuaternios en ejes del armature (pose_bone.matrix) de pelvis, spine_01, spine_03, neck_01, Head, clavicle/upperarm/lowerarm L
# y la posicion de la pelvis; se extraen importando el .glb (el import se borra). Mismo formato y mismo uso que ual_idle_data.json (A13 fase 2).
import bpy, math, json
from mathutils import Matrix, Quaternion, Vector

exec(open(r"./art/source/3d/characters/_scripts/tento_v2_A13_02_idle.py", encoding="utf-8").read())

TORCH_JSON = r"./art/source/3d/characters/_scripts/ual_torch_data.json"
VL_N, TORCH_N = 60, 38
# regla de anchura (guia 7.2): f0 = victory f36 mide 89,7 cm (victory esta exenta y aprobada). El brazo izq. se cierra VL_CLOSE grados hacia mitad del bucle (0 en f0 y f60)
VL_CLOSE = 12.0
VL_SWAY_NEG = 0.3
_TD = None


def _torch():
    global _TD
    if _TD is None:
        _TD = json.load(open(TORCH_JSON))
    return _TD


def _tq(d, k, t):
    a = int(math.floor(t)); u = t - a
    return Quaternion(d["data"][k][a % TORCH_N]).slerp(Quaternion(d["data"][k][(a + 1) % TORCH_N]), u)


def victory_base():
    """Estado de `victory` f36 (= f0 de victory_loop)."""
    return victory_extra(frame_state(victory_keys(), 36), 36)


def victory_loop_state(i, d=None):
    d = d or _torch()
    i = i % VL_N
    t = i * TORCH_N / float(VL_N)
    B = victory_base()
    Wd = {k: (_tq(d, k, t) @ _tq(d, k, 0.0).inverted()).to_matrix() for k in ("Hips", "Spine", "Chest", "Neck", "Head", "LShoulder", "LUpper", "LLower")}
    inc = lambda c, p: (Wd[c] @ Wd[p].inverted())
    eul = lambda M: tuple(math.degrees(a) for a in M.to_euler("XYZ"))
    add = lambda a, b: tuple(x + y for x, y in zip(a, b))
    ph = 2 * math.pi * i / VL_N
    # capa victory_style_add: balanceo de satisfecho (cadera/columna en Y, periodo 60 f), pecho que se hincha con el aire, cabeza alta
    breath = (1 - math.cos(ph)) / 2
    sm = lambda u: u * u * (3 - 2 * u)
    plateau = sm(min(1.0, i / 10.0)) * sm(min(1.0, (VL_N - i) / 10.0))      # brazo izq. cerrado f10-50, abre al volver al bucle
    sway = math.sin(ph)
    if sway < 0:
        sway *= VL_SWAY_NEG                # hacia el lado de la vara el balanceo se recorta (radio <= 0,55 m); la mano arrastra la vara hacia fuera
    hips = add(eul(Wd["Hips"]), (0.0, 2.2 * sway, 0.0))
    spine = add(add(B["spine"], eul(inc("Spine", "Hips"))), (-0.9 * breath, -1.3 * sway, 0.0))
    chest = add(add(B["chest"], eul(inc("Chest", "Spine"))), (-0.9 * breath, 0.0, 0.0))
    neck = add(B["neck"], eul(inc("Neck", "Chest")))
    head = add(add(B["head"], eul(inc("Head", "Neck"))), (-0.8 * breath, 0.5 * sway, 0.0))
    pa = int(math.floor(t)); pu = t - pa
    pp = Vector(d["pos"][pa % TORCH_N]).lerp(Vector(d["pos"][(pa + 1) % TORCH_N]), pu) - Vector(d["pos"][0])
    off = (pp.x * d["scale"] + 0.010 * sway, pp.y * d["scale"], pp.z * d["scale"] + 0.004 * breath)
    up_x = eul(inc("LUpper", "LShoulder"))[0]
    lo_x = eul(inc("LLower", "LUpper"))[0]
    if abs(lo_x) > 90:
        lo_x = 0.0
    st = dict(B)
    dB = B["d"]; hb = sm(max(0.0, min(1.0, (i - 2) / 8.0))) * sm(max(0.0, min(1.0, (24 - i) / 8.0)))      # el pecho del UAL se adelanta en f6-18: la mano sale otros 4 mm
    st["d"] = (dB[0] - 0.005 * breath - 0.004 * hb, dB[1], dB[2])      # el pecho que se hincha empuja el chaleco: la mano sale 5 mm con el aire (hueco >= 0,5 cm)
    st.update(off=off, hips=hips, spine=spine, chest=chest, neck=neck, head=head,
              L=dict(swing=4 - up_x, elbow=8 - lo_x, out=-4.0 - VL_CLOSE * plateau), Lshoulder=eul(inc("LShoulder", "Chest")))
    # meneo de hocico propio (UAL no tiene hocico): 2 ciclos en 60 f, 0 en f0 y f60; bigotes con su ritmo
    st["snout"] = 3.2 * math.sin(2 * ph)
    st["whisker"] = 2.0 * math.sin(2 * ph)
    # carcaj y banderitas siguen a la cadera con 2 f de retraso (valen 0 en f0 y f60)
    qv = 1.0 * (math.sin(2 * math.pi * (i - 2) / VL_N) + math.sin(4 * math.pi / VL_N))
    qf = 1.0 * (math.sin(2 * math.pi * (i - 3) / VL_N) + math.sin(6 * math.pi / VL_N))
    st["quiver"] = (qv, 0.0)
    st["flags"] = tuple((qf * m, 0.0) for m in FLAG_MUL)
    return st


def _new_action(name, n):
    arm = arm_obj()
    if arm.animation_data is None:
        arm.animation_data_create()
    old = bpy.data.actions.get(name)
    if old:
        old.use_fake_user = False; arm.animation_data.action = None; bpy.data.actions.remove(old)
    act = bpy.data.actions.new(name); act.use_fake_user = True
    arm.animation_data.action = act
    clear_pose(arm)
    return arm, act


def _finish(arm, act, n):
    act.use_frame_range = True; act.frame_start = 0; act.frame_end = n
    for fc in fcurves_of(act):
        for kp in fc.keyframe_points:
            kp.interpolation = "BEZIER"
    arm.animation_data.action = None; clear_pose(arm)


def build_victory_loop():
    arm, act = _new_action("victory_loop", VL_N)
    for f in range(VL_N + 1):
        pose_state(victory_loop_state(f % VL_N), keyframe=f)          # f60 = f0 exacto
    act.use_fake_user = True
    _finish(arm, act, VL_N)
    return act.name


def compare_pose(a1, f1, a2, f2, tol=1e-6):
    """Maxima diferencia de transformacion de hueso entre dos (accion, frame): 0 = pose identica."""
    arm = arm_obj(); out = []
    for a, f in ((a1, f1), (a2, f2)):
        arm.animation_data.action = bpy.data.actions[a]; bpy.context.scene.frame_set(f); bpy.context.view_layer.update()
        out.append({b.name: (tuple(b.location), tuple(b.rotation_quaternion), tuple(b.rotation_euler), tuple(b.scale)) for b in arm.pose.bones})
    arm.animation_data.action = None; clear_pose(arm)
    mx = 0.0
    for n in out[0]:
        for x, y in zip(out[0][n], out[1][n]):
            mx = max(mx, max(abs(p - q) for p, q in zip(x, y)))
    return mx


# --- defeat (24 f, no bucle) --------------------------------------------------------------------------------------------
# Hit_Knockback (UAL2, 25 f) NO sirve: la pelvis sube a 0,86 m en f4 y cae tumbado de espaldas (columna 138 grados respecto a f0 en f8, pelvis a 0,04 m en f10):
# no es "caer de culo". Solo referencia de tiempos (despegue f2-4, aterrizaje f8). Poses propias:
# f0 idle | f1-2 el golpe empuja (columna atras, brazo izq. sube) | f4 en el aire (pies fuera del suelo, cuerpo inclinado atras) | f6 baja
# f8 CAE SENTADO (squash de cadera, escala Y 0,9 en f8, 0,93 en f9, 1 en f10) | f10 rebote de asiento | f12 vuelve | f14 aturdido, cabeza cae | f20-21 estornudo
# El casco no tiene hueso: se tuerce con Head rotacion Z (un hueso nuevo rompe las 30/30 de deformacion).
SIT_Z = -0.163            # cadera sentada (m); el culo toca el suelo
SQUASH = {8: 0.90, 9: 0.93}


def SIT_LEG(dz=0.0, dy=-0.19, sp=0.03, pitch=-18):
    return ankles(dy=(dy, dy), dz=(dz, dz), spread=sp, pitch=(pitch, pitch))


def defeat_keys():
    LA_FLY = dict(w=(0.12, 0.05, 0.18), n=(0.3, 0.0, 1.0), yaw=100.0, pole=(0.6, 1.0, 0.4))
    LA_FLOOR = dict(w=(0.17, -0.07, -0.20), n=(0.2, 0.0, 1.0), yaw=100.0, pole=(0.6, 1.0, 0.2))
    dS = (-0.13, -0.10, -0.10)
    ks = []
    ks.append((0, globals().get("IDLE_F0") or K13(), "smooth"))
    ks.append((2, K13(off=(0, 0.03, 0.0), hips=(-6, 0, 0), spine=(-9, 0, 0), chest=(-6, 0, 0), head=(-8, 0, 0), snout=3,
                      d=(-0.15, -0.09, -0.15), T=(-0.35, -0.05, 0.05), Lik=LA_FLY, Lw=0.6), "out"))
    ks.append((4, K(off=(0, 0.10, 0.045), hips=(-16, 0, 0), spine=(-10, 0, 0), chest=(-7, 0, 0), head=(-10, 0, 0), snout=4, d=(-0.12, -0.08, -0.04), T=(-0.34, 0.0, 0.30),
                    legs=SIT_LEG(dz=0.05, dy=-0.07, sp=0.05, pitch=-8), Lik=LA_FLY, Lw=1.0), "out"))
    ks.append((6, K(off=(0, 0.17, -0.06), hips=(-26, 0, 0), spine=(-6, 0, 0), chest=(-4, 0, 0), head=(-6, 0, 0), snout=1, d=(-0.12, -0.08, -0.02), T=(-0.34, 0.05, 0.36),
                    legs=SIT_LEG(dz=0.03, dy=-0.14, sp=0.05, pitch=-14), Lik=LA_FLY, Lw=1.0), "smooth"))
    ks.append((8, K(off=(0, 0.20, SIT_Z), hips=(-22, 0, 0), spine=(4, 0, 0), chest=(2, 0, 0), head=(8, 0, 0), snout=-2, d=dS, T=(-0.34, -0.12, 0.08),
                    legs=SIT_LEG(), Lik=LA_FLOOR, Lw=1.0), "in"))
    ks.append((10, K(off=(0, 0.19, SIT_Z + 0.025), hips=(-24, 0, 0), spine=(-5, 0, 0), chest=(-3, 0, 0), head=(-4, 0, 3), snout=2, d=dS, T=(-0.34, -0.14, 0.04),
                     legs=SIT_LEG(dz=0.012), Lik=LA_FLOOR, Lw=1.0), "out"))
    ks.append((12, K(off=(0, 0.19, SIT_Z + 0.003), hips=(-20, 0, 0), spine=(3, 0, 0), chest=(2, 0, 0), head=(4, 0, 6), snout=0, d=dS, T=(-0.34, -0.15, 0.0),
                     legs=SIT_LEG(), Lik=LA_FLOOR, Lw=1.0), "smooth"))
    ks.append((14, K(off=(0, 0.19, SIT_Z), hips=(-18, 0, 0), spine=(8, 0, 0), chest=(5, 0, 0), head=(20, 0, 8), snout=-2, d=dS, T=(-0.34, -0.15, 0.0),
                     legs=SIT_LEG(), Lik=LA_FLOOR, Lw=1.0), "smooth"))
    ks.append((18, K(off=(0, 0.19, SIT_Z), hips=(-18, 0, 0), spine=(7, 0, 0), chest=(4, 0, 0), head=(22, 0, 9), snout=-2, d=dS, T=(-0.34, -0.15, 0.0),
                     legs=SIT_LEG(), Lik=LA_FLOOR, Lw=1.0), "smooth"))
    ks.append((20, K(off=(0, 0.19, SIT_Z), hips=(-18, 0, 0), spine=(3, 0, 0), chest=(0, 0, 0), head=(2, 0, 9), snout=5, d=dS, T=(-0.34, -0.15, 0.0),
                     legs=SIT_LEG(), Lik=LA_FLOOR, Lw=1.0), "out"))             # estornudo: inhala
    ks.append((21, K(off=(0, 0.19, SIT_Z), hips=(-17, 0, 0), spine=(12, 0, 0), chest=(7, 0, 0), head=(30, 0, 9), snout=-6, d=dS, T=(-0.34, -0.15, 0.0),
                     legs=SIT_LEG(), Lik=LA_FLOOR, Lw=1.0), "in"))              # achis
    ks.append((24, K(off=(0, 0.19, SIT_Z), hips=(-18, 0, 0), spine=(9, 0, 0), chest=(5, 0, 0), head=(22, 0, 9), snout=0, d=dS, T=(-0.34, -0.15, 0.0),
                     legs=SIT_LEG(), Lik=LA_FLOOR, Lw=1.0), "smooth"))          # = f0 de defeat_loop
    return ks


FLAG_DEF = {2: ((10, 0), (-6, 0), (4, 0)), 4: ((-40, 14), (-55, -18), (-30, 25)), 6: ((-62, 10), (-30, -35), (-48, 40)),
            8: ((-30, 8), (-12, -20), (-22, 30)), 10: ((-48, 6), (-36, -24), (-40, 34)), 12: ((-40, 5), (-30, -20), (-35, 28)),
            24: ((-40, 5), (-30, -20), (-35, 28))}      # flag_1..3 salen en arcos distintos f2-10 y se quedan


def _flags_at(f):
    ks = sorted(FLAG_DEF)
    if f <= 0:
        return tuple((0.0, 0.0) for _ in range(3))
    if f >= ks[-1]:
        return FLAG_DEF[ks[-1]]
    prev = (0, tuple((0.0, 0.0) for _ in range(3)))
    for k in ks:
        if f <= k:
            u = (f - prev[0]) / float(k - prev[0]); u = u * u * (3 - 2 * u)
            return tuple((a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u) for a, b in zip(prev[1], FLAG_DEF[k]))
        prev = (k, FLAG_DEF[k])


def defeat_extra(st, f):
    st["whisker"] = (-4.0 if 10 <= f <= 20 else 0.0) + (5.0 * (1 if f % 2 else -1) if 21 <= f <= 23 else 0.0)
    st["quiver"] = (0.0, 0.0) if f < 2 else (-8.0 * math.exp(-(f - 4) ** 2 / 8.0) + 3.0 * math.exp(-(f - 9) ** 2 / 4.0), 0.0)
    st["flags"] = _flags_at(f - 1)
    return st


def build_defeat():
    arm, act = _new_action("defeat", 24)
    keys = defeat_keys()
    for f in range(25):
        st = defeat_extra(frame_state(keys, f), f)
        pose_state(st, keyframe=f)
        pb = arm.pose.bones["Hips"]; s = SQUASH.get(f, 1.0)
        pb.scale = (1.0 + (1 - s) * 0.4, s, 1.0 + (1 - s) * 0.4)
        pb.keyframe_insert("scale", frame=f)
    act.use_fake_user = True
    m = act.pose_markers.new("impact"); m.frame = 8
    _finish(arm, act, 24)
    return act.name


VIEWS["gameB"] = _gcam(0)          # camara de juego de espaldas (la normal)


def tile_game_m(act, f, view, mark=False):
    """Como tile_game, con borde rojo y rotulo rojo en los frames clave."""
    im = tile_game(act, f, view)
    if mark:
        im[:5, :, :3] = (0.85, 0.1, 0.1); im[-5:, :, :3] = (0.85, 0.1, 0.1); im[:, :5, :3] = (0.85, 0.1, 0.1); im[:, -5:, :3] = (0.85, 0.1, 0.1)
        draw_text(im, "f%d" % f, 8, 8, scale=3, bg=(0.75, 0.1, 0.1))
    return im


def strip13_3(act, frames, marks, name, side=True, size=200, real_px=180, tz=0.62, ty=0.0):
    """Tira: fila de perfil (opcional), fila a camara de juego de espaldas y fila de frente, a escala real (156 px/m, ventana real_px px, ampliada UP=2 sin filtrar)."""
    global REAL_PX, UP, GAME_LENS
    REAL_PX, UP = real_px, 2
    GAME_LENS = 935.3 * 36.0 / REAL_PX
    VIEWS["gameB"] = _gcam(0, tgt=(0.0, ty, tz)); VIEWS["gameF"] = _gcam(180, tgt=(0.0, ty, tz))
    _setup()
    rows = []
    if side:
        rows.append(np.concatenate([tile2(act, f, "side", size, mark=(f in marks)) for f in frames], axis=1))
    for v in ("gameB", "gameF"):
        rows.append(np.concatenate([tile_game_m(act, f, v, mark=(f in marks)) for f in frames], axis=1))
    w = max(r.shape[1] for r in rows)
    rows = [np.pad(r, ((0, 0), (0, w - r.shape[1]), (0, 0)), constant_values=1.0) for r in rows]
    dst = PREV + "/" + name
    save_img(np.concatenate(rows, axis=0), dst)
    arm_obj().animation_data.action = None; clear_pose()
    return dst


def show_d(f):
    arm = arm_obj(); arm.animation_data.action = None; clear_pose(arm)
    return pose_state(defeat_extra(frame_state(defeat_keys(), f), f))
