"""T-572 (Paco): renderiza los paneles de la hoja de contacto de defeat/defeat_loop. Sin interfaz."""
import sys, os
sys.path.insert(0, "./art/source/3d/characters/_scripts")
from t572_lib import *
TMP = os.environ.get("TEMP", "C:/Users/usuario/AppData/Local/Temp")
RES = 720
render_setup(RES)
g = bpy.data.objects["A3ground"]
g.material_slots[0].material.node_tree.nodes["Principled BSDF"].inputs[0].default_value = (0.05, 0.045, 0.04, 1)
sun = bpy.data.objects["A3sun"]; sun.data.energy = 6
sun.rotation_euler = (math.radians(70), 0, math.radians(-105))   # luz lateral rasante
bpy.data.worlds[0].node_tree.nodes["Background"].inputs[1].default_value = 0.35
panels = [
  ("p1_f00", "defeat", 0,  (2.8, -3.6, 1.6), (0, 0.0, 0.55), 50),
  ("p2_f10", "defeat", 10, (-1.9, -2.3, 2.7), (0.1, -0.3, 0.1), 40),
  ("p3_f14", "defeat", 14, (-1.9, -2.3, 2.7), (0.1, -0.3, 0.1), 40),
  ("p4_loop30", "defeat_loop", 30, (1.9, -2.3, 2.7), (0.1, -0.3, 0.1), 40),
  ("p5_f14_head", "defeat", 14, None, None, 70),
  ("p7_f14_top", "defeat", 14, (0.01, -0.4, 4.2), (0.0, -0.4, 0.0), 50),
  ("p6_f14_back", "defeat", 14, (0.3, 1.7, 1.7), (0.1, -0.1, 0.1), 45),
]
for nm, act, f, eye, tgt, lens in panels:
    set_action(act); bpy.context.scene.frame_set(f); upd()
    if eye is None:
        vs = verts_world(bpy.data.objects["Tento_whiskers"])
        cx = sum(v.x for v in vs) / len(vs); cy = sum(v.y for v in vs) / len(vs)
        tgt = (cx, cy, 0.05); eye = (cx + 0.5, cy - 1.0, 0.8)
        print("S whisk centre", round(cx, 2), round(cy, 2))
    shot(f"{TMP}/t572_sheet_{nm}.png", eye, tgt, lens=lens, res=RES)
    print("S ok", nm)
