"""T-624.5 (Paco, artista-3d): animacion secundaria de las banderas del carcaje de Tento (flag_1..flag_4). Blender sin interfaz.

  blender.exe -b --python tento_T6245_flags.py -- --measure        simula y mide (angulos, penetracion); no guarda
  blender.exe -b --python tento_T6245_flags.py -- --build          escribe claves de rotacion en flag_1..4 y guarda el .blend base
  blender.exe -b --python tento_T6245_flags.py -- --build --rest   deja las claves de flag_1..4 en reposo (identidad): para usar
                                                                   SpringBoneSimulator3D en el motor sin doble movimiento
  blender.exe -b --python tento_T6245_flags.py -- --sheet          paneles de la hoja de contacto en TMP (no guarda)
  blender.exe -b --python tento_T6245_flags.py -- --export         exporta los 14 clips a game/assets/models/characters/tento_v31.glb

Causa del defecto: flag_1..4 colgaban del hueso quiver (hijo de Chest) y NINGUN clip movia flag_N (claves constantes en
identidad): las banderas iban pegadas al carcaje, rigidas.
Solucion: por clip ciclico (walk_limp, walk_limp_slow, idle_limp) se simula un muelle amortiguado por bandera sobre la
aceleracion del punto de la punta (en el espacio de la armature) y se cuece la rotacion resultante en el hueso. El ciclo se pre-rueda
varias vueltas para tener el regimen estacionario, asi el bucle cierra sin salto. Reentrante: --build parte siempre de las claves
en reposo y las sustituye; no toca ningun otro hueso ni accion.
"""
import sys, math, os, json
sys.path.insert(0, "./art/source/3d/characters/_scripts")
from t572_lib import *

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
MODE = "export" if "--export" in ARGS else "measure" if "--measure" in ARGS else "sheet" if "--sheet" in ARGS else "build"
REST = "--rest" in ARGS
TMP = "C:/Users/usuario/AppData/Local/Temp/t6245"
os.makedirs(TMP, exist_ok=True)
GLB = "./game/assets/models/characters/tento_v31.glb"
FPS = 30.0
if "--blend" in ARGS: BLEND = ARGS[ARGS.index("--blend") + 1]
FLAGS = ["flag_1", "flag_2", "flag_3", "flag_4"]
# frecuencia propia (Hz) y amortiguacion por bandera: distintas para que no vayan al unisono
HZ = {"flag_1": 1.7, "flag_2": 2.0, "flag_3": 2.4, "flag_4": 1.9}
ZETA = {"flag_1": 0.22, "flag_2": 0.20, "flag_3": 0.18, "flag_4": 0.25}
LTIP = 0.26            # m desde la cabeza del hueso hasta el centro de masa de la tela
RMS_TARGET = {"walk_limp": 6.5, "walk_limp_slow": 5.0, "idle_limp": 1.3}   # grados rms de giro medio de las 4 banderas; la ganancia se calibra a esto
MAX_DEG = 16.0         # tope de giro (la parte baja de la tela vive dentro del carcaje: mas giro = atraviesa la pared)
CLIPS = {"walk_limp": 20, "walk_limp_slow": 30, "idle_limp": 108}    # ciclos (fotogramas distintos; f_N = f_0)
SUB = 4
PREROLL = 6


def zero_flags():
    for n in FLAGS:
        pb = arm().pose.bones[n]; pb.location = (0, 0, 0); pb.rotation_quaternion = (1, 0, 0, 0); pb.scale = (1, 1, 1)
    upd()


def sample(action, N):
    """por fotograma: cabeza y direccion (armature) de cada bandera, con la rotacion de flag_N en identidad."""
    set_action(action)
    out = {n: [] for n in FLAGS}
    for f in range(N):
        bpy.context.scene.frame_set(f); zero_flags()
        for n in FLAGS:
            pb = arm().pose.bones[n]
            h = pb.head.copy(); d = (pb.tail - pb.head).normalized()
            out[n].append((h, d, pb.matrix.copy()))
    return out


