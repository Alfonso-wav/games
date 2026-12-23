"""T-625.1 (copia de T626_export): reexporta tento_v31.glb (armature + Tento_game + Tento_fur_cards) con las 14 acciones.
Uso: blender -b <blend> --python tento_T626_export.py -- [--out ruta.glb]
No guarda el .blend."""
import sys, json
import bpy
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
GLB = "./game/assets/models/characters/tento_v31.glb"
exec(open("./tools/lib/blender/export_rig_glb.py", encoding="utf-8").read())
clips = {"cine_lying": ("cine_lying", 0, 60), "defeat": ("defeat", 0, 15), "defeat_loop": ("defeat_loop", 0, 60),
         "flag": ("flag", 0, 12), "flag_throw": ("flag_throw", 0, 15), "flag_v5": ("flag_v5", 0, 12),
         "idle_limp": ("idle_limp", 0, 108), "probe": ("probe", 0, 12), "unflag": ("unflag", 0, 15),
         "victory": ("victory", 0, 36), "victory_loop": ("victory_loop", 0, 60), "walk_limp": ("walk_limp", 0, 20),
         "walk_limp_slow": ("walk_limp_slow", 0, 30), "settle": ("settle", 0, 6)}
out = ARGS[ARGS.index("--out") + 1] if "--out" in ARGS else GLB
r = export_rig(out, clips, only_types=("ARMATURE", "MESH"))
print("T626 EXPORT", json.dumps(r))
