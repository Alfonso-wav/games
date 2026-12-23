# T-174d - retoque de peso de walk y run de Orox v2 (notas de Carla, T-174b). 30 fps, bucle exacto. idle, eye_test, walk_test NO se tocan.
# Reutiliza orox_block_clips_t165b.py como T-174a (exec hasta el bloque principal) y envuelve pose_frame para sumar una curva de root Z
# (via P["drop"]) y, en run, levantar la elevacion del pie libre (P["lift"]). Los pies siguen siendo objetivos en el mundo: el cambio
# de root no los mueve (patinaje 0) siempre que el solver alcance (residuo en el json).
#   walk: root Z = -1 cm en contactos (f0, f8), +1 cm en pasos (f4, f12):  dz = -0.01 cos(4 pi phi)
#   run : root Z = +2,5 cm en f3 y f9 (0 en f0/f6):                         dz = 0.0125 (1 - cos(4 pi phi))
#         pie libre +2 cm en f3 y f9: lift += 0.02 / sin(pi * u) con u = fraccion de vuelo del pie en f3/f9 (fase 0,75 -> u = 7/12)
# Blender SIN interfaz (L-077):
#   blender.exe -b art/source/3d/characters/orox_v2.blend --python art/source/3d/characters/_scripts/orox_v2_clips_t174d.py
# Copia orox_v2_pre_T174d.blend (si no existe), mide ANTES (acciones actuales) y DESPUES, guarda orox_v2.blend y el json de alturas.
import bpy, os, shutil, json, math

DIR = r"./art/source/3d/characters"
SRC = DIR + "/_scripts/orox_block_clips_t165b.py"
BLEND = DIR + "/orox_v2.blend"
BAK = DIR + "/orox_v2_pre_T174d.blend"
OUTJ = r"./art/source/3d/_previews/T-174d_orox_v2_heights.json"

if os.path.abspath(bpy.data.filepath).replace("\\", "/").lower() != BLEND.lower():
    raise SystemExit("abrir orox_v2.blend: " + bpy.data.filepath)
if not os.path.exists(BAK):
    shutil.copy2(BLEND, BAK)
    print("BACKUP", BAK)

code = open(SRC, encoding="utf-8").read()
exec(code.split('if __name__ == "__main__" or True:')[0])

assert len(B) == 36, len(B)
KEEP = sorted(a.name for a in bpy.data.actions if a.name in ("idle", "eye_test", "walk_test"))
assert KEEP == ["eye_test", "idle", "walk_test"], KEEP
sc = bpy.context.scene
body = bpy.data.objects["Orox_body"]
vg = {g.name: g.index for g in body.vertex_groups}
footv = {s: [v.index for v in body.data.vertices if any(g.group in (vg[f"foot_{s}"], vg[f"toe_{s}"]) and g.weight > 0.5 for g in v.groups)] for s in "LR"}
CONTACTS = {"walk": {"L": 0, "R": 8}, "run": {"L": 0, "R": 6}}

def foot_minz(s):
    dg = bpy.context.evaluated_depsgraph_get()
    ev = body.evaluated_get(dg); me = ev.to_mesh()
    z = min((body.matrix_world @ me.vertices[i].co).z for i in footv[s])
    ev.to_mesh_clear(); return z

def per_frame(n):
    """Alturas por frame (mm) con la accion evaluada de verdad: root (hips), bola y vertice mas bajo de cada pie."""
    arm.animation_data.action = bpy.data.actions[n]
    N = GAITS[n]["N"]; duty = GAITS[n]["duty"]; rows = []
    for f in range(N + 1):
        sc.frame_set(f)
        row = {"f": f, "root_z_mm": round((arm.matrix_world @ arm.pose.bones["hips"].head).z * 1000, 2)}
        for s, off in (("L", 0.0), ("R", 0.5)):
            row[f"ball_z_mm_{s}"] = round((arm.matrix_world @ arm.pose.bones[f"toe_{s}"].head).z * 1000, 2)
            row[f"foot_minz_mm_{s}"] = round(foot_minz(s) * 1000, 2)
            row[f"swing_{s}"] = bool(((f % N) / N + off) % 1.0 >= duty - 1e-9)
        row["_q"] = {b: arm.pose.bones[b].rotation_quaternion.copy() for b in ("thigh_L", "thigh_R", "shin_L", "shin_R", "foot_L", "foot_R")}
        rows.append(row)
    return rows

