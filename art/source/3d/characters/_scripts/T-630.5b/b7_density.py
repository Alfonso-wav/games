# T-630.5b: densidad de texel de la cabeza (px/mm a 2048) desde las UV del cuerpo en stageA.
import bpy, numpy as np
bpy.ops.wm.open_mainfile(filepath="C:/Users/usuario/humano_lab/t5b/stageA.blend")
b = bpy.data.objects["TinyHuman_body"]; me = b.data; uv = me.uv_layers["UVMap"].data
a3 = 0.0; a2 = 0.0
for p in me.polygons:
    zs = [me.vertices[v].co.z for v in p.vertices]
    if min(zs) < 0.0875 or abs(me.vertices[p.vertices[0]].co.x) > 0.0056: continue
    vs = [np.array(me.vertices[v].co[:]) * 1e3 for v in p.vertices]; us = [np.array(uv[l].uv[:]) for l in p.loop_indices]
    for i in range(1, len(vs) - 1):
        a3 += np.linalg.norm(np.cross(vs[i] - vs[0], vs[i + 1] - vs[0])) / 2; a2 += abs(np.cross(us[i] - us[0], us[i + 1] - us[0])) / 2
print("cabeza area mm2", round(a3, 1), "area UV", round(a2, 4), "px/mm a 2048:", round(2048 * np.sqrt(a2 / a3), 1), "a 4096:", round(4096 * np.sqrt(a2 / a3), 1))
