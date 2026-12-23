"""T-092 / T-102 (Yumiko, animador): medir la costura de bucle de idle_limp, walk_limp y walk_limp_slow. SOLO LECTURA.

POR DEFECTO mide sobre el GLB que llega al juego (game/assets/models/characters/tento_v31.glb) y con el rango REAL
de cada accion. No usa los frames del exportador (CLIPS) salvo que se pida con --use-clips.

Por que asi (T-095, T-092b):
  - El .blend de juego NO contiene las acciones limp: se crean al exportar. Medir en el .blend da "accion no encontrada".
  - El glb guarda tiempo en SEGUNDOS. Los "frames" que se ven en Blender dependen del fps de la escena (24 en el
    .blend vivo; el exportador fija 30). Duraciones reales: idle_limp 3,6 s, walk_limp 0,667 s, walk_limp_slow 1,0 s
    (108 / 20 / 30 frames a 30 fps; 86 / 16 / 24 a 24 fps). Son la misma duracion.
  - Por eso el script lee el rango de cada accion (frame_range / fps de la escena = segundos), lo pasa a frames del
    fps de la escena y muestrea la pose por tiempo (subframe), sin redondear al ultimo frame.
  - En modo glb la escena se fija a --fps (30 por defecto = fps del juego) ANTES de importar, para que el importador
    convierta segundos a frames sin deformar.

Uso correcto (Blender sin interfaz; no guarda nada; no toca el Blender de la oficina, L-077). Un solo comando, sin .blend:
  blender.exe -b --python art/source/3d/characters/_scripts/T092_loop_seam.py -- --out art/reviews/T-092-costura-bucles-glb-rango-accion.md

Opciones tras `--`:
  --glb <ruta>      glb a medir (defecto: game/assets/models/characters/tento_v31.glb, resuelto desde este script)
  --fps <n>         fps de la escena al importar el glb (defecto 30). No cambies esto salvo que el juego cambie de fps
  --only a,b        acciones a medir (defecto: idle_limp,walk_limp,walk_limp_slow)
  --out <md>        informe markdown (defecto: solo consola)
  --blend           NO importa el glb: mide las acciones del .blend abierto (blender.exe -b <fichero.blend> --python ...).
                    Solo sirve si el .blend ya trae las acciones; usa el fps de ese .blend
  --use-clips       OPCION LEGADA: ignora el rango de la accion y usa CLIPS (frames a 30 fps del exportador:
                    idle_limp 0-108, walk_limp 0-20, walk_limp_slow 0-30), convertidos a segundos. Solo para comparar
                    con lo que declara export_tento_v31.py; no usar como medicion de referencia

Mide, por clip y por hueso (en el rango real: n frames = duracion x fps, n+1 claves; la ultima cierra el bucle):
  - angulo entre la rotacion de la primera y de la ultima clave (grados) = salto de costura
  - paso tipico entre frames consecutivos (mediana del giro por frame) y paso max; paso de la penultima a la ultima clave
  - posicion del hueso raiz (Hips u hueso sin padre): delta primera-ultima en cm, en espacio local del rig
Marca: salto > 2 grados o > 0,5 cm.
Informe: por clip se imprime duracion en s, frames a fps de la escena, claves y el rango usado (y el de la accion).
"""
import os, sys, json, math, statistics
import bpy
from mathutils import Quaternion

DEFAULT_NAMES = ["idle_limp", "walk_limp", "walk_limp_slow"]
CLIPS = {"idle_limp": (0, 108), "walk_limp": (0, 20), "walk_limp_slow": (0, 30)}   # LEGADO: frames a 30 fps del exportador
CLIPS_FPS = 30.0
TH_DEG, TH_CM = 2.0, 0.5

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
def opt(name, default=None):
    return argv[argv.index(name) + 1] if name in argv and argv.index(name) + 1 < len(argv) else default
