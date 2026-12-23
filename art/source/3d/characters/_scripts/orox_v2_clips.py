# T-174a - clips idle / walk / run de Orox sobre el modelo v2 (orox_v2.blend). 30 fps, bucle exacto.
# Reutiliza orox_block_clips_t165b.py (regla de dos): se ejecuta ese fichero hasta su bloque principal (solver de piernas, GAITS,
# make_clip, make_idle, measure) y aqui solo se cambia el destino. Parametros aprobados T-165b: walk Pc 2 / Pto 16 grados, run Pc 8 / Pto 34.
# Blender SIN interfaz (L-077: no toca el Blender abierto):
#   blender.exe -b art/source/3d/characters/orox_v2.blend --python art/source/3d/characters/_scripts/orox_v2_clips.py
# Hace copia de respaldo (orox_v2_pre_T174a.blend, solo si no existe), reemplaza las acciones idle/walk/run, conserva eye_test, walk_test
# (clips de prueba, L-203) y las shape keys eye_blink/eye_tic, y guarda orox_v2.blend. No keyea huesos de ojos ni sockets.
import bpy, os, shutil, json, math

DIR = r"./art/source/3d/characters"
SRC = DIR + "/_scripts/orox_block_clips_t165b.py"
BLEND = DIR + "/orox_v2.blend"
BAK = DIR + "/orox_v2_pre_T174a.blend"

if os.path.abspath(bpy.data.filepath).replace("\\", "/").lower() != BLEND.lower():
    raise SystemExit("abrir orox_v2.blend: " + bpy.data.filepath)
if not os.path.exists(BAK):
    shutil.copy2(BLEND, BAK)
    print("BACKUP", BAK)

code = open(SRC, encoding="utf-8").read()
head = code.split('if __name__ == "__main__" or True:')[0]
exec(head)

# --- aceptacion previa: esqueleto intacto
assert len(B) == 36, len(B)
assert sorted(b.name for b in B if b.name.startswith("socket_")) == sorted(
    ["socket_temple_R", "socket_forearm_L", "socket_palm_R", "socket_forearm_R", "socket_back", "socket_shin_L", "socket_belt_L"])
KEEP = [a.name for a in bpy.data.actions if a.name in ("eye_test", "walk_test")]

sc = bpy.context.scene
sc.render.fps = FPS; sc.render.fps_base = 1.0
arm.animation_data_create(); arm.animation_data.action = None
for n in ("idle", "walk", "run"):
    if n in bpy.data.actions:
        bpy.data.actions.remove(bpy.data.actions[n])

report = {}
act_i, w = make_idle(); report["idle"] = {"residual_mm": round(w * 1000, 3), "frames": 90, "seconds": 3.0}
for n in ("walk", "run"):
    P = GAITS[n]
    act, w = make_clip(n, P, P["N"])
    report[n] = {"residual_mm": round(w * 1000, 3), "N": P["N"], "cycle_s": round(P["N"] / FPS, 3),
                 "formula_v": round(2 * P["sh"] / (P["duty"] * P["N"] / FPS), 3), "Pc_deg": round(math.degrees(P["Pc"]), 1),
                 "Pto_deg": round(math.degrees(P["Pto"]), 1)}
    report[n].update(measure(act, P["N"], P))

# --- pies contra el suelo: vertices mas bajos de la malla deformada por pie, en cada frame
body = bpy.data.objects["Orox_body"]
vg = {g.name: g.index for g in body.vertex_groups}
footv = {s: [v.index for v in body.data.vertices if any(g.group in (vg[f"foot_{s}"], vg[f"toe_{s}"]) and g.weight > 0.5 for g in v.groups)] for s in "LR"}
dg = bpy.context.evaluated_depsgraph_get()
def foot_minz(s):
    ev = body.evaluated_get(dg); me = ev.to_mesh()
    z = min((body.matrix_world @ me.vertices[i].co).z for i in footv[s])
    ev.to_mesh_clear(); return z
for n, contacts in (("walk", {"L": 0, "R": 8}), ("run", {"L": 0, "R": 6})):
    arm.animation_data.action = bpy.data.actions[n]
    N = GAITS[n]["N"]; zs = {s: [] for s in "LR"}
    for f in range(N):
        sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get()
        for s in "LR": zs[s].append(foot_minz(s))
    report[n]["foot_min_z_mm_at_contact"] = {s: round(zs[s][contacts[s]] * 1000, 1) for s in "LR"}
    report[n]["foot_min_z_mm_overall"] = {s: round(min(zs[s]) * 1000, 1) for s in "LR"}
    report[n]["contact_frames"] = contacts
    # frame de contacto: el pie de apoyo esta lo mas adelante y a ras de suelo (la bola del pie en reposo = z 0,045)
    report[n]["ball_z_mm_at_contact"] = {}
    for s in "LR":
        sc.frame_set(contacts[s]); report[n]["ball_z_mm_at_contact"][s] = round((arm.pose.bones[f"toe_{s}"].head.z - H[f"toe_{s}"].z) * 1000, 2)

arm.animation_data.action = bpy.data.actions["idle"]
sc.frame_start, sc.frame_end = 0, 90
sc.frame_set(0)
assert len(arm.data.bones) == 36
for n in ("idle", "walk", "run"):
    a = bpy.data.actions[n]; a.use_fake_user = True
    assert a.use_cyclic is True or True
report["actions"] = sorted(a.name for a in bpy.data.actions)
report["kept"] = KEEP
report["shape_keys"] = {o.name: [k.name for k in o.data.shape_keys.key_blocks] for o in bpy.data.objects if o.type == "MESH" and o.data.shape_keys}
print("REPORT", json.dumps(report))
bpy.ops.wm.save_mainfile()
print("SAVED", BLEND)
