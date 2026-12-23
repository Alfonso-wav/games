"""T-117 (Yumiko): arregla los pesos del hombro (sobre todo el derecho) de Tento_game, el traje.

Bug medido en tento_v31.glb: en el hombro derecho la hombrera lateral (x -0.37..-0.20, altura 0.93..1.12) llevaba
peso 0.5-0.6 a Head (el cuello/cabeza casi no rotan en walk, el brazo derecho con la vara gira 37-65 deg) y habia
vertices al 100 % de Head pegados (17 mm en reposo) a vertices al 87 % de RightUpperArm: al caminar se separaban
hasta 12 cm (87 pares > 15 mm en R frente a 26 en L). El izquierdo tiene Head 0.2 en esa zona.

Receta (identica en los dos lados, mismo criterio):
 1. el peso de Head/snout/Neck decae con la distancia lateral al eje de la cabeza (|x| 0.12..0.24) por debajo de z 1.12
    (vuelve a 1 hacia z 1.20, para no tocar la cabeza); lo liberado va a UpperArm/Chest (mas brazo cuanto mas lateral);
 2. 30 pasadas de suavizado de pesos por las aristas de la malla en una zona mas ancha (|x| 0.04..0.12, rampa suave): quita las grietas entre cabeza y hombro;
 3. maximo 4 influencias y normalizado.
No toca grupos fur_*; solo grupos de hueso deform.

Uso:  blender -b <rig.blend> --python T117_shoulder_weights.py -- <salida.blend> [--report-only]
"""
import sys
import bpy
import numpy as np

args = sys.argv[sys.argv.index("--") + 1:]
OUT = args[0]
REPORT_ONLY = "--report-only" in args

o = bpy.data.objects["Tento_game"]
rig = next(x for x in bpy.data.objects if x.type == "ARMATURE")
bones = {b.name for b in rig.data.bones if b.use_deform}
vg_name = {g.index: g.name for g in o.vertex_groups}
vg_by_name = {g.name: g for g in o.vertex_groups}
HEADS = ("Head", "snout", "Neck")


def sstep(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


mw = o.matrix_world
me = o.data
P = [mw @ v.co for v in me.vertices]
W = []
for v in me.vertices:
    W.append({vg_name[g.group]: g.weight for g in v.groups if vg_name[g.group] in bones and g.weight > 1e-5})
orig = [dict(w) for w in W]


def arm_w(d, side):
    return sum(w for n, w in d.items() if n.startswith(side) and ("Arm" in n or "Hand" in n))


def head_w(d):
    return sum(w for n, w in d.items() if n in HEADS)


def zone_stats(label):
    out = {}
    for side, sg in (("Right", -1), ("Left", 1)):
        sel = [i for i, p in enumerate(P) if p.x * sg > 0.2 and 0.85 < p.z < 1.15]
        out[side] = (len(sel), "arm %.2f" % np.mean([arm_w(W[i], side) for i in sel]), "head %.2f" % np.mean([head_w(W[i]) for i in sel]))
    print("STATS", label, out, flush=True)


def zone_f(p, lat0=0.12, lat1=0.24):
    ax = abs(p.x)
    lat = sstep((ax - lat0) / (lat1 - lat0))
    vert = 1.0 - sstep((p.z - 1.12) / 0.08)
    low = sstep((p.z - 0.70) / 0.10)
    return lat * vert * low


zone_stats("antes")
# 1. reparto del peso de cabeza
for i, p in enumerate(P):
    if abs(p.x) < 0.10:
        continue
    f = zone_f(p)
    if f <= 0.002:
        continue
    side = "Right" if p.x < 0 else "Left"
    w = W[i]
    freed = 0.0
    for n in HEADS:
        if n in w:
            d = w[n] * f
            w[n] -= d
            freed += d
    if freed > 0:
        u = 0.35 + 0.65 * sstep((abs(p.x) - 0.14) / 0.12)
        w[side + "UpperArm"] = w.get(side + "UpperArm", 0.0) + freed * u
        w["Chest"] = w.get("Chest", 0.0) + freed * (1 - u)

# 2. suavizado por aristas (solo vertices de la zona)
nbr = [[] for _ in me.vertices]
for e in me.edges:
    a, b = e.vertices
    nbr[a].append(b)
    nbr[b].append(a)
NPASS = 30
for it in range(NPASS):
    new = [dict(w) for w in W]
    for i, p in enumerate(P):
        if abs(p.x) < 0.04 or not nbr[i]:
            continue
        f = zone_f(p, 0.04, 0.12)
        if f <= 0.002:
            continue
        k = 0.5 * f
        acc = {}
        for j in nbr[i]:
            for n, w in W[j].items():
                acc[n] = acc.get(n, 0.0) + w / len(nbr[i])
        res = {}
        for n in set(W[i]) | set(acc):
            res[n] = (1 - k) * W[i].get(n, 0.0) + k * acc.get(n, 0.0)
        new[i] = res
    W = new

# 3. top 4 + normalizar
changed = []
for i in range(len(W)):
    if abs(P[i].x) < 0.04 or zone_f(P[i], 0.04, 0.12) <= 0.002:
        W[i] = orig[i]  # fuera de la zona no se toca nada
        continue
    top = sorted(((n, w) for n, w in W[i].items() if w > 0.01), key=lambda kv: -kv[1])[:4]
    s = sum(w for _, w in top)
    W[i] = {n: w / s for n, w in top}
    if sum(abs(W[i].get(n, 0) - orig[i].get(n, 0)) for n in set(W[i]) | set(orig[i])) > 1e-4:
        changed.append(i)
print("CHANGED verts", len(changed), flush=True)
zone_stats("despues")
if not REPORT_ONLY:
    for i in changed:
        v = me.vertices[i]
        present = {vg_name[g.group] for g in v.groups}
        for n in bones:
            g = vg_by_name.get(n)
            if g is None:
                continue
            if n in W[i]:
                g.add([i], W[i][n], "REPLACE")
            elif n in present:
                g.remove([i])
    bpy.ops.wm.save_as_mainfile(filepath=OUT)
    print("SAVED", OUT)
