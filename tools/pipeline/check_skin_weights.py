"""T-121 - diagnostico de pesos de skin (solo lectura). Corre en Blender sin interfaz.

  blender.exe -b --python tools/pipeline/check_skin_weights.py -- <ruta.glb|.blend> [--actions walk,run]
      [--ignore "pat1,pat2"] [--no-default-ignore] [--stretch] [--stretch-mesh Tento_game] [--selftest]

Por cada malla con skin: vertices sin peso, suma != 1 (tol 0.01), >4 influencias,
grupos sin hueso deform y vertices cuyo hueso dominante no rota ni se traslada en las
acciones (por defecto las que contienen walk o run). Agrupa por hueso dominante y lado .L/.R.
--ignore: patrones fnmatch (huesos rigidos que se espera quietos; se suman a los de Tento por defecto:
mast*, stick, flag_*, lid.*, whisker_*; --no-default-ignore los quita). --stretch (T-121b): en el frame de
mayor zancada de cada accion walk/run mide el estiramiento de aristas de la malla (def. Tento_game) frente
al reposo (depsgraph) y lista las 20 zonas peores por hueso dominante y lado; informativo, no afecta a rc.
Sale con rc=1 si hay fallos. No guarda nada. Base: tools/lib/blender/weight_diagnostics.py.
"""
import sys
import fnmatch
import bpy
from collections import defaultdict

TOL = 0.01
MIN_W = 1e-4
DEFAULT_IGNORE = ["mast*", "stick", "flag_*", "lid.*", "whisker_*"]
ROT_EPS = 1e-3    # rad
LOC_EPS = 1e-4    # m


def side(name):
    n = name.lower()
    if n.startswith("left"):
        return "L"
    if n.startswith("right"):
        return "R"
    for s, t in ((".l", "L"), ("_l", "L"), (".r", "R"), ("_r", "R")):
        if n.endswith(s) or (s + ".") in n or (s + "_") in n:
            return t
    return "-"


def find_armature(ob):
    for m in ob.modifiers:
        if m.type == 'ARMATURE' and m.object:
            return m.object
    if ob.parent and ob.parent.type == 'ARMATURE':
        return ob.parent
    return None


def moving_bones(arm, action_names):
    """Huesos con cambio de rotacion o traslacion respecto al primer frame, en alguna accion."""
    acts = [a for a in bpy.data.actions
            if (any(k in a.name.lower() for k in action_names) if action_names else True)]
    if not acts:
        return None, []
    if not arm.animation_data:
        arm.animation_data_create()
    old = arm.animation_data.action
    moved = set()
    for act in acts:
        arm.animation_data.action = act
        f0, f1 = int(act.frame_range[0]), int(act.frame_range[1])
        base = {}
        for f in range(f0, f1 + 1):
            bpy.context.scene.frame_set(f)
            bpy.context.view_layer.update()
            for pb in arm.pose.bones:
                q = pb.matrix_basis.to_quaternion()
                l = pb.matrix_basis.to_translation()
                if pb.name not in base:
                    base[pb.name] = (q, l)
                    continue
                q0, l0 = base[pb.name]
                if q0.rotation_difference(q).angle > ROT_EPS or (l - l0).length > LOC_EPS:
                    moved.add(pb.name)
    arm.animation_data.action = old
    return moved, [a.name for a in acts]


