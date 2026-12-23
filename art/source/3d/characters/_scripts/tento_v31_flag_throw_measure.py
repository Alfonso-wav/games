"""tento_v31_flag_throw_measure.py - T-392.3 (Paco): mide M1-M10 del clip `flag_throw` en la escena abierta (solo lectura).
    blender.exe -b <base.blend> --python <este>        (o exec dentro de otro script y llamar measure())"""
import bpy, math
from mathutils import Vector
from mathutils.bvhtree import BVHTree


def seg_dist(p, a, b):
    ab = b - a
    t = max(0.0, min(1.0, (p - a).dot(ab) / ab.length_squared))
    return (p - (a + ab * t)).length


def measure(verbose=True):
    rig = bpy.data.objects["Tento_rig"]
    M = rig.matrix_world
    pb = rig.pose.bones
    sc = bpy.context.scene
    ad = rig.animation_data
    out = {}
    idle = bpy.data.actions["idle_limp"]
    act = bpy.data.actions["flag_throw"]

    def setact(a):
        ad.action = a
        ad.action_slot = a.slots[0]

    setact(idle)
    sc.frame_set(0)
    bpy.context.view_layer.update()
    I = {b.name: (M @ b.head, M @ b.tail, b.rotation_quaternion.copy()) for b in pb}
    setact(act)
    rows = {}
    for f in range(16):
        sc.frame_set(f)
        bpy.context.view_layer.update()
        dg = bpy.context.evaluated_depsgraph_get()
        r = {}
        r["hand"] = M @ pb["RightHand"].tail
        r["elbow"] = M @ pb["RightLowerArm"].head
        r["d_quiver"] = seg_dist(r["hand"], M @ pb["quiver"].head, M @ pb["quiver"].tail)
        r["flag_hand"] = (M @ pb["flag_1"].head - r["hand"]).length
        r["lhand"] = M @ pb["LeftHand"].tail
        r["hips"] = M @ pb["Hips"].head - I["Hips"][0]
        r["feet"] = max((M @ pb[n].head - I[n][0]).length for n in ("LeftFoot", "RightFoot", "LeftToes", "RightToes"))
        r["feet_t"] = max((M @ pb[n].tail - I[n][1]).length for n in ("LeftFoot", "RightFoot", "LeftToes", "RightToes"))
        # rotaciones respecto a idle f0 (angulo del cuaternion local relativo)
        for n in ("Chest", "Spine"):
            r[n] = math.degrees((I[n][2].inverted() @ pb[n].rotation_quaternion).angle)
        r["head_top"] = (M @ pb["Head"].head).z + 0.12
        r["knee_L"] = math.degrees(pb["LeftLowerLeg"].rotation_quaternion.angle)
        r["knee_R"] = math.degrees(pb["RightLowerLeg"].rotation_quaternion.angle)
        # holgura de la mano a mallas
        d_m = {}
        for n in ("Tento_quiver", "Tento_harness"):
            ob = bpy.data.objects[n].evaluated_get(dg)
            me = ob.to_mesh()
            bm = BVHTree.FromPolygons([ob.matrix_world @ v.co for v in me.vertices], [p.vertices[:] for p in me.polygons])
            loc, nrm, idx, dist = bm.find_nearest(r["hand"])
            # signo: dentro si la normal mira al lado contrario
            inside = nrm is not None and (r["hand"] - loc).dot(nrm) < 0
            d_m[n] = (round(dist, 3), "DENTRO" if inside else "fuera")
            ob.to_mesh_clear()
        r["clear"] = d_m
        rows[f] = r
        if verbose:
            h = r["hand"]
            print("M f%02d hand(%.3f %.3f %.3f) elb(%.3f %.3f %.3f) dQ %.3f flag-hand %.3f hips(%.3f %.3f %.3f) feet %.4f/%.4f Ch %.1f Sp %.1f headtop %.2f kneeL %.0f kneeR %.0f clear %s" % (
                f, h.x, h.y, h.z, r["elbow"].x, r["elbow"].y, r["elbow"].z, r["d_quiver"], r["flag_hand"], r["hips"].x, r["hips"].y, r["hips"].z,
                r["feet"], r["feet_t"], r["Chest"], r["Spine"], r["head_top"], r["knee_L"], r["knee_R"], r["clear"]))
    # M3: f15 vs idle f0
    sc.frame_set(15)
    bpy.context.view_layer.update()
    worst_ang, worst_pos = 0, 0
    for b in pb:
        ang = math.degrees((I[b.name][2].inverted() @ b.rotation_quaternion).angle)
        pos = max((M @ b.head - I[b.name][0]).length, (M @ b.tail - I[b.name][1]).length)
        worst_ang, worst_pos = max(worst_ang, ang), max(worst_pos, pos)
    print("M3 f15 vs idle0: max ang %.3f deg, max pos %.4f m" % (worst_ang, worst_pos))
    # M8 claves
    ks = {}
    for fc in act.layers[0].strips[0].channelbags[0].fcurves:
        if "Hips" in fc.data_path or "RightHand" in fc.data_path or "Chest" in fc.data_path:
            ks[fc.data_path.split('"')[1]] = sorted(set(int(k.co.x) for k in fc.keyframe_points))
    print("M8 keys", ks)
    n_bones_keyed = len(set(fc.data_path.split('"')[1] for fc in act.layers[0].strips[0].channelbags[0].fcurves))
    print("keyed bones", n_bones_keyed, "constraints", sum(len(b.constraints) for b in pb), "scales", [tuple(b.scale) for b in pb if tuple(round(x, 4) for x in b.scale) != (1, 1, 1)])
    return rows


if __name__ == "__main__":
    measure()
