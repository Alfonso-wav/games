# tento_v2_A13_04_defeatloop_sniff.py - A13 fase 4: `defeat_loop` (60 f, bucle) e `idle_sniff_add` (30 f, aditivo) de Tento v2. Blender 5.3. Yumiko Abad (animador).
#   exec(open(r"./art/source/3d/characters/_scripts/tento_v2_A13_04_defeatloop_sniff.py", encoding="utf-8").read())
#   dl_fit(); save()        # defeat_loop con vara inclinada (A13r3 D1) y cuerpo a -0,5 cm del suelo constante
#   build_sniff(); save()   # idle_sniff_add: solo Head, Neck, snout, whisker (rotacion), 0 en f0 y f30
#   strips13_4()            # tiras T-021.A13_defeat_loop.png y T-021.A13_idle_sniff.png
# Definicion del olfateo (spec T-003 s14 y brief_tento_v2): hocico arriba, dos sacudidas cortas, bigotes que tiemblan; OneShot aditivo cada 4-8 s solo en idle.
# La duracion NO esta definida en ningun documento: 30 f (1,0 s) es decision del animador, a confirmar.
import bpy, math
from mathutils import Matrix, Quaternion, Vector

exec(open(r"./art/source/3d/characters/_scripts/tento_v2_A13_03_loop_defeat.py", encoding="utf-8").read())

DL_N = 60
DL_TILT = 32.0           # A13r3 D1: vara floja, inclinada 25-40 grados de la vertical, punta en el suelo (None = vara de defeat f24)
DL_FLOOR = -0.005        # A13r3: culo a -0,5 cm del suelo, constante
DL_CZ = {}
DL_TIP = None
_sm = lambda u: u * u * (3 - 2 * u)
_bump = lambda i, c, w: math.exp(-((i - c) / w) ** 2)
_add = lambda a, b: tuple(x + y for x, y in zip(a, b))


def dl_base():
    """Estado de `defeat` f24 (= f0 de defeat_loop)."""
    return defeat_extra(frame_state(defeat_keys(), 24), 24)


def dl_tip(force=False):
    """Punta de la vara inclinada: la mano (G de f0) no se mueve; la punta baja al suelo (z 0) a DL_TILT grados de la vertical, hacia fuera y delante."""
    global DL_TIP
    if DL_TIP is None or force:
        arm = arm_obj(); arm.animation_data.action = None; clear_pose(arm)
        info = pose_state(dl_base()); G = info["G"]
        h = G.z * math.tan(math.radians(DL_TILT)); dr = Vector((-0.95, -0.3, 0.0)).normalized()
        DL_TIP = (G.x + dr.x * h, G.y + dr.y * h, 0.0)
        clear_pose(arm)
    return DL_TIP


def defeat_loop_state(i):
    i = i % DL_N
    B = dl_base(); ph = 2 * math.pi * i / DL_N
    g = lambda fn: fn(ph) - fn(0.0)
    st = dict(B)
    # cabeza en circulo pequeno (periodo 60 f): cabeceo 4,5 y ladeo 6 grados; cuello detras con 0,5 rad de retraso; el casco (Head Z) va torcido y se balancea
    head = _add(B["head"], (4.5 * (math.cos(ph) - 1), 6.0 * math.sin(ph), g(lambda p: 1.5 * math.sin(p - 1.0))))
    neck = _add(B["neck"], (g(lambda p: 2.0 * math.cos(p - 0.5)), g(lambda p: 2.5 * math.sin(p - 0.5)), 0.0))
    br = (1 - math.cos(2 * ph)) / 2                              # respiracion: 2 por bucle (referencia de ritmo: Sitting_Idle)
    st.update(head=head, neck=neck,
              hips=_add(B["hips"], (0.0, 1.0 * math.sin(ph), 0.0)),
              spine=_add(B["spine"], (-0.8 * br, g(lambda p: 1.5 * math.sin(p - 0.4)), 0.0)),
              chest=_add(B["chest"], (-1.0 * br, 0.0, 0.0)))
    dB = B["d"]; st["d"] = (dB[0] - 0.004 * br, dB[1], dB[2])      # el pecho que respira empuja el chaleco: la mano sale 4 mm
    o = B["off"]; st["off"] = (o[0], o[1], o[2] + DL_CZ.get(i, 0.0))
    # bigotes caidos (-5 en f7-52, vuelven a 0 solo en las costuras) y dos sacudidas de hocico + una suelta
    tw = _bump(i, 22, 2.0)
    st["snout"] = B["snout"] + 4.0 * tw - 2.5 * _bump(i, 27, 2.0) + 2.5 * _bump(i, 46, 2.5)
    st["whisker"] = B["whisker"] - 5.0 * _sm(min(1.0, i / 7.0)) * _sm(min(1.0, (DL_N - i) / 8.0)) + 1.5 * tw
    qv = B["quiver"]; st["quiver"] = (qv[0] + 0.5 * g(lambda p: math.sin(p - 0.3)), qv[1])
    if DL_TILT is not None:
        st["T"] = dl_tip()
    return st


