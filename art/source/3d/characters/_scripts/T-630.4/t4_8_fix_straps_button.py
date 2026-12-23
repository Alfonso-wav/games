# T-630.4 fase 8: correccion tras la hoja. Las correas tenian UV degeneradas (un solo texel de hilo crema) y se veian como placas blancas;
# se proyectan sobre la zona de cuero del atlas B. El boton de hueso se oscurece y ensucia mas. Reentrante (el boton parte siempre de una copia).
# Uso: blender -b --python t4_8_fix_straps_button.py   (modifica t4_c.blend y el PNG clothes_b_albedo; despues repetir t4_6, t4_7)
import bpy, os, shutil, subprocess, sys
W = "C:/Users/usuario/humano_lab/t4/"
bpy.ops.wm.open_mainfile(filepath=W + "t4_c.blend")
for n in ('outfit_strap_L', 'outfit_strap_R'):
    o = bpy.data.objects[n]; uv = o.data.uv_layers.active.data; vs = o.data.vertices
    xs = [v.co.x for v in vs]; zs = [v.co.z for v in vs]; ex, ez = max(xs) - min(xs), max(zs) - min(zs)
    s = min(8.8, 0.22 / max(ex, 1e-6), 0.38 / max(ez, 1e-6))
    for l in o.data.loops:
        c = vs[l.vertex_index].co; uv[l.index].uv = (0.37 + (c.x - min(xs)) * s, 0.50 + (c.z - min(zs)) * s)
    print(n, "ext mm", round(ex * 1000, 1), round(ez * 1000, 1), "escala uv/m", round(s, 2))
bpy.ops.wm.save_as_mainfile(filepath=W + "t4_c.blend")