def simulate(samples, N, hz, zeta, gain):
    """muelle amortiguado 3D sobre el punto P = cabeza + dir*LTIP. d'' = -k d - c d' - gain*a_P. Periodico (preroll)."""
    P = [s[0] + s[1] * LTIP for s in samples]
    dt = 1.0 / FPS
    # aceleracion periodica por diferencias centrales
    A = [(P[(i + 1) % N] - 2 * P[i] + P[(i - 1) % N]) / (dt * dt) for i in range(N)]
    w = 2 * math.pi * hz; k = w * w; c = 2 * zeta * w
    d = Vector((0, 0, 0)); v = Vector((0, 0, 0))
    h = dt / SUB
    track = []
    for cyc in range(PREROLL + 1):
        track = []
        for i in range(N):
            track.append(d.copy())
            a0, a1 = A[i], A[(i + 1) % N]
            for s in range(SUB):
                a = a0.lerp(a1, s / SUB)
                acc = -k * d - c * v - gain * a
                v += acc * h; d += v * h
    return track


def to_rotations(samples, track):
    """rotacion (cuaternion local del hueso) que lleva la direccion de reposo a la desviada; devuelve (quats, angulos grados)."""
    quats, degs = [], []
    for (h, dvec, M), d in zip(samples, track):
        tip = h + dvec * LTIP + d
        nd = (tip - h).normalized()
        ang = dvec.angle(nd)
        axis = dvec.cross(nd)
        if axis.length < 1e-9 or ang < 1e-7:
            quats.append(Quaternion((1, 0, 0, 0))); degs.append(0.0); continue
        cap = math.radians(MAX_DEG)
        ang = cap * math.tanh(ang / cap)
        axis.normalize()
        R = Matrix.Rotation(ang, 4, axis)
        T = Matrix.Translation(h) @ R @ Matrix.Translation(-h)
        quats.append((T, M)); degs.append(math.degrees(ang))
    return quats, degs


def local_quats(name, items):
    """convierte (T, Mrest) en cuaternion local con la armature real (pb.matrix = T @ M)."""
    pb = arm().pose.bones[name]; res = []
    for it in items:
        if isinstance(it, Quaternion):
            res.append(it.copy()); continue
        T, M = it
        pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0); upd()
        pb.matrix = T @ M; upd()
        res.append(pb.rotation_quaternion.copy())
        pb.rotation_quaternion = (1, 0, 0, 0); upd()
    return res


def raw_rms(samples, N, g):
    tot = 0.0
    for n in FLAGS:
        tr = simulate(samples[n], N, HZ[n], ZETA[n], g)
        _, degs = to_rotations(samples[n], tr)
        tot += sum(x * x for x in degs) / len(degs)
    return math.sqrt(tot / len(FLAGS))


def compute(action, N, gain=None):
    samples = sample(action, N)
    if gain is None:
        lo, hi = 0.01, 400.0
        for _ in range(28):
            mid = math.sqrt(lo * hi)
            if raw_rms(samples, N, mid) < RMS_TARGET[action]: lo = mid
            else: hi = mid
        gain = math.sqrt(lo * hi)
    g = gain
    print("T6245 ganancia", action, round(g, 2))
    result = {}
    for n in FLAGS:
        tr = simulate(samples[n], N, HZ[n], ZETA[n], g)
        items, degs = to_rotations(samples[n], tr)
        # local_quats usa la pose del fotograma: hay que fijarla
        qs = []
        for f in range(N):
            bpy.context.scene.frame_set(f); zero_flags()
            qs.append(local_quats(n, [items[f]])[0])
        # signo continuo
        for i in range(1, N):
            if qs[i].dot(qs[i - 1]) < 0: qs[i].negate()
        result[n] = (qs, degs)
    return result


def write_keys(action, N, result):
    a = bpy.data.actions[action]; set_action(action)
    for f in range(N + 1):
        bpy.context.scene.frame_set(f)
        for n in FLAGS:
            pb = arm().pose.bones[n]
            if REST:
                pb.rotation_quaternion = (1, 0, 0, 0)
            else:
                q = result[n][0][f % N]
                pb.rotation_quaternion = q
            pb.keyframe_insert("rotation_quaternion", frame=f)


