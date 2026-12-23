# T-630.5c: boton e hilo en stage2 (solo lectura): bbox, vertices, normales, material, UV, ordenados por posicion.
import bpy, numpy as np
M = 0.001
bpy.ops.wm.open_mainfile(filepath="C:/Users/usuario/humano_lab/t5c/stage2.blend")
rig = bpy.data.objects['TinyHuman_body.rig']; rig.data.pose_position = 'REST'; bpy.context.view_layer.update()
for n in ('outfit_button', 'outfit_btnthread'):
    o = bpy.data.objects[n]; me = o.data; co = np.array([v.co[:] for v in me.vertices]) / M
    print(n, "v", len(co), "f", len(me.polygons), "bbox", co.min(0).round(2).tolist(), co.max(0).round(2).tolist(), "mats", [m.name for m in me.materials], "parent", o.parent.name if o.parent else None, "mods", [m.type for m in o.modifiers])
    if n.endswith('thread'):
        for i, p in enumerate(co[:60]): print("  ", i, p.round(2).tolist())
    uv = me.uv_layers.active
    if uv:
        u = np.array([l.uv[:] for l in uv.data]); print("  uv", u.min(0).round(3).tolist(), u.max(0).round(3).tolist())
    nz = np.array([p.normal[:] for p in me.polygons]); print("  normal media", nz.mean(0).round(2).tolist())
    # normal respecto al centro: fraccion hacia fuera
    c = co.mean(0)
    out = np.mean([np.dot(np.array(p.normal[:]), np.array(p.center[:]) / M - c) > 0 for p in me.polygons]); print("  fraccion normales hacia fuera", round(float(out), 2))