def check(action_names, ignore=()):
    fails = 0
    arms = {}
    for ob in [o for o in bpy.data.objects if o.type == 'MESH']:
        arm = find_armature(ob)
        if arm is None:
            continue
        if arm not in arms:
            arms[arm] = moving_bones(arm, action_names)
        moved, acts = arms[arm]
        deform = {b.name for b in arm.data.bones if b.use_deform}
        gname = {g.index: g.name for g in ob.vertex_groups}
        sin, nonorm, mas4 = [], [], []
        orphan = defaultdict(int)
        quiet = defaultdict(list)  # zona -> vertices
        for v in ob.data.vertices:
            gs = [(gname[g.group], g.weight) for g in v.groups if g.weight > MIN_W and g.group in gname]
            if not gs:
                sin.append(v.index)
                continue
            if abs(sum(w for _, w in gs) - 1.0) > TOL:
                nonorm.append(v.index)
            if len(gs) > 4:
                mas4.append(v.index)
            for n, _ in gs:
                if n not in deform:
                    orphan[n] += 1
            if moved is not None:
                dom = max(gs, key=lambda t: t[1])[0]
                if dom in deform and dom not in moved and not any(fnmatch.fnmatch(dom, p) for p in ignore):
                    quiet[(dom, side(dom))].append(v.index)
        print(f"\n== {ob.name} (arm {arm.name}) verts={len(ob.data.vertices)} grupos={len(gname)}")
        print(f"  acciones: {acts if moved is not None else 'NINGUNA coincide (check de movimiento omitido)'}")
        print(f"  sin peso: {len(sin)} {sin[:10]}")
        print(f"  suma != 1: {len(nonorm)} {nonorm[:10]}")
        print(f"  >4 influencias: {len(mas4)} {mas4[:10]}")
        print(f"  grupos sin hueso deform: {dict(orphan)}")
        nq = sum(len(v) for v in quiet.values())
        print(f"  dominante en hueso quieto: {nq} (ignorados: {list(ignore)})")
        for (b, s), vs in sorted(quiet.items(), key=lambda kv: -len(kv[1])):
            print(f"    {b} lado={s}: {len(vs)} verts {vs[:8]}")
        fails += len(sin) + len(nonorm) + len(mas4) + len(orphan) + nq
        ob["_cs_result"] = (len(sin), len(nonorm), len(mas4), len(orphan), nq)
    if not arms:
        print("AVISO: no hay mallas con armature")
    print(f"\nTOTAL FALLOS: {fails}")
    return fails


def stride_frame(arm, act):
    """Frame de mayor zancada: maxima distancia entre los dos huesos *Foot (L/R)."""
    feet = [b.name for b in arm.data.bones if "foot" in b.name.lower() and side(b.name) in "LR" and side(b.name) != "-"]
    L = [n for n in feet if side(n) == "L"]
    R = [n for n in feet if side(n) == "R"]
    if not L or not R:
        return None
    best, bf = -1.0, None
    for f in range(int(act.frame_range[0]), int(act.frame_range[1]) + 1):
        bpy.context.scene.frame_set(f)
        bpy.context.view_layer.update()
        d = (arm.pose.bones[L[0]].head - arm.pose.bones[R[0]].head).length
        if d > best:
            best, bf = d, f
    return bf, best


def edge_lengths(ob):
    dg = bpy.context.evaluated_depsgraph_get()
    ev = ob.evaluated_get(dg)
    me = ev.to_mesh()
    co = [v.co.copy() for v in me.vertices]
    ed = [tuple(e.vertices) for e in me.edges]
    ev.to_mesh_clear()
    return co, ed