def max_leg_step_deg(rows):
    """Mayor salto angular entre frames consecutivos en muslo/pierna/pie (detecta una solucion del solver que salte de rama)."""
    m = 0.0
    for a, b in zip(rows[:-1], rows[1:]):
        for k in a["_q"]: m = max(m, math.degrees(a["_q"][k].rotation_difference(b["_q"][k]).angle))
    return round(m, 2)

before = {n: per_frame(n) for n in ("walk", "run")}

# --- envoltorio de pose_frame (make_clip lo busca como global)
_pose_frame_orig = pose_frame
RUN_U = (0.75 - 0.40) / 0.60             # fraccion de vuelo del pie libre en f3 y f9: fase 0,75 (f3 R, f9 L), duty run .40
def pose_frame(P, phi, guess):
    P2 = dict(P)
    if P["N"] == 16:                      # walk
        P2["drop"] = P["drop"] - 0.010 * math.cos(4 * math.pi * phi)
    elif P["N"] == 12:                    # run
        P2["drop"] = P["drop"] + 0.0125 * (1 - math.cos(4 * math.pi * phi))
        P2["lift"] = P["lift"] + 0.020 / math.sin(math.pi * RUN_U)
    best = None
    # el solver de Newton puede quedarse en un minimo local segun la semilla (run f2 con el pie mas alto: 28 mm); se reintenta con otras semillas
    for g0 in (guess, {s: [0, 0, 0] for s in "LR"}, {s: [0.5 * v for v in guess[s]] for s in "LR"}, {s: [1.5 * v for v in guess[s]] for s in "LR"}):
        out = _pose_frame_orig(P2, phi, g0)
        if best is None or out[3] < best[3]: best = out
        if out[3] < 1e-5: break
    return best

arm.animation_data_create(); arm.animation_data.action = None
for n in ("walk", "run"):
    bpy.data.actions.remove(bpy.data.actions[n])
report = {}
for n in ("walk", "run"):
    P = GAITS[n]
    act, w = make_clip(n, P, P["N"])
    act.use_fake_user = True
    report[n] = {"residual_mm": round(w * 1000, 3), "N": P["N"], "cycle_s": round(P["N"] / FPS, 3),
                 "formula_v": round(2 * P["sh"] / (P["duty"] * P["N"] / FPS), 3)}
    report[n].update(measure(act, P["N"], P))
after = {n: per_frame(n) for n in ("walk", "run")}

for n in ("walk", "run"):
    rows = after[n]; N = GAITS[n]["N"]
    rep = report[n]
    rep["max_leg_step_deg_before"] = max_leg_step_deg(before[n]); rep["max_leg_step_deg_after"] = max_leg_step_deg(rows)
    rep["loop_seam_mm"] = round(abs(rows[0]["root_z_mm"] - rows[N]["root_z_mm"]), 4)
    rep["root_dz_vs_before_mm"] = [round(a["root_z_mm"] - b["root_z_mm"], 2) for a, b in zip(rows, before[n])]
    rep["root_step_max_mm"] = round(max(abs(rows[i + 1]["root_z_mm"] - rows[i]["root_z_mm"]) for i in range(N)), 2)
    rep["foot_min_z_mm_overall"] = {s: round(min(r[f"foot_minz_mm_{s}"] for r in rows), 2) for s in "LR"}
    rep["foot_min_z_mm_at_contact"] = {s: rows[CONTACTS[n][s]][f"foot_minz_mm_{s}"] for s in "LR"}
    rep["contact_frames"] = CONTACTS[n]
    rep["ball_z_mm_at_contact"] = {s: round(rows[CONTACTS[n][s]][f"ball_z_mm_{s}"] - H[f"toe_{s}"].z * 1000, 2) for s in "LR"}

arm.animation_data.action = bpy.data.actions["idle"]
sc.frame_start, sc.frame_end = 0, 90
sc.frame_set(0)
assert len(arm.data.bones) == 36
report["actions"] = sorted(a.name for a in bpy.data.actions)
report["kept_untouched"] = KEEP
os.makedirs(os.path.dirname(OUTJ), exist_ok=True)
clean = lambda d: {n: [{k: v for k, v in r.items() if k != "_q"} for r in rows] for n, rows in d.items()}
json.dump({"task": "T-174d", "before": clean(before), "after": clean(after), "report": report}, open(OUTJ, "w", encoding="utf-8", newline="\n"), indent=1)
print("REPORT", json.dumps(report))
bpy.ops.wm.save_mainfile()
print("SAVED", BLEND)