OUT = opt("--out")
USE_BLEND = "--blend" in argv
USE_CLIPS = "--use-clips" in argv
FPS = float(opt("--fps", 30))
NAMES = [n for n in opt("--only", ",".join(DEFAULT_NAMES)).split(",") if n]
_here = os.path.dirname(os.path.abspath(__file__))
_repo = os.path.abspath(os.path.join(_here, *([".."] * 5)))          # art/source/3d/characters/_scripts -> raiz del repo
GLB = None
if not USE_BLEND:
    GLB = opt("--glb", os.path.join(_repo, "game", "assets", "models", "characters", "tento_v31.glb"))
    if not os.path.isfile(GLB):
        sys.exit("T092: no existe el glb %s (pasa --glb <ruta> o --blend)" % GLB)
    bpy.ops.wm.read_factory_settings(use_empty=True)   # solo en este proceso sin interfaz
    bpy.context.scene.render.fps = int(round(FPS))
    bpy.context.scene.render.fps_base = 1.0
    bpy.ops.import_scene.gltf(filepath=GLB)

scene = bpy.context.scene
SCENE_FPS = scene.render.fps / (scene.render.fps_base or 1.0)
arm = next((o for o in bpy.data.objects if o.type == "ARMATURE"), None)
if arm is None:
    sys.exit("T092: no hay armature")
if arm.animation_data is None:
    arm.animation_data_create()
root = next((b for b in arm.pose.bones if b.parent is None), None)
print("T092 fuente", GLB or bpy.data.filepath, "| fps escena", SCENE_FPS, "| modo", "CLIPS (legado)" if USE_CLIPS else "rango real de la accion")
print("T092 armature", arm.name, "raiz", root.name if root else None, "huesos", len(arm.pose.bones))
print("T092 acciones", sorted(a.name for a in bpy.data.actions))

def find_action(name):
    for a in bpy.data.actions:
        if a.name == name or a.name.startswith(name + ".") or a.name.endswith("|" + name) or name in a.name.split("|"):
            return a
    return None

def rot_q(pb):
    if pb.rotation_mode == "QUATERNION":
        return pb.rotation_quaternion.copy()
    if pb.rotation_mode == "AXIS_ANGLE":
        a = pb.rotation_axis_angle
        return Quaternion((a[1], a[2], a[3]), a[0])
    return pb.rotation_euler.to_quaternion()

def pose_at_time(t):
    """Pose en el instante t (segundos desde el frame 0 de la escena), con subframe: no redondea al frame entero."""
    f = t * SCENE_FPS
    fi = int(math.floor(f + 1e-6))
    scene.frame_set(fi, subframe=max(0.0, f - fi))
    bpy.context.view_layer.update()
    return {pb.name: (rot_q(pb), pb.location.copy()) for pb in arm.pose.bones}

def ang(q1, q2):
    d = abs(q1.dot(q2))
    return math.degrees(2 * math.acos(min(1.0, d)))

unit = scene.unit_settings.scale_length or 1.0
results = {}
for clip in NAMES:
    act = find_action(clip)
    if act is None:
        results[clip] = {"error": "accion no encontrada (en el .blend de juego las limp no existen: se crean al exportar; mide el glb)"}
        print("T092 FALTA", clip)
        continue
    arm.animation_data.action = act
    try:                                                # Blender 5: layered actions necesitan slot
        if hasattr(act, "slots") and len(act.slots):
            arm.animation_data.action_slot = act.slots[0]
    except Exception as e:
        print("T092 slot", clip, e)
    fr = (float(act.frame_range[0]), float(act.frame_range[1]))
    if USE_CLIPS and clip in CLIPS:
        c0, c1 = CLIPS[clip]
        t0, t1 = c0 / CLIPS_FPS, c1 / CLIPS_FPS
    else:
        t0, t1 = fr[0] / SCENE_FPS, fr[1] / SCENE_FPS
    dur = t1 - t0
    n = max(1, int(round(dur * SCENE_FPS)))              # frames del clip al fps de la escena (claves = n + 1)
    times = [t0 + i / SCENE_FPS for i in range(n)] + [t1]  # la ultima clave cae exacta en t1 aunque no sea frame entero
    poses = [pose_at_time(t) for t in times]
    first, last, prev_last = poses[0], poses[-1], poses[-2]
    bones = []
    for name in first:
        q0, p0 = first[name]; q1, p1 = last[name]
        seam = ang(q0, q1)
        steps = [ang(poses[i][name][0], poses[i + 1][name][0]) for i in range(len(poses) - 1)]
        pos_cm = (p1 - p0).length * unit * 100.0
        bones.append({"bone": name, "seam_deg": seam, "step_med_deg": statistics.median(steps), "step_max_deg": max(steps),
                      "last_step_deg": ang(prev_last[name][0], last[name][0]), "pos_cm": pos_cm,
                      "flag": seam > TH_DEG or pos_cm > TH_CM})
    rp = None
    if root is not None:
        rp = {"root_delta_cm": [(last[root.name][1][i] - first[root.name][1][i]) * unit * 100 for i in range(3)]}
    results[clip] = {"dur_s": dur, "frames": n, "keys": n + 1, "fps": SCENE_FPS, "t_range": (t0, t1),
                     "action_frame_range": fr, "bones": bones, "root": rp, "n_flag": sum(1 for b in bones if b["flag"])}
    print("T092", clip, "dur %.3f s" % dur, "frames", n, "claves", n + 1, "accion", fr, "huesos marcados", results[clip]["n_flag"])