def stats(result):
    return {n: dict(peak=round(max(result[n][1]), 1), rms=round(math.sqrt(sum(x * x for x in result[n][1]) / len(result[n][1])), 1))
            for n in FLAGS}


def penetration(action, N, result):
    """flag vs Tento_quiver (pared) y vs Tento_game (cuerpo): distancia minima firmada por BVH en el fotograma peor. Informativo."""
    from mathutils.bvhtree import BVHTree
    set_action(action)
    flags = bpy.data.objects["Tento_flags"]; body = bpy.data.objects["Tento_game"]; harness = bpy.data.objects["Tento_harness"]
    worst = {"body": 1e9, "harness": 1e9, "quiver_cross": 0, "quiver_cross_zmin": 9}
    quiver = bpy.data.objects["Tento_quiver"]; rest_ins = None
    dg = bpy.context.evaluated_depsgraph_get()
    for f in range(N):
        bpy.context.scene.frame_set(f)
        if not REST:
            for n in FLAGS: arm().pose.bones[n].rotation_quaternion = result[n][0][f]
        upd(); dg = bpy.context.evaluated_depsgraph_get()
        fv = verts_world(flags)
        for key, ob in (("body", body), ("harness", harness)):
            e = ob.evaluated_get(dg); me = e.to_mesh()
            bm_vs = [e.matrix_world @ v.co for v in me.vertices]; polys = [tuple(p.vertices) for p in me.polygons]
            bvh = BVHTree.FromPolygons(bm_vs, polys)
            for v in fv:
                loc, nrm, idx, dist = bvh.find_nearest(v)
                if loc is None: continue
                sgn = 1 if (v - loc).dot(nrm) >= 0 else -1
                worst[key] = min(worst[key], sgn * dist)
            e.to_mesh_clear()
        # cruce de la pared del carcaje: vertices de la bandera dentro/fuera (voto de 3 rayos) frente al reposo
        e = quiver.evaluated_get(dg); me = e.to_mesh()
        qv = [e.matrix_world @ v.co for v in me.vertices]; qbvh = BVHTree.FromPolygons(qv, [tuple(p.vertices) for p in me.polygons])
        e.to_mesh_clear()
        ins = []
        for v in fv:
            votes = 0
            for dr in (Vector((1, 0, 0)), Vector((0, 1, 0.3)), Vector((-0.4, -1, 0.5))):
                hits = 0; o = v.copy(); dd = dr.normalized()
                for _ in range(8):
                    loc, nrm, idx, dist = qbvh.ray_cast(o, dd)
                    if loc is None: break
                    hits += 1; o = loc + dd * 1e-4
                votes += hits % 2
            ins.append(votes >= 2)
        if rest_ins is None:
            # referencia: pose de reposo (flags a identidad), mismos fotograma y cuerpo
            sv = [arm().pose.bones[n].rotation_quaternion.copy() for n in FLAGS]
            for n in FLAGS: arm().pose.bones[n].rotation_quaternion = (1, 0, 0, 0)
            upd(); fv0 = verts_world(flags); ri = []
            for v in fv0:
                votes = 0
                for dr in (Vector((1, 0, 0)), Vector((0, 1, 0.3)), Vector((-0.4, -1, 0.5))):
                    hits = 0; o = v.copy(); dd = dr.normalized()
                    for _ in range(8):
                        loc, nrm, idx, dist = qbvh.ray_cast(o, dd)
                        if loc is None: break
                        hits += 1; o = loc + dd * 1e-4
                    votes += hits % 2
                ri.append(votes >= 2)
            rest_ins = ri; rest_z = [v.z for v in fv0]
            for n, q in zip(FLAGS, sv): arm().pose.bones[n].rotation_quaternion = q
            upd()
        diff = [i for i, (a, b) in enumerate(zip(ins, rest_ins)) if a != b]
        cross = len(diff)
        fvc = verts_world(flags)
        dmax = max([qbvh.find_nearest(fvc[i])[3] for i in diff], default=0.0)
        worst['quiver_cross_depth'] = max(worst.get('quiver_cross_depth', 0.0), dmax)
        worst["quiver_cross_zmin"] = min(worst.get("quiver_cross_zmin", 9), min([rest_z[i] for i in diff], default=9))
        worst["quiver_cross"] = max(worst["quiver_cross"], cross)
    for n in FLAGS: arm().pose.bones[n].rotation_quaternion = (1, 0, 0, 0)
    return {k: round(v, 4) for k, v in worst.items()}


