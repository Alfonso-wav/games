"""tento_v31_check_flag_throw.py - T-410 (Miriam): validador headless del clip `flag_throw` de Tento v31 (spec v2.7.1 T.8, opcion A).
    blender.exe -b --python tools/lib/blender/tento_v31_check_flag_throw.py -- <base.blend> [--glb <tento_v31.glb>]
    python tools/lib/blender/tento_v31_check_flag_throw.py <base.blend> [--glb x.glb]     (relanza Blender -b; var BLENDER = exe)
Una linea PASS/FAIL por criterio; sale 0 si todo pasa, 1 si algo falla. SOLO LECTURA: nunca guarda el .blend (abre y sale).
Criterios:
 C1 existe la accion `flag_throw` con fake user.
 C2 dura 16 f a 30 fps (rango de la accion: fin-inicio+1 == 16; escena a 30 fps).
 C3 marcador (pose_marker de la accion o marcador de escena) `release` en f7 (+-0) respecto al inicio del clip.
 C4 siguen las otras 12 acciones de la base (T-399b).
 C5 la mano DERECHA (RightHand) se acerca al carcaj (`quiver`) entre f0 y f4: se mide en world space la distancia de la punta
    del hueso de la mano (tail = palma/dedos) al SEGMENTO head-tail del hueso quiver, en f0..f4 de la accion. PASS si
    min <= UMBRAL_CARCAJ (0,30 m) y min < d(f0). Medido en idle_limp f0: 0,65-0,71 m (mano a un lado, carcaj en la espalda); a 0,30 m la mano
    esta ya sobre el carcaj (el carcaj mide ~0,5 m de largo y la holgura pedida a Paco es 3-10 cm del cuerpo).
 C6 (solo con --glb) el glb contiene la animacion `flag_throw`.
Blender 5.3: acciones por capas; para evaluar se asigna action y action_slot=slots[0]."""
import json, os, struct, subprocess, sys

UMBRAL_CARCAJ = 0.30
FRAMES_CLIP, FPS, RELEASE_F = 16, 30, 7
BASE_12 = ["idle_limp", "walk_limp", "walk_limp_slow", "cine_lying", "probe", "flag", "flag_v5", "unflag", "victory", "victory_loop", "defeat", "defeat_loop"]
HAND, QUIVER, RIG = "RightHand", "quiver", "Tento_rig"


def glb_anims(p):
    with open(p, "rb") as f:
        f.read(12)
        n, _ = struct.unpack("<I4s", f.read(8))
        return [a.get("name") for a in json.loads(f.read(n)).get("animations", [])]


def seg_dist(p, a, b):
    ab = b - a
    t = 0.0 if ab.length_squared == 0 else max(0.0, min(1.0, (p - a).dot(ab) / ab.length_squared))
    return (p - (a + ab * t)).length


def run(blend, glb):
    import bpy
    res = []

    def add(ok, name, msg):
        res.append(ok)
        print("%s C%d %s: %s" % ("PASS" if ok else "FAIL", len(res), name, msg))
    if blend and os.path.abspath(blend) != os.path.abspath(bpy.data.filepath or ""):
        bpy.ops.wm.open_mainfile(filepath=blend)
    acts = bpy.data.actions
    a = acts.get("flag_throw")
    add(a is not None and a.use_fake_user, "accion flag_throw con fake user",
        "no existe" if a is None else "fake_user=%s" % a.use_fake_user)
    fps = bpy.context.scene.render.fps
    if a is not None:
        fr = a.frame_range
        n = int(round(fr[1] - fr[0])) + 1
        add(n == FRAMES_CLIP and fps == FPS, "16 f a 30 fps", "rango %g-%g = %d f, escena %d fps" % (fr[0], fr[1], n, fps))
        ms = [(m.name, m.frame) for m in a.pose_markers] + [(m.name, m.frame) for m in bpy.context.scene.timeline_markers]
        rel = [f for nm, f in ms if nm == "release"]
        ok = bool(rel) and any(int(f) - int(fr[0]) == RELEASE_F for f in rel)
        add(ok, "marcador release en f7", "marcadores %s (inicio clip f%g)" % (ms, fr[0]))
    else:
        add(False, "16 f a 30 fps", "sin accion")
        add(False, "marcador release en f7", "sin accion")
    falta = [n for n in BASE_12 if n not in acts]
    add(not falta, "12 acciones de la base", "faltan %s" % falta if falta else "las 12 presentes")
    rig = bpy.data.objects.get(RIG)
    if a is None or rig is None or HAND not in rig.pose.bones or QUIVER not in rig.pose.bones:
        add(False, "mano derecha -> carcaj f0-f4", "sin accion o sin huesos %s/%s" % (HAND, QUIVER))
    else:
        ad = rig.animation_data or rig.animation_data_create()
        ad.action = a
        if a.slots:
            ad.action_slot = a.slots[0]
        f0 = int(a.frame_range[0])
        d = []
        for f in range(f0, f0 + 5):
            bpy.context.scene.frame_set(f)
            bpy.context.view_layer.update()
            M, pb = rig.matrix_world, rig.pose.bones
            d.append(seg_dist(M @ pb[HAND].tail, M @ pb[QUIVER].head, M @ pb[QUIVER].tail))
        mn = min(d)
        add(mn <= UMBRAL_CARCAJ and mn < d[0], "mano derecha -> carcaj f0-f4",
            "dist por frame %s, min %.3f m (umbral <= %.2f y < f0)" % ([round(x, 3) for x in d], mn, UMBRAL_CARCAJ))
    if glb:
        try:
            an = glb_anims(glb)
            add("flag_throw" in an, "glb con flag_throw", "%d animaciones: %s" % (len(an), sorted(an)))
        except Exception as e:
            add(False, "glb con flag_throw", "no se pudo leer %s: %s" % (glb, e))
    print("RESULT", "PASS" if all(res) else "FAIL", "%d/%d" % (sum(res), len(res)))
    return 0 if all(res) else 1


def parse(argv):
    glb = argv[argv.index("--glb") + 1] if "--glb" in argv else None
    pos = [x for i, x in enumerate(argv) if not x.startswith("--") and (i == 0 or argv[i - 1] != "--glb")]
    return (pos[0] if pos else None), glb


if __name__ == "__main__":
    try:
        import bpy  # noqa: F401
    except ImportError:
        blend, glb = parse(sys.argv[1:])
        exe = os.environ.get("BLENDER", "C:/Program Files/Blender Foundation/Blender 5.3/blender.exe")
        cmd = [exe, "-b", blend, "--python", os.path.abspath(__file__), "--"] + [os.path.abspath(blend)] + (["--glb", os.path.abspath(glb)] if glb else [])
        out = subprocess.run(cmd, capture_output=True, text=True)
        print("\n".join(l for l in out.stdout.splitlines() if l.split(" ")[0] in ("PASS", "FAIL", "RESULT") or "Error" in l))
        sys.exit(out.returncode)
    blend, glb = parse(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
    sys.exit(run(blend, glb))
