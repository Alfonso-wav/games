# tento_v2_A4c_01_fix.py - T-021.A4c (Blender 5.3). Yumiko Abad (animador).
#   exec(open(r"./art/source/3d/characters/_scripts/tento_v2_A4c_01_fix.py", encoding="utf-8").read())
# 1) leg_absolute con el roll fijado al eje X (plano de la pierna): el original usaba el polo (0,-1,0) como pista de roll y, cuando la
#    pierna inferior queda paralela a Y (pie levantado hacia atras), la pista se invierte y el hueso da un giro de 180 grados (L-037).
# 2) fix_quat / key_jumps: continuidad de signo del cuaternion y detector de saltos entre claves consecutivas (grados).
# 3) visible_sole_area: area de planta rosa (cara de piel de los pies) a camara de juego, sin tapar.
# 4) run_foot_pose con R1: talon alto en el despegue/vuelo (th, lift_extra, back).
import bpy, math
import numpy as np
from mathutils import Vector, Matrix, Quaternion

exec(open(r"./art/source/3d/characters/_scripts/tento_v2_A4_07_views.py", encoding="utf-8").read())


def _aim_matrix_x(y_dir, x_hint=(-1.0, 0.0, 0.0)):
    y = Vector(y_dir).normalized()
    x = Vector(x_hint) - Vector(x_hint).dot(y) * y
    x = x.normalized()
    z = x.cross(y)
    return Matrix(((x[0], y[0], z[0]), (x[1], y[1], z[1]), (x[2], y[2], z[2])))


def leg_absolute(arm, side, hip, ankle, foot_deg, pole=(0, -1, 0)):
    th, sh, ft = side + "UpperLeg", side + "LowerLeg", side + "Foot"
    K, A = two_bone(hip, ankle, L_THIGH, L_SHIN, pole)
    ref = _aim_matrix_x((0, 0, -1))
    out = {}
    for bn, ydir in ((th, K - Vector(hip)), (sh, A - K)):
        Rr = arm.data.bones[bn].matrix_local.to_3x3()
        out[bn] = _aim_matrix_x(ydir) @ ref.inverted() @ Rr
    out[ft] = Rx(foot_deg) @ arm.data.bones[ft].matrix_local.to_3x3()
    return out, K, A


def _quat_curves(act):
    byb = {}
    for fc in fcurves_of(act):
        if fc.data_path.endswith("rotation_quaternion"):
            byb.setdefault(fc.data_path.split('"')[1], {})[fc.array_index] = fc
    return byb


def fix_quat(name):
    """Continuidad de signo (q ~ -q) clave a clave; la ultima clave se iguala a la primera si son el mismo giro. Devuelve nº de claves volteadas."""
    act = bpy.data.actions[name]; n_fix = 0
    for b, d in _quat_curves(act).items():
        n = len(d[0].keyframe_points)
        qs = [Quaternion([d[i].keyframe_points[k].co[1] for i in range(4)]) for k in range(n)]
        for k in range(1, n):
            if qs[k - 1].dot(qs[k]) < 0:
                qs[k] = Quaternion([-c for c in qs[k]]); n_fix += 1
        for i in range(4):
            for k in range(n):
                d[i].keyframe_points[k].co[1] = qs[k][i]
            d[i].update()
    return n_fix


def key_jumps(name, thr=60.0):
    """Lista de (hueso, frame, grados) de claves consecutivas que giran mas de thr, o con el signo volteado (dot<0)."""
    act = bpy.data.actions[name]; out = []; mx = 0.0
    for b, d in _quat_curves(act).items():
        n = len(d[0].keyframe_points)
        qs = [Quaternion([d[i].keyframe_points[k].co[1] for i in range(4)]) for k in range(n)]
        for k in range(1, n):
            dot = qs[k - 1].dot(qs[k])
            ang = math.degrees(2 * math.acos(min(1.0, abs(dot))))
            mx = max(mx, ang)
            if ang > thr or dot < 0:
                out.append((b, int(d[0].keyframe_points[k].co[0]), round(ang, 1), "FLIP" if dot < 0 else ""))
    return {"max_jump_deg": round(mx, 1), "bad": out}


VIEWS["gamezoom"] = (tuple(GAME_LOC), (0, 0.05, 0.22), 300)


def _sole_tmp(sides=("Left", "Right")):
    """Copia del cuerpo solo con las caras de piel (material 2) de los pies / piernas, algo inflada, para pintarla aparte."""
    import bmesh
    body = bpy.data.objects["tento_body"]
    o = body.copy(); o.data = body.data.copy(); o.name = "sole_tmp"
    bpy.context.scene.collection.objects.link(o)
    gi = {g.name: g.index for g in o.vertex_groups}
    gids = [gi[s + n] for s in sides for n in ("Foot", "Toes", "LowerLeg")]
    bm = bmesh.new(); bm.from_mesh(o.data)
    dl = bm.verts.layers.deform.verify()
    def w(v):
        return sum(v[dl].get(g, 0.0) for g in gids)
    bm.faces.ensure_lookup_table()
    drop = [f for f in bm.faces if f.material_index != 2 or not all(w(v) >= 0.5 for v in f.verts)]
    bmesh.ops.delete(bm, geom=drop, context="FACES")
    bm.normal_update()
    for v in bm.verts:
        v.co += v.normal * 0.002
    bm.to_mesh(o.data); bm.free()
    return o


