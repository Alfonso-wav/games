"""tento_v31_save_base.py - T-399b (Miriam): guarda un .blend COMPLETO de Tento v31 (33 huesos + los 12 clips) para animar encima.
    blender.exe -b <08_skin.blend del build> --python tools/lib/blender/tento_v31_save_base.py -- --out <base.blend>
El 08_skin del build solo trae 9 acciones: idle_limp, walk_limp y walk_limp_slow las crea export_tento_v31.py al exportar. Este script
ejecuta esa misma construccion (sin exportar) y guarda con fake user en todas las acciones. No toca ningun .blend de arte original."""
import sys
import bpy

A = sys.argv[sys.argv.index("--") + 1:]
out = A[A.index("--out") + 1]
sys.argv = ["blender", "--", "--real", "--cine-lying", "--force"]
g = {"__name__": "__tento_exp__", "__file__": "./tools/lib/blender/export_tento_v31.py"}
exec(compile(open(g["__file__"], encoding="utf-8").read(), g["__file__"], "exec"), g)
rc = g["main"](["--real", "--cine-lying", "--force"])      # sin --export: construye acciones y no escribe glb
if rc != 0:
    print("SAVEBASE_FAIL rc", rc); sys.exit(4)
for a in bpy.data.actions:
    a.use_fake_user = True
bpy.context.scene.render.fps = 30
bpy.ops.wm.save_as_mainfile(filepath=out)
r = bpy.data.objects["Tento_rig"]
print("SAVEBASE_OK bones", len(r.data.bones), "actions", len(bpy.data.actions), sorted(a.name for a in bpy.data.actions))