if MODE == "export":
    bpy.ops.wm.open_mainfile(filepath=BLEND)
    exec(open("./tools/lib/blender/export_rig_glb.py", encoding="utf-8").read())
    clips = {"cine_lying": ("cine_lying", 0, 60), "defeat": ("defeat", 0, 15), "defeat_loop": ("defeat_loop", 0, 60),
             "flag": ("flag", 0, 12), "flag_throw": ("flag_throw", 0, 15), "flag_v5": ("flag_v5", 0, 12),
             "idle_limp": ("idle_limp", 0, 108), "probe": ("probe", 0, 12), "unflag": ("unflag", 0, 15),
             "victory": ("victory", 0, 36), "victory_loop": ("victory_loop", 0, 60), "walk_limp": ("walk_limp", 0, 20),
             "walk_limp_slow": ("walk_limp_slow", 0, 30), "settle": ("settle", 0, 6)}
    out = ARGS[ARGS.index("--out") + 1] if "--out" in ARGS else GLB
    r = export_rig(out, clips, only_types=("ARMATURE", "MESH"))
    print("T6245 EXPORT", json.dumps(r))
    sys.exit(0)

bpy.ops.wm.open_mainfile(filepath=BLEND)
ad = arm().animation_data; INIT_ACTION = ad.action if ad else None

if MODE in ("measure", "build"):
    allres = {}
    for act, N in CLIPS.items():
        res = compute(act, N)
        allres[act] = res
        print("T6245", act, "N=%d" % N, json.dumps(stats(res)))
        # cierre de bucle: salto entre ultimo y primer fotograma (grados)
        for n in FLAGS:
            qs = res[n][0]; j = math.degrees(2 * math.acos(min(1.0, abs(qs[-1].dot(qs[0])))))
            mx = max(math.degrees(2 * math.acos(min(1.0, abs(qs[i].dot(qs[(i + 1) % N]))))) for i in range(N))
            print("   ", n, "salto costura %.2f deg, max paso entre fotogramas %.2f deg" % (j, mx))
        print("T6245 penetracion", act, json.dumps(penetration(act, N, res)))
    if MODE == "build":
        for act, N in CLIPS.items():
            write_keys(act, N, allres[act])
        arm().animation_data.action = INIT_ACTION
        for n in FLAGS: arm().pose.bones[n].rotation_quaternion = (1, 0, 0, 0)
        bpy.context.scene.frame_set(0)
        bpy.ops.wm.save_mainfile()
        print("T6245 saved base blend", "REST" if REST else "SECUNDARIA")

if MODE == "sheet":
    render_setup(560)
    for k in ("A3ground",):
        pass
    views = {"back": ((0, 5, 1.3), (-0.12, 0.45, 1.3)), "side": ((5, 0.45, 1.3), (-0.12, 0.45, 1.3))}
    plan = [("idle_limp", 0), ("idle_limp", 54), ("walk_limp", 0), ("walk_limp", 5), ("walk_limp", 10), ("walk_limp", 15), ("walk_limp_slow", 8), ("walk_limp_slow", 22)]
    for act, f in plan:
        snap(act, f)
        for vn, (eye, tgt) in views.items():
            shot(f"{TMP}/{('rest_' if REST else 'sec_')}{act}_{f:03d}_{vn}.png", eye, tgt, res=520, ortho=1.35)
    print("T6245 sheet listos")