def build_defeat_loop():
    arm, act = _new_action("defeat_loop", DL_N)
    for f in range(DL_N + 1):
        pose_state(defeat_loop_state(f % DL_N), keyframe=f)          # f60 = f0 exacto
    act.use_fake_user = True
    _finish(arm, act, DL_N)
    return act.name


_HIPV = None


def floor_min(act, frames):
    """Por frame: (z minima de cuerpo+chaleco+casco, z minima de los vertices del cuerpo que pesan sobre todo a Hips = el culo), en m."""
    global _HIPV
    arm = arm_obj(); arm.animation_data.action = bpy.data.actions[act]; out = {}
    o = bpy.data.objects["tento_body"]
    if _HIPV is None:
        nm = {vg.index: vg.name for vg in o.vertex_groups}
        _HIPV = [v.index for v in o.data.vertices if v.groups and nm.get(max(v.groups, key=lambda x: x.weight).group) == "Hips"]
    for f in frames:
        bpy.context.scene.frame_set(f); m = 1e9; mh = 1e9
        for n in ("tento_body", "tento_vest", "tento_helmet"):
            v, _, ob = _wmesh(n); ob.to_mesh_clear()
            m = min(m, min(p.z for p in v))
            if n == "tento_body":
                mh = min(v[k].z for k in _HIPV)
        out[f] = (m, mh)
    arm.animation_data.action = None; clear_pose(arm)
    return out


def dl_fit():
    """Construye defeat_loop, mide el culo y corrige la z de la cadera por frame para dejarlo a DL_FLOOR."""
    global DL_CZ
    DL_CZ = {}; dl_tip(force=True)
    build_defeat_loop()
    m0 = floor_min("defeat_loop", range(DL_N))          # el punto mas bajo son los muslos/culo (vertices de UpperLeg): se usa el minimo de todo el cuerpo
    DL_CZ = {f: DL_FLOOR - m0[f][0] for f in range(DL_N)}
    for _ in range(2):
        build_defeat_loop()
        m1 = floor_min("defeat_loop", range(DL_N))
        DL_CZ = {f: DL_CZ[f] + DL_FLOOR - m1[f][0] for f in range(DL_N)}
    build_defeat_loop()
    m1 = floor_min("defeat_loop", range(DL_N + 1))
    return dict(before=(round(min(v[0] for v in m0.values()), 4), round(max(v[0] for v in m0.values()), 4)),
                after=(round(min(v[0] for v in m1.values()), 4), round(max(v[0] for v in m1.values()), 4)),
                cz_range=(round(min(DL_CZ.values()), 4), round(max(DL_CZ.values()), 4)), tip=DL_TIP)


def diff_bones(a1, f1, a2, f2, tol=1e-6):
    """Huesos cuya transformacion difiere entre (a1,f1) y (a2,f2) mas de tol."""
    arm = arm_obj(); out = []
    for a, f in ((a1, f1), (a2, f2)):
        arm.animation_data.action = bpy.data.actions[a]; bpy.context.scene.frame_set(f); bpy.context.view_layer.update()
        out.append({b.name: tuple(b.location) + tuple(b.rotation_quaternion) + tuple(b.scale) for b in arm.pose.bones})
    arm.animation_data.action = None; clear_pose(arm)
    return {n: round(max(abs(p - q) for p, q in zip(out[0][n], out[1][n])), 5) for n in out[0] if max(abs(p - q) for p, q in zip(out[0][n], out[1][n])) > tol}


def stick_tilt(act="defeat_loop", frames=(0, 15, 30, 45, 60)):
    """Inclinacion del eje de la vara respecto a la vertical (grados) y z de la punta."""
    arm = arm_obj(); arm.animation_data.action = bpy.data.actions[act]; out = {}
    for f in frames:
        bpy.context.scene.frame_set(f)
        tip, cap = stick_tip_cap(); d = cap - tip
        out[f] = (round(math.degrees(math.atan2(math.hypot(d.x, d.y), d.z)), 1), round(tip.z, 3))
    arm.animation_data.action = None; clear_pose(arm)
    return out