def visible_sole_area(size=320, save=None, sides=("Left", "Right")):
    """Area (cm2, a la profundidad del objetivo) de planta/pie rosa NO tapada a camara de juego (Workbench plano). Una sola copia por llamada."""
    sc = bpy.context.scene
    sole = _sole_tmp(sides)
    objs = [o for o in bpy.data.objects if o.name.startswith("tento_")] + [sole]
    old = {o.name: tuple(o.color) for o in objs}
    old_eng = sc.render.engine
    for o in objs:
        o.color = (1, 0, 1, 1) if o is sole else (0, 0, 0, 1)
    sc.render.engine = "BLENDER_WORKBENCH"
    sh = sc.display.shading
    old_sh = (sh.light, sh.color_type)
    sh.light = "FLAT"; sh.color_type = "OBJECT"
    cam = ensure_cam(); aim(cam, tuple(GAME_LOC), tuple(GAME_TGT), lens=120)
    sc.render.resolution_x = sc.render.resolution_y = size; sc.render.resolution_percentage = 100
    sc.render.film_transparent = False
    sc.camera = cam
    path = PREV + "/_tmp/sole.png"
    sc.render.filepath = path; sc.render.image_settings.file_format = "PNG"
    bpy.ops.render.render(write_still=True)
    im = load_img(path)
    mask = (im[..., 0] > 0.5) & (im[..., 2] > 0.5) & (im[..., 1] < 0.35)
    if save:
        save_img(im, save)
    me = sole.data
    bpy.data.objects.remove(sole, do_unlink=True); bpy.data.meshes.remove(me)
    for o in objs[:-1]:
        o.color = old[o.name]
    sh.light, sh.color_type = old_sh
    sc.render.engine = old_eng
    m_per_px = (GAME_TGT - GAME_LOC).length * 36.0 / (120.0 * size)
    return float(mask.sum() * (m_per_px * 100) ** 2)


def sole_by_frame(name="run", N=10):
    """Area visible de rosa del pie que esta EN EL AIRE (el trasero): izquierdo en los frames 3-4 y su despegue, derecho 5 frames despues.
    Devuelve (lista por frame del pie en balanceo temprano, lista de ambos pies sumados)."""
    arm = arm_obj(); arm.animation_data.action = bpy.data.actions[name]
    out, both = [], []
    for f in range(N):
        bpy.context.scene.frame_set(f)
        side = "Left" if (f % N) < N / 2 else "Right"      # pie en balanceo temprano: el izquierdo en f2-f4, el derecho en f7-f9 (y f0,f1 / f5,f6 del otro)
        # pie trasero: izquierdo para t in [2,5), derecho para t in [7,10)
        tfL, tfR = f % N, (f - N / 2) % N
        rear = "Left" if 2 <= tfL < 5 else ("Right" if 2 <= tfR < 5 else None)
        out.append(round(visible_sole_area(sides=(rear,)), 1) if rear else None)
        both.append(round(visible_sole_area(), 1))
    return out, both


# R1: talon en el vuelo. th = cabeceo del pie en el balanceo temprano (+ = puntera abajo, planta hacia atras), hold = fraccion del
# balanceo con el pie alto, lift_extra = elevacion adicional del tobillo (m), back = retroceso adicional del tobillo (m).
R1 = dict(th=80.0, hold=0.5, lift_extra=0.04, back=0.03, up=0.12)


def run_foot_pose(tf, P):
    """(avance relativo a la cadera, altura del tobillo, cabeceo) del pie con tiempo propio tf en [0, N). tf = 0: contacto. Con R1."""
    st, N = P.st, P.N
    fa, za = ankle_pitch_offsets(RUN_TH_HS)
    c0 = P.F - fa
    if tf < st:
        if tf < 0.7:
            th = RUN_TH_HS * (1 - sstep(tf / 0.7))
        elif tf < 1.5:
            th = 0.0
        else:
            u = (tf - 1.5) / (st - 1.5)
            th = RUN_TH_TO * u * u
        fo, z = ankle_pitch_offsets(th)
        return c0 + fo - P.sf * tf, z, th
    fo0, z0 = ankle_pitch_offsets(RUN_TH_TO)
    p0 = c0 + fo0 - P.sf * st
    Tsw = N - st
    u = (tf - st) / Tsw
    m0 = -P.sf * Tsw * P.m0f
    m1 = -P.sf * Tsw * P.m1f
    h00, h10, h01, h11 = 2 * u**3 - 3 * u**2 + 1, u**3 - 2 * u**2 + u, -2 * u**3 + 3 * u**2, u**3 - u**2
    f = h00 * p0 + h10 * m0 + h01 * P.F + h11 * m1
    z1 = ankle_pitch_offsets(RUN_TH_HS)[1]
    z = z0 + (z1 - z0) * sstep(u) + P.lift * math.sin(math.pi * u ** 0.75) ** 1.3
    # R1: bump que sube y retrasa el tobillo y deja la planta hacia atras en el despegue y el vuelo
    hb = math.sin(math.pi * min(1.0, u / R1["hold"] / 1.6)) ** 1.0 if u < R1["hold"] * 1.6 else 0.0
    z += R1["lift_extra"] * hb
    f -= R1["back"] * hb
    ramp = sstep(u / R1["up"]) if R1["up"] > 0 else 1.0
    th_hi = RUN_TH_TO + (R1["th"] - RUN_TH_TO) * ramp
    th_lo = RUN_TH_TO + (RUN_TH_HS - RUN_TH_TO) * sstep(min(1.0, u * 1.25))
    wgt = 1.0 - sstep(max(0.0, (u - R1["hold"]) / (0.35)))      # 1 en el balanceo temprano, 0 al final
    th = th_lo + (th_hi - th_lo) * wgt
    return f, z, th
