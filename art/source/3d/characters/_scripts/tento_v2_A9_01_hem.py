# tento_v2_A9_01_hem.py - medida de cruces cuerpo/chaleco separando torso y brazos (T-021.A9). Blender 5.3. Yumiko Abad (animador).
#   exec(open(r"./art/source/3d/characters/_scripts/tento_v2_A9_01_hem.py", encoding="utf-8").read())
#   hem_cross("walk")                  # {frame: (torso_cm, arm_cm, idx_peor_torso)}  (cm que el cuerpo se come del chaleco)
# torso = cuerpo sin las caras de brazo/mano (pesos Arm/Hand > 0,25); arm = solo esas caras. Un vertice del chaleco dentro de la pata
# colgante queda tapado por la pata (no es un cruce visible); uno dentro del torso o de los muslos si lo es.
import bpy, numpy as np
from mathutils.bvhtree import BVHTree

exec(open(r"./art/source/3d/characters/_scripts/tento_v2_A4d_01_r5.py", encoding="utf-8").read())

_ARMV = {}


def _arm_verts():
    if "v" not in _ARMV:
        body = bpy.data.objects["tento_body"]
        gi = {g.index: g.name for g in body.vertex_groups}
        s = set()
        for v in body.data.vertices:
            w = sum(g.weight for g in v.groups if ("Arm" in gi[g.group] or "Hand" in gi[g.group]))
            if w > 0.25:
                s.add(v.index)
        _ARMV["v"] = s
    return _ARMV["v"]


_SLV = {}


def _sleeve_verts():
    """Vertices del chaleco de la sisa: peso de hombro/brazo > 0,2."""
    if "v" not in _SLV:
        vest = bpy.data.objects["tento_vest"]
        gi = {g.index: g.name for g in vest.vertex_groups}
        _SLV["v"] = {v.index for v in vest.data.vertices
                     if sum(g.weight for g in v.groups if ("Arm" in gi[g.group] or "Shoulder" in gi[g.group])) > 0.2}
    return _SLV["v"]


def _split_bvh(dg):
    body = bpy.data.objects["tento_body"]
    armv = _arm_verts()
    ev = body.evaluated_get(dg); me = ev.to_mesh()
    co = [v.co.copy() for v in me.vertices]
    tor = [tuple(p.vertices) for p in me.polygons if not any(i in armv for i in p.vertices)]
    arm = [tuple(p.vertices) for p in me.polygons if any(i in armv for i in p.vertices)]
    t = BVHTree.FromPolygons(co, tor); a = BVHTree.FromPolygons(co, arm)
    ev.to_mesh_clear()
    return t, a


def cross_now(dg=None, lim=0.06):
    """(torso_cm, arm_cm, indice_chaleco_peor_torso, lista de (idx, cm) con cruce de torso >0,3 cm)."""
    dg = dg or bpy.context.evaluated_depsgraph_get()
    t, a = _split_bvh(dg)
    vest = bpy.data.objects["tento_vest"]
    sl = _sleeve_verts()
    ev = vest.evaluated_get(dg); mv = ev.to_mesh()
    dt = da = 0.0; worst = -1; lst = []
    for v in mv.vertices:
        if v.index in sl:        # sisa: el chaleco rodea el brazo por diseno
            continue
        loc, nrm, i, dist = a.find_nearest(v.co, lim)
        in_arm = loc is not None and (v.co - loc).dot(nrm) < 0
        if in_arm:
            da = max(da, dist)
            continue             # dentro de la pata colgante: tapado por la pata
        loc, nrm, i, dist = t.find_nearest(v.co, lim)
        if loc is not None and (v.co - loc).dot(nrm) < 0:
            if dist > dt:
                dt, worst = dist, v.index
            if dist > 0.003:
                lst.append((v.index, round(dist * 100, 2)))
    ev.to_mesh_clear()
    return round(dt * 100, 2), round(da * 100, 2), worst, lst


def hem_cross(name, frames=None):
    arm = arm_obj(); act = bpy.data.actions[name]; arm.animation_data.action = act
    f1 = int(act.frame_range[1])
    out = {}
    for f in (frames if frames is not None else range(f1)):
        bpy.context.scene.frame_set(f)
        t, a, w, lst = cross_now()
        out[f] = (t, a, w)
    return out