arm.animation_data.action = None

lines = ["# T-092 — Costura de bucles de Tento v31 (Yumiko, animador)", "",
         "Fuente medida: `%s`. Medicion en solo lectura, Blender sin interfaz; no se reexporta ni se guarda." % (GLB or bpy.data.filepath),
         "Rango: %s. Escena a %.0f fps. Salto = diferencia de pose entre la primera y la ultima clave del clip. Umbrales: > %.1f grados o > %.1f cm." % (
             "CLIPS del exportador (legado, frames a 30 fps)" if USE_CLIPS else "real de cada accion (segundos del glb pasados a frames de la escena)", SCENE_FPS, TH_DEG, TH_CM), ""]
for clip, r in results.items():
    lines.append("## %s" % clip)
    if "error" in r:
        lines += [r["error"], ""]; continue
    lines.append("Duracion %.3f s = %d frames a %.0f fps (%d claves; la ultima cierra el bucle). Frame_range de la accion %s. Raiz: %s cm (x, y, z). Huesos marcados: %d de %d." % (
        r["dur_s"], r["frames"], r["fps"], r["keys"], r["action_frame_range"],
        "n/d" if not r["root"] else ", ".join("%.2f" % v for v in r["root"]["root_delta_cm"]), r["n_flag"], len(r["bones"])))
    lines += ["", "| Hueso | Salto rot. (grados) | Paso tipico/frame (grados) | Paso max/frame | Delta pos (cm) | Marca |", "|---|---|---|---|---|---|"]
    for b in sorted(r["bones"], key=lambda b: -b["seam_deg"]):
        if b["flag"] or b["seam_deg"] > 0.05 or b["pos_cm"] > 0.01:
            lines.append("| %s | %.2f | %.2f | %.2f | %.2f | %s |" % (b["bone"], b["seam_deg"], b["step_med_deg"], b["step_max_deg"], b["pos_cm"], "SALTO" if b["flag"] else ""))
    lines.append("")
lines += ["## Propuesta de correccion (solo si hay SALTO; no aplicada)", "",
          "- Ultimo frame duplicado del primero (salto 0 pero doble pose en el cierre): quitar el ultimo key del rango exportado (clip 0..N-1) y dejar que LOOP_LINEAR cierre N-1 -> 0.",
          "- Salto residual: reescribir las claves de los huesos marcados en el ultimo frame con las del primero y mezclar los 3-4 frames previos (smoothstep) hacia ellas; la raiz, igual.",
          "- Despues, reexportar con `export_tento_v31.py` (lo hace tech-artist) y repetir esta medicion sobre el glb.", ""]
if OUT:
    os.makedirs(os.path.dirname(os.path.abspath(OUT)), exist_ok=True)
    open(OUT, "w", encoding="utf-8", newline="\n").write("\n".join(lines))
    print("T092 escrito", OUT)
print("T092_JSON", json.dumps({k: {kk: vv for kk, vv in v.items() if kk != "bones"} for k, v in results.items()}))
