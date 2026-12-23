# T-630.5c: estado de los tirantes en stage1 (visibilidad, materiales, pesos, bbox evaluado en la pose).
import bpy, numpy as np
M = 0.001
bpy.ops.wm.open_mainfile(filepath="C:/Users/usuario/humano_lab/t5c/stage1.blend")
sc = bpy.context.scene; rig = bpy.data.objects['TinyHuman_body.rig']; ad = rig.animation_data
ad.action = bpy.data.actions['relaxed_pose_outfit']; ad.action_slot = ad.action.slots[0]; sc.frame_set(1)
dg = bpy.context.evaluated_depsgraph_get()
for n in ('outfit_strap_R', 'outfit_strap_L'):
    o = bpy.data.objects[n]; print(n, "hide_render", o.hide_render, "hide_vp", o.hide_viewport, "mats", [m.name for m in o.data.materials], "vg", [g.name for g in o.vertex_groups][:6], "mods", [m.type for m in o.modifiers])
    eo = o.evaluated_get(dg); me = eo.to_mesh(); co = np.array([v.co[:] for v in me.vertices]) / M
    print("  eval bbox x[%.1f,%.1f] y[%.1f,%.1f] z[%.1f,%.1f]" % (co[:, 0].min(), co[:, 0].max(), co[:, 1].min(), co[:, 1].max(), co[:, 2].min(), co[:, 2].max()))
    w = [sum(g.weight for g in v.groups) for v in o.data.vertices]; print("  suma pesos min %.2f max %.2f  verts sin grupo %d" % (min(w), max(w), sum(1 for v in o.data.vertices if not v.groups)))
    eo.to_mesh_clear()
