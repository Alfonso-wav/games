# T-630.5c: muestrea el albedo nuevo de clothes_c en los UV reales del boton, del hilo y del tirante (stage2.blend). Solo lectura.
import bpy, numpy as np
#sin PIL en Blender
bpy.ops.wm.open_mainfile(filepath="C:/Users/usuario/humano_lab/t5c/stage2.blend")
_i = bpy.data.images.load("./art/source/2d/textures/tiny_human_v3b_clothes_c_albedo.png"); _i.colorspace_settings.name = "Non-Color"; T = _i.size[0]; im = (np.array(_i.pixels[:]).reshape(T, T, 4)[::-1, :, :3] * 255).astype(int)
for n in ('outfit_button', 'outfit_btnthread', 'outfit_strap_R', 'outfit_peto_front'):
    o = bpy.data.objects[n]; me = o.data; uv = me.uv_layers.active
    print(n, "uv layers", [u.name for u in me.uv_layers], "activa", uv.name)
    u = np.array([l.uv[:] for l in uv.data]); px = np.clip((u[:, 0] * T).astype(int), 0, T - 1); py = np.clip(((1 - u[:, 1]) * T).astype(int), 0, T - 1)
    s = im[py, px]; print("   media RGB en UV de la malla", s.mean(0).round(0).tolist(), "min", s.min(0).tolist(), "max", s.max(0).tolist(), "bucles", len(u))
    # separar por cara: media por cara
    if n == 'outfit_button':
        fm = [im[np.clip(((1 - np.array([uv.data[li].uv[1] for li in p.loop_indices])) * T).astype(int), 0, T - 1), np.clip((np.array([uv.data[li].uv[0] for li in p.loop_indices]) * T).astype(int), 0, T - 1)].mean() for p in me.polygons]
        print("   media por cara: min %.0f max %.0f; caras oscuras(<90): %d de %d" % (min(fm), max(fm), sum(1 for f in fm if f < 90), len(fm)))
