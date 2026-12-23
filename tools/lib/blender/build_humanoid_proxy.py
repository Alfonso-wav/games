"""Genera el esqueleto proxy provisional (T-021.E3) y lo mide con anim_metrics.py. Reentrante.

    blender.exe -b --python tools/lib/blender/build_humanoid_proxy.py -- [--out art/source/3d/_proxy] [--glb]

Crea desde cero (escena vacia): rig_humanoid_game.build_rig("proxy") + add_walk_test (clip walk_test,
30 fps, ciclo cerrado), guarda humanoid_proxy.blend (+ humanoid_proxy.glb con --glb) y escribe
humanoid_proxy_metrics.json con Q1/Q2/Q4/Q5 del andar (la raiz avanza en -Y a speed_mps).
Es un PROXY provisional: sirve para probar BoneMap, retarget y metricas hasta que exista el rig definitivo.
"""
import os
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, HERE)
import anim_metrics as am  # noqa: E402

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
out_dir = argv[argv.index("--out") + 1] if "--out" in argv else os.path.join(REPO, "art", "source", "3d", "_proxy")
os.makedirs(out_dir, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
ns = {"__name__": "rig_humanoid_game"}
with open(os.path.join(HERE, "rig_humanoid_game.py"), encoding="utf-8") as f:
    exec(compile(f.read(), "rig_humanoid_game.py", "exec"), ns)

rig = ns["build_rig"]("proxy", naming="humanoid")
walk = ns["add_walk_test"](rig)
nm = rig["names"]

m = am.AnimMetrics([], 120.0)
m.sample_action(rig["armature"], walk["action"], root_velocity=(0.0, -walk["speed_mps"], 0.0))
cfg = {"feet": [nm["foot.L"], nm["foot.R"]], "hips": nm["hips"],
       "loop_bones": [nm["hips"], nm["foot.L"], nm["foot.R"]]}
m.save_json(os.path.join(out_dir, "humanoid_proxy_metrics.json"), cfg)
data = m.analyze(cfg)
print("PROXY metricas: pass=%s Q1=%s Q2=%s Q4=%s Q5=%s" % (
    data["pass"], data["q1_foot_skate"].get("pass"), data["q2_speed_error"].get("pass"),
    data["q4_hip_curve"].get("pass"), data["q5_loop_continuity"].get("pass")))
print(m.to_json(cfg))

rig["armature"].animation_data.action = walk["action"]
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out_dir, "humanoid_proxy.blend"), compress=True)
if "--glb" in argv:
    ns["export_glb"]([rig["armature"], rig["mesh"]], os.path.join(out_dir, "humanoid_proxy.glb"))
print("PROXY guardado en", out_dir, "huesos:", len(rig["armature"].pose.bones))