def dl_checks(frames=range(0, 61, 4)):
    """0 penetraciones y hueco minimo de la mano derecha (garras R + dedos R) con chaleco/torso, en cm."""
    pen = penetration("defeat_loop", frames)
    ins = sum(v[1] for r in pen.values() for k, v in r.items() if isinstance(v, tuple)) + sum(r["bones>torso"] + r["bones>vest"] for r in pen.values())
    gapR = min(min(r[k][0] for k in ("claws.R>vest", "claws.R>torso", "fingers.R>vest", "fingers.R>torso")) for r in pen.values())
    gapL = min(min(r[k][0] for k in ("claws.L>vest", "claws.L>torso")) for r in pen.values())
    return dict(inside=ins, gapR_cm=gapR, gapL_cm=gapL)


# --- idle_sniff_add (30 f, aditivo: solo rotacion de Head, Neck, snout, whisker; 0 en f0 y f30) -------------------------------
SN_N = 30
SN_HEAD = {0: 0, 5: -8.0, 7: -9.5, 9: -8.0, 11: -9.5, 13: -8.0, 18: -8.0, 26: 0, 30: 0}        # cabeceo (- = hocico arriba)
SN_NECK = {0: 0, 5: -3.0, 18: -3.0, 27: 0, 30: 0}
SN_SNOUT = {0: 0, 4: -4.0, 7: -11.0, 9: -2.0, 11: -11.0, 13: -2.0, 16: -3.0, 22: 0, 30: 0}      # dos sacudidas cortas (f7 y f11)


def _kv(keys, f):
    ks = sorted(keys)
    for a, b in zip(ks, ks[1:]):
        if f <= b:
            return keys[a] + (keys[b] - keys[a]) * _sm((f - a) / float(b - a))
    return keys[ks[-1]]


def sniff_state(f):
    env = _sm(min(1.0, max(0.0, (f - 5) / 3.0))) * _sm(min(1.0, max(0.0, (22 - f) / 5.0)))
    wh = 4.0 * (1 if f % 2 else -1) * env           # bigotes: temblor alterno cada frame f6-21
    return dict(head=_kv(SN_HEAD, f), neck=_kv(SN_NECK, f), snout=_kv(SN_SNOUT, f), whisker=wh if 0 < f < SN_N else 0.0)


def build_sniff():
    arm, act = _new_action("idle_sniff_add", SN_N)
    for f in range(SN_N + 1):
        s = sniff_state(f)
        pose_deltas(arm, {"Head": (s["head"], 0, 0), "Neck": (s["neck"], 0, 0), "snout": (s["snout"], 0, 0), "whisker": (s["whisker"], 0, 0)}, None, f)
    keep = ("Head", "Neck", "snout", "whisker")
    for ly in act.layers:
        for stp in ly.strips:
            for cb in stp.channelbags:
                for fc in list(cb.fcurves):
                    if not any(('pose.bones["%s"]' % b) in fc.data_path for b in keep) or "rotation_quaternion" not in fc.data_path:
                        cb.fcurves.remove(fc)
    act.use_fake_user = True
    _finish(arm, act, SN_N)
    return act.name, sorted({fc.data_path for fc in fcurves_of(act)})


def width_now():
    xs, rr = [], 0.0
    for n in ["tento_body", "tento_claws.L", "tento_claws.R", "tento_fingers.R", "tento_vest", "tento_helmet", "tento_stick"]:
        v, _, o = _wmesh(n); o.to_mesh_clear()
        if n != "tento_stick":
            xs += [p.x for p in v]
        rr = max(rr, max(math.hypot(p.x, p.y) for p in v))
    return max(xs) - min(xs), rr


def sniff_preview(name="tmp_sniff_prev"):
    """Accion temporal: idle (f*3) + capa del olfateo sumada. Devuelve (anchura max, radio max) en cm de todo el olfateo sobre idle."""
    arm, act = _new_action(name, SN_N)
    wmax = rmax = 0.0
    for f in range(SN_N + 1):
        s = sniff_state(f); st = idle_state(f * 3)
        st["head"] = _add(st["head"], (s["head"], 0, 0)); st["neck"] = _add(st["neck"], (s["neck"], 0, 0))
        st["snout"] += s["snout"]; st["whisker"] += s["whisker"]
        pose_state(st, keyframe=f)
        w, r = width_now(); wmax, rmax = max(wmax, w), max(rmax, r)
    _finish(arm, act, SN_N)
    return round(wmax * 100, 1), round(rmax * 100, 1)


def strips13_4():
    d = strip13_3("defeat_loop", [0, 10, 20, 30, 40, 50, 60], {0, 60}, "T-021.A13_defeat_loop.png", side=True, tz=0.42)
    sniff_preview()
    s = strip13_3("tmp_sniff_prev", [0, 4, 7, 9, 11, 13, 18, 24, 30], {0, 30}, "T-021.A13_idle_sniff.png", side=False, tz=0.62)
    a = bpy.data.actions.get("tmp_sniff_prev")
    if a:
        a.use_fake_user = False; bpy.data.actions.remove(a)
    return d, s