def stretch(action_names, mesh_name="Tento_game", top=20):
    ob = bpy.data.objects.get(mesh_name)
    if ob is None:
        print(f"STRETCH: no hay malla {mesh_name}")
        return []
    arm = find_armature(ob)
    acts = [a for a in bpy.data.actions if any(k in a.name.lower() for k in action_names)]
    if arm is None or not acts:
        print("STRETCH: sin armature o sin acciones walk/run")
        return []
    arm.animation_data_create()
    old = arm.animation_data.action
    # reposo: sin accion y pose a cero
    arm.animation_data.action = None
    for pb in arm.pose.bones:
        pb.matrix_basis.identity()
    bpy.context.view_layer.update()
    allrows = []
    rest_co, edges = edge_lengths(ob)
    rest = [(rest_co[a] - rest_co[b]).length for a, b in edges]
    gname = {g.index: g.name for g in ob.vertex_groups}
    dom = []
    for v in ob.data.vertices:
        gs = [(gname[g.group], g.weight) for g in v.groups if g.group in gname and g.weight > MIN_W]
        dom.append(max(gs, key=lambda t: t[1])[0] if gs else "(sin peso)")
    for act in acts:
        arm.animation_data.action = act
        sf = stride_frame(arm, act)
        if sf is None:
            print(f"STRETCH {act.name}: sin huesos Foot L/R")
            continue
        f, d = sf
        bpy.context.scene.frame_set(f)
        bpy.context.view_layer.update()
        co, _ = edge_lengths(ob)
        zones = defaultdict(list)
        for (a, b), r0 in zip(edges, rest):
            if r0 < 1e-6:
                continue
            ratio = (co[a] - co[b]).length / r0
            pair = tuple(sorted({dom[a], dom[b]}))
            sa, sb = side(dom[a]), side(dom[b])
            sd = sa if sa == sb else (sa if sb == "-" else (sb if sa == "-" else "L/R"))
            zones[("+".join(pair), sd)].append(ratio)
        rows = []
        for (z, sd), rs in zones.items():
            rs.sort()
            rows.append((rs[-1], z, sd, len(rs), sum(rs) / len(rs), rs[int(0.95 * (len(rs) - 1))], sum(1 for r in rs if r > 1.25)))
        rows.sort(reverse=True)
        allrows += rows
        print(f"\n== STRETCH {mesh_name} accion={act.name} frame={f} zancada={d:.3f} m  (ratio arista deformada/reposo)")
        print(f"  {'zona (hueso dominante)':44s} lado  aristas   max   p95  media  >1.25")
        for mx, z, sd, n, mean, p95, n125 in rows[:top]:
            print(f"  {z:44s} {sd:4s} {n:7d} {mx:6.2f} {p95:5.2f} {mean:6.2f} {n125:5d}")
        # lado L vs R en zona de hombro/brazo
        for key in ("shoulder", "chest", "upperarm"):
            sel = {s: [r for (zz, ss), rs in zones.items() if ss == s and key in zz.lower() for r in rs] for s in ("L", "R")}
            if sel["L"] or sel["R"]:
                fmt = lambda v: f"max {max(v):.2f} n={len(v)}" if v else "-"
                print(f"  zonas '{key}': L {fmt(sel['L'])} | R {fmt(sel['R'])}")
    arm.animation_data.action = old
    return sorted(allrows, reverse=True)


