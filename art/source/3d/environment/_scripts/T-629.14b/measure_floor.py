"""T-629.14b: mide el grosor del suelo del estudio (solo lectura del blend de la casa). blender -b house_interior.blend --python measure_floor.py"""
import bpy
from mathutils import Vector

print("FILE", bpy.data.filepath)
tops = {}
bots = {}
for nm in ("study_shell_oak.x", "study_shell_walnut.x", "study_shell_burnt.x"):
    o = bpy.data.objects.get(nm)
    if not o:
        print("NO", nm)
        continue
    mw = o.matrix_world
    for p in o.data.polygons:
        c = mw @ p.center
        n = (mw.to_3x3() @ p.normal).normalized()
        if abs(n.z) > 0.9 and 0.3 < c.z < 0.7 and -2.8 < c.x < 0.6 and 2.2 < c.y < 4.5:
            (tops if n.z > 0 else bots).setdefault(nm, []).append(round(c.z, 4))
for k in tops:
    print("TOP", k, sorted(set(tops[k]))[:12])
for k in bots:
    print("BOT", k, sorted(set(bots[k]))[:12])