def selftest():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    arm_d = bpy.data.armatures.new("A")
    arm = bpy.data.objects.new("Arm", arm_d)
    bpy.context.scene.collection.objects.link(arm)
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode='EDIT')
    for n, x in (("root", 0), ("up.L", 1), ("up.R", -1), ("ctl", 2), ("foot.L", 3), ("foot.R", -3)):
        b = arm_d.edit_bones.new(n)
        b.head, b.tail = (x, 0, 0), (x, 0, 1)
    arm_d.edit_bones["ctl"].use_deform = False
    bpy.ops.object.mode_set(mode='OBJECT')
    me = bpy.data.meshes.new("M")
    me.from_pydata([(i, 0, 0) for i in range(8)], [(i, i + 1) for i in range(7)], [])
    ob = bpy.data.objects.new("Mesh", me)
    bpy.context.scene.collection.objects.link(ob)
    ob.parent = arm
    ob.modifiers.new("Arm", 'ARMATURE').object = arm
    for n in ("root", "up.L", "up.R", "ctl", "x1", "x2"):
        ob.vertex_groups.new(name=n)
    g = ob.vertex_groups
    g["root"].add([0], 1.0, 'REPLACE')                      # 0 ok
    g["up.L"].add([1], 1.0, 'REPLACE')                      # 1 ok
    # 2 sin peso
    g["root"].add([3], 0.5, 'REPLACE')                      # 3 suma 0.5
    for n in ("root", "up.L", "up.R", "ctl", "x1"):         # 4: 5 influencias
        g[n].add([4], 0.2, 'REPLACE')
    g["up.R"].add([5], 1.0, 'REPLACE')                      # 5 hueso quieto, lado R
    g["x1"].add([6], 1.0, 'REPLACE')                        # 6 grupo huerfano
    g["up.R"].add([7], 1.0, 'REPLACE')                      # 7 hueso quieto, lado R
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode='POSE')
    act = bpy.data.actions.new("walk_test")
    arm.animation_data_create().action = act
    for n in ("root", "up.L", "foot.L"):
        pb = arm.pose.bones[n]
        pb.rotation_mode = 'XYZ'
        pb.rotation_euler = (0, 0, 0)
        pb.location = (0, 0, 0)
        pb.keyframe_insert("rotation_euler", frame=1)
        pb.keyframe_insert("location", frame=1)
        pb.rotation_euler = (0.5, 0, 0)
        pb.location = (0, 1, 0) if n == "foot.L" else (0, 0, 0)
        pb.keyframe_insert("rotation_euler", frame=10)
        pb.keyframe_insert("location", frame=10)
    bpy.ops.object.mode_set(mode='OBJECT')
    fails = check(["walk", "run"])
    r = tuple(ob["_cs_result"])
    # ignore: ignorar up.R quita 2 quietos
    check(["walk", "run"], ["up.*"])
    r_ign = tuple(ob["_cs_result"])
    ok_ign = r_ign[4] == 0
    print(f"SELFTEST ignore: {'OK' if ok_ign else 'FALLA'} quietos con --ignore up.* = {r_ign[4]}")
    # stretch: malla de prueba con aristas
    ob.name = "Tento_game"
    rows = stretch(["walk", "run"], "Tento_game")
    ok_st = bool(rows) and rows[0][0] > 0 and rows[0][2] in ("L", "R", "L/R", "-")
    print(f"SELFTEST stretch: {'OK' if ok_st else 'FALLA'} filas={len(rows or [])} peor={rows[0][:3] if rows else None}")
    esperado = (1, 1, 1, 2, 2)  # sin peso, suma, >4, grupos sin deform (ctl, x1), quietos (verts 5 y 7)
    ok = r == esperado and ok_ign and ok_st
    print(f"SELFTEST {'OK' if ok else 'FALLA'}: obtenido {r} esperado {esperado}")
    return 0 if ok else 2


def main():
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if "--selftest" in args:
        sys.exit(selftest())
    acts = ["walk", "run"]
    if "--actions" in args:
        acts = [a.strip().lower() for a in args[args.index("--actions") + 1].split(",") if a.strip()]
    ignore = [] if "--no-default-ignore" in args else list(DEFAULT_IGNORE)
    if "--ignore" in args:
        ignore += [a.strip() for a in args[args.index("--ignore") + 1].split(",") if a.strip()]
    valopts = ("--actions", "--ignore", "--stretch-mesh")
    paths = [a for i, a in enumerate(args) if not a.startswith("--") and (i == 0 or args[i - 1] not in valopts)]
    if not paths:
        print("uso: ... -- <ruta.glb|.blend> [--actions walk,run] [--ignore pats] [--no-default-ignore] [--stretch] [--selftest]")
        sys.exit(2)
    p = paths[0]
    if p.lower().endswith((".glb", ".gltf")):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        bpy.ops.import_scene.gltf(filepath=p)
    else:
        bpy.ops.wm.open_mainfile(filepath=p)
    rc = 1 if check(acts, ignore) else 0
    if "--stretch" in args:
        stretch(acts, args[args.index("--stretch-mesh") + 1] if "--stretch-mesh" in args else "Tento_game")
    sys.exit(rc)


main()
